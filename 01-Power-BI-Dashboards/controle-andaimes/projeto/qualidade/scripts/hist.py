"""Totais da carga historica (BD < 2026) por ano x DIRETORIA, convertendo valores gravados como texto ('R$ 7.326,83').
Uso: python -I hist.py <pasta de trabalho com bg.json>"""
import sys, os, re
from collections import defaultdict, Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bd_lib import load_bd, ym
rows, _ = load_bd(os.path.join(sys.argv[1], 'bg.json'))
def brl(v):
    if isinstance(v, (int, float)): return float(v)
    t = re.sub(r'[^0-9,.-]', '', str(v or ''))
    if not t: return 0.0
    return float(t.replace('.', '').replace(',', '.')) if ',' in t else float(t)
t = defaultdict(lambda: [0, 0.0, 0.0]); txt = Counter()
for r in rows:
    m = ym(r['FECHAMENTO'])
    if m >= '2026-01': continue
    k = (m[:4], r['DIRETORIA']); t[k][0] += 1; t[k][1] += brl(r['VALOR TOTAL']); t[k][2] += brl(r['QUANT ML'])
    if isinstance(r['VALOR TOTAL'], str): txt[m] += 1
br = lambda x: ('{:,.2f}'.format(x)).replace(',', '#').replace('.', ',').replace('#', '.')
print('| Ano | DIRETORIA | Linhas | R$ | ml |'); print('|---|---|---:|---:|---:|')
for k in sorted(t, key=str): print('| %s | %s | %d | %s | %s |' % (k[0], k[1], t[k][0], br(t[k][1]), br(t[k][2])))
print('\nVALOR TOTAL gravado como texto por mes:', dict(txt))
