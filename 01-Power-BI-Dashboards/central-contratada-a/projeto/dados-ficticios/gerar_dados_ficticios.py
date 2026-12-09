"""Gera os dados FICTÍCIOS da Central Contratada-A (versão pública do portfólio).

Uso (na pasta "projeto", a que contém este diretório):
    python -I dados-ficticios/gerar_dados_ficticios.py

1. Cria a planilha de controle de produtividade fictícia
   Central-Contratada-A/db_produtividade/Contratada-A - Controle de Produtividade - Atualizado 16_11_26.xlsx
   com as mesmas abas (Menu, Instruções, GERAL, Vigência do Contrato, PAS), a mesma posição de cabeçalhos
   e as mesmas colunas da original; valores inventados (tags genéricas, R$ em outra escala, mesmo período).
2. Roda o gerador do próprio projeto (coleta/gerar_planilha_coleta.py) sobre ela, que cria
   Central-Contratada-A/coleta/Contratada-A - Fechamento Mensal.xlsx, a fonte do modelo Power BI.

Semente fixa: rodar de novo recria os mesmos dados.
"""
import datetime as dt
import os
import random
import subprocess
import sys

import openpyxl

SEMENTE = 20261130
AQUI = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(os.path.dirname(AQUI), "Central-Contratada-A")
FONTE = os.path.join(PROJ, "db_produtividade", "Contratada-A - Controle de Produtividade - Atualizado 16_11_26.xlsx")
COLETA = os.path.join(PROJ, "coleta", "Contratada-A - Fechamento Mensal.xlsx")

rnd = random.Random(SEMENTE)
TITULO = "CONTROLE DE PRODUTIVIDADE – CONTRATO CONTRATADA-A x EMPRESAX"

GERAL_CAB = ["Contrato", "Tanque", "Área", "Serviço", "TIPO", "Data", "Headcount", "HH",
             "Inicio Previsto", "Inicio Realizado", "Variação", "Justificativa", "Término Previsto",
             "Término Realizado", "Variação", "Justificativa", "Impacto Contratada-A(h)", "Justificativa",
             "Impacto EmpresaX (h)", "Justificativa", "Custo Previsto", "Custo Real", "Custo Adicional",
             "Variação", "Justificativa", "Incidentes", "Descrição"]

JUST_PRAZO = ["Atrasos na liberação do equipamento", "Chuva forte impediu o trabalho em altura",
              "Aguardando material de reposição", "Mobilização de equipe adicional"]
JUST_IMPACTO = ["Equipamento liberado com atraso pela operação", "Aguardando permissão de trabalho",
                "Interferência com outra frente de serviço"]
JUST_CUSTO = ["Reparo adicional encontrado na inspeção", "Troca de chapa não prevista no escopo",
              "Fabricação e montagem de linha adicional"]

# Tags genéricas: área 1 (Digestão) e área 2 (Clarificação)
TAGS = ([(f"EQ-110-TQ-{n:02d}", "Digestão") for n in range(1, 13)]
        + [(f"EQ-120-VA-{n:02d}", "Digestão") for n in range(1, 9)]
        + [(f"EQ-210-TQ-{n:02d}", "Clarificação") for n in range(1, 11)]
        + [(f"EQ-220-PI-{n:02d}", "Clarificação") for n in range(1, 5)]
        + [("EQ-130-RE-021 ao 25", "Digestão")])


def h(d, hora, minuto=0):
    return dt.datetime.combine(d, dt.time(hora, minuto))


def cabecalho_aba(ws, col_titulo, subtitulo):
    ws.cell(row=1, column=1, value="← Menu")
    ws.cell(row=1, column=col_titulo, value=TITULO)
    ws.cell(row=2, column=col_titulo, value=subtitulo)


def gerar_fonte():
    wb = openpyxl.Workbook()
    menu = wb.active
    menu.title = "Menu"
    menu["B2"] = "CONTRATADA-A  ×  EMPRESAX"
    menu["B3"] = "CONTROLE DE PRODUTIVIDADE DO CONTRATO"
    ins = wb.create_sheet("Instruções")
    ins["B2"] = "INSTRUÇÕES DE USO"
    ins["B3"] = "← Menu"
    ins["B5"] = "Planilha fictícia gerada para o portfólio (dados inventados)."

    ws = wb.create_sheet("GERAL")
    cabecalho_aba(ws, 2, "Aba GERAL – Execução das atividades, prazos e custos por tanque/vaso")
    ws.cell(row=3, column=2, value="VISÃO GERAL")
    ws.cell(row=3, column=9, value="EXECUÇÃO DA ATIVIDADE")
    ws.cell(row=3, column=22, value="CUSTO")
    ws.cell(row=3, column=27, value="HS")
    for i, c in enumerate(GERAL_CAB, 2):
        ws.cell(row=4, column=i, value=c)
    linha = 5
    for n, (tag, area) in enumerate(TAGS):
        servicos = 2 if n in (3, 17) else 1          # 2 tags aparecem em mais de um fechamento
        for k in range(servicos):
            mes = rnd.randint(3, 10) if k == 0 else 10
            ini = dt.date(2026, mes, rnd.randint(1, 20))
            dur = rnd.randint(5, 25)
            ter_prev = ini + dt.timedelta(days=dur)
            atraso = rnd.choice([0, 0, 1, 2, 3, 5, 8, 12, 20]) + rnd.random()
            if rnd.random() < 0.15:
                atraso = -rnd.randint(1, 3)
            ter_real = h(ter_prev, 16) + dt.timedelta(days=atraso)
            tipo = "ADICIONAL" if rnd.random() < 0.12 else "PPU"
            custo_prev = round(rnd.uniform(8_000, 120_000), 2)
            adicional = round(custo_prev * rnd.uniform(0.1, 0.9), 2) if rnd.random() < 0.4 else 0.0
            imp_alu = round(max(atraso, 0) * 24 * rnd.uniform(0.3, 1.0), 2) if atraso > 0 else 0
            imp_mon = round(-rnd.uniform(0, 30), 2) if rnd.random() < 0.1 else 0
            r = ["Tanques e Vasos", tag, area, rnd.choice(["Manutenção geral", "Manutenção geral", "Serviço de caldeiraria"]),
                 tipo, dt.datetime(2026, ter_prev.month, 1), rnd.randint(4, 12), None,
                 h(ini, 7, 30), h(ini, 7, 30), 0, None, h(ter_prev, 16), ter_real, round(atraso, 4),
                 rnd.choice(JUST_PRAZO) if atraso > 0 else None, imp_mon, None, imp_alu,
                 rnd.choice(JUST_IMPACTO) if imp_alu else None, custo_prev, round(custo_prev + adicional, 2), adicional,
                 adicional, rnd.choice(JUST_CUSTO) if adicional else None, 0, None]
            for i, v in enumerate(r, 2):
                ws.cell(row=linha, column=i, value=v)
            linha += 1

    ws = wb.create_sheet("Vigência do Contrato")
    cabecalho_aba(ws, 3, "Aba Vigência do Contrato – Acompanhamento financeiro e prazo da OC")
    ws.cell(row=3, column=3, value="DADOS DO CONTRATO")
    ws.cell(row=3, column=12, value="ACOMPANHAMENTO MENSAL")
    cab = ["Contrato", "Descrição", "Inicio Vigência", "Término da Vigência", "Valor da OC", "ACUMULADO REAL",
           "SALDO", "MÉDIA", "QTD RESTANTE MESES"] + [dt.datetime(2026, m, 1) for m in range(1, 13)]
    for i, c in enumerate(cab, 3):
        ws.cell(row=4, column=i, value=c)
    contratos = [("Tanques e Vasos", "CONTRATADA-A", 38.0, dt.datetime(2028, 2, 29)),
                 ("Tanques e Vasos", "CONTRATADA-B", 12.5, dt.datetime(2028, 2, 29)),
                 ("Troca de tubos", "CONTRATADA-A", 8.4, dt.datetime(2029, 1, 31)),
                 ("Troca de tubos", "CONTRATADA-B", 2.1, dt.datetime(2029, 1, 31)),
                 ("Hidrojato", "CONTRATADA-A", 27.0, dt.datetime(2029, 1, 31)),
                 ("Hidrojato", "CONTRATADA-B", 19.5, dt.datetime(2029, 1, 31)),
                 ("SOI", "CONTRATADA-A", 20.0, dt.datetime(2029, 1, 31))]
    for j, (frente, forn, oc_mi, fim) in enumerate(contratos, 5):
        oc = round(oc_mi * 1_000_000 * rnd.uniform(0.95, 1.05), 2)
        mensal = [round(oc / 30 * rnd.uniform(0.6, 1.3), 2) if 3 <= m <= 10 else None for m in range(1, 13)]
        acum = round(sum(v for v in mensal if v), 2)
        meses = sum(1 for v in mensal if v)
        r = [frente, forn, dt.datetime(2026, 3, 1), fim, oc, acum, round(oc - acum, 2), round(acum / meses, 2),
             round((oc - acum) / (acum / meses), 2)] + mensal
        for i, v in enumerate(r, 3):
            ws.cell(row=j, column=i, value=v)

    ws = wb.create_sheet("PAS")
    cabecalho_aba(ws, 4, "Aba PAS – Percentual de Aderência ao Serviço (metas x realizado)")
    ws.cell(row=4, column=4, value="INDICADORES MENSAIS")

    os.makedirs(os.path.dirname(FONTE), exist_ok=True)
    wb.save(FONTE)


if __name__ == "__main__":
    gerar_fonte()
    print("Fonte fictícia:", FONTE)
    args = [sys.executable, "-I", os.path.join(PROJ, "coleta", "gerar_planilha_coleta.py"), "--fonte", FONTE]
    if os.path.exists(COLETA):
        args.append("--sobrescrever")
    subprocess.run(args, check=True, cwd=PROJ)
