"""Compõe um PNG 1600 x 900 da Visão geral a partir das capturas de renderizar_specs.py, nas posições do gerador.
Os visuais Deneb entram como foram renderizados; os NATIVOS (segmentadores Período, Área e Tag, botão, tabela com todos os
fechamentos) são só uma APROXIMAÇÃO desenhada aqui para conferir o layout — o desenho real é o do Power BI.
Uso: python -I deneb/testes/compor_pagina.py [--entrada pasta] [--rotulo sufixo] [--saida arquivo.png]  (rode antes renderizar_specs.py)
"""
import argparse
import json
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

RAIZ = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "deneb"))
import gerar_pagina as g  # noqa: E402


def fonte(px, bold=False):
    for nome in (("arialbd.ttf" if bold else "arial.ttf"), "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf"):
        try:
            return ImageFont.truetype(nome, px)
        except OSError:
            continue
    return ImageFont.load_default()


def nf(v, d):
    return f"{v:,.{d}f}".replace(",", "#").replace(".", ",").replace("#", ".")


def corta(d, txt, f, w):
    txt = str(txt)
    if d.textlength(txt, font=f) <= w:
        return txt
    while txt and d.textlength(txt + "…", font=f) > w:
        txt = txt[:-1]
    return txt + "…"


def segmentador(d, pos, rotulo, valor):
    x, y, w, h = pos
    d.text((x, y + 2), rotulo, font=fonte(14), fill=g.SECUNDARIO)
    d.rectangle([x, y + 26, x + w, y + h - 6], fill="#FFFFFF", outline=g.SECUNDARIO)
    d.text((x + 8, y + 34), valor, font=fonte(16), fill=g.TEXTO)


def tabela(d, pos, tab):
    x, y, w, h = pos
    d.rounded_rectangle([x, y, x + w - 1, y + h - 1], radius=6, fill="#FFFFFF", outline=g.BORDA)
    d.text((x + 16, y + 8), tab["titulo"], font=fonte(20, True), fill=g.TEXTO)
    d.text((x + 16, y + 34), tab["subtitulo"], font=fonte(14), fill=g.SECUNDARIO)
    cols, cx = [], x + 16
    for _, _, campo, rot, larg in g.COLUNAS_TABELA:
        cols.append((rot, cx, larg, campo in ("Valor Executado Informado", "Metragem Informada", "Executado por m2 Informado")))
        cx += larg
    yh = y + 58
    for rot, c, larg, num in cols:
        tx = rot + (" ▼" if rot == "Executado" else "")
        f = fonte(14)
        d.text((c + larg - 8 - d.textlength(tx, font=f) if num else c + 4, yh), tx, font=f, fill=g.SECUNDARIO)
    d.line([x + 16, yh + 22, cx, yh + 22], fill=g.TRACO)
    yl = yh + 26
    f = fonte(14)
    for r in tab["linhas"]:
        if yl + 22 > y + h - 6:
            break
        vals = [r["OS"], r["WO"], r["Mes"], r["Area"], r["Tag"], r["Desc"], nf(r["Exec"], 2), nf(r["M2"], 0),
                nf(r["Custo"], 2) if r["Custo"] else ""]
        for (rot, c, larg, num), v in zip(cols, vals):
            v = corta(d, v, f, larg - 12)
            d.text((c + larg - 8 - d.textlength(v, font=f) if num else c + 4, yl + 3), v, font=f, fill=g.TEXTO)
        d.line([x + 16, yl + 22, cx, yl + 22], fill=g.BORDA)
        yl += 23
    if not tab["linhas"]:
        d.text((x + 20, yh + 34), "(tabela vazia)", font=fonte(16), fill=g.SECUNDARIO)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--entrada", default=str(RAIZ / "capturas" / "visao-geral-deneb"))
    ap.add_argument("--rotulo", default="")
    ap.add_argument("--saida")
    a = ap.parse_args()
    ent = pathlib.Path(a.entrada)
    saida = a.saida or str(ent / f"pagina{a.rotulo}.png")
    tab = json.loads((ent / f"tabela{a.rotulo}.json").read_text(encoding="utf-8"))
    filtros = tab.get("filtros", {})
    img = Image.new("RGBA", (1600, 900), g.FUNDO)
    d = ImageDraw.Draw(img)
    logo = Image.open(g.FONTE_LOGO).convert("RGBA").resize(g.POS_LOGO[2:])
    img.alpha_composite(logo, g.POS_LOGO[:2])
    d.rectangle([g.POS_TRACO[0], g.POS_TRACO[1], g.POS_TRACO[0], g.POS_TRACO[1] + g.POS_TRACO[3]], fill=g.TRACO)
    d.text((g.POS_DESCRITOR[0], g.POS_DESCRITOR[1] + 12), "Dashboard", font=fonte(20, True), fill=g.DESCRITOR)
    d.text((g.POS_DESCRITOR[0], g.POS_DESCRITOR[1] + 36), "Consumo Pintura", font=fonte(20, True), fill=g.DESCRITOR)
    x, y, w, h = g.POS_PINTOR
    d.rectangle([x, y, x + w, y + h], outline="#C5D8EA")
    d.text((x + 6, y + 30), "pintor\n(SVG)", font=fonte(14), fill="#566978")
    de = filtros.get("de") or "2026-01"
    ate = filtros.get("ate") or "2026-12"
    fim = {"02": "28"}.get(ate[5:], "30" if ate[5:] in ("04", "06", "09", "11") else "31")
    segmentador(d, g.POS_SEG_PERIODO, "Período", f"01/{de[5:]}/{de[:4]}   {fim}/{ate[5:]}/{ate[:4]}")
    segmentador(d, g.POS_SEG_AREA, "Área", filtros.get("area") or "Todos")
    segmentador(d, g.POS_SEG_TAG, "Tag", filtros.get("tag") or "Todos")
    x, y, w, h = g.POS_LIMPAR
    d.rounded_rectangle([x, y, x + w, y + h], radius=4, fill="#FFFFFF", outline=g.AZUL)
    d.text((x + 16, y + 11), "Limpar filtros", font=fonte(16), fill=g.AZUL)
    blocos = [("frase-resumo", g.POS_FRASE, False), ("cartoes-kpi", g.POS_KPIS, False), ("colunas-mes", g.POS_COLUNAS, True),
              ("barras-area", g.POS_BARRAS, True), ("rodape", g.POS_RODAPE, False)]
    for nome, (x, y, w, h), caixa in blocos:
        if caixa:
            d.rounded_rectangle([x, y, x + w - 1, y + h - 1], radius=6, fill="#FFFFFF", outline=g.BORDA)
        p = Image.open(ent / f"{nome}{a.rotulo}.png").convert("RGBA")
        img.alpha_composite(p, (x, y))
        if caixa:   # a captura tem fundo opaco: redesenha a borda do contêiner por cima
            d.rounded_rectangle([x, y, x + w - 1, y + h - 1], radius=6, outline=g.BORDA)
    tabela(d, g.POS_TABELA, tab)
    pathlib.Path(saida).parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(saida)
    print(saida)


if __name__ == "__main__":
    main()
