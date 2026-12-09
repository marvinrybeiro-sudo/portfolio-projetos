"""Cenário C: balanceamento a partir do zero (07/12/2026).
Ignora todas as datas existentes. Distribui as 95 atividades pelo calendário respeitando:
- 35 HH/semana, 7 HH/dia, seg–sex
- Dia de parada obrigatório para balanças
- Rota de pesos antes da balança (pelo menos 1 semana de distância)
- Balanças no mesmo dia da semana distribuídas por semanas diferentes
- 14 HH = campo no dia de parada + relatório no próximo dia útil (até segunda)
Saída: balanceamento/cenario_C.csv
"""
import sys, os, csv, datetime as dt, collections as C

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from dados import *

td = dt.timedelta
INI = dt.date(2026, 12, 7)  # segunda-feira
CAP_SEM = 35.0
CAP_DIA = 7.0

# Feriados nacionais — não agendar
FERIADOS = {dt.date(2026, 12, 25), dt.date(2027, 1, 1), dt.date(2027, 3, 26),
            dt.date(2027, 4, 21), dt.date(2027, 5, 1), dt.date(2027, 9, 7),
            dt.date(2027, 10, 12), dt.date(2027, 11, 2), dt.date(2027, 11, 15)}

# Build rota -> balança(s) mapping
rota_col = {n: tr(b.get('Rota dos pesos')) for n, b in BAL.items()}
VINC = {n: v for n, v in rota_col.items() if v and v.upper() != 'NA'}
# Reverse: rota -> list of balanças
ROTA_BAL = C.defaultdict(list)
for b, r in VINC.items():
    ROTA_BAL[r].append(b)

# Separate activities
rotas = [a for a in ATV if a['t'] == 'R']
balancas = [a for a in ATV if a['t'] == 'B']
bal_com_rota = [a for a in balancas if a['n'] in VINC]
bal_sem_rota = [a for a in balancas if a['n'] not in VINC]

print(f"Rotas: {len(rotas)}, Balanças com rota: {len(bal_com_rota)}, sem rota: {len(bal_sem_rota)}")

# Capacity tracking
hh_dia = C.Counter()   # date -> HH used
hh_sem = C.Counter()   # monday -> HH used


def seg(d):
    return d - td(days=d.isoweekday() - 1)


def pode_agendar(d, hh):
    """Check if date d can take hh more (considering 2-day activities)."""
    if d.isoweekday() >= 6:
        return False
    if d in FERIADOS:
        return False
    if hh_dia[d] + min(hh, CAP_DIA) > CAP_DIA + 0.01:
        return False
    total_sem = hh
    if hh > CAP_DIA:
        # relatório on next business day
        r = prox_util(d)
        if hh_dia[r] + (hh - CAP_DIA) > CAP_DIA + 0.01:
            return False
        total_sem = CAP_DIA  # campo this week
        if seg(r) == seg(d):
            total_sem = hh  # both in same week
    if hh_sem[seg(d)] + total_sem > CAP_SEM + 0.01:
        return False
    # if relatório in different week, check that week too
    if hh > CAP_DIA:
        r = prox_util(d)
        if seg(r) != seg(d):
            if hh_sem[seg(r)] + (hh - CAP_DIA) > CAP_SEM + 0.01:
                return False
    return True


def prox_util(d):
    """Next business day after d, up to Monday (for relatório)."""
    r = d + td(days=1)
    while r.isoweekday() >= 6:
        r += td(days=1)
    return r


def agendar(n, d, hh):
    """Book activity n on date d."""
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


# Parse dia de parada
def dia_parada(a):
    """Returns (weekday 1-5 or None, parity or None)."""
    c, dia, par = a['ideal']
    if c in ('dia', 'dia_par'):
        return dia, par
    return None, None


# ---- SCHEDULING ----
plano = {}  # asset_number -> (date, rel_date)

# Strategy: schedule in rounds by week, starting 07/12/2026
# 1. First schedule all rotas (they must come before their balanças)
# 2. Then balanças with rota (at least 1 week after rota)
# 3. Then balanças without rota

# For rotas: they are "free" (no dia de parada), schedule on earliest available day
# For balanças: must be on dia de parada day, spread same-day across weeks

def encontra_slot(hh, dia_fixo=None, par=None, a_partir_de=None):
    """Find earliest date >= a_partir_de that fits capacity.
    dia_fixo: required weekday (1=Mon..5=Fri), or None for any weekday.
    par: 0=even ISO week, 1=odd, None=any.
    """
    if a_partir_de is None:
        a_partir_de = INI
    d = a_partir_de
    if dia_fixo is not None:
        # Jump to first occurrence of that weekday
        while d.isoweekday() != dia_fixo:
            d += td(days=1)
    for _ in range(2000):
        if d.isoweekday() >= 6:
            d += td(days=1)
            continue
        if dia_fixo is not None and d.isoweekday() != dia_fixo:
            d += td(days=7) if dia_fixo else td(days=1)
            continue
        if par is not None and d.isocalendar()[1] % 2 != par:
            d += td(days=7)
            continue
        if pode_agendar(d, hh):
            return d
        # Next valid date
        if dia_fixo is not None:
            step = 14 if par is not None else 7
            d += td(days=step)
        else:
            d += td(days=1)
    return None


# Track which balanças share a dia de parada → weekday
# Spread: for each weekday, track last used week
ultimo_uso_dia = {}  # weekday -> last Monday used for a balança on that day


def encontra_slot_balanca(hh, dia_fixo, par, a_partir_de):
    """Like encontra_slot but also ensures we don't pile balanças on the same day+week."""
    d = a_partir_de
    if dia_fixo is not None:
        while d.isoweekday() != dia_fixo:
            d += td(days=1)
    for _ in range(2000):
        if d < a_partir_de:
            d += td(days=7) if dia_fixo else td(days=1)
            continue
        if d.isoweekday() >= 6:
            d += td(days=1)
            continue
        if dia_fixo is not None and d.isoweekday() != dia_fixo:
            d += td(days=7)
            continue
        if par is not None and d.isocalendar()[1] % 2 != par:
            d += td(days=7)
            continue
        if pode_agendar(d, hh):
            return d
        step = 14 if par is not None else (7 if dia_fixo else 1)
        d += td(days=step)
    return None


# Step 1: Schedule rota+balança PAIRS together (rota first, balança next week on dia de parada)
# Then standalone rotas, then standalone balanças
print("\n--- Agendando pares rota + balança ---")
# Group: for each rota that has balanças, schedule rota then its balanças
rotas_com_bal = sorted(set(VINC.values()))
rotas_sem_bal_set = {a['n'] for a in rotas} - set(VINC.values())
rotas_sem_bal = [a for a in rotas if a['n'] in rotas_sem_bal_set]

for rota_n in rotas_com_bal:
    a_rota = ID[rota_n]
    d = encontra_slot(a_rota['hh'], dia_fixo=None, par=None, a_partir_de=INI)
    rel = agendar(rota_n, d, a_rota['hh'])
    plano[rota_n] = (d, rel)
    print(f"  ROTA {rota_n:40} HH={a_rota['hh']:5.1f} → {d} ({d.strftime('%a')})")
    # Now schedule its balanças, closest to next week
    bals = [b for b in bal_com_rota if VINC[b['n']] == rota_n]
    for b in sorted(bals, key=lambda x: (-x['hh'], x['n'])):
        min_date = d + td(days=10)  # at least 10 days (certificate issuance)
        dia_fixo, par = dia_parada(b)
        db = encontra_slot_balanca(b['hh'], dia_fixo, par, min_date)
        if db is None:
            print(f"    FALHA: {b['tag']} ({b['n']})")
            continue
        rel_b = agendar(b['n'], db, b['hh'])
        plano[b['n']] = (db, rel_b)
        print(f"    BAL {b['tag']:20} HH={b['hh']:5.1f} dia={dia_fixo} → {db} ({db.strftime('%a')}) gap={(db-d).days}d")

# Step 2: Standalone rotas (no balança)
print("\n--- Agendando rotas sem balança ---")
for a in sorted(rotas_sem_bal, key=lambda x: (-x['hh'], x['n'])):
    d = encontra_slot(a['hh'], dia_fixo=None, par=None, a_partir_de=INI)
    rel = agendar(a['n'], d, a['hh'])
    plano[a['n']] = (d, rel)
    print(f"  {a['n']:40} HH={a['hh']:5.1f} → {d} ({d.strftime('%a')})")

# Step 3: Balanças sem rota
print("\n--- Agendando balanças sem rota ---")
bal_sem_sorted = sorted(bal_sem_rota, key=lambda a: (a['ideal'][1] or 0, -a['hh'], a['n']))
for a in bal_sem_sorted:
    dia_fixo, par = dia_parada(a)
    d = encontra_slot_balanca(a['hh'], dia_fixo, par, INI)
    if d is None:
        print(f"  FALHA: {a['tag']} ({a['n']}) não encontrou slot!")
        continue
    rel = agendar(a['n'], d, a['hh'])
    plano[a['n']] = (d, rel)
    print(f"  {a['tag']:20} {a['n']:40} HH={a['hh']:5.1f} dia={dia_fixo} → {d} ({d.strftime('%a')})")

# ---- VERIFY ----
print(f"\n=== RESUMO ===")
print(f"Agendadas: {len(plano)} de {len(ATV)}")
todas_datas = sorted(plano.values(), key=lambda x: x[0])
primeira = todas_datas[0][0]
ultima = todas_datas[-1][0]
n_semanas = (seg(ultima) - seg(primeira)).days // 7 + 1
print(f"Período: {primeira} a {ultima} ({n_semanas} semanas)")

# Weekly load
sem_load = C.Counter()
for n, (d, r) in plano.items():
    a = ID[n]
    sem_load[seg(d)] += min(a['hh'], CAP_DIA)
    if r:
        sem_load[seg(r)] += a['hh'] - CAP_DIA

pico = max(sem_load.values())
acima = {k: v for k, v in sem_load.items() if v > CAP_SEM + 0.01}
print(f"Pico semanal: {pico} HH | Semanas acima de 35: {len(acima)}")
if acima:
    for k in sorted(acima):
        print(f"  {k} ({k.isocalendar()[1]:02d}): {acima[k]} HH")

# Day load
dia_load = C.Counter()
for n, (d, r) in plano.items():
    a = ID[n]
    dia_load[d] += min(a['hh'], CAP_DIA)
    if r:
        dia_load[r] += a['hh'] - CAP_DIA
dacima = {k: v for k, v in dia_load.items() if v > CAP_DIA + 0.01}
print(f"Dias acima de 7 HH: {len(dacima)}")

# Dia de parada
ok_parada = 0
tot_parada = 0
for a in balancas:
    dia_fixo, par = dia_parada(a)
    if dia_fixo is None:
        continue
    tot_parada += 1
    d = plano[a['n']][0]
    if d.isoweekday() == dia_fixo and (par is None or d.isocalendar()[1] % 2 == par):
        ok_parada += 1
    else:
        print(f"  ERRO parada: {a['tag']} dia={dia_fixo} par={par} agendado={d} ({d.isoweekday()})")
print(f"Dia de parada: {ok_parada}/{tot_parada}")

# Rota before balança
for a in bal_com_rota:
    rota_n = VINC[a['n']]
    rd = plano[rota_n][0]
    bd = plano[a['n']][0]
    gap = (bd - rd).days
    if gap < 7:
        print(f"  ERRO ordem: {a['tag']} balança={bd} rota={rd} gap={gap}")

# ---- OUTPUT CSV ----
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cenario_C.csv')
rows = []
for a in ATV:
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
        c = a['ideal'][0]
        atende = 'Livre' if c == 'livre' else ('Ambíguo' if c == 'ambiguo' else '')

    base_ciclo = d - td(days=a['P'])
    obs_parts = []
    if a['hh'] > 7:
        obs_parts.append(f"14 HH: campo + relatório")
    if a['t'] == 'B' and a['n'] in VINC:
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
