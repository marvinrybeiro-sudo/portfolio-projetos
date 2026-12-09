"""Independently audit the 35-HH proposal CSV.

Usage: python -I balanceamento/scripts/verifica_cenario_35.py <proposal.csv>
"""
import argparse
import csv
import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dados import ATV, BAL, ID, tr


START = dt.date(2026, 12, 7)
YEAR_END = START + dt.timedelta(days=52 * 7 - 1)
FIELD_END = START + dt.timedelta(days=3 * 336 + 60)
PROJECTION_END = FIELD_END + dt.timedelta(days=7)
WEEKLY_LIMIT = 35.0
DAILY_LIMIT = 7.0
CERTIFICATE_DAYS = 730
EPSILON = 1e-7


def public_holidays():
    holidays = set()
    for year in range(2026, 2031):
        for month, day in (
            (1, 1),
            (3, 26),
            (4, 21),
            (5, 1),
            (9, 7),
            (10, 12),
            (11, 2),
            (11, 15),
            (12, 25),
        ):
            try:
                holidays.add(dt.date(year, month, day))
            except ValueError:
                continue
    return holidays


HOLIDAYS = public_holidays()


def is_workday(day):
    return day.weekday() < 5 and day not in HOLIDAYS


def next_workday(day):
    day += dt.timedelta(days=1)
    while not is_workday(day):
        day += dt.timedelta(days=1)
    return day


def stop_day(activity):
    kind, weekday, parity = activity["ideal"]
    if activity["t"] == "B" and kind in ("dia", "dia_par"):
        return weekday, parity
    return None, None


def schedule_field_date(day, activity):
    weekday, parity = stop_day(activity)
    if weekday is None:
        while not is_workday(day):
            day += dt.timedelta(days=1)
        return day
    while (
        not is_workday(day)
        or day.isoweekday() != weekday
        or (parity is not None and day.isocalendar()[1] % 2 != parity)
    ):
        day += dt.timedelta(days=7)
    return day


def read_proposal(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source, delimiter=";"))
    if not rows:
        raise ValueError("The proposal CSV is empty.")
    return rows


def audit(path):
    rows = read_proposal(path)
    errors = []
    by_number = {row["Asset Number"]: row for row in rows}
    expected_numbers = {activity["n"] for activity in ATV}
    if len(rows) != len(expected_numbers) or len(by_number) != len(rows):
        errors.append("Proposal must contain exactly one row per activity.")
    if set(by_number) != expected_numbers:
        errors.append("Activity numbers do not match the current source.")

    field_events = {}
    operation_events = {}
    total_adjusted = 0
    for activity in ATV:
        row = by_number.get(activity["n"])
        if row is None:
            continue
        anchor = dt.date.fromisoformat(row["Data proposta"])
        if not (START <= anchor <= START + dt.timedelta(days=activity["P"] - 1)):
            errors.append(f"{activity['n']}: first date is outside its first period.")
        if abs(float(row["HH"]) - float(activity["hh"])) > EPSILON:
            errors.append(f"{activity['n']}: HH differs from the source.")
        if int(row["Período (dias)"]) != activity["P"]:
            errors.append(f"{activity['n']}: period differs from the source.")
        if anchor.weekday() >= 5 or anchor in HOLIDAYS:
            errors.append(f"{activity['n']}: first field date is not a workday.")
        report_value = row.get("Data do relatório (op. 2)", "")
        if activity["hh"] > DAILY_LIMIT:
            expected_report = next_workday(anchor)
            if report_value != str(expected_report):
                errors.append(f"{activity['n']}: report is not on the next workday.")
        elif report_value:
            errors.append(f"{activity['n']}: unexpected report date for <=7 HH.")

        services = []
        work = []
        occurrence = 0
        while True:
            raw_date = anchor + dt.timedelta(days=activity["P"] * occurrence)
            if raw_date > FIELD_END:
                break
            service_date = schedule_field_date(raw_date, activity)
            if service_date > FIELD_END:
                break
            total_adjusted += service_date != raw_date
            if not is_workday(service_date):
                errors.append(f"{activity['n']}: field date is not a workday.")
            weekday, parity = stop_day(activity)
            if weekday is not None and service_date.isoweekday() != weekday:
                errors.append(f"{activity['n']}: field date violates stop day.")
            if (
                parity is not None
                and service_date.isocalendar()[1] % 2 != parity
            ):
                errors.append(f"{activity['n']}: field date violates ISO parity.")
            services.append(service_date)

            remaining = float(activity["hh"])
            operation_date = service_date
            while remaining > EPSILON:
                hours = min(DAILY_LIMIT, remaining)
                work.append((operation_date, hours))
                remaining -= hours
                if remaining > EPSILON:
                    operation_date = next_workday(operation_date)
            occurrence += 1
        field_events[activity["n"]] = services
        operation_events[activity["n"]] = work

    route_by_balance = {
        number: tr(balance.get("Rota dos pesos"))
        for number, balance in BAL.items()
        if tr(balance.get("Rota dos pesos"))
        and tr(balance.get("Rota dos pesos")).upper() != "NA"
    }
    for balance_number, route_number in route_by_balance.items():
        if balance_number not in field_events or route_number not in field_events:
            continue
        route = ID[route_number]
        for balance_date in field_events[balance_number]:
            history_valid = (
                balance_date
                <= route["ult"] + dt.timedelta(days=CERTIFICATE_DAYS)
            )
            route_valid = any(
                10 <= (balance_date - route_date).days <= CERTIFICATE_DAYS
                for route_date in field_events[route_number]
            )
            if not history_valid and not route_valid:
                errors.append(
                    f"{balance_number}: no valid route certificate for {balance_date}."
                )

    daily = Counter()
    weekly = Counter()
    for work in operation_events.values():
        for day, hours in work:
            if day > PROJECTION_END:
                errors.append(f"Operation date outside projection: {day}.")
                continue
            daily[day] += hours
            weekly[START + dt.timedelta(days=((day - START).days // 7) * 7)] += hours
    daily_over = {
        str(day): hours
        for day, hours in daily.items()
        if hours > DAILY_LIMIT + EPSILON
    }
    weekly_over = {
        str(week): hours
        for week, hours in weekly.items()
        if hours > WEEKLY_LIMIT + EPSILON
    }
    if daily_over:
        errors.append(f"Daily capacity exceeded on {len(daily_over)} dates.")
    if weekly_over:
        errors.append(f"Weekly capacity exceeded in {len(weekly_over)} weeks.")

    year_weeks = [START + dt.timedelta(days=7 * index) for index in range(52)]
    projection_week_count = (PROJECTION_END - START).days // 7 + 1
    projection_weeks = [
        START + dt.timedelta(days=7 * index)
        for index in range(projection_week_count)
    ]
    exact_year = sum(
        abs(weekly[week] - WEEKLY_LIMIT) <= EPSILON for week in year_weeks
    )
    exact_projection = sum(
        abs(weekly[week] - WEEKLY_LIMIT) <= EPSILON
        for week in projection_weeks
    )
    year_total = sum(
        hours
        for day, hours in daily.items()
        if START <= day <= YEAR_END
    )
    summary = {
        "activities": len(rows),
        "balances": sum(activity["t"] == "B" for activity in ATV),
        "routes": sum(activity["t"] == "R" for activity in ATV),
        "year_total_hh": round(year_total, 2),
        "exact_35_weeks_52": exact_year,
        "peak_week_52": round(max(weekly[week] for week in year_weeks), 2),
        "over_35_weeks_52": sum(
            weekly[week] > WEEKLY_LIMIT + EPSILON for week in year_weeks
        ),
        "daily_over_7_dates_52": sum(
            hours > DAILY_LIMIT + EPSILON
            for day, hours in daily.items()
            if START <= day <= YEAR_END
        ),
        "exact_35_weeks_projection": exact_projection,
        "projection_weeks": projection_week_count,
        "peak_week_projection": round(
            max(weekly[week] for week in projection_weeks), 2
        ),
        "over_35_weeks_projection": len(weekly_over),
        "daily_over_7_dates_projection": len(daily_over),
        "field_occurrences_shifted": total_adjusted,
        "route_pairs": len(route_by_balance),
        "errors": errors,
        "weekly_loads_52": [
            {
                "iso_week": f"{week.isocalendar()[0]}-S{week.isocalendar()[1]:02d}",
                "week_start": str(week),
                "hh": round(weekly[week], 2),
            }
            for week in year_weeks
        ],
    }
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("proposal", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    summary = audit(args.proposal)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if args.json:
        args.json.write_text(
            json.dumps(summary, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    if summary["errors"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
