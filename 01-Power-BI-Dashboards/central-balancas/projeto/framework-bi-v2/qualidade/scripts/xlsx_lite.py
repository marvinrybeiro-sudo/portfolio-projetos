"""Leitor mínimo de .xlsx só com a biblioteca padrão (zipfile + xml). Sem openpyxl.

Uso:
    python -I qualidade/scripts/xlsx_lite.py arquivo.xlsx          # lista abas, cabeçalho e nº de linhas
    python -I qualidade/scripts/xlsx_lite.py arquivo.xlsx "Aba"    # mostra as 5 primeiras linhas da aba

Como módulo:
    from xlsx_lite import ler_xlsx
    abas = ler_xlsx("arquivo.xlsx")          # {"Aba": [[valor, ...], ...]}  (linhas completas, 1ª linha = índice 0)
Valores: str, float (números e datas em número de série), bool ou None (célula vazia).
"""
import re
import sys
import zipfile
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


def ler_xlsx(caminho):
    """Devolve {nome_da_aba: [linhas]} com todas as abas visíveis ou ocultas."""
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
            rid = s.get("{%s}id" % NS["r"])
            destino = alvo[rid].lstrip("/")
            if not destino.startswith("xl/"):
                destino = "xl/" + destino
            abas[s.get("name")] = _ler_aba(z.read(destino), compartilhadas)
        return abas


def _ler_aba(xml_bytes, compartilhadas):
    raiz = ET.fromstring(xml_bytes)
    linhas = {}
    maior_col = 0
    for row in raiz.iter("{%s}row" % NS["m"]):
        r = int(row.get("r"))
        celulas = {}
        for c in row.findall("m:c", NS):
            col = _coluna_indice(c.get("r"))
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
        linhas[r] = celulas
    if not linhas:
        return []
    saida = []
    for r in range(1, max(linhas) + 1):
        cel = linhas.get(r, {})
        saida.append([cel.get(i) for i in range(maior_col)])
    return saida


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
