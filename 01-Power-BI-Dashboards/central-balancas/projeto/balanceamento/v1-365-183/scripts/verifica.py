"""Verificador independente: relê a planilha de controle (xl.py) e o CSV final; refaz tudo a partir das datas.
Não importa modelo.py nem otim.py. Uso: python -I verifica.py <csv> [--a2]"""
import sys, os, csv, re, datetime as dt, collections as C
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
import xl
PLAN = r'C:\Users\usuario\Downloads\CentralBalancas\CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx'
td = dt.timedelta
INI = dt.date(2026, 11, 9)
REF = dt.date(2026, 11, 6)
CAP = 39
NSEM = 52


def t(v):
    if v is None:
        return ''
    return str(v).replace('\xa0', ' ').strip()


wb = xl.WB(PLAN)
_, ati = xl.table(wb, 'ATIVIDADES')
_, bal = xl.table(wb, 'BALANÇAS - GERAL')
ativ = {t(a['Asset Number']): a for a in ati}
bal_as = {t(b['Asset Number']): b for b in bal if t(b.get('TAG')) and b.get('Manutenível') != 0}
arq = sys.argv[1]
L = list(csv.DictReader(open(arq, encoding='utf-8-sig'), delimiter=';'))
D = dt.date.fromisoformat
erros = []
assert len(L) == 95 and len({l['Asset Number'] for l in L}) == 95, 'linhas'
assert set(ativ) == {l['Asset Number'] for l in L}, 'conjunto de atividades difere da planilha'
print('Tipos', C.Counter(l['Tipo'] for l in L))
plano = {}
for l in L:
    a = ativ[l['Asset Number']]
    if float(l['HH']) != a['HH'] or int(l['Período (dias)']) != a['Period.'] or D(l['Data atual (Próx. Serviço)']) != a['Próx. Serviço'] or D(l['Último serviço']) != a['Data Último Serviço']:
        erros.append(('dados', l['Asset Number']))
    if not (l['Asset Number'].startswith('SCAL-') or l['Asset Number'].startswith('AR-')):
        erros.append(('prefixo', l['Asset Number']))
    d0 = D(l['Data proposta'])
    P = int(a['Period.'])
    if d0 < INI:
        erros.append(('antes do início', l['Asset Number'], d0))
    if d0.isoweekday() == 7:
        erros.append(('domingo', l['Asset Number'], d0))
    if a['HH'] > 7 and d0.isoweekday() == 6:
        erros.append(('14 HH no sábado', l['Asset Number'], d0))
    if d0 - td(days=P) >= INI:
        erros.append(('ocorrência fantasma no simulador', l['Asset Number'], d0))
    plano[l['Asset Number']] = (d0, P, a['HH'])
print('Erros de dados/domínio', erros)


def serie(n, fim):
    d0, P, _ = plano[n]
    x = d0
    while x <= fim:
        yield x
        x += td(days=P)


def seg(d):
    return d - td(days=d.isoweekday() - 1)


def rot(d):
    y, w, _ = d.isocalendar()
    return f'{y}-S{w:02d}'


FIM52 = INI + td(days=NSEM * 7 - 1)
carga = C.Counter()
carga3 = C.Counter()
dias = C.Counter()
for n, (d0, P, h) in plano.items():
    for x in serie(n, INI + td(days=7 * 148 - 1)):
        carga3[seg(x)] += h
    for x in serie(n, FIM52):
        carga[seg(x)] += h
        if h > 7:
            dias[x] += 7
            dias[x + td(days=1)] += h - 7
        else:
            dias[x] += h
sem_ac = {rot(k): v for k, v in carga.items() if v > CAP + 1e-9}
sem_ac3 = {rot(k): v for k, v in carga3.items() if v > CAP + 1e-9}
print('HH 52 sem', sum(carga.values()), 'capacidade', 52 * CAP, 'semanas acima 39', len(sem_ac), sem_ac, 'pico', max(carga.values()), [rot(k) for k, v in carga.items() if v == max(carga.values())])
print('3 ciclos: semanas acima', len(sem_ac3), 'pico', max(carga3.values()))
print('Por tipo 52 sem', {tp: sum(plano[l['Asset Number']][2] * len(list(serie(l['Asset Number'], FIM52))) for l in L if l['Tipo'] == tp) for tp in ('Balança', 'Rota de pesos')})
print('Dias com mais de 7 HH (14 HH = 7+7)', sum(1 for v in dias.values() if v > 7 + 1e-9), 'maior dia', max(dias.values()), [str(k) for k, v in dias.items() if v == max(dias.values())][:4])
print('HH em sábado', sum(v for k, v in dias.items() if k.isoweekday() == 6), 'domingo', sum(v for k, v in dias.items() if k.isoweekday() == 7))
# validade: regra literal, data a data
V = {336: 365, 168: 183}
vinc = {}
for n, b in bal_as.items():
    r = t(b.get('Rota dos pesos'))
    if r and r.upper() != 'NA':
        vinc[n] = [r]
if '--a2' in sys.argv:
    vinc['SCAL-LC20-Z16-BL-021'].append('AR-LC20-INST-Z16-001')
print('Balanças com rota de pesos', len(vinc), 'rotas', len({x for v in vinc.values() for x in v}))
vio = []
ocs = 0
for n, rs in vinc.items():
    if n not in plano:
        erros.append(('sem atividade', n))
        continue
    for d in serie(n, INI + td(days=7 * 148 - 1)):
        no_h = d <= FIM52
        ocs += no_h
        for r in rs:
            ult = ativ[r]['Data Último Serviço']
            v = V[int(ativ[r]['Period.'])]
            ok = d <= ult + td(days=v) or any(x + td(days=10) <= d <= x + td(days=v) for x in serie(r, d))
            if not ok:
                vio.append((n, r, str(d), no_h))
print('Calibrações de balança com rota de pesos no horizonte', ocs, 'violações (52 sem.)', sum(1 for x in vio if x[3]), '; em 3 ciclos', len(vio), vio[:8])
# Certificado: coluna do CSV
dif = []
for l in L:
    n = l['Asset Number']
    if n in vinc:
        d = plano[n][0]
        r = vinc[n][0]
        ult = ativ[r]['Data Último Serviço']
        v = V[int(ativ[r]['Period.'])]
        cand = [x + td(days=v) for x in serie(r, d) if x + td(days=10) <= d]
        vale = max(cand) if cand else ult + td(days=v)
        if str(vale) != l['Certificado válido até']:
            dif.append((n, str(vale), l['Certificado válido até']))
print('Coluna Certificado válido até divergente', dif)


# dia ideal
def ideal(n):
    b = bal_as.get(n)
    if not b:
        return None
    return t(b.get('Dia de parada ideal'))


MAP = {'seg': 1, 'ter': 2, 'qua': 3, 'qui': 4, 'sex': 5, 'sáb': 6, 'sab': 6}
okc = C.Counter()
divs = []
for n in plano:
    s = ideal(n)
    if s is None:
        continue
    low = s.lower()
    m = re.match(r'(seg|ter|qua|qui|sex|s[áa]b)', low)
    if not m or 'qualquer' in low or 'depende' in low or 'não tem' in low or 'todos os dias' in low:
        okc['livre/ambíguo'] += 1
        continue
    alvo = MAP[m.group(1)]
    par = None
    if 'impar' in low or 'ímpar' in low:
        par = 1
    elif 'par' in low:
        par = 0
    d0, P, h = plano[n]
    bom = d0.isoweekday() == alvo and (par is None or all(x.isocalendar()[1] % 2 == par for x in serie(n, FIM52)))
    okc['fixo atende' if bom else 'fixo não atende'] += 1
    linha = next(l for l in L if l['Asset Number'] == n)
    if (linha['Atende dia ideal'] == 'Sim') != bom:
        divs.append(n)
print('Dia ideal', dict(okc), 'divergência com a coluna', divs)
# movimento
fut = [(n, plano[n][0], ativ[n]['Próx. Serviço'], ativ[n]['Data Último Serviço']) for n in plano if ativ[n]['Próx. Serviço'] >= REF]
atr = [(n, plano[n][0], ativ[n]['Próx. Serviço']) for n in plano if ativ[n]['Próx. Serviço'] < REF]
mov = [(n, (a - b).days) for n, a, b, _ in fut if a != b]
print('Futuras', len(fut), 'movidas', len(mov), 'só dia na mesma semana', sum(1 for n, x in mov if seg(plano[n][0]) == seg(ativ[n]['Próx. Serviço'])), 'antecipadas', sum(1 for _, x in mov if x < 0), 'adiadas', sum(1 for _, x in mov if x > 0))
if mov:
    print('Deslocamento em semanas: médio', round(sum(abs(x) for _, x in mov) / len(mov) / 7, 2), 'máximo', round(max(abs(x) for _, x in mov) / 7, 2))
print('Atrasadas', len(atr), 'HH', sum(plano[n][2] for n, _, _ in atr), 'última data', max(a for _, a, _ in atr), rot(max(a for _, a, _ in atr)))
# passou da data
print('Passam da Próx. Serviço (futuras)', [(n, str(a), str(b)) for n, a, b, _ in fut if a > b])
limb = {n: b['PRÓX. CALIBRAÇÃO'] for n, b in bal_as.items()}
print('Passam de PRÓX. CALIBRAÇÃO das balanças (limite ainda no futuro em 06/11)', [(n, str(plano[n][0]), str(v)) for n, v in limb.items() if v >= REF and plano[n][0] > v])
print('Balanças já vencidas por PRÓX. CALIBRAÇÃO em 06/11 e data planejada', sorted([(str(plano[n][0]), bal_as[n]['TAG']) for n, v in limb.items() if v < REF]))
print('ERROS', erros)
# resumo em uma linha (comparativo)
import json
ok_fix = okc['fixo atende']
at_dias = [(a - INI).days / 7 for _, a, _ in atr]
venc = sorted(plano[n][0] for n, v in limb.items() if v < REF)
res = dict(semanas_acima=len(sem_ac), semanas_acima_3ciclos=len(sem_ac3), pico=max(carga.values()), hh52=sum(carga.values()), movidas=len(mov), so_dia=sum(1 for n, x in mov if seg(plano[n][0]) == seg(ativ[n]['Próx. Serviço'])),
           antecipadas=sum(1 for _, x in mov if x < 0), adiadas=sum(1 for _, x in mov if x > 0), desl_med=round(sum(abs(x) for _, x in mov) / len(mov) / 7, 2) if mov else 0, desl_max=round(max(abs(x) for _, x in mov) / 7, 2) if mov else 0,
           ideal=f"{ok_fix}/{ok_fix + okc['fixo não atende']}", violacoes=sum(1 for x in vio if x[3]), violacoes_3c=len(vio), passa_prox=sum(1 for n, a, b, _ in fut if a > b), passa_lim=sum(1 for n, v in limb.items() if v >= REF and plano[n][0] > v),
           zera=rot(max(a for _, a, _ in atr)), ultima_atrasada=str(max(a for _, a, _ in atr)), atraso_med_sem=round(sum(at_dias) / len(at_dias), 1), ultima_vencida=str(venc[-1]), dias_acima7=sum(1 for v in dias.values() if v > 7 + 1e-9), maior_dia=max(dias.values()), hh_sab=sum(v for k, v in dias.items() if k.isoweekday() == 6), oc_cert=ocs)
print('JSON', json.dumps(res, ensure_ascii=False))
