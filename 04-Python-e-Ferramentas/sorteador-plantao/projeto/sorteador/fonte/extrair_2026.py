"""Extrai a escala de plantão 2026 (quem trabalhou em cada bloco) da planilha.

x preto ou verde = trabalhou (verde = entrou por troca); célula vermelha vazia = saiu por troca.
Rótulo com fonte vermelha = feriado prolongado.
Uso avulso: python extrair_2026.py "Equipe plantão PC&S 2026.xlsx" > historico2026.json"""
import datetime as dt
import json
import re
import sys

import openpyxl

MESES = {'Jan': 1, 'Fev': 2, 'Mar': 3, 'Abr': 4, 'Mai': 5, 'Jun': 6, 'Jul': 7, 'Ago': 8, 'Set': 9, 'Out': 10, 'Nov': 11, 'Dez': 12}
VERDE, VERMELHO = 'FF00B050', 'FFFF0000'


def extrair(caminho, aba='2026', ano=2026):
    ws = openpyxl.load_workbook(caminho)[aba]
    mes, ult, blocos = None, None, []
    linhas = [r for r in range(5, ws.max_row + 1) if ws.cell(r, 3).value and ws.cell(r, 2).value is not None and isinstance(ws.cell(r, 2).value, (int, float))]
    linhas = [r for r in linhas if r < 30]
    for c in range(5, ws.max_column + 1):
        m = ws.cell(3, c).value
        if m in MESES:
            mes = MESES[m]
        lab = ws.cell(4, c)
        if lab.value is None:
            continue
        dias = [int(x) for x in re.findall(r'\d+', str(lab.value))]
        # O mês do cabeçalho às vezes fica sobre um bloco que começa no mês anterior (31-01-02) ou no seguinte.
        cands = []
        for k in (0, -1, 1):
            a, mm = ano, mes + k
            if mm < 1:
                a, mm = a - 1, 12
            if mm > 12:
                a, mm = a + 1, 1
            try:
                cands.append(dt.date(a, mm, dias[0]))
            except ValueError:
                pass
        cands = [d for d in cands if ult is None or d > ult]
        ini = cands[0]
        fim = ini + dt.timedelta(days=len(dias) - 1)
        ult = ini
        fonte = lab.font.color.rgb if lab.font and lab.font.color and lab.font.color.type == 'rgb' else None
        trab, saiu = [], []
        for r in linhas:
            nome = str(ws.cell(r, 3).value).strip()
            cel = ws.cell(r, c)
            fill = cel.fill.fgColor.rgb if cel.fill.fill_type else None
            if cel.value not in (None, ''):
                trab.append({'nome': nome, 'troca': fill == VERDE})
            elif fill == VERMELHO:
                saiu.append(nome)
        blocos.append({'rotulo': str(lab.value), 'ini': ini.isoformat(), 'fim': fim.isoformat(),
                       'vermelho': fonte == VERMELHO, 'trabalhou': trab, 'saiu': saiu})
    equipe = [{'seq': ws.cell(r, 2).value, 'nome': str(ws.cell(r, 3).value).strip(), 'funcao': ws.cell(r, 4).value} for r in linhas]
    return {'equipe': equipe, 'blocos': blocos}


if __name__ == '__main__':
    print(json.dumps(extrair(sys.argv[1]), ensure_ascii=False, indent=1))
