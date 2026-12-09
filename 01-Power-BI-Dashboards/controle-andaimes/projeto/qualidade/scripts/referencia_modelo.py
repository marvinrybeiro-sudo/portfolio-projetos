"""Referencia do MODELO PROPOSTO (modelagem/proposta-modelo.md), calculada direto nas tabelas cruas 2026.
Regras (rascunho, A CONFIRMAR): Origem REF/RED; C.C = de/para Planilha2 pelo SOLICITANTE (aparado, maiusculo, sem NBSP),
senao AREA crua; DIRETORIA = diretoria da C.C no de/para; se a C.C veio da AREA: PORTO se AREA contem PORTO, PAE se
OFICINA CENTRAL/ALMOXARIFADO, senao REFINARIA; Origem Reducao = REDUCAO sempre. Grupo: SPOT (CLASSIF.), HH (TIPO SERV. HH/HH EMERGENCIA
ou CLASSIF. HH NORMAL AUT), senao TIPO DE SERVICO. Metragem fisica = METRAGEM fora de SPOT e HH. Tipo (BI) = CLASSIF. normalizada, HH para o grupo HH.
Uso: python -I referencia_modelo.py <pasta de trabalho com bg.json e raw.json>"""
import sys, os, json
from collections import defaultdict
W = sys.argv[1]
d = json.load(open(os.path.join(W, 'bg.json'), encoding='utf-8'))
raw = json.load(open(os.path.join(W, 'raw.json'), encoding='utf-8'))
def n(v): return ' '.join(str(v).replace('\xa0', ' ').split()).upper() if v is not None else ''
def num(v):
    try: return float(v)
    except: return 0.0
SOL, CCD = {}, {}
for r, row in sorted(d['Planilha2']['rows'].items(), key=lambda x: int(x[0])):
    if int(r) > 5 and row.get('E'):
        SOL.setdefault(n(row['E']), n(row.get('F'))); CCD.setdefault(n(row.get('F')), n(row.get('G')))
def dir_area(a):
    if 'PORTO' in a: return 'PORTO'
    if a in ('OFICINA CENTRAL', 'ALMOXERIFADO CENTRAL', 'ALMOXARIFADO CENTRAL', 'ALMOXARIFADO'): return 'PAE'
    return 'REFINARIA'
CL = {'HR NORMAL': 'HORA NORMAL', 'HR EXTRA': 'HORA EXTRA'}
linhas = []
for org, c in (('Refinaria', dict(ts='E', cl='G', sol='L', area='M', ml='O', val='Q')), ('Redução', dict(ts='I', cl='I', sol='N', area='O', ml='Q', val='S'))):
    if org == 'Redução': c['ts'] = 'G'
    for r in raw['REF' if org == 'Refinaria' else 'RED']['rows']:
        ts, cl, sol, area = n(r.get(c['ts'])), n(r.get(c['cl'])), n(r.get(c['sol'])), n(r.get(c['area']))
        cc = SOL.get(sol); por_area = cc is None
        if por_area: cc = area
        dire = 'REDUÇÃO' if org == 'Redução' else (dir_area(area) if por_area else CCD.get(cc, dir_area(area)))
        grupo = 'SPOT' if cl == 'SPOT' else ('HH' if ts in ('HH', 'HH EMERGÊNCIA') or cl == 'HH NORMAL AUT' else (ts or '(vazio)'))
        tipo = 'HH' if grupo == 'HH' else CL.get(cl, cl)
        ml = num(r.get(c['ml']))
        linhas.append(dict(mes=r['B']['d'][:7], org=org, dir=dire, cc=cc, por_area=por_area, grupo=grupo, tipo=tipo,
                           val=num(r.get(c['val'])), ml=ml, mlf=0.0 if grupo in ('SPOT', 'HH') else ml))
br = lambda x: ('{:,.2f}'.format(x)).replace(',', '#').replace('.', ',').replace('#', '.')
T = defaultdict(lambda: [0, 0.0, 0.0, 0.0, 0, 0.0])
for l in linhas:
    for k in ((l['mes'], l['dir']), (l['mes'], 'TOTAL')):
        t = T[k]; t[1] += l['val']; t[2] += l['ml']; t[3] += l['mlf']
        if l['grupo'] != 'SPOT': t[0] += 1
        else: t[4] += 1; t[5] += l['val']
print('| Mes | Diretoria | Linhas (sem SPOT) | Valor c/ SPOT (R$) | SPOT linhas / R$ | ml (como o BI) | ml fisico (sem SPOT/HH) |')
print('|---|---|---:|---:|---:|---:|---:|')
for k in sorted(T):
    t = T[k]; print('| %s | %s | %d | %s | %s | %s | %s |' % (k[0], k[1], t[0], br(t[1]), ('%d / %s' % (t[4], br(t[5]))) if t[4] else '-', br(t[2]), br(t[3])))
for mes in ('2026-10',):
    for campo in ('tipo', 'grupo'):
        G = defaultdict(lambda: [0, 0.0])
        for l in linhas:
            if l['mes'] == mes and l['dir'] == 'REFINARIA': G[l[campo]][0] += 1; G[l[campo]][1] += l['val']
        print('\n%s REFINARIA por %s:' % (mes, campo), '; '.join('%s %d / %s' % (k, v[0], br(v[1])) for k, v in sorted(G.items(), key=lambda x: -x[1][1])))
sem = defaultdict(lambda: [0, 0.0])
for l in linhas:
    if l['por_area']: sem[(l['mes'], l['org'])][0] += 1; sem[(l['mes'], l['org'])][1] += l['val']
print('\nLinhas com C.C pela AREA (solicitante sem de/para):', '; '.join('%s %s %d / %s' % (k[0], k[1], v[0], br(v[1])) for k, v in sorted(sem.items())))
