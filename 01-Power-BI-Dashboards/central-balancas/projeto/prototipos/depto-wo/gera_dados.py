"""Gera dados.js do protótipo "departamento da WO" (Horizonte de Atividades + Programação semanal).

Fontes (extrações mais recentes em basesorbit/):
  - Quasar CS-CALIB e Activity Routing: 23/11/2026 (atividades, intervalo, HH, Próxima Execução);
  - WOs: relatório de 30/11/2026 ("XXEAM Work Order Operation Resources - New"): Work Order Number, Status,
    WO Scheduled Start Date, Qty Required (HH), Owning Department (= Fato_WO[DepartamentoWO] no modelo);
  - Área/Diretoria: planilha de controle local (19/11), como em prototipos/simulacao-dual/gera_dados.py.
O ciclo de cada WO vem do relatório antigo (prototipos/simulacao-dual/dados.js, 23/11), que tem Cycle Id; o novo não tem.
Referência = 30/11/2026 (segunda-feira da extração das WOs; no Power BI: [Data de Referência]).

Uso: python -I prototipos/depto-wo/gera_dados.py   (imprime a conferência de WOs por departamento)
"""
import collections
import datetime as dt
import json
import os
import warnings

import openpyxl

warnings.filterwarnings('ignore')
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..'))
SEMANAS_MAX = 52


def linhas(caminho, aba):
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    it = wb[aba].iter_rows(values_only=True)
    cab = [str(c).strip() if c is not None else '' for c in next(it)]
    return [dict(zip(cab, r)) for r in it]


def gerado(caminho):
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    det = {str(a): b for a, b in list(wb['ReportDetails'].iter_rows(values_only=True))[:2]}
    return dt.datetime.strptime(det['Generated Date'], '%d-%b-%Y').date()


def d(x):
    return x.date() if isinstance(x, dt.datetime) else x


# atividades, áreas e ciclos do protótipo aprovado (mesmas fontes: Quasar/Routing de 23/11 + controle local)
texto = open(os.path.join(RAIZ, 'prototipos', 'simulacao-dual', 'dados.js'), encoding='utf-8').read()
BASE = json.loads(texto[texto.index('{'):texto.rstrip().rindex(';')])
ATIV = BASE['atividades']
idx = {a['cod']: a['id'] for a in ATIV}
ciclo_antigo = {w['no']: w['ciclo'] for w in BASE['wos']}

arq_wo = os.path.join(RAIZ, 'basesorbit', 'WOs_contratada_c_cs_calib.xlsx')
arq_q = os.path.join(RAIZ, 'basesorbit', 'quasar_atividades_contratada_c_cs_calib.xlsx')
EXTR_WO, EXTR_Q = gerado(arq_wo), gerado(arq_q)
REF = EXTR_WO - dt.timedelta(days=EXTR_WO.weekday())          # segunda-feira da extração das WOs
FIM = REF + dt.timedelta(days=7 * SEMANAS_MAX)                # exclusivo

wos, canceladas, fora = [], [], []
for r in linhas(arq_wo, 'ReportOutput'):
    no = r.get('Work Order Number')
    if no is None:
        continue
    if str(r.get('Status') or '').lower().startswith('cancel'):
        canceladas.append(str(no))
        continue
    if r['Asset Activity'] not in idx:
        fora.append(str(no))
        continue
    no = str(no)
    wos.append(dict(no=no, a=idx[r['Asset Activity']], data=d(r['WO Scheduled Start Date']).isoformat(),
                    hh=float(r.get('Qty Required') or 0), status=r['Status'], ciclo=ciclo_antigo.get(no, 1),
                    dep=(r.get('Owning Department') or '').strip() or None))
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
    por_dep = collections.Counter(w['dep'] or '(vazio)' for w in wos)
    print(f'extração WOs {EXTR_WO} · Quasar {EXTR_Q} · referência {REF}')
    print(f'WOs não canceladas: {len(wos)} · canceladas: {len(canceladas)} {canceladas} · fora das 95 atividades: {len(fora)}')
    print('WOs por Owning Department:')
    for dep, n in por_dep.most_common():
        print(f'  {dep:12s} {n:4d}')
    atv_dep = collections.defaultdict(set)
    for w in wos:
        atv_dep[w['a']].add(w['dep'])
    print('atividades com WOs em mais de um departamento:', sum(len(v) > 1 for v in atv_dep.values()))
    print('sem ciclo no relatório antigo:', sum(w['no'] not in ciclo_antigo for w in wos))
    out = dict(referencia=REF.isoformat(), extracao=EXTR_WO.isoformat(), extracaoQuasar=EXTR_Q.isoformat(),
               capSemana=BASE['capSemana'], semanasMax=SEMANAS_MAX, areas=BASE['areas'], atividades=ATIV, grade=grade,
               wos=wos, porDepartamento=por_dep.most_common(), canceladas=canceladas,
               geradoEm=dt.datetime.now().strftime('%d/%m/%Y %H:%M'))
    with open(os.path.join(AQUI, 'dados.js'), 'w', encoding='utf-8') as f:
        f.write('// Gerado por gera_dados.py — não editar à mão.\nwindow.DADOS = '
                + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print('dados.js gravado')
