"""Monta os datasets que o Deneb receberia (campos do gerar_pagina.py) a partir das planilhas locais.
Referência = 23/11/2026 (hoje). Árvore/cartões/agenda/lista/Início: planilha de controle (cópia local de 19/11).
Simulação: replica Python do modelo (Quasar + WOs do eAM, bases locais de 23/11, visão Planejado)."""
import sys, json, pathlib, datetime as dt, collections, re
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI / "orbit")); sys.path.insert(0, str(AQUI / "dados"))
REF = dt.date(2026, 11, 23)
import gera_dados_ref as G

# ---------- ativos (árvore, cartões, agenda, lista, início) ----------
_txt = (AQUI / "dados" / "dados.js").read_text(encoding="utf-8")
DADOS = json.loads(_txt[_txt.index("{"):_txt.rindex("}") + 1])
_abas = G.ler_xlsx(AQUI / "dados" / "controle.xlsx")
AREAS = {G.normaliza_area(r["Area"]): G.texto(r["Diretoria"]) for r in G.tabela(_abas, "ÁREAS E DIRETORIAS") if r.get("Area")}

def linhas_ativos():
    """Linhas de Hierarquia_Ativos com os campos do Deneb. Modelo atual: peso sem Parent Asset fica na área do próprio peso."""
    out = []
    for l in DADOS["linhas"]:
        r = dict(l)
        if r["TipoAtivo"] == "Peso" and str(r["ChaveBalanca"]).startswith("SV-"):
            r["Area"] = r["AreaPlanilha"]
            r["Diretoria"] = AREAS.get(r["Area"])
        r["Ativos"] = 1
        out.append(r)
    return out

def semana_ref():
    return REF + dt.timedelta(days=7 - REF.isoweekday())   # domingo da semana de REF

def cartoes():
    L = linhas_ativos(); fim = (semana_ref() - REF).days
    def conta(tipo, f):
        return sum(1 for l in L if l["TipoAtivo"] == tipo and l["Dias"] is not None and f(l["Dias"]))
    totB = sum(1 for l in L if l["TipoAtivo"] == "Balança"); totP = sum(1 for l in L if l["TipoAtivo"] == "Peso")
    regras = [("Vencida", 1, lambda d: d < 0), ("Até 30 dias", 2, lambda d: 0 <= d <= 30),
              ("Em dia", 3, lambda d: d > 30), ("Esta semana", 4, lambda d: 0 <= d <= fim)]
    return [dict(Situacao=n, Ordem=o, Balancas=conta("Balança", f), Pesos=conta("Peso", f), TotalB=totB, TotalP=totP,
                 Ref=REF.isoformat()) for n, o, f in regras]

def agenda():
    L = linhas_ativos(); sem = collections.defaultdict(lambda: [0, 0, 0, 0]); lab = {}
    for l in L:
        if l["Dias"] is None: continue
        k = l["Ordem"]; lab[k] = l["Semana"]; i = 0 if l["TipoAtivo"] == "Balança" else 1
        if l["Dias"] >= 0: sem[k][i] += 1
        else: sem[k][2 + i] += 1
    return [dict(Semana=lab[k], Ordem=k, Balancas=v[0] or None, Pesos=v[1] or None, BalancasAtraso=v[2] or None, PesosAtraso=v[3] or None)
            for k, v in sorted(sem.items())]

def lista():
    cols = ["Diretoria", "Area", "TipoAtivo", "Balanca", "Peso", "ChaveAtivo", "Ativos", "Situacao", "Dias", "ProximaTexto",
            "UltimaTexto", "CompartilhadaTexto", "AssetDescricao"]
    return [{c: l.get(c) for c in cols} for l in linhas_ativos()]

def arvore():
    cols = ["Diretoria", "Area", "ChaveBalanca", "Balanca", "Peso", "TipoAtivo", "ChaveAtivo", "Ativos", "Situacao", "ProximaTexto",
            "UltimaTexto", "Compartilhada", "CompartilhadaTexto", "AssetDescricao"]
    return [{c: l.get(c) for c in cols} for l in linhas_ativos()]

def home():
    L = linhas_ativos(); fim = (semana_ref() - REF).days; r = {"Ref": REF.isoformat()}
    for t, s in (("Balança", "B"), ("Peso", "P")):
        X = [l for l in L if l["TipoAtivo"] == t]
        d = [l["Dias"] for l in X]
        r.update({f"Total{s}": len(X), f"Venc{s}": sum(1 for x in d if x is not None and x < 0),
                  f"Ate30{s}": sum(1 for x in d if x is not None and 0 <= x <= 30), f"EmDia{s}": sum(1 for x in d if x is not None and x > 30),
                  f"SemData{s}": sum(1 for x in d if x is None), f"Semana{s}": sum(1 for x in d if x is not None and 0 <= x <= fim)})
    return [r]

# ---------- simulação (replica do modelo) ----------
import replica as R
_rows = R.build(REF + dt.timedelta(days=7 * 53 + 7))

def _occ(semanas, visao="Planejado", tec=1, hu=7, hs=0):
    fim = REF + dt.timedelta(days=7 * semanas - 1)
    out = []
    for r in _rows:
        if not R.na_visao(r, visao): continue
        a = R.ATV[r["cod"]]
        atras = bool(r["pend"] and (r["origem"] == "WO" or r["ordem"] == 0) and r["data"] < REF)
        hor = REF <= r["data"] <= fim
        if not (hor or atras): continue
        out.append(dict(r=r, a=a, atras=atras, hor=hor))
    return fim, out

def simulacao(semanas=12, **cap):
    fim, occ = _occ(semanas, **cap)
    g = collections.defaultdict(lambda: dict(HH=0.0, HHAtraso=0.0, Ocorr=0, Atras=0))
    for o in occ:
        r, a = o["r"], o["a"]; k = (R.iso_lbl(r["data"]), R.iso_key(r["data"]), a["area"], a["dir"])
        if o["hor"]: g[k]["HH"] += r["hh"]; g[k]["Ocorr"] += 1
        if o["atras"]: g[k]["HHAtraso"] += r["hh"]; g[k]["Atras"] += 1
    const = dict(Semanas=semanas, Ref=REF.isoformat(), Ini=REF.isoformat(), Fim=fim.isoformat(), Tecnicos=cap.get("tec", 1),
                 HorasUteis=cap.get("hu", 7), HorasSabado=cap.get("hs", 0), Aviso=None, AvisoTags=None, PassadoHH=None)
    return [dict(Semana=k[0], Ordem=k[1], Area=k[2], Diretoria=k[3], HH=v["HH"] or None, HHAtraso=v["HHAtraso"] or None,
                 Ocorr=v["Ocorr"] or None, Atras=v["Atras"] or None, **const) for k, v in sorted(g.items(), key=lambda kv: (kv[0][1], str(kv[0][2])))]

def simulacao_lista(semanas=12, semana=None, **cap):
    fim, occ = _occ(semanas, **cap); out = []
    for o in occ:
        r, a = o["r"], o["a"]
        if semana is not None and not (o["hor"] and R.iso_key(r["data"]) == semana): continue
        if semana is not None and o["atras"]: continue
        out.append(dict(Data=r["data"].isoformat(), Ordem=r["ordem"], AssetNumber=a["asset"], TagAtivo=a["tag"], Recurso="CS-CALIB",
                        Pessoas=a["pessoas"], DuracaoHoras=a["dur"], Area=a["area"], Diretoria=a["dir"],
                        HH=r["hh"] if o["hor"] else None, HHAtraso=r["hh"] if o["atras"] else None, PassadoHH=None,
                        Dias=(r["data"] - REF).days, Filtro=1 if semana is not None else None,
                        TecnicosL=cap.get("tec", 1), HorasUteisL=cap.get("hu", 7), HorasSabadoL=cap.get("hs", 0),
                        IniL=REF.isoformat(), FimL=fim.isoformat()))
    return out

def resumo_sim(semanas):
    fim, occ = _occ(semanas)
    return dict(fim=fim, ocorr=sum(1 for o in occ if o["hor"]), hh=sum(o["r"]["hh"] for o in occ if o["hor"]),
                atras=sum(1 for o in occ if o["atras"]))

if __name__ == "__main__":
    print(json.dumps(cartoes(), ensure_ascii=False)); print(home()); print(len(agenda()), agenda()[:3]); print(len(arvore()))
    for s in (12, 26, 52): print(s, resumo_sim(s))
    ls = simulacao_lista(12); print(len(ls), ls[0])
