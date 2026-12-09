"""Mostra onde a tentativa de zerar em S03 estoura. Uso: s03.py <res.json>"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modelo import *

r = json.load(open(sys.argv[1], encoding='utf8'))
A = r['A']
L = C.Counter()
det = C.defaultdict(list)
for it in ITENS:
    for x in serie(A[it['id']], it['P'], 100 * 7):
        L[x // 7] += it['hh']
        det[x // 7].append((it['rotulo'][:18], it['hh'], it['P']))
print('semanas acima:', [(w, fs(iso(i2d(w * 7))), L[w]) for w in sorted(L) if L[w] > 39])
print('carga 0-24', [L[w] for w in range(25)])
print('soma 0-10', sum(L[w] for w in range(11)))
ac = [w for w in sorted(L) if L[w] > 39]
if ac:
    print(det[ac[0]])
print('vio', r['m']['vio'])
