"""Réplica independente do modelo Power BI sobre a PLANILHA DE COLETA (stdlib, sem openpyxl).

Uso:  python -I qualidade/scripts/reconcilia_coleta.py ["coleta/Contratada-A - Fechamento Mensal.xlsx"] [--md]
Aplica as MESMAS regras das consultas M e das medidas DAX (pbi/CentralContratada-A.SemanticModel):
  - lê as tabelas nomeadas; Hist_X + X nesta ordem; trava de cabeçalhos (falta = erro);
  - texto aparado (NBSP, caracteres de controle); chaves em maiúsculas; linha sem chave descartada;
  - Fechamento como texto "AAAA-MM" ou data -> "AAAA-MM" (inválido -> vazio);
  - por chave vale a ÚLTIMA linha (correção);
  - Execução recebe da Programacao: contrato, tag, serviço, tipo, término e custo previstos;
  - custo previsto só conta na linha com custo real lançado (premissa P3); custo adicional = MAX(0, real - previsto);
  - variação em dias = término realizado - término previsto (com hora); atrasado > 0, no prazo = 0, adiantado < 0 (P2);
  - R15 (v2, 30/11/2026): frentes em FRENTES_FORA (= consulta M Frentes_Fora, hoje SOI) saem do cadastro de contratos
    e de tags; lançamentos dos contratos dessas frentes saem das fatos (Contratos_Fora). As tabelas do SOI não são lidas.
Uso extra: --sem-hj simula também a saída do Hidrojato (não é o modelo; só para a pergunta ao usuário).
Saída: tabelas de referência no terminal (--md: em Markdown, para colar em qualidade/referencia-validacao.md).
Regra mudou no modelo -> mude aqui no mesmo passo (e em qualidade/regras/regras.md).
"""
import datetime as dt
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from xlsx_tabelas import ler_tabelas  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parents[2]
PADRAO = RAIZ / "coleta" / "Contratada-A - Fechamento Mensal.xlsx"
EPOCA = dt.datetime(1899, 12, 30)
FRENTES_FORA = ("SOI",)  # = expressão M Frentes_Fora (usuário 30/11/2026)

# Trava de cabeçalhos: IGUAL à das consultas M (Fonte_Tabela / Fonte_Lancamentos).
OBRIG = {
    "Execucao": ["Fechamento", "ID_Programacao", "Início realizado", "Término realizado", "Custo real (R$)", "Origem"],
    "Fech_TT": ["Fechamento", "Tag", "ID_Contrato", "Tubos trocados (und)", "Origem"],
    "Fech_HJ": ["Fechamento", "Equipamento / equipe", "ID_Contrato", "Horas trabalhadas", "Horas disponíveis", "Origem"],
    "Medicao": ["Fechamento", "ID_Contrato", "Valor medido (R$)", "Origem"],
    "Contratos": ["ID_Contrato", "Frente", "Fornecedor", "Recurso", "Valor_OC_R$", "Inicio_Vigencia", "Fim_Vigencia"],
    "Tags": ["Tag", "Frente", "Area", "Tipo_Tag"],
    "Equipamentos": ["Equipamento", "ID_Contrato"],
    "Programacao": ["ID_Programacao", "ID_Contrato", "Tag", "Periodo_Previsto", "Termino_Previsto"],
    "Metas": ["Periodo_Fech", "ID_Contrato", "Indicador", "Meta", "Fonte_Meta"],
}
HIST = {"Execucao": "Hist_Execucao", "Fech_TT": "Hist_TT", "Fech_HJ": "Hist_HJ", "Medicao": "Hist_Medicao"}


# ------------------------------------------------------------------ limpeza (= funções fn* do M)
def txt(v):
    if v is None:
        return None
    s = str(v) if not isinstance(v, float) else (str(int(v)) if v.is_integer() else str(v))
    s = "".join(ch for ch in s.replace(" ", " ") if ord(ch) >= 32).strip()
    return s or None


def chave(v):
    s = txt(v)
    return s.upper() if s else None


def num(v):
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = txt(v)
    if s is None:
        return None
    try:
        return float(s.replace(".", "").replace(",", ".")) if "," in s else float(s)
    except ValueError:
        return None


def data_hora(v):
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return EPOCA + dt.timedelta(days=float(v))
    s = txt(v)
    for f in ("%d/%m/%Y %H:%M", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y"):
        try:
            return dt.datetime.strptime(s, f)
        except (TypeError, ValueError):
            pass
    return None


def periodo(v):
    """'2026-11', '2026/11', '11/2026', data ou número de série -> 'AAAA-MM'; senão None."""
    if v is None or isinstance(v, bool):
        return None
    am = None
    if isinstance(v, (int, float)):
        d = EPOCA + dt.timedelta(days=float(v))
        am = (d.year, d.month)
    else:
        s = txt(v)
        if s is None:
            return None
        p = s.replace("/", "-").split("-")
        try:
            if len(p) == 2:
                am = (int(p[0]), int(p[1])) if len(p[0]) == 4 else (int(p[1]), int(p[0]))
            else:
                d = dt.datetime.strptime(s, "%d/%m/%Y")
                am = (d.year, d.month)
        except ValueError:
            return None
    if am and am[0] >= 2000 and 1 <= am[1] <= 12:
        return f"{am[0]:04d}-{am[1]:02d}"
    return None


def situacao(var_dias, tem_termino_real=True, tem_previsto=True):
    """R10 (P2): > 0 atrasado; = 0 no prazo; < 0 adiantado; sem término realizado = em aberto."""
    if not tem_termino_real:
        return "Em aberto"
    if not tem_previsto or var_dias is None:
        return "Sem previsto"
    return "Atrasado" if var_dias > 0 else "No prazo" if var_dias == 0 else "Adiantado"


def custos(real, previsto):
    """R09 (P3): (previsto contado, adicional). Previsto só conta com custo real; adicional = MAX(0, real - previsto)."""
    prev = previsto if real is not None else None
    adic = max(0.0, real - prev) if real is not None and prev is not None else None
    return prev, adic


def periodo_do_dia(d):
    """R14: fechamento de 21 a 20; rótulo = mês do dia 20 (dia > 20 já é o mês seguinte)."""
    y, m = (d.year, d.month)
    if d.day > 20:
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return f"{y:04d}-{m:02d}"


# ------------------------------------------------------------------ carga (= consultas M)
def travar(nome, cols):
    falta = [c for c in OBRIG[nome] if c not in cols]
    if falta:
        sys.exit(f"ColunasObrigatorias: tabela {nome} sem {', '.join(falta)}")


def lancamentos(t, nome, chaves, fora=()):
    """Hist + visível, nesta ordem; descarta linha sem chave e linha de contrato em `fora` (R15); vale a última por chave."""
    linhas = []
    for tab in (HIST[nome], nome):
        travar(nome, t[tab]["colunas"])
        linhas += t[tab]["linhas"]
    ult = {}
    for i, l in enumerate(linhas):
        l = dict(l, _per=periodo(l.get("Fechamento")), _ordem=i)
        k = tuple((l["_per"] if c == "Fechamento" else chave(l.get(c))) for c in chaves)
        if any(chave(l.get(c)) is None for c in chaves if c != "Fechamento"):
            continue  # linha sem a chave = vazia; fechamento inválido fica com período vazio (medida Aviso)
        if "ID_Contrato" in l and chave(l.get("ID_Contrato")) in fora:
            continue  # R15: contrato de frente fora do painel (= fnLancamentos)
        ult[k] = l
    return sorted(ult.values(), key=lambda x: x["_ordem"])


def cadastro(t, nome, k):
    travar(nome, t[nome]["colunas"])
    linhas = [l for l in t[nome]["linhas"] if chave(l.get(k)) is not None]
    vistas = [chave(l[k]) for l in linhas]
    dup = sorted({x for x in vistas if vistas.count(x) > 1})
    if dup:
        sys.exit(f"{nome}: chave duplicada {dup}")
    return linhas


def contratos_fora(contratos, frentes_fora):
    """R15: IDs (maiúsculas) dos contratos cujas frentes estão fora do painel (= consulta M Contratos_Fora)."""
    ff = {chave(f) for f in frentes_fora}
    return {chave(c["ID_Contrato"]) for c in contratos if chave(c.get("Frente")) in ff}


def carregar(caminho, frentes_fora=FRENTES_FORA):
    t = ler_tabelas(caminho)
    ff = {chave(f) for f in frentes_fora}
    todos = cadastro(t, "Contratos", "ID_Contrato")
    fora = contratos_fora(todos, frentes_fora)
    contratos = [c for c in todos if chave(c.get("Frente")) not in ff]
    tags = [x for x in cadastro(t, "Tags", "Tag") if chave(x.get("Frente")) not in ff]
    equip = cadastro(t, "Equipamentos", "Equipamento")
    prog = {chave(p["ID_Programacao"]): p for p in cadastro(t, "Programacao", "ID_Programacao")}
    travar("Metas", t["Metas"]["colunas"])
    metas = [m for m in t["Metas"]["linhas"] if chave(m.get("ID_Contrato")) and txt(m.get("Indicador"))]
    ks = [(periodo(m.get("Periodo_Fech")), chave(m["ID_Contrato"]), txt(m["Indicador"])) for m in metas]
    if len(ks) != len(set(ks)):
        sys.exit("Metas: chave duplicada (Periodo_Fech + ID_Contrato + Indicador)")
    metas = [m for m in metas if chave(m["ID_Contrato"]) not in fora]
    exe = []
    for l in lancamentos(t, "Execucao", ["Fechamento", "ID_Programacao"]):
        p = prog.get(chave(l["ID_Programacao"]), {})
        if chave(p.get("ID_Contrato")) in fora:
            continue  # R15 (= Fato_Execucao, depois da junção com a Programacao)
        real, prev = num(l.get("Custo real (R$)")), num(p.get("Custo_Previsto"))
        tr, tp = data_hora(l.get("Término realizado")), data_hora(p.get("Termino_Previsto"))
        var = round((tr - tp).total_seconds() / 86400, 4) if tr and tp else None
        cprev, cadic = custos(real, prev)
        exe.append({"per": l["_per"], "id": chave(l["ID_Programacao"]), "contrato": chave(p.get("ID_Contrato")),
                    "tag": chave(p.get("Tag")), "servico": txt(p.get("Servico")),
                    "tipo": txt(p.get("Tipo")), "custo_real": real, "custo_prev": cprev, "custo_adic": cadic,
                    "var_dias": var, "situacao": situacao(var, tr is not None, tp is not None),
                    "var_dias_calend": (tr.date() - tp.date()).days if tr and tp else None,
                    "imp_mon": num(l.get("Impacto Contratada-A (h)")), "imp_alu": num(l.get("Impacto EmpresaX (h)")),
                    "just": txt(l.get("Justificativa")), "concluido": tr is not None, "termino_real": tr})
    tt = [{"per": l["_per"], "contrato": chave(l["ID_Contrato"]), "tag": chave(l["Tag"]),
           "tubos": num(l.get("Tubos trocados (und)")), "just": txt(l.get("Justificativa"))}
          for l in lancamentos(t, "Fech_TT", ["Fechamento", "ID_Contrato", "Tag"], fora)]
    hj = [{"per": l["_per"], "contrato": chave(l["ID_Contrato"]), "equip": chave(l["Equipamento / equipe"]),
           "trab": num(l.get("Horas trabalhadas")), "disp": num(l.get("Horas disponíveis")),
           "just": txt(l.get("Justificativa"))}
          for l in lancamentos(t, "Fech_HJ", ["Fechamento", "ID_Contrato", "Equipamento / equipe"], fora)]         if "HIDROJATO" not in ff else []
    med = [{"per": l["_per"], "contrato": chave(l["ID_Contrato"]), "valor": num(l.get("Valor medido (R$)")),
            "pas": num(l.get("PAS (%)"))}
           for l in lancamentos(t, "Medicao", ["Fechamento", "ID_Contrato"], fora)]
    return {"contratos": contratos, "tags": tags, "equip": equip, "metas": metas, "fora": sorted(fora),
            "exe": exe, "tt": tt, "hj": hj, "med": med}


# ------------------------------------------------------------------ medidas (= DAX)
def soma(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) if xs else None


def br(v, casas=2):
    if v is None:
        return "(vazio)"
    s = f"{v:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def relatorio(d, md=False):
    out = []
    linha = (lambda *c: out.append("| " + " | ".join(str(x) for x in c) + " |")) if md else \
        (lambda *c: out.append("  ".join(str(x) for x in c)))
    # Saldo por contrato (sem filtro de período = medição acumulada inteira)
    out.append("Saldo por contrato (sem filtro de período)")
    linha("Contrato", "Valor da OC", "Medido acumulado", "Saldo", "% consumido", "Meses com medição", "HH contratadas")
    if md:
        out.append("|---|---:|---:|---:|---:|---|---:|")
    tot_oc = tot_med = 0.0
    for c in d["contratos"]:
        k = chave(c["ID_Contrato"])
        oc = num(c.get("Valor_OC_R$"))
        meds = [m for m in d["med"] if m["contrato"] == k and m["valor"] is not None]
        acum = soma(m["valor"] for m in meds) or 0.0
        pers = sorted(m["per"] for m in meds)
        tot_oc += oc or 0
        tot_med += acum
        linha(k, br(oc), br(acum), br(oc - acum), br(100 * acum / oc, 1) + "%",
              f"{pers[0]} a {pers[-1]} ({len(pers)})" if pers else "-", br(num(c.get("HH_Contratadas")), 0))
    linha("Total", br(tot_oc), br(tot_med), br(tot_oc - tot_med), br(100 * tot_med / tot_oc, 1) + "%", "", "")
    out.append("")
    e = d["exe"]
    out.append(f"Execução: {len(e)} linhas (fechamento x serviço), {sum(x['concluido'] for x in e)} concluídas")
    cp, cr, ca = soma(x["custo_prev"] for x in e), soma(x["custo_real"] for x in e), soma(x["custo_adic"] for x in e)
    out.append(f"  Custo previsto {br(cp)} | custo real {br(cr)} | variação (real - previsto) {br(cr - cp)} | "
               f"custo adicional {br(ca)}")
    out.append(f"  Impacto Contratada-A {br(soma(x['imp_mon'] for x in e))} h | Impacto EmpresaX {br(soma(x['imp_alu'] for x in e))} h")
    sit = {s: sum(1 for x in e if x["situacao"] == s) for s in ("Atrasado", "No prazo", "Adiantado")}
    vs = [x["var_dias"] for x in e if x["var_dias"] is not None]
    out.append(f"  Prazo (com hora, P2): atrasados {sit['Atrasado']} | no prazo {sit['No prazo']} | adiantados "
               f"{sit['Adiantado']} | variação média {br(sum(vs) / len(vs), 2) if vs else '-'} dias")
    cal = [x["var_dias_calend"] for x in e if x["var_dias_calend"] is not None]
    out.append(f"  (só conferência, por dia de calendário: atrasados {sum(1 for v in cal if v > 0)} | no prazo "
               f"{sum(1 for v in cal if v == 0)} | adiantados {sum(1 for v in cal if v < 0)})")
    out.append(f"  Justificativas preenchidas: {sum(1 for x in e if x['just'])}")
    pers = sorted({x["per"] for x in e})
    out.append("  Por fechamento: " + " · ".join(
        f"{p}: {sum(1 for x in e if x['per'] == p)} serv., atras. {sum(1 for x in e if x['per'] == p and x['situacao'] == 'Atrasado')}, "
        f"adic. R$ {br(soma(x['custo_adic'] for x in e if x['per'] == p))}" for p in pers))
    por_tipo = {}
    for x in e:
        por_tipo.setdefault(x["tipo"], []).append(x)
    out.append("  Por tipo: " + " · ".join(f"{k}: {len(v)} serv., previsto {br(soma(i['custo_prev'] for i in v))}, "
                                           f"real {br(soma(i['custo_real'] for i in v))}, adicional {br(soma(i['custo_adic'] for i in v))}"
                                           for k, v in sorted(por_tipo.items(), key=lambda kv: str(kv[0]))))
    out.append("")
    tub = soma(x["tubos"] for x in d["tt"])
    meta_tt = soma(num(m.get("Meta")) for m in d["metas"] if txt(m.get("Indicador")) == "Tubos trocados")
    out.append(f"Troca de tubos: {len(d['tt'])} linhas, tubos {br(tub, 0)}, meta cadastrada {br(meta_tt, 0)} "
               f"(períodos: {sorted({periodo(m['Periodo_Fech']) for m in d['metas']})}), justificativas {sum(1 for x in d['tt'] if x['just'])}")
    tr, dp = soma(x["trab"] for x in d["hj"]), soma(x["disp"] for x in d["hj"])
    out.append(f"Hidrojato: {len(d['hj'])} linhas, horas trabalhadas {br(tr, 1)}, disponíveis {br(dp, 1)}, "
               f"disponibilidade {br(100 * tr / dp, 1) + '%' if tr is not None and dp else '(vazio)'}, "
               f"equipamentos cadastrados {len(d['equip'])}")
    out.append(f"Fora do painel (R15): contratos {', '.join(d['fora']) or '-'} (tabelas do SOI não são lidas)")
    pas = [m["pas"] for m in d["med"] if m["pas"] is not None]
    out.append(f"PAS: {len(pas)} valores preenchidos, média {br(100 * sum(pas) / len(pas), 1) + '%' if pas else '(vazio)'}")
    out.append(f"Medição: {len(d['med'])} linhas após a regra 'vale a última', {sum(1 for m in d['med'] if m['valor'] is not None)} com valor")
    tags = {chave(t["Tag"]) for t in d["tags"]}
    orf = sorted({x["tag"] for x in d["exe"] + d["tt"] if x["tag"] and x["tag"] not in tags})
    sem_prog = sum(1 for x in d["exe"] if x["contrato"] is None)
    sem_per = sum(1 for k in ("exe", "tt", "hj", "med") for x in d[k] if x["per"] is None)
    out.append(f"Conferência: tags sem cadastro {orf or 0} | execução sem programação {sem_prog} | fechamento inválido {sem_per}")
    out.append("")
    out.append("Por tag (Dim_Tag filtrando Fato_Execucao e Fato_TT; só tags com lançamento), ordenado por custo adicional")
    linha("Tag", "Frente", "Área", "Serv.", "Concl.", "Atras.", "No prazo", "Adiant.", "Em aberto", "Var. dias (média)",
          "Custo previsto", "Custo real", "Variação de custo", "Custo adicional", "Imp. Contratada-A h", "Imp. EmpresaX h",
          "Justif.", "Último término", "Último fech.", "Tubos")
    if md:
        out.append("|" + "|".join(["---"] * 3 + ["---:"] * 17) + "|")
    for r in por_tag(d):
        linha(r["tag"], r["frente"], r["area"], *(v if v is not None else "(vazio)" for v in (
              r["serv"], r["concl"], r["atras"], r["prazo"], r["adiant"], r["aberto"])),
              br(r["var_media"], 2), br(r["prev"]), br(r["real"]), br(r["var_custo"]), br(r["adic"]),
              br(r["imp_mon"], 1), br(r["imp_alu"], 1), r["just"] if r["just"] is not None else "(vazio)",
              r["ult_termino"].strftime("%d/%m/%Y %H:%M") if r["ult_termino"] else "(vazio)",
              r["ult_fech"] or "(vazio)", br(r["tubos"], 0))
    return "\n".join(out)


MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def rotulo(per):
    return f"{MESES[int(per[5:]) - 1]}/{per[:4]}" if per else None


def por_tag(d, periodos=None):
    """Medidas por tag (= DAX com filtro em Dim_Tag[Tag]); `periodos` = filtro opcional de fechamento (conjunto AAAA-MM).
    Contagens sem linha = vazio (COUNTROWS em branco), como no DAX."""
    cad = {chave(t["Tag"]): t for t in d["tags"]}

    def sel(x):
        return periodos is None or x["per"] in periodos

    tags = sorted({x["tag"] for x in d["exe"] + d["tt"] if x["tag"] in cad and sel(x)})
    linhas = []
    for k in tags:
        e = [x for x in d["exe"] if x["tag"] == k and sel(x)]
        t = [x for x in d["tt"] if x["tag"] == k and sel(x)]
        vs = [x["var_dias"] for x in e if x["var_dias"] is not None]
        prev, real = soma(x["custo_prev"] for x in e), soma(x["custo_real"] for x in e)
        trs = [x["termino_real"] for x in e if x["termino_real"]]
        pers = [x["per"] for x in e + t if x["per"]]
        sit = [x["situacao"] for x in e]
        linhas.append({
            "tag": txt(cad[k]["Tag"]), "frente": txt(cad[k].get("Frente")), "area": txt(cad[k].get("Area")),
            "serv": len(e) or None, "concl": sum(1 for x in e if x["concluido"]) or None,
            "atras": sit.count("Atrasado") or None, "prazo": sit.count("No prazo") or None,
            "adiant": sit.count("Adiantado") or None, "aberto": sit.count("Em aberto") or None,
            "var_media": sum(vs) / len(vs) if vs else None, "prev": prev, "real": real,
            "var_custo": None if real is None and prev is None else (real or 0) - (prev or 0),
            "adic": soma(x["custo_adic"] for x in e), "imp_mon": soma(x["imp_mon"] for x in e),
            "imp_alu": soma(x["imp_alu"] for x in e),
            "just": sum(1 for x in e + t if x["just"]) or None,
            "ult_termino": max(trs) if trs else None, "ult_fech": rotulo(max(pers)) if pers else None,
            "tubos": soma(x["tubos"] for x in t)})
    return sorted(linhas, key=lambda r: (-(r["adic"] or 0), r["tag"]))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    caminho = pathlib.Path(args[0]) if args else PADRAO
    print(f"Arquivo: {caminho.name} (modificado em {dt.datetime.fromtimestamp(caminho.stat().st_mtime):%d/%m/%Y %H:%M})")
    ff = FRENTES_FORA + (("Hidrojato",) if "--sem-hj" in sys.argv else ())
    print(f"Frentes fora: {', '.join(ff)}")
    print(relatorio(carregar(caminho, ff), md="--md" in sys.argv))
