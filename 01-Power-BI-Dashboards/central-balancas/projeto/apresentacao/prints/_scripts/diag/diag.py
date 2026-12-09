"""Gera diagramas 1600x900 em HTML (design system EMPRESAX) a partir de listas de caixas e setas."""
import html, pathlib
AZUL, TXT, SEC, BORDA, PAGINA, CLARO = "#0057A5", "#163247", "#566978", "#C5D8EA", "#F3F7F9", "#E6EFF8"
ESTILOS = {
  "fonte":  f"background:#fff;border:2px solid {AZUL};color:{TXT}",
  "proc":   f"background:{CLARO};border:2px solid {BORDA};color:{TXT}",
  "modelo": f"background:{AZUL};border:2px solid {AZUL};color:#fff",
  "saida":  f"background:#fff;border:2px solid {BORDA};color:{TXT}",
  "antes":  "background:#fff;border:2px dashed #7D8D99;color:#163247",
  "pend":   f"background:#fff;border:2px dashed {AZUL};color:{TXT}",
  "nota":   f"background:transparent;border:none;color:{SEC}",
}
def box(x, y, w, h, titulo, linhas=(), kind="fonte", tag=None):
    cor_sub = "rgba(255,255,255,.88)" if kind == "modelo" else SEC
    l = "".join(f'<div class="l" style="color:{cor_sub}">{html.escape(t)}</div>' for t in linhas)
    tg = f'<div class="tag">{html.escape(tag)}</div>' if tag else ""
    return f'<div class="b" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{ESTILOS[kind]}">{tg}<div class="t">{html.escape(titulo)}</div>{l}</div>'
def arrow(x1, y1, x2, y2, label=None, dash=False):
    d = ' stroke-dasharray="7 5"' if dash else ""
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{AZUL}" stroke-width="2.5"{d} marker-end="url(#a)"/>'
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        s += f'<text x="{mx}" y="{my-8}" text-anchor="middle" font-size="14" fill="{SEC}">{html.escape(label)}</text>'
    return s
def line(x1, y1, x2, y2, label=None, lx=None, ly=None, dash=False):
    d = ' stroke-dasharray="6 5"' if dash else ""
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{AZUL}" stroke-width="2"{d}/>'
    if label:
        X = lx if lx is not None else (x1+x2)/2; Y = ly if ly is not None else (y1+y2)/2-6
        wv = 8.2*len(label)+10
        s += f'<rect x="{X-wv/2}" y="{Y-15}" width="{wv}" height="21" fill="{PAGINA}" rx="3"/><text x="{X}" y="{Y}" text-anchor="middle" font-size="14" fill="{SEC}">{html.escape(label)}</text>'
    return s
def pagina(titulo, subtitulo, corpo, rodape, saida, svg=""):
    h = f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><style>
html,body{{margin:0;width:1600px;height:900px;overflow:hidden;background:{PAGINA};font-family:Arial,Helvetica,sans-serif;color:{TXT}}}
.b{{position:absolute;box-sizing:border-box;border-radius:6px;padding:10px 14px;overflow:hidden}}
.t{{font-weight:bold;font-size:16px;line-height:20px}} .l{{font-size:14px;line-height:19px;margin-top:3px}}
.tag{{position:absolute;right:8px;top:6px;font-size:14px;color:{AZUL};font-weight:bold}}
h1{{position:absolute;left:24px;top:20px;margin:0;font-size:24px;color:{AZUL}}} .sub{{position:absolute;left:24px;top:56px;font-size:16px;color:{SEC}}}
.rod{{position:absolute;left:24px;right:24px;bottom:14px;font-size:14px;color:{SEC};line-height:19px}}
.col{{position:absolute;font-size:16px;font-weight:bold;color:{AZUL};letter-spacing:.2px}}
svg{{position:absolute;left:0;top:0}}</style><body>
<h1>{html.escape(titulo)}</h1><div class="sub">{html.escape(subtitulo)}</div>
<svg width="1600" height="900"><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{AZUL}"/></marker></defs>{svg}</svg>
{corpo}<div class="rod">{rodape}</div></body></html>"""
    pathlib.Path(saida).write_text(h, encoding="utf-8")
def col(x, y, t): return f'<div class="col" style="left:{x}px;top:{y}px">{html.escape(t)}</div>'
