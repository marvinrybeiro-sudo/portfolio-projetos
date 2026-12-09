"""Gera as fontes FICTÍCIAS do Portal da Lubrificação (Power BI).

Uso (na pasta do projeto):  python -I dados-ficticios/gerar_dados_ficticios.py

Gera, no mesmo caminho das planilhas reais (não publicadas):
  - Controle de análise de óleo 2026.xlsx  (abas BD, Pendencias Blindagem, Informações do Tag, Validações, Relatório,
                                            Exame de Óleo, ProcedimentoPlanilha, Papeis e responsabilidades)
  - FORMULARIO_GESTAO DE VAZAMENTO DE LUBRIFICANTE.xlsx (export do Forms)
As planilhas de 2024 e 2025 (anos anteriores, mesma estrutura) não foram recriadas.
TAGs (EQ-...), rotas, lubrificantes, custos e pessoas são inventados. Semente fixa.
"""
import datetime as dt
import random
from collections import Counter
from pathlib import Path

import openpyxl
from openpyxl.styles import Font

RAIZ = Path(__file__).resolve().parents[1]
rnd = random.Random(2026)

AREAS = [('CALCINAÇÃO', 'CAL'), ('CLARIFICAÇÃO', 'CLA'), ('DIGESTÃO', 'DIG'), ('MOAGEM', 'MOA'),
         ('PRECIPITAÇÃO', 'PRC'), ('UTILIDADES', 'UTL')]
EQUIP = [('UNIDADE HIDRAULICA', 'UH'), ('REDUTOR', 'RD'), ('COMPRESSOR', 'CP'), ('SISTEMA DE LUBRIFICAÇÃO', 'SL'),
         ('MECANISMO CENTRAL', 'MC'), ('BOMBA', 'BB')]
PONTOS = ['DRENO DO REDUTOR', 'DRENO DO RESERVATÓRIO', 'Meio do tanque', 'Minimess', 'DRENO DO MANCAL',
          'ENTRADA DO FILTRO']
LUBS = [('ÓLEO HIDRÁULICO ISO VG 46', 'AML 101'), ('ÓLEO HIDRÁULICO ISO VG 68', 'AML 102'),
        ('ÓLEO DE ENGRENAGEM ISO VG 220', 'AML 201'), ('ÓLEO DE ENGRENAGEM ISO VG 320', 'AML 202'),
        ('ÓLEO DE ENGRENAGEM ISO VG 680', 'AML 203'), ('ÓLEO DE TURBINA ISO VG 46', 'AML 301'),
        ('ÓLEO DE COMPRESSOR ISO VG 46', 'AML 401')]
EXAMES = [('PSL', 85.0), ('PSP', 98.0), ('PSL+PV', 120.0)]  # custo fictício por análise (R$)
LAUDOS = ['Aceitável'] * 5 + ['Alerta baixo'] * 3 + ['Alerta alto'] * 1 + ['Crítico'] * 1
ANALISTAS = ['Camila', 'Iago', 'Juliana']
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro',
         'novembro', 'dezembro']


def gerar_pontos(n=60):
    pts = []
    for i in range(1, n + 1):
        area, cod = rnd.choice(AREAS)
        eq, sig = rnd.choice(EQUIP)
        lub, aml = rnd.choice(LUBS)
        ex, custo = rnd.choice(EXAMES)
        intervalo = rnd.choice([28, 84, 168])
        pts.append(dict(tag=f'EQ-{100 + i}-{sig}-01 - {eq}', area=area, rota=f'{cod}-LUB-200-{rnd.randrange(1, 6):02d}',
                        eq=eq, lub=lub, aml=aml, exame=ex, custo=custo, intervalo=intervalo,
                        ponto=rnd.choice(PONTOS), volume=rnd.choice([20, 57, 100, 150, 200, 285, 600, 1200]),
                        cip=rnd.randrange(1, 500)))
    return pts


def aba_tag(ws, pts, extra=None):
    cab = ['Tag. Ponto de coleta', 'Área', 'Ativo eAM', 'Intervalo', 'Custo.R$', 'Exame', 'CIP', 'Ponto de coleta',
           'Status Trabalho', 'Placa Lub', 'Lubrificante', 'Volume', 'Última troca', 'Horas trabalhadas ',
           'Criticid. do Exame', 'Última Filtagem', 'Data da Reposição', 'Volume de Reposição', 'Nome da Máquina',
           'Tipo de Máquina', 'Tipo de Compartimento', 'Tipo de Mancais', 'Temperatura de trabalho',
           'Tipo de sistema de lubrificação', 'Tipo de Filtro', 'Malha ou Abertura', 'Coletas para Análise externa',
           'Custo anual', 'Placa AML', 'Ponto de dreno', 'Ponto de coleta2', 'Ponto de abastecimento',
           'Indicador de nível', 'Filtro Respiro', 'Filtro de óleo', 'Equipamento', 'Custo total', 'Custo externo',
           'Custo interno', 'Criticidade Blindagem', 'Índice SIM (AC:AI) %', 'Status Blindagem (AD:AI)']
    ws.append(cab + (extra or []))
    for p in pts:
        itens = [rnd.choice(['SIM', 'SIM', 'NÃO']) for _ in range(7)]
        indice = itens.count('SIM') / 7
        coletas = 364 // p['intervalo']
        ws.append([p['tag'], p['area'], p['rota'], f"{p['intervalo']:03d} EX", p['custo'], p['exame'], p['cip'],
                   p['ponto'], 'Operando', f"{p['aml']} - placa", p['lub'], p['volume'],
                   dt.datetime(2025, 1, 1) + dt.timedelta(days=rnd.randrange(0, 600)), rnd.randrange(2000, 60000),
                   rnd.choice(['Rotina', 'Rotina', 'Crítico']), None, None, None, f"{p['eq']} {p['area'].title()}",
                   p['eq'].split()[0], p['eq'], 'ROLAMENTOS', None, None, None, None, coletas,
                   round(coletas * p['custo'], 2), *itens, p['eq'].title(), None, None, None, rnd.randrange(1, 4),
                   round(indice, 2), 'Blindado' if indice >= 0.85 else 'Pendente']
                  + ([] if extra is None else ['Pendência de blindagem' if indice < 0.85 else '']))


def gerar_controle():
    pts = gerar_pontos()
    wb = openpyxl.Workbook()
    bd = wb.active; bd.title = 'BD'
    bd['B2'] = 'CONTROLE GERAL DE ENVIO DE AMOSTRAS PARA ANÁLISE (dados fictícios)'; bd['B2'].font = Font(bold=True)
    bd['A2'], bd['K2'], bd['V2'], bd['W2'] = 'Concatenar', 'WO', 'Mês', 'Semana'
    cab = [None, 'Data da coleta', 'Tag. Ponto de coleta', 'Área', 'Rota', 'Nome do lubrificante',
           'Volume do reservatório', 'Pacote de exame', 'CIP', 'Ponto de coleta', 'Status', 'Data envio',
           'Data análise/result', 'Viscosidade ', 'Acidez\nMg KOH/g', 'Água', 'Metais (ppm)', 'Partículas', 'Oxidação',
           'Relatório\nDADOS DA AMOSTRA: 25ml', 'LAUDO', None, None, 'Dias em aberto (crítico)', 'Análise lab.',
           'Téc. Analista:']
    for c, v in enumerate(cab, 1):
        bd.cell(3, c, v)
    resultados = []
    for _ in range(160):
        p = rnd.choice(pts)
        coleta = dt.datetime(2026, 1, 5) + dt.timedelta(days=rnd.randrange(0, 300))
        sem = coleta.isocalendar()[1]
        status = rnd.choice(LAUDOS)
        analise = coleta + dt.timedelta(days=rnd.randrange(0, 6))
        nome = rnd.choice(ANALISTAS)
        resultados.append((p['area'], status))
        bd.append([f"S{sem}. {p['tag']}", coleta, p['tag'], p['area'], p['rota'], p['lub'], p['volume'], p['exame'],
                   p['cip'], p['ponto'], status, coleta, analise,
                   'Normal' if status == 'Aceitável' else rnd.choice(['Alta contaminação', 'Viscosidade alterada']),
                   round(rnd.uniform(0.1, 1.2), 2), round(rnd.uniform(0.005, 0.2), 4), rnd.randrange(1, 80),
                   f'{rnd.randrange(14, 22)}/{rnd.randrange(12, 19)}/{rnd.randrange(9, 16)}', None,
                   'Amostra de óleo coletada e enviada', f'WO{rnd.randrange(100000, 999999)}',
                   MESES[coleta.month - 1], sem, (rnd.randrange(0, 40) if status == 'Crítico' else False),
                   nome, nome])
    for row in bd.iter_rows(min_row=4):
        for c in row:
            if isinstance(c.value, dt.datetime):
                c.number_format = 'dd/mm/yyyy'

    aba_tag(wb.create_sheet('Pendencias Blindagem'), pts, extra=['Pendência'])
    aba_tag(wb.create_sheet('Informações do Tag'), pts)

    v = wb.create_sheet('Validações'); v.append(['SIM ']); v.append(['NÃO'])

    rel = wb.create_sheet('Relatório')
    rel.append(['Ano', 2026, 'Mês', 'dezembro', 'Semana ', 50])
    rel.append([])
    rel.append(['Resultados das coletas de óleo no ano de 2026'])
    niveis = ['Aceitável', 'Alerta baixo', 'Alerta alto', 'Crítico']
    rel.append(['Áreas', 'Analisada'] + niveis)
    cont = Counter(resultados)
    tot = [0] * 5
    for area, _ in AREAS:
        linha = [cont[(area, n)] for n in niveis]
        linha = [sum(linha)] + linha
        tot = [a + b for a, b in zip(tot, linha)]
        rel.append([area.title()] + linha)
    rel.append(['Total'] + tot)

    ex = wb.create_sheet('Exame de Óleo')
    p = pts[0]
    for linha in [[], ['Semana.Tag', 'Tag - Ponto', p['lub'], 'Programar', 'Exame visual e envio para laboratório',
                       'Analisar resultados', 'Gerar laudos/arquivar resultados'],
                  [p['tag'], 'Lubrificante:', 'Resultado:'], ['WO da análise:', 'Rota:', p['rota'], 'Análise lab.'],
                  ['Data Coleta:', dt.datetime(2026, 5, 7), 'Volume:', p['volume'], 'Ponto coleta:', p['ponto']],
                  ['Data análise:', dt.datetime(2026, 5, 8), 'Última troca:', None, 'Horas trabalhadas:'],
                  ['Vicosidade (cSt):', None, 'Acidez Mg KOH/g', None, 'Teor de água:'],
                  ['Metais (ppm)', None, 'Partículas: ISO 4406', None, 'Analista:']]:
        ex.append(linha)

    pr = wb.create_sheet('ProcedimentoPlanilha')
    amls = [a for _, a in LUBS]
    pr.append([]); pr.append(['RESULTADOS COMPARATIVO COM ÓLEO NOVO', None] + amls)
    pr.append(['PROPRIEDADES DO LUBRIFICANTE', 'NORMA'])
    pr.append(['Viscosidade a 40ºC cSt', 'ASTM D445'] + [v for v in (46.1, 68.4, 221.0, 318.7, 676.5, 45.8, 46.3)])
    pr.append(['AN - Número de Acidez', 'ASTM D974'] + [round(rnd.uniform(0.2, 0.9), 2) for _ in amls])
    pr.append(['CONTAMINANTES'])
    pr.append(['Água por Karl Fischer (ppm)', 'ASTM D4377/D4928'] + [round(rnd.uniform(150, 400), 1) for _ in amls])
    pr.append(['Contagem de Partículas', 'NAS SAE AS 4059'] + [rnd.randrange(5, 9) for _ in amls])

    pa = wb.create_sheet('Papeis e responsabilidades ')
    for t in ['PROCEDIMENTO DE USO DA PLANILHA', 'Coluna Laudo:', '(EDAP ;WO - Pendente EDAP e WO)',
              '( ;WO123456 - Pendente EDAP)', '(WO123456 - Possui WO e não necessita de EDAP)',
              'RESPONSABILIDADES DAS ATIVIDADES:', 'Laboratório interno', 'Téc. Analista:',
              '   Receber programação da semana e atualizar planilha',
              '   Gerar formulário de análise interna e externa',
              '   Documentar, embalar e enviar amostras para análise',
              '   Interpretar resultados, atualizar planilha e gerar laudos', '   *Geração de laudos de emergência',
              'Téc. Laboratório:', '   Preparação e controle dos kits para coleta',
              '   Receber amostras programadas e emergenciais',
              '   Avaliação inicial e *geração de laudos de emergência',
              '   Exames das análises internas e/ou envio para laboratório externo']:
        pa.append([t])
    wb.save(RAIZ / 'Controle de análise de óleo 2026.xlsx')
    print('OK controle 2026:', bd.max_row - 3, 'amostras,', len(pts), 'pontos')
    return pts


def gerar_formulario(pts):
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Sheet1'
    ws.append(['Id', 'Hora de início', 'Hora de conclusão', 'Email', 'Nome', 'TAG', 'DATA', 'PONTO DE VAZAMENTO\xa0',
               'VOLUME UTILIZADO PARA COMPLETAR NIVEL', 'Lubrificante1', 'Lubrificante', 'Pergunta'])
    nomes = ['Aline Fonseca', 'Bernardo Tavares', 'Daniel Moura', 'Eduarda Cardoso', 'Murilo Azevedo']
    pontos_vaz = ['Retentor do eixo de entrada', 'Motor hidráulico', 'Tampa de inspeção', 'Flange da bomba',
                  'Mangueira de pressão', 'Bujão de dreno']
    for i in range(1, 61):
        ini = dt.datetime(2024, 4, 1, 7) + dt.timedelta(days=rnd.randrange(0, 900), minutes=rnd.randrange(600))
        if rnd.random() < 0.4:
            email, nome = 'usuario@exemplo.com', rnd.choice(nomes)
        else:
            email, nome = 'anônima', None
        p = rnd.choice(pts)
        vol = rnd.choice([5, 10, 15, 20, 30, 45])
        ws.append([i, ini, ini + dt.timedelta(minutes=rnd.randrange(1, 4)), email, nome, p['tag'].split(' - ')[0],
                   ini.replace(hour=0, minute=0), rnd.choice(pontos_vaz),
                   rnd.choice([f'{vol} litros', f'{vol}L', vol]), None, p['lub'].title(), None])
    wb.save(RAIZ / 'FORMULARIO_GESTAO DE VAZAMENTO DE LUBRIFICANTE.xlsx')
    print('OK formulário: 60 respostas')


if __name__ == '__main__':
    gerar_formulario(gerar_controle())
