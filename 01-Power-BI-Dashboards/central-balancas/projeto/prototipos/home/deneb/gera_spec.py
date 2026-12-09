"""Gera ilustracao-balanca.json: marks da balança integradora de correia para o herói da Início (Vega).
Mesmos sinais da home.json (heroAltura, t0, t, animarIlustracao, cicloIlustracao, pHero). Uso: python -I gera_spec.py"""
import json, pathlib

def S(s): return {"signal": s}
def V(v): return {"value": v}
def op(extra="1"): return S(f"pHero * ({extra})")

def rect(x, y, w, h, fill, r=0, opacity="1", stroke=None):
    e = {"x": S(x), "y": S(y), "width": S(w), "height": S(h), "fill": V(fill), "cornerRadius": V(r), "opacity": op(opacity)}
    if stroke: e.update(stroke=V(stroke), strokeWidth=V(2))
    return {"type": "rect", "interactive": False, "encode": {"update": e}}

def text(x, y, t, size, color, align="left", bold=True, opac="1"):
    return {"type": "text", "interactive": False, "encode": {"update": {
        "x": S(x), "y": S(y), "text": S(t), "font": V("Arial"), "fontSize": V(size),
        "fontWeight": V("bold" if bold else "normal"), "fill": V(color), "align": V(align),
        "baseline": V("middle"), "opacity": op(opac)}}}

def rule(x, y, x2, y2, dash=None):
    e = {"x": S(x), "y": S(y), "x2": S(x2), "y2": S(y2), "stroke": V("#CFE0F1"), "strokeWidth": V(2), "opacity": op()}
    if dash: e.update(strokeDash=V([6, 6]), strokeDashOffset=S("-secs * 40"))
    return {"type": "rule", "interactive": False, "encode": {"update": e}}

def sym(x, y, size, fill, opacity="1", shape="circle"):
    return {"type": "symbol", "interactive": False, "encode": {"update": {
        "x": S(x), "y": S(y), "shape": V(shape), "size": V(size), "fill": V(fill), "opacity": op(opacity)}}}

BRANCO, CLARO, ESCURO = "#FFFFFF", "#CFE0F1", "#00315E"
marks = []
# chão
marks.append(rect("cx - 180", "yb", "360", "3", BRANCO, 0, "0.32"))
# hopper (alimentador) — path
marks.append({"type": "path", "interactive": False, "encode": {"update": {
    "path": S("'M' + (cx-185) + ',' + (beltY-128) + 'L' + (cx-105) + ',' + (beltY-128) + 'L' + (cx-125) + ',' + (beltY-38) + 'L' + (cx-165) + ',' + (beltY-38) + 'Z'"),
    "fill": V("rgba(255,255,255,0.18)"), "stroke": V(BRANCO), "strokeWidth": V(2), "strokeJoin": V("round"), "opacity": op()}}})
# queda de material do hopper (4 partículas em fases defasadas)
for k in range(4):
    p = f"((secs * 2.5 + {k / 4}) % 1)"
    marks.append(sym(f"cx - 145 + {(-6, 5, -2, 7)[k]}", f"beltY - 36 + 24 * {p}", "40", BRANCO, f"1 - pow({p}, 3)"))
# pernas (suportes) e rolos
for dx in (-150, -90):
    marks.append(rect(f"cx + {dx} - 1", "beltY + 22", "2", "yb - beltY - 22", BRANCO, 0, "0.55"))
for dx in (-150, -90, 30, 90, 150):
    marks.append(sym(f"cx + {dx}", "beltY + 16", "150", BRANCO, "0.9"))
# pernas das células
for dx in (-50, -12):
    marks.append(rect(f"cx + {dx} - 2", "beltY + 30", "4", "yb - beltY - 30", BRANCO, 0, "0.55"))
# correia
marks.append(rect("cx - 180", "beltY", "360", "10", BRANCO, 5, "0.95"))
# marcas da correia (mostram o movimento): 12 travessas defasadas
marks.append({"type": "rect", "interactive": False, "from": {"data": "travessas"}, "encode": {"update": {
    "x": S("cx - 180 + ((datum.k * 30 + vel * secs) % 360)"), "y": S("beltY + 1"), "width": V(3), "height": V(8),
    "fill": V("#0057A5"), "opacity": op("0.55")}}})
# monte de material (área); altura ondula e desliza com a correia; afina nas pontas
altura = "env * (16 + 10 * sin((datum.i - vel * secs) * 6.2832 / 120))"
marks.append({"type": "area", "interactive": False, "from": {"data": "xs"}, "encode": {"update": {
    "x": S("cx - 180 + datum.i"), "y": S(f"beltY - {altura.replace('env', 'min(1, datum.i / 24) * min(1, (360 - datum.i) / 40)')}"),
    "y2": S("beltY"), "fill": V(BRANCO), "opacity": op("0.88"), "interpolate": V("monotone")}}})
# ponte de pesagem: viga clara + 2 células de carga que "piscam" ao pesar
marks.append(rect("cx - 62", "beltY + 11", "64", "6", CLARO, 2))
for dx in (-56, -18):
    marks.append(rect(f"cx + {dx}", "beltY + 17", "12", "14", BRANCO, 2, "0.7 + 0.3 * sin(secs * 6.2832 * 1.2)"))
# fio de sinal célula → totalizador (tracejado andando)
marks.append(rule("cx - 30", "beltY + 31", "cx - 30", "yb - 36", True))
marks.append(rule("cx - 30", "yb - 36", "cx + 16", "yb - 36", True))
marks.append(text("cx - 30", "yb + 20", "'célula de carga'", 14, CLARO, "center", False))
# totalizador
marks.append(rect("cx + 16", "yb - 76", "164", "70", ESCURO, 4))
marks.append(text("cx + 30", "yb - 58", "'TOTAL ACUMULADO'", 14, CLARO))
marks.append(text("cx + 30", "yb - 30", "totalTxt + ' t'", 20, BRANCO))

spec = {
    "$schema": "https://vega.github.io/schema/vega/v6.json",
    "description": "Rascunho da ilustração do herói da Início: balança integradora de correia transportadora. Sinais iguais aos da home.json.",
    "width": 1552, "height": 320, "autosize": "none", "padding": 0,
    "signals": [
        {"name": "heroAltura", "value": 320},
        {"name": "animarIlustracao", "value": True},
        {"name": "cicloIlustracao", "value": 5000},
        {"name": "t0", "init": "now()"},
        {"name": "t", "init": "now()", "on": [{"events": {"type": "timer", "throttle": 40}, "update": "animarIlustracao ? now() : t"}]},
        {"name": "pHero", "value": 1},
        {"name": "secs", "update": "animarIlustracao ? ((t - t0) % 3600000) / 1000 : 0"},
        {"name": "cx", "update": "width - 300"},
        {"name": "yb", "update": "heroAltura - 40"},
        {"name": "beltY", "update": "yb - 110"},
        {"name": "vel", "value": 48},
        {"name": "totalNum", "update": "12480 + 1.8 * secs"},
        {"name": "totalTxt", "update": "replace(replace(replace(format(totalNum, ',.1f'), ',', '#'), '.', ','), '#', '.')"},
    ],
    "data": [
        {"name": "xs", "transform": [{"type": "sequence", "start": 0, "stop": 361, "step": 4, "as": "i"}]},
        {"name": "travessas", "transform": [{"type": "sequence", "start": 0, "stop": 12, "as": "k"}]},
    ],
    "marks": [rect("0", "0", "width", "heroAltura", "#0057A5", 10)] + marks,
}
pathlib.Path(__file__).with_name("ilustracao-balanca.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
