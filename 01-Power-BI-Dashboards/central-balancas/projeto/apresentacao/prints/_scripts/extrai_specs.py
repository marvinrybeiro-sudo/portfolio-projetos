import json, glob, pathlib, re
P = pathlib.Path("C:/Users/usuario/Downloads/CentralBalancas/testepbip/Central de Balanças.Report/definition/pages")
O = pathlib.Path(__file__).resolve().parent / "specs"; O.mkdir(exist_ok=True)
NOM = {"0201":"cartoes","0301":"arvore","0302":"agenda","0303":"lista","1020":"home","4031":"simulacao","4032":"simulacao-lista"}
for v in P.glob("*/visuals/*/visual.json"):
    j = json.loads(v.read_text(encoding="utf-8"))
    if "deneb" not in j["visual"]["visualType"]: continue
    k = v.parent.name[-4:]
    s = j["visual"]["objects"]["vega"][0]["properties"]["jsonSpec"]["expr"]["Literal"]["Value"]
    s = s[1:-1].replace("''", "'")
    spec = json.loads(s)
    pos = j["position"]
    (O / f"{NOM[k]}.json").write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    (O / f"{NOM[k]}.pos.json").write_text(json.dumps(pos), encoding="utf-8")
    print(NOM[k], pos["width"], pos["height"], len(s))
    # compara com deneb/*.json
    base = json.loads(pathlib.Path("C:/Users/usuario/Downloads/CentralBalancas/deneb/").joinpath({"cartoes":"cartoes-situacao","arvore":"arvore-ativos","agenda":"agenda-semanal","lista":"proximas-calibracoes","home":"home","simulacao":"simulacao","simulacao-lista":"simulacao-lista"}[NOM[k]]+".json").read_text(encoding="utf-8"))
    ds = [(x["name"], b["value"] if "value" in b else None, x.get("value")) for x in spec.get("signals", []) for b in [next((y for y in base["signals"] if y["name"]==x["name"]), {})] if b.get("value") != x.get("value")]
    print("  sinais diferentes da spec-base:", [(a,b,c) for a,b,c in ds][:12])
