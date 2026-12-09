"""Verificador independente (v3): relê a planilha de controle (xl.py) e o CSV final e refaz tudo a partir das datas.
Não importa modelo*.py nem otim*.py.
Regras: 35 HH/semana ISO, 7 HH/dia, segunda a sexta (erro com qualquer HH em sábado ou domingo), 14 HH = 2 dias úteis seguidos na mesma semana,
validade de 730 dias, 10 dias do certificado, dia de parada obrigatório em toda a série (3 ciclos).
Balança de 14 HH com parada na sexta: data na quinta, terminando no dia de parada (premissa provisória).
Uso: python -I verifica.py <csv> [--a2]"""
import sys, os, csv, re, json, datetime as dt, collections as C
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
import xl
PLAN = r'C:\Users\usuario\Downloads\CentralBalancas\CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx'
td = dt.timedelta
INI = dt.date(2026, 12, 7)
REF = dt.date(2026, 11, 6)
CAP = 35
DIA = 7
NSEM = 52
VALID = 730
FIM52 = INI + td(days=NSEM * 7 - 1)
FIM3 = INI + td(days=7 * 148 - 1)


def t(v):
    if v is None:
        return ''
    return str(v).replace('\xa0', ' ').strip()


wb = xl.WB(PLAN)
_, ati = xl.table(wb, 'ATIVIDADES')
_, bal = xl.table(wb, 'BALANÇAS - GERAL')
ativ = {t(a['Asset Number']): a for a in ati}
bal_as = {t(b['Asset Number']): b for b in bal if t(b.get('TAG')) and b.get('Manutenível') != 0}
L = list(csv.DictReader(open(sys.argv[1], encoding='utf-8-sig'), delimiter=';'))
D = dt.date.fromisoformat
erros = []
assert len(L) == 95 and len({l['Asset Number'] for l in L}) == 95, 'linhas'
assert set(ativ) == {l['Asset Number'] for l in L}, 'conjunto de atividades difere da planilha'
print('Tipos', C.Counter(l['Tipo'] for l in L))
REPO = {}
for l in L:
    r_ = l.get('Data do relatório (op. 2)', '')
    if r_:
        REPO[l['Asset Number']] = D(r_)
plano = {}
for l in L:
    a = ativ[l['Asset Number']]
    if float(l['HH']) != a['HH'] or int(l['Período (dias)']) != a['Period.'] or D(l['Data atual (Próx. Serviço)']) != a['Próx. Serviço'] or D(l['Último serviço']) != a['Data Último Serviço']:
        erros.append(('dados', l['Asset Number']))
    if a['Pessoas'] != 1:
        erros.append(('mais de 1 pessoa', l['Asset Number']))
    d0 = D(l['Data proposta'])
    P = int(a['Period.'])
    if d0 < INI:
        erros.append(('antes do início', l['Asset Number'], str(d0)))
    if d0 - td(days=P) >= INI:
        erros.append(('ocorrência fantasma no simulador', l['Asset Number'], str(d0)))
    plano[l['Asset Number']] = (d0, P, a['HH'])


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


def carga(fim):
    dia = C.Counter()
    sem = C.Counter()
    for n, (d0, P, h) in plano.items():
        for x in serie(n, fim):
            ops = [(x, min(h, DIA))]
            if h > DIA:
                if n in REPO:
                    rep = x + (REPO[n] - d0)           # mesma distância do campo ao relatório em toda a série
                else:
                    rep = x + td(days=1)
                    while rep.isoweekday() >= 6:
                        rep += td(days=1)
                ops.append((rep, h - DIA))
                if not (rep > x and rep <= x + td(days=8 - x.isoweekday())):
                    erros.append(('relatório fora da janela (até a 1ª segunda seguinte)', n, str(x), str(rep)))
            for y, dd in ops:
                dia[y] += dd
                sem[seg(y)] += dd
                if y.isoweekday() >= 6:
                    erros.append(('HH em fim de semana', n, str(y)))
    return dia, sem


dia52, sem52 = carga(FIM52)
dia3, sem3 = carga(FIM3)
ac52 = {rot(k): v for k, v in sem52.items() if v > CAP + 1e-9}
ac3 = {rot(k): v for k, v in sem3.items() if v > CAP + 1e-9}
dac52 = {str(k): v for k, v in dia52.items() if v > DIA + 1e-9}
dac3 = {str(k): v for k, v in dia3.items() if v > DIA + 1e-9}
print('HH 52 sem', sum(sem52.values()), 'capacidade', 52 * CAP, '| semanas acima de 35:', len(ac52), ac52, '| pico', max(sem52.values()))
print('3 ciclos: semanas acima', len(ac3), 'pico', max(sem3.values()), '| dias acima de 7: 52 sem.', len(dac52), list(dac52.items())[:6], '; 3 ciclos', len(dac3), '| maior dia', max(dia3.values()))
print('Por tipo 52 sem', {tp: sum(plano[l['Asset Number']][2] * len(list(serie(l['Asset Number'], FIM52))) for l in L if l['Tipo'] == tp) for tp in ('Balança', 'Rota de pesos')})
print('HH em sábado/domingo', sum(v for k, v in dia3.items() if k.isoweekday() >= 6))
print('Carga por dia da semana em 52 sem. (teto 364):', {k: sum(v for d, v in dia52.items() if d.isoweekday() == k) for k in range(1, 6)})
print('Atividades acima de 7 HH', C.Counter(h for _, _, h in plano.values() if h > 7), 'com 1ª data na sexta', [n for n, (d0, _, h) in plano.items() if h > 7 and d0.isoweekday() == 5])
# validade: regra literal, data a data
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
    for d in serie(n, FIM3):
        no_h = d <= FIM52
        ocs += no_h
        for r in rs:
            ult = ativ[r]['Data Último Serviço']
            ok = d <= ult + td(days=VALID) or any(x + td(days=10) <= d <= x + td(days=VALID) for x in serie(r, d))
            if not ok:
                vio.append((n, r, str(d), no_h))
print('Calibrações com rota de pesos no horizonte', ocs, '| violações (52 sem.)', sum(1 for x in vio if x[3]), '; em 3 ciclos', len(vio), vio[:8])
dif = []
for l in L:
    n = l['Asset Number']
    if n in vinc:
        d = plano[n][0]
        r = vinc[n][0]
        cand = [x + td(days=VALID) for x in serie(r, d) if x + td(days=10) <= d]
        vale = max(cand) if cand else ativ[r]['Data Último Serviço'] + td(days=VALID)
        if str(vale) != l['Certificado válido até']:
            dif.append((n, str(vale), l['Certificado válido até']))
print('Coluna Certificado válido até divergente', dif)
# dia de parada, em toda a série
MAP = {'seg': 1, 'ter': 2, 'qua': 3, 'qui': 4, 'sex': 5, 'sáb': 6, 'sab': 6, 'dom': 7}
okc = C.Counter()
divs = []
sexta14 = []
paradas = {}
for n in plano:
    b = bal_as.get(n)
    if not b:
        continue
    s = t(b.get('Dia de parada ideal'))
    low = s.lower()
    m = re.match(r'(seg|ter|qua|qui|sex|s[áa]b|dom)', low)
    if not m or 'qualquer' in low or 'depende' in low or 'não tem' in low or 'todos os dias' in low:
        okc['livre/ambíguo'] += 1
        continue
    alvo = MAP[m.group(1)]
    if alvo >= 6:
        erros.append(('dia de parada em fim de semana', n, s))
    par = 1 if ('impar' in low or 'ímpar' in low) else (0 if 'par' in low else None)
    d0, P, h = plano[n]
    ini = alvo
    paradas[n] = alvo
    bom = all(x.isoweekday() == ini for x in serie(n, FIM3)) and (par is None or all(x.isocalendar()[1] % 2 == par for x in serie(n, FIM3)))
    if not bom:
        erros.append(('fora do dia de parada', n, s, str(d0)))
    okc['fixo atende' if bom else 'fixo não atende'] += 1
    linha = next(l for l in L if l['Asset Number'] == n)
    if (linha['Atende dia ideal'] == 'Sim') != bom:
        divs.append(n)
print('Dia de parada', dict(okc), 'divergência com a coluna', divs, '| 14 HH com parada na sexta (quinta + sexta):', sexta14)
# movimento
fut = [(n, plano[n][0], ativ[n]['Próx. Serviço']) for n in plano if ativ[n]['Próx. Serviço'] >= REF]
agu = [n for n in plano if n.startswith('AR-') and ativ[n]['Próx. Serviço'] < REF and ativ[n]['Data Último Serviço'] + td(days=VALID) >= REF]
atr = [(n, plano[n][0], ativ[n]['Próx. Serviço']) for n in plano if ativ[n]['Próx. Serviço'] < REF and n not in agu]
INI_ROTA = dt.date(2026, 12, 7)
for n in agu:
    d0 = plano[n][0]
    if d0 < INI_ROTA:
        erros.append(('rota aguardando antes de 23/11', n, str(d0)))
    if d0 > ativ[n]['Data Último Serviço'] + td(days=VALID):
        erros.append(('rota aguardando depois do vencimento', n, str(d0)))
for l in L:
    if 'Base do ciclo (sistema)' not in l:
        continue
    if l['Base do ciclo (sistema)'] != str(plano[l['Asset Number']][0] - td(days=plano[l['Asset Number']][1])):
        erros.append(('base do ciclo', l['Asset Number']))
    sit = 'Aguardando 1º ciclo' if l['Asset Number'] in agu else ('Atrasada' if ativ[l['Asset Number']]['Próx. Serviço'] < REF else 'Futura')
    if l['Situação em 06/11'] != sit:
        erros.append(('situação', l['Asset Number']))
print('Aguardando 1º ciclo:', len(agu), sorted((str(plano[n][0]), n) for n in agu))
mov = [(n, (a - b).days) for n, a, b in fut if a != b]
print('Futuras', len(fut), 'movidas', len(mov), 'balanças', sum(1 for n, _ in mov if n.startswith('SCAL')), 'rotas', sum(1 for n, _ in mov if n.startswith('AR')), 'só dia na mesma semana', sum(1 for n, x in mov if seg(plano[n][0]) == seg(ativ[n]['Próx. Serviço'])), 'antecipadas', sum(1 for _, x in mov if x < 0), 'adiadas', sum(1 for _, x in mov if x > 0))
if mov:
    print('Deslocamento em semanas: médio', round(sum(abs(x) for _, x in mov) / len(mov) / 7, 2), 'máximo', round(max(abs(x) for _, x in mov) / 7, 2))
print('Atrasadas', len(atr), 'HH', sum(plano[n][2] for n, _, _ in atr), 'última data', max(a for _, a, _ in atr), rot(max(a for _, a, _ in atr)))
passa = [(n, str(a), str(b)) for n, a, b in fut if a > b]
AUT = {'AR-LC05-INST-Z21-009', 'AR-LC05-INST-Z21-010', 'AR-LC05-INST-Z21-011', 'AR-LC05-INST-Z21-012', 'AR-LC05-INST-Z21-013', 'SCAL-LC11-Z05-BL-003'}
for n, a_, b_ in fut:
    if a_ > b_ and n not in AUT:
        erros.append(('passa da Próx. Serviço sem autorização', n, a_, b_))
print('Passagens autorizadas (exceção):', [(n, (plano[n][0] - ativ[n]['Próx. Serviço']).days) for n in AUT if plano[n][0] > ativ[n]['Próx. Serviço']])
print('Passam da Próx. Serviço (futuras)', passa)
limb = {n: b['PRÓX. CALIBRAÇÃO'] for n, b in bal_as.items()}
plim = [(n, str(plano[n][0]), str(v)) for n, v in limb.items() if v >= REF and plano[n][0] > v]
print('Passam de PRÓX. CALIBRAÇÃO (1ª data)', plim)
print('A-3 e A-8 (PERIOD 153 × atividade 168), ciclos seguintes passam o limite:', [(t(bal_as[n]['TAG']), str(plano[n][0]), str(limb[n])) for n, b in bal_as.items() if b.get('PERIOD.') and b['PERIOD.'] < ativ[n]['Period.']])
print('Balanças vencidas em 06/11 e data planejada', sorted((str(plano[n][0]), t(bal_as[n]['TAG'])) for n, v in limb.items() if v < REF))
# ordem ainda restringe
print('Data limite por rota de pesos:')
limites = []
for n, rs in vinc.items():
    for r in rs:
        vence = ativ[r]['Data Último Serviço'] + td(days=VALID)
        d1 = next(x for x in serie(n, INI + td(days=7 * 400)) if x > vence)
        limites.append(((d1 - td(days=10) - plano[r][0]).days, r, t(bal_as[n]['TAG']), vence, d1, d1 - td(days=10), plano[r][0]))
for x in sorted(limites, key=lambda y: y[0])[:10]:
    print(f"  {x[1]:24} {x[2]:20} certificado vence {x[3]}  1ª balança depois {x[4]}  limite da rota {x[5]}  rota no plano {x[6]}  folga {x[0]} dias")
# preferência: 1ª calibração depois da rota entre 10 e 16 dias
pref = []
for n, rs in vinc.items():
    r = rs[0]
    for x in serie(r, FIM52):
        prim = next(y for y in serie(n, x + td(days=800)) if y >= x)
        o = (prim - x).days
        # antes da 1ª data da balança no plano só existe a própria âncora
        pref.append((n, r, str(x), str(prim), o, 10 <= o <= 16))
porpar = C.defaultdict(list)
for p in pref:
    porpar[(p[0], p[1])].append(p)
at = {k: all(p[5] for p in v) for k, v in porpar.items()}
print('Preferência 10 dias: pares que atendem', sum(at.values()), 'de', len(at), '| não atendem:', [(t(bal_as[k[0]]['TAG']), [(p[2], p[3], p[4]) for p in porpar[k] if not p[5]][:1]) for k, v in at.items() if not v])
print('Calibração dentro dos 10 dias depois da rota (ocorrências):', sum(1 for p in pref if p[4] < 10), '| mais de 16 dias:', sum(1 for p in pref if p[4] > 16))
# distribuição


def concentra(datas_por_dia):
    out = {}
    for d, ds in sorted(datas_por_dia.items()):
        cont = C.Counter(seg(x) for x in ds)
        mais1 = sum(1 for v in cont.values() if v > 1)
        semanas = sorted(cont)
        mx = 0
        for s in semanas:
            mx = max(mx, sum(cont[s + td(days=7 * k)] for k in range(4)))
        out[d] = dict(ocorr=len(ds), max4sem=mx, semanas_mais_de_1=mais1)
    return out


depois = C.defaultdict(list)
antes = C.defaultdict(list)
for n, alvo in paradas.items():
    depois[alvo].extend(serie(n, FIM52))
    a = ativ[n]
    x = a['Próx. Serviço']
    P = int(a['Period.'])
    while x <= FIM52:
        if x >= INI:
            antes[alvo].append(x)
        x += td(days=P)
ca, cd = concentra(antes), concentra(depois)
print('Concentração por dia de parada (cadência atual × plano):')
for d in sorted(cd):
    print(' ', d, 'antes', ca.get(d), '| depois', cd[d])
fer = {dt.date(2026, 11, 15), dt.date(2026, 11, 20), dt.date(2026, 12, 25), dt.date(2027, 1, 1), dt.date(2027, 3, 26), dt.date(2027, 4, 21), dt.date(2027, 5, 1), dt.date(2027, 9, 7), dt.date(2027, 10, 12), dt.date(2027, 11, 2), dt.date(2027, 11, 15)}
fer1 = [(n, str(plano[n][0])) for n in plano if plano[n][0] in fer]
ferS = sorted((str(x), n) for n in plano for x in serie(n, FIM52) if x in fer)
print('1ª data em feriado nacional', fer1, '| ocorrências em feriado nas 52 sem.', len(ferS), ferS)
print('ERROS', sorted(set(erros), key=str)[:30], 'total', len(set(erros)))
venc = sorted(plano[n][0] for n, v in limb.items() if v < REF)
at_dias = [(a - INI).days / 7 for _, a, _ in atr]
prec = sorted(((plano[n][0] - ativ[n]['Data Último Serviço']).days, n) for n, a, b in fut if a != b)
res = dict(precoce_menor=prec[0] if prec else None, precoce_ate56d=sum(1 for d, _ in prec if d <= 56), aguarda=len(agu), erros=len(set(erros)), semanas_acima=len(ac52), semanas_acima_3c=len(ac3), dias_acima=len(dac52), dias_acima_3c=len(dac3), pico=max(sem52.values()), maior_dia=max(dia3.values()), hh52=sum(sem52.values()), movidas=len(mov), so_dia=sum(1 for n, x in mov if seg(plano[n][0]) == seg(ativ[n]['Próx. Serviço'])),
           adiadas=sum(1 for _, x in mov if x > 0), desl_med=round(sum(abs(x) for _, x in mov) / len(mov) / 7, 2) if mov else 0, desl_max=round(max(abs(x) for _, x in mov) / 7, 2) if mov else 0, parada=f"{okc['fixo atende']}/{okc['fixo atende'] + okc['fixo não atende']}",
           violacoes=sum(1 for x in vio if x[3]), violacoes_3c=len(vio), passa_prox=len(passa), passa_lim=len(plim), zera=rot(max(a for _, a, _ in atr)), ultima_atrasada=str(max(a for _, a, _ in atr)), atraso_med_sem=round(sum(at_dias) / len(at_dias), 1), ultima_vencida=str(venc[-1]),
           pref_atende=sum(at.values()), pref_dentro10=sum(1 for p in pref if p[4] < 10), feriado_primeira=len(fer1), feriado_serie=len(ferS), hh_fds=sum(v for k, v in dia3.items() if k.isoweekday() >= 6), conc=cd)
print('JSON', json.dumps(res, ensure_ascii=False))
