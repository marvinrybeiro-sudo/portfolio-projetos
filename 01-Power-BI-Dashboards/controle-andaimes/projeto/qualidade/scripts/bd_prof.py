"""Perfil da aba BD (Base geral) por mes de FECHAMENTO e dominios de 2026. Uso: python -I bd_prof.py <pasta de trabalho com bg.json>"""
import sys, os
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bd_lib import *
rows, d = load_bd(os.path.join(sys.argv[1], 'bg.json'))
print('linhas BD', len(rows))
# por mes FECHAMENTO
m = defaultdict(lambda: [0, 0.0, 0.0])
for r in rows:
    k = ym(r['FECHAMENTO']); m[k][0] += 1; m[k][1] += num(r['VALOR TOTAL']); m[k][2] += num(r['QUANT ML'])
for k in sorted(m): print(k, m[k][0], round(m[k][1], 2), round(m[k][2], 2))
# A vs B
diff = sum(1 for r in rows if r['FECHAMENTO'] != r['DATA BASE']); print('FECHAMENTO != DATA BASE', diff)
ex = [r for r in rows if r['FECHAMENTO'] != r['DATA BASE']][:5]
for r in ex: print('  ', r['_row'], r['FECHAMENTO'], r['DATA BASE'])
# 2026 dominios
r26 = [r for r in rows if ym(r['FECHAMENTO']) >= '2026-01']
print('2026 linhas', len(r26), 'faixa linhas', r26[0]['_row'], r26[-1]['_row'])
for c in ['TIPO', 'DIRETORIA', 'CARACTERISTICAS', 'MAPEAMENTO', 'AREA2_F', 'DIA SEMANA', 'VALOR ML']:
    print(c, Counter(r[c] for r in r26).most_common(25))
print('OS tipos', Counter(type(r['OS']).__name__ for r in r26), 'OS min/max', min((r['OS'] for r in r26 if isinstance(r['OS'], float)), default=None), max((r['OS'] for r in r26 if isinstance(r['OS'], float)), default=None))
print('OS-DIR preenchido 2026', sum(1 for r in r26 if r['OS-DIRETORIA']))
print('C.C top', Counter(r['C.C'] for r in r26).most_common(60))
print('G==H', sum(1 for r in r26 if r['AREA2_G'] == r['C.C']), 'of', len(r26))
# Por mes 2026 x DIRETORIA
md = defaultdict(lambda: [0, 0.0, 0.0])
for r in r26:
    k = (ym(r['FECHAMENTO']), r['DIRETORIA']); md[k][0] += 1; md[k][1] += num(r['VALOR TOTAL']); md[k][2] += num(r['QUANT ML'])
for k in sorted(md, key=str): print(k, md[k][0], round(md[k][1], 2), round(md[k][2], 2))
# faixas de linhas por mes (blocos colados)
blk = defaultdict(list)
for r in r26: blk[ym(r['FECHAMENTO'])].append(r['_row'])
for k in sorted(blk): print('bloco', k, min(blk[k]), max(blk[k]), len(blk[k]))
