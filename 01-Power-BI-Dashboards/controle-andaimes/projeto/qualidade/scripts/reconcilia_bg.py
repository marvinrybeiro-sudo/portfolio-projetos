"""Reconciliacao BD (Base geral) x tabelas cruas 2026. Le casa.json (gerado por casa.py) e imprime tabelas markdown.
Uso: python -I reconcilia_bg.py <pasta>"""
import sys, os, json
from collections import defaultdict, Counter
P = sys.argv[1]
j = json.load(open(os.path.join(P, 'casa.json'), encoding='utf-8'))
raw = json.load(open(os.path.join(P, 'raw.json'), encoding='utf-8'))
pares, sbd, scru = j['pares'], j['sobra_bd'], j['sobra_cru']
br = lambda x: ('{:,.2f}'.format(x)).replace(',', '#').replace('.', ',').replace('#', '.')
def num(v):
    try: return float(v)
    except: return 0.0
meses = sorted({b['mes'] for b, c, p in pares})
# A. ponte por mes
crua = defaultdict(lambda: [0, 0.0])
for org, cv in (('REF', 'Q'), ('RED', 'S')):
    for r in raw[org]['rows']:
        k = (r['B']['d'][:7], org); crua[k][0] += 1; crua[k][1] += num(r.get(cv))
A = defaultdict(lambda: defaultdict(lambda: [0, 0.0]))
for b, c, p in pares:
    A[b['mes']]['par' + c['org']][0] += 1; A[b['mes']]['par' + c['org']][1] += b['val']
    A[b['mes']]['dif' + c['org']][1] += b['val'] - c['val']; A[b['mes']]['dif' + c['org']][0] += abs(b['val'] - c['val']) > 0.01
for b in sbd: A[b['mes']]['soBD'][0] += 1; A[b['mes']]['soBD'][1] += b['val']
for c in scru: A[c['mes']]['fora' + c['org']][0] += 1; A[c['mes']]['fora' + c['org']][1] += c['val']
print('## A. Ponte crua -> BD por mes (linhas / R$)\n')
print('| Mes | REF crua | RED crua | REF fora da BD | RED fora da BD | Valor alterado na BD (REF) | Valor alterado (RED) | Linhas so na BD | **BD total** | Confere |')
print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---|')
for m in meses:
    a = A[m]; rf = crua[(m, 'REF')]; rd = crua[(m, 'RED')]
    bd_n = a['parREF'][0] + a['parRED'][0] + a['soBD'][0]; bd_v = a['parREF'][1] + a['parRED'][1] + a['soBD'][1]
    calc = rf[1] + rd[1] - a['foraREF'][1] - a['foraRED'][1] + a['difREF'][1] + a['difRED'][1] + a['soBD'][1]
    print('| %s | %d / %s | %d / %s | %d / %s | %d / %s | %d lin. / %s | %d lin. / %s | %d / %s | **%d / %s** | %s |' % (
        m, rf[0], br(rf[1]), rd[0], br(rd[1]), a['foraREF'][0], br(-a['foraREF'][1]), a['foraRED'][0], br(-a['foraRED'][1]),
        a['difREF'][0], br(a['difREF'][1]), a['difRED'][0], br(a['difRED'][1]), a['soBD'][0], br(a['soBD'][1]), bd_n, br(bd_v),
        'ok' if abs(calc - bd_v) < 0.05 else 'DIF %s' % br(calc - bd_v)))
# B. BD por DIRETORIA x origem
print('\n## B. BD 2026 por DIRETORIA x origem da linha (linhas / R$)\n')
B = defaultdict(lambda: [0, 0.0])
for b, c, p in pares: k = (b['mes'], b['dir'], c['org']); B[k][0] += 1; B[k][1] += b['val']
for b in sbd: k = (b['mes'], b['dir'], 'so BD'); B[k][0] += 1; B[k][1] += b['val']
dirs = sorted({k[1] for k in B}); orgs = ['REF', 'RED', 'so BD']
print('| Mes | ' + ' | '.join('%s (%s)' % (d_, o) for d_ in dirs for o in orgs if any(k[1] == d_ and k[2] == o for k in B)) + ' |')
cols = [(d_, o) for d_ in dirs for o in orgs if any(k[1] == d_ and k[2] == o for k in B)]
print('|---|' + '---:|' * len(cols))
for m in meses:
    print('| %s | ' % m + ' | '.join(('%d / %s' % (B[(m, d_, o)][0], br(B[(m, d_, o)][1])) if B[(m, d_, o)][0] else '-') for d_, o in cols) + ' |')
# C. TIPO
print('\n## C. CLASSIFICACAO crua -> TIPO na BD (linhas casadas, por mes quando diverge)\n')
T = Counter((c['org'], c['cl'], b['tipo']) for b, c, p in pares)
print('| Origem | CLASSIFICACAO crua | TIPO BD | Linhas |'); print('|---|---|---|---:|')
for (o, cl, t), v in sorted(T.items(), key=lambda x: -x[1]): print('| %s | %s | %s | %d |' % (o, cl or '(vazio)', t, v))
TM = defaultdict(lambda: [0, 0.0])
for b, c, p in pares:
    if b['tipo'] != c['cl'].replace('HR ', 'HORA ') and not (c['cl'] == 'HH NORMAL AUT' and b['tipo'] == 'HH'):
        k = (b['mes'], c['cl'], b['tipo']); TM[k][0] += 1; TM[k][1] += b['val']
print('\nDivergencias de TIPO por mes:\n\n| Mes | CLASSIFICACAO crua | TIPO BD | Linhas | R$ |'); print('|---|---|---|---:|---:|')
for k in sorted(TM): print('| %s | %s | %s | %d | %s |' % (k + (TM[k][0], br(TM[k][1]))))
# D. TIPO DE SERVICO cru dentro do REFINARIA do BI por mes
print('\n## D. Composicao do "REFINARIA" do BI pelo TIPO DE SERVICO cru (linhas casadas REF+RED com DIRETORIA=REFINARIA na BD; R$)\n')
D = defaultdict(float); tss = set()
for b, c, p in pares:
    if b['dir'] == 'REFINARIA': D[(b['mes'], c['ts'] or '(vazio)')] += b['val']; tss.add(c['ts'] or '(vazio)')
for b in sbd:
    if b['dir'] == 'REFINARIA': D[(b['mes'], '(so na BD)')] += b['val']; tss.add('(so na BD)')
tss = sorted(tss)
print('| Mes | ' + ' | '.join(tss) + ' | Total |'); print('|---|' + '---:|' * (len(tss) + 1))
for m in meses: print('| %s | ' % m + ' | '.join(br(D[(m, t)]) for t in tss) + ' | %s |' % br(sum(D[(m, t)] for t in tss)))
# E. SPOT / AJUSTE / HH: destino de cada linha crua
print('\n## E. Destino das linhas SPOT, HH e AJUSTE >= R$ 10 mil\n')
dest = {}
for b, c, p in pares: dest[(c['org'], c['row'])] = b
print('| Mes | Origem/linha | TIPO SERV. | CLASSIF. | Solicitante | R$ cru | Na BD? | TIPO BD | DIRETORIA BD | R$ BD |'); print('|---|---|---|---|---|---:|---|---|---|---:|')
allc = [c for b, c, p in pares] + scru
for c in sorted(allc, key=lambda x: (x['mes'], x['row'])):
    if c['cl'] == 'SPOT' or c['ts'] in ('HH', 'HH EMERGÊNCIA') or c['cl'] == 'HH NORMAL AUT' or (c['ts'] == 'AJUSTE' and c['val'] >= 10000):
        b = dest.get((c['org'], c['row']))
        print('| %s | %s L%d | %s | %s | %s | %s | %s | %s | %s | %s |' % (c['mes'], c['org'], c['row'], c['ts'], c['cl'], c['sol'], br(c['val']),
              'sim' if b else 'NAO', b['tipo'] if b else '-', b['dir'] if b else '-', br(b['val']) if b else '-'))
