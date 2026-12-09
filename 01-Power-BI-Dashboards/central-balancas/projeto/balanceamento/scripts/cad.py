"""Sensibilidade: atrasada executada uma vez e a cadência original mantida (regra do BI), em vez de a série recomeçar da data planejada.
Uso: cad.py <X> <iter> <seed>. A atrasada vira item avulso + série ancorada na 1ª data de cadência >= referência."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modelo
from otim import *

GRANDE = 10 ** 6
novos = []
mapa = {}
for k, it in enumerate(ITENS):
    if it['atras']:
        um = dict(it, P=GRANDE, id=it['id'] + '#avulsa')
        p = it['prox']
        ref = d2i(REF)
        while p < ref:
            p += it['P']
        s = dict(it, id=it['id'] + '#serie', atras=False, venc=False, prox=p, lim=p + 10000)
        mapa[k] = (len(novos), len(novos) + 1)
        novos.extend([um, s])
    else:
        mapa[k] = (len(novos), None)
        novos.append(it)
novos_pares = []
for r, b, V in PARES:
    r0 = mapa[r][0]        # avulsa da rota atrasada, ou a própria rota
    for b_ in mapa[b]:
        if b_ is not None:
            novos_pares.append((r0, b_, V))
ITENS[:] = novos
PARES[:] = novos_pares
PARES_DE.clear()
for j, (r, b, v) in enumerate(PARES):
    PARES_DE[r].append(j)
    PARES_DE[b].append(j)
LATE[:] = [k for k, it in enumerate(ITENS) if it['atras']]
X, iters, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
A, c = resolve((3, 0.5, 1, 0.02, 0.2, 5), X, iters, seed)
m = medir(A)
print('CAD X', X, 'seed', seed, 'custo', round(c, 1), {k: v for k, v in m.items() if k not in ('passa',)}, 'passa', len(m['passa']))
