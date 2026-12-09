"""Gera dados.js do protótipo "Rotina — visão geral" a partir das cópias locais (somente leitura).

Uso:  python -I prototipos/rotina-visao-geral/gera_dados.py [--ref 2026-02-28] [--semana-extra 2026-03-02]

Regras NOVAS do brief (seção 13, decisões D-1…D-5 de 06/12/2026), não as do painel antigo:
- Metas R005 (D-1): ATP/AST/RC 1 por dia útil · DDS 3/semana · CCFV 2/semana · T&M 1/semana (só Coordenador)
  · Inova 2/mês (todos). Notificação e PARE: só contagem (D-3). Meta R005 aplicada desde 01/01/2026 (marcado na tela).
- Fonte (D-2, transição): ATP = lista ATP (sem export local) · AST = toda Inspeção de Atividades
  · RC = Inspeção com RISCO CRÍTICO IDENTIFICADO = SIM.
- Calendário (D-4): dia útil = seg–sex sem feriado (lista do modelo: 13 nacionais de 2026; estaduais/municipais
  pendentes, nenhum cai em jan–mar); semana ISO seg–dom.
- Justificativa (D-5): célula não vazia da grade em DIA ÚTIL = dia justificado; sai da meta.
  Meta de período = soma das metas nativas: diária = dias úteis não justificados; semanal = N × (dias úteis não
  justificados da semana dentro do período ÷ dias úteis da semana ISO); mensal = N × (idem ÷ dias úteis do mês).
- Status (D-5): OK (real ≥ meta) > Justificado (há dia útil justificado) > Pendente. Aderência com teto de 100% por pessoa.
- Vínculo por e-mail/matrícula com minúsculas e sem espaços nas bordas (regra do modelo novo). Inova: remetente;
  status Cancelado/Rascunho saem (status elegível ainda a confirmar).
- Cadastro: provisório = dResponsavel do modelo antigo (27 pessoas), SEM exclusão por nome (D-6 pendente com dados).

Leitores e utilitários: qualidade/scripts (xlsx_lite, xls_lite, reconcilia_rotina, regras_rotina). Só stdlib.
"""
import argparse
import collections
import datetime as dt
import json
import math
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / "qualidade" / "scripts"))
from xlsx_lite import ler_xlsx  # noqa: E402
from xls_lite import ler_planilha  # noqa: E402
import reconcilia_rotina as RR  # noqa: E402

UM_DIA = dt.timedelta(days=1)
AREAS = ["Refinaria", "Redução", "Porto"]

# id, rótulo, cadência nativa, quantidade, público, fonte (chave de cobertura), marca na tela
INDICADORES = [
    ("ATP", "ATP", "dia", 1, "Coordenador", "atp", "sem_export"),
    ("AST", "AST", "dia", 1, "Coordenador", "insp", "transicao"),
    ("RC", "Risco crítico", "dia", 1, "Coordenador", "insp", "transicao"),
    ("DDS", "DDS", "semana", 3, "Coordenador", "dds", None),
    ("CCFV", "CCFV", "semana", 2, "Coordenador", "ccfv", None),
    ("TM", "T&M", "semana", 1, "Coordenador", "tm", "sem_export"),
    ("INOVA", "Inova", "mes", 2, "Todos", "inova", None),
]


def limpa(x):
    return str(x).strip().lower() if x not in (None, "") else None


def seg(d):
    return d - dt.timedelta(days=d.isoweekday() - 1)


def fim_mes(d):
    return RR.fim_mes(d)


def le_tudo(pessoas, feriados):
    por_email = {p["email"].strip().lower(): p for p in pessoas if p["email"] not in ("", "-")}
    por_id = {str(p["id"]).strip(): p for p in pessoas if p["id"]}
    fatos = collections.defaultdict(list)  # tipo -> [(nome, data)]
    cob = {}

    def cobre(tipo, ds):
        ds = [d for d in ds if d]
        if ds:
            cob[tipo] = (min(ds), max(ds))

    bd = ler_xlsx(RR.ARQ["dds"])["BD"]
    i, h = RR.cabecalho(bd, "DATA DO DDS")
    ds = []
    for l in bd[i + 1:]:
        d = RR.serial(l[h["DATA DO DDS"]])
        ds.append(d)
        p = por_email.get(limpa(l[h["Created By.email"]]))
        if p and d:
            fatos["DDS"].append((p["nome"], d))
    cobre("dds", ds)

    ia = ler_xlsx(RR.ARQ["insp"])["Inspeção de Atividades"]
    i, h = RR.cabecalho(ia, "DATA DA INSPECAO")
    ds = []
    for l in ia[i + 1:]:
        d = RR.serial(l[h["DATA DA INSPECAO"]])
        ds.append(d)
        p = por_email.get(limpa(l[h["Created By.email"]]))
        if p and d:
            fatos["AST"].append((p["nome"], d))
            if (l[h["RISCO CRÍTICO IDENTIFICADO"]] or "").strip().upper() == "SIM":
                fatos["RC"].append((p["nome"], d))
    cobre("insp", ds)

    cc = next(iter(ler_planilha(RR.ARQ["ccfv"]).values()))
    i, h = RR.cabecalho(cc, "Event Report Type")
    ds = []
    for l in cc[i + 1:]:
        if l[h["Event Report Type"]] != RR.CCFV_TIPO:
            continue
        d = RR.serial(l[h["DateOccurred"]])
        ds.append(d)
        p = por_email.get(limpa(l[h["CreatedBy"]]))
        if p and d:
            fatos["CCFV"].append((p["nome"], d))
    cobre("ccfv", ds)

    sh = ler_xlsx(RR.ARQ["inova"])["Sheet1"]
    corpo = [l for l in sh if l[0] != "Formulário"]
    h = {c: j for j, c in enumerate(corpo[0]) if c is not None}
    ds = []
    for l in corpo[1:]:
        st = (l[h["Status"]] or "").strip().lower()
        d = RR.serial(l[h["Data Envio"]])
        ds.append(d)
        if st in ("cancelado", "rascunho"):
            continue
        p = por_email.get(limpa(l[h["Remetente"]]))
        if p and d:
            fatos["INOVA"].append((p["nome"], d))
    cobre("inova", ds)

    ex = ler_xlsx(RR.ARQ["notpare"])["Export"]
    i, h = RR.cabecalho(ex, "Ferramenta")
    ds = []
    for l in ex[i + 1:]:
        f = (l[h["Ferramenta"]] or "").strip().lower()
        if f not in ("notificação de perigo", "pare"):
            continue
        d = RR.serial(l[h["Data"]])
        ds.append(d)
        idv = l[h["ID"]]
        idv = str(int(idv)) if isinstance(idv, float) else (str(idv).strip() if idv else None)
        p = por_id.get(idv)
        if p and d:
            fatos["NOTIF" if f.startswith("notif") else "PARE"].append((p["nome"], d))
    cobre("notpare", ds)

    # justificativas: só dia útil conta
    grade = next(iter(ler_xlsx(RR.ARQ["justif"]).values()))
    i, h = RR.cabecalho(grade, "Email")
    cab = grade[i]
    just = collections.defaultdict(set)
    ds = []
    sem_linha = set(p["nome"] for p in pessoas)
    for l in grade[i + 1:]:
        p = por_email.get(limpa(l[h["Email"]]))
        if not p:
            continue
        sem_linha.discard(p["nome"])
        for j in range(h["Email"] + 1, len(cab)):
            d = RR.serial(cab[j])
            v = l[j] if j < len(l) else None
            if d and v is not None and str(v).strip():
                ds.append(d)
                if d.isoweekday() <= 5 and d not in feriados:
                    just[p["nome"]].add(d)
    cobre("justif", ds)
    return fatos, cob, just, sorted(sem_linha)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default="2026-02-28")
    ap.add_argument("--semana-extra", default="2026-03-02",
                    help="segunda-feira de uma semana além da referência (para mostrar justificativas); vazio = nenhuma")
    a = ap.parse_args()
    ref = dt.date.fromisoformat(a.ref)
    feriados = RR.feriados_do_modelo(RR.MODELO_PADRAO)
    pessoas = RR.carrega_pessoas(RR.MODELO_PADRAO)
    fatos, cob, just, sem_linha_just = le_tudo(pessoas, feriados)
    cob["atp"] = None
    cob["tm"] = None

    def util(d):
        return d.isoweekday() <= 5 and d not in feriados

    def uteis(ini, fim):
        return [d for d in RR.R.datas(ini, fim) if util(d)]

    # ---------------- períodos
    periodos = []
    ano0 = dt.date(ref.year, 1, 1)
    w = seg(ano0)
    if w.year < ref.year:
        w += dt.timedelta(days=7)  # v1 começa no ano (D-7): 1ª semana ISO inteira do ano
    ultima = seg(dt.date.fromisoformat(a.semana_extra)) if a.semana_extra else seg(ref)
    while w <= ultima:
        fim = w + dt.timedelta(days=6)
        iso = w.isocalendar()
        periodos.append({"id": f"S{iso[0]}-{iso[1]:02d}", "tipo": "semana", "ini": w, "fim": fim,
                         "rotulo": f"Semana {iso[1]} · {w:%d/%m}–{fim:%d/%m}", "curto": f"S{iso[1]}",
                         "extra": w > ref})
        w += dt.timedelta(days=7)
    m = ano0
    while m <= ref:
        fm = fim_mes(m)
        if fm <= ref:
            nome = RR.NOME_MES[m.month]
            periodos.append({"id": f"M{m:%Y-%m}", "tipo": "mes", "ini": m, "fim": fm,
                             "rotulo": f"{nome}/{m.year}", "curto": nome, "extra": False})
        m = fm + UM_DIA

    # índice de fatos por pessoa
    idx = collections.defaultdict(list)
    for tipo, lst in fatos.items():
        for nome, d in lst:
            idx[(nome, tipo)].append(d)

    def real(nome, tipo, ini, fim):
        return sum(1 for d in idx[(nome, tipo)] if ini <= d <= fim)

    def coberto(chave, ini, fim):
        c = cob.get(chave)
        if not c:
            return False
        ult = [d for d in RR.R.datas(ini, fim) if util(d)]
        alvo = ult[-1] if ult else fim
        return c[0] <= ini and c[1] >= alvo

    def meta(p, cad, n, ini, fim):
        dj = just.get(p["nome"], set())
        if cad == "dia":
            return float(sum(1 for d in uteis(ini, fim) if d not in dj))
        total = 0.0
        if cad == "semana":
            w = seg(ini)
            while w <= fim:
                du_w = uteis(w, w + dt.timedelta(days=6))
                if du_w:
                    dentro = [d for d in du_w if ini <= d <= fim and d not in dj]
                    total += n * len(dentro) / len(du_w)
                w += dt.timedelta(days=7)
            return total
        if cad == "mes":
            m = ini.replace(day=1)
            while m <= fim:
                du_m = uteis(m, fim_mes(m))
                if du_m:
                    dentro = [d for d in du_m if ini <= d <= fim and d not in dj]
                    total += n * len(dentro) / len(du_m)
                m = fim_mes(m) + UM_DIA
            return total
        raise ValueError(cad)

    def aplica(p, publico):
        return publico == "Todos" or p["funcao"] == publico

    def status(r, mt, dj):
        if r >= mt - 1e-9 and (mt > 0 or r > 0):
            return "ok"
        if dj > 0:
            return "just"
        return "pend"

    # ---------------- células pessoa × indicador × período
    lista_pessoas = [{"nome": p["nome"], "area": p["area"], "funcao": p["funcao"]} for p in pessoas]
    lista_pessoas.sort(key=lambda x: (AREAS.index(x["area"]), x["funcao"] != "Coordenador", x["nome"]))
    pos = {x["nome"]: k for k, x in enumerate(lista_pessoas)}
    pmap = {p["nome"]: p for p in pessoas}
    celulas, resumo, aderencia, contagens = {}, {}, {}, {}
    for per in periodos:
        ini, fim = per["ini"], per["fim"]
        du = uteis(ini, fim)
        per["du"] = len(du)
        per["udu"] = du[-1].isoformat() if du else fim.isoformat()
        linhas = []
        for x in lista_pessoas:
            p = pmap[x["nome"]]
            dj = sum(1 for d in du if d in just.get(p["nome"], set()))
            cel = {}
            for iid, _, cad, n, pub, fonte, _ in INDICADORES:
                if not aplica(p, pub):
                    cel[iid] = {"s": "na"}
                    continue
                if not coberto(fonte, ini, fim):
                    cel[iid] = {"s": "sd"}
                    continue
                if cad == "mes" and per["tipo"] == "semana":
                    # Inova na semana: progresso do mês (até o fim da semana), sem status (avaliado no fechamento)
                    quinta = ini + dt.timedelta(days=3)
                    m0, m1 = quinta.replace(day=1), fim_mes(quinta)
                    r = real(p["nome"], iid, m0, min(fim, m1))
                    mt = meta(p, cad, n, m0, m1)
                    cel[iid] = {"s": "prog", "r": r, "m": round(mt, 2), "mes": RR.NOME_MES[quinta.month]}
                    continue
                r = real(p["nome"], iid, ini, fim)
                mt = meta(p, cad, n, ini, fim)
                djp = dj if cad != "mes" or per["tipo"] == "mes" else 0
                st = status(r, mt, djp)
                c = {"s": st, "r": r, "m": round(mt, 2)}
                if st in ("pend", "just"):
                    c["f"] = math.ceil(mt - r - 1e-9)
                cel[iid] = c
            if not any(c["s"] in ("ok", "just", "pend") for c in cel.values()):
                continue  # ninguém com meta avaliável no período (ex.: planejador na visão semana: Inova é mensal)
            sit = "pend" if any(c["s"] == "pend" for c in cel.values()) else (
                "just" if any(c["s"] == "just" for c in cel.values()) else (
                    "ok" if any(c["s"] == "ok" for c in cel.values()) else "sd"))
            linhas.append({"p": pos[x["nome"]], "dj": dj, "sit": sit, "c": cel})
        celulas[per["id"]] = linhas

        # agregados por área (Todas + 3)
        for area in ["Todas"] + AREAS:
            ls = [l for l in linhas if area == "Todas" or lista_pessoas[l["p"]]["area"] == area]
            chave = f"{per['id']}|{area}"
            resumo[chave] = {
                "pessoas": len(ls),
                "pend": sum(1 for l in ls if l["sit"] == "pend"),
                "just": sum(1 for l in ls if l["sit"] == "just"),
                "ok": sum(1 for l in ls if l["sit"] == "ok"),
            }
            ad = []
            for iid, rot, cad, n, pub, fonte, marca in INDICADORES:
                cs = [l["c"][iid] for l in ls if l["c"][iid]["s"] in ("ok", "just", "pend")]
                if any(l["c"][iid]["s"] == "sd" for l in ls):
                    ad.append({"i": iid, "estado": "sd"})
                    continue
                if any(l["c"][iid]["s"] == "prog" for l in ls):
                    ad.append({"i": iid, "estado": "mensal"})
                    continue
                sm = sum(c["m"] for c in cs)
                if not cs or sm <= 0:
                    ad.append({"i": iid, "estado": "sem_meta"})
                    continue
                num = sum(min(c["r"], c["m"]) for c in cs)
                ad.append({"i": iid, "estado": "ok", "ad": round(num / sm, 4), "real": sum(c["r"] for c in cs),
                           "meta": round(sm, 1), "n": len(cs), "nok": sum(1 for c in cs if c["s"] == "ok")})
            aderencia[chave] = ad
            nomes = {lista_pessoas[l["p"]]["nome"] for l in ls} if area != "Todas" else None
            cont = {}
            for t in ("NOTIF", "PARE"):
                if not coberto("notpare", ini, fim):
                    cont[t] = None
                else:
                    cont[t] = sum(1 for nm, d in fatos[t] if ini <= d <= fim and (nomes is None or nm in nomes))
            contagens[chave] = cont

    # ---------------- fontes (data de corte)
    copia = dt.datetime.fromtimestamp(RR.ARQ["dds"].stat().st_mtime)
    def f(chave):
        c = cob.get(chave)
        return (f"{c[0]:%d/%m/%Y}", f"{c[1]:%d/%m/%Y}") if c else (None, None)
    fontes = [
        {"fonte": "Lista ATP", "usa": "ATP", "chave": "atp", "ate": None, "obs": "sem export local"},
        {"fonte": "Inspeção de Atividades", "usa": "AST, RC", "chave": "insp", "ate": f("insp")[1], "obs": "transição D-2"},
        {"fonte": "Lista DDS", "usa": "DDS", "chave": "dds", "ate": f("dds")[1], "obs": ""},
        {"fonte": "CCFV (EHS)", "usa": "CCFV", "chave": "ccfv", "ate": f("ccfv")[1], "obs": ""},
        {"fonte": "Lista Produtividade", "usa": "T&M", "chave": "tm", "ate": None, "obs": "sem export local"},
        {"fonte": "Inova (portal)", "usa": "Inova", "chave": "inova", "ate": f("inova")[1], "obs": ""},
        {"fonte": "Notificação/PARE", "usa": "contagem", "chave": "notpare", "ate": f("notpare")[1],
         "desde": f("notpare")[0], "obs": "export só de jun/2026"},
        {"fonte": "Justificativas", "usa": "metas", "chave": "justif", "ate": f("justif")[1],
         "desde": f("justif")[0], "obs": "grade 2026"},
    ]
    cob_js = {k: ([f"{v[0]:%Y-%m-%d}", f"{v[1]:%Y-%m-%d}"] if v else None) for k, v in cob.items()}

    saida = {
        "gerado_em": dt.datetime.now().strftime("%d/%m/%Y %H:%M"),
        "copia_em": copia.strftime("%d/%m/%Y %H:%M"),
        "ref": f"{ref:%d/%m/%Y}",
        "ref_iso": ref.isoformat(),
        "feriados_no_periodo": [f"{d:%d/%m}" for d in sorted(feriados) if periodos[0]["ini"] <= d <= periodos[-1]["fim"]],
        "areas": AREAS,
        "indicadores": [{"id": i, "rotulo": r, "cad": c, "n": n, "publico": pb, "fonte": fo, "marca": mk}
                        for i, r, c, n, pb, fo, mk in INDICADORES],
        "pessoas": lista_pessoas,
        "sem_linha_justificativa": len(sem_linha_just),
        "periodos": [{**{k: v for k, v in pr.items() if k not in ("ini", "fim")},
                      "ini": pr["ini"].isoformat(), "fim": pr["fim"].isoformat()} for pr in periodos],
        "celulas": celulas, "resumo": resumo, "aderencia": aderencia, "contagens": contagens,
        "fontes": fontes, "cobertura": cob_js,
    }
    txt = ("// GERADO por gera_dados.py a partir das cópias locais (dados internos EMPRESAX — não sai da máquina, fora do Git).\n"
           "window.DADOS = " + json.dumps(saida, ensure_ascii=False, separators=(",", ":")) + ";\n")
    (AQUI / "dados.js").write_text(txt, encoding="utf-8")

    # conferência rápida (mesmos números que a tela mostra)
    for pid in ("M2026-02", "S2026-09", "S2026-10"):
        r = resumo.get(f"{pid}|Todas")
        if not r:
            continue
        print(pid, r, "dias úteis:", next(x["du"] for x in periodos if x["id"] == pid))
        for x in aderencia[f"{pid}|Todas"]:
            print("   ", x)
    print("cobertura:", {k: v for k, v in cob_js.items()})
    print("pessoas sem linha na grade de justificativas:", len(sem_linha_just))
    print("gravado:", AQUI / "dados.js")


if __name__ == "__main__":
    main()
