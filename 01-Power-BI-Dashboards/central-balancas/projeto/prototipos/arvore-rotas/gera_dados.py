"""Gera dados.js do protótipo da árvore com rotas a partir da cópia local da planilha de controle.

Uso (na raiz do projeto):  python -I prototipos/arvore-rotas/gera_dados.py [caminho.xlsx]
Só a biblioteca padrão. Replica as regras do modelo (Fato_Peso_Calibracao e Hierarquia_Ativos):
- só Manutenível <> 0; Tag do peso = Asset Number › TAG-MARCAÇÃO › TAG;
- vínculo: Parent Asset = Asset Number de exatamente uma balança no BI;
- sem vínculo: balanças citadas em OBSERVAÇÕES (código entre parênteses no TAG ou LOCALIZAÇÃO) = peso compartilhado;
- situação: Vencida (dias < 0), Até 30 dias (dias <= 30), Em dia, Sem data, a partir da referência.
Uma mudança proposta, marcada em AreaPlanilha: peso compartilhado fica na área das balanças citadas (mesma regra do
peso vinculado, decisão de 19/10). A planilha é tratada só como dado.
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
PLANILHA = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI.parent.parent / "CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx"
REFERENCIA = dt.date(2026, 11, 5)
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


def texto(valor):
    return str(valor).replace(" ", " ").strip() if valor is not None else ""


def normaliza_area(valor):
    # igual ao NormalizaArea do Power Query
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


def rota_texto(desc):
    """'336D ROTA ANUAL DE CALIBRAÇÃO E CERTIFICAÇÃO DOS PESOS DA BALANÇA DA B17' -> 'Rota anual · B17'."""
    m = re.match(r"^\d+D\s+ROTA\s+(ANUAL|SEMESTRAL)\s+DE\s+CALIBRAÇÃO\s+E\s+CERTIFICAÇÃO\s+"
                 r"(DOS PESOS DA BALANÇA(?: DA)?|DO PESOS DAS BALANÇAS|DO PESO)\s+(.+)$", desc)
    if not m:
        return desc
    alvo = m.group(3).replace(" E ", " e ")
    return f"Rota {m.group(1).lower()} · " + ("peso " if m.group(2) == "DO PESO" else "") + alvo


def main():
    abas = ler_xlsx(PLANILHA)
    areas = {normaliza_area(r["Area"]): texto(r["Diretoria"]) for r in tabela(abas, "ÁREAS E DIRETORIAS") if r.get("Area")}

    balancas = [b for b in tabela(abas, "BALANÇAS - GERAL") if texto(b.get("TAG")) and manutenivel(b)]
    contagem = collections.Counter(texto(b.get("Asset Number")) for b in balancas)
    validas = {a for a, n in contagem.items() if a and n == 1}

    atividades = {texto(a.get("Asset Number")): a for a in tabela(abas, "ATIVIDADES")
                  if texto(a.get("tipo atividade")).lower() == "peso"}

    linhas, por_asset, codigos = [], {}, []
    for i, b in enumerate(balancas, 1):
        tag, asset = texto(b["TAG"]), texto(b.get("Asset Number"))
        area = normaliza_area(b.get("ÁREA"))
        prox, ult = data_excel(b.get("PRÓX. CALIBRAÇÃO")), data_excel(b.get("ÚLTIMA CALIBRAÇÃO"))
        dias = (prox - REFERENCIA).days if prox else None
        sem, ordem = semana(prox)
        chave = f"B-{i}"
        linha = {"ChaveAtivo": chave, "TipoAtivo": "Balança", "Diretoria": areas.get(area), "Area": area, "AreaPlanilha": area,
                 "ChaveBalanca": chave, "Balanca": tag, "Peso": None, "Compartilhada": None, "CompartilhadaTexto": None,
                 "CompartilhadaDetalhe": None, "AssetDescricao": None, "Rota": None, "RotaDescricao": None, "RotaTexto": None,
                 "RotaProxTexto": None, "RotaAtrasoDias": None, "Dias": dias, "Situacao": situacao(dias),
                 "ProximaTexto": br(prox), "UltimaTexto": br(ult), "Semana": sem, "Ordem": ordem}
        linhas.append(linha)
        if asset in validas:
            por_asset[asset] = linha
            parenteses = re.search(r"\(([^)]*)\)", tag)
            for c in {normaliza_codigo(parenteses.group(1) if parenteses else ""), normaliza_codigo(b.get("LOCALIZAÇÃO"))} - {""}:
                codigos.append((c, asset))

    pesos = [p for p in tabela(abas, "PESOS - GERAL") if texto(p.get("TAG")) and manutenivel(p)]
    vinculo = collections.Counter()
    for i, p in enumerate(pesos, 1):
        pai = texto(p.get("Parent Asset"))
        asset = texto(p.get("Asset Number"))
        marcacao = texto(p.get("MARCAÇÃO"))
        tag = asset or (f"{texto(p['TAG'])}-{marcacao}" if marcacao else texto(p["TAG"]))
        area_peso = normaliza_area(p.get("ÁREA"))
        prox, ult = data_excel(p.get("PRÓX. CALIBRAÇÃO")), data_excel(p.get("ÚLT. CALIBRAÇÃO"))
        dias = (prox - REFERENCIA).days if prox else None
        sem, ordem = semana(prox)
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
            # Proposta: compartilhado fica na área das balanças citadas, se for uma só; senão, a da própria linha.
            areas_cit = {por_asset[a]["Area"] for a in citadas}
            area = areas_cit.pop() if len(areas_cit) == 1 else area_peso
            chave_b, nome_b = f"SV-{area_peso}", "Sem vínculo"
        comp = [por_asset[a] for a in citadas]
        rota = texto(p.get("Asset Route")) or None
        desc = texto(p.get("Asset Route Desc")) or None
        ativ = atividades.get(rota)
        prox_rota = data_excel(ativ.get("Próx. Serviço")) if ativ else None
        linhas.append({
            "ChaveAtivo": f"P-{i}", "TipoAtivo": "Peso", "Diretoria": areas.get(area), "Area": area,
            "AreaPlanilha": area_peso if not chave_pai else area,
            "ChaveBalanca": chave_b, "Balanca": nome_b, "Peso": tag,
            "Compartilhada": "|" + "|".join(b["ChaveAtivo"] for b in comp) + "|" if comp else None,
            "CompartilhadaTexto": " e ".join(sorted(b["Balanca"] for b in comp)) if comp else None,
            "CompartilhadaDetalhe": "|" + "|".join("~".join([b["ChaveAtivo"], b["Balanca"], b["Area"], b["Diretoria"]]) for b in comp) + "|" if comp else None,
            "AssetDescricao": texto(p.get("Asset Desc")) or None,
            "Rota": rota, "RotaDescricao": desc, "RotaTexto": rota_texto(desc) if desc else rota,
            "RotaProxTexto": br(prox_rota),
            "RotaAtrasoDias": max(0, (REFERENCIA - prox_rota).days) if prox_rota else None,
            "Dias": dias, "Situacao": situacao(dias), "ProximaTexto": br(prox), "UltimaTexto": br(ult),
            "Semana": sem, "Ordem": ordem,
        })

    # ----- conferência e casos especiais -----
    ls_b = [l for l in linhas if l["TipoAtivo"] == "Balança"]
    ls_p = [l for l in linhas if l["TipoAtivo"] == "Peso"]
    sit = lambda ls: {s: sum(1 for l in ls if l["Situacao"] == s) for s in ("Vencida", "Até 30 dias", "Em dia", "Sem data")}
    rota_por_lugar = collections.defaultdict(lambda: collections.defaultdict(list))
    for l in ls_p:
        chaves = l["Compartilhada"].strip("|").split("|") if l["Compartilhada"] else [l["ChaveBalanca"]]
        for c in chaves:
            rota_por_lugar[l["Rota"]][c].append(l)
    nome = {l["ChaveAtivo"]: l["Balanca"] for l in ls_b}
    rotas = []
    for r, lugares in sorted(rota_por_lugar.items(), key=lambda kv: kv[0] or ""):
        unicos = {l["ChaveAtivo"]: l for ls in lugares.values() for l in ls}
        ex = next(iter(unicos.values()))
        a = atividades.get(r)
        rotas.append({
            "rota": r, "pesos": len(unicos), "descricao": ex["RotaDescricao"], "texto": ex["RotaTexto"],
            "lugares": {nome.get(c, c): len(ls) for c, ls in lugares.items()},
            "compartilhados": sum(1 for l in unicos.values() if l["Compartilhada"]),
            "areas": sorted({l["Area"] for l in unicos.values()}),
            "diretoriaAba": texto(a.get("Diretoria")).upper() if a else None,
            "diretoriaModelo": sorted({l["Diretoria"] for l in unicos.values()}),
            "prox": ex["RotaProxTexto"], "atrasoDias": ex["RotaAtrasoDias"],
            "vencidos": sum(1 for l in unicos.values() if l["Situacao"] == "Vencida"),
        })
    rotas_por_balanca = collections.Counter()
    for r in rotas:
        for lugar in r["lugares"]:
            if not lugar.startswith("SV-"):
                rotas_por_balanca[lugar] += 1
    atrasadas = [r for r in rotas if r["atrasoDias"]]
    conferencia = {
        "balancas": len(ls_b), "pesos": len(ls_p), "situacaoBalancas": sit(ls_b), "situacaoPesos": sit(ls_p),
        "vinculo": dict(vinculo), "rotas": len(rotas), "rotasAtividades": len(atividades),
        "rotasUmPeso": sum(1 for r in rotas if r["pesos"] == 1),
        "maiorRota": max(r["pesos"] for r in rotas),
        "pesosSemRota": sum(1 for l in ls_p if not l["Rota"]),
        "rotasBalancaUnica": sum(1 for r in rotas if len(r["lugares"]) == 1 and not next(iter(r["lugares"])).startswith("SV-")),
        "rotasCompartilhadas": [r["rota"] for r in rotas if len(r["lugares"]) > 1],
        "rotasNaoVinculadas": sum(1 for r in rotas if all(x.startswith("SV-") for x in r["lugares"])),
        "balancasComRota": len(rotas_por_balanca),
        "balancasSemPesos": len(ls_b) - len(rotas_por_balanca),
        "distribuicaoRotasPorBalanca": dict(collections.Counter(rotas_por_balanca.values())),
        "rotasAtrasadas": len(atrasadas),
        "rotasAtrasadasPesosEmDia": sum(1 for r in atrasadas if r["vencidos"] == 0),
        "rotasMaisDeUmaArea": [r["rota"] for r in rotas if len(r["areas"]) > 1],
        "diretoriaDivergente": [r["rota"] for r in rotas if r["diretoriaModelo"] != [r["diretoriaAba"]]],
        "pesosAreaMudaProposta": sum(1 for l in ls_p if l["AreaPlanilha"] != l["Area"]),
        "areaProposta": sorted({f'{l["AreaPlanilha"]} > {l["Area"]} ({l["Rota"]})' for l in ls_p if l["AreaPlanilha"] != l["Area"]}),
    }
    dados = {
        "arquivo": PLANILHA.name,
        "modificado": dt.datetime.fromtimestamp(PLANILHA.stat().st_mtime).strftime("%d/%m/%Y %H:%M"),
        "referencia": REFERENCIA.isoformat(),
        "linhas": linhas,
        "rotas": rotas,
        "conferencia": conferencia,
    }
    saida = AQUI / "dados.js"
    saida.write_text("// Gerado por gera_dados.py — não editar à mão.\nwindow.DADOS = "
                     + json.dumps(dados, ensure_ascii=False) + ";\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(saida)
    print(json.dumps(conferencia, ensure_ascii=False, indent=1))
    print("rotas por balança:", dict(rotas_por_balanca))
    print("compartilhadas:", [(r["rota"], r["pesos"], r["compartilhados"], r["lugares"]) for r in rotas if len(r["lugares"]) > 1])


if __name__ == "__main__":
    main()
