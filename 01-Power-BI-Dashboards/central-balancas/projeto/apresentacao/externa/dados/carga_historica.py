# -*- coding: utf-8 -*-
"""Carga de calibracao ESTIMADA (01/12/2025 a 29/11/2026) x plano v6 (14/12/2026 a 12/12/2027).
Rodar: python -I apresentacao/externa/dados/carga_historica.py
Nao e registro de atendimentos: usa as datas de ultima calibracao guardadas em copias da planilha de controle,
com o HH padrao atual de cada atividade. O atendimento semanal (7 HH) fica fora dos dois lados."""
import openpyxl, warnings, json, csv, datetime as D, collections as C, pathlib
warnings.filterwarnings('ignore')
AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
CTRL = 'CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx'
INI, FIM = D.date(2025, 12, 1), D.date(2026, 11, 29)
PINI = D.date(2026, 12, 14)
PFIM = PINI + D.timedelta(363)
TETO = 35


def aba(f, n):
    wb = openpyxl.load_workbook(RAIZ / f, read_only=True, data_only=True)
    r = [x for x in wb[n].iter_rows(values_only=True) if any(c is not None for c in x)]
    h = [str(c).strip() if c else '' for c in r[0]]
    return [dict(zip(h, x)) for x in r[1:]]


def t(v):
    return ' '.join(str(v if v is not None else '').split()).upper()


def data(r):
    for k in ('ÚLTIMA CALIBRAÇÃO', 'ÚLT. CALIBRAÇÃO'):
        if isinstance(r.get(k), D.datetime):
            return r[k].date()


# atividades atuais: HH e periodo (59 balancas + 35 rotas)
ATV = {t(r['Asset Number']): (float(r['HH']), int(r['Period.']), t(r['tipo atividade']))
       for r in aba(CTRL, 'ATIVIDADES')}

bal_ctrl = aba(CTRL, 'BALANÇAS - GERAL')
pes_ctrl = aba(CTRL, 'PESOS - GERAL')
tag_bal = {t(r['TAG']): t(r['Asset Number']) for r in bal_ctrl if r['Asset Number']}


def chave_p(r):
    return (t(r.get('TAG')), t(r.get('MARCAÇÃO')), t(r.get('VALOR NOMINAL')))


rota_de = C.defaultdict(set)
for r in pes_ctrl:
    if r.get('Asset Route'):
        rota_de[chave_p(r)].add(t(r['Asset Route']))
rota_asset = {t(r['Asset Number']): t(r['Asset Route']) for r in pes_ctrl
              if r.get('Asset Number') and r.get('Asset Route')}

# copias da planilha, da mais antiga para a mais nova
COPIAS = [
    ('db_original_auditar.xlsx', 'BALANÇAS - LEVANTAMENTO CONTRATADAC', 'PESOS - LEVANTAMENTO CONTRATADAC'),
    ('db_original_auditar.xlsx', 'BALANÇAS - GERAL', None),
    ('_backup/2026-10-22-correcoes-balancas/CONTROLE AUXILIAR_antes-das-correcoes-1527.xlsx', 'BALANÇAS - GERAL', 'PESOS - GERAL'),
    ('balanceamento/CONTROLE AUXILIAR DE PLANEJAMENTO - com base do ciclo.xlsx', 'BALANÇAS - GERAL', 'PESOS - GERAL'),
    (CTRL, 'BALANÇAS - GERAL', 'PESOS - GERAL')]
brutos = []
sem = C.Counter()
for ordem, (f, ab, ap) in enumerate(COPIAS):
    for r in aba(f, ab):
        d = data(r)
        if not d or not INI <= d <= FIM:
            continue
        a = next((x for x in (t(r.get('Asset Number')), t(r.get('ATIVO')), tag_bal.get(t(r.get('TAG')), '')) if x in ATV), None)
        if a:
            brutos.append((a, d, ordem))
        else:
            sem['linha de balanca sem atividade'] += 1
    if ap:
        for r in aba(f, ap):
            d = data(r)
            if not d or not INI <= d <= FIM:
                continue
            rt = rota_asset.get(t(r.get('Asset Number')))
            if not rt:
                s = rota_de.get(chave_p(r), set())
                rt = next(iter(s)) if len(s) == 1 else None
            if rt in ATV:
                brutos.append((rt, d, ordem))
            else:
                sem['linha de peso sem rota identificada'] += 1


def eventos(lista, janela=30):
    """Datas do mesmo ativo/rota a ate `janela` dias = uma visita; vale a data da copia mais nova (a mais frequente)."""
    por = C.defaultdict(list)
    for a, d, o in lista:
        por[a].append((d, o))
    ev = []
    for a, v in por.items():
        grupos = []
        for d, o in sorted(v):
            if grupos and (d - grupos[-1][-1][0]).days <= janela:
                grupos[-1].append((d, o))
            else:
                grupos.append([(d, o)])
        for g in grupos:
            mo = max(o for _, o in g)
            d = C.Counter(d for d, o in g if o == mo).most_common(1)[0][0]
            ev.append((a, d, ATV[a][0], ATV[a][2]))
    return ev


hist = eventos(brutos)
so_atual = eventos([x for x in brutos if x[2] == len(COPIAS) - 1])

# plano v6 (mesmas atividades, sem o semanal)
sol = json.load(open(RAIZ / 'final_balance/PROJETO_BALANCEAMENTO_CALIBRACAO_v6/04_Codigo_Algoritmo/v6_solution.json', encoding='utf-8'))
base = {t(r['Asset Number']): (float(r['HH']), int(r['Period.']), t(r['tipo atividade'])) for r in
        aba('final_balance/PROJETO_BALANCEAMENTO_CALIBRACAO_v6/02_Bases_Dados/v3 NOVAFOLHA DE DADOS ATV.xlsx', 'Planilha1')}
plano = []
for a, s in sol.items():
    a = t(a)
    hh, per, tp = base[a]
    d = D.date.fromisoformat(s['prox_sug'][:10])
    while d - D.timedelta(per) >= PINI:
        d -= D.timedelta(per)
    while d <= PFIM:
        if d >= PINI:
            plano.append((a, d, hh, tp))
        d += D.timedelta(per)


def semanas(ev, ini):
    s = [0.0] * 52
    for _, d, hh, _t in ev:
        s[(d - ini).days // 7] += hh
    return s


def resumo(s):
    o = sorted(s)
    return dict(hh=sum(s), media=round(sum(s) / 52, 2), mediana=(o[25] + o[26]) / 2, pico=max(s),
                acima=sum(x > TETO for x in s), zero=sum(x == 0 for x in s), ate7=sum(x <= 7 for x in s),
                de28a35=sum(28 <= x <= 35 for x in s), parte_8_maiores=round(sum(o[-8:]) / sum(s), 3),
                hh_acima=sum(x - TETO for x in s if x > TETO))


sh, sa, sp = semanas(hist, INI), semanas(so_atual, INI), semanas(plano, PINI)

with open(AQUI / 'carga_semanal.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['n', 'semana_historico', 'hh_historico_estimado', 'hh_somente_planilha_atual', 'semana_plano', 'hh_plano_v6_sem_semanal'])
    for i in range(52):
        w.writerow([i + 1, INI + D.timedelta(7 * i), sh[i], sa[i], PINI + D.timedelta(7 * i), sp[i]])
mes = C.OrderedDict()
for i in range(12):
    y, m = (2025, 12) if i == 0 else (2026, i)
    mes[f'{y}-{m:02d}'] = [sum(e[2] for e in hist if (e[1].year, e[1].month) == (y, m) and e[3] == k) for k in ('BALANÇA', 'PESO')]
with open(AQUI / 'carga_mensal.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['mes', 'hh_balancas', 'hh_rotas_pesos', 'hh_total'])
    for k, v in mes.items():
        w.writerow([k, *v, sum(v)])

print('HISTORICO (todas as copias)', resumo(sh))
print('HISTORICO (so planilha atual)', resumo(sa))
print('HISTORICO sem outubro/2026', sum(sh) - sum(mes['2026-10']))
print('PLANO v6 sem semanal', resumo(sp), 'ocorrencias', len(plano))
for nome, ev in (('hist', hist), ('so_atual', so_atual)):
    print(nome, 'eventos', len(ev), {k: (sum(e[3] == k for e in ev), sum(e[2] for e in ev if e[3] == k), len({e[0] for e in ev if e[3] == k})) for k in ('BALANÇA', 'PESO')})
print('esperado/ano pelo ciclo', {k: (round(sum(364 / p for h, p, x in ATV.values() if x == k)), round(sum(h * 364 / p for h, p, x in ATV.values() if x == k)), sum(x == k for h, p, x in ATV.values())) for k in ('BALANÇA', 'PESO')})
print('meses', {k: sum(v) for k, v in mes.items()})
dia = C.Counter()
n = C.Counter()
for e in hist:
    dia[e[1]] += e[2]
    n[e[1]] += 1
print('datas distintas', len(dia), 'maiores', [(str(d), h, n[d], d.strftime('%a')) for d, h in dia.most_common(8)])
print('fim de semana HH', sum(h for d, h in dia.items() if d.weekday() > 4))
print('semanas', [(str(INI + D.timedelta(7 * i)), v) for i, v in enumerate(sh) if v])
print('descartes', dict(sem))

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 1, figsize=(16, 9), sharey=True, dpi=100)
    for a, s, titulo, cor in ((ax[0], sh, 'Como era (estimativa pelas últimas calibrações, dez/2025 a nov/2026)', '#7D8D99'),
                              (ax[1], sp, 'Como será (plano, 14/12/2026 a 12/12/2027)', '#0057A5')):
        a.bar(range(1, 53), s, color=cor)
        a.axhline(TETO, color='#B83740', ls='--')
        a.set_title(titulo, loc='left', fontsize=18)
        a.spines[['top', 'right']].set_visible(False)
        a.tick_params(labelsize=14)
        a.set_xlim(0, 54)
        a.set_ylabel('HH por semana', fontsize=14)
        a.text(53.8, TETO + 2, '35 HH', color='#B83740', ha='right', fontsize=14)
    ax[1].set_xlabel('semana (1 a 52); sem o atendimento semanal nos dois', fontsize=14)
    plt.tight_layout()
    plt.savefig(AQUI / 'carga_antes_x_plano.png')
    print('png ok')
except ImportError as e:
    print('sem matplotlib', e)
