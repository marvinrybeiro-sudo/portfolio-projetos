"""Aplica a regra proposta direto na tabela crua REF e compara com o print do BI (DIRETORIA=REFINARIA).
Regra: DIRETORIA = PORTO se AREA contem PORTO; PAE se AREA em (OFICINA CENTRAL, ALMOXERIFADO/ALMOXARIFADO CENTRAL); senao REFINARIA.
Variante 1: com SPOT; Variante 2: sem SPOT. Uso: python -I regra_crua.py <pasta>"""
import sys, os, json
from collections import defaultdict
P = sys.argv[1]
raw = json.load(open(os.path.join(P, 'raw.json'), encoding='utf-8'))
def n(v): return ' '.join(str(v).replace('\xa0', ' ').split()).upper() if v is not None else ''
def num(v):
    try: return float(v)
    except: return 0.0
PRINT = {'2026-01': (863805.25, 84006.72), '2026-02': (996090.04, 92763.43), '2026-03': (998401.00, 97503.25),
         '2026-04': (904504.82, 84090.20), '2026-05': (925445.88, 82475.45), '2026-06': (988897.59, 85529.83),
         '2026-07': (998668.40, 92567.00), '2026-08': (1157275.30, 99996.55), '2026-09': (903471.84, 81476.60),
         '2026-10': (919102.96, 84681.10)}
def dire(a):
    if 'PORTO' in a: return 'PORTO'
    if a in ('OFICINA CENTRAL', 'ALMOXERIFADO CENTRAL', 'ALMOXARIFADO CENTRAL'): return 'PAE'
    return 'REFINARIA'
t = defaultdict(lambda: [0, 0.0, 0.0, 0.0, 0.0])
for r in raw['REF']['rows']:
    m = r['B']['d'][:7]
    if dire(n(r.get('M'))) != 'REFINARIA': continue
    cl = n(r.get('G')); v = num(r.get('Q')); ml = num(r.get('O'))
    t[m][1] += v; t[m][2] += ml
    if cl != 'SPOT': t[m][0] += 1; t[m][3] += v; t[m][4] += ml
br = lambda x: ('{:,.2f}'.format(x)).replace(',', '#').replace('.', ',').replace('#', '.')
print('| Mes | R$ cru c/ SPOT | R$ cru s/ SPOT | R$ print | Dif (s/ SPOT - print) | ml cru s/ SPOT | ml print | Dif |')
print('|---|---:|---:|---:|---:|---:|---:|---:|')
for m in sorted(t):
    pv, pm = PRINT.get(m, (None, None))
    print('| %s | %s | %s | %s | %s | %s | %s | %s |' % (m, br(t[m][1]), br(t[m][3]), br(pv) if pv else '-', br(t[m][3] - pv) if pv else '-',
          br(t[m][4]), br(pm) if pm else '-', br(t[m][4] - pm) if pm else '-'))
