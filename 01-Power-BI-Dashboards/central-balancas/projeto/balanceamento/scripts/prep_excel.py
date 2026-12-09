"""Entrada da macro PowerShell: as 95 atividades na ordem da aba ATIVIDADES. Uso: prep_excel.py <proposta.csv> <saida.csv>"""
import sys, os, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modelo4 import *

P = {l['Asset Number']: l for l in csv.DictReader(open(sys.argv[1], encoding='utf-8-sig'), delimiter=';')}
cab = ['Asset', 'Desc', 'Ativ', 'Pessoas', 'HH', 'P', 'Obs', 'Tipo', 'Rota', 'Ult', 'Prox', 'Prop', 'Ideal', 'DiaN', 'Par', 'AtLbl', 'Sit', 'Rep']
with open(sys.argv[2], 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(cab)
    for a, r in zip(ATV, ati):
        n = a['n']
        l = P[n]
        c, dia, par = a['ideal']
        w.writerow([n, a['tag'], 'Calibração da balança' if a['t'] == 'B' else 'Rota de calibração e certificação dos pesos', r['Pessoas'], a['hh'], a['P'], l['Observação'], l['Tipo'], l['Rota dos pesos'], l['Último serviço'], l['Data atual (Próx. Serviço)'], l['Data proposta'], l['Dia ideal'], (dia if c in ('dia', 'dia_par') else ''), par if c == 'dia_par' else '', l['Atende dia ideal'], l['Situação em 06/11'], (dt.date.fromisoformat(l['Data do relatório (op. 2)']) - dt.date.fromisoformat(l['Data proposta'])).days if l.get('Data do relatório (op. 2)') else ''])
print('ok', len(P))
