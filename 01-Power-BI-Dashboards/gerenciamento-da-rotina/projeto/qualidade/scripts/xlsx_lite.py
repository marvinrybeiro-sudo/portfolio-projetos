"""Leitor mínimo de .xlsx só com a biblioteca padrão (zipfile + xml). Sem openpyxl.

Uso:
    python -I qualidade/scripts/xlsx_lite.py arquivo.xlsx          # lista abas, cabeçalho e nº de linhas
    python -I qualidade/scripts/xlsx_lite.py arquivo.xlsx "Aba"    # mostra as 5 primeiras linhas da aba

Como módulo:
    from xlsx_lite import ler_xlsx
    abas = ler_xlsx("arquivo.xlsx")          # {"Aba": [[valor, ...], ...]}  (linhas completas, 1ª linha = índice 0)
Valores: str, float (números e datas em número de série), bool ou None (célula vazia).

Escrita (06/12/2026):
    from xlsx_lite import escrever_xlsx
    escrever_xlsx("saida.xlsx", {"Aba": [["Cabeçalho", ...], [valor, ...]]}, larguras={"Aba": [20, 12]})
Aceita str, int, float, bool, datetime.date (gravada como data dd/mm/aaaa) e None. 1ª linha em negrito,
congelada e com autofiltro. Texto vai como inlineStr (sem sharedStrings).
"""
import datetime as _dt
import re
import sys
import zipfile
from xml.sax.saxutils import escape as _esc
import xml.etree.ElementTree as ET

NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
}


def _coluna_indice(ref):
    letras = re.match(r"[A-Z]+", ref).group(0)
    n = 0
    for c in letras:
        n = n * 26 + (ord(c) - 64)
    return n - 1


def _texto_si(si):
    return "".join(t.text or "" for t in si.iter("{%s}t" % NS["m"]))


def ler_xlsx(caminho, so_abas=None):
    """so_abas: lista opcional de abas a ler (economiza memória). Devolve {nome_da_aba: [linhas]} com todas as abas visíveis ou ocultas."""
    with zipfile.ZipFile(caminho) as z:
        compartilhadas = []
        if "xl/sharedStrings.xml" in z.namelist():
            raiz = ET.fromstring(z.read("xl/sharedStrings.xml"))
            compartilhadas = [_texto_si(si) for si in raiz.findall("m:si", NS)]
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        alvo = {r.get("Id"): r.get("Target") for r in rels.findall("pr:Relationship", NS)}
        abas = {}
        for s in wb.find("m:sheets", NS).findall("m:sheet", NS):
            if so_abas is not None and s.get("name") not in so_abas:
                abas[s.get("name")] = None
                continue
            rid = s.get("{%s}id" % NS["r"])
            destino = alvo[rid].lstrip("/")
            if not destino.startswith("xl/"):
                destino = "xl/" + destino
            with z.open(destino) as fluxo:
                abas[s.get("name")] = _ler_aba(fluxo, compartilhadas)
        return abas


def _ler_aba(fluxo, compartilhadas):
    """Lê a aba em streaming (iterparse). Aceita <row>/<c> sem atributo r (exports de sistemas)."""
    linhas = {}
    maior_col = 0
    r_atual = 0
    tag_row, tag_c = "{%s}row" % NS["m"], "{%s}c" % NS["m"]
    for _ev, el in ET.iterparse(fluxo, events=("end",)):
        if el.tag != tag_row:
            continue
        r_atual = int(el.get("r")) if el.get("r") else r_atual + 1
        celulas = {}
        col = -1
        for c in el.findall("m:c", NS):
            col = _coluna_indice(c.get("r")) if c.get("r") else col + 1
            maior_col = max(maior_col, col + 1)
            tipo = c.get("t")
            v = c.find("m:v", NS)
            if tipo == "inlineStr":
                valor = _texto_si(c.find("m:is", NS)) if c.find("m:is", NS) is not None else None
            elif v is None or v.text is None:
                valor = None
            elif tipo == "s":
                valor = compartilhadas[int(v.text)]
            elif tipo in ("str", "e"):
                valor = v.text
            elif tipo == "b":
                valor = v.text == "1"
            else:
                valor = float(v.text)
            celulas[col] = valor
        if any(x is not None for x in celulas.values()):
            linhas[r_atual] = celulas
        el.clear()
    if not linhas:
        return []
    saida = []
    for r in range(1, max(linhas) + 1):
        cel = linhas.get(r, {})
        saida.append([cel.get(i) for i in range(maior_col)])
    return saida


# ----------------------------------------------------------------------------- escrita mínima
def _ref(col, lin):
    letras = ""
    col += 1
    while col:
        col, r = divmod(col - 1, 26)
        letras = chr(65 + r) + letras
    return f"{letras}{lin}"


def _celula(valor, col, lin, negrito=False):
    ref = _ref(col, lin)
    if valor is None or valor == "":
        return ""
    if isinstance(valor, bool):
        return f'<c r="{ref}" t="b"><v>{int(valor)}</v></c>'
    if isinstance(valor, _dt.datetime):
        valor = valor.date()
    if isinstance(valor, _dt.date):
        serie = (valor - _dt.date(1899, 12, 30)).days
        return f'<c r="{ref}" s="1"><v>{serie}</v></c>'
    if isinstance(valor, (int, float)):
        return f'<c r="{ref}"{" s=\"2\"" if negrito else ""}><v>{valor}</v></c>'
    txt = _esc(str(valor))
    esp = ' xml:space="preserve"' if txt != txt.strip() else ""
    return f'<c r="{ref}" t="inlineStr"{" s=\"2\"" if negrito else ""}><is><t{esp}>{txt}</t></is></c>'


def escrever_xlsx(caminho, abas, larguras=None):
    """abas: {nome: [linhas]} (1ª linha = cabeçalho). Grava um .xlsx válido só com a biblioteca padrão."""
    larguras = larguras or {}
    nomes = list(abas)
    folhas = []
    for nome in nomes:
        linhas = abas[nome]
        ncol = max((len(l) for l in linhas), default=1)
        cols = ""
        if nome in larguras:
            cols = "<cols>" + "".join(f'<col min="{i+1}" max="{i+1}" width="{w}" customWidth="1"/>' for i, w in enumerate(larguras[nome])) + "</cols>"
        corpo = []
        for i, l in enumerate(linhas, start=1):
            cel = "".join(_celula(v, j, i, negrito=(i == 1)) for j, v in enumerate(l))
            corpo.append(f'<row r="{i}">{cel}</row>')
        ultimo = _ref(ncol - 1, max(len(linhas), 1))
        folhas.append(
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
            f'{cols}<sheetData>{"".join(corpo)}</sheetData><autoFilter ref="A1:{ultimo}"/></worksheet>')
    tipos = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
             '<Default Extension="xml" ContentType="application/xml"/>'
             '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
             '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
             + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(1, len(nomes) + 1))
             + "</Types>")
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            '</Relationships>')
    wb = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
          + "".join(f'<sheet name="{_esc(n)}" sheetId="{i}" r:id="rId{i}"/>' for i, n in enumerate(nomes, start=1))
          + "</sheets><definedNames>"
          + "".join(f'<definedName name="_xlnm._FilterDatabase" localSheetId="{i}" hidden="1">\'{_esc(n)}\'!$A$1:${_ref(max((len(l) for l in abas[n]), default=1) - 1, 1)[:-1]}${max(len(abas[n]), 1)}</definedName>' for i, n in enumerate(nomes))
          + "</definedNames></workbook>")
    wbrels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
              + "".join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1, len(nomes) + 1))
              + f'<Relationship Id="rId{len(nomes) + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
              + "</Relationships>")
    estilos = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
               '<numFmts count="1"><numFmt numFmtId="164" formatCode="dd/mm/yyyy"/></numFmts>'
               '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
               '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
               '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
               '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
               '<cellXfs count="3"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
               '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
               '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs>'
               '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
               '</styleSheet>')
    with zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", tipos)
        z.writestr("_rels/.rels", rels)
        z.writestr("xl/workbook.xml", wb)
        z.writestr("xl/_rels/workbook.xml.rels", wbrels)
        z.writestr("xl/styles.xml", estilos)
        for i, f in enumerate(folhas, start=1):
            z.writestr(f"xl/worksheets/sheet{i}.xml", f)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    dados = ler_xlsx(sys.argv[1])
    if len(sys.argv) >= 3:
        for linha in dados[sys.argv[2]][:5]:
            print(linha)
    else:
        for nome, linhas in dados.items():
            cab = next((l for l in linhas if any(x not in (None, "") for x in l)), [])
            print(f"{nome!r}: {len(linhas)} linhas; cabeçalho: {[x for x in cab if x not in (None, '')]}")
