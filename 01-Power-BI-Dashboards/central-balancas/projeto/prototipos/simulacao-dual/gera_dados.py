"""Gera dados.js do protótipo da Simulação dual (Ideal x Planejado) a partir dos relatórios do eAM (Orbit) em basesorbit/
e da planilha de controle (só para Diretoria/Área). Uso: python -I prototipos/simulacao-dual/gera_dados.py
Também imprime os números de referência (mesmas regras do app.js) para conferência."""
import datetime as dt, json, os, re, collections, warnings
import openpyxl
warnings.filterwarnings('ignore')

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')).replace('\\', '/') + '/'
CAP_SEMANA = 35.0           # 1 técnico, 7 h seg-sex, 0 h sáb (decisão de 23/11/2026)
SEMANAS_MAX = 52


def linhas(caminho, aba):
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    it = wb[aba].iter_rows(values_only=True)
    cab = [str(c).strip() if c is not None else '' for c in next(it)]
    return [dict(zip(cab, r)) for r in it]


def detalhes(caminho):
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    return {str(a): b for a, b in list(wb['ReportDetails'].iter_rows(values_only=True))[:2]}


def d(x):
    return x.date() if isinstance(x, dt.datetime) else x


rot = linhas(RAIZ + 'basesorbit/activitiesroutings_cscalib.xlsx', 'ReportOutput')
ativ = {r['Activity']: r for r in rot if r['Activity'] and r['Resource Code'] == 'CS-CALIB'}
qua = {r['Atividade']: r for r in linhas(RAIZ + 'basesorbit/quasar_atividades_contratada_c_cs_calib.xlsx', 'ReportOutput')
       if r['Atividade'] in ativ and r['Recurso'] == 'CS-CALIB'}
wos_brutos = [r for r in linhas(RAIZ + 'basesorbit/WOs_contratada_c_cs_calib.xlsx', 'ReportOutput') if r['Asset Activity'] in ativ]
ctrl = RAIZ + 'CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx'
dim = {r['Area'].strip(): r['Diretoria'].strip() for r in linhas(ctrl, 'ÁREAS E DIRETORIAS') if r['Area']}
AREA_SEMANAL = 'REFINARIA'      # decisão de 23/11/2026: o atendimento semanal fica na Diretoria e na Área REFINARIA (sem área virtual)
dim.setdefault(AREA_SEMANAL, 'REFINARIA')
bal = {str(r['Asset Number']).strip(): r for r in linhas(ctrl, 'BALANÇAS - GERAL') if r.get('Asset Number')}
pes = linhas(ctrl, 'PESOS - GERAL')
extracao = d(dt.datetime.strptime(detalhes(RAIZ + 'basesorbit/quasar_atividades_contratada_c_cs_calib.xlsx')['Generated Date'], '%d-%b-%Y'))
REF = extracao                                   # referência = data da extração (no Power BI: [Data de Referência])
assert REF.weekday() == 0, 'o protótipo assume referência numa segunda-feira'
FIM = REF + dt.timedelta(days=7 * SEMANAS_MAX)   # exclusivo

SIGLA = {'RED': 'REDUÇÃO', 'REF': 'REFINARIA', 'POR': 'PORTO', 'PAE': 'PAE'}


def rotulo_rota(desc):
    m = re.search(r'DO PESO (\S+)$', desc)
    if m:
        return 'Peso ' + m.group(1)
    m = re.search(r'DA BALANCA (?:DA )?(\S+)$', desc)
    return 'Pesos da balança ' + m.group(1) if m else desc[:40]


atividades, grade, wos = [], {}, []
ordenadas = sorted(qua.items(), key=lambda kv: (kv[1]['Número do Ativo'][:2] != 'SC', kv[1]['Número do Ativo']))
for i, (cod, q) in enumerate(ordenadas):
    ativo = q['Número do Ativo']
    per, hh = int(q['Intervalo em Dias']), float(q['HH'])
    prox = d(q['Próxima Execução'])
    m = re.search(r'-(RED|REF|POR|PAE)-', cod)
    if ativo.startswith('SCAL'):
        tipo = 'balanca'
        b = bal.get(ativo)
        area = (b['ÁREA'] or '').strip() if b else ''
        tag = str(b['TAG']).strip() if b else ativo
        nome = tag
    elif ativo.startswith('AR-'):
        tipo = 'rota'
        areas = collections.Counter((p['ÁREA'] or '').strip() for p in pes
                                    if p.get('Asset Route') == ativo and p.get('Manutenível') not in (False, 0, '0'))
        area = areas.most_common(1)[0][0] if areas else ''
        tag = ativo
        nome = rotulo_rota(q['Descrição da Atividade'])
    else:
        tipo = 'semanal'
        area = AREA_SEMANAL
        tag = ativo
        nome = 'Atendimento semanal'
    diretoria = dim.get(area) or SIGLA.get(m.group(1) if m else '', '')
    atividades.append(dict(id=i, cod=cod, ativo=ativo, tipo=tipo, tag=tag, nome=nome, per=per, hh=hh,
                           pessoas=int(q['Qtde Técnicos'] or 1), dir=diretoria, area=area, prox=prox.isoformat(),
                           desc=q['Descrição da Atividade']))
    assert prox >= REF, 'há atividade atrasada: o protótipo não trata'
    g, k = [], 0
    while prox + dt.timedelta(days=per * k) < FIM:
        g.append((prox + dt.timedelta(days=per * k)).isoformat())
        k += 1
    grade[i] = g
idx = {a['cod']: a['id'] for a in atividades}
for w in wos_brutos:
    if str(w['Status']).startswith('Cancelled'):
        continue
    wos.append(dict(no=str(w['Work Order No']), a=idx[w['Asset Activity']], data=d(w['Sched Start Date']).isoformat(),
                    hh=float(w['Total Estimated Hours'] or 0), status=w['Status'], ciclo=int(w['Cycle Id'])))
wos.sort(key=lambda x: (x['a'], x['data']))


# ---------------- referência (mesmas regras do app.js; regras de 23/11/2026) ----------------
# Grade da Quasar = último serviço + k x Intervalo (k >= 1); último serviço ESTIMADO = Próxima - Intervalo (a Quasar ainda não o traz),
#             logo grade = Próxima + k x Intervalo, k >= 0. A WO nunca recalcula a grade.
# Data esperada da WO = Próxima Execução + (Cycle Id - 1) x Intervalo; WO reagendada = Sched diferente da esperada (alerta).
# Atrasada  = WO aberta com Sched antes da referência (só no Planejado): fica FORA das semanas e da demanda (coluna/KPI próprios).
# Cobertura de WO = MIN(1, HH das WOs na janela / HH previstos pela grade).
# Ideal     = a grade da Quasar.
# Planejado = WOs do eAM (data e HH da própria WO) + a parte da grade que cai DEPOIS da última Sched de cada atividade ("a lançar",
#             só comparação por data, sem casamento; proposta a confirmar). Atividade sem WO: toda a grade é "a lançar" (e alerta).
#             "Depois da última WO" = depois de max(Sched, data esperada do ciclo) de cada WO: assim uma WO atrasada/adiantada não
#             faz o mesmo serviço contar de novo como "a lançar" (nos dados reais Sched = esperada em 139 de 139: nada muda).
def seg(dd):
    return dd - dt.timedelta(days=dd.weekday())


def isemana(dd):
    return (seg(dd) - REF).days // 7


def esperada(w):
    a = atividades[w['a']]
    return dt.date.fromisoformat(a['prox']) + dt.timedelta(days=a['per'] * (w['ciclo'] - 1))


def fora_da_grade(a, dd):
    # regra por DATA (23/11/2026, 3ª rodada): grade = último serviço estimado (Próxima - Intervalo) + k x Intervalo, k >= 1
    s = (dd - (dt.date.fromisoformat(a['prox']) - dt.timedelta(days=a['per']))).days
    return s < a['per'] or s % a['per'] != 0


def ocorrencias(modo):
    out = []   # (atividade, data, hh, origem)
    for a in atividades:
        ws = [w for w in wos if w['a'] == a['id']]
        if modo == 'ideal' or not ws:
            out += [(a, dt.date.fromisoformat(g), a['hh'], 'grade') for g in grade[a['id']]]
            continue
        out += [(a, dt.date.fromisoformat(w['data']), w['hh'], 'wo') for w in ws]
        ultima = max(max(dt.date.fromisoformat(w['data']), esperada(w)) for w in ws)
        out += [(a, dt.date.fromisoformat(g), a['hh'], 'alancar') for g in grade[a['id']] if dt.date.fromisoformat(g) > ultima]
    return out


def alertas():
    sem_wo = [a for a in atividades if not any(w['a'] == a['id'] for w in wos)]
    hh_div = [w for w in wos if abs(w['hh'] - atividades[w['a']]['hh']) > 1e-9]
    buracos = []   # ciclos que faltam entre a menor e a maior Cycle Id da atividade
    for a in atividades:
        cs = sorted(w['ciclo'] for w in wos if w['a'] == a['id'])
        for x, y in zip(cs, cs[1:]):
            if y - x > 1:
                buracos.append((a['tag'], x, y))
    reagendadas = [w for w in wos if fora_da_grade(atividades[w['a']], dt.date.fromisoformat(w['data']))]
    return sem_wo, hh_div, buracos, reagendadas


def calcula(n_sem, modo):
    sem = [0.0] * n_sem
    for a, dd, hh, o in ocorrencias(modo):
        k = isemana(dd)
        if 0 <= k < n_sem:
            sem[k] += hh
    dem = sum(sem)
    ideal = sum(hh for a, dd, hh, o in ocorrencias('ideal') if 0 <= isemana(dd) < n_sem)
    wo = sum(hh for a, dd, hh, o in ocorrencias('planejado') if o == 'wo' and 0 <= isemana(dd) < n_sem)
    ocorr = sum(1 for a, dd, hh, o in ocorrencias(modo) if 0 <= isemana(dd) < n_sem)
    acima = [(k, v) for k, v in enumerate(sem) if v > CAP_SEMANA + 1e-9]
    atr = [w for w in wos if dt.date.fromisoformat(w['data']) < REF] if modo == 'planejado' else []
    # Próxima Execução da Quasar vencida sem WO (nos dois modos; hoje 0: o assert abaixo da leitura garante prox >= REF)
    return dict(n=n_sem, ocorr=ocorr, demanda=dem, cap=CAP_SEMANA * n_sem, folga=CAP_SEMANA * n_sem - dem, acima=acima,
                pico=max((v, k) for k, v in enumerate(sem)), previsto=ideal, hhWO=wo, cobertura=min(1.0, wo / ideal) if ideal else 0,
                atrasadas=len(atr), hhAtrasadas=sum(w['hh'] for w in atr))


if __name__ == '__main__':
    bal_n = sum(a['tipo'] == 'balanca' for a in atividades)
    rot_n = sum(a['tipo'] == 'rota' for a in atividades)
    print(f'atividades {len(atividades)} (balanças {bal_n}, rotas {rot_n}, semanal {len(atividades) - bal_n - rot_n}); '
          f'WOs não canceladas {len(wos)}; ref {REF}')
    print('por periodicidade:', dict(collections.Counter(a['per'] for a in atividades)))
    print('por diretoria:', dict(collections.Counter(a['dir'] for a in atividades)))
    for n in (12, 26, 52):
        for modo in ('ideal', 'planejado'):
            r = calcula(n, modo)
            print(n, modo, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
    print('alertas (sem WO, HH divergente, buracos, reagendadas):', [len(x) for x in alertas()])
    ate = {a['id']: max((w['data'] for w in wos if w['a'] == a['id']), default=None) for a in atividades}
    print('WOs até (máx):', max(v for v in ate.values() if v), 'mín:', min(v for v in ate.values() if v))
    print('semanal WOs:', [(w['data'], w['hh']) for w in wos if atividades[w['a']]['tipo'] == 'semanal'])
    out = dict(referencia=REF.isoformat(), extracao=extracao.isoformat(), capSemana=CAP_SEMANA, semanasMax=SEMANAS_MAX,
               areas=sorted([{'area': k, 'diretoria': v} for k, v in dim.items()], key=lambda x: x['area']),
               atividades=atividades, grade={str(k): v for k, v in grade.items()}, wos=wos,
               geradoEm=dt.datetime.now().strftime('%d/%m/%Y %H:%M'))
    with open(os.path.join(os.path.dirname(__file__), 'dados.js'), 'w', encoding='utf-8') as f:
        f.write('// Gerado por gera_dados.py — não editar à mão.\nwindow.DADOS = '
                + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print('dados.js gravado')
