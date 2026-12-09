"""Optimize full 35-HH weeks with a calendar-aware MILP.

Usage: python -I balanceamento/scripts/cenario_35_maximizar_semanas.py
Optional: --time-limit SECONDS --output PATH
The solver maximizes exact-35 weeks in the first 52 weeks, then across the
projection, and finally minimizes movement from the source next-service dates.
The output is a proposal, not a work order.
"""
import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path

try:
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import csr_matrix, lil_matrix
except ImportError as error:
    raise SystemExit(
        "SciPy and NumPy are required to run the balance optimizer."
    ) from error

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dados import ATV, BAL, ID, tr


START = dt.date(2026, 12, 7)
WEEKLY_LIMIT = 35.0
DAILY_LIMIT = 7.0
CERTIFICATE_DAYS = 730
FIELD_END = START + dt.timedelta(days=3 * 336 + 60)
PROJECTION_END = FIELD_END + dt.timedelta(days=7)
YEAR_END = START + dt.timedelta(days=52 * 7 - 1)
DAY_COUNT = (PROJECTION_END - START).days + 1
WEEK_COUNT = (PROJECTION_END - START).days // 7 + 1
OUTPUT_DEFAULT = (
    Path(__file__).resolve().parents[1]
    / "kit-brainstorm-2026-11-11"
    / "cenario_35_maximizar_semanas.csv"
)
DAY_NAMES = {1: "seg", 2: "ter", 3: "qua", 4: "qui", 5: "sex"}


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
BALANCE_ROUTE = {
    asset_number: tr(balance.get("Rota dos pesos"))
    for asset_number, balance in BAL.items()
    if tr(balance.get("Rota dos pesos"))
    and tr(balance.get("Rota dos pesos")).upper() != "NA"
}
ACTIVITY_INDEX = {activity["n"]: index for index, activity in enumerate(ATV)}
ROUTE_PAIRS = [
    (ACTIVITY_INDEX[route], ACTIVITY_INDEX[balance])
    for balance, route in BALANCE_ROUTE.items()
]


def is_workday(day):
    return day.weekday() < 5 and day not in HOLIDAYS


def next_workday(day):
    day += dt.timedelta(days=1)
    while not is_workday(day):
        day += dt.timedelta(days=1)
    return day


def fixed_stop(activity):
    kind, weekday, parity = activity["ideal"]
    if activity["t"] == "B" and kind in ("dia", "dia_par"):
        return weekday, parity
    return None, None


def snap_field_date(day, activity):
    weekday, parity = fixed_stop(activity)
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


def candidate_offsets(activity):
    weekday, parity = fixed_stop(activity)
    last_offset = min(activity["P"] - 1, (YEAR_END - START).days)
    for offset in range(last_offset + 1):
        day = START + dt.timedelta(days=offset)
        if not is_workday(day):
            continue
        if weekday is not None and day.isoweekday() != weekday:
            continue
        if parity is not None and day.isocalendar()[1] % 2 != parity:
            continue
        yield offset


FIELD_DATE_CACHE = {}
OPERATION_CACHE = {}


def field_dates(activity_index, offset):
    key = (activity_index, offset)
    if key not in FIELD_DATE_CACHE:
        activity = ATV[activity_index]
        date = START + dt.timedelta(days=offset)
        output = []
        while date <= FIELD_END:
            resolved = snap_field_date(date, activity)
            if resolved > FIELD_END:
                break
            output.append(resolved)
            date += dt.timedelta(days=activity["P"])
        FIELD_DATE_CACHE[key] = tuple(output)
    return FIELD_DATE_CACHE[key]


def operation_dates(activity_index, offset):
    key = (activity_index, offset)
    if key not in OPERATION_CACHE:
        activity = ATV[activity_index]
        output = []
        for service_date in field_dates(activity_index, offset):
            remaining = float(activity["hh"])
            operation_date = service_date
            while remaining > 1e-8:
                hours = min(DAILY_LIMIT, remaining)
                output.append((operation_date, hours))
                remaining -= hours
                if remaining > 1e-8:
                    operation_date = next_workday(operation_date)
        OPERATION_CACHE[key] = tuple(output)
    return OPERATION_CACHE[key]


def certificate_covers(route_index, route_offset, balance_index, balance_offset):
    route = ATV[route_index]
    route_dates = field_dates(route_index, route_offset)
    for balance_date in field_dates(balance_index, balance_offset):
        historical_valid = (
            balance_date <= route["ult"] + dt.timedelta(days=CERTIFICATE_DAYS)
        )
        scheduled_valid = any(
            10 <= (balance_date - route_date).days <= CERTIFICATE_DAYS
            for route_date in route_dates
        )
        if not historical_valid and not scheduled_valid:
            return False
    return True


def build_model():
    domains = []
    for index, activity in enumerate(ATV):
        domain = list(candidate_offsets(activity))
        if not domain:
            raise RuntimeError(f"No valid date domain for {activity['n']}")
        domains.append(domain)

    activity_offsets = []
    variable_count = 0
    for domain in domains:
        activity_offsets.append(variable_count)
        variable_count += len(domain)
    decision_index = {
        (activity_index, offset): activity_offsets[activity_index] + position
        for activity_index, domain in enumerate(domains)
        for position, offset in enumerate(domain)
    }

    full_week_index = {
        week: variable_count + week for week in range(WEEK_COUNT)
    }
    variable_count += WEEK_COUNT
    rows = []

    def add_row(coefficients, lower, upper):
        rows.append((coefficients, lower, upper))

    for activity_index, domain in enumerate(domains):
        add_row(
            {decision_index[(activity_index, offset)]: 1.0 for offset in domain},
            1.0,
            1.0,
        )

    daily_load = [dict() for _ in range(DAY_COUNT)]
    weekly_load = [dict() for _ in range(WEEK_COUNT)]
    for activity_index, domain in enumerate(domains):
        for offset in domain:
            column = decision_index[(activity_index, offset)]
            for day, hours in operation_dates(activity_index, offset):
                day_index = (day - START).days
                week_index = day_index // 7
                daily_load[day_index][column] = (
                    daily_load[day_index].get(column, 0.0) + hours
                )
                weekly_load[week_index][column] = (
                    weekly_load[week_index].get(column, 0.0) + hours
                )

    for day_load in daily_load:
        if day_load:
            add_row(day_load, 0.0, DAILY_LIMIT)

    for week_index, week_coefficients in enumerate(weekly_load):
        if week_coefficients:
            add_row(week_coefficients, 0.0, WEEKLY_LIMIT)
        full_week_row = dict(week_coefficients)
        full_week_row[full_week_index[week_index]] = -WEEKLY_LIMIT
        add_row(full_week_row, 0.0, np.inf)

    for route_index, balance_index in ROUTE_PAIRS:
        for route_offset in domains[route_index]:
            invalid_balances = [
                balance_offset
                for balance_offset in domains[balance_index]
                if not certificate_covers(
                    route_index,
                    route_offset,
                    balance_index,
                    balance_offset,
                )
            ]
            if invalid_balances:
                coefficients = {
                    decision_index[(balance_index, balance_offset)]: 1.0
                    for balance_offset in invalid_balances
                }
                coefficients[decision_index[(route_index, route_offset)]] = 1.0
                add_row(coefficients, 0.0, 1.0)

    matrix = lil_matrix((len(rows), variable_count), dtype=float)
    lower = np.empty(len(rows), dtype=float)
    upper = np.empty(len(rows), dtype=float)
    for row_index, (coefficients, row_lower, row_upper) in enumerate(rows):
        for column, value in coefficients.items():
            matrix[row_index, column] = value
        lower[row_index] = row_lower
        upper[row_index] = row_upper

    movement_cost = np.zeros(variable_count)
    for activity_index, domain in enumerate(domains):
        activity = ATV[activity_index]
        for offset in domain:
            movement_cost[decision_index[(activity_index, offset)]] = (
                abs((START + dt.timedelta(days=offset) - activity["prox"]).days)
                * max(1.0, float(activity["hh"]))
            )

    year_objective = np.zeros(variable_count)
    for week in range(52):
        year_objective[full_week_index[week]] = -1.0
    projection_objective = np.zeros(variable_count)
    for week in range(WEEK_COUNT):
        projection_objective[full_week_index[week]] = -1.0

    return (
        domains,
        decision_index,
        full_week_index,
        variable_count,
        csr_matrix(matrix),
        lower,
        upper,
        movement_cost,
        year_objective,
        projection_objective,
    )


def resolve(objective, constraints, variable_count, time_limit):
    return milp(
        objective,
        constraints=constraints,
        integrality=np.ones(variable_count, dtype=int),
        bounds=Bounds(np.zeros(variable_count), np.ones(variable_count)),
        options={
            "time_limit": time_limit,
            "mip_rel_gap": 0.0,
            "presolve": True,
        },
    )


def selected_offsets(result, domains, decision_index):
    return {
        activity_index: next(
            offset
            for offset in domain
            if result.x[decision_index[(activity_index, offset)]] > 0.5
        )
        for activity_index, domain in enumerate(domains)
    }


def create_csv(rows, path):
    fields = list(rows[0])
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields, delimiter=";")
        writer.writeheader()
        writer.writerows(rows)


def output_rows(offsets):
    rows = []
    for index, activity in enumerate(ATV):
        anchor = START + dt.timedelta(days=offsets[index])
        iso_year, iso_week, _ = anchor.isocalendar()
        weekday, _ = fixed_stop(activity)
        ideal = (
            tr(BAL[activity["n"]].get("Dia de parada ideal"))
            if activity["t"] == "B"
            else ""
        )
        route = BALANCE_ROUTE.get(activity["n"], "")
        route_cell = tr(BAL[activity["n"]].get("Rota dos pesos")) if activity["t"] == "B" else ""
        if route_cell and route_cell.upper() == "NA":
            route = "NA"
        report_date = ""
        if activity["hh"] > DAILY_LIMIT:
            report_date = str(next_workday(anchor))
        rows.append(
            {
                "Asset Number": activity["n"],
                "Tipo": "Balança" if activity["t"] == "B" else "Rota de pesos",
                "TAG": activity["tag"],
                "Área": activity["area"],
                "Diretoria": activity["dir"],
                "HH": activity["hh"],
                "Período (dias)": activity["P"],
                "Rota dos pesos": route,
                "Data proposta": str(anchor),
                "Dia proposto": DAY_NAMES[anchor.isoweekday()],
                "Semana ISO": f"{iso_year}-S{iso_week:02d}",
                "Dia ideal": ideal or "",
                "Atende dia ideal": (
                    "NA (rota)"
                    if activity["t"] == "R"
                    else (
                        "Sim"
                        if weekday is not None
                        else ("Livre" if activity["ideal"][0] == "livre" else "Ambíguo")
                    )
                ),
                "Observação": (
                    "14 HH: campo no dia proposto; relatório no próximo dia útil"
                    if activity["hh"] > DAILY_LIMIT
                    else ""
                ),
                "Base do ciclo (sistema)": str(
                    anchor - dt.timedelta(days=activity["P"])
                ),
                "Data do relatório (op. 2)": report_date,
                "Último Serviço sugerido": str(
                    anchor - dt.timedelta(days=activity["P"])
                ),
            }
        )
    return sorted(rows, key=lambda row: (row["Data proposta"], row["Tipo"], row["Asset Number"]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--time-limit", type=float, default=300.0)
    parser.add_argument("--output", type=Path, default=OUTPUT_DEFAULT)
    args = parser.parse_args()

    (
        domains,
        decision_index,
        full_week_index,
        variable_count,
        matrix,
        lower,
        upper,
        movement_cost,
        year_objective,
        projection_objective,
    ) = build_model()
    constraints = [LinearConstraint(matrix, lower, upper)]
    print(
        f"MILP: {variable_count} variables, {matrix.shape[0]} constraints, "
        f"{sum(len(domain) for domain in domains)} date choices",
        flush=True,
    )

    year_result = resolve(
        year_objective, constraints, variable_count, args.time_limit
    )
    print(
        f"First-year status={year_result.status}: {year_result.message}; "
        f"exact 35-HH weeks="
        f"{-year_result.fun if year_result.fun is not None else 'n/a'}",
        flush=True,
    )
    if year_result.x is None:
        raise RuntimeError("No feasible schedule found; output was not overwritten.")

    result = year_result
    year_optimal = year_result.status == 0
    projection_optimal = False
    exact_year = int(round(-year_result.fun))

    if year_optimal:
        year_row = np.zeros(variable_count)
        for week in range(52):
            year_row[full_week_index[week]] = 1.0
        constraints.append(
            LinearConstraint(
                csr_matrix(year_row.reshape(1, -1)),
                exact_year,
                np.inf,
            )
        )
        projection_result = resolve(
            projection_objective, constraints, variable_count, args.time_limit
        )
        print(
            f"Projection status={projection_result.status}: "
            f"{projection_result.message}; exact weeks="
            f"{-projection_result.fun if projection_result.fun is not None else 'n/a'}",
            flush=True,
        )
        if projection_result.x is not None:
            result = projection_result
            projection_optimal = projection_result.status == 0

    if year_optimal and projection_optimal:
        exact_projection = int(round(-result.fun))
        projection_row = np.zeros(variable_count)
        for week in range(WEEK_COUNT):
            projection_row[full_week_index[week]] = 1.0
        constraints.append(
            LinearConstraint(
                csr_matrix(projection_row.reshape(1, -1)),
                exact_projection,
                np.inf,
            )
        )
        movement_result = resolve(
            movement_cost, constraints, variable_count, args.time_limit
        )
        print(
            f"Movement status={movement_result.status}: "
            f"{movement_result.message}; cost={movement_result.fun}",
            flush=True,
        )
        if movement_result.x is not None:
            result = movement_result

    offsets = selected_offsets(result, domains, decision_index)
    rows = output_rows(offsets)
    create_csv(rows, args.output)
    meta = {
        "first_year_status": int(year_result.status),
        "first_year_message": year_result.message,
        "exact_weeks_52": exact_year,
        "optimality_proven_52": year_optimal,
        "projection_optimality_proven": projection_optimal,
        "projection_week_count": WEEK_COUNT,
    }
    print("Optimization:", json.dumps(meta, ensure_ascii=False))
    print(f"CSV written: {args.output}")


if __name__ == "__main__":
    main()
