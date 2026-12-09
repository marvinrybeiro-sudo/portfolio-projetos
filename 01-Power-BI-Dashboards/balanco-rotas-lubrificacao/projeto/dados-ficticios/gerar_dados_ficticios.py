"""Gera a base FICTÍCIA allactivitieslub.xlsx (fonte do Dashboard Balanceamento BI).

Uso (na pasta do projeto):  python -I dados-ficticios/gerar_dados_ficticios.py

Mesmas abas e colunas da extração real do eAM (não publicada): atividades, Planilha1, graficos, Simulacao, Carga_Semanal.
Rotas, ativos e códigos de atividade são inventados (EQ-/ROTA-LUB-). A lógica é a mesma: cada atividade se repete
a cada "Intervalo em Dias" a partir da "Próxima Execução"; a carga semanal (HH x técnicos) é somada por semana ISO e
comparada com a referência de 70 h/semana. Semente fixa.
"""
import datetime as dt
import random
from collections import defaultdict
from pathlib import Path

import openpyxl
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Font

RAIZ = Path(__file__).resolve().parents[1]
rnd = random.Random(7)

AREAS = [('CLARIFIÇÃO', 'CLA'), ('UTILIDADES', 'UTL'), ('PRECIPITAÇÃO', 'PRC'), ('CALCINAÇÃO', 'CAL'),
         ('DIGESTÃO', 'DIG'), ('MOAGEM', 'MOA')]
INTERVALOS = [84] * 12 + [168] * 11 + [28] * 10 + [7] * 3 + [336] * 6 + [14] * 1 + [112] * 1
TIPOS = {7: 'INSPEÇÃO SEMANAL', 14: 'LUB. MECANICA QUINZENAL', 28: 'LUB. MECANICA MENSAL', 84: 'LUB. TRIMESTRAL',
         112: 'COLETA DE AMOSTRAS', 168: 'LUB. E INSPEÇÃO SEMESTRAL', 336: 'TROCA DE OLEO ANUAL'}
EQUIP = ['BOMBAS', 'SOPRADORES', 'REDUTORES', 'AGITADORES', 'TRANSPORTADORES', 'VENTILADORES', 'FILTROS']
REF_DATA = dt.datetime(2026, 6, 25)
HORIZONTE = 26  # semanas simuladas


def iso(d):
    y, w, _ = d.isocalendar()
    return f'{y}-W{w:02d}'


def main():
    ativs = []
    for i in range(1, 91):
        area, code = rnd.choice(AREAS)
        per = rnd.choice(INTERVALOS)
        eq = rnd.choice(EQUIP)
        rota = f'AR-{code}-{i:02d}-LUB-01'
        tec = rnd.choice([1, 1, 2])
        hh = rnd.choice([1, 2, 3, 4, 5, 6, 7])
        ult = REF_DATA - dt.timedelta(days=rnd.randrange(1, per + 10), hours=-8, minutes=-30)
        prox = ult + dt.timedelta(days=per)
        status = 'Atrasado' if prox < REF_DATA else 'No Prazo'
        ativs.append(dict(
            sched=f'SCH-{code}-{i:03d}', rota=rota, norm=f'{rota} {per}D', area=area, code=code,
            desc_at=f'ROTA DE LUB. EM {eq} - {area}', ativ=f'ROTA-LUB-{code}-{i:03d}',
            desc=f'{per:03d}D {TIPOS[per]} EM {eq}', rec='TEC-LUB', tec=tec, hh=hh, per=per, ult=ult, prox=prox,
            status=status))

    wb = openpyxl.Workbook()
    ws = wb.active; ws.title = 'atividades'
    ws.append(['Schedule Name', 'Número do Ativo', 'asset_route_norm', 'AREA', 'area_code', 'Descrição do Ativo',
               'Atividade', 'Descrição da Atividade', 'Recurso', 'Qtde Técnicos', 'HH', 'Intervalo em Dias',
               'Dt Ultimo Serviço', 'Próxima Execução', 'Status'])
    for a in ativs:
        ws.append([a['sched'], a['rota'], a['norm'], a['area'], a['code'], a['desc_at'], a['ativ'], a['desc'],
                   a['rec'], a['tec'], a['hh'], a['per'], a['ult'], a['prox'], a['status']])

    p1 = wb.create_sheet('Planilha1')
    p1.append(['Schedule Name', 'Número do Ativo', 'Rota_Chave', 'Descrição do Ativo', 'Atividade',
               'Descrição da Atividade', 'Recurso', 'Qtde Técnicos', 'HH', 'Intervalo em Dias', 'Dt Ultimo Serviço',
               'Próxima Execução', 'Status', 'Ano_Semana', 'Tipo_Intervalo', 'HH_Total', 'AREA', 'area_code'])
    for a in ativs:
        p1.append([a['sched'], a['rota'], a['norm'], a['desc_at'], a['ativ'], a['desc'], a['rec'], a['tec'], a['hh'],
                   a['per'], a['ult'].replace(hour=0, minute=0), a['prox'].replace(hour=0, minute=0), a['status'],
                   iso(a['prox']), f"{a['per']}D", a['hh'] * a['tec'], a['area'], a['code']])

    sim = wb.create_sheet('Simulacao')
    sim.append(['Schedule Name', 'Número do Ativo', 'Atividade', 'Descrição da Atividade', 'Periodicidade', 'HH',
                'Data Ocorrência', 'Semana ISO'])
    fim = REF_DATA + dt.timedelta(weeks=HORIZONTE)
    carga = defaultdict(float)
    for a in ativs:
        d = max(a['prox'], REF_DATA)
        while d < fim:
            hh = a['hh'] * a['tec']
            sim.append([a['sched'], a['rota'], a['ativ'], a['desc'], f"{a['per']}D", hh, d, iso(d)])
            carga[(iso(d), f"{a['per']}D")] += hh
            d += dt.timedelta(days=a['per'])

    cs = wb.create_sheet('Carga_Semanal')
    cs.append(['Semana ISO', 'Periodicidade', 'HH'])
    for (sem, per), hh in sorted(carga.items()):
        cs.append([sem, per, hh])

    gr = wb.create_sheet('graficos')
    gr['A1'] = 'Carga semanal simulada por Semana ISO e Periodicidade'; gr['A1'].font = Font(bold=True, size=13)
    gr['A2'] = 'Use as segmentações de dados à direita para filtrar a visualização.'
    pers = ['7D', '14D', '28D', '84D', '112D', '168D', '182D', '336D']
    gr.append(['Semana ISO'] + pers + ['Referência 70 h/sem'])
    semanas = sorted({s for s, _ in carga})
    for s in semanas:
        gr.append([s] + [carga.get((s, p), 0) for p in pers] + [70])
    n = gr.max_row
    bar = BarChart(); bar.type = 'col'; bar.grouping = 'stacked'; bar.overlap = 100
    bar.title = 'HH por semana ISO'; bar.y_axis.title = 'HH'
    bar.add_data(Reference(gr, min_col=2, max_col=9, min_row=3, max_row=n), titles_from_data=True)
    bar.set_categories(Reference(gr, min_col=1, min_row=4, max_row=n))
    linha = LineChart(); linha.add_data(Reference(gr, min_col=10, min_row=3, max_row=n), titles_from_data=True)
    bar += linha
    bar.width, bar.height = 28, 12
    gr.add_chart(bar, 'L3')

    for w in (ws, p1, sim):
        for row in w.iter_rows(min_row=2):
            for c in row:
                if isinstance(c.value, dt.datetime):
                    c.number_format = 'dd/mm/yyyy hh:mm'
    wb.move_sheet('graficos', offset=-2)  # mesma ordem de abas do original
    wb.save(RAIZ / 'allactivitieslub.xlsx')
    print('OK allactivitieslub.xlsx:', len(ativs), 'atividades,', sim.max_row - 1, 'ocorrências simuladas')


if __name__ == '__main__':
    main()
