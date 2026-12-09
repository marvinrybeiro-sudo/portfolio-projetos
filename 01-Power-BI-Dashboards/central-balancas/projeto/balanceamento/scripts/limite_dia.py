"""v3: limite explícito por dia da semana com 7 HH/dia e dia de parada obrigatório (leitura direta da planilha via dados.py)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dados import *
NOME = {1: 'seg', 2: 'ter', 3: 'qua', 4: 'qui', 5: 'sex', 6: 'sáb'}
print('Atividades acima de 7 HH:', C.Counter(a['hh'] for a in ATV if a['hh'] > 7), 'total', sum(1 for a in ATV if a['hh'] > 7))
print('Pessoas/Duração distintos nas >7:', C.Counter((r['Pessoas'], r['Duração'], r['HH']) for r in ati if r['HH'] > 7))
print('Pessoas > 1:', [tr(r['Asset Number']) for r in ati if r['Pessoas'] != 1])
print('Tipos >7:', C.Counter(a['t'] for a in ATV if a['hh'] > 7))
CIC = 48
TET = 7 * CIC
print(f'Teto por dia da semana em um ciclo de {CIC} semanas: {TET} HH (52 semanas: {7 * 52})')
fix = [a for a in ATV if a['t'] == 'B' and a['ideal'][0] in ('dia', 'dia_par')]
prim = C.Counter()
seg = C.Counter()
dias_prim = C.Counter()
lista = C.defaultdict(list)
for a in fix:
    n = CIC * 7 // a['P']
    d = a['ideal'][1]
    prim[d] += min(a['hh'], 7) * n
    dias_prim[d] += n
    if a['hh'] > 7:
        seg[d % 7 + 1] += (a['hh'] - 7) * n
    lista[d].append((a['tag'], a['hh'], a['P'], n))
print('dia | balanças | 1º dia HH/ciclo | 2º dia HH/ciclo (vem da véspera) | total obrigatório | teto | folga | ocorrências 1º dia')
for d in range(1, 7):
    t = prim[d] + seg[d]
    print(f"{NOME[d]} | {len(lista[d])} | {prim[d]} | {seg[d]} | {t} | {TET} | {TET - t} | {dias_prim[d]}")
print('Total obrigatório', sum(prim.values()) + sum(seg.values()), 'Só fixos HH/ciclo', sum(a['hh'] * CIC * 7 / a['P'] for a in fix))
tod = sum(a['hh'] * CIC * 7 / a['P'] for a in ATV)
print('Carga total/ciclo', tod, 'por semana', tod / CIC, '| capacidade 35 ×', CIC, '=', 35 * CIC, 'folga', 35 * CIC - tod)
print('Carga livre (rotas + livres + ambíguos)/ciclo', tod - sum(a['hh'] * CIC * 7 / a['P'] for a in fix))
for d in range(1, 7):
    print(NOME[d], sorted(lista[d], key=lambda x: (x[2], -x[1])))
# conflitos por fase: cada semana do ciclo tem 1 dia d. Item P=84 ocupa 4 semanas, 168 ocupa 2, 336 ocupa 1.
# Prova exata de encaixe por dia da semana: 1º dia de 7+ HH ocupa o dia inteiro; 2º dia ocupa a véspera+1.
print('Dias com tudo cheio por dia da semana (ocorrências de 7 HH ou mais + 2º dias):')
for d in range(1, 7):
    cheios = sum(CIC * 7 // a['P'] for a in fix if a['ideal'][1] == d and a['hh'] >= 7)
    seg_d = sum(CIC * 7 // a['P'] for a in fix if a['ideal'][1] % 7 + 1 == d and a['hh'] > 7)
    print(' ', NOME[d], 'cheios 1º dia', cheios, '+ 2º dia', seg_d, '=', cheios + seg_d, 'de', CIC)
# semanas: conta de capacidade até zerar
tot = sum(a['hh'] for a in ATV if a['prox'] < REF)
hh = C.Counter()
INI = dt.date(2026, 11, 9)
for a in ATV:
    if a['prox'] >= REF:
        hh[(a['prox'] - INI).days // 7] += a['hh']
ac = tot
for w in range(20):
    ac += hh[w]
    print(w, fs(iso(INI + dt.timedelta(days=w * 7))), 'demanda acumulada', ac, 'capacidade 35', 35 * (w + 1), 'folga', 35 * (w + 1) - ac)
