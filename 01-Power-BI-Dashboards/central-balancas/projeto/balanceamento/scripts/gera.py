"""Gera o CSV de 95 linhas a partir de um resultado do otimizador. Uso: gera.py <res.json> <saida.csv>"""
import sys, os, csv, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modelo4 import *

res = json.load(open(sys.argv[1], encoding='utf8'))
A = res['A']
data = {}
for it in ITENS:
    for m in it['membros']:
        data[m] = i2d(A[it['id']])
NOME = {1: 'seg', 2: 'ter', 3: 'qua', 4: 'qui', 5: 'sex', 6: 'sáb', 7: 'dom'}
CAB = ['Asset Number', 'Tipo', 'TAG', 'Área', 'Diretoria', 'HH', 'Período (dias)', 'Rota dos pesos', 'Último serviço', 'Data atual (Próx. Serviço)', 'Situação em 06/11', 'Data proposta', 'Dia proposto', 'Semana ISO', 'Deslocamento (semanas)', 'Dia ideal', 'Atende dia ideal', 'Certificado válido até', 'Observação', 'Interpretação do dia', 'Base do ciclo (sistema)', 'Data do relatório (op. 2)']
linhas = []
ati_d = {tr(r['Asset Number']): r for r in ati}
div_dir = []
for a in ATV:
    n = a['n']
    d = data[n]
    P = a['P']
    r = ati_d[n]
    if tr(r.get('Diretoria')) and nar(r.get('Diretoria')) != a['dir']:
        div_dir.append((n, r.get('Diretoria'), a['dir']))
    # certificado
    cert = ''
    obs = []
    rota = ''
    if a['t'] == 'B':
        rota = rota_col[n]
        if n in VINC:
            ra = ID[VINC[n]]
            V = validade(ra['P'])
            xs = []
            x = data[ra['n']]
            while x + td(days=10) <= d:
                xs.append(x + td(days=V))
                x += td(days=ra['P'])
            cert = max(xs) if xs else ra['ult'] + td(days=V)
    else:
        cert = d + td(days=validade(P))
    it = ITENS[IX[n]]
    if a['t'] == 'R':
        at = 'NA (rota)'
        interp = ''
    elif a['ideal'][0] in ('dia', 'dia_par'):
        at = 'Sim' if inicio_ok(it, d2i(d)) else 'Não'
        interp = NOME[a['ideal'][1]] + ('' if a['ideal'][0] == 'dia' else (' em semana ISO par' if a['ideal'][2] == 0 else ' em semana ISO ímpar'))
        if a['hh'] > 7:
            interp += ' (operação de campo; relatório depois)'
    elif a['ideal'][0] == 'ambiguo':
        at = 'Ambíguo (premissa: livre)'
        interp = 'livre (premissa): o texto não fixa um dia'
        obs.append('dia ideal ambíguo, tratado como livre')
    else:
        at = 'Livre'
        interp = 'qualquer dia'
    atras = a['prox'] < REF
    aguarda = a['t'] == 'R' and atras and a['ult'] + td(days=VALIDADE) >= REF
    if a['t'] == 'B':
        lim = a['lim']
        if lim < REF:
            obs.append(f'vencida desde {lim:%d/%m/%Y} (PRÓX. CALIBRAÇÃO)')
        elif d > lim:
            obs.append(f'passa de PRÓX. CALIBRAÇÃO {lim:%d/%m/%Y}')
    if d in FERIADOS:
        obs.append(f'1ª data em feriado nacional ({FERIADOS[d]})')
    if not atras and d > a['prox']:
        obs.append('passa da Próx. Serviço')
    if n in EM_GRUPO:
        obs.append('mesma data do grupo (premissa)')
    if a['prox'].isoweekday() >= 6 and not atras:
        obs.append('data atual em fim de semana')
    if a['hh'] > 7:
        obs.append('14 HH: 2 dias seguidos, 7 HH por dia')
    id_ = tr(BAL[n].get('Dia de parada ideal')) if a['t'] == 'B' else ''
    linhas.append([n, 'Balança' if a['t'] == 'B' else 'Rota de pesos', a['tag'], a['area'], a['dir'], a['hh'], P, rota or '', a['ult'], a['prox'], 'Aguardando 1º ciclo' if aguarda else ('Atrasada' if atras else 'Futura'), d, NOME[d.isoweekday()], fs(iso(d)), round((d - a['prox']).days / 7, 2), id_ or '', at, cert, '; '.join(obs), interp, d - td(days=P), (i2d(res['R'][n]) if n in res.get('R', {}) else '')])
linhas.sort(key=lambda l: (l[11], l[1], l[0]))
with open(sys.argv[2], 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(CAB)
    w.writerows(linhas)
print('linhas', len(linhas), 'divergências de diretoria com a aba', div_dir)
