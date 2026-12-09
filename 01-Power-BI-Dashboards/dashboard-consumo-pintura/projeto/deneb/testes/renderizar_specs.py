"""Renderiza as specs Vega de deneb/ com DADOS REAIS da cópia local (sem o Power BI Desktop), usando vl-convert.
Reproduz em Python o que as medidas DAX da pasta '03 Visao Geral' devolvem (regras de deneb/contrato-dados-visao-geral.md,
revisão dos segmentadores Período, Área e Tag) e injeta no dataset de cada spec. Funções pbiCrossFilter* viram 0 e os sinais
de largura/altura viram números. Também grava tabela.json (linhas da tabela NATIVA) para compor_pagina.py desenhar uma aproximação.

Uso (a partir da raiz do projeto):
  python -I deneb/testes/renderizar_specs.py [--de AAAA-MM] [--ate AAAA-MM] [--clique-mes AAAA-MM] [--area NOME] [--tag TAG]
                                             [--t MS] [--saida pasta] [--rotulo sufixo]
  --de/--ate     segmentador Período (meses inteiros; padrão = base inteira)
  --clique-mes   clique na coluna do mês (marca __selected__ = on nele; vira o mês de referência; a tabela mostra só ele)
  --area         segmentador Área (chave da planilha ou rótulo; destaca nas barras via [Flag Area Selecionada]; filtra o resto)
  --tag          segmentador Tag
  --t            congela a animação de entrada em MS milissegundos (padrão: estado final)
Gera PNGs em capturas/visao-geral-deneb/ (ou --saida). Dados internos: o PNG não deve sair da máquina.
03/11/2026 (pendência #15): os textos de área saem pelo rótulo de exibição (d_area[AreaRotulo], mapa lido do M em d_area.tmdl), como
as medidas e o eixo p_area[AreaRotulo] devolvem; as specs não convertem mais a caixa. WO da tabela = f_os_fechamento[WOExibicao].
"""
import argparse
import json
import pathlib
import re

import vl_convert as vlc

RAIZ = pathlib.Path(__file__).resolve().parents[2]
DENEB = RAIZ / "deneb"
MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
MEDIA = 24000000 / 60

# tamanho de cada visual Deneb na página 1600 x 900 (iguais aos do gerador)
TAMANHOS = {"frase-resumo": (1552, 26), "cartoes-kpi": (1552, 120), "colunas-mes": (1000, 232), "barras-area": (540, 232),
            "rodape": (1552, 40)}


TMDL_AREA = RAIZ / "db_local" / "BI arquivos" / "Dashboard Consumo Pintura.SemanticModel" / "definition" / "tables" / "d_area.tmdl"


def mapa_rotulos():
    """MapaRotulo do M de d_area (chave em MAIÚSCULAS -> rótulo); área fora do mapa fica como está (Record.FieldOrDefault)."""
    t = TMDL_AREA.read_text(encoding="utf-8")
    bloco = t[t.index("MapaRotulo=["):t.index("]", t.index("MapaRotulo=["))]
    return dict(re.findall(r'#"([^"]+)"="([^"]+)"', bloco))


ROTULO = mapa_rotulos()


def rotulo(a):
    return ROTULO.get(a, a)


def wo_exibicao(w):
    """Igual ao passo WOLimpo do M: vazio para "-", "—" ou nada; sem o apóstrofo inicial."""
    if w is None or str(w).strip() in ("-", "—", ""):
        return ""
    return w[1:] if w.startswith("'") else w


def carregar_dados():
    t = (RAIZ / "prototipos" / "visao-geral" / "dados.js").read_text(encoding="utf-8")
    return json.loads(t[t.index("window.DADOS = ") + 15:].rstrip().rstrip(";"))["registros"]


# ---------- formatos pt-BR iguais aos do DAX ----------
def nf(v, d):
    s = f"{abs(v):,.{d}f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return ("-" if v < 0 and float(f"{abs(v):.{d}f}") != 0 else "") + s


def rs(v):
    a = abs(v)
    if a >= 1e6:
        return "R$ " + nf(v / 1e6, 2) + " mi"
    if a >= 1e3:
        return "R$ " + nf(v / 1e3, 0) + " mil"
    return "R$ " + nf(v, 0)


def pct(v, d=1):
    return nf(v * 100, d) + "%"


def rot(k):
    return MESES[int(k[5:]) - 1] + "/" + k[:4]


def mes_anterior(k):
    a, m = int(k[:4]), int(k[5:])
    return f"{a - 1}-12" if m == 1 else f"{a}-{m - 1:02d}"


def montar(R, de, ate, clique, area, tag):
    """Devolve {spec: linhas do dataset} + 'tabela' (linhas da tabela nativa e textos de título)."""
    todos = sorted({r["m"] for r in R})
    de, ate = de or todos[0][:4] + "-01", ate or todos[-1][:4] + "-12"      # calendário = anos inteiros da base
    no_per = lambda m: de <= m <= ate
    passa = lambda r: (area is None or r["a"] == area) and (tag is None or r["t"] == tag)

    def soma(f):
        v = q = n = 0
        for r in R:
            if f(r):
                v += r["v"]; q += r["q"]; n += 1
        return v, q, n

    meses_per = [m for m in todos if no_per(m)]                             # meses do período com fechamento (todas as áreas/tags)
    ref = clique or (meses_per[-1] if meses_per else ate)
    ant = mes_anterior(ref)
    existe_ant = any(r["m"] == ant for r in R)
    cont = soma(lambda r: r["m"] == ref)[0]
    atual = soma(lambda r: r["m"] == ref and passa(r))
    prev = soma(lambda r: r["m"] == ant and passa(r))
    rot_area = rotulo(area) if area else ""
    rot_tag = ("TAG " + tag) if tag else ""
    recorte = rot_area + (" · " if rot_area and rot_tag else "") + rot_tag
    per_txt = "sem fechamentos no período" if not meses_per else (
        rot(meses_per[0]) if meses_per[0] == meses_per[-1] else f"{rot(meses_per[0])} a {rot(meses_per[-1])}")
    d = {}
    # --- frase
    por_a = {}
    for r in R:
        if r["m"] == ref:
            por_a[r["a"]] = por_a.get(r["a"], 0) + r["v"]
    if not cont:
        frase = f"{rot(ref)}: sem fechamentos no mês de referência."
    elif recorte:
        share = atual[0] / cont
        tx = "<1%" if 0 < share < 0.005 else f"{round(share * 100)}%"
        frase = f"{rot(ref)} · {recorte}: {rs(atual[0])}, {tx} do consumo do mês."
    else:
        top = max(por_a.items(), key=lambda x: x[1])
        frase = f"{rot(ref)}: consumo de {rs(cont)}; {rotulo(top[0])} concentra {round(top[1] / cont * 100)}% do mês."
    d["frase-resumo"] = [{"Frase": frase}]
    # --- kpis
    dm = cont - MEDIA
    seta = lambda x: "▲ " if x >= 0 else "▼ "
    rotp = "mês anterior (" + MESES[int(ant[5:]) - 1] + "): "

    def var(a, p, fmt_abs):
        if not existe_ant:
            return ""
        if p == 0:
            return "sem consumo do mês anterior para comparar"
        dd = a - p
        return f"{seta(dd)}{fmt_abs(abs(dd))} · {pct(abs(dd / p))}{' acima ' if a >= p else ' abaixo '}do mês anterior"
    c_at = atual[0] / atual[1] if atual[1] else None
    c_pv = prev[0] / prev[1] if prev[1] else None
    tag_kpi1 = ("todas as áreas e tags" if area and tag else "todas as áreas" if area else "todas as tags" if tag else "")
    row = {"TagKPI1": tag_kpi1, "TagArea": recorte,
           "Val1": seta(dm) + rs(abs(dm)) if cont else "—", "Ref1": f"Executado {rs(cont)} · média {rs(MEDIA)}",
           "Var1": f"{pct(abs(cont / MEDIA - 1))}{' acima' if cont >= MEDIA else ' abaixo'} da média mensal" if cont else "",
           "Val2": rs(atual[0]), "Ref2": (rotp + rs(prev[0])) if existe_ant else "primeiro mês da base",
           "Var2": var(atual[0], prev[0], rs),
           "Val3": nf(atual[1], 0) + " m²", "Ref3": (rotp + nf(prev[1], 0) + " m²") if existe_ant else "primeiro mês da base",
           "Var3": var(atual[1], prev[1], lambda x: nf(x, 0) + " m²"),
           "Val4": "R$ " + nf(c_at, 2) if c_at else "—",
           "Ref4": (rotp + "R$ " + nf(c_pv, 2)) if existe_ant and prev[1] else "sem mês anterior com m²",
           "Var4": "" if not existe_ant or not prev[1] or not atual[1] else var(c_at, c_pv, lambda x: "R$ " + nf(x, 2))}
    d["cartoes-kpi"] = [row]
    # --- colunas (só os meses do período; o clique não filtra o próprio visual)
    sub = f"R$ mi · {per_txt}" + (f" · coluna cheia = {recorte}, contorno = total do mês" if recorte else "")
    linhas = []
    for m in meses_per:
        tot = soma(lambda r: r["m"] == m)[0]
        p = soma(lambda r: r["m"] == m and passa(r))
        ln = {"Rot": rot(m), "AnoMes": m, "Tot": tot, "Parte": p[0] if p[2] else None,
              "Media": MEDIA, "Pct": tot / MEDIA, "PctTxt": pct(tot / MEDIA) + " da média", "Flag": 1 if m == meses_per[-1] else 0,
              "Fech": p[2] or None, "M2": p[1] or None, "Custo": p[0] / p[1] if p[1] else None, "Sub": sub}
        if clique:
            ln["__selected__"] = "on" if m == clique else "off"
        linhas.append(ln)
    d["colunas-mes"] = linhas
    # --- barras (eixo p_area: todas as áreas; valores respeitam a TAG; a área do segmentador só destaca)
    areas = sorted({r["a"] for r in R})
    val = {}
    for a in areas:
        f = soma(lambda r: r["m"] == ref and r["a"] == a and (tag is None or r["t"] == tag))
        if f[2]:
            val[a] = f
    ordem = sorted(val.items(), key=lambda x: -x[1][0])
    rank = {}
    for a, f in ordem:
        rank[a] = 1 + sum(1 for _, g in ordem if g[0] > f[0])                # RANKX ... SKIP
    barras = []
    for a in areas:
        f = val.get(a)
        barras.append({"Area": rotulo(a), "Val": f[0] if f else None, "Pct": f[0] / cont if f and cont else None, "Rank": rank.get(a),
                       "Flag": None if area is None else (1 if a == area else 0),
                       "Titulo": "Consumo por área em " + rot(ref) + (" · " + rot_tag if tag else ""),
                       "Rot": rot(ref), "Fech": f[2] if f else None, "M2": f[1] if f else None})
    d["barras-area"] = barras
    d["rodape"] = [{"Linha1": f"Dados até {rot(todos[-1])} (último fechamento na planilha) · fonte: Consumo Pintura.xlsx (SharePoint, pasta Pintura)",
                    "Media": MEDIA}]
    # --- tabela NATIVA (para a composição): período inteiro ou só o mês clicado; recorte; executado desc
    meses_tab = [clique] if clique else meses_per
    itens = sorted((r for r in R if r["m"] in meses_tab and passa(r)), key=lambda r: -r["v"])
    per_tab = rot(clique) if clique else per_txt
    d["tabela"] = {"titulo": "Fechamentos de " + per_tab + (" · " + recorte if recorte else ""),
                   "subtitulo": f"{nf(len(itens), 0)} {'fechamento' if len(itens) == 1 else 'fechamentos'}",
                   "total": sum(r["v"] for r in itens),
                   "linhas": [{"OS": r["os"], "WO": wo_exibicao(r["wo"]), "Mes": rot(r["m"]), "Area": rotulo(r["a"]), "Tag": r["t"], "Desc": r["d"],
                               "Exec": r["v"], "M2": r["q"], "Custo": r["v"] / r["q"] if r["q"] else None} for r in itens]}
    return d


def preparar(spec, nome, dados, t):
    txt = json.dumps(spec, ensure_ascii=False)
    txt = txt.replace("pbiCrossFilterClear()", "0")
    txt = re.sub(r"pbiCrossFilterApply\(event, '[^']*', \{limit: 2500\}\)", "0", txt)
    s = json.loads(txt)
    w, h = TAMANHOS[nome]
    s["width"], s["height"] = w, h
    # fundo opaco igual ao do contêiner no Power BI: o vl-convert exporta mal pixel semitransparente sobre fundo transparente
    # (corta verde/azul no valor do alfa: barra esmaecida sai cinza). Colunas e barras ficam em cartão branco; o resto, na página.
    s["background"] = "#FFFFFF" if nome in ("colunas-mes", "barras-area") else "#F3F7F9"
    for dd in s["data"]:
        if dd["name"] == "dataset":
            dd["values"] = dados
    for sg in s["signals"]:
        if sg["name"] == "t0":
            sg.pop("init", None); sg["value"] = 0
        if sg["name"] == "t":
            sg.pop("init", None); sg.pop("on", None); sg["value"] = t if t is not None else 10 ** 9
        if sg["name"] == "duracaoEntrada" and t is None:
            sg["value"] = 0
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--de"); ap.add_argument("--ate"); ap.add_argument("--clique-mes"); ap.add_argument("--area"); ap.add_argument("--tag")
    ap.add_argument("--t", type=float); ap.add_argument("--saida", default=str(RAIZ / "capturas" / "visao-geral-deneb"))
    ap.add_argument("--rotulo", default="")
    a = ap.parse_args()
    R = carregar_dados()
    if a.area:   # aceita a chave (ASSET INTEGRITY) ou o rótulo (Asset Integrity), como o segmentador em d_area[AreaRotulo]
        a.area = next((k for k, v in ROTULO.items() if a.area in (k, v)), a.area)
    d = montar(R, a.de, a.ate, a.clique_mes, a.area, a.tag)
    out = pathlib.Path(a.saida); out.mkdir(parents=True, exist_ok=True)
    for nome in TAMANHOS:
        spec = json.loads((DENEB / f"{nome}.json").read_text(encoding="utf-8"))
        s = preparar(spec, nome, d[nome], a.t)
        png = vlc.vega_to_png(s, scale=1)
        (out / f"{nome}{a.rotulo}.png").write_bytes(png)
        print("ok", nome)
    filtros = {"de": a.de, "ate": a.ate, "area": rotulo(a.area) if a.area else None, "tag": a.tag}
    (out / f"tabela{a.rotulo}.json").write_text(json.dumps(dict(d["tabela"], filtros=filtros), ensure_ascii=False), encoding="utf-8")
    print(f"tabela nativa: {d['tabela']['titulo']} · {d['tabela']['subtitulo']} · total R$ {nf(d['tabela']['total'], 2)}")


if __name__ == "__main__":
    main()
