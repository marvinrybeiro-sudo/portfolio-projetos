"""Cenário C3: balanceamento do zero, 0 semanas acima de 35 HH em 3 ciclos.

Cada atividade é colocada no offset (dentro do seu período) que melhor distribui
a carga, considerando TODAS as repetições ao longo de 3 ciclos (~3 anos).

Abordagem: greedy com backtracking limitado.
Para cada atividade, testa todos os slots válidos dentro do período e escolhe
o que minimiza o pico semanal global (considerando repetições).

Ordem: pares rota+balança primeiro (mais restritos), depois solos.
"""
import sys, os, csv, datetime as dt, collections as C, heapq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from dados import *

td = dt.timedelta
INI = dt.date(2026, 12, 7)  # Monday
N_CICLOS = 3
CAP_SEM = 35.0
CAP_DIA = 7.0
VALIDADE_CERT = 730

# Horizon: 3 full cycles of the longest period + buffer
MAX_P = max(a['P'] for a in ATV)
FIM = INI + td(days=N_CICLOS * MAX_P + 60)
N_SEMANAS = (FIM - INI).days // 7 + 1

FERIADOS = set()
for y in range(2026, 2030):
    for m, d in [(1,1),(3,26),(4,21),(5,1),(9,7),(10,12),(11,2),(11,15),(12,25)]:
        try:
            FERIADOS.add(dt.date(y, m, d))
        except ValueError:
            pass

NOMED_OUT = {1: 'seg', 2: 'ter', 3: 'qua', 4: 'qui', 5: 'sex', 6: 'sáb', 7: 'dom'}

rota_col = {n: tr(b.get('Rota dos pesos')) for n, b in BAL.items()}
VINC = {n: v for n, v in rota_col.items() if v and v.upper() != 'NA'}
ROTA_BAL = C.defaultdict(list)
for b, r in VINC.items():
    ROTA_BAL[r].append(b)

rotas = [a for a in ATV if a['t'] == 'R']
balancas = [a for a in ATV if a['t'] == 'B']
bal_com_rota = [a for a in balancas if a['n'] in VINC]
bal_sem_rota = [a for a in balancas if a['n'] not in VINC]

def seg(d):
    return d - td(days=d.isoweekday() - 1)

def eh_util(d):
    return d.isoweekday() <= 5 and d not in FERIADOS

def prox_util(d):
    r = d + td(days=1)
    while not eh_util(r):
        r += td(days=1)
    return r

def semana_idx(d):
    """Index of the ISO week starting from INI."""
    return (seg(d) - INI).days // 7

# --- Global capacity tracking ---
# hh_sem[week_idx] = total HH in that week
# hh_dia[date] = total HH on that date
hh_sem = C.Counter()
hh_dia = C.Counter()

def snap_util(d, dia_fixo=None, par=None):
    """Shift d to the nearest valid business day (same weekday constraint if given)."""
    if dia_fixo is not None:
        # For fixed-day activities landing on holiday: shift to next valid occurrence
        while not eh_util(d) or d.isoweekday() != dia_fixo or (par is not None and d.isocalendar()[1] % 2 != par):
            d += td(days=7 if dia_fixo is not None else 1)
        return d
    while not eh_util(d):
        d += td(days=1)
    return d

def all_occurrences(d0, period, hh, dia_fixo=None, par=None):
    """Generate all (campo_date, rel_date) for d0 + k*period within horizon.
    Snaps holidays to next valid day."""
    occs = []
    k = 0
    while True:
        d = d0 + td(days=period * k)
        if d > FIM:
            break
        d = snap_util(d, dia_fixo, par)
        if d > FIM:
            break
        rel = None
        if hh > CAP_DIA:
            rel = prox_util(d)
        occs.append((d, rel))
        k += 1
    return occs

def can_place_all(occs, hh):
    """Check if all occurrences fit within capacity."""
    campo_hh = min(hh, CAP_DIA)
    rel_hh = max(0, hh - CAP_DIA)
    for d, rel in occs:
        if hh_dia[d] + campo_hh > CAP_DIA + 0.01:
            return False
        w = semana_idx(d)
        sem_add = campo_hh
        if rel:
            if hh_dia[rel] + rel_hh > CAP_DIA + 0.01:
                return False
            wr = semana_idx(rel)
            if wr == w:
                sem_add = hh
            else:
                if hh_sem[wr] + rel_hh > CAP_SEM + 0.01:
                    return False
        if hh_sem[w] + sem_add > CAP_SEM + 0.01:
            return False
    return True

def place_all(occs, hh):
    """Reserve capacity for all occurrences."""
    campo_hh = min(hh, CAP_DIA)
    rel_hh = max(0, hh - CAP_DIA)
    for d, rel in occs:
        hh_dia[d] += campo_hh
        hh_sem[semana_idx(d)] += campo_hh
        if rel:
            hh_dia[rel] += rel_hh
            wr = semana_idx(rel)
            hh_sem[wr] += rel_hh

def unplace_all(occs, hh):
    """Release capacity for all occurrences."""
    campo_hh = min(hh, CAP_DIA)
    rel_hh = max(0, hh - CAP_DIA)
    for d, rel in occs:
        hh_dia[d] -= campo_hh
        hh_sem[semana_idx(d)] -= campo_hh
        if rel:
            hh_dia[rel] -= rel_hh
            hh_sem[semana_idx(rel)] -= rel_hh

def peak_if_placed(occs, hh):
    """What would the peak week be if these occurrences were placed?"""
    campo_hh = min(hh, CAP_DIA)
    rel_hh = max(0, hh - CAP_DIA)
    affected = C.Counter()
    for d, rel in occs:
        w = semana_idx(d)
        affected[w] += campo_hh
        if rel:
            wr = semana_idx(rel)
            affected[wr] += rel_hh
    peak = max((hh_sem[w] + affected.get(w, 0) for w in set(list(affected.keys()) + list(hh_sem.keys()))), default=0)
    return peak

def dia_parada(a):
    c, dia, par = a['ideal']
    if c in ('dia', 'dia_par'):
        return dia, par
    return None, None

def candidate_dates(dia_fixo, par, a_partir_de, limite):
    """Generate all valid candidate dates for a given constraint."""
    cands = []
    if dia_fixo is not None:
        d = a_partir_de
        while d.isoweekday() != dia_fixo:
            d += td(days=1)
        if par is not None:
            while d.isocalendar()[1] % 2 != par:
                d += td(days=7)
        step = 14 if par is not None else 7
        while d <= limite:
            if eh_util(d):
                cands.append(d)
            d += td(days=step)
    else:
        d = a_partir_de
        while d <= limite:
            if eh_util(d):
                cands.append(d)
            d += td(days=1)
    return cands

def best_slot(hh, period, dia_fixo=None, par=None, a_partir_de=None, limite=None):
    """Find the date within [a_partir_de, limite] that, considering all repetitions
    over 3 cycles, minimizes the peak week HH and fits within capacity."""
    if a_partir_de is None:
        a_partir_de = INI
    if limite is None:
        limite = a_partir_de + td(days=period - 1)

    cands = candidate_dates(dia_fixo, par, a_partir_de, limite)

    best_d = None
    best_peak = float('inf')
    best_occs = None

    for d in cands:
        occs = all_occurrences(d, period, hh, dia_fixo, par)
        if not can_place_all(occs, hh):
            continue
        pk = peak_if_placed(occs, hh)
        if pk < best_peak:
            best_peak = pk
            best_d = d
            best_occs = occs

    return best_d, best_occs, best_peak


# === BUILD SCHEDULING UNITS ===
units = []
rota_set_com = set(VINC.values())

for rota_n in sorted(rota_set_com):
    bals = sorted([a['n'] for a in bal_com_rota if VINC[a['n']] == rota_n])
    units.append({'type': 'pair', 'rota': rota_n, 'bals': bals, 'P': ID[rota_n]['P']})

for a in sorted(rotas, key=lambda x: x['n']):
    if a['n'] not in rota_set_com:
        units.append({'type': 'rota_solo', 'n': a['n'], 'P': a['P']})

for a in sorted(bal_sem_rota, key=lambda x: x['n']):
    units.append({'type': 'bal_solo', 'n': a['n'], 'P': a['P']})

# Sort units: shortest period first (tightest packing), then most constrained
def unit_priority(u):
    if u['type'] == 'pair':
        rota = ID[u['rota']]
        bals = [ID[bn] for bn in u['bals']]
        total_hh = rota['hh'] + sum(b['hh'] for b in bals)
        has_fixed = any(b['ideal'][0] in ('dia', 'dia_par') for b in bals)
        return (u['P'], 0 if has_fixed else 1, -total_hh, u['rota'])
    elif u['type'] == 'bal_solo':
        a = ID[u['n']]
        has_fixed = a['ideal'][0] in ('dia', 'dia_par')
        return (u['P'], 0 if has_fixed else 1, -a['hh'], u['n'])
    else:
        a = ID[u['n']]
        return (u['P'], 2, -a['hh'], u['n'])

units.sort(key=unit_priority)

# === SCHEDULE ===
plano = {}  # asset_number -> (d0, rel_date_of_1st)
placed_occs = {}  # asset_number -> [(d, rel), ...]
failures = []

for u in units:
    if u['type'] == 'pair':
        rota_n = u['rota']
        a_rota = ID[rota_n]
        P = u['P']

        # Try to find a good combo: rota date, then balança dates 10+ days later
        # Search rota candidates across the full period
        rota_cands = candidate_dates(None, None, INI, INI + td(days=P - 1))

        best_combo = None
        best_combo_peak = float('inf')

        for rd in rota_cands:
            r_occs = all_occurrences(rd, P, a_rota['hh'], None, None)
            if not can_place_all(r_occs, a_rota['hh']):
                continue

            # Tentatively place rota
            place_all(r_occs, a_rota['hh'])

            # Try to place all balanças
            bal_placements = []
            ok = True
            for bn in u['bals']:
                b = ID[bn]
                dia_fixo, par = dia_parada(b)
                min_date = rd + td(days=10)
                lim = rd + td(days=P - 1)
                if min_date > lim:
                    lim = min_date + td(days=P)
                bd, b_occs, bpk = best_slot(b['hh'], P, dia_fixo, par, min_date, lim)
                if bd is None:
                    ok = False
                    break
                place_all(b_occs, b['hh'])
                bal_placements.append((bn, bd, b_occs))

            if ok:
                pk = max(hh_sem.values()) if hh_sem else 0
                if pk < best_combo_peak:
                    best_combo = (rd, r_occs, bal_placements[:])
                    best_combo_peak = pk

            # Undo all
            for bn, bd, b_occs in bal_placements:
                unplace_all(b_occs, ID[bn]['hh'])
            unplace_all(r_occs, a_rota['hh'])

        if best_combo:
            rd, r_occs, bal_placements = best_combo
            place_all(r_occs, a_rota['hh'])
            rel_r = r_occs[0][1] if r_occs else None
            plano[rota_n] = (rd, rel_r)
            placed_occs[rota_n] = r_occs

            for bn, bd, b_occs in bal_placements:
                place_all(b_occs, ID[bn]['hh'])
                rel_b = b_occs[0][1] if b_occs else None
                plano[bn] = (bd, rel_b)
                placed_occs[bn] = b_occs

            print(f"PAR {rota_n} → rota {rd}, bals {[(bn, str(bd)) for bn, bd, _ in bal_placements]}, peak {best_combo_peak}")
        else:
            failures.append(f"PAIR {rota_n}")
            print(f"FALHA par {rota_n}")

    elif u['type'] == 'rota_solo':
        a = ID[u['n']]
        d, occs, pk = best_slot(a['hh'], a['P'], None, None, INI, INI + td(days=a['P'] - 1))
        if d:
            place_all(occs, a['hh'])
            plano[u['n']] = (d, occs[0][1] if occs else None)
            placed_occs[u['n']] = occs
            print(f"ROTA {u['n']} → {d}, peak {pk}")
        else:
            failures.append(f"ROTA {u['n']}")
            print(f"FALHA rota {u['n']}")

    elif u['type'] == 'bal_solo':
        a = ID[u['n']]
        dia_fixo, par = dia_parada(a)
        d, occs, pk = best_slot(a['hh'], a['P'], dia_fixo, par, INI, INI + td(days=a['P'] - 1))
        if d:
            place_all(occs, a['hh'])
            plano[u['n']] = (d, occs[0][1] if occs else None)
            placed_occs[u['n']] = occs
            print(f"BAL {a['tag']} → {d}, peak {pk}")
        else:
            failures.append(f"BAL {a['tag']}")
            print(f"FALHA bal {a['tag']}")

# === VERIFY ===
print(f"\n=== RESUMO CENÁRIO C3 ===")
print(f"Agendadas: {len(plano)} de {len(ATV)}")
print(f"Falhas: {len(failures)}")
for f in failures:
    print(f"  {f}")

# Weekly check
pico = max(hh_sem.values()) if hh_sem else 0
acima = sorted([(w, v) for w, v in hh_sem.items() if v > CAP_SEM + 0.01])
print(f"\nSemanas totais com dados: {len([v for v in hh_sem.values() if v > 0])}")
print(f"Pico: {pico} HH")
print(f"Semanas acima de 35 HH: {len(acima)}")
for w, v in acima[:20]:
    d = INI + td(days=w * 7)
    y, wk, _ = d.isocalendar()
    print(f"  {y}-S{wk:02d}: {v} HH")

# Day check
dacima = [(d, v) for d, v in hh_dia.items() if v > CAP_DIA + 0.01]
print(f"Dias acima de 7 HH: {len(dacima)}")

# Dia de parada
ok_p = tot_p = 0
for a in balancas:
    if a['n'] not in placed_occs:
        continue
    df, par = dia_parada(a)
    if df is None:
        continue
    for d, _ in placed_occs[a['n']]:
        tot_p += 1
        if d.isoweekday() == df and (par is None or d.isocalendar()[1] % 2 == par):
            ok_p += 1
        else:
            print(f"  ERRO parada: {a['tag']} esperado={df} par={par} agendado={d} (wd={d.isoweekday()})")
print(f"Dia de parada: {ok_p}/{tot_p}")

# Rota before balança
erros_ord = 0
for a in bal_com_rota:
    if a['n'] not in placed_occs or VINC[a['n']] not in placed_occs:
        continue
    rn = VINC[a['n']]
    b_dates = sorted(d for d, _ in placed_occs[a['n']])
    r_dates = sorted(d for d, _ in placed_occs[rn])
    for bd in b_dates:
        # Find closest preceding rota date
        prev_r = [rd for rd in r_dates if rd <= bd]
        if prev_r:
            gap = (bd - prev_r[-1]).days
            if gap < 10:
                erros_ord += 1
                print(f"  ERRO ordem: {a['tag']} bal={bd} rota={prev_r[-1]} gap={gap}")
print(f"Erros de ordem rota→balança: {erros_ord}")

# Certificate
cert_viol = 0
for bn in VINC:
    if bn not in placed_occs or VINC[bn] not in placed_occs:
        continue
    rn = VINC[bn]
    b_dates = sorted(d for d, _ in placed_occs[bn])
    r_dates = sorted(d for d, _ in placed_occs[rn])
    for bd in b_dates:
        ok = any(rd + td(days=10) <= bd <= rd + td(days=VALIDADE_CERT) for rd in r_dates)
        if not ok and ID[rn]['ult']:
            if bd <= ID[rn]['ult'] + td(days=VALIDADE_CERT):
                ok = True
        if not ok:
            cert_viol += 1
            print(f"  CERT: {ID[bn]['tag']} bal={bd}")
print(f"Violações de certificado: {cert_viol}")

# Feriados
fer = sum(1 for n, occs in placed_occs.items() for d, _ in occs if d in FERIADOS)
print(f"Em feriado: {fer}")

# Gaps rota→balança
gaps = []
for a in bal_com_rota:
    if a['n'] in plano and VINC[a['n']] in plano:
        gap = (plano[a['n']][0] - plano[VINC[a['n']]][0]).days
        gaps.append(gap)
if gaps:
    p10 = sum(1 for g in gaps if g >= 10)
    print(f"Preferência 10 dias: {p10}/{len(gaps)}, min={min(gaps)}, max={max(gaps)}, média={sum(gaps)/len(gaps):.0f}")

# 1st cycle span
if plano:
    datas = sorted(d for d, _ in plano.values())
    n_sem_1 = (seg(datas[-1]) - seg(datas[0])).days // 7 + 1
    print(f"\n1º ciclo: {datas[0]} a {datas[-1]} ({n_sem_1} semanas)")

# === OUTPUT CSV ===
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cenario_C3.csv')
rows = []
for a in ATV:
    if a['n'] not in plano:
        continue
    d, rel = plano[a['n']]
    dia_fixo, par = dia_parada(a) if a['t'] == 'B' else (None, None)
    rota = VINC.get(a['n'], '') if a['t'] == 'B' else ''
    rota_na = tr(BAL[a['n']].get('Rota dos pesos')) if a['t'] == 'B' and a['n'] in BAL else ''
    if a['t'] == 'B' and rota_na and rota_na.upper() == 'NA':
        rota = 'NA'

    y, w, _ = d.isocalendar()
    sem_iso = f"{y}-S{w:02d}"
    ideal_txt = tr(BAL[a['n']].get('Dia de parada ideal')) if a['t'] == 'B' and a['n'] in BAL else ''
    atende = ''
    if dia_fixo is not None:
        atende = 'Sim' if d.isoweekday() == dia_fixo and (par is None or d.isocalendar()[1] % 2 == par) else 'Não'
    elif a['t'] == 'R':
        atende = 'NA (rota)'
    else:
        c_ideal = a['ideal'][0]
        atende = 'Livre' if c_ideal == 'livre' else ('Ambíguo' if c_ideal == 'ambiguo' else '')

    base_ciclo = d - td(days=a['P'])
    obs_parts = []
    if a['hh'] > 7:
        obs_parts.append("14 HH: campo + relatório")
    if a['t'] == 'B' and a['n'] in VINC and VINC[a['n']] in plano:
        rd = plano[VINC[a['n']]][0]
        obs_parts.append(f"rota em {rd}, gap {(d - rd).days}d")

    rows.append({
        'Asset Number': a['n'],
        'Tipo': 'Rota de pesos' if a['t'] == 'R' else 'Balança',
        'TAG': a['tag'],
        'Área': a['area'],
        'Diretoria': a['dir'],
        'HH': a['hh'],
        'Período (dias)': a['P'],
        'Rota dos pesos': rota,
        'Data proposta': str(d),
        'Dia proposto': NOMED_OUT.get(d.isoweekday(), ''),
        'Semana ISO': sem_iso,
        'Dia ideal': ideal_txt or '',
        'Atende dia ideal': atende,
        'Observação': '; '.join(obs_parts),
        'Base do ciclo (sistema)': str(base_ciclo),
        'Data do relatório (op. 2)': str(rel) if rel else '',
        'Último Serviço sugerido': str(base_ciclo),
    })

fields = list(rows[0].keys())
with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fields, delimiter=';')
    w.writeheader()
    w.writerows(sorted(rows, key=lambda r: r['Data proposta']))

print(f"\nCSV gravado: {OUT}")
print(f"Total: {len(rows)} atividades")
