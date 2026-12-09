"""Gera o modelo-planilha-contratada.xlsx só com a biblioteca padrão (zipfile + XML).

Uso: python -I gerar_modelo_contratada.py <planilha_real.xlsx> <ferramentas/> <saida.xlsx>
Da planilha real lê só a tabela tb_areaatual (aba AREAS): diretorias e áreas. Nenhum e-mail ou nome de pessoa.
"""
import datetime as dt
import re
import sys
import zipfile
from xml.sax.saxutils import escape

sys.path.insert(0, sys.argv[2])
from xlsx_lite import ler_xlsx  # noqa: E402

REAL, SAIDA = sys.argv[1], sys.argv[3]
VERSAO = "Layout v1.0 — 09/11/2026"

# ---------- listas ----------
areas_tab = ler_xlsx(REAL)["AREAS"]
PARES = [(str(l[0]).strip(), str(l[1]).strip()) for l in areas_tab[1:] if len(l) > 1 and l[1] not in (None, "")]
DIRETORIAS = sorted({d for d, _ in PARES})
CLASSIF = ["FIXO", "HH", "HR NORMAL", "HR EXTRA", "PER.NOTURNO EX", "RECOBRANÇA"]
STATUS = ["Montado", "Desmontado"]

# ---------- colunas do layout (ordem) ----------
# (nome, largura, estilo) estilo: t=texto, d=data, n=número
COLUNAS = [
    ("FECHAMENTO", 13, "d"), ("N° OS", 14, "t"), ("TAG", 16, "t"), ("TIPO DE ANDAIME", 18, "t"),
    ("CLASSIFICAÇÃO", 17, "t"), ("DATA DE MONTAGEM", 18, "d"), ("SOLICITANTE", 24, "t"), ("STATUS", 13, "t"),
    ("DIRETORIA", 13, "t"), ("AREA", 30, "t"), ("DESCRIÇÃO", 44, "t"), ("METRAGEM (ml)", 15, "n"),
    ("PREÇO (R$/ml)", 15, "n"), ("VALOR (R$)", 14, "n"), ("OBSERVAÇÕES", 30, "t"), ("ID ANDAIME", 16, "t"),
    ("DATA DESMONTAGEM REAL", 22, "d"),
]
LETRA = {c[0]: chr(65 + i) for i, c in enumerate(COLUNAS)}


def serial(d):
    return (d - dt.date(1899, 12, 30)).days


D = dt.date
EXEMPLOS = [
    [serial(D(2026, 10, 1)), "000001.EX", "EQ-845-EX-47", "TORRE", "HR NORMAL", serial(D(2026, 9, 15)), "SOLICITANTE EXEMPLO A",
     "Montado", "REFINARIA", "OFICINA CENTRAL", "EXEMPLO: ANDAIME PARA INSPEÇÃO DE TUBULAÇÃO", 40.5, 10.0, 405.0, "", "CTC-2026-00001", None],
    [serial(D(2026, 10, 1)), "000002.EX", "EQ-879-EX-23", "BANCADA", "RECOBRANÇA", serial(D(2026, 3, 2)), "SOLICITANTE EXEMPLO B",
     "Montado", "PAE", "ALMOXARIFADO", "EXEMPLO: ANDAIME DE APOIO À MANUTENÇÃO DE COBERTURA", 12.25, 5.0, 61.25, "Exemplo de observação", "CTC-2026-00002", None],
    [serial(D(2026, 10, 1)), "000003.EX", "EQ-685-EX-68", "GUARDA CORPO", "HR EXTRA", serial(D(2025, 12, 10)), "SOLICITANTE EXEMPLO C",
     "Desmontado", "REDUÇÃO", "ELETRODOS", "EXEMPLO: PROTEÇÃO PROVISÓRIA DE PLATAFORMA", 8.0, 20.0, 160.0, "", "CTC-2025-00137", serial(D(2026, 10, 20))],
]
assert all(len(e) == len(COLUNAS) for e in EXEMPLOS)
assert all(e[9] in {a for _, a in PARES} and (e[8], e[9]) in set(PARES) for e in EXEMPLOS), "exemplo fora da tb_areaatual"

# ---------- strings compartilhadas ----------
SST, SST_IDX = [], {}


def si(texto):
    if texto not in SST_IDX:
        SST_IDX[texto] = len(SST)
        SST.append(texto)
    return SST_IDX[texto]


# estilos (cellXfs): 0 padrão, 1 data, 2 número 0,00, 3 texto (@), 4 cabeçalho negrito, 5 título, 6 texto com quebra
ESTILO = {"d": 1, "n": 2, "t": 3}


def cel(ref, valor, estilo=0):
    if valor is None or valor == "":
        return f'<c r="{ref}" s="{estilo}"/>' if estilo else ""
    if isinstance(valor, str):
        return f'<c r="{ref}" s="{estilo}" t="s"><v>{si(valor)}</v></c>'
    return f'<c r="{ref}" s="{estilo}"><v>{valor}</v></c>'


def linha(r, celulas, altura=None):
    ht = f' ht="{altura}" customHeight="1"' if altura else ""
    return f'<row r="{r}"{ht}>' + "".join(celulas) + "</row>"


def col_letra(i):
    s = ""
    i += 1
    while i:
        i, rem = divmod(i - 1, 26)
        s = chr(65 + rem) + s
    return s


# ---------- aba DADOS ----------
n_cols = len(COLUNAS)
ult = col_letra(n_cols - 1)
ult_linha = 1 + len(EXEMPLOS)
rows = [linha(1, [cel(f"{col_letra(i)}1", c[0], 4) for i, c in enumerate(COLUNAS)])]
for r, ex in enumerate(EXEMPLOS, 2):
    rows.append(linha(r, [cel(f"{col_letra(i)}{r}", v, ESTILO[COLUNAS[i][2]]) for i, v in enumerate(ex)]))
cols_xml = "".join(f'<col min="{i + 1}" max="{i + 1}" width="{c[1]}" customWidth="1" style="{ESTILO[c[2]]}"/>' for i, c in enumerate(COLUNAS))

MAXL = 5000


def dv(tipo, col, formula1, titulo, msg, formula2=None, operador=None, permitir_vazio=True):
    ref = f"{LETRA[col]}2:{LETRA[col]}{MAXL}"
    op = f' operator="{operador}"' if operador else ""
    f2 = f"<formula2>{escape(formula2)}</formula2>" if formula2 is not None else ""
    vazio = ' allowBlank="1"' if permitir_vazio else ""
    return (f'<dataValidation type="{tipo}"{op}{vazio} showInputMessage="1" showErrorMessage="1" errorStyle="stop" '
            f'errorTitle="{escape(titulo, {chr(34): "&quot;"})}" error="{escape(msg, {chr(34): "&quot;"})}" '
            f'promptTitle="{escape(titulo, {chr(34): "&quot;"})}" prompt="{escape(msg, {chr(34): "&quot;"})}" sqref="{ref}">'
            f"<formula1>{escape(formula1)}</formula1>{f2}</dataValidation>")


A_FECH = LETRA["FECHAMENTO"]
validacoes = [
    dv("custom", "FECHAMENTO", f"AND(ISNUMBER({A_FECH}2),DAY({A_FECH}2)=1)", "FECHAMENTO", "Data real no dia 1 do mês de referência (dd/mm/aaaa). Ex.: 01/10/2026."),
    dv("date", "DATA DE MONTAGEM", str(serial(D(2010, 1, 1))), "DATA DE MONTAGEM", "Data real (dd/mm/aaaa), entre 01/01/2010 e 31/12/2099.", str(serial(D(2099, 12, 31))), "between"),
    dv("date", "DATA DESMONTAGEM REAL", str(serial(D(2010, 1, 1))), "DATA DESMONTAGEM REAL", "Só quando o STATUS for Desmontado. Data real (dd/mm/aaaa).", str(serial(D(2099, 12, 31))), "between"),
    dv("list", "CLASSIFICAÇÃO", "lst_classificacao", "CLASSIFICAÇÃO", "Escolha uma opção da lista (aba LISTAS)."),
    dv("list", "STATUS", "lst_status", "STATUS", "Escolha Montado ou Desmontado."),
    dv("list", "DIRETORIA", "lst_diretoria", "DIRETORIA", "Escolha uma diretoria da lista (aba LISTAS)."),
    dv("list", "AREA", "lst_area", "AREA", "Escolha uma área da lista (aba LISTAS). A área deve ser da diretoria informada."),
    dv("decimal", "METRAGEM (ml)", "0", "METRAGEM (ml)", "Número maior que zero, sem unidade. Use vírgula para decimais.", None, "greaterThan"),
    dv("decimal", "PREÇO (R$/ml)", "0", "PREÇO (R$/ml)", "Número maior que zero, sem R$.", None, "greaterThan"),
    dv("decimal", "VALOR (R$)", "0", "VALOR (R$)", "Número maior que zero, sem R$. Deve ser METRAGEM x PREÇO.", None, "greaterThan"),
]
sheet_dados = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
    f'<dimension ref="A1:{ult}{ult_linha}"/>'
    '<sheetViews><sheetView tabSelected="1" workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
    '<selection pane="bottomLeft" activeCell="A2" sqref="A2"/></sheetView></sheetViews>'
    '<sheetFormatPr defaultRowHeight="15"/>'
    f"<cols>{cols_xml}</cols>"
    f'<sheetData>{"".join(rows)}</sheetData>'
    f'<dataValidations count="{len(validacoes)}">{"".join(validacoes)}</dataValidations>'
    '<pageMargins left="0.7" right="0.7" top="0.75" bottom="0.75" header="0.3" footer="0.3"/>'
    '<tableParts count="1"><tablePart r:id="rId1"/></tableParts>'
    "</worksheet>"
)
tabela = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    f'<table xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" id="1" name="CONTRATADA_DADOS" displayName="CONTRATADA_DADOS" ref="A1:{ult}{ult_linha}" totalsRowShown="0">'
    f'<autoFilter ref="A1:{ult}{ult_linha}"/>'
    f'<tableColumns count="{n_cols}">' + "".join(f'<tableColumn id="{i + 1}" name="{escape(c[0])}"/>' for i, c in enumerate(COLUNAS)) + "</tableColumns>"
    '<tableStyleInfo name="TableStyleMedium2" showFirstColumn="0" showLastColumn="0" showRowStripes="1" showColumnStripes="0"/>'
    "</table>"
)

# ---------- aba LISTAS ----------
cab_listas = ["CLASSIFICAÇÃO", "STATUS", "DIRETORIA", "AREA", "DIRETORIA DA AREA"]
colunas_listas = [CLASSIF, STATUS, DIRETORIAS, [a for _, a in PARES], [d for d, _ in PARES]]
n_l = max(len(c) for c in colunas_listas)
rows_l = [linha(1, [cel(f"{col_letra(i)}1", c, 4) for i, c in enumerate(cab_listas)])]
for k in range(n_l):
    rows_l.append(linha(k + 2, [cel(f"{col_letra(i)}{k + 2}", lst[k] if k < len(lst) else None) for i, lst in enumerate(colunas_listas)]))
sheet_listas = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    f'<dimension ref="A1:E{n_l + 1}"/>'
    '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
    '<sheetFormatPr defaultRowHeight="15"/>'
    '<cols><col min="1" max="1" width="18" customWidth="1"/><col min="2" max="2" width="13" customWidth="1"/>'
    '<col min="3" max="3" width="13" customWidth="1"/><col min="4" max="4" width="40" customWidth="1"/><col min="5" max="5" width="20" customWidth="1"/></cols>'
    f'<sheetData>{"".join(rows_l)}</sheetData>'
    '<sheetProtection sheet="1" objects="1" scenarios="1"/>'
    '<pageMargins left="0.7" right="0.7" top="0.75" bottom="0.75" header="0.3" footer="0.3"/>'
    "</worksheet>"
)

# ---------- aba INSTRUÇÕES ----------
INSTR = [
    (5, f"Planilha mensal de andaimes da Contratada-C — {VERSAO}"),
    (0, ""),
    (6, "1. Preencha só a aba DADOS: uma linha por andaime existente no fechamento. Não mude os nomes nem a ordem das colunas."),
    (6, "2. Não use fórmulas. Mande só fatos: datas reais (dd/mm/aaaa) e números sem R$ e sem unidade."),
    (6, "3. FECHAMENTO é sempre o dia 1 do mês de referência (ex.: 01/10/2026). Todas as linhas do arquivo têm o mesmo FECHAMENTO."),
    (6, "4. CLASSIFICAÇÃO, STATUS, DIRETORIA e AREA: escolha da lista. Se a área não existir, peça o cadastro à coordenação antes de enviar."),
    (6, "5. ID ANDAIME: código único da montagem, gerado pela Contratada-C (ex.: CTC-2026-00001). Repita o mesmo ID todo mês enquanto o andaime existir. Nunca reutilize."),
    (6, "6. Desmontou no mês? STATUS = Desmontado e DATA DESMONTAGEM REAL preenchida."),
    (6, "7. Sem células mescladas, sem linhas em branco, sem linha de totais, sem colunas extras."),
    (6, "8. Nome do arquivo: CONTRATADA_ANDAIMES_AAAA-MM.xlsx (mês do FECHAMENTO). Salve na pasta do SharePoint definida pela empresa até o dia 09 do mês seguinte."),
    (6, "9. Apague as 3 linhas de exemplo antes de enviar."),
    (0, ""),
    (6, "Especificação da empresa, em vigor a partir de {data a definir pelo dono}. Arquivo fora do layout é rejeitado inteiro, com o motivo. Linha com problema volta como pendência. Dúvidas: coordenação de contratos."),
]
rows_i = [linha(i + 1, [cel(f"A{i + 1}", t, s)], 30 if s == 6 else None) for i, (s, t) in enumerate(INSTR)]
sheet_instr = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    f'<dimension ref="A1:A{len(INSTR)}"/>'
    '<sheetViews><sheetView showGridLines="0" workbookViewId="0"/></sheetViews>'
    '<sheetFormatPr defaultRowHeight="15"/><cols><col min="1" max="1" width="120" customWidth="1"/></cols>'
    f'<sheetData>{"".join(rows_i)}</sheetData>'
    '<pageMargins left="0.7" right="0.7" top="0.75" bottom="0.75" header="0.3" footer="0.3"/>'
    "</worksheet>"
)

# ---------- workbook, estilos, pacote ----------
nomes = [
    ("lst_classificacao", f"LISTAS!$A$2:$A${len(CLASSIF) + 1}"),
    ("lst_status", f"LISTAS!$B$2:$B${len(STATUS) + 1}"),
    ("lst_diretoria", f"LISTAS!$C$2:$C${len(DIRETORIAS) + 1}"),
    ("lst_area", f"LISTAS!$D$2:$D${len(PARES) + 1}"),
]
workbook = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
    '<bookViews><workbookView activeTab="0"/></bookViews>'
    '<sheets><sheet name="DADOS" sheetId="1" r:id="rId1"/><sheet name="LISTAS" sheetId="2" r:id="rId2"/>'
    '<sheet name="INSTRUÇÕES" sheetId="3" r:id="rId3"/></sheets>'
    "<definedNames>" + "".join(f'<definedName name="{n}">{escape(r)}</definedName>' for n, r in nomes) + "</definedNames>"
    "</workbook>"
)
wb_rels = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>'
    '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet3.xml"/>'
    '<Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
    '<Relationship Id="rId5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>'
    "</Relationships>"
)
sheet1_rels = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/table" Target="../tables/table1.xml"/>'
    "</Relationships>"
)
styles = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    '<numFmts count="1"><numFmt numFmtId="164" formatCode="dd/mm/yyyy"/></numFmts>'
    '<fonts count="3"><font><sz val="11"/><name val="Calibri"/><family val="2"/></font>'
    '<font><b/><sz val="11"/><name val="Calibri"/><family val="2"/></font>'
    '<font><b/><sz val="14"/><name val="Calibri"/><family val="2"/></font></fonts>'
    '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
    '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
    '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
    '<cellXfs count="7">'
    '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
    '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
    '<xf numFmtId="4" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
    '<xf numFmtId="49" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
    '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
    '<xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
    '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf>'
    "</cellXfs>"
    '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
    "</styleSheet>"
)
sst = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    f'<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{len(SST)}" uniqueCount="{len(SST)}">'
    + "".join(f'<si><t xml:space="preserve">{escape(t)}</t></si>' for t in SST) + "</sst>"
)
content_types = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
    + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in (1, 2, 3))
    + '<Override PartName="/xl/tables/table1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.table+xml"/>'
    '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
    '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>'
    '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
    '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
    "</Types>"
)
root_rels = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
    '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
    "</Relationships>"
)
core = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
    'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
    'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
    f"<dc:title>Modelo planilha Contratada-C andaimes ({escape(VERSAO)})</dc:title>"
    '<dcterms:created xsi:type="dcterms:W3CDTF">2026-11-09T00:00:00Z</dcterms:created>'
    "</cp:coreProperties>"
)
app = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Excel</Application></Properties>'
)

# valida XML antes de gravar
import xml.etree.ElementTree as ET  # noqa: E402
partes = {
    "[Content_Types].xml": content_types, "_rels/.rels": root_rels, "docProps/core.xml": core, "docProps/app.xml": app,
    "xl/workbook.xml": workbook, "xl/_rels/workbook.xml.rels": wb_rels, "xl/styles.xml": styles, "xl/sharedStrings.xml": sst,
    "xl/worksheets/sheet1.xml": sheet_dados, "xl/worksheets/_rels/sheet1.xml.rels": sheet1_rels, "xl/worksheets/sheet2.xml": sheet_listas,
    "xl/worksheets/sheet3.xml": sheet_instr, "xl/tables/table1.xml": tabela,
}
for nome, xml in partes.items():
    ET.fromstring(xml.encode("utf-8"))
with zipfile.ZipFile(SAIDA, "w", zipfile.ZIP_DEFLATED) as z:
    for nome, xml in partes.items():
        z.writestr(nome, xml.encode("utf-8"))
print(f"gravado: {SAIDA}; {len(PARES)} áreas, {len(DIRETORIAS)} diretorias, {len(EXEMPLOS)} exemplos, {len(validacoes)} validações")
