"""Gera as planilhas FICTÍCIAS do projeto de balanceamento de calibração de balanças e rotas de pesos.

Uso (na pasta do projeto):  python -I dados-ficticios/gerar_dados_ficticios.py

Recria, nos mesmos caminhos das planilhas reais (não publicadas):
  PROJETO_BALANCEAMENTO_CALIBRACAO-v6/PROJETO_BALANCEAMENTO_CALIBRACAO_v6/
    02_Bases_Dados/v3 NOVAFOLHA DE DADOS ATV.xlsx
    01_Planilhas_Finais/CONTROLE_DINAMICO_CALIBRACAO-v6.xlsx
    01_Planilhas_Finais/CARGA_SISTEMA_LAST_SERVICE-v6.xlsx
    01_Planilhas_Finais/PLANILHAGANT_ATUALIZADA-v6.xlsx
    01_Planilhas_Finais/COMPARATIVO_3_MARCOS_BALANCAS-v6.xlsx
  kit-brainstorm-2026-11-11/02-dados-balanceamento.xlsx

Base fictícia com a mesma forma do projeto real: 59 balanças (EQ-xxx-BAL-01) + 35 rotas de pesos (AR-PESO-xxx)
+ 1 rota semanal obrigatória de 7 HH às quartas (ROTA-CALIB-SEM-001) = 95 atividades; 1 técnico, 7 HH/dia,
teto de 35 HH/semana; períodos múltiplos de 7 dias (84/168/336), por isso cada recorrência cai no mesmo dia da
semana; atividades de 14 HH = campo + relatório no dia útil seguinte; a rota de pesos tem de ocorrer antes da balança
vinculada. O balanceamento é um algoritmo guloso simples (não é o algoritmo original), suficiente para que as
planilhas e os indicadores façam sentido. Os números diferem dos citados nos .md (que descrevem o projeto real).
Semente fixa: o resultado é sempre o mesmo.
"""
import datetime as dt
import random
from collections import defaultdict
from pathlib import Path

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill

RAIZ = Path(__file__).resolve().parents[1]
V6 = RAIZ / 'PROJETO_BALANCEAMENTO_CALIBRACAO-v6' / 'PROJETO_BALANCEAMENTO_CALIBRACAO_v6'
KIT = RAIZ / 'kit-brainstorm-2026-11-11'
rnd = random.Random(1412)

D = dt.date
TETO_SEM, TETO_DIA = 35.0, 7.0
INICIO_V6, INICIO_KIT = D(2026, 12, 14), D(2026, 12, 7)
SITUACAO = D(2026, 11, 6)
DIAS = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
DIAS_CURTO = ['seg', 'ter', 'qua', 'qui', 'sex', 'sab', 'dom']
DIRETORIAS = ['DIRETORIA A', 'DIRETORIA B', 'DIRETORIA C', 'DIRETORIA D']
AREAS = ['EXPEDIÇÃO', 'PORTARIA', 'LABORATÓRIO', 'UTILIDADES', 'PRODUÇÃO', 'ALMOXARIFADO']
AZUL = PatternFill('solid', fgColor='FFDDEBF7')
VERDE = PatternFill('solid', fgColor='FFE2EFDA')


# ---------------------------------------------------------------- base fictícia
def gerar_base():
    ativs = []
    for i in range(1, 36):
        per = 336 if i <= 20 else 168
        prox = SITUACAO + dt.timedelta(days=rnd.randrange(-90, 300))
        ativs.append(dict(an=f'AR-PESO-{i:03d}', tipo='peso', dir=rnd.choice(DIRETORIAS), area=rnd.choice(AREAS),
                          per=per, hh=3.5, ideal=None, rota=f'AR-PESO-{i:03d}', prox=prox,
                          desc=f'{per}D ROTA DE CALIBRAÇÃO E CERTIFICAÇÃO DE PESOS'))
    pesos = [a['an'] for a in ativs]
    for i in range(1, 60):
        per = 84 if i <= 6 else (336 if i > 48 else 168)
        hh = 14.0 if 7 <= i <= 14 else 7.0
        ideal = rnd.choice([0, 1, 3, 4])  # quarta fica reservada à rota semanal
        rota = pesos[(i - 1) % 35] if i <= 52 else '-'
        prox = SITUACAO + dt.timedelta(days=rnd.randrange(-120, 330))
        ativs.append(dict(an=f'EQ-{100 + i}-BAL-01', tipo='balança', dir=rnd.choice(DIRETORIAS),
                          area=rnd.choice(AREAS), per=per, hh=hh, ideal=ideal, rota=rota, prox=prox,
                          desc=f'{per}D CALIBRAÇÃO DE BALANÇA'))
    for a in ativs:
        a['ult'] = a['prox'] - dt.timedelta(days=a['per'])
        a['base1'] = a['prox'] + dt.timedelta(days=rnd.choice([-28, -14, 0, 0, 14, 56]))
        a['base2'] = a['prox'] + dt.timedelta(days=rnd.choice([0, 0, 0, -7, 7]))
    return ativs


def proximo_util(d):
    d += dt.timedelta(days=1)
    while d.weekday() >= 5 or d.weekday() == 2:
        d += dt.timedelta(days=1)
    return d


def ocorrencias(a, primeira, fim):
    """Lista (data, hh) de campo/relatório de uma atividade em recorrência rígida até 'fim'."""
    out, d = [], primeira
    while d < fim:
        if a['hh'] > 7:
            out += [(d, 7.0), (proximo_util(d), a['hh'] - 7.0)]
        else:
            out.append((d, a['hh']))
        d += dt.timedelta(days=a['per'])
    return out


def balancear(ativs, inicio, estrategia='proximo', semanas=52, ignora_capacidade=False):
    """Escolhe a 1ª data de cada atividade. estrategia: proximo (mais perto da data atual), cedo, espalhar."""
    fim = inicio + dt.timedelta(weeks=semanas)
    carga = defaultdict(float)
    d = inicio + dt.timedelta(days=(2 - inicio.weekday()) % 7)
    while d < fim:
        carga[d] += 7.0  # rota semanal obrigatória (quarta-feira)
        d += dt.timedelta(days=7)
    plano = {}
    ordem = sorted(ativs, key=lambda a: (a['tipo'] != 'peso', a['per'], a['prox']))
    for a in ordem:
        alvo = max(a['prox'], inicio)
        minimo = inicio
        if a['tipo'] == 'balança' and a['rota'] in plano:
            minimo = max(minimo, plano[a['rota']] + dt.timedelta(days=1))
        cands = [minimo + dt.timedelta(days=k) for k in range(a['per'] + 56)]  # janela do 1º ciclo + folga de 8 semanas
        cands = [c for c in cands if c.weekday() < 5 and c.weekday() != 2 and
                 (a['ideal'] is None or c.weekday() == a['ideal'])]
        if ignora_capacidade:
            esc = min(cands, key=lambda c: abs((c - alvo).days))
        else:
            def excesso(c):
                return sum(max(0.0, carga[o] + h - TETO_DIA) for o, h in ocorrencias(a, c, fim))
            viaveis = [c for c in cands if excesso(c) == 0] or sorted(cands, key=excesso)[:1]
            if estrategia == 'cedo':
                esc = min(viaveis)
            elif estrategia == 'espalhar':
                esc = min(viaveis, key=lambda c: (sum(carga[c + dt.timedelta(days=j)] for j in range(-3, 4)), c))
            else:
                esc = min(viaveis, key=lambda c: (abs((c - alvo).days), c))
        plano[a['an']] = esc
        for o, h in ocorrencias(a, esc, fim):
            carga[o] += h
    return plano


def metricas(ativs, plano, inicio, semanas):
    fim = inicio + dt.timedelta(weeks=semanas)
    dia = defaultdict(float)
    d = inicio + dt.timedelta(days=(2 - inicio.weekday()) % 7)
    while d < fim:
        dia[d] += 7.0
        d += dt.timedelta(days=7)
    for a in ativs:
        if a['tipo'] == 'semanal':
            continue  # já somada acima (7 HH toda quarta)
        for o, h in ocorrencias(a, plano[a['an']], fim):
            dia[o] += h
    sem = defaultdict(float)
    for o, h in dia.items():
        sem[(o - inicio).days // 7] += h
    lista = [sem.get(k, 0.0) for k in range(semanas)]
    return dict(semanas=lista, dia=dia, acima=sum(1 for v in lista if v > TETO_SEM), pico=max(lista),
                total=sum(lista), media=sum(lista) / semanas, dias7=sum(1 for v in dia.values() if v > TETO_DIA),
                fds=sum(h for o, h in dia.items() if o.weekday() >= 5))


def iso(d):
    y, w, _ = d.isocalendar()
    return f'{y}-S{w:02d}'


def fmt_datas(ws, min_row=1):
    for row in ws.iter_rows(min_row=min_row):
        for c in row:
            if isinstance(c.value, (dt.date, dt.datetime)):
                c.number_format = 'dd/mm/yyyy'


def titulo(ws, texto):
    ws['A1'] = texto
    ws['A1'].font = Font(bold=True, size=13)


# ---------------------------------------------------------------- v6
def semanal():
    return dict(an='ROTA-CALIB-SEM-001', tipo='semanal', dir='DIRETORIA A', area='LABORATÓRIO', per=7, hh=7.0,
                ideal=2, rota='-', prox=D(2026, 12, 16), ult=D(2026, 12, 9), desc='ROTA SEMANAL DE CALIBRAÇÃO',
                base1=D(2026, 12, 16), base2=D(2026, 12, 16))


def gerar_v3(ativs):
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Planilha1'
    ws.append(['Asset Number', 'Diretoria', 'Period.', 'Recurso', 'Pessoas', 'Duração', 'HH', 'Data Último Serviço',
               'Dia da Semana', 'Próx. Serviço', 'HH ano', 'tipo atividade', 'dia da semanal ideal', 'rota dos pesos'])
    nomes = ['segunda-feira', 'terça-feira', 'quarta-feira', 'quinta-feira', 'sexta-feira', 'sábado', 'domingo']
    for a in ativs:
        ws.append([a['an'], a['dir'], a['per'], 'CS-CALIB', 1, a['hh'], a['hh'], a['ult'], nomes[a['ult'].weekday()],
                   a['prox'], round(a['hh'] * 365 / a['per'], 1), a['tipo'],
                   'NA' if a['ideal'] is None else DIAS[a['ideal']], a['rota']])
    fmt_datas(ws, 2)
    caminho = V6 / '02_Bases_Dados' / 'v3 NOVAFOLHA DE DADOS ATV.xlsx'
    caminho.parent.mkdir(parents=True, exist_ok=True)
    wb.save(caminho)


def linhas_resultado(ativs, plano):
    out = []
    for a in ativs:
        p = plano[a['an']]
        gap = (p - a['prox']).days
        out.append(dict(a=a, prox_sug=p, ult_sug=p - dt.timedelta(days=a['per']), gap=gap,
                        sit='Antecipada' if gap < 0 else ('Postergada' if gap > 0 else 'Mantida')))
    return out


def aba_gantt(ws, ativs, plano, inicio):
    fim = inicio + dt.timedelta(days=366)
    datas = [inicio + dt.timedelta(days=k) for k in range(366)]
    m = metricas(ativs, plano, inicio, 52)
    rotulos = ['Atividades / Dia', 'Qtd. Pessoas', 'HH Disponível (Dia)', 'HH Previsto (Dia)', 'Saldo Diário (HH)']
    cont = defaultdict(int)
    por_ativ = {}
    for a in ativs:
        oc = dict(ocorrencias(a, plano[a['an']], fim)) if a['tipo'] != 'semanal' else \
            {d: 7.0 for d in datas if d.weekday() == 2}
        por_ativ[a['an']] = oc
        for d in oc:
            cont[d] += 1
    for r, rot in enumerate(rotulos, 1):
        ws.cell(r, 1, rot).font = Font(bold=True)
    cab = ['Tipo', 'Tag Atividade', 'Descrição', 'Rota/Ativo', 'Diretoria', 'Period.', 'Recurso', 'Pessoas',
           'Duração', 'HH', 'Último Serv. (Sugerido)', 'Dia Semana']
    for c, v in enumerate(cab, 1):
        ws.cell(6, c, v).font = Font(bold=True)
    for k, d in enumerate(datas):
        c = 13 + k
        disp = TETO_DIA if d.weekday() < 5 else 0.0
        prev = m['dia'].get(d, 0.0)
        ws.cell(6, c, d).number_format = 'dd/mm'
        ws.cell(1, c, cont[d]); ws.cell(2, c, 1); ws.cell(3, c, disp); ws.cell(4, c, prev); ws.cell(5, c, disp - prev)
    for r, a in enumerate(ativs, 7):
        ult = plano[a['an']] - dt.timedelta(days=a['per'])
        vals = [a['tipo'], a['an'], a['desc'], a['rota'], a['dir'], a['per'], 'CS-CALIB', 1, a['hh'], a['hh'], ult,
                DIAS[plano[a['an']].weekday()]]
        for c, v in enumerate(vals, 1):
            ws.cell(r, c, v)
        ws.cell(r, 11).number_format = 'dd/mm/yyyy'
        for d, h in por_ativ[a['an']].items():
            if inicio <= d < fim:
                ws.cell(r, 13 + (d - inicio).days, h).fill = AZUL
    ws.freeze_panes = 'M7'


def aba_painel(ws, ativs, plano, inicio, titulo_txt):
    titulo(ws, titulo_txt)
    ws.append([])
    ws.append(['Semana', 'Início (Seg)', 'Fim (Dom)', 'HH Rotas (94)', 'HH Semanal (7h)', 'HH Previsto Total',
               'Teto Máximo (HH)', 'Saldo Livre (HH)', 'Ocupação (%)'])
    m = metricas(ativs, plano, inicio, 52)
    for k, hh in enumerate(m['semanas']):
        ini = inicio + dt.timedelta(weeks=k)
        ws.append([k + 1, ini, ini + dt.timedelta(days=6), hh - 7, 7, hh, TETO_SEM, TETO_SEM - hh,
                   round(hh / TETO_SEM, 3)])
        ws.cell(ws.max_row, 9).number_format = '0.0%'
    fmt_datas(ws, 4)
    graf = BarChart(); graf.title = 'HH previsto por semana (teto 35 HH)'; graf.y_axis.title = 'HH'
    graf.add_data(Reference(ws, min_col=6, min_row=3, max_row=ws.max_row), titles_from_data=True)
    graf.set_categories(Reference(ws, min_col=1, min_row=4, max_row=ws.max_row))
    graf.width, graf.height = 26, 10
    ws.add_chart(graf, 'K3')
    return m


def gerar_v6(base, ativs):
    plano = balancear(base, INICIO_V6, 'proximo')
    plano['ROTA-CALIB-SEM-001'] = D(2026, 12, 16)
    res = linhas_resultado(base, plano)
    res_sem = linhas_resultado([ativs[-1]], plano)
    bal = [r for r in res if r['a']['tipo'] == 'balança']
    pasta = V6 / '01_Planilhas_Finais'
    pasta.mkdir(parents=True, exist_ok=True)

    # CARGA_SISTEMA_LAST_SERVICE
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Carga_eAM_LastService_v6'
    titulo(ws, 'PLANILHA DE CARGA NO SISTEMA — NOVAS DATAS DE LAST SERVICE (v6, dados fictícios)')
    ws.append([])
    ws.append(['Asset Number', 'Tipo Atividade', 'Diretoria', 'Period. (dias)', 'Recurso', 'Pessoas', 'Duração', 'HH',
               'Último Serv. (Base v3)', 'Próx. Serv. (Base v3)', 'Data Último Serv. Sugerida (Last Service)',
               'Dia Semana (Last Service)', 'Próx. Serviço Sugerido (1º Ciclo)', 'Dia Semana (Próx. Serviço)',
               'Gap Próx. Serv. (dias)', 'Situação vs. Base v3'])
    for r in res + res_sem:
        a = r['a']
        ws.append([a['an'], a['tipo'], a['dir'], a['per'], 'CS-CALIB', 1, a['hh'], a['hh'], a['ult'], a['prox'],
                   r['ult_sug'], DIAS[r['ult_sug'].weekday()], r['prox_sug'], DIAS[r['prox_sug'].weekday()], r['gap'],
                   r['sit']])
        for c in (11, 13):
            ws.cell(ws.max_row, c).fill = VERDE
    fmt_datas(ws, 4)
    wb.save(pasta / 'CARGA_SISTEMA_LAST_SERVICE-v6.xlsx')

    # COMPARATIVO_3_MARCOS_BALANCAS
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Comparativo_59_Balancas'
    titulo(ws, 'EVOLUÇÃO HISTÓRICA DOS MARCOS — 59 BALANÇAS (dados fictícios)')
    ws.append([])
    ws.append(['Asset Number (Balança)', 'Diretoria', 'Period. (dias)', 'HH', '1ª Base (TESTEATV)',
               'Base v2 (NOVAFOLHA)', 'Base v3 (NOVAFOLHA)', '1º Ciclo Balanceado (v6)', 'Δ Base v3 vs. 1ª Base (d)',
               'Δ Balanceado v6 vs. Base v3 (d)', 'Δ Balanceado v6 vs. Base v3 (sem)', 'Situação vs. Base v3'])
    for r in bal:
        a = r['a']
        ws.append([a['an'], a['dir'], a['per'], a['hh'], a['base1'], a['base2'], a['prox'], r['prox_sug'],
                   (a['prox'] - a['base1']).days, r['gap'], round(r['gap'] / 7, 1), r['sit']])
    fmt_datas(ws, 4)
    wb.save(pasta / 'COMPARATIVO_3_MARCOS_BALANCAS-v6.xlsx')

    # PLANILHAGANT_ATUALIZADA
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Plano - Balanceamento - BP'
    aba_gantt(ws, ativs, plano, INICIO_V6)
    m = aba_painel(wb.create_sheet('Grafico_Horizonte'), ativs, plano, INICIO_V6,
                   'BALANCEAMENTO COMPLETO (v6 — BASE v3 NOVAFOLHA, dados fictícios)')
    gp = wb.create_sheet('Gap_59_Balancas')
    gp.append(['Asset Number (Balança)', 'Diretoria', 'Period. (dias)', 'HH', 'Dia Ideal', 'Rota de Pesos',
               'Último Serv. (Base v3)', 'Próx. Serv. (Base v3)', 'Último Serv. (Balanceado v6)',
               '1º Ciclo Balanceado (v6)', 'Gap (dias)', 'Gap (semanas)', 'Situação vs. Base v3'])
    for r in bal:
        a = r['a']
        gp.append([a['an'], a['dir'], a['per'], a['hh'], DIAS[a['ideal']], a['rota'], a['ult'], a['prox'],
                   r['ult_sug'], r['prox_sug'], r['gap'], round(r['gap'] / 7, 1), r['sit']])
    fmt_datas(gp, 2)
    wb.save(pasta / 'PLANILHAGANT_ATUALIZADA-v6.xlsx')

    # CONTROLE_DINAMICO
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Simulador_Atualizacao'
    titulo(ws, 'CONTROLE DINÂMICO DE CALIBRAÇÃO (v6 — BASE v3, dados fictícios)')
    ws['A2'], ws['C2'], ws['E2'], ws['F2'], ws['H2'], ws['I2'] = ('Início Horizonte (Go-Live):', INICIO_V6,
                                                                   'Teto Semanal (HH):', TETO_SEM, 'Teto Diário (HH):',
                                                                   TETO_DIA)
    ws['K2'] = 'Recalculado com Base v3 NOVAFOLHA (94 rotas + 1 semanal)'
    ws['A4'], ws['C4'], ws['E4'], ws['H4'], ws['K4'], ws['N4'] = ('Ativos:', 'Atualizados Pré-Carga:',
                                                                   'Semanas > 35h:', 'Dias > 7h (Ajuste WO):',
                                                                   'Alertas Dia Ideal / Preced.:',
                                                                   'Pontos de Atenção Totais:')
    ws['B4'], ws['D4'], ws['F4'], ws['I4'], ws['L4'], ws['O4'] = (len(ativs), '=COUNTA(J7:J101)', m['acima'],
                                                                   m['dias7'], 0, f'=F4+I4+L4')
    cab = ['Tipo', 'Tag Atividade (Asset Number)', 'Descrição / Dia Ideal', 'Vínculo (Peso / Balança)', 'Diretoria',
           'Period. (dias)', 'HH', 'Último Serv. (Base v3)', 'Próx. Serv. (Base v3)', 'Data Real Exec. (entrada)',
           'Modo Atualização', 'Data Último Serv. (Recalculada)', 'Próx. Calibração (Recalculada)',
           'Dia da Semana (Sugerido)', 'Semana ISO (Sugerida)', 'Gap vs. Balanceado (d)', 'Gap vs. Base v3 (d)',
           'Carga Semana (HH)', 'Carga no Dia (HH)', 'Check Dia Ideal', 'Check Precedência', 'Ponto de Atenção',
           'Ação Recomendada']
    for c, v in enumerate(cab, 1):
        ws.cell(6, c, v).font = Font(bold=True)
    for r in res + res_sem:
        a, p = r['a'], r['prox_sug']
        k = (p - INICIO_V6).days // 7
        carga_sem = m['semanas'][k] if 0 <= k < 52 else None
        ok_ideal = 'OK' if a['ideal'] is None or p.weekday() == a['ideal'] else 'ALERTA'
        ok_prec = 'OK'
        if a['tipo'] == 'balança' and a['rota'] in plano and plano[a['rota']] >= p:
            ok_prec = 'ALERTA'
        ws.append([a['tipo'], a['an'], 'NA' if a['ideal'] is None else DIAS[a['ideal']], a['rota'], a['dir'],
                   a['per'], a['hh'], a['ult'], a['prox'], None, 'Manter Balanceado', r['ult_sug'], p,
                   DIAS[p.weekday()], iso(p), 0, r['gap'], carga_sem, m['dia'].get(p), ok_ideal, ok_prec,
                   '-' if ok_ideal == ok_prec == 'OK' else 'Revisar', '-'])
        for c in (10, 11):
            ws.cell(ws.max_row, c).fill = AZUL
    fmt_datas(ws, 2)
    aba_gantt(wb.create_sheet('Gantt_52_Semanas'), ativs, plano, INICIO_V6)
    aba_painel(wb.create_sheet('Painel_Semanal_52W'), ativs, plano, INICIO_V6,
               'PAINEL SEMANAL DINÂMICO (52 SEMANAS — BASE v3, dados fictícios)')
    cd = wb.create_sheet('Carga_Direta_Sistema')
    cd.append(['Asset Number', 'Tipo', 'Diretoria', 'Period. (dias)', 'Recurso', 'Pessoas', 'Duração', 'HH',
               'Data Último Serviço (Last Service)', 'Dia Semana (Last Service)', 'Próx. Serviço (1º Ciclo)',
               'Dia Semana (Próx. Serviço)'])
    for r in res + res_sem:
        a = r['a']
        cd.append([a['an'], a['tipo'], a['dir'], a['per'], 'CS-CALIB', 1, a['hh'], a['hh'], r['ult_sug'],
                   DIAS[r['ult_sug'].weekday()], r['prox_sug'], DIAS[r['prox_sug'].weekday()]])
    fmt_datas(cd, 2)
    wb.save(pasta / 'CONTROLE_DINAMICO_CALIBRACAO-v6.xlsx')
    print(f"OK v6: semanas>35={m['acima']} pico={m['pico']} media={m['media']:.2f} total={m['total']}")


# ---------------------------------------------------------------- kit de brainstorm
def gerar_kit(base):
    sem = semanal()
    cen = {
        'v5 proposta atual': ('proposta_v5_simulador.csv', balancear(base, INICIO_KIT, 'proximo')),
        'A': ('cenario_A.csv', None), 'B': ('cenario_B.csv', None), 'A0': ('cenario_A0.csv', None),
        'C': ('cenario_C.csv', None), 'C2': ('cenario_C2.csv', None), 'C3': ('cenario_C3.csv', None),
        'C4': ('cenario_C4.csv', None),
    }
    cen['A'] = ('cenario_A.csv', cen['v5 proposta atual'][1])
    rev = list(reversed(base))
    cen['B'] = ('cenario_B.csv', balancear(rev, INICIO_KIT, 'proximo'))
    cen['A0'] = ('cenario_A0.csv', balancear(base, INICIO_KIT, 'proximo', ignora_capacidade=True))
    cen['C'] = ('cenario_C.csv', balancear(base, INICIO_KIT, 'cedo'))
    cen['C2'] = ('cenario_C2.csv', balancear(base, INICIO_KIT, 'espalhar'))
    cen['C3'] = ('cenario_C3.csv', balancear(base, INICIO_KIT, 'espalhar', semanas=156))
    cen['C4'] = ('cenario_C4.csv', dict(cen['C3'][1]))  # igual ao C3, como na auditoria do kit
    todos = base + [sem]
    for _, p in cen.values():
        p['ROTA-CALIB-SEM-001'] = D(2026, 12, 9)

    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Leia-me'
    for linha in [['Kit para brainstorm - balanceamento de calibrações (DADOS FICTÍCIOS)'],
                  ['Preparado em', D(2026, 11, 11)],
                  ['Finalidade', 'Compare schedule alternatives for 95 activities without exceeding 35 HH/week.'],
                  ['Unidade', 'Horas-homem (HH)'], ['Origem', 'dados-ficticios/gerar_dados_ficticios.py']]:
        ws.append(linha)
    pr = wb.create_sheet('Premissas')
    pr.append(['Premissa', 'Valor', 'Comment'])
    for linha in [['First cycle start', INICIO_KIT, 'Do not start earlier in the scenarios'],
                  ['Situation reference', SITUACAO, 'Date stated by proposal CSVs.'],
                  ['Technicians', 1, ''], ['Weekly capacity (HH)', TETO_SEM, 'Planning limit'],
                  ['Daily limit (HH)', TETO_DIA, 'Monday to Friday'], ['C4 hard cap (HH)', 39, 'Declared by C4'],
                  ['Weight certificate validity (days)', 730, ''],
                  ['14 HH activities', 'field + report', 'Report on the next business day'],
                  ['Weekly route', 'ROTA-CALIB-SEM-001', '7 HH every Wednesday'],
                  ['Activities', len(todos), '59 scales + 35 weight routes + 1 weekly']]:
        pr.append(linha)

    ro = wb.create_sheet('Resumo original')
    ro.append(['cenario', 'atividades', 'hh_1ciclo', 'primeira_data', 'ultima_data', 'span_semanas',
               'ocorrencias_52sem', 'hh_total_52sem', 'semanas_acima_52', 'pico_52', 'media_52', 'semanas_acima_156',
               'pico_156', 'dia_parada_ok', 'dia_parada_total', 'dia_parada_violacoes', 'passa_prox_servico',
               'atrasadas_antes_0712', 'pares_rota_bal', 'pares_10d'])
    rc = wb.create_sheet('Recalculo comum')
    rc.append(['Scenario', 'Input file', 'Activities', 'Anchor HH cycle 1', 'First date', 'Last date cycle 1',
               'Span weeks (date delta)', 'Weeks >35 (52w)', 'Peak HH (52w)', 'Projected HH (52w)', 'Days >7 (52w)',
               'Weekend HH (52w)', 'Weeks >35 (3 cycles)', 'Peak HH (3 cycles)', 'Projected HH (3 cycles)',
               'Days >7 (3 cycles)', 'Weekend HH (3 cycles)', 'Method and limit'])
    c52 = wb.create_sheet('Carga 52 sem'); c156 = wb.create_sheet('Carga 3 ciclos')
    for w in (c52, c156):
        w.append(['Scenario', 'ISO week', 'Week start', 'HH', 'Target 35', 'C4 cap 39', 'Excess over 35',
                  'Excess over 39'])
    dc = wb.create_sheet('Dias criticos')
    dc.append(['Scenario', 'Horizon', 'Date', 'Weekday', 'HH', 'Daily limit', 'Weekend flag'])
    hh1 = sum(a['hh'] for a in todos)
    for nome, (arq, plano) in cen.items():
        m52, m156 = metricas(todos, plano, INICIO_KIT, 52), metricas(todos, plano, INICIO_KIT, 156)
        datas = [plano[a['an']] for a in base]
        span = round((max(datas) - min(datas)).days / 7, 1)
        pares = [(a, plano[a['rota']]) for a in base if a['tipo'] == 'balança' and a['rota'] in plano]
        ro.append([nome.split()[0], len(todos), hh1, min(datas), max(datas), span,
                   sum(1 for a in todos for _ in ocorrencias(a, plano[a['an']], INICIO_KIT + dt.timedelta(weeks=52))),
                   m52['total'], m52['acima'], m52['pico'], round(m52['media'], 1), m156['acima'], m156['pico'],
                   len(pares), len(pares), 0, sum(1 for a in base if plano[a['an']] > a['prox']),
                   sum(1 for a in base if a['prox'] < INICIO_KIT), len(pares),
                   sum(1 for a, d in pares if 0 < (plano[a['an']] - d).days <= 10)])
        rc.append([nome, arq, len(todos), hh1, min(datas), max(datas), span, m52['acima'], m52['pico'],
                   m52['total'], m52['dias7'], m52['fds'], m156['acima'], m156['pico'], m156['total'], m156['dias7'],
                   m156['fds'], 'Rigid recurrence: proposed date + k * period; 14 HH = field + report next business day'])
        for w, m, n in ((c52, m52, 52), (c156, m156, 156)):
            for k, hh in enumerate(m['semanas']):
                ini = INICIO_KIT + dt.timedelta(weeks=k)
                w.append([nome, iso(ini), ini, hh, 35, 39, max(0, hh - 35), max(0, hh - 39)])
        for d, hh in sorted(m52['dia'].items()):
            if hh > TETO_DIA:
                dc.append([nome, '52 semanas', d, d.strftime('%A'), hh, 7, d.weekday() >= 5])
    v5 = metricas(todos, cen['v5 proposta atual'][1], INICIO_KIT, 52)
    vv = wb.create_sheet('Verificacao v5')
    vv.append(['Indicator', 'Result', 'Interpretation'])
    vv.append(['Validation errors', 0, 'Independent check on the final plan (fictitious data).'])
    vv.append(['Weeks above 35 HH', f"{v5['acima']} in 52 weeks", 'Rigid recurrence with field/report split.'])
    vv.append(['Peak weekly HH', v5['pico'], ''])
    vv.append(['Days above 7 HH', v5['dias7'], 'Each must be adjusted in the WO.'])

    cab_long = ['Asset Number', 'Tipo', 'TAG', 'Área', 'Diretoria', 'HH', 'Período (dias)', 'Rota dos pesos',
                'Último serviço', 'Data atual (Próx. Serviço)', 'Situação em 06/11', 'Data proposta', 'Dia proposto',
                'Semana ISO', 'Deslocamento (semanas)', 'Dia ideal', 'Atende dia ideal', 'Certificado válido até',
                'Observação', 'Interpretação do dia', 'Base do ciclo (sistema)', 'Data do relatório (op. 2)']
    cab_curto = ['Asset Number', 'Tipo', 'TAG', 'Área', 'Diretoria', 'HH', 'Período (dias)', 'Rota dos pesos',
                 'Data proposta', 'Dia proposto', 'Semana ISO', 'Dia ideal', 'Atende dia ideal', 'Observação',
                 'Base do ciclo (sistema)', 'Data do relatório (op. 2)', 'Último Serviço sugerido']
    abas = [('v5_proposta_atual', 'v5 proposta atual', True), ('A', 'A', False), ('B', 'B', False),
            ('A0', 'A0', False), ('C', 'C', True), ('C2', 'C2', True), ('C3', 'C3', None), ('C4', 'C4', None)]
    for aba, nome, extra in abas:
        w = wb.create_sheet(aba)
        plano = cen[nome][1]
        w.append(cab_curto if extra is None else cab_long + (['Último Serviço sugerido'] if extra else []))
        for a in sorted(todos, key=lambda x: plano[x['an']]):
            p = plano[a['an']]
            tipo = {'peso': 'Rota de pesos', 'balança': 'Balança', 'semanal': 'Rota semanal'}[a['tipo']]
            tag = a['desc'] if a['tipo'] != 'balança' else a['an'].replace('EQ-', '').replace('-01', '')
            ideal = 'NA (rota)' if a['ideal'] is None or a['tipo'] == 'semanal' else DIAS[a['ideal']]
            atende = '' if ideal == 'NA (rota)' else ('Sim' if p.weekday() == a['ideal'] else 'Não')
            obs = '14 HH: campo + relatório' if a['hh'] > 7 else ''
            rel = proximo_util(p) if a['hh'] > 7 else None
            ult_sug = p - dt.timedelta(days=a['per'])
            cert = (plano.get(a['rota'], p) + dt.timedelta(days=730)) if a['tipo'] == 'peso' else None
            if extra is None:
                w.append([a['an'], tipo, tag, a['area'], a['dir'], a['hh'], a['per'], a['rota'], p,
                          DIAS_CURTO[p.weekday()], iso(p), ideal, atende, obs, ult_sug, rel, ult_sug])
            else:
                sit = 'Vencida' if a['prox'] < SITUACAO else 'Futura'
                linha = [a['an'], tipo, tag, a['area'], a['dir'], a['hh'], a['per'], a['rota'], a['ult'], a['prox'],
                         sit, p, DIAS_CURTO[p.weekday()], iso(p), round((p - a['prox']).days / 7, 2), ideal, atende,
                         cert, obs, 'passa da Próx. Serviço' if p > a['prox'] else '', ult_sug, rel]
                w.append(linha + ([ult_sug] if extra else []))
        fmt_datas(w, 2)
    au = wb.create_sheet('Auditoria C3 C4')
    au.append(['Key/scope', 'Field', 'C3', 'C4', 'Result'])
    iguais = cen['C3'][1] == cen['C4'][1]
    au.append(['Todas as atividades', 'Proposed date / ISO week / HH / suggested last service', 'Igual no CSV C3',
               'Igual no CSV C4', 'No differences in compared fields' if iguais else 'Differences found'])
    fmt_datas(ws, 1); fmt_datas(pr, 2); fmt_datas(ro, 2); fmt_datas(rc, 2); fmt_datas(c52, 2); fmt_datas(c156, 2)
    fmt_datas(dc, 2)
    KIT.mkdir(parents=True, exist_ok=True)
    wb.save(KIT / '02-dados-balanceamento.xlsx')
    print(f"OK kit: v5 semanas>35={v5['acima']} pico={v5['pico']}")


if __name__ == '__main__':
    base = gerar_base()
    ativs = base + [semanal()]
    gerar_v3(ativs)
    gerar_v6(base, ativs)
    gerar_kit(base)
