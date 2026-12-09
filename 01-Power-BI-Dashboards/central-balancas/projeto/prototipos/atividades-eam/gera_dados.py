"""Gera dados.js do protótipo "Atividades eAM" (Central de Balanças) a partir dos relatórios do Orbit em basesorbit/.
Uso: python -I prototipos/atividades-eam/gera_dados.py   (só lê as planilhas; escreve dados.js ao lado)
Filtros: Recurso CS-CALIB (Activities Routing e Quasar) e WOs cuja Asset Activity é uma das 95 atividades.
Diretoria = sigla do código da atividade (RED/REF/POR/PAE). Nada é inventado: o que a base não traz fica de fora."""
import datetime as dt, json, os, re, collections, warnings
import openpyxl
warnings.filterwarnings('ignore')
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')).replace('\\', '/') + '/'
SIGLA = {'RED': 'REDUÇÃO', 'REF': 'REFINARIA', 'POR': 'PORTO', 'PAE': 'PAE'}
ANTIGA = 'Y1ZSCALE-IN-INSPSCALE-OFCEL001'      # activity formal antiga das balanças do laboratório Z26 (duplicatas)


def aba(caminho, nome='ReportOutput'):
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    it = wb[nome].iter_rows(values_only=True)
    cab = [str(c).strip() if c is not None else '' for c in next(it)]
    return [dict(zip(cab, r)) for r in it]


def gerada(caminho):
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    return {str(a): b for a, b in list(wb['ReportDetails'].iter_rows(values_only=True))[:2]}['Generated Date']


def dia(x):
    return x.date().isoformat() if isinstance(x, dt.datetime) else None


B = RAIZ + 'basesorbit/'
rot = {r['Activity']: r for r in aba(B + 'activitiesroutings_cscalib.xlsx') if r['Activity'] and r['Resource Code'] == 'CS-CALIB'}
qua = {r['Atividade']: r for r in aba(B + 'quasar_atividades_contratada_c_cs_calib.xlsx') if r['Atividade'] in rot and r['Recurso'] == 'CS-CALIB'}
todas = aba(B + 'WOs_contratada_c_cs_calib.xlsx')
wos_brutos = [r for r in todas if r['Asset Activity'] in rot]
extracao = dt.datetime.strptime(gerada(B + 'quasar_atividades_contratada_c_cs_calib.xlsx'), '%d-%b-%Y').date()
assert len(rot) == len(qua) == 95, (len(rot), len(qua))

# pesos por rota (asset_routes: 1 linha por peso associado; só as rotas das 95 atividades, vigentes)
rotas_ar = {q['Número do Ativo'] for q in qua.values() if q['Número do Ativo'].startswith('AR-')}
pesos = collections.defaultdict(set)
for r in aba(B + 'asset_routes_cs_calib.xlsx'):
    if r['Asset Number'] in rotas_ar and r['Associated Asset Number'] and r['Effectice To Date'] is None:
        pesos[r['Asset Number']].add(r['Associated Asset Number'])


def rotulo_rota(desc):
    m = re.search(r'DO PESO (\S+)$', desc)
    if m:
        return 'Peso ' + m.group(1)
    m = re.search(r'DA BALANCA (?:DA )?(\S+)$', desc)
    return 'Pesos da balança ' + m.group(1) if m else desc[:40]


atividades = []
for i, (cod, q) in enumerate(sorted(qua.items(), key=lambda kv: (kv[0][4:8], kv[0]))):
    ativo, r = q['Número do Ativo'], rot[cod]
    sig = re.search(r'-(RED|REF|POR|PAE)-', cod).group(1)
    if ativo.startswith('SCAL'):
        tipo, nome = 'balanca', re.sub(r'^SCAL-[A-Z0-9]+-', '', ativo)
    elif ativo.startswith('AR-'):
        tipo, nome = 'rota', rotulo_rota(q['Descrição da Atividade'])
    else:
        tipo, nome = 'semanal', 'Atendimento semanal'
    atividades.append(dict(id=i, cod=cod, ativo=ativo, tipo=tipo, nome=nome, dir=SIGLA[sig], per=int(q['Intervalo em Dias']),
                           hh=float(q['HH']), tec=int(q['Qtde Técnicos']), prox=dia(q['Próxima Execução']),
                           ultimo=dia(q['Dt Ultimo Serviço']), desc=q['Descrição da Atividade'], pesos=len(pesos.get(ativo, ())),
                           dept=r['Assigned Department'], op=str(r['Operation Seq']), seqres=q['Seq Res'], recurso=q['Recurso'],
                           sched=r['Schedule'], assoc=r['Active Association Exists'], statusQ=q['Status'],
                           criada=dia(r['Creation Date']), criador=str(r['Created By']).strip(' ,')))
idx = {a['cod']: a['id'] for a in atividades}
wos = [dict(no=str(w['Work Order No']), a=idx[w['Asset Activity']], data=dia(w['Sched Start Date']), ciclo=int(w['Cycle Id']),
            status=w['Status'], tipo=w['Work Order Type'], dept=w['Owning Department'], hh=float(w['Total Estimated Hours'] or 0),
            criador=str(w['WO Creator']).strip(' ,'), criada=dia(w['WO Create Date']), atv=w['Activity Type'])
       for w in wos_brutos]
wos.sort(key=lambda x: (x['a'], x['data']))

# duplicatas: WOs ainda abertas da activity ANTIGA; "no escopo" = ativo é uma das balanças das 95
ativos_bal = {a['ativo']: a['id'] for a in atividades if a['tipo'] == 'balanca'}
dups = [dict(no=str(w['Work Order No']), ativo=w['Asset Number'], status=w['Status'], data=dia(w['Sched Start Date']), a=ativos_bal.get(w['Asset Number']))
        for w in todas if w['Asset Activity'] == ANTIGA and w['Status'] in ('Unreleased', 'Released', 'Draft')]
d = dict(extracao=extracao.isoformat(), atividades=atividades, wos=wos, dups=dups)
with open(os.path.join(os.path.dirname(__file__), 'dados.js'), 'w', encoding='utf-8') as f:
    f.write('// Gerado por gera_dados.py — não editar à mão.\nwindow.DADOS = ' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';\n')

# ---- números de referência para conferir com o app.js ----
C = collections.Counter
print('extração', extracao, '| atividades', len(atividades), dict(C(a['tipo'] for a in atividades)), '| WOs', len(wos))
print('intervalo', sorted(C(a['per'] for a in atividades).items()), '| dir', dict(C(a['dir'] for a in atividades)))
print('HH total', sum(a['hh'] for a in atividades), '| pesos nas rotas', sum(a['pesos'] for a in atividades), '| rotas sem pesos', [a['cod'] for a in atividades if a['tipo'] == 'rota' and not a['pesos']])
print('WO tipo', dict(C(w['tipo'] for w in wos)), '| dept', dict(C(w['dept'] for w in wos)), '| status', dict(C(w['status'] for w in wos)))
print('ciclo extra', sum(1 for w in wos if w['ciclo'] > 1 and atividades[w['a']]['tipo'] != 'semanal'), '| atividades com WO', len({w['a'] for w in wos}))
print('dups abertas', len(dups), dict(C(x['status'] for x in dups)), 'no escopo', sum(1 for x in dups if x['a'] is not None), 'fora', [x['ativo'] for x in dups if x['a'] is None])
print('mês próxima', sorted(C(a['prox'][:7] for a in atividades).items()))
