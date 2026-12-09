"""Gera dados.js do protótipo "rodapé da Programação semanal" (03/12/2026).

Ocorrências = as do modelo do pbip-dual depois da regra da WO cancelada (6n, 03/12/2026), replicadas como em
_backup/2026-12-03-wo-cancelada/preparado/replica.py sobre as bases locais de basesorbit/ (eAM de 02/12/2026):
  - grade da Quasar (Recurso CS-CALIB): Último serviço (estimado = Próxima Execução - Intervalo) + k x Intervalo;
  - WOs não canceladas viram linhas "Planejado" (HH = Total Estimated Hours);
  - cobertura = maior entre Sched e Próxima Execução + (Ciclo - 1) x Intervalo, somando as CANCELADAS
    (data da grade = Pm Suggested Start Date; ignoradas as com data antes de hoje);
  - linha da grade coberta = só Ideal; não coberta = Ambas ("a lançar" no Planejado).
Atributos das atividades (área, diretoria, descrição legível, LOCALIZAÇÃO, pessoas) vêm de ../dicas-wo/dados.js.
Hoje = 03/12/2026 (Hoje do M; no Power BI [Data de Referência]).

Uso: python -I prototipos/rodape-programacao/gera_dados.py
"""
import collections
import datetime as dt
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from leitor import ler, tabela  # noqa: E402

RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..'))
HOJE = dt.date(2026, 12, 3)
SEMANAS = 60


def tx(v):
    if v is None:
        return None
    t = str(v).strip()
    return t or None


def num(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).strip().replace(',', '.'))
    except ValueError:
        return None


def dd(v):
    if v is None or (isinstance(v, str) and v.strip() in ('', '-')):
        return None
    return v.date() if isinstance(v, dt.datetime) else v


texto = open(os.path.join(RAIZ, 'prototipos', 'dicas-wo', 'dados.js'), encoding='utf-8').read()
META = {a['cod']: a for a in json.loads(texto[texto.index('{'):texto.rstrip().rindex(';')])['atividades']}

q = tabela(ler(os.path.join(RAIZ, 'basesorbit', 'quasar_atividades_contratada_c_cs_calib.xlsx'), 'ReportOutput'))
w = tabela(ler(os.path.join(RAIZ, 'basesorbit', 'WOs_contratada_c_cs_calib.xlsx'), 'ReportOutput'))

ativ, ordem = {}, []
for r in q:
    if tx(r.get('Recurso')) != 'CS-CALIB' or tx(r.get('Atividade')) is None:
        continue
    cod = tx(r['Atividade'])
    if cod in ativ:
        continue
    P = int(num(r.get('Intervalo em Dias')) or 0) or None
    prox = dd(r.get('Próxima Execução'))
    ue = dd(r.get('Dt Ultimo Serviço'))
    m = META.get(cod, {})
    ativ[cod] = dict(id=len(ordem), cod=cod, ativo=tx(r.get('Número do Ativo')), per=P, prox=prox.isoformat() if prox else None,
                     hh=num(r.get('HH')), ult=ue or (prox - dt.timedelta(days=P) if prox and P else None),
                     tipo=m.get('tipo'), area=m.get('area'), dir=m.get('dir'), desc=m.get('desc') or tx(r.get('Descrição')),
                     descL=m.get('descL'), local=m.get('local'), pessoas=m.get('pessoas') or 1)
    ordem.append(cod)
sem_meta = [c for c in ordem if c not in META]

WOS = []
for r in w:
    cod = tx(r.get('Asset Activity'))
    if cod not in ativ:
        continue
    c = num(r.get('Cycle Id'))
    ini, fim = r.get('Sched Start Date'), r.get('Sched Completion Date')
    WOS.append(dict(no=str(r.get('Work Order No')).strip(), a=cod, status=tx(r.get('Status')) or '',
                    cancel=(tx(r.get('Status')) or '').lower().startswith('cancel'), sched=dd(ini), pm=dd(r.get('Pm Suggested Start Date')),
                    ciclo=int(c) if c is not None else None, hh=num(r.get('Total Estimated Hours')),
                    dep=tx(r.get('Owning Department')), ini=ini.strftime('%H:%M') if isinstance(ini, dt.datetime) else None,
                    fim=fim.strftime('%H:%M') if isinstance(fim, dt.datetime) else None,
                    fimData=fim.date().isoformat() if isinstance(fim, dt.datetime) else None))


def esperada(x):
    d = ativ[x['a']]
    return dt.date.fromisoformat(d['prox']) + dt.timedelta(days=(x['ciclo'] - 1) * d['per']) if x['ciclo'] and d['prox'] and d['per'] else None


validas = [x for x in WOS if not x['cancel'] and x['sched']]
cob = collections.defaultdict(list)
for x in validas:
    e = esperada(x)
    cob[x['a']].append(x['sched'] if e is None or e < x['sched'] else e)
for x in WOS:                                       # regra A de 03/12: canceladas também cobrem a data da grade
    if not x['cancel']:
        continue
    g = x['pm'] or esperada(x)
    if g is None or g < HOJE:
        continue
    cob[x['a']].append(g if x['sched'] is None or x['sched'] < g else x['sched'])
ult = {a: max(v) for a, v in cob.items()}

FIM = HOJE + dt.timedelta(days=7 * SEMANAS)
oc = []
for cod, d in ativ.items():
    if not d['ult'] or not d['per']:
        continue
    k = 1
    while d['ult'] + dt.timedelta(days=k * d['per']) <= FIM:
        g = d['ult'] + dt.timedelta(days=k * d['per'])
        if g >= HOJE:
            oc.append(dict(a=d['id'], d=g.isoformat(), hh=d['hh'], vis='I' if cod in ult and g <= ult[cod] else 'A'))
        k += 1
wos_out = []
for x in validas:
    if x['sched'] < HOJE or x['sched'] > FIM:
        continue
    wos_out.append(dict(no=x['no'], status=x['status'], dep=x['dep'], ini=x['ini'], fim=x['fim'], fimData=x['fimData'], ciclo=x['ciclo']))
    oc.append(dict(a=ativ[x['a']]['id'], d=x['sched'].isoformat(), hh=x['hh'] if x['hh'] is not None else ativ[x['a']]['hh'], vis='P',
                   wo=len(wos_out) - 1))
oc.sort(key=lambda o: (o['d'], o['a']))
for a in ativ.values():
    a.pop('ult')


def semana(ini, vis):
    f = ini + dt.timedelta(days=6)
    return sum(o['hh'] for o in oc if o['vis'] in (vis, 'A') and ini <= dt.date.fromisoformat(o['d']) <= f)


if __name__ == '__main__':
    print('atividades', len(ativ), '· sem atributos do dicas-wo:', sem_meta)
    print('WOs', len(WOS), '· não canceladas', len(validas), '· canceladas', sum(x['cancel'] for x in WOS))
    for rot, ini in (('2026-S51', dt.date(2026, 12, 14)), ('2026-S52', dt.date(2026, 12, 21)), ('2026-S53', dt.date(2026, 12, 28)),
                     ('2027-S06', dt.date(2027, 2, 8)), ('2027-S26', dt.date(2027, 6, 28)), ('2027-S21', dt.date(2027, 5, 24))):
        print(rot, 'Ideal', semana(ini, 'I'), '· Planejado', semana(ini, 'P'))
    out = dict(hoje=HOJE.isoformat(), extracao='2026-12-02', semanas=SEMANAS, capSemana=35.0,
               atividades=[ativ[c] for c in ordem], wos=wos_out, ocorrencias=oc,
               geradoEm=dt.datetime.now().strftime('%d/%m/%Y %H:%M'))
    with open(os.path.join(AQUI, 'dados.js'), 'w', encoding='utf-8') as f:
        f.write('// Gerado por gera_dados.py — não editar à mão.\nwindow.DADOS = '
                + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print('dados.js gravado:', len(oc), 'ocorrências')

    # ---------- dados do Horizonte (mesmo formato de ../dicas-wo/dados.js, com a grade e as WOs de 02/12 e a regra da WO cancelada) ----------
    base = json.loads(texto[texto.index('{'):texto.rstrip().rindex(';')])
    R0 = HOJE - dt.timedelta(days=HOJE.weekday())
    lim = R0 + dt.timedelta(days=7 * 54)
    atv_h, grade_h, idx_h = [], {}, {}
    for c in ordem:
        a, m = ativ[c], META[c]
        idx_h[c] = a['id']
        atv_h.append(dict(id=a['id'], cod=c, ativo=a['ativo'], tipo=m['tipo'], tag=m['tag'], nome=m['nome'], per=a['per'], hh=a['hh'],
                          pessoas=a['pessoas'], dir=m['dir'], area=m['area'], prox=a['prox'], desc=a['desc'], descL=a['descL'], local=a['local']))
        g, k, p0 = [], 0, dt.date.fromisoformat(a['prox'])
        while p0 + dt.timedelta(days=k * a['per']) < lim:
            g.append((p0 + dt.timedelta(days=k * a['per'])).isoformat()); k += 1
        grade_h[str(a['id'])] = g
    wos_h = [dict(no=x['no'], a=idx_h[x['a']], data=x['sched'].isoformat(), hh=x['hh'] if x['hh'] is not None else ativ[x['a']]['hh'],
                  status=x['status'], ciclo=x['ciclo'] or 1, dep=x['dep'], ini=x['ini'], fim=x['fim'], fimData=x['fimData']) for x in validas]
    canc = {}
    for x in WOS:
        if not x['cancel']:
            continue
        g = x['pm'] or esperada(x)
        if g is None or g < HOJE:
            continue
        v = g if x['sched'] is None or x['sched'] < g else x['sched']
        canc[str(idx_h[x['a']])] = max(canc.get(str(idx_h[x['a']]), ''), v.isoformat())
    out_h = dict(referencia=R0.isoformat(), hoje=HOJE.isoformat(), extracao='2026-12-02', extracaoQuasar='2026-12-02', capSemana=35.0,
                 semanasMax=53, areas=base['areas'], atividades=atv_h, grade=grade_h, wos=wos_h, cobreCancel=canc,
                 geradoEm=dt.datetime.now().strftime('%d/%m/%Y %H:%M'))
    with open(os.path.join(AQUI, 'horizonte', 'dados-horizonte.js'), 'w', encoding='utf-8') as f:
        f.write('// Gerado por ../gera_dados.py — não editar à mão.\nwindow.DADOS = '
                + json.dumps(out_h, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print('horizonte/dados-horizonte.js gravado:', len(wos_h), 'WOs ·', len(canc), 'atividades com WO cancelada cobrindo a grade')
