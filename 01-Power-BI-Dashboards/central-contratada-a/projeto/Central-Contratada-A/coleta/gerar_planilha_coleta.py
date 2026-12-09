"""Gera a planilha de coleta (fechamento mensal) do Central Contratada-A.

Uso (sempre com python -I):
  python -I coleta/gerar_planilha_coleta.py                     cria coleta/Contratada-A - Fechamento Mensal.xlsx
        [--fonte ARQ.xlsx] [--periodo 2026-11] [--sem-carga-inicial] [--sobrescrever]
  python -I coleta/gerar_planilha_coleta.py --abrir-periodo 2026-12 [--arquivo ARQ.xlsx]
        abre um fechamento numa planilha já em uso (baixe a do SharePoint, rode, confira e suba de volta):
        1) move para o histórico (abas ocultas Hist_*) toda linha visível de fechamento ANTERIOR ao informado;
        2) cria as linhas pré-preenchidas do fechamento informado. Faz backup antes.
        Linhas de fechamento igual ou posterior ficam visíveis (dá para manter dois meses abertos).

Layout:
  - Abas de preenchimento: linha 1 = aviso; a tabela do Excel começa na linha 2 (cabeçalho = 1ª linha
    da tabela). O Power BI lê pelo NOME da tabela, então a posição não importa.
  - Visível = só fechamentos abertos. Histórico (inclui a carga inicial) = abas ocultas Hist_*, mesmas colunas.
    O modelo une Hist_<tabela> + <tabela>, nesta ordem; por chave vale a última linha (correção).
  - Proteção leve, sem senha: só colunas cinzas (consulta) e técnicas (ocultas) travadas.
  - Nada calculado é digitado: desvio em dias, custo adicional (= MAX(0, real - previsto)),
    saldo e disponibilidade ficam para o modelo. Colunas cinzas são consulta ao cadastro.
  - Fechamento de 21 a 20; rótulo AAAA-MM = mês do dia 20 (2026-11 = 21/10 a 20/11).
  - Pré-cadastro usa somente o que existe na planilha de controle atual; o resto fica vazio.
"""
import argparse
import datetime as dt
import os
import shutil
import sys

try:
    import openpyxl
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Protection, Side
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.utils import get_column_letter
    from openpyxl.workbook.defined_name import DefinedName
    from openpyxl.worksheet.datavalidation import DataValidation
    from openpyxl.worksheet.table import Table, TableStyleInfo
except ImportError:  # pragma: no cover
    sys.exit("Falta o openpyxl: python -m pip install openpyxl")

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "coleta", "Contratada-A - Fechamento Mensal.xlsx")
FONTE = os.path.join(RAIZ, "db_produtividade",
                     "Contratada-A - Controle de Produtividade - Atualizado 16_11_26.xlsx")
COPIA_FONTE = "cópia 16/11/2026"
LIMITE = 3000                      # linhas cobertas por validação e formatação condicional
DATA_MIN, DATA_MAX = dt.date(2026, 1, 1), dt.date(2029, 12, 31)
CAB_LANC = 2                       # linha do cabeçalho nas abas de preenchimento (linha 1 = aviso)
AVISO = ("Preencha só as células brancas.  Cinza = cadastro (não muda) · amarelo = falta preencher · "
         "vermelho = desvio sem justificativa.  Dúvidas: aba Instruções.")

# Design system (prototipos/_modelo/estilo.css; contraste medido com paleta.py)
COR_CAB, COR_CAB_TXT = "0057A5", "FFFFFF"          # 7,22:1  (cabeçalho de coluna a preencher)
COR_CAB_PRE = "566978"                              # 5,69:1 com branco (cabeçalho de coluna de consulta)
COR_PRE, COR_PRE_TXT = "F3F7F9", "566978"          # 5,28:1  (consulta, não editar)
COR_FALTA = "FFF4D6"                                # 12,12:1 com texto #163247
COR_ERRO, COR_ERRO_TXT = "FBE3E4", "B83740"         # 4,70:1
COR_TXT, COR_BORDA = "163247", "E3EBF0"
FONTE_TXT = "Arial"

CONTRATOS_CHAVE = {  # (Contrato, Descrição) da aba Vigência -> chave (decisão do usuário 29/11/2026)
    ("Tanques e Vasos", "CONTRATADA-A"): "TV-MON", ("Tanques e Vasos", "CONTRATADA-B"): "TV-FER",
    ("Troca de tubos", "CONTRATADA-A"): "TT-MON", ("Troca de tubos", "CONTRATADA-B"): "TT-FER",
    ("Hidrojato", "CONTRATADA-A"): "HJ-MON", ("Hidrojato", "CONTRATADA-B"): "HJ-FER",
    ("SOI", "CONTRATADA-A"): "SOI-MON",
}
# Unidade de execução: só o que o usuário decidiu (TV-FER e TT-FER: só R$ e dias, A6)
UNID_EXEC = {"TV-MON": "Serviço por tag (PPU)", "TT-MON": "Tubos trocados (und)",
             "HJ-MON": "Horas-homem (HH)", "HJ-FER": "Horas-máquina", "SOI-MON": "Horas-homem (HH)"}

# ---------------------------------------------------------------- layout das abas
# tipo: pre = consulta/pré-preenchida (cinza, travada) | in = preenche (destravada) | hid = técnica oculta
SERV = [  # aba "Tanques e Vasos" -> tabela Execucao (um serviço programado no fechamento; todos os contratos)
    ("Fechamento", 12, "pre", "@", "periodo"),
    ("Contrato", 26, "pre", None, None),
    ("Tag", 18, "pre", None, None),
    ("Área", 13, "pre", None, None),
    ("Serviço", 20, "pre", None, None),
    ("Tipo", 11, "pre", None, None),
    ("Início previsto", 16, "pre", "dd/mm/yyyy hh:mm", None),
    ("Término previsto", 16, "pre", "dd/mm/yyyy hh:mm", None),
    ("Custo previsto (R$)", 16, "pre", "#,##0.00", None),
    ("Início realizado", 16, "in", "dd/mm/yyyy hh:mm", "data"),
    ("Término realizado", 16, "in", "dd/mm/yyyy hh:mm", "data"),
    ("Impacto Contratada-A (h)", 14, "in", "#,##0.0", "horas_sinal"),
    ("Impacto EmpresaX (h)", 14, "in", "#,##0.0", "horas_sinal"),
    ("Custo real (R$)", 16, "in", "#,##0.00", "valor"),
    ("Justificativa", 60, "in", None, None),
    ("Incidentes (opcional)", 12, "in", "0", "inteiro"),
    ("Motivo da correção", 28, "in", None, None),
    ("ID_Programacao", 12, "hid", None, None),
    ("Origem", 20, "hid", None, None),
]
TT = [  # aba "Troca de Tubos" -> Fech_TT (tag no fechamento)
    ("Fechamento", 12, "pre", "@", "periodo"),
    ("Tag", 18, "pre", None, "tag"),
    ("Área", 14, "pre", None, None),
    ("Tubos trocados (und)", 14, "in", "#,##0", "inteiro"),
    ("Justificativa", 60, "in", None, None),
    ("Motivo da correção", 28, "in", None, None),
    ("ID_Contrato", 10, "hid", None, None),
    ("Origem", 20, "hid", None, None),
]
HJ = [  # aba "Hidrojato" -> Fech_HJ (equipamento/equipe no fechamento)
    ("Fechamento", 12, "pre", "@", "periodo"),
    ("Contrato", 30, "pre", None, None),
    ("Equipamento / equipe", 22, "pre", None, "equip"),
    ("Horas trabalhadas", 14, "in", "#,##0.0", "horas"),
    ("Horas disponíveis", 14, "in", "#,##0.0", "horas"),
    ("Justificativa", 60, "in", None, None),
    ("Motivo da correção", 28, "in", None, None),
    ("ID_Contrato", 10, "hid", None, None),
    ("Origem", 20, "hid", None, None),
]
SOI = [  # aba "SOI" -> Fech_SOI
    ("Fechamento", 12, "pre", "@", "periodo"),
    ("HH realizadas", 14, "in", "#,##0.0", "horas"),
    ("Justificativa", 60, "in", None, None),
    ("Motivo da correção", 28, "in", None, None),
    ("ID_Contrato", 10, "hid", None, None),
    ("Origem", 20, "hid", None, None),
]
MED = [  # aba "Medição" -> Medicao (contrato no fechamento)
    ("Fechamento", 12, "pre", "@", "periodo"),
    ("Contrato", 26, "pre", None, None),
    ("Valor medido (R$)", 18, "in", "#,##0.00", "valor"),
    ("PAS (%)", 10, "in", "0%", "pct"),
    ("Motivo da correção", 28, "in", None, None),
    ("ID_Contrato", 10, "hid", None, None),
    ("Origem", 20, "hid", None, None),
]
LANCAMENTO = [  # (aba, tabela, colunas, congelar, aba do histórico, tabela do histórico)
    ("Tanques e Vasos", "Execucao", SERV, "D3", "Hist_TV", "Hist_Execucao"),
    ("Troca de Tubos", "Fech_TT", TT, "C3", "Hist_TT", "Hist_TT"),
    ("Hidrojato", "Fech_HJ", HJ, "D3", "Hist_HJ", "Hist_HJ"),
    ("SOI", "Fech_SOI", SOI, "B3", "Hist_SOI", "Hist_SOI"),
    ("Medição", "Medicao", MED, "C3", "Hist_Medicao", "Hist_Medicao"),
]
# Cadastros (ocultos). Colunas na ordem: as fórmulas de consulta dependem das letras.
CAD = {
    "Contratos": ["ID_Contrato", "Rotulo", "Frente", "Fornecedor", "Recurso", "Unidade_Recurso",
                  "Unidade_Execucao", "Valor_OC_R$", "HH_Contratadas", "Inicio_Vigencia",
                  "Fim_Vigencia", "Fonte"],
    "Tags": ["Tag", "Descricao", "Frente", "Area", "Tipo_Tag", "Tag_Pai", "Ativa", "Fonte",
             "Observacao"],
    "Equipamentos": ["Equipamento", "Descricao", "ID_Contrato", "Ativo", "Fonte"],
    "Programacao": ["ID_Programacao", "ID_Contrato", "Tag", "Servico", "Tipo", "Periodo_Previsto",
                    "Inicio_Previsto", "Termino_Previsto", "Custo_Previsto", "Fonte", "Observacao"],
    "Metas": ["Periodo_Fech", "ID_Contrato", "Indicador", "Unidade", "Meta", "Fonte_Meta"],
    "Listas": ["Periodo_Fech", "Frente", "Area", "Servico", "Tipo", "Tipo_Tag", "Recurso", "Sim_Nao"],
}
CAD_FMT = {
    "Contratos": {"Valor_OC_R$": "#,##0.00", "HH_Contratadas": "#,##0", "Inicio_Vigencia": "dd/mm/yyyy",
                  "Fim_Vigencia": "dd/mm/yyyy"},
    "Programacao": {"Periodo_Previsto": "@", "Inicio_Previsto": "dd/mm/yyyy hh:mm",
                    "Termino_Previsto": "dd/mm/yyyy hh:mm", "Custo_Previsto": "#,##0.00"},
    "Metas": {"Periodo_Fech": "@", "Meta": "#,##0"},
    "Listas": {"Periodo_Fech": "@"},
}
CAD_LARG = {"Rotulo": 28, "Fonte": 34, "Observacao": 48, "Fonte_Meta": 36, "Unidade_Execucao": 24,
            "Tag": 18, "Tag_Pai": 18, "Valor_OC_R$": 18, "Inicio_Previsto": 17, "Termino_Previsto": 17}

INSTRUCOES = [
    "Fechamento mensal — como preencher",
    "1. Quem preenche: a contratada, a cada fechamento, do dia 21 ao dia 20. O fechamento 2026-11 vai de 21/10 a 20/11.",
    "2. As linhas do mês já estão criadas. Preencha só as células brancas; amarelo = ainda falta; cinza = cadastro (não muda).",
    "3. Tanques e Vasos: datas realizadas, impacto em horas e custo real. Troca de Tubos: tubos por tag. Hidrojato: horas trabalhadas e disponíveis. SOI: HH do mês. Medição: valor medido (R$) e PAS.",
    "4. Datas com hora no formato dd/mm/aaaa hh:mm. Ganho de horas = número negativo.",
    "5. Célula vermelha = desvio de prazo, custo ou impacto sem justificativa: escreva o motivo em texto livre.",
    "6. Mês já arquivado não se altera: para corrigir, peça ao gestor uma linha nova com o motivo da correção.",
    "7. Falta uma tag, equipamento ou serviço? Avise o gestor.",
]
NOTAS_GESTOR = [
    "Notas do gestor (aba oculta)",
    "Cadastros nas abas ocultas Contratos, Tags, Equipamentos, Programacao, Metas e Listas. Uma tag por linha.",
    "Abrir o mês: baixe o arquivo, rode  python -I coleta/gerar_planilha_coleta.py --abrir-periodo AAAA-MM --arquivo <arquivo>  e suba de volta. O script move os meses anteriores para as abas Hist_* e cria as linhas do mês.",
    "Linha nova à mão: Revisar > Desproteger planilha (sem senha), insira a linha dentro da tabela e proteja de novo. O Excel não deixa a tabela crescer com a aba protegida.",
    "Correção de mês arquivado: inclua na aba visível uma linha com o Fechamento antigo, os valores corretos e o 'Motivo da correção'. Vale a última linha (histórico, depois a aba visível).",
    "Histórico: abas ocultas Hist_* (mesmas colunas). Origem = 'Carga inicial' veio da planilha de controle (" + COPIA_FONTE + ").",
]

# ---------------------------------------------------------------- utilitários
def periodos(inicio="2026-02", fim="2029-01"):
    y, m = map(int, inicio.split("-"))
    out = []
    while f"{y:04d}-{m:02d}" <= fim:
        out.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def txt(v):
    if v is None:
        return None
    s = str(v).replace(" ", " ").strip()
    return s or None


def num(v):
    return None if v is None or v == "" else float(v)


FINO = Side(style="thin", color=COR_BORDA)
BORDA = Border(left=FINO, right=FINO, top=FINO, bottom=FINO)


def cabecalho(ws, nomes, larguras, linha=1, tipos=None):
    for c, nome in enumerate(nomes, 1):
        cel = ws.cell(linha, c, nome)
        cel.font = Font(name=FONTE_TXT, bold=True, color=COR_CAB_TXT, size=10)
        pre = tipos is not None and tipos[c - 1] != "in"
        cel.fill = PatternFill("solid", fgColor=COR_CAB_PRE if pre else COR_CAB)
        cel.alignment = Alignment(wrap_text=True, vertical="center")
        cel.border = BORDA
        cel.protection = Protection(locked=True)
        ws.column_dimensions[get_column_letter(c)].width = larguras[c - 1]
    ws.row_dimensions[linha].height = 32


def criar_tabela(ws, nome, ncol, ult, cab=1):
    ref = f"A{cab}:{get_column_letter(ncol)}{max(ult, cab + 1)}"
    t = Table(displayName=nome, ref=ref)
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=False)
    ws.add_table(t)


def ajustar_tabela(ws, nome, ult):
    t = ws.tables[nome]
    a, b = t.ref.split(":")
    cab = int("".join(ch for ch in a if ch.isdigit()))
    t.ref = f"{a}:{b.rstrip('0123456789')}{max(ult, cab + 1)}"
    if t.autoFilter is not None:
        t.autoFilter.ref = t.ref


def ler_tabela(ws, nome):
    """(cabeçalho, linhas, linha do cabeçalho). Cada linha = dict com _linha."""
    t = ws.tables[nome]
    a, b = t.ref.split(":")
    linhas = list(ws[a:b])
    cab = [c.value for c in linhas[0]]
    out = []
    for row in linhas[1:]:
        d = dict(zip(cab, (c.value for c in row)))
        d["_linha"] = row[0].row
        out.append(d)
    return cab, out, linhas[0][0].row


def vazia(d, cab):
    """Linha sem dado digitado (fórmulas de consulta não contam)."""
    return all(d.get(k) in (None, "") or str(d.get(k)).startswith("=") for k in cab)


# ---------------------------------------------------------------- leitura da fonte (planilha de controle)
GERAL_CAB = ["Contrato", "Tanque", "Área", "Serviço", "TIPO", "Data", "Headcount", "HH",
             "Inicio Previsto", "Inicio Realizado", "Variação", "Justificativa", "Término Previsto",
             "Término Realizado", "Variação", "Justificativa", "Impacto Contratada-A(h)", "Justificativa",
             "Impacto EmpresaX (h)", "Justificativa", "Custo Previsto", "Custo Real", "Custo Adicional",
             "Variação", "Justificativa", "Incidentes", "Descrição"]
VIG_CAB = ["Contrato", "Descrição", "Inicio Vigência", "Término da Vigência", "Valor da OC"]


def ler_fonte(caminho):
    wb = openpyxl.load_workbook(caminho, data_only=True, read_only=True)
    # GERAL: cabeçalho na linha 4, coluna B em diante (nomes duplicados -> por posição)
    ws = wb["GERAL"]
    linhas = list(ws.iter_rows(min_row=4, values_only=True))
    cab = [txt(v) for v in linhas[0][1:1 + len(GERAL_CAB)]]
    if cab != GERAL_CAB:  # trava de cabeçalhos
        sys.exit(f"GERAL mudou de layout. Esperado {GERAL_CAB}\nEncontrado {cab}")
    geral = []
    for n, r in enumerate(linhas[1:], 5):
        r = list(r[1:1 + len(GERAL_CAB)])
        if txt(r[1]) is None:
            continue
        geral.append({"linha": n, "contrato": txt(r[0]), "tag": txt(r[1]), "area": txt(r[2]),
                      "servico": txt(r[3]), "tipo": txt(r[4]), "data": r[5],
                      "ini_prev": r[8], "ini_real": r[9], "just_ini": txt(r[11]),
                      "ter_prev": r[12], "ter_real": r[13], "just_ter": txt(r[15]),
                      "imp_mon": num(r[16]), "just_mon": txt(r[17]),
                      "imp_alu": num(r[18]), "just_alu": txt(r[19]),
                      "custo_prev": num(r[20]), "custo_real": num(r[21]), "just_custo": txt(r[24]),
                      "incidentes": r[25]})
    # Vigência: cabeçalho na linha 4, coluna C em diante; meses em L..W
    ws = wb["Vigência do Contrato"]
    linhas = list(ws.iter_rows(min_row=4, values_only=True))
    cab = [txt(v) for v in linhas[0][2:7]]
    if cab != VIG_CAB:
        sys.exit(f"Vigência mudou de layout. Esperado {VIG_CAB}\nEncontrado {cab}")
    meses = linhas[0][11:23]
    vig = []
    for r in linhas[1:]:
        if txt(r[2]) is None:
            continue
        chave = CONTRATOS_CHAVE.get((txt(r[2]), txt(r[3])))
        if chave is None:
            sys.exit(f"Contrato sem chave: {r[2]} / {r[3]}")
        med = {f"{m.year:04d}-{m.month:02d}": float(v) for m, v in zip(meses, r[11:23])
               if isinstance(m, dt.datetime) and v not in (None, "")}
        vig.append({"id": chave, "frente": txt(r[2]), "fornecedor": txt(r[3]), "ini": r[4],
                    "fim": r[5], "oc": num(r[6]), "acum": num(r[7]), "medicao": med})
    wb.close()
    return geral, vig


def expandir_faixa(tag):
    """'Z37-RE-021 ao 25' -> ['Z37-RE-021', ..., 'Z37-RE-025']; senão []"""
    if " ao " not in tag:
        return []
    base, fim = tag.split(" ao ")
    pref, ini = base.rsplit("-", 1)
    a, b = int(ini), int(fim.strip())
    return [f"{pref}-{i:0{len(ini)}d}" for i in range(a, b + 1)]


# ---------------------------------------------------------------- linhas de lançamento de um período
def linhas_periodo(periodo, programacao, execucao, tags, equip, metas):
    """Linhas pré-preenchidas do fechamento. execucao = histórico + visível. Retorna tabela -> lista."""
    feito = {e["ID_Programacao"] for e in execucao if e.get("Término realizado") not in (None, "")}
    ja = {e["ID_Programacao"] for e in execucao if e.get("Fechamento") == periodo}
    serv = []
    for p in programacao:
        pid, pp = p.get("ID_Programacao"), str(p.get("Periodo_Previsto") or "")
        if not pid or pid in ja:
            continue
        if pp == periodo or (pp and pp < periodo and pid not in feito):  # do mês + pendentes
            serv.append({"Fechamento": periodo, "ID_Programacao": pid})
    tt = [{"Fechamento": periodo, "Tag": t["Tag"], "ID_Contrato": "TT-MON"} for t in tags
          if t.get("Tag") and t.get("Frente") == "Troca de tubos" and t.get("Ativa") != "N"]
    hj = [{"Fechamento": periodo, "Equipamento / equipe": e["Equipamento"], "ID_Contrato": e["ID_Contrato"]}
          for e in equip if e.get("Equipamento") and e.get("Ativo") != "N"]
    soi = [{"Fechamento": periodo, "ID_Contrato": "SOI-MON"}]
    med = [{"Fechamento": periodo, "ID_Contrato": c} for c in CONTRATOS_CHAVE.values()]
    # metas: repete as do último período cadastrado (premissa A1: a meta vale igual todo mês)
    novas = []
    if not any(str(m.get("Periodo_Fech")) == periodo for m in metas):
        ant = sorted({str(m["Periodo_Fech"]) for m in metas if m.get("Periodo_Fech")
                      and str(m["Periodo_Fech"]) < periodo})
        if ant:
            novas = [dict(m, Periodo_Fech=periodo) for m in metas if str(m.get("Periodo_Fech")) == ant[-1]]
    return {"Execucao": serv, "Fech_TT": tt, "Fech_HJ": hj, "Fech_SOI": soi, "Medicao": med,
            "Metas": novas}


# ---------------------------------------------------------------- escrita das abas de lançamento
def letras(cols):
    return {c[0]: get_column_letter(i) for i, c in enumerate(cols, 1)}


def consulta(tab, col_ret, chave, col_chave="$A:$A"):
    x = f"INDEX({tab}!${col_ret}:${col_ret},MATCH({chave},{tab}!{col_chave},0))"
    return f'=IFERROR(IF({x}="","",{x}),"")'


def formulas(tabela, L, r):
    """Fórmulas das colunas cinzas (consulta ao cadastro) na linha r."""
    if tabela == "Execucao":
        idc = f"${L['ID_Programacao']}{r}"
        contrato = f"INDEX(Programacao!$B:$B,MATCH({idc},Programacao!$A:$A,0))"
        return {
            "Contrato": f'=IFERROR(INDEX(Contratos!$B:$B,MATCH({contrato},Contratos!$A:$A,0)),"")',
            "Tag": consulta("Programacao", "C", idc), "Serviço": consulta("Programacao", "D", idc),
            "Tipo": consulta("Programacao", "E", idc),
            "Início previsto": consulta("Programacao", "G", idc),
            "Término previsto": consulta("Programacao", "H", idc),
            "Custo previsto (R$)": consulta("Programacao", "I", idc),
            "Área": consulta("Tags", "D", f"${L['Tag']}{r}"),
        }
    if tabela == "Fech_TT":
        return {"Área": consulta("Tags", "D", f"${L['Tag']}{r}")}
    if tabela in ("Fech_HJ", "Medicao"):
        idc = f"${L['ID_Contrato']}{r}"
        rot = f"INDEX(Contratos!$B:$B,MATCH({idc},Contratos!$A:$A,0))"
        if tabela == "Fech_HJ":
            un = f"INDEX(Contratos!$G:$G,MATCH({idc},Contratos!$A:$A,0))"
            return {"Contrato": f'=IFERROR({rot}&" ("&LOWER({un})&")","")'}
        return {"Contrato": f'=IFERROR({rot},"")'}
    return {}


def estilo_celula(cel, tipo, fmt):
    cel.font = Font(name=FONTE_TXT, size=10, color=COR_PRE_TXT if tipo == "pre" else COR_TXT)
    cel.fill = PatternFill("solid", fgColor=COR_PRE) if tipo == "pre" else PatternFill(fill_type=None)
    cel.border = BORDA
    cel.alignment = Alignment(vertical="top", wrap_text=(fmt is None and tipo == "in"))
    if fmt:
        cel.number_format = fmt
    cel.protection = Protection(locked=(tipo != "in"))  # proteção leve: só cinza e técnica travadas


def escrever_linhas(ws, tabela, cols, linhas, inicio):
    L = letras(cols)
    for k, d in enumerate(linhas):
        r = inicio + k
        f = formulas(tabela, L, r)
        for c, (nome, _, tipo, fmt, _v) in enumerate(cols, 1):
            estilo_celula(ws.cell(r, c, f.get(nome, d.get(nome))), tipo, fmt)
    return inicio + len(linhas) - 1


def limpar_linhas(ws, de, ate, ncol):
    for r in range(de, ate + 1):
        for c in range(1, ncol + 1):
            cel = ws.cell(r, c)
            cel.value = None
            cel.style = "Normal"


def validacoes(ws, cols, r0):
    L = letras(cols)
    msgs = {
        "periodo": ("list", "=lst_Periodo", "Fechamento", "Escolha o fechamento na lista (AAAA-MM; 2026-11 = 21/10 a 20/11)."),
        "tag": ("list", "=lst_Tag", "Tag", "Escolha uma tag cadastrada. Tag nova: peça ao gestor."),
        "equip": ("list", "=lst_Equip", "Equipamento", "Escolha um equipamento cadastrado. Novo: peça ao gestor."),
        "data": ("date", None, "Data", "Digite data e hora (dd/mm/aaaa hh:mm) entre 01/01/2026 e 31/12/2029."),
        "valor": ("decimal", None, "Valor", "Digite um valor em reais maior ou igual a zero."),
        "horas": ("decimal", None, "Horas", "Digite as horas (número maior ou igual a zero)."),
        "horas_sinal": ("decimal", None, "Horas", "Digite as horas de impacto. Ganho = número negativo."),
        "inteiro": ("whole", None, "Quantidade", "Digite um número inteiro maior ou igual a zero."),
        "pct": ("decimal", None, "PAS", "Digite o percentual (ex.: 95%), entre 0% e 100%."),
    }
    for nome, _, tipo, _f, val in cols:
        if not val:
            continue
        kind, f1, tit, msg = msgs[val]
        if kind == "list":
            dv = DataValidation(type="list", formula1=f1, allow_blank=True)
        elif kind == "date":
            dv = DataValidation(type="date", operator="between", formula1=str((DATA_MIN - dt.date(1899, 12, 30)).days),
                                formula2=str((DATA_MAX - dt.date(1899, 12, 30)).days + 0.99999), allow_blank=True)
        elif val == "horas_sinal":
            dv = DataValidation(type="decimal", operator="between", formula1="-100000", formula2="100000", allow_blank=True)
        elif val == "pct":
            dv = DataValidation(type="decimal", operator="between", formula1="0", formula2="1", allow_blank=True)
        else:
            dv = DataValidation(type=kind, operator="greaterThanOrEqual", formula1="0", allow_blank=True)
        dv.error, dv.errorTitle, dv.prompt, dv.promptTitle = msg, tit, msg, tit
        dv.showErrorMessage, dv.showInputMessage = True, tipo == "in"
        dv.add(f"{L[nome]}{r0}:{L[nome]}{LIMITE}")
        ws.add_data_validation(dv)


def formatacao_condicional(ws, tabela, cols, r0):
    L = letras(cols)
    falta = PatternFill("solid", fgColor=COR_FALTA, bgColor=COR_FALTA)
    erro = PatternFill("solid", fgColor=COR_ERRO, bgColor=COR_ERRO)
    erro_f = Font(color=COR_ERRO_TXT, bold=True)
    o, a = L["Origem"], L["Fechamento"]
    aberta = f'AND(${a}{r0}<>"",LEFT(${o}{r0},13)<>"Carga inicial")'
    obrig = {"Execucao": ["Início realizado", "Término realizado", "Custo real (R$)"],
             "Fech_TT": ["Tubos trocados (und)"], "Fech_HJ": ["Horas trabalhadas", "Horas disponíveis"],
             "Fech_SOI": ["HH realizadas"], "Medicao": ["Valor medido (R$)", "PAS (%)"]}[tabela]
    for nome in obrig:
        c = L[nome]
        ws.conditional_formatting.add(f"{c}{r0}:{c}{LIMITE}",
                                      FormulaRule(formula=[f'AND({aberta},${c}{r0}="")'], fill=falta))
    if tabela == "Execucao":  # desvio sem justificativa
        tp, tr = L["Término previsto"], L["Término realizado"]
        cp, cr = L["Custo previsto (R$)"], L["Custo real (R$)"]
        im, ia, j = L["Impacto Contratada-A (h)"], L["Impacto EmpresaX (h)"], L["Justificativa"]
        n = r0
        desvio = (f"OR(AND(ISNUMBER(${tr}{n}),ISNUMBER(${tp}{n}),INT(${tr}{n})<>INT(${tp}{n})),"
                  f"AND(ISNUMBER(${cr}{n}),ISNUMBER(${cp}{n}),${cr}{n}>${cp}{n}),"
                  f"AND(ISNUMBER(${im}{n}),${im}{n}<>0),AND(ISNUMBER(${ia}{n}),${ia}{n}<>0))")
        ws.conditional_formatting.add(f"{j}{r0}:{j}{LIMITE}", FormulaRule(
            formula=[f'AND({aberta},${j}{n}="",{desvio})'], fill=erro, font=erro_f))
    if tabela == "Fech_HJ":  # horas trabalhadas acima das disponíveis = erro de digitação
        t, d = L["Horas trabalhadas"], L["Horas disponíveis"]
        ws.conditional_formatting.add(f"{t}{r0}:{t}{LIMITE}", FormulaRule(
            formula=[f"AND(ISNUMBER(${t}{r0}),ISNUMBER(${d}{r0}),${t}{r0}>${d}{r0})"], fill=erro, font=erro_f))


def proteger(ws):
    """Proteção leve, sem senha: evita sobrescrever consulta/técnica; libera formatar, filtrar, ordenar, inserir."""
    p = ws.protection
    p.sheet = True
    for k in ("autoFilter", "sort", "formatColumns", "formatRows", "formatCells", "insertRows", "deleteRows"):
        setattr(p, k, False)  # False = permitido


def aba_lancamento(wb, aba, tabela, cols, congelar, linhas):
    ws = wb.create_sheet(aba)
    r0 = CAB_LANC + 1
    aviso = ws.cell(1, 1, AVISO)
    aviso.font = Font(name=FONTE_TXT, size=11, bold=True, color=COR_CAB)
    aviso.alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 24
    cabecalho(ws, [c[0] for c in cols], [c[1] for c in cols], CAB_LANC, [c[2] for c in cols])
    ult = escrever_linhas(ws, tabela, cols, linhas or [{}], r0)  # tabela precisa de 1 linha de dados
    criar_tabela(ws, tabela, len(cols), ult, CAB_LANC)
    for i, c in enumerate(cols, 1):
        if c[2] == "hid":
            ws.column_dimensions[get_column_letter(i)].hidden = True
    ws.freeze_panes = congelar
    validacoes(ws, cols, r0)
    formatacao_condicional(ws, tabela, cols, r0)
    proteger(ws)
    ws.sheet_properties.tabColor = COR_CAB
    return ws


def aba_historico(wb, aba, tabela, tabela_vis, cols, linhas):
    ws = wb.create_sheet(aba)
    cabecalho(ws, [c[0] for c in cols], [c[1] for c in cols], 1, [c[2] for c in cols])
    ult = escrever_linhas(ws, tabela_vis, cols, linhas or [{}], 2)
    criar_tabela(ws, tabela, len(cols), ult, 1)
    ws.freeze_panes = "B2"
    ws.sheet_state = "hidden"
    return ws


# ---------------------------------------------------------------- cadastros
def aba_cadastro(wb, nome, linhas):
    ws = wb.create_sheet(nome)
    cols = CAD[nome]
    cabecalho(ws, cols, [CAD_LARG.get(c, 14) for c in cols])
    fmts = CAD_FMT.get(nome, {})
    linhas = linhas or [{}]
    for r, d in enumerate(linhas, 2):
        for c, col in enumerate(cols, 1):
            cel = ws.cell(r, c, d.get(col))
            cel.font = Font(name=FONTE_TXT, size=10, color=COR_TXT)
            cel.border = BORDA
            if col in fmts:
                cel.number_format = fmts[col]
    criar_tabela(ws, nome, len(cols), len(linhas) + 1)
    ws.freeze_panes = "B2"
    ws.sheet_state = "hidden"
    return ws


def validacoes_cadastro(wb):
    regras = {
        "Contratos": {"Frente": "=lst_Frente", "Recurso": "=lst_Recurso"},
        "Tags": {"Frente": "=lst_Frente", "Area": "=lst_Area", "Tipo_Tag": "=lst_TipoTag",
                 "Tag_Pai": "=lst_Tag", "Ativa": "=lst_SimNao"},
        "Equipamentos": {"ID_Contrato": "=lst_Contrato", "Ativo": "=lst_SimNao"},
        "Programacao": {"ID_Contrato": "=lst_Contrato", "Tag": "=lst_Tag", "Servico": "=lst_Servico",
                        "Tipo": "=lst_Tipo", "Periodo_Previsto": "=lst_Periodo"},
        "Metas": {"Periodo_Fech": "=lst_Periodo", "ID_Contrato": "=lst_Contrato"},
    }
    for aba, mapa in regras.items():
        ws, cols = wb[aba], CAD[aba]
        for col, f1 in mapa.items():
            dv = DataValidation(type="list", formula1=f1, allow_blank=True)
            dv.error, dv.errorTitle, dv.showErrorMessage = "Escolha um valor da lista.", col, True
            letra = get_column_letter(cols.index(col) + 1)
            dv.add(f"{letra}2:{letra}{LIMITE}")
            ws.add_data_validation(dv)
        for col in cols:
            if col in ("Inicio_Previsto", "Termino_Previsto", "Inicio_Vigencia", "Fim_Vigencia"):
                letra = get_column_letter(cols.index(col) + 1)
                dv = DataValidation(type="date", operator="greaterThan", formula1="46023", allow_blank=True)
                dv.error, dv.showErrorMessage = "Digite uma data (dd/mm/aaaa).", True
                dv.add(f"{letra}2:{letra}{LIMITE}")
                ws.add_data_validation(dv)


def nomes_definidos(wb):
    def dinamico(aba, letra):
        return f"OFFSET('{aba}'!${letra}$2,0,0,MAX(1,COUNTA('{aba}'!${letra}:${letra})-1),1)"
    nomes = {"lst_Periodo": dinamico("Listas", "A"), "lst_Frente": dinamico("Listas", "B"),
             "lst_Area": dinamico("Listas", "C"), "lst_Servico": dinamico("Listas", "D"),
             "lst_Tipo": dinamico("Listas", "E"), "lst_TipoTag": dinamico("Listas", "F"),
             "lst_Recurso": dinamico("Listas", "G"), "lst_SimNao": dinamico("Listas", "H"),
             "lst_Tag": dinamico("Tags", "A"), "lst_Contrato": dinamico("Contratos", "A"),
             "lst_Equip": dinamico("Equipamentos", "A")}
    for n, ref in nomes.items():
        wb.defined_names[n] = DefinedName(n, attr_text=ref)


def aba_texto(wb, nome, linhas, oculta=False):
    ws = wb.create_sheet(nome, 0 if not oculta else None)
    ws.column_dimensions["A"].width = 150
    for i, t in enumerate(linhas, 1):
        cel = ws.cell(i, 1, t)
        cel.font = Font(name=FONTE_TXT, size=14 if i == 1 else 11, bold=(i == 1),
                        color=COR_CAB if i == 1 else COR_TXT)
        cel.alignment = Alignment(wrap_text=True, vertical="center")
        ws.row_dimensions[i].height = 30 if i == 1 else 22
    ws.sheet_view.showGridLines = False
    if oculta:
        ws.sheet_state = "hidden"
    return ws


# ---------------------------------------------------------------- montagem a partir da fonte
def montar_cadastros(geral, vig):
    fonte_vig = f"Vigência do Contrato ({COPIA_FONTE})"
    contratos = []
    for v in vig:
        forn = "Contratada-A" if v["fornecedor"] == "CONTRATADA-A" else v["fornecedor"]
        contratos.append({
            "ID_Contrato": v["id"], "Rotulo": f"{v['frente']} · {forn}", "Frente": v["frente"],
            "Fornecedor": forn, "Recurso": "Pessoas" if forn == "Contratada-A" else "Equipamentos",
            "Unidade_Recurso": "HH" if forn == "Contratada-A" else "Hora-máquina",
            "Unidade_Execucao": UNID_EXEC.get(v["id"]), "Valor_OC_R$": v["oc"], "HH_Contratadas": None,
            "Inicio_Vigencia": v["ini"], "Fim_Vigencia": v["fim"], "Fonte": fonte_vig})
    tags, vistos = [], set()
    for g in geral:
        if g["tag"] in vistos:
            continue
        vistos.add(g["tag"])
        filhos = expandir_faixa(g["tag"])
        tags.append({"Tag": g["tag"], "Frente": g["contrato"], "Area": g["area"],
                     "Tipo_Tag": "Bancada" if filhos else "Equipamento", "Ativa": "S",
                     "Fonte": f"GERAL ({COPIA_FONTE})",
                     "Observacao": "Faixa da GERAL usada como tag da bancada; confirmar código oficial" if filhos else None})
        for f in filhos:
            if f not in vistos:
                vistos.add(f)
                tags.append({"Tag": f, "Frente": g["contrato"], "Area": g["area"], "Tipo_Tag": "Equipamento",
                             "Tag_Pai": g["tag"], "Ativa": "S", "Fonte": f"Derivada da faixa '{g['tag']}' da GERAL",
                             "Observacao": "Confirmar se a tag existe"})
    return contratos, tags


def montar_carga_inicial(geral, vig):
    prog, execu = [], []
    origem = f"Carga inicial (GERAL, {COPIA_FONTE})"
    for i, g in enumerate(sorted(geral, key=lambda x: (x["data"], x["linha"])), 1):
        pid = f"TV-{i:04d}"
        per = f"{g['data'].year:04d}-{g['data'].month:02d}"
        prog.append({"ID_Programacao": pid, "ID_Contrato": "TV-MON", "Tag": g["tag"], "Servico": g["servico"],
                     "Tipo": g["tipo"], "Periodo_Previsto": per, "Inicio_Previsto": None,
                     "Termino_Previsto": g["ter_prev"], "Custo_Previsto": g["custo_prev"],
                     "Fonte": f"GERAL linha {g['linha']} ({COPIA_FONTE})",
                     "Observacao": "Início previsto não carregado: na GERAL era igual ao realizado (sobrescrito)"})
        partes = [(r, g[k]) for r, k in (("Início", "just_ini"), ("Prazo", "just_ter"),
                                         ("Impacto Contratada-A", "just_mon"), ("Impacto EmpresaX", "just_alu"),
                                         ("Custo", "just_custo")) if g[k]]
        execu.append({"Fechamento": per, "ID_Programacao": pid, "Início realizado": g["ini_real"],
                      "Término realizado": g["ter_real"], "Impacto Contratada-A (h)": g["imp_mon"],
                      "Impacto EmpresaX (h)": g["imp_alu"], "Custo real (R$)": g["custo_real"],
                      "Justificativa": " | ".join(f"{r}: {t}" for r, t in partes) or None,
                      "Incidentes (opcional)": g["incidentes"], "Origem": origem})
    med = []
    for v in vig:
        for per, val in sorted(v["medicao"].items()):
            med.append({"Fechamento": per, "ID_Contrato": v["id"], "Valor medido (R$)": val,
                        "Origem": f"Carga inicial (Vigência, {COPIA_FONTE})"})
    return prog, execu, med


def gerar(args):
    if os.path.exists(SAIDA) and not args.sobrescrever:
        sys.exit(f"Já existe: {SAIDA}\nEla pode ter lançamentos. Use --abrir-periodo, ou --sobrescrever (faz backup).")
    if os.path.exists(SAIDA):
        backup(SAIDA, args.backup_assunto)
    geral, vig = ler_fonte(args.fonte)
    contratos, tags = montar_cadastros(geral, vig)
    prog, execu, med = ([], [], []) if args.sem_carga_inicial else montar_carga_inicial(geral, vig)
    metas = [{"Periodo_Fech": args.periodo, "ID_Contrato": "TT-MON", "Indicador": "Tubos trocados",
              "Unidade": "und", "Meta": 1300, "Fonte_Meta": "informado pelo usuário 29/11/2026"}]
    novas = linhas_periodo(args.periodo, prog, execu, tags, [], metas)
    listas_cols = {
        "Periodo_Fech": periodos(), "Frente": ["Tanques e Vasos", "Troca de tubos", "Hidrojato", "SOI"],
        "Area": sorted({g["area"] for g in geral if g["area"]}),
        "Servico": sorted({g["servico"] for g in geral if g["servico"]}),
        "Tipo": sorted({g["tipo"] for g in geral if g["tipo"]}),
        "Tipo_Tag": ["Equipamento", "Bancada"], "Recurso": ["Pessoas", "Equipamentos"], "Sim_Nao": ["S", "N"]}
    n = max(len(v) for v in listas_cols.values())
    listas = [{k: (v[i] if i < len(v) else None) for k, v in listas_cols.items()} for i in range(n)]

    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    aba_texto(wb, "Instruções", INSTRUCOES)
    historico = {"Execucao": execu, "Medicao": med}
    for aba, tabela, cols, cong, _ha, _ht in LANCAMENTO:
        aba_lancamento(wb, aba, tabela, cols, cong, novas[tabela])
    for nome, linhas in (("Contratos", contratos), ("Tags", tags), ("Equipamentos", []),
                         ("Programacao", prog), ("Metas", metas), ("Listas", listas)):
        aba_cadastro(wb, nome, linhas)
    for _a, tabela, cols, _c, haba, htab in LANCAMENTO:
        aba_historico(wb, haba, htab, tabela, cols, historico.get(tabela, []))
    aba_texto(wb, "Gestor", NOTAS_GESTOR, oculta=True)
    nomes_definidos(wb)
    validacoes_cadastro(wb)
    wb.active = 0
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    wb.save(SAIDA)
    print(f"Gerada: {SAIDA}")
    for _a, tabela, _c, _g, _ha, htab in LANCAMENTO:
        print(f"  {tabela}: {len(novas[tabela])} linhas abertas ({args.periodo}) | {htab}: {len(historico.get(tabela, []))}")
    print(f"  Programacao: {len(prog)} | Tags: {len(tags)} | Contratos: {len(contratos)} | Metas: {len(metas)}")


# ---------------------------------------------------------------- abrir um novo fechamento numa planilha em uso
def backup(caminho, assunto):
    pasta = os.path.join(RAIZ, "_backup", f"{dt.date.today():%Y-%m-%d}-{assunto}")
    os.makedirs(pasta, exist_ok=True)
    destino = os.path.join(pasta, f"{dt.datetime.now():%H%M%S}-{os.path.basename(caminho)}")
    shutil.copy2(caminho, destino)
    with open(os.path.join(pasta, "LEIA-ME.txt"), "a", encoding="utf-8") as f:
        f.write(f"{dt.datetime.now():%d/%m/%Y %H:%M} cópia antes de '{assunto}': {os.path.basename(caminho)}\n")
    print(f"Backup: {destino}")


def anexar(ws, tabela_vis, nome_tab, cols, linhas):
    """Acrescenta linhas no fim da tabela (reaproveita a linha vazia inicial). Retorna a última linha."""
    cab, atuais, lc = ler_tabela(ws, nome_tab)
    uteis = [d for d in atuais if not vazia(d, cab)]
    inicio = (uteis[-1]["_linha"] + 1) if uteis else lc + 1
    ult = escrever_linhas(ws, tabela_vis, cols, linhas, inicio)
    ajustar_tabela(ws, nome_tab, max(ult, atuais[-1]["_linha"] if atuais else ult))
    return ult


def abrir_periodo(args):
    per = args.abrir_periodo
    if per not in periodos():
        sys.exit(f"Período inválido: {per} (use AAAA-MM entre 2026-02 e 2029-01)")
    try:
        with open(args.arquivo, "r+b"):
            pass
    except PermissionError:
        sys.exit(f"Arquivo em uso (aberto no Excel?): {args.arquivo}. Feche e rode de novo.")
    backup(args.arquivo, f"coleta-abrir-{per}")
    wb = openpyxl.load_workbook(args.arquivo)
    cad = {n: ler_tabela(wb[n], n)[1] for n in ("Programacao", "Tags", "Equipamentos", "Metas")}
    vis = {t: ler_tabela(wb[a], t) for a, t, *_ in LANCAMENTO}
    hist = {t: ler_tabela(wb[ha], ht) for _a, t, _c, _g, ha, ht in LANCAMENTO}
    execucao = [d for d in hist["Execucao"][1] + vis["Execucao"][1] if not vazia(d, vis["Execucao"][0])]
    novas = linhas_periodo(per, cad["Programacao"], execucao, cad["Tags"], cad["Equipamentos"], cad["Metas"])
    for aba, tabela, cols, _c, haba, htab in LANCAMENTO:
        ws = wb[aba]
        cab, atuais, lc = vis[tabela]
        uteis = [d for d in atuais if not vazia(d, cab)]
        arquivar = [d for d in uteis if str(d.get("Fechamento") or "") < per]
        manter = [d for d in uteis if d not in arquivar]
        existe = any(str(d.get("Fechamento")) == per for d in uteis + hist[tabela][1])
        criar = [] if existe else novas[tabela]
        if arquivar:
            anexar(wb[haba], tabela, htab, cols, arquivar)
        if arquivar or criar:
            ult_ant = atuais[-1]["_linha"] if atuais else lc + 1
            limpar_linhas(ws, lc + 1, ult_ant, len(cols))
            ult = escrever_linhas(ws, tabela, cols, (manter + criar) or [{}], lc + 1)
            ajustar_tabela(ws, tabela, ult)
        print(f"  {tabela}: {len(arquivar)} arquivadas em {htab}; {len(manter)} mantidas; "
              f"{'já existia ' + per if existe else '+' + str(len(criar)) + ' criadas'}")
    if novas["Metas"]:
        ws = wb["Metas"]
        cab, atuais, lc = ler_tabela(ws, "Metas")
        uteis = [d for d in atuais if not vazia(d, cab)]
        r0 = (uteis[-1]["_linha"] + 1) if uteis else lc + 1
        for k, d in enumerate(novas["Metas"]):
            for c, col in enumerate(CAD["Metas"], 1):
                cel = ws.cell(r0 + k, c, d.get(col))
                cel.font, cel.border = Font(name=FONTE_TXT, size=10, color=COR_TXT), BORDA
        ajustar_tabela(ws, "Metas", r0 + len(novas["Metas"]) - 1)
        print(f"  Metas: +{len(novas['Metas'])} (repetidas do último período)")
    wb.save(args.arquivo)
    print(f"Salvo: {args.arquivo}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fonte", default=FONTE)
    ap.add_argument("--periodo", default="2026-11", help="primeiro fechamento a preencher")
    ap.add_argument("--sem-carga-inicial", action="store_true")
    ap.add_argument("--sobrescrever", action="store_true")
    ap.add_argument("--backup-assunto", default="coleta-regerar")
    ap.add_argument("--abrir-periodo", metavar="AAAA-MM")
    ap.add_argument("--arquivo", default=SAIDA)
    args = ap.parse_args()
    abrir_periodo(args) if args.abrir_periodo else gerar(args)


if __name__ == "__main__":
    main()
