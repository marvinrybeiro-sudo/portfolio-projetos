"""Prova aritmética: zerar as atrasadas até 2027-S03 exige 427 HH em 11 semanas de 39 HH (sobra 2 HH).
Sem passar da Próx. Serviço, todo item atrasado ou com Próx. até S03 tem de caber nessas semanas.
Itens múltiplos de 3,5 HH deixam resto: cada semana perde pelo menos o que sobra módulo 3,5. Mede a perda mínima por programação dinâmica."""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modelo import *

W = 11
req = [it for it in ITENS if it['atras'] or it['prox'] // 7 < W]
tot = sum(it['hh'] for it in req)
print('Itens obrigatórios até S03:', len(req), 'HH', tot, 'capacidade', W * 39, 'sobra', W * 39 - tot)
mult = [it for it in req if abs(it['hh'] / 3.5 - round(it['hh'] / 3.5)) < 1e-9]
nao = [it for it in req if abs(it['hh'] / 3.5 - round(it['hh'] / 3.5)) >= 1e-9]
print('Múltiplos de 3,5:', len(mult), 'HH', sum(i['hh'] for i in mult))
print('Não múltiplos:', [(i['rotulo'][:24], i['hh']) for i in nao])


def perda(s):
    r = 39 - s
    if r < 0:
        return None
    return round(r % 3.5, 3)


# DP: partição dos não múltiplos em semanas; semana sem nenhum perde 0,5
vals = [i['hh'] for i in nao]
n = len(vals)
soma = [0.0] * (1 << n)
for m in range(1, 1 << n):
    b = (m & -m)
    soma[m] = soma[m ^ b] + vals[b.bit_length() - 1]
best = {0: (0, 0.0)}   # máscara -> (semanas usadas, perda) só guarda a menor perda por nº de semanas
dp = {(0, 0): 0.0}
for k in range(W):
    novo = dict(dp)
    for (m, u), p in dp.items():
        if u != k:
            continue
        resto = ((1 << n) - 1) ^ m
        sub = resto
        while sub:
            pd = perda(soma[sub])
            if pd is not None:
                c = (m | sub, u + 1)
                if c not in novo or novo[c] > p + pd:
                    novo[c] = p + pd
            sub = (sub - 1) & resto
    dp = novo
tudo = (1 << n) - 1
res = min(p + (W - u) * perda(0) for (m, u), p in dp.items() if m == tudo)
print('Perda mínima nas 11 semanas (HH):', res, '| sobra disponível:', W * 39 - tot, '| impossível' if res > W * 39 - tot + 1e-9 else '| não excluído por esta conta')
