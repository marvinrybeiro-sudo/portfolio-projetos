"""Prova de viabilidade (vl-convert, offline): termos das justificativas em Vega puro.

Uso:  python -I prototipos/tanques-vasos/vega_termos.py [FECHAMENTO]
- Monta a spec Vega que vai para o Deneb (barras de termos = variação A; nuvem = variação B),
  com os dados reais de prototipos/_comum/dados.js no lugar do "dataset" do Power BI.
- Compara a contagem do Vega com a do Python (gera_dados.py) e grava as nuvens em
  prototipos/_comum/nuvens.js (fora do Git: contém termos reais) para o protótipo mostrar a variação B.
"""
import json
import pathlib
import re
import sys

import vl_convert as vlc

AQUI = pathlib.Path(__file__).resolve().parent
COMUM = AQUI.parent / "_comum"
TXT = (COMUM / "dados.js").read_text(encoding="utf-8")
D = json.loads(TXT[TXT.index("{"):TXT.rstrip().rindex("}") + 1])

COR_TEXTO, COR_MARCA, FONTE = "#163247", "#0057A5", "Arial"


def pipeline(itens):
    return [
        {"name": "dataset", "values": [{"ID": i["id"], "Justificativa": i["just"]} for i in itens]},
        {"name": "termos", "source": "dataset", "transform": [
            {"type": "formula", "as": "txt", "expr":
                "lower(replace(datum.Justificativa, /(prazo|impacto contratada-a|impacto empresax|custo)\\s*:/gi, ' '))"},
            {"type": "formula", "as": "palavras", "expr": "split(replace(datum.txt, /[^a-zà-ÿç]+/g, ' '), ' ')"},
            {"type": "flatten", "fields": ["palavras"], "as": ["termo"]},
            {"type": "filter", "expr": "length(datum.termo) >= 4 && indexof(stopwords, datum.termo) < 0"},
            {"type": "aggregate", "groupby": ["termo", "ID"]},
            {"type": "aggregate", "groupby": ["termo"], "ops": ["count"], "as": ["itens"]},
            {"type": "window", "sort": {"field": ["itens", "termo"], "order": ["descending", "ascending"]},
             "ops": ["row_number"], "as": ["ordem"]},
            {"type": "filter", "expr": "datum.ordem <= topo"},
        ]},
    ]


def spec_barras(itens):
    return {
        "$schema": "https://vega.github.io/schema/vega/v5.json", "width": 470, "height": 300, "padding": 4,
        "signals": [{"name": "stopwords", "value": D["stopwords"]}, {"name": "topo", "value": 10}],
        "data": pipeline(itens),
        "scales": [
            {"name": "y", "type": "band", "domain": {"data": "termos", "field": "termo", "sort": {"field": "ordem", "op": "min"}},
             "range": "height", "padding": 0.25},
            {"name": "x", "type": "linear", "domain": {"data": "termos", "field": "itens"}, "range": [0, 300], "nice": False, "zero": True},
        ],
        "marks": [
            {"type": "text", "from": {"data": "termos"}, "encode": {"enter": {
                "x": {"value": 130}, "y": {"scale": "y", "field": "termo", "band": 0.5}, "align": {"value": "right"},
                "baseline": {"value": "middle"}, "text": {"field": "termo"}, "fontSize": {"value": 16},
                "font": {"value": FONTE}, "fill": {"value": COR_TEXTO}}}},
            {"type": "rect", "from": {"data": "termos"}, "encode": {"enter": {
                "x": {"value": 140}, "x2": {"signal": "140 + scale('x', datum.itens)"},
                "y": {"scale": "y", "field": "termo"}, "height": {"scale": "y", "band": 1},
                "fill": {"value": COR_MARCA}, "cornerRadius": {"value": 2}}}},
            {"type": "text", "from": {"data": "termos"}, "encode": {"enter": {
                "x": {"signal": "146 + scale('x', datum.itens)"}, "y": {"scale": "y", "field": "termo", "band": 0.5},
                "baseline": {"value": "middle"}, "text": {"field": "itens"}, "fontSize": {"value": 14},
                "font": {"value": FONTE}, "fill": {"value": COR_TEXTO}}}},
        ],
    }


def spec_nuvem(itens):
    return {
        "$schema": "https://vega.github.io/schema/vega/v5.json", "width": 480, "height": 280, "padding": 0,
        "signals": [{"name": "stopwords", "value": D["stopwords"]}, {"name": "topo", "value": 30}],
        "data": pipeline(itens) + [],
        "scales": [{"name": "tam", "type": "sqrt", "domain": {"data": "termos", "field": "itens"}, "range": [14, 40]}],
        "marks": [{
            "type": "text", "from": {"data": "termos"},
            "encode": {"enter": {"text": {"field": "termo"}, "align": {"value": "center"}, "baseline": {"value": "alphabetic"},
                                  "font": {"value": FONTE}, "fill": {"signal": f"datum.ordem <= 5 ? '{COR_MARCA}' : '{COR_TEXTO}'"}}},
            "transform": [{"type": "wordcloud", "size": [480, 280], "text": {"field": "text"}, "rotate": 0,
                           "font": FONTE, "fontSize": {"field": "datum.itens"}, "fontSizeRange": [14, 40], "padding": 3}],
        }],
    }


def contagem_vega(itens):
    spec = spec_barras(itens)
    spec["data"].append({"name": "saida", "source": "termos"})
    view = vlc.vega_to_svg(spec)  # se a expressão falhar, o vl-convert levanta erro aqui
    return view


def main():
    # Conferência: termos que o Vega desenhou x Python (todos os fechamentos)
    itens = D["tv"]
    py = {}
    for i in itens:
        for w in i["termos"]:
            py[w] = py.get(w, 0) + 1
    top_py = sorted(py.items(), key=lambda x: (-x[1], x[0]))[:10]
    svg = contagem_vega(itens)
    achados = [t for t, _ in top_py if f">{t}<" in svg]
    print("Top 10 (Python):", top_py)
    print(f"Termos do top 10 presentes no SVG do Vega: {len(achados)}/10")
    SNAP = AQUI.parents[1] / "qualidade" / "snapshots"  # fora do Git (termos reais)
    SNAP.mkdir(parents=True, exist_ok=True)
    (SNAP / "prova_termos_todos.svg").write_text(svg, encoding="utf-8")
    # Variação B (nuvem): o transform "wordcloud" do Vega precisa de canvas para medir o texto.
    # O vl-convert não tem canvas ("Cannot set properties of null (setting 'height')"), então a nuvem
    # NÃO é testável offline; só no Desktop (Deneb roda no navegador, com canvas). Fica registrado.
    # O vl-convert devolve o SVG com os 30 textos, mas o layout falha (erro no console) e as palavras
    # ficam sem posição: a prova visual da nuvem só no Desktop.
    nuvem = vlc.vega_to_svg(spec_nuvem(itens))
    print(f"Nuvem: {nuvem.count('<text')} textos no SVG, layout NÃO validado offline (wordcloud precisa de canvas)")

if __name__ == "__main__":
    main()
