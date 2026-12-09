"""Cenário C2: balanceamento do zero com ciclos espalhados (sem amontoar).
Agenda TODAS as ocorrências de 52 semanas simultaneamente, não apenas o 1º ciclo.
Cada atividade recebe um "offset ideal" dentro do seu período para que as
repetições fiquem naturalmente distribuídas ao longo do ano.

Usa um scheduler greedy em duas fases:
  1. Calcular offset ideal para cada atividade (espaçamento uniforme por período)
  2. Agendar todas as ocorrências (1ª + repetições) de uma vez, respeitando:
     - 35 HH/semana, 7 HH/dia, seg–sex
     - Dia de parada obrigatório para balanças
     - Rota de pesos antes da balança (≥ 10 dias)
     - 14 HH = campo + relatório
Saída: balanceamento/cenario_C2.csv
"""
import sys, os, csv, datetime as dt, collections as C

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from dados import *

td = dt.timedelta
INI = dt.date(2026, 12, 7)
FIM = INI + td(days=365)  # 52 weeks
CAP_SEM = 35.0
CAP_DIA = 7.0
VALIDADE_CERT = 730

FERIADOS = {dt.date(2026, 12, 25), dt.date(2027, 1, 1), dt.date(2027, 3, 26),
            dt.date(2027, 4, 21), dt.date(2027, 5, 1), dt.date(2027, 9, 7),
            dt.date(2027, 10, 12), dt.date(2027, 11, 2), dt.date(2027, 11, 15),
            dt.date(2027, 12, 25), dt.date(2028, 1, 1)}

rota_col = {n: tr(b.get('Rota dos pesos')) for n, b in BAL.items()}
VINC = {n: v for n, v in rota_col.items() if v and v.upper() != 'NA'}
ROTA_BAL = C.defaultdict(list)
for b, r in VINC.items():
    ROTA_BAL[r].append(b)

rotas = [a for a in ATV if a['t'] == 'R']
balancas = [a for a in ATV if a['t'] == 'B']
bal_com_rota = [a for a in balancas if a['n'] in VINC]
bal_sem_rota = [a for a in balancas if a['n'] not in VINC]

# --- Capacity ---
hh_dia = C.Counter()
hh_sem = C.Counter()

def seg(d):
    return d - td(days=d.isoweekday() - 1)

def eh_util(d):
    return d.isoweekday() <= 5 and d not in FERIADOS

def prox_util(d):
    r = d + td(days=1)
    while not eh_util(r):
        r += td(days=1)
    return r

def pode_agendar(d, hh):
    if not eh_util(d):
        return False
    campo_hh = min(hh, CAP_DIA)
    if hh_dia[d] + campo_hh > CAP_DIA + 0.01:
        return False
    sem_hh = campo_hh
    if hh > CAP_DIA:
        rel = prox_util(d)
        rel_hh = hh - CAP_DIA
        if hh_dia[rel] + rel_hh > CAP_DIA + 0.01:
            return False
        if seg(rel) == seg(d):
            sem_hh = hh
        else:
            if hh_sem[seg(rel)] + rel_hh > CAP_SEM + 0.01:
                return False
    if hh_sem[seg(d)] + sem_hh > CAP_SEM + 0.01:
        return False
    return True

def agendar(d, hh):
    campo_hh = min(hh, CAP_DIA)
    hh_dia[d] += campo_hh
    hh_sem[seg(d)] += campo_hh
    rel_date = None
    if hh > CAP_DIA:
        rel_date = prox_util(d)
        rel_hh = hh - CAP_DIA
        hh_dia[rel_date] += rel_hh
        hh_sem[seg(rel_date)] += rel_hh
    return rel_date

def dia_parada(a):
    c, dia, par = a['ideal']
    if c in ('dia', 'dia_par'):
        return dia, par
    return None, None

def encontra_slot(hh, dia_fixo=None, par=None, a_partir_de=None, alvo=None, limite=None):
    """Find closest valid date to alvo, >= a_partir_de, <= limite."""
    if a_partir_de is None:
        a_partir_de = INI
    if alvo is None:
        alvo = a_partir_de
    if alvo < a_partir_de:
        alvo = a_partir_de
    if limite is None:
        limite = alvo + td(days=365)

    candidates = []
    if dia_fixo is not None:
        step = 14 if par is not None else 7
        d = a_partir_de
        while d.isoweekday() != dia_fixo:
            d += td(days=1)
        if par is not None:
            while d.isocalendar()[1] % 2 != par:
                d += td(days=7)
        while d <= limite:
            if d >= a_partir_de:
                candidates.append(d)
            d += td(days=step)
    else:
        d = a_partir_de
        while d <= limite:
            if eh_util(d):
                candidates.append(d)
            d += td(days=1)

    candidates.sort(key=lambda d: abs((d - alvo).days))
    for d in candidates:
        if pode_agendar(d, hh):
            return d
    return None


# === STRATEGY ===
# Build scheduling units: pair (rota+balanças), solo rota, solo balança
# Each unit gets an ideal offset within its period.
# Then we generate ALL occurrences within 52 weeks and schedule them chronologically.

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

# Group by period and assign ideal offsets (days from INI)
by_period = C.defaultdict(list)
for u in units:
    by_period[u['P']].append(u)

for p, group in sorted(by_period.items()):
    # Sort deterministically: heavier first, then by name
    def sk(u):
        n = u.get('rota', u.get('n'))
        return (-ID[n]['hh'], n)
    group.sort(key=sk)
    spacing = p / len(group)
    for i, u in enumerate(group):
        u['offset'] = round(i * spacing)  # days into the period
    print(f"Período {p}: {len(group)} unidades, espaçamento {spacing:.1f} dias")

# Generate all occurrences within 52 weeks
# An "occurrence" = (target_date, unit, cycle_number)
occurrences = []
for u in units:
    P = u['P']
    offset = u['offset']
    c = 0
    while True:
        target = INI + td(days=offset + P * c)
        if target > FIM:
            break
        occurrences.append((target, u, c))
        c += 1

# Sort by target date
occurrences.sort(key=lambda x: x[0])
print(f"\nTotal de ocorrências em 52 semanas: {len(occurrences)}")

# === SCHEDULE ===
# plano_all[asset_number] = list of (cycle, date, rel_date)
plano_all = C.defaultdict(list)

for target, u, cycle in occurrences:
    if u['type'] == 'pair':
        rota_n = u['rota']
        a_rota = ID[rota_n]
        # Schedule rota near target
        d = encontra_slot(a_rota['hh'], dia_fixo=None, par=None,
                          a_partir_de=INI, alvo=target,
                          limite=target + td(days=u['P'] // 2))
        if d is None:
            print(f"FALHA rota {rota_n} ciclo {cycle} alvo {target}")
            continue
        rel = agendar(d, a_rota['hh'])
        plano_all[rota_n].append((cycle, d, rel))

        # Schedule its balanças
        for bn in u['bals']:
            b = ID[bn]
            min_date = d + td(days=10)
            bal_alvo = d + td(days=14)
            dia_fixo, par = dia_parada(b)
            db = encontra_slot(b['hh'], dia_fixo, par,
                               a_partir_de=min_date, alvo=bal_alvo,
                               limite=target + td(days=u['P'] // 2))
            if db is None:
                # Relax limit
                db = encontra_slot(b['hh'], dia_fixo, par,
                                   a_partir_de=min_date, alvo=bal_alvo,
                                   limite=target + td(days=u['P']))
            if db is None:
                print(f"FALHA bal {b['tag']} ciclo {cycle}")
                continue
            rel_b = agendar(db, b['hh'])
            plano_all[bn].append((cycle, db, rel_b))

    elif u['type'] == 'rota_solo':
        a = ID[u['n']]
        d = encontra_slot(a['hh'], dia_fixo=None, par=None,
                          a_partir_de=INI, alvo=target,
                          limite=target + td(days=u['P'] // 2))
        if d is None:
            d = encontra_slot(a['hh'], dia_fixo=None, par=None,
                              a_partir_de=INI, alvo=target,
                              limite=target + td(days=u['P']))
        if d is None:
            print(f"FALHA rota_solo {u['n']} ciclo {cycle}")
            continue
        rel = agendar(d, a['hh'])
        plano_all[u['n']].append((cycle, d, rel))

    elif u['type'] == 'bal_solo':
        a = ID[u['n']]
        dia_fixo, par = dia_parada(a)
        d = encontra_slot(a['hh'], dia_fixo, par,
                          a_partir_de=INI, alvo=target,
                          limite=target + td(days=u['P'] // 2))
        if d is None:
            d = encontra_slot(a['hh'], dia_fixo, par,
                              a_partir_de=INI, alvo=target,
                              limite=target + td(days=u['P']))
        if d is None:
            print(f"FALHA bal_solo {a['tag']} ciclo {cycle}")
            continue
        rel = agendar(d, a['hh'])
        plano_all[u['n']].append((cycle, d, rel))

# === VERIFY ===
# Extract first cycle (cycle 0) for the CSV
plano = {}
for n, occs in plano_all.items():
    c0 = [o for o in occs if o[0] == 0]
    if c0:
        plano[n] = (c0[0][1], c0[0][2])

print(f"\n=== RESUMO ===")
print(f"Agendadas (1º ciclo): {len(plano)} de {len(ATV)}")
if plano:
    todas_datas = sorted(plano.values(), key=lambda x: x[0])
    primeira = todas_datas[0][0]
    ultima = todas_datas[-1][0]
    n_semanas_1 = (seg(ultima) - seg(primeira)).days // 7 + 1
    print(f"1º ciclo: {primeira} a {ultima} ({n_semanas_1} semanas)")

# Weekly load over all scheduled (the real picture)
print(f"\n=== CARGA SEMANAL (52 SEMANAS, TODAS AS OCORRÊNCIAS) ===")
sem_load = C.Counter()
for n, occs in plano_all.items():
    a = ID[n]
    for _, d, r in occs:
        sem_load[seg(d)] += min(a['hh'], CAP_DIA)
        if r:
            sem_load[seg(r)] += a['hh'] - CAP_DIA

pico = max(sem_load.values()) if sem_load else 0
acima = sorted([(k, v) for k, v in sem_load.items() if v > CAP_SEM + 0.01])
print(f"Pico: {pico} HH | Semanas acima de 35: {len(acima)}")
for k, v in acima:
    y, w, _ = k.isocalendar()
    print(f"  {y}-S{w:02d} ({k}): {v} HH")

# Day load
dacima = sum(1 for d, v in hh_dia.items() if v > CAP_DIA + 0.01)
print(f"Dias acima de 7 HH: {dacima}")

# Dia de parada
ok_p = tot_p = 0
for a in balancas:
    for _, d, _ in plano_all.get(a['n'], []):
        df, par = dia_parada(a)
        if df is None:
            continue
        tot_p += 1
        if d.isoweekday() == df and (par is None or d.isocalendar()[1] % 2 == par):
            ok_p += 1
        else:
            print(f"  ERRO parada: {a['tag']} ciclo dia={df} par={par} agendado={d}")
print(f"Dia de parada (todas as ocorrências): {ok_p}/{tot_p}")

# Rota before balança
erros = 0
for a in bal_com_rota:
    rota_n = VINC[a['n']]
    for cycle, bd, _ in plano_all.get(a['n'], []):
        r_occs = [o for o in plano_all.get(rota_n, []) if o[0] == cycle]
        if r_occs:
            rd = r_occs[0][1]
            if (bd - rd).days < 10:
                print(f"  ERRO ordem ciclo {cycle}: {a['tag']} bal={bd} rota={rd} gap={(bd-rd).days}")
                erros += 1
print(f"Erros de ordem: {erros}")

# Feriados
fer = sum(1 for n, occs in plano_all.items() for _, d, _ in occs if d in FERIADOS)
print(f"Em feriado: {fer}")

# Certificate check
cert_viol = 0
for bn in VINC:
    rota_n = VINC[bn]
    bal_dates = sorted(d for _, d, _ in plano_all.get(bn, []))
    rota_dates = sorted(d for _, d, _ in plano_all.get(rota_n, []))
    if not rota_dates:
        continue
    for bd in bal_dates:
        ok = any(rd + td(days=10) <= bd <= rd + td(days=VALIDADE_CERT) for rd in rota_dates)
        if not ok and ID[rota_n]['ult']:
            if bd <= ID[rota_n]['ult'] + td(days=VALIDADE_CERT):
                ok = True
        if not ok:
            cert_viol += 1
print(f"Violações de certificado (52 sem): {cert_viol}")

# Preference: 10+ day gap
gaps = []
for a in bal_com_rota:
    rota_n = VINC[a['n']]
    for cycle, bd, _ in plano_all.get(a['n'], []):
        r_occs = [o for o in plano_all.get(rota_n, []) if o[0] == cycle]
        if r_occs:
            gaps.append((bd - r_occs[0][1]).days)
p10 = sum(1 for g in gaps if g >= 10)
print(f"Preferência 10 dias: {p10}/{len(gaps)}")
if gaps:
    print(f"Gaps: min={min(gaps)}, max={max(gaps)}, média={sum(gaps)/len(gaps):.0f}")

# === EXTENDED CHECK: 3 CYCLES via cadence from 1st date ===
print(f"\n=== PROJEÇÃO 3 CICLOS (pela cadência da 1ª data) ===")
FIM3 = INI + td(days=3 * max(a['P'] for a in ATV) + 30)
sem3 = C.Counter()
for n, (d0, _) in plano.items():
    a = ID[n]
    d = d0
    c = 0
    while d <= FIM3:
        sem3[seg(d)] += min(a['hh'], CAP_DIA)
        if a['hh'] > CAP_DIA:
            r = prox_util(d)
            sem3[seg(r)] += a['hh'] - CAP_DIA
        c += 1
        d = d0 + td(days=a['P'] * c)
pico3 = max(sem3.values()) if sem3 else 0
acima3 = [(k, v) for k, v in sem3.items() if v > CAP_SEM + 0.01]
print(f"Pico: {pico3} HH | Semanas acima de 35: {len(acima3)}")

# === OUTPUT CSV (1st cycle only) ===
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cenario_C2.csv')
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
        'Último serviço': str(a['ult']),
        'Data atual (Próx. Serviço)': str(a['prox']),
        'Situação em 06/11': '',
        'Data proposta': str(d),
        'Dia proposto': NOMED.get(d.isoweekday(), ''),
        'Semana ISO': sem_iso,
        'Deslocamento (semanas)': '',
        'Dia ideal': ideal_txt or '',
        'Atende dia ideal': atende,
        'Certificado válido até': '',
        'Observação': '; '.join(obs_parts),
        'Interpretação do dia': '',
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
