"""Limite inferior de movimentos: futuras que não podem ficar na data atual, mesmo olhando só as datas atuais."""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modelo4 import *

fut = [it for it in ITENS if not it['atras']]
fora = [it for it in fut if it['prox'] not in dominio(it, 47, 168, 83)]
print('Futuras fora do domínio na data atual (dia de parada, fim de semana, 14 HH na sexta, PRÓX. CALIBRAÇÃO):', sum(i['n'] for i in fora))
for it in fora:
    print('  ', it['rotulo'], i2d(it['prox']), NOMED[wd(it['prox'])], 'HH', it['hh'], 'parada', it['parada'])
resto = [it for it in fut if it not in fora]
# conflitos entre as que sobraram: escolhe o maior subconjunto que cabe em 7 HH/dia (1ª ocorrência e repetições em 100 semanas)
pts = {}
for it in resto:
    s = []
    x = it['prox']
    while x < 700:
        if it['doisd']:
            s += [(x, 7.0), (x + 1, 7.0)]
        else:
            s.append((x, it['hh']))
        x += it['P']
    pts[it['id']] = s
# grafo de conflito por dia: resolve por busca gulosa com melhoria (limite inferior só por dia isolado, exato em cada dia)
dia = C.defaultdict(list)
for it in resto:
    for x, h in pts[it['id']]:
        dia[x].append((it['id'], h, it['n']))
lb = 0
det = []
vistos = set()
for x, l in sorted(dia.items()):
    if sum(h for _, h, _ in l) <= 7:
        continue
    chave = tuple(sorted(i for i, _, _ in l))
    if chave in vistos:
        continue
    vistos.add(chave)
    melhor = 0
    for r in range(len(l) + 1):
        for c in itertools.combinations(l, r):
            if sum(h for _, h, _ in c) <= 7:
                melhor = max(melhor, sum(n for _, _, n in c))
    det.append((str(i2d(x)), [ID[i.split('+')[0]]['tag'][:20] or i for i, _, _ in l], sum(n for _, _, n in l) - melhor))
print('Conflitos de dia entre datas atuais (cada linha: quantas precisam sair naquele dia):')
for d in det:
    print('  ', d)
# limite inferior simples: conflitos disjuntos (itens não repetidos)
usados = set()
soma = 0
for d, l, n in sorted(det, key=lambda y: -y[2]):
    if not (set(l) & usados):
        usados |= set(l)
        soma += n
print('Limite inferior: fora do domínio', sum(i['n'] for i in fora), '+ conflitos disjuntos', soma, '=', sum(i['n'] for i in fora) + soma)
print('Próx. Serviço que caem em fim de semana:', [(ID[i['membros'][0]]['tag'][:30], str(i2d(i['prox'])), NOMED[wd(i['prox'])], 'atrasada' if i['atras'] else 'futura') for i in ITENS if wd(i['prox']) >= 6])
print('Último serviço em fim de semana:', [(ID[i['membros'][0]]['tag'][:30], str(i2d(i['ult'])), NOMED[wd(i['ult'])]) for i in ITENS if wd(i['ult']) >= 6])
