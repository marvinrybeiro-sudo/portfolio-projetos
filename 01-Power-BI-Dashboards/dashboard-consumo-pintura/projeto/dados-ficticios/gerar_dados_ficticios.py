"""Gera dados FICTÍCIOS para o Dashboard Consumo Pintura (portfólio).

Uso (na raiz do projeto):  python -I dados-ficticios/gerar_dados_ficticios.py
Grava: db_local/Consumo Pintura.xlsx (aba Sheet1, mesmas 33 colunas e formatos da planilha real).

Nada aqui é dado real: OS, WO, TAGs, solicitantes e valores são inventados (semente fixa).
Escala: contrato fictício de R$ 24.000.000 em 60 meses (média de R$ 400.000/mês).
Regra mantida: a linha de cabeçalho da OS+mês tem STATUS FINANCEIRO preenchido; as linhas de item não.
"""
import datetime as dt
import os
import random

from openpyxl import Workbook

random.seed(20261029)
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DESTINO = os.path.join(RAIZ, "db_local", "Consumo Pintura.xlsx")

COLUNAS = ["FECHAMENTO", "CONTROLE", "STATUS", "STATUS FINANCEIRO", "SEMANA", "N° OS",
           "VALOR EXECUTADO (R$)", "EXEC. (%)", "VALOR TOTAL (R$)", "m² TOTAL", "ÁREA", "SOLICITANTE",
           "DATA INÍCIO", "DATA FIM", "WO/ST/EDAP", "TAG", "DESCRIÇÃO DO ORÇAMENTO", "DESCRIÇÃO DO TRABALHO",
           "LINHAS", "DESCRIÇÃO DO ITEM DE FORNECIMENTO / SERV", "COMPR.", "LARG.", "ALT.", "QTD. LADOS",
           "DESC.", "M° ² TOTAL", "PREÇO HN (R$)", "PREÇO 50% (R$)", "PREÇO 100%", "TOTAL GERAL",
           "DATA JUNTA", "STATUS BASE", "ÁREA BASE"]
MOEDA = '_-"R$"\\ * #,##0.00_-;\\-"R$"\\ * #,##0.00_-;_-"R$"\\ * "-"??_-;_-@_-'
FORMATOS = {"FECHAMENTO": "mmm-yy", "CONTROLE": "@", "STATUS": "@", "SEMANA": '"S"0',
            "VALOR EXECUTADO (R$)": MOEDA, "EXEC. (%)": "0%", "VALOR TOTAL (R$)": '"R$"\\ #,##0.00',
            "m² TOTAL": '0\\ "m²"', "DATA INÍCIO": "mm-dd-yy", "DATA FIM": "mm-dd-yy",
            "COMPR.": "0.00", "LARG.": "0.00", "ALT.": "0.00", "QTD. LADOS": "0", "TOTAL GERAL": MOEDA}

AREAS = ["ASSET INTEGRITY", "OFICINA CENTRAL", "CLARIFICAÇÃO", "DIGESTÃO", "UTILIDADES", "CALCINAÇÃO",
         "PRECIPITAÇÃO", "OVERHAUL", "PORTO", "TIME DE CORREIAS", "FACILITIES", "AREAS COMUNS",
         "SISTEMA DE FORÇA", "ALMOXARIFADO CENTRAL", "CVI", "PC&S"]
PESOS_AREA = [30, 10, 7, 7, 4, 3, 3, 2, 2, 1, 1, 1, 1, 1, 1, 1]
SOLICITANTES = ["ALICE PRADO", "BENTO TEIXEIRA", "CARLA MOURA", "DORIVAL FARIAS", "ELISA RAMOS",
                "FLAVIO LEMOS", "GISELE TORRES", "HUGO PACHECO", "ALICE PRADO/HUGO PACHECO", "CARLA MOURA/DORIVAL FARIAS"]
TRABALHOS = [("ESTRUTURAS", "PINTURA DE ESTRUTURA METÁLICA"), ("TUBULAÇÃO", "PINTURA DE TUBULAÇÃO"),
             ("TANQUES", "JATO E PINTURA DE TANQUE"), ("COLETORES", "JATO EM COLETORES"),
             ("PISOS", "DEMARCAÇÃO E PINTURA DE PISO"), ("GUARDA-CORPOS", "PINTURA DE GUARDA-CORPO")]
ITENS = [(152, "PINTURA DE ACABAMENTO - POLIURETANO", 38.5), (12, "JATEAMENTO ABRASIVO SA 2 1/2", 52.0),
         (8, "PRIMER EPÓXI RICO EM ZINCO", 27.0), (48, "LIMPEZA MECÂNICA ST3", 21.5),
         (160, "PINTURA DE FUNDO EPÓXI", 30.0), (20, "DEMARCAÇÃO DE PISO", 18.0)]
STATUS_CONTROLE = ["FINALIZADO"] * 12 + ["EM ÁREA", "NO COORDENADOR", "REVISAR", "PENDENTE", "ASS. CLIENTE"]


def brl(v):
    s = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"


def main():
    linhas = []
    n_os = 5001
    for mes in range(1, 11):
        fech = dt.datetime(2026, mes, 1)
        for _ in range(random.randint(5, 7)):
            area = random.choices(AREAS, PESOS_AREA)[0]
            trab, desc = random.choice(TRABALHOS)
            n_itens = random.randint(1, 3)
            itens = []
            for _ in range(n_itens):
                cod, nome, preco = random.choice(ITENS)
                compr = round(random.uniform(2, 30), 2)
                larg = round(random.uniform(0.3, 4), 2)
                lados = random.choice([1, 2])
                qtd = random.randint(2, 60)
                m2 = round(compr * larg * lados * qtd, 2)
                itens.append([cod, nome, compr, larg, lados, qtd, m2, preco, round(m2 * preco, 2)])
            m2_total = round(sum(i[6] for i in itens), 2)
            total = round(sum(i[8] for i in itens), 2)
            exec_pct = random.choice([1, 1, 1, 1, 0.9, 0.8])
            executado = round(total * exec_pct, 2)
            if exec_pct == 1:
                status_fin = "✅ 100% cobrado"
            else:
                status_fin = f"⚠️ Falta: {brl(total - executado)}"
            ini = fech - dt.timedelta(days=random.randint(5, 25))
            fim = ini + dt.timedelta(days=random.randint(0, 6))
            wo = random.choice([f"WO9{random.randint(100000, 999999)}", str(random.randint(9000000, 9999999)), "-"])
            tag = f"EQ-{random.randint(100, 499)}-PIN-{random.randint(1, 20):02d}"
            if random.random() < 0.1:  # TAG composta (várias no mesmo campo), como acontece na planilha real
                tag += f" / EQ-{random.randint(100, 499)}-PIN-{random.randint(1, 20):02d}"
            cab = {"FECHAMENTO": fech, "CONTROLE": random.choice(STATUS_CONTROLE), "STATUS": "CONCLUÍDO",
                   "STATUS FINANCEIRO": status_fin, "SEMANA": f"S{random.randint(1, 5)}", "N° OS": n_os,
                   "VALOR EXECUTADO (R$)": executado, "EXEC. (%)": exec_pct, "VALOR TOTAL (R$)": total,
                   "m² TOTAL": m2_total, "ÁREA": area, "SOLICITANTE": random.choice(SOLICITANTES),
                   "DATA INÍCIO": ini, "DATA FIM": fim, "WO/ST/EDAP": wo, "TAG": tag,
                   "DESCRIÇÃO DO ORÇAMENTO": f"{desc} - {area}", "DESCRIÇÃO DO TRABALHO": trab,
                   "DATA JUNTA": f"({ini:%d/%m/%Y}) A ({fim:%d/%m/%Y})", "STATUS BASE": "CONCLUÍDO",
                   "ÁREA BASE": area}
            for k, it in enumerate(itens):
                linha = dict(cab) if k == 0 else {
                    "FECHAMENTO": fech, "CONTROLE": cab["CONTROLE"], "STATUS": "CONCLUÍDO",
                    "STATUS FINANCEIRO": "", "SEMANA": "", "N° OS": n_os, "VALOR EXECUTADO (R$)": "",
                    "EXEC. (%)": "", "VALOR TOTAL (R$)": "", "m² TOTAL": "", "ÁREA": area,
                    "SOLICITANTE": cab["SOLICITANTE"], "DESCRIÇÃO DO TRABALHO": trab,
                    "STATUS BASE": "CONCLUÍDO", "ÁREA BASE": area}
                linha.update({"LINHAS": it[0], "DESCRIÇÃO DO ITEM DE FORNECIMENTO / SERV": it[1],
                              "COMPR.": it[2], "LARG.": it[3], "ALT.": None, "QTD. LADOS": it[4],
                              "DESC.": None, "M° ² TOTAL": it[6], "PREÇO HN (R$)": it[7],
                              "PREÇO 50% (R$)": "", "PREÇO 100%": "", "TOTAL GERAL": it[8]})
                linhas.append(linha)
            n_os += 1
    # caso de qualidade conhecido: executado lançado numa linha de item (não entra no consumo)
    for l in linhas:
        if l["STATUS FINANCEIRO"] == "" and l["FECHAMENTO"].month == 1:
            l["VALOR EXECUTADO (R$)"] = 1234.56
            break

    wb = Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    ws.append(COLUNAS)
    for l in linhas:
        ws.append([l.get(c) for c in COLUNAS])
    for j, c in enumerate(COLUNAS, start=1):
        fmt = FORMATOS.get(c)
        if fmt:
            for i in range(2, ws.max_row + 1):
                ws.cell(i, j).number_format = fmt
    os.makedirs(os.path.dirname(DESTINO), exist_ok=True)
    wb.save(DESTINO)

    cab = [l for l in linhas if l["STATUS FINANCEIRO"]]
    tv = sum(l["VALOR EXECUTADO (R$)"] for l in cab)
    tq = sum(l["m² TOTAL"] for l in cab)
    print(f"{DESTINO}: {len(linhas)} linhas, {len(cab)} cabeçalhos, executado {brl(tv)}, "
          f"m² {tq:,.2f}, R$/m² {tv / tq:,.2f}")


if __name__ == "__main__":
    main()
