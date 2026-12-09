"""Gera dados.js do protótipo da Simulação a partir da cópia local da planilha de controle.

Uso (na raiz do projeto):  python -I prototipos/simulacao/gera_dados.py [caminho.xlsx]
Rodar de novo sempre que salvar uma nova cópia local de CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx.
Só a biblioteca padrão (lê o xlsx com zipfile/xml). Mesmas regras do modelo do Power BI:
- atividades da aba ATIVIDADES (só balanças por enquanto);
- balança = Asset Number igual ao de exatamente uma linha da aba BALANÇAS - GERAL;
- Área/Diretoria do MODELO: área da balança (normalizada como no Power Query) → aba ÁREAS E DIRETORIAS;
- a coluna Diretoria da aba ATIVIDADES fica só para conferência (aviso de divergência).
"""
import datetime as dt
import json
import pathlib
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

AQUI = pathlib.Path(__file__).resolve().parent
PLANILHA = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI.parent.parent / "CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx"
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
BASE_EXCEL = dt.date(1899, 12, 30)


def ler_xlsx(caminho):
    z = zipfile.ZipFile(caminho)
    textos = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(M + "si"):
            textos.append("".join(t.text or "" for t in si.iter(M + "t")))
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    abas = {}
    for aba in ET.fromstring(z.read("xl/workbook.xml")).find(M + "sheets"):
        alvo = rels[aba.get(R + "id")].lstrip("/")
        alvo = alvo if alvo.startswith("xl/") else "xl/" + alvo
        linhas = []
        for linha in ET.fromstring(z.read(alvo)).find(M + "sheetData").findall(M + "row"):
            celulas = {}
            for c in linha.findall(M + "c"):
                v = c.find(M + "v")
                if v is None:
                    inline = c.find(M + "is")
                    if inline is None:
                        continue
                    valor = "".join(x.text or "" for x in inline.iter(M + "t"))
                else:
                    valor = textos[int(v.text)] if c.get("t") == "s" else v.text
                col = 0
                for letra in re.match(r"[A-Z]+", c.get("r")).group():
                    col = col * 26 + ord(letra) - 64
                celulas[col - 1] = valor
            if celulas:
                linhas.append([celulas.get(i) for i in range(max(celulas) + 1)])
        abas[aba.get("name").strip()] = linhas
    return abas


def tabela(abas, nome):
    linhas = abas[nome]
    cab = [str(c).strip() if c is not None else "" for c in linhas[0]]
    return [dict(zip(cab, l + [None] * (len(cab) - len(l)))) for l in linhas[1:]]


def normaliza_area(valor):
    # igual ao Normaliza do Power Query (Fato_Balanca_Calibracao)
    texto = str(valor).strip().upper()
    sem = "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")
    return {"ELETRODO": "ELETRODOS", "CALCINACAO": "CALCINAÇÃO", "DIGESTAO": "DIGESTÃO", "REDUCAO": "REDUÇÃO"}.get(sem, sem)


def data_excel(valor):
    if valor in (None, "", "-"):
        return None
    try:
        return (BASE_EXCEL + dt.timedelta(days=int(float(valor)))).isoformat()
    except ValueError:
        return None


def numero(valor):
    if valor in (None, ""):
        return None
    try:
        return float(str(valor).replace(",", "."))
    except ValueError:
        return None


def main():
    abas = ler_xlsx(PLANILHA)
    aba_areas = "ÁREAS E DIRETORIAS" if "ÁREAS E DIRETORIAS" in abas else "Dim_Area_Diretoria"
    areas = {normaliza_area(r["Area"]): str(r["Diretoria"]).strip()
             for r in tabela(abas, aba_areas) if r.get("Area")}
    def manutenivel(b):   # coluna Manutenível: 0 = fora do BI; vazio com TAG = 1
        v = b.get("Manutenível")
        try:
            return v in (None, "") or float(str(v).replace(",", ".")) != 0
        except ValueError:
            return True
    balancas, fora = {}, set()
    for b in tabela(abas, "BALANÇAS - GERAL"):
        if b.get("TAG") and str(b["TAG"]).strip() and b.get("Asset Number"):
            if manutenivel(b):
                balancas.setdefault(str(b["Asset Number"]).strip(), []).append(b)
            else:
                fora.add(str(b["Asset Number"]).strip())
    atividades = []
    for r in tabela(abas, "ATIVIDADES"):
        asset = str(r.get("Asset Number") or "").strip()
        if not asset or asset in fora:   # atividade de ativo fora do BI não entra
            continue
        achadas = balancas.get(asset, [])
        b = achadas[0] if len(achadas) == 1 else None
        area = normaliza_area(b["ÁREA"]) if b else None
        pessoas, duracao, hh = numero(r.get("Pessoas")), numero(r.get("Duração")), numero(r.get("HH"))
        if hh is None and pessoas is not None and duracao is not None:
            hh = pessoas * duracao
        atividades.append({
            "asset": asset,
            "tag": str(b["TAG"]).strip() if b else asset,
            "area": area,
            "diretoria": areas.get(area) if area else None,
            "diretoriaAba": str(r["Diretoria"]).strip().upper() if r.get("Diretoria") else None,
            "periodo": int(numero(r.get("Period.")) or 0),
            "recurso": str(r.get("Recurso") or "").strip(),
            "pessoas": int(pessoas) if pessoas is not None else None,
            "duracao": duracao,
            "hh": hh,
            "ultimo": data_excel(r.get("Data Último Serviço")),
            "proximo": data_excel(r.get("Próx. Serviço")),
        })
    modificado = dt.datetime.fromtimestamp(PLANILHA.stat().st_mtime).strftime("%d/%m/%Y %H:%M")
    dados = {
        "arquivo": PLANILHA.name,
        "modificado": modificado,
        "geradoEm": dt.datetime.now().strftime("%d/%m/%Y %H:%M"),
        "referencia": "2026-10-21",
        "areas": [{"area": a, "diretoria": d} for a, d in sorted(areas.items())],
        "atividades": atividades,
    }
    saida = AQUI / "dados.js"
    saida.write_text("// Gerado por gera_dados.py — não editar à mão.\nwindow.DADOS = "
                     + json.dumps(dados, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    divergentes = [a["asset"] for a in atividades if a["diretoria"] and a["diretoria"] != a["diretoriaAba"]]
    print(f"{saida}: {len(atividades)} atividades (planilha de {modificado}); "
          f"Diretoria divergente: {len(divergentes)} {divergentes}")


if __name__ == "__main__":
    main()
