"""Gera dados.js do protótipo "rota do peso na Visão Operacional" (opção B: árvore sem nível de rota).

Uso (na raiz do projeto):  python -I prototipos/visao-rotas/gera_dados.py
Só biblioteca padrão. Lê, só como dado:
- CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx (cópia local): BALANÇAS - GERAL, PESOS - GERAL, ÁREAS E DIRETORIAS;
- basesorbit/quasar_atividades_contratada_c_cs_calib.xlsx: atividades CS-CALIB de rota (AR-...): intervalo e Próxima Execução.
Replica as regras do modelo do pbip-dual:
- só Manutenível <> 0; Tag do peso = Asset Number aparado › TAG-MARCAÇÃO › TAG;
- prazo do peso = ValidadeCertificado = ÚLT. CALIBRAÇÃO + 730 dias; prazo da balança = PRÓX. CALIBRAÇÃO;
- vínculo: Parent Asset = Asset Number de exatamente uma balança no BI; sem vínculo: balanças citadas em OBSERVAÇÕES;
- área do peso vinculado = área da balança; demais = área da própria linha (Hierarquia_Ativos);
- rota do peso = PESOS - GERAL[Asset Route] (Fato_Peso_Calibracao[AssetRoute]); a balança nunca tem rota.
"""
import collections
import datetime as dt
import json
import pathlib
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
PLANILHA = RAIZ / "CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx"
QUASAR = RAIZ / "basesorbit" / "quasar_atividades_contratada_c_cs_calib.xlsx"
REFERENCIA = dt.date(2026, 12, 1)          # [Data de Referência] = hoje
VALIDADE_CERTIFICADO = 730                 # DiasValidadeCertificado em Fato_Peso_Calibracao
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


def tabela(linhas):
    cab = [str(c).strip() if c is not None else "" for c in linhas[0]]
    return [dict(zip(cab, l + [None] * (len(cab) - len(l)))) for l in linhas[1:]]


def texto(valor):
    return str(valor).replace(" ", " ").strip() if valor is not None else ""


def normaliza_area(valor):
    t = texto(valor).upper()
    sem = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")
    return {"ELETRODO": "ELETRODOS", "CALCINACAO": "CALCINAÇÃO", "DIGESTAO": "DIGESTÃO", "REDUCAO": "REDUÇÃO"}.get(sem, sem)


def data_excel(valor):
    if valor in (None, "", "-"):
        return None
    try:
        return BASE_EXCEL + dt.timedelta(days=int(float(valor)))
    except ValueError:
        return None


def manutenivel(linha):
    v = texto(linha.get("Manutenível")).upper()
    if v == "":
        return True
    if v in ("NAO", "NÃO", "N", "FALSE", "FALSO"):
        return False
    try:
        return float(v.replace(",", ".")) != 0
    except ValueError:
        return True


def normaliza_codigo(valor):
    return "".join(c for c in texto(valor).upper() if c.isascii() and c.isalnum())


def situacao(dias):
    if dias is None:
        return "Sem data"
    return "Vencida" if dias < 0 else "Até 30 dias" if dias <= 30 else "Em dia"


def br(d):
    return d.strftime("%d/%m/%Y") if d else None


def semana(d):
    if not d:
        return None, None
    ano, sem, _ = d.isocalendar()
    return f"{ano}-S{sem:02d}", ano * 100 + sem


def rotulo_rota(desc):
    """Mesma regra de Dim_Atividade_eAM[RotuloAtividade] (M), mais um caso proposto para 'BALANCAS X E Y'."""
    if not desc:
        return None
    p = desc.strip().split(" ")
    n = len(p)
    if n >= 3 and p[n - 3] == "DO" and p[n - 2] == "PESO":
        return "Peso " + p[n - 1]
    if n >= 3 and p[n - 2] == "BALANCA":
        return "Pesos da balança " + p[n - 1]
    if n >= 4 and p[n - 3] == "BALANCA" and p[n - 2] == "DA":
        return "Pesos da balança " + p[n - 1]
    # Proposto (hoje o modelo cai em Text.Start(Descricao, 40)): "... DAS BALANCAS C13 E C14".
    if n >= 4 and p[n - 4] == "BALANCAS" and p[n - 2] == "E":
        return f"Pesos das balanças {p[n - 3]} e {p[n - 1]}"
    return desc[:40]


def main():
    abas = ler_xlsx(PLANILHA)
    areas = {normaliza_area(r["Area"]): texto(r["Diretoria"]) for r in tabela(abas["ÁREAS E DIRETORIAS"]) if r.get("Area")}

    # ---- rotas no eAM (Quasar, Recurso CS-CALIB, ativo AR-...) ----
    q = tabela(ler_xlsx(QUASAR)["ReportOutput"])
    rotas_eam = {}
    for r in q:
        ativo = texto(r.get("Número do Ativo"))
        if texto(r.get("Recurso")) == "CS-CALIB" and ativo.startswith("AR-"):
            prox = data_excel(r.get("Próxima Execução"))
            desc = texto(r.get("Descrição da Atividade"))
            rotas_eam[ativo] = {
                "intervalo": int(float(r["Intervalo em Dias"])) if r.get("Intervalo em Dias") else None,
                "prox": prox, "rotuloModelo": None, "rotulo": rotulo_rota(desc), "descricao": desc,
            }

    balancas = [b for b in tabela(abas["BALANÇAS - GERAL"]) if texto(b.get("TAG")) and manutenivel(b)]
    contagem = collections.Counter(texto(b.get("Asset Number")) for b in balancas)
    validas = {a for a, n in contagem.items() if a and n == 1}

    linhas, por_asset, codigos = [], {}, []
    for i, b in enumerate(balancas, 1):
        tag, asset = texto(b["TAG"]), texto(b.get("Asset Number"))
        area = normaliza_area(b.get("ÁREA"))
        prox, ult = data_excel(b.get("PRÓX. CALIBRAÇÃO")), data_excel(b.get("ÚLTIMA CALIBRAÇÃO"))
        dias = (prox - REFERENCIA).days if prox else None
        sem, ordem = semana(prox)
        chave = f"B-{i}"
        linha = {"ChaveAtivo": chave, "TipoAtivo": "Balança", "Diretoria": areas.get(area), "Area": area,
                 "ChaveBalanca": chave, "Balanca": tag, "Peso": None, "Compartilhada": None, "CompartilhadaTexto": None,
                 "AssetDescricao": None, "Rota": None, "RotaTexto": None, "RotaServicoTexto": None,
                 "Dias": dias, "Situacao": situacao(dias), "ProximaTexto": br(prox), "UltimaTexto": br(ult),
                 "Semana": sem, "Ordem": ordem}
        linhas.append(linha)
        if asset in validas:
            por_asset[asset] = linha
            parenteses = re.search(r"\(([^)]*)\)", tag)
            for c in {normaliza_codigo(parenteses.group(1) if parenteses else ""), normaliza_codigo(b.get("LOCALIZAÇÃO"))} - {""}:
                codigos.append((c, asset))

    pesos = [p for p in tabela(abas["PESOS - GERAL"]) if texto(p.get("TAG")) and manutenivel(p)]
    vinculo = collections.Counter()
    for i, p in enumerate(pesos, 1):
        pai = texto(p.get("Parent Asset"))
        asset = texto(p.get("Asset Number"))
        marcacao = texto(p.get("MARCAÇÃO"))
        tag = asset or (f"{texto(p['TAG'])}-{marcacao}" if marcacao else texto(p["TAG"]))
        area_peso = normaliza_area(p.get("ÁREA"))
        ult = data_excel(p.get("ÚLT. CALIBRAÇÃO"))
        validade = ult + dt.timedelta(days=VALIDADE_CERTIFICADO) if ult else None
        dias = (validade - REFERENCIA).days if validade else None
        sem, ordem = semana(validade)
        chave_pai = pai if pai in validas and "/" not in pai else None
        citadas = []
        if not chave_pai and p.get("OBSERVAÇÕES") is not None:
            partes = {normaliza_codigo(x) for x in re.split(r"[/,;]", texto(p["OBSERVAÇÕES"]).upper().replace(" E ", "/"))}
            citadas = sorted({a for c, a in codigos if c in partes})
        vinculo["Vinculado" if chave_pai else "Indicado nas observações" if citadas else "Não vinculado"] += 1
        if chave_pai:
            b = por_asset[chave_pai]
            area, chave_b, nome_b = b["Area"], b["ChaveAtivo"], b["Balanca"]
        else:
            area, chave_b, nome_b = area_peso, f"SV-{area_peso}", "Sem vínculo"
        comp = [por_asset[a] for a in citadas]
        rota = texto(p.get("Asset Route")) or None
        if rota and rota.upper() in ("SEM ROTA", "NA", "N/A", "-"):
            rota = None
        eam = rotas_eam.get(rota) if rota else None
        servico = None
        if eam:
            servico = (f"{br(eam['prox'])}" if eam["prox"] else "sem data") + \
                      (f" · a cada {eam['intervalo']} dias" if eam["intervalo"] else "")
        linhas.append({
            "ChaveAtivo": f"P-{i}", "TipoAtivo": "Peso", "Diretoria": areas.get(area), "Area": area,
            "ChaveBalanca": chave_b, "Balanca": nome_b, "Peso": tag,
            "Compartilhada": "|" + "|".join(b["ChaveAtivo"] for b in comp) + "|" if comp else None,
            "CompartilhadaTexto": " e ".join(sorted(b["Balanca"] for b in comp)) if comp else None,
            "AssetDescricao": texto(p.get("Asset Desc")) or None,
            "Rota": rota,
            "RotaTexto": (eam["rotulo"] if eam else texto(p.get("Asset Route Desc")) or None) if rota else None,
            "RotaServicoTexto": servico,
            "Dias": dias, "Situacao": situacao(dias), "ProximaTexto": br(validade), "UltimaTexto": br(ult),
            "Semana": sem, "Ordem": ordem,
        })

    ls_b = [l for l in linhas if l["TipoAtivo"] == "Balança"]
    ls_p = [l for l in linhas if l["TipoAtivo"] == "Peso"]
    sit = lambda ls: {s: sum(1 for l in ls if l["Situacao"] == s) for s in ("Vencida", "Até 30 dias", "Em dia", "Sem data")}
    pesos_por_rota = collections.Counter(l["Rota"] for l in ls_p if l["Rota"])
    conferencia = {
        "balancas": len(ls_b), "pesos": len(ls_p), "situacaoBalancas": sit(ls_b), "situacaoPesos": sit(ls_p),
        "vinculo": dict(vinculo),
        "pesosComRota": sum(1 for l in ls_p if l["Rota"]), "pesosSemRota": sum(1 for l in ls_p if not l["Rota"]),
        "rotas": len(pesos_por_rota), "rotasNoEam": len(rotas_eam),
        "rotasSemPesoAtivo": sorted(set(rotas_eam) - set(pesos_por_rota)),
        "rotasForaDoEam": sorted(set(pesos_por_rota) - set(rotas_eam)),
        "rotasUmPeso": sum(1 for n in pesos_por_rota.values() if n == 1),
        "maiorRota": pesos_por_rota.most_common(1)[0] if pesos_por_rota else None,
        "intervalos": dict(collections.Counter(v["intervalo"] for k, v in rotas_eam.items() if k in pesos_por_rota)),
        "rotulosCortados": sorted(v["descricao"] for v in rotas_eam.values() if v["rotulo"] == v["descricao"][:40]),
        "maiorTextoLinha": max((len(f"{l['Area']} • da {l['Balanca'] if l['Balanca'] != 'Sem vínculo' else 'x'} • rota {l['Rota']}")
                               for l in ls_p if l["Rota"]), default=0),
    }
    dados = {
        "arquivo": PLANILHA.name,
        "modificado": dt.datetime.fromtimestamp(PLANILHA.stat().st_mtime).strftime("%d/%m/%Y %H:%M"),
        "quasar": QUASAR.name,
        "quasarModificado": dt.datetime.fromtimestamp(QUASAR.stat().st_mtime).strftime("%d/%m/%Y %H:%M"),
        "referencia": REFERENCIA.isoformat(),
        "linhas": linhas,
        "conferencia": conferencia,
    }
    saida = AQUI / "dados.js"
    saida.write_text("// Gerado por gera_dados.py — não editar à mão.\nwindow.DADOS = "
                     + json.dumps(dados, ensure_ascii=False) + ";\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(saida)
    print(json.dumps(conferencia, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
