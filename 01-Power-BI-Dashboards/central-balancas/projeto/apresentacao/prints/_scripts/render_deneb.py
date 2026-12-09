"""Renderiza as specs Deneb gravadas no PBIP (jsonSpec dos visual.json) com os datasets de dados_deneb.py, via vl-convert."""
import sys, json, pathlib, re, copy
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import vl_convert as vlc
import dados_deneb as D

def carrega(nome):
    spec = json.loads((AQUI / "specs" / f"{nome}.json").read_text(encoding="utf-8"))
    pos = json.loads((AQUI / "specs" / f"{nome}.pos.json").read_text(encoding="utf-8"))
    return spec, int(pos["width"]), int(pos["height"])

def sinal(spec, nome, **kw):
    for s in spec["signals"]:
        if s["name"] == nome:
            s.pop("init", None); s.pop("update", None) if "update" in kw else None
            s.update(kw); return
    raise KeyError(nome)

def prepara(nome, rows, fundo=None, sinais=None, estatico=True):
    spec, w, h = carrega(nome)
    spec["width"], spec["height"] = w, h
    for d in spec["data"]:
        if d["name"] == "dataset": d["values"] = rows
    if fundo: spec["background"] = fundo
    txt = json.dumps(spec, ensure_ascii=False)
    # funções do Deneb que o vl-convert não conhece (só rodam em clique)
    txt = txt.replace("pbiCrossFilterApply(", "warn(").replace("pbiCrossFilterClear()", "warn()")
    spec = json.loads(txt)
    sinal(spec, "duracaoEntrada", value=0) if any(s["name"] == "duracaoEntrada" for s in spec["signals"]) else None
    for k, v in (sinais or {}).items():
        sinal(spec, k, value=v)
    return spec, w, h

def png(spec, saida, scale=2):
    b = vlc.vega_to_png(json.dumps(spec, ensure_ascii=False), scale=scale)
    pathlib.Path(saida).write_bytes(b)
    return saida

def svg(spec):
    return vlc.vega_to_svg(json.dumps(spec, ensure_ascii=False))
