"""Gera as planilhas FICTÍCIAS de entrada do Sorteador de Plantão.

Uso (na pasta do projeto):
    python -I dados-ficticios/gerar_dados_ficticios.py
    python -I sorteador/fonte/build.py

Gera, na raiz do projeto, com o mesmo layout das planilhas reais (que não são publicadas):
  - Equipe plantão PC&S 2026.xlsx  (aba "2026": escala de 2026 marcada com x, trocas em verde/vermelho,
                                    rótulos de feriado prolongado em fonte vermelha; abas "Table 1"/"Table 2" de exemplo)
  - Controle de férias PC&S 2027.xlsx (aba "Férias")
Todos os nomes, IDs e datas de férias são inventados. Semente fixa: o resultado é sempre o mesmo.
"""
import datetime as dt
import random
import re
from pathlib import Path

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

RAIZ = Path(__file__).resolve().parents[1]
rnd = random.Random(2027)

VERDE, VERMELHO = 'FF00B050', 'FFFF0000'

# (seq, nome, função) — pessoas fictícias. Sabrina e Tiago "saíram do time" (FORA_DO_TIME no build.py).
EQUIPE = [
    (14, 'Luana Peixoto', 'Planejador'),
    (1, 'Sabrina Castro', 'Gerente'),
    (2, 'Rafael Coelho', 'Coordenador'),
    (3, 'Caio Viana', 'Coordenador'),
    (4, 'Gabriel Nogueira', 'Coordenador'),
    (5, 'Aline Fonseca', 'Coordenador'),
    (6, 'Bernardo Tavares', 'Coordenador'),
    (7, 'Camila Bastos', 'Coordenador'),
    (8, 'Daniel Moura', 'Coordenador'),
    (9, 'Eduarda Cardoso', 'Coordenador'),
    (10, 'Gustavo Ramos', 'Gerente'),
    (11, 'Iago Farias', 'Coordenador'),
    (12, 'Juliana Queiroz', 'Coordenador'),
    (13, 'Tiago Amaral', 'Coordenador'),
    (15, 'Murilo Azevedo', 'Coordenador'),
]

# Calendário de blocos de 2026 (fins de semana + feriados emendados). Só datas, sem dado pessoal.
MESES = [('Jan', 5), ('Fev', 9), ('Mar', 14), ('Abr', 18), ('Mai', 23), ('Jun', 28), ('Jul', 33),
         ('Ago', 38), ('Set', 43), ('Out', 48), ('Nov', 52), ('Dez', 57)]
ROTULOS = ['10-11', '17-18', '24-25', '31-01', '07-08', '14-15', '16-17-18', '21-22', '28-01', '07-08', '14-15',
           '21-22', '28-29', '03-04-05', '11-12', '18-19', '20-21', '25-26', '01-02-03', '09-10', '16-17', '23-24',
           '30-31', '04-05', '06-07', '13-14', '20-21', '27-28-29', '04-05', '11-12', '18-19', '25-26', '27-28',
           '01-02', '08-09', '15-16', '22-23', '29-30', '05-06', '07-08', '12-13', '19-20', '26-27', '03-04',
           '10-11-12', '17-18', '24-25', '31-01-02', '07-08', '14-15', '20-21-22', '28-29', '05-06', '07-08',
           '12-13', '19-20', '24-25', '26-27', '31-01', '02 e 03']
# Índices (0-based) dos rótulos que são feriado prolongado (fonte vermelha na planilha).
VERMELHOS = {6, 13, 16, 18, 23, 27, 32, 39, 44, 53, 56}


def gerar_escala():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = '2026'
    ws['B2'] = 'LISTA DE PLANTÃO PC&S - 2026'
    ws['B2'].font = Font(bold=True, size=14)
    ws['B3'], ws['C3'], ws['D3'] = 'Seq', 'Nomes', 'Função'
    ws.merge_cells('B3:B4'); ws.merge_cells('C3:C4')
    for i, (m, c) in enumerate(MESES):
        ws.cell(3, c, m).font = Font(bold=True)
        fim = (MESES[i + 1][1] - 1) if i + 1 < len(MESES) else 4 + len(ROTULOS)
        if fim > c:
            ws.merge_cells(start_row=3, start_column=c, end_row=3, end_column=fim)
    for j, rot in enumerate(ROTULOS):
        cel = ws.cell(4, 5 + j, rot)
        cel.alignment = Alignment(horizontal='center')
        cel.font = Font(bold=True, color=VERMELHO if j in VERMELHOS else 'FF000000')

    linhas = {}
    for k, (seq, nome, funcao) in enumerate(EQUIPE):
        r = 5 + k
        linhas[nome] = r
        ws.cell(r, 2, seq); ws.cell(r, 3, nome); ws.cell(r, 4, funcao)
        ws.cell(r, 65, f'=COUNTA(E{r}:BL{r})')

    # Rodízio balanceado: 1 pessoa por bloco de 2 dias, 2 pessoas nos feriados prolongados de 3 dias.
    nomes = [n for _, n, _ in EQUIPE]
    carga = {n: 0 for n in nomes}
    ultimo = {n: -99 for n in nomes}
    for j, rot in enumerate(ROTULOS):
        qtd = 2 if (j in VERMELHOS and len(re.findall(r'\d+', rot)) >= 3) else 1
        cands = sorted(nomes, key=lambda n: (carga[n], ultimo[n], rnd.random()))
        escolhidos = [n for n in cands if j - ultimo[n] > 2][:qtd] or cands[:qtd]
        for n in escolhidos:
            carga[n] += 1; ultimo[n] = j
            ws.cell(linhas[n], 5 + j, 'x').alignment = Alignment(horizontal='center')
        # Algumas trocas: quem sai fica com célula vermelha vazia; quem entra, x em verde.
        if rnd.random() < 0.12:
            sai = escolhidos[0]
            entra = next(n for n in cands if n not in escolhidos)
            ws.cell(linhas[sai], 5 + j).value = None
            ws.cell(linhas[sai], 5 + j).fill = PatternFill('solid', fgColor=VERMELHO)
            ws.cell(linhas[entra], 5 + j, 'x').fill = PatternFill('solid', fgColor=VERDE)
            carga[sai] -= 1; carga[entra] += 1; ultimo[entra] = j

    ws.column_dimensions['C'].width = 22
    ws.column_dimensions['D'].width = 14

    # Abas históricas de exemplo (no original: listas antigas de outra equipe).
    for t in ('Table 1', 'Table 2'):
        w = wb.create_sheet(t)
        w['A1'] = 'LISTA DE PLANTÃO EQUIPE B - 2023 (exemplo fictício)'
        w.append(['Grupo', 'Nomes', 'Função', 'Jan', 'Fev', 'Mar'])
        for g, (_, n, f) in enumerate(EQUIPE[:6], 1):
            w.append([g, n, f, '07 e 08', '11 e 12', '18 e 19'])
    saida = RAIZ / 'Equipe plantão PC&S 2026.xlsx'
    wb.save(saida)
    print('OK', saida)


def gerar_ferias():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Férias'
    ws['A1'] = 'Controle de Férias PC&S - 2027'
    ws['A1'].font = Font(bold=True, size=14)
    cab = ['Célula', 'ID', 'Nome', 'Cargo', 'Saída', 'Dias', 'Retorno']
    meses = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro',
             'Outubro', 'Novembro', 'Dezembro']
    for c, v in enumerate(cab + meses, 1):
        ws.cell(2, c, v).font = Font(bold=True)
    # Nomes como aparecem na planilha de férias (alguns com variação, para exercitar APELIDOS e CORRECOES_FERIAS).
    pessoas = [
        ('Planejamento Ref', 'Natália Siqueira', 'Coordenadora de Planejamento'),
        ('Planejamento Ref', 'Luana Peixoto', 'Planejadora de manutenção'),
        ('Planejamento Obras', 'Renan Correia', 'Planejador de Obras'),
        ('Planejamento Obras', 'Rafale Coelho', 'Coordenador'),          # erro de digitação proposital
        ('Planejamento Obras', 'Caio Brandao Viana', 'Coordenador'),     # apelido -> caio-viana
        ('Confiabilidade', 'Joao Gabriel Nogueira', 'Coordenador'),      # apelido -> gabriel-nogueira
        ('Confiabilidade', 'Aline Fonseca', 'Coordenadora'),
        ('Confiabilidade', 'Bernardo Tavares', 'Coordenador'),
        ('Programação', 'Camila Bastos', 'Coordenadora'),
        ('Programação', 'Daniel Moura', 'Coordenador'),
        ('Programação', 'Eduarda Cardoso', 'Coordenadora'),
        ('Gestão', 'Gustavo Ramos', 'Gerente'),
        ('Gestão', 'Otávio Lacerda', 'Gerente Jr'),
        ('Engenharia', 'Iago Farias', 'Coordenador'),
        ('Engenharia', 'Juliana Queiroz', 'Coordenadora'),
        ('Engenharia', 'Murilo Azevedo', 'Coordenador'),
        ('Engenharia', 'Helena Prado', 'Coordenadora'),
    ]
    r = 4
    for i, (celula, nome, cargo) in enumerate(pessoas, 1):
        periodos = rnd.choice([[30], [10, 20], [15, 15], [20, 10]])
        for k, dias in enumerate(periodos):
            saida = dt.datetime(2027, 1, 4) + dt.timedelta(days=rnd.randrange(0, 330))
            if k == 0:
                ws.cell(r, 1, celula); ws.cell(r, 2, f'F{i:04d}'); ws.cell(r, 3, nome); ws.cell(r, 4, cargo)
            ws.cell(r, 5, saida).number_format = 'dd/mm/yyyy'
            ws.cell(r, 6, dias)
            ws.cell(r, 7, f'=E{r}+F{r}').number_format = 'dd/mm/yyyy'
            r += 1
    ws.column_dimensions['C'].width = 24
    ws.column_dimensions['D'].width = 30
    saida = RAIZ / 'Controle de férias PC&S 2027.xlsx'
    wb.save(saida)
    print('OK', saida)


if __name__ == '__main__':
    gerar_escala()
    gerar_ferias()
