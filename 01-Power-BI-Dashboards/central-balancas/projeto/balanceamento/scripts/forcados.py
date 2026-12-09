"""Limites do problema com o dia de parada obrigatório: movimentos forçados, domínios e casos sem sábado."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modelo import *

fix = [it for it in ITENS if it['ideal'][0] in ('dia', 'dia_par')]
print('fixos + par/ímpar', sum(i['n'] for i in fix))
forc = [(it['rotulo'], str(i2d(it['prox'])), NOMED[wd(it['prox'])], it['ideal'][1], it['n']) for it in ITENS if not it['atras'] and it['prox'] not in dominio(it, 11)]
print('Futuras que obrigatoriamente mudam de data (Próx. Serviço fora do domínio):', sum(x[4] for x in forc))
for x in forc:
    print(' ', x)
for k, it in enumerate(ITENS):
    d = dominio(it, 11)
    if it['ideal'][0] == 'dia_par':
        print(it['rotulo'], it['ideal'], 'domínio', [str(i2d(x)) for x in d])
    if not d:
        print('VAZIO', it['rotulo'])
print('sem sábado, domínio vazio:', [it['rotulo'] for it in ITENS if not dominio(it, 11, sab=False)])
print('14 HH com dia de parada sexta:', [(it['rotulo'], tr(BAL[it['id']].get('Dia de parada ideal'))) for it in ITENS if it['hhmax'] > 7 and it['ideal'][1] == 5])
print('rotas de pesos cujo certificado vence (730) antes de 01/08/2027:', [(it['rotulo'], str(i2d(it['lim']))) for it in ITENS if it['t'] == 'R' and i2d(it['lim']) < dt.date(2027, 8, 1)])
print('PERIOD. dos pesos', C.Counter(p['PERIOD.'] for p in pm))
print('Ambíguos:', [(ID[n]['tag'], tr(BAL[n].get('Dia de parada ideal'))) for n in AMB])
# zerar atrasadas: conta de capacidade por semana (futuras não podem passar da Próx.)
tot = sum(it['hh'] for it in ITENS if it['atras'])
hh = C.Counter()
for it in ITENS:
    if not it['atras']:
        hh[it['prox'] // 7] += it['hh']
acum = tot
for w in range(14):
    acum += hh[w]
    print(w, fs(iso(i2d(w * 7))), 'demanda acumulada que precisa estar feita', acum, 'capacidade', 39 * (w + 1), 'folga', 39 * (w + 1) - acum)
