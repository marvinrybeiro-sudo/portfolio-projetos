"""Leitor de TABELAS NOMEADAS do Excel (.xlsx) só com a biblioteca padrão (zipfile + xml). Sem openpyxl.

O Power BI lê a planilha de coleta pelo nome da tabela (Excel.Workbook, Kind = "Table"); este leitor faz o mesmo.
Células com fórmula sem valor em cache (arquivo gravado pelo openpyxl) chegam como None, igual ao Power Query.

Uso:
    python -I qualidade/scripts/xlsx_tabelas.py arquivo.xlsx          # lista tabelas, aba, colunas e nº de linhas
    python -I qualidade/scripts/xlsx_tabelas.py arquivo.xlsx Tabela   # mostra as 5 primeiras linhas

Como módulo:
    from xlsx_tabelas import ler_tabelas
    t = ler_tabelas("arquivo.xlsx")   # {"Tabela": {"aba": str, "oculta": bool, "colunas": [...], "linhas": [dict]}}
Valores: str, float (números e datas em número de série), bool ou None.
"""
import posixpath
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def _ref(ref):
    m = re.match(r"([A-Z]+)(\d+)", ref)
    n = 0
    for c in m.group(1):
        n = n * 26 + ord(c) - 64
    return n - 1, int(m.group(2))


def _caminho(base, alvo):
    if alvo.startswith("/"):
        return alvo.lstrip("/")
    return posixpath.normpath(posixpath.join(posixpath.dirname(base), alvo))


def ler_tabelas(caminho):
    out = {}
    with zipfile.ZipFile(caminho) as z:
        nomes = set(z.namelist())
        ss = []
        if "xl/sharedStrings.xml" in nomes:
            ss = ["".join(t.text or "" for t in si.iter("{%s}t" % M))
                  for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        for s in wb.iter("{%s}sheet" % M):
            aba = _caminho("xl/workbook.xml", rels[s.get("{%s}id" % R)])
            relp = posixpath.join(posixpath.dirname(aba), "_rels", posixpath.basename(aba) + ".rels")
            if relp not in nomes:
                continue
            tabs = [r for r in ET.fromstring(z.read(relp)) if r.get("Type", "").endswith("/table")]
            if not tabs:
                continue
            cel = {}
            for c in ET.fromstring(z.read(aba)).iter("{%s}c" % M):
                t, v = c.get("t"), c.find("{%s}v" % M)
                if t == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter("{%s}t" % M))
                elif v is None or v.text is None:
                    val = None
                elif t == "s":
                    val = ss[int(v.text)]
                elif t in ("str", "e"):
                    val = v.text
                elif t == "b":
                    val = v.text == "1"
                else:
                    val = float(v.text)
                cel[_ref(c.get("r"))] = val
            for r in tabs:
                tx = ET.fromstring(z.read(_caminho(aba, r.get("Target"))))
                a, b = tx.get("ref").split(":")
                (c0, r0), (c1, r1) = _ref(a), _ref(b)
                cols = [col.get("name") for col in tx.iter("{%s}tableColumn" % M)]
                linhas = [dict(zip(cols, (cel.get((c, rr)) for c in range(c0, c1 + 1))))
                          for rr in range(r0 + 1, r1 + 1)]
                out[tx.get("displayName")] = {"aba": s.get("name"), "oculta": s.get("state") == "hidden",
                                              "colunas": cols, "linhas": linhas}
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    t = ler_tabelas(sys.argv[1])
    if len(sys.argv) >= 3:
        for l in t[sys.argv[2]]["linhas"][:5]:
            print(l)
    else:
        for n, d in t.items():
            print(f"{n} (aba {d['aba']}{', oculta' if d['oculta'] else ''}): {len(d['linhas'])} linhas; {d['colunas']}")
