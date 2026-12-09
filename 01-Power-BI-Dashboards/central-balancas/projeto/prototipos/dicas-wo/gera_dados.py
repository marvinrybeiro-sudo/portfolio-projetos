"""Gera dados.js do protótipo "dicas da WO" (Horizonte de Atividades + Programação semanal), 02/12/2026.

Fontes (cópias locais; nenhuma leitura nova além das que o modelo já faz):
  - Atividades, intervalo, HH, pessoas, Próxima Execução, Área/Diretoria: as mesmas do protótipo aprovado
    (prototipos/simulacao-dual/dados.js = Quasar CS-CALIB + Activity Routing de 23/11 + planilha de controle);
  - WOs: basesorbit/WOs_contratada_c_cs_calib.xlsx ("XXEAM Work Order Details", o MESMO arquivo que WOs_Base/Fato_WO leem):
    Work Order No, Status, Sched Start Date, Sched Completion Date, Owning Department, Total Estimated Hours, Cycle Id;
  - LOCALIZAÇÃO: aba BALANÇAS - GERAL da planilha de controle local (= Fato_Balanca_Calibracao[LocalizacaoOperacional]).
Referência = segunda-feira da semana da extração das WOs (no Power BI: [Data de Referência]).

Uso: python -I prototipos/dicas-wo/gera_dados.py   (leva ~40 s: o relatório de WOs tem ~80 mil linhas)
"""
import collections
import datetime as dt
import json
import os
import re
import warnings

import openpyxl

warnings.filterwarnings('ignore')
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..'))
SEMANAS_MAX = 52

# ---------- regra da descrição legível (a mesma proposta para o M de Dim_Atividade_eAM[DescricaoLegivel]) ----------
# 1) tira o prefixo de periodicidade "168D " (a dica mostra "a cada 168 dias" na linha Data);
# 2) tira o Asset Number no fim, quando é o da própria atividade (a dica tem a linha Asset Number);
# 3) "ROTA ANUAL DE" / "ROTA SEMESTRAL DE" → "Rota de" (a periodicidade já está na linha Data);
# 4) palavra sem dígito → minúscula, com acento pelo dicionário abaixo; palavra com dígito (códigos) fica como está;
# 5) primeira letra maiúscula.
ACENTOS = {'CALIBRACAO': 'calibração', 'CERTIFICACAO': 'certificação', 'BALANCA': 'balança', 'BALANCAS': 'balanças',
           'ELABORACAO': 'elaboração'}
PERIODOS = {'ANUAL', 'SEMESTRAL', 'TRIMESTRAL', 'MENSAL', 'SEMANAL'}


def legivel(desc, ativo):
    p = (desc or '').split()
    if p and re.fullmatch(r'\d+D', p[0]):
        p = p[1:]
    if p and p[-1] == ativo:
        p = p[:-1]
    if len(p) > 2 and p[0] == 'ROTA' and p[1] in PERIODOS:
        p = [p[0]] + p[2:]
    s = ' '.join(x if re.search(r'\d', x) else ACENTOS.get(x, x.lower()) for x in p)
    return s[:1].upper() + s[1:]


def linhas(caminho, aba):
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    it = wb[aba].iter_rows(values_only=True)
    cab = [str(c).strip() if c is not None else '' for c in next(it)]
    return [dict(zip(cab, r)) for r in it]


def gerado(caminho):
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    det = {str(a): b for a, b in list(wb['ReportDetails'].iter_rows(values_only=True))[:2]}
    return dt.datetime.strptime(det['Generated Date'], '%d-%b-%Y').date()


texto = open(os.path.join(RAIZ, 'prototipos', 'simulacao-dual', 'dados.js'), encoding='utf-8').read()
BASE = json.loads(texto[texto.index('{'):texto.rstrip().rindex(';')])
ATIV = BASE['atividades']
idx = {a['cod']: a['id'] for a in ATIV}

ctrl = os.path.join(RAIZ, 'CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx')
loc = {str(r['Asset Number']).strip(): (str(r['LOCALIZAÇÃO']).strip() if r.get('LOCALIZAÇÃO') else None)
       for r in linhas(ctrl, 'BALANÇAS - GERAL') if r.get('Asset Number')}
for a in ATIV:
    a['descL'] = legivel(a['desc'], a['ativo'])
    a['local'] = loc.get(a['ativo']) if a['tipo'] == 'balanca' else None   # pesos não têm LOCALIZAÇÃO na planilha

arq_wo = os.path.join(RAIZ, 'basesorbit', 'WOs_contratada_c_cs_calib.xlsx')
EXTR_WO = gerado(arq_wo)
REF = EXTR_WO - dt.timedelta(days=EXTR_WO.weekday())
FIM = REF + dt.timedelta(days=7 * SEMANAS_MAX)

wos, canceladas, cab_ok = [], [], None
wb = openpyxl.load_workbook(arq_wo, read_only=True, data_only=True)
it = wb['ReportOutput'].iter_rows(values_only=True)
cab = [str(c).strip() if c is not None else '' for c in next(it)]
for col in ('Work Order No', 'Asset Activity', 'Status', 'Sched Start Date', 'Sched Completion Date', 'Owning Department',
            'Total Estimated Hours', 'Cycle Id', 'Asset Number'):
    assert col in cab, f'coluna ausente no relatório de WOs: {col}'
for linha in it:
    r = dict(zip(cab, linha))
    if r.get('Asset Activity') not in idx:
        continue
    no = str(r['Work Order No']).strip()
    if str(r.get('Status') or '').lower().startswith('cancel'):
        canceladas.append(no)
        continue
    ini, fim = r['Sched Start Date'], r['Sched Completion Date']
    wos.append(dict(no=no, a=idx[r['Asset Activity']], data=ini.date().isoformat(), hh=float(r.get('Total Estimated Hours') or 0),
                    status=r['Status'], ciclo=int(r['Cycle Id'] or 1), dep=(r.get('Owning Department') or '').strip() or None,
                    ini=ini.strftime('%H:%M'), fim=fim.strftime('%H:%M') if fim else None,
                    fimData=fim.date().isoformat() if fim else None))
wos.sort(key=lambda w: (w['a'], w['data']))

grade = {}
for a in ATIV:
    p, per, g, k = dt.date.fromisoformat(a['prox']), a['per'], [], 0
    assert p >= REF, f"atividade atrasada ({a['cod']}): o protótipo não trata"
    while p + dt.timedelta(days=per * k) < FIM:
        g.append((p + dt.timedelta(days=per * k)).isoformat())
        k += 1
    grade[str(a['id'])] = g

if __name__ == '__main__':
    print(f'extração WOs {EXTR_WO} · referência {REF}')
    print(f'WOs não canceladas: {len(wos)} · canceladas: {len(canceladas)} {canceladas}')
    print('status:', collections.Counter(w['status'] for w in wos))
    print('horário (início, fim):', collections.Counter((w['ini'], w['fim']) for w in wos).most_common())
    print('fim em outro dia:', sum(1 for w in wos if w['fimData'] and w['fimData'] != w['data']), '· sem fim:', sum(1 for w in wos if not w['fim']))
    bal = [a for a in ATIV if a['tipo'] == 'balanca']
    print(f"balanças com LOCALIZAÇÃO: {sum(1 for a in bal if a['local'])} de {len(bal)}")
    print('descrição legível: maior', max(len(a['descL']) for a in ATIV), 'caracteres')
    por_dep = collections.Counter(w['dep'] or '(vazio)' for w in wos)
    out = dict(referencia=REF.isoformat(), extracao=EXTR_WO.isoformat(), extracaoQuasar=BASE.get('extracao'),
               capSemana=BASE['capSemana'], semanasMax=SEMANAS_MAX, areas=BASE['areas'], atividades=ATIV, grade=grade,
               wos=wos, porDepartamento=por_dep.most_common(), canceladas=canceladas, acentos=ACENTOS,
               geradoEm=dt.datetime.now().strftime('%d/%m/%Y %H:%M'))
    with open(os.path.join(AQUI, 'dados.js'), 'w', encoding='utf-8') as f:
        f.write('// Gerado por gera_dados.py — não editar à mão.\nwindow.DADOS = '
                + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print('dados.js gravado')
