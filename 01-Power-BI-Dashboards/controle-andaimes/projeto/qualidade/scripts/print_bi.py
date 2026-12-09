"""Reproduz os numeros do print do BI atual (DIRETORIA=REFINARIA, 2026) a partir da aba BD.
Uso: python -I print_bi.py <pasta de trabalho com bg.json>"""
import sys, os
from collections import defaultdict, Counter
P = sys.argv[1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bd_lib import load_bd, ym, num
rows, _ = load_bd(os.path.join(P, 'bg.json'))
ref = [r for r in rows if r['DIRETORIA'] == 'REFINARIA' and ym(r['FECHAMENTO']) >= '2026-01']
PRINT = {'2026-01': (863805.25, 84006.72), '2026-02': (996090.04, 92763.43), '2026-03': (998401.00, 97503.25),
         '2026-04': (904504.82, 84090.20), '2026-05': (925445.88, 82475.45), '2026-06': (988897.59, 85529.83),
         '2026-07': (998668.40, 92567.00), '2026-08': (1157275.30, 99996.55), '2026-09': (903471.84, 81476.60),
         '2026-10': (919102.96, 84681.10)}
m = defaultdict(lambda: [0, 0.0, 0.0])
for r in ref:
    k = ym(r['FECHAMENTO']); m[k][0] += 1; m[k][1] += num(r['VALOR TOTAL']); m[k][2] += num(r['QUANT ML'])
print('| Mes | Linhas | Valor BD | Valor print | Dif | ml BD | ml print | Dif |')
for k in sorted(m):
    pv, pm = PRINT.get(k, (None, None))
    print('|', k, '|', m[k][0], '|', '%.2f' % m[k][1], '|', pv, '|', '%.2f' % (m[k][1] - pv) if pv else '-', '|', '%.2f' % m[k][2], '|', pm, '|', '%.2f' % (m[k][2] - pm) if pm else '-', '|')
out = [r for r in ref if ym(r['FECHAMENTO']) == '2026-10']
print('\nOut/2026 REFINARIA: linhas', len(out), 'valor %.2f' % sum(num(r['VALOR TOTAL']) for r in out), 'ml %.2f' % sum(num(r['QUANT ML']) for r in out))
def s(v): return ' '.join(str(v).split()).upper() if v is not None else ''
print('distintos: OS', len({r['OS'] for r in out if r['OS'] is not None}), '| TAG', len({s(r['TAG']) for r in out}), '| WO', len({s(r['WO']) for r in out if r['WO']}),
      '| OS vazia', sum(1 for r in out if r['OS'] is None), '| linhas com ml>0', sum(1 for r in out if num(r['QUANT ML']) > 0))
for col in ('TIPO', 'C.C'):
    t = defaultdict(float); n = Counter()
    for r in out: t[r[col]] += num(r['VALOR TOTAL']); n[r[col]] += 1
    print('\nOut/2026 REFINARIA por', col)
    for k, v in sorted(t.items(), key=lambda x: -x[1]): print('  %-45s %4d %12.2f' % (k, n[k], v))
