"""Reconciliação "Gerenciamento da Rotina": calcula direto nas bases locais o que o painel DEVE mostrar.

Uso:
    python -I qualidade/scripts/reconcilia_rotina.py --data 2026-11-30
    python -I qualidade/scripts/reconcilia_rotina.py --data 2026-11-30 --semana 2026-11-23 --dia 2026-11-27 \
        --modelo _backup/SemanticModel-2026-12-02/definition --saida qualidade/relatorios/reconciliacao-2026-11.md

- --data   data de referência (padrão: hoje). Define o mês analisado e o corte (registros com data > ref saem).
- --semana qualquer data da semana a conferir (padrão: última semana seg–dom completa antes da referência).
           O painel só seleciona "Semana do Mês" (S1..S6 dentro do mês): o script usa o rótulo S da data informada.
- --dia    dia a conferir (padrão: último dia útil seg–sex não feriado antes da referência).
- --modelo pasta definition/ do modelo semântico de referência (padrão: backup intacto de 02/12/2026).

Regras de cálculo: qualidade/scripts/regras_rotina.py (mesmas regras do catálogo qualidade/regras/regras.md).
Só biblioteca padrão. Leitores: xlsx_lite.py e xls_lite.py. Somente leitura nas bases.
"""
import argparse
import base64
import collections
import datetime as dt
import json
import re
import sys
import zlib
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from xlsx_lite import ler_xlsx  # noqa: E402
from xls_lite import ler_planilha, detectar_formato  # noqa: E402
import regras_rotina as R  # noqa: E402

RAIZ = AQUI.parents[1]
MODELO_PADRAO = RAIZ / "_backup" / "SemanticModel-2026-12-02" / "definition"
RELATORIO_PBIP = RAIZ / "ProjetoPbipGR" / "Gerenciamento da Rotina.Report" / "definition"
BASES = RAIZ / "contextocorporativo" / "Bases"
JUSTIF = RAIZ / "contextocorporativo" / "DMS e planejamento" / "Gerenciamento da Rotina.xlsx"

ARQ = {
    "dds": BASES / "Controle de DDS.xlsx",
    "insp": BASES / "Inspeção de Atividades.xlsx",
    "ccfv": BASES / "safetyincidentselfreport (51).xls",
    "notpare": BASES / "PARE e NOTIFICAÇÃO .xlsx",
    "inova": BASES / "REPORT_INOVEMPRESAX_-_CADASTRO_DE_INICIATIVAS_-_01-01-2026..30-11-2026.xlsx",
    "trein": BASES / "Tabela de Treinamentos Vencidos ou Perto do Vencimento.xlsx",
    "ferias": BASES / "Controle de férias PC&S 2026.xlsx",
    "justif": JUSTIF,
}
CCFV_TIPO = "CCFV - Critical Control Field Verification"
GESTORES_TREIN = {"Monteiro, Fabrício Augusto Moraes", "Arruda, Celina R.S.", "Rezende, Rodolfo Fontes"}
MESES_PT = {m: i + 1 for i, m in enumerate("jan fev mar abr mai jun jul ago set out nov dez".split())}
NOME_MES = {v: k for k, v in MESES_PT.items()}
HS_MODELO = ["DDS", "ATP", "AST", "RISCO CRÍTICO", "CCFV"]


# ============================================================== utilitários
def serial(x):
    """Número de série do Excel -> date (parte inteira)."""
    if isinstance(x, (int, float)) and x > 1:
        return dt.date(1899, 12, 30) + dt.timedelta(days=int(x))
    if isinstance(x, str):
        m = re.match(r"(\d{4})-(\d{2})-(\d{2})", x.strip())
        if m:
            return dt.date(int(m[1]), int(m[2]), int(m[3]))
    return None


def hora(x):
    return (x - int(x)) * 24 if isinstance(x, float) else 0.0


def data_pt(txt):
    """'12/nov/26' -> date (formato da coluna 'Dia, Mês e Ano' do Treinamento)."""
    if not isinstance(txt, str):
        return serial(txt)
    m = re.match(r"(\d{1,2})/([a-zç]{3})/(\d{2,4})$", txt.strip().lower())
    if not m or m[2] not in MESES_PT:
        return None
    a = int(m[3])
    return dt.date(a + 2000 if a < 100 else a, MESES_PT[m[2]], int(m[1]))


def n(v, casas=2):
    """Número no formato pt-BR; None = BLANK ('—')."""
    if v is None:
        return "—"
    if isinstance(v, float) and v != v:
        return "NaN"
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return f"{v:.{casas}f}".replace(".", ",")


def pct(v):
    if v is None:
        return "—"
    if isinstance(v, float) and (v != v or v in (float("inf"), float("-inf"))):
        return "∞" if v == float("inf") else ("NaN" if v != v else "-∞")
    return f"{v * 100 + 0.0:.1f}%".replace(".", ",").replace("-0,0%", "0,0%")


def cabecalho(linhas, nome):
    for i, l in enumerate(linhas[:10]):
        if nome in l:
            return i, {c: j for j, c in enumerate(l) if c is not None}
    raise KeyError(f"coluna {nome!r} não encontrada")


def tabela_md(cols, linhas):
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" if i < 2 else "---:" for i in range(len(cols))) + "|"]
    out += ["| " + " | ".join(str(c) for c in l) + " |" for l in linhas]
    return "\n".join(out)


# ============================================================== modelo (TMDL)
def decodifica_tabela(tmdl):
    t = tmdl.read_text(encoding="utf-8")
    b = re.search(r'Binary\.FromText\("([^"]+)"', t).group(1)
    return json.loads(zlib.decompress(base64.b64decode(b), -15))


def carrega_pessoas(modelo):
    linhas = decodifica_tabela(modelo / "tables" / "dResponsavel.tmdl")
    pessoas = []
    for nome, area, funcao, email, login, visao, mid, emp in linhas:
        if not R.no_cadastro_m(nome):
            continue
        email = (email or "-").lower()  # "" -> "-" e Text.Lower
        pessoas.append({"nome": nome, "area": area, "funcao": funcao, "email": email,
                        "id": mid, "empresa": emp, "just": []})
    return pessoas


def ano_do_modelo(modelo):
    t = (modelo / "tables" / "DDS.tmdl").read_text(encoding="utf-8")
    m = re.search(r"\[Ano\] = (\d{4})", t)
    return int(m.group(1)) if m else 2026


def feriados_do_modelo(modelo):
    t = (modelo / "tables" / "Feriados.tmdl").read_text(encoding="utf-8")
    return {dt.date(int(a), int(m), int(d)) for a, m, d in re.findall(r"#date\((\d{4}), (\d{1,2}), (\d{1,2})\)", t)}


# ============================================================== escopos de página (relatório)
def _condicoes(filtros):
    cond = []
    for f in filtros:
        if "filter" not in f:
            continue
        col = f["field"].get("Column", {})
        ent = col.get("Expression", {}).get("SourceRef", {}).get("Entity")
        prop = col.get("Property")
        w = json.dumps(f["filter"].get("Where", []), ensure_ascii=False)
        vals = [None if v == "null" else v.strip("'") for v in re.findall(r'"Value": "([^"]+)"', w)]
        if prop in ("Nome", "Função", "EMPRESA") and (ent in (None, "dResponsavel")):
            cond.append((prop, '"Not"' in w, set(vals)))
    return cond


def escopos_relatorio(pbip=RELATORIO_PBIP):
    """{pagina: condições} a partir de report.json + page.json (+ filtros da matriz principal)."""
    rep = json.loads((pbip / "report.json").read_text(encoding="utf-8"))
    base = _condicoes(rep.get("filterConfig", {}).get("filters", []))
    escopos = {}
    for pg in (pbip / "pages").glob("*/page.json"):
        d = json.loads(pg.read_text(encoding="utf-8"))
        cond = base + _condicoes(d.get("filterConfig", {}).get("filters", []))
        escopos[d["displayName"]] = cond
        for v in (pg.parent / "visuals").glob("*/visual.json"):
            dv = json.loads(v.read_text(encoding="utf-8"))
            tipo = dv.get("visual", {}).get("visualType")
            vc = _condicoes(dv.get("filterConfig", {}).get("filters", []))
            if vc and tipo in ("pivotTable", "gauge"):
                chave = f"{d['displayName']}|{tipo}"
                escopos.setdefault(chave, cond + vc)
    return escopos


def no_escopo(p, cond):
    campo = {"Nome": p["nome"], "Função": p["funcao"], "EMPRESA": p["empresa"]}
    for prop, negado, vals in cond:
        dentro = campo[prop] in vals
        if dentro == negado:
            return False
    return True


# ============================================================== bases
def le_bases(pessoas, ano, ref, avisos):
    emails = {p["email"] for p in pessoas}
    por_email = {p["email"]: p for p in pessoas}
    ids = {p["id"]: p for p in pessoas if p["id"]}
    fatos = collections.defaultdict(list)  # tipo -> [(pessoa_nome, data, extra)]
    todas = collections.defaultdict(list)  # tipo -> datas de TODAS as linhas (cobertura da cópia)

    def manter(tab, d):
        return d is not None and R.mantem_por_ano(tab, d) and d <= ref

    # DDS (lista) — relacionamento sem caixa
    bd = ler_xlsx(ARQ["dds"])["BD"]
    i, h = cabecalho(bd, "DATA DO DDS")
    for l in bd[i + 1:]:
        e = R.vincula_relacionamento(l[h["Created By.email"]], emails)
        d = serial(l[h["DATA DO DDS"]])
        todas["dds"].append(d)
        if e and manter("DDS", d):
            fatos["dds"].append((por_email[e]["nome"], d, hora(l[h["DATA DO DDS"]])))
    # Inspeção (data = DATA DA INSPECAO)
    ia = ler_xlsx(ARQ["insp"])["Inspeção de Atividades"]
    i, h = cabecalho(ia, "DATA DA INSPECAO")
    for l in ia[i + 1:]:
        e = R.vincula_relacionamento(l[h["Created By.email"]], emails)
        d = serial(l[h["DATA DA INSPECAO"]])
        todas["insp"].append(d)
        if e and manter("InspeçãodeAtividades", d):
            rc = (l[h["RISCO CRÍTICO IDENTIFICADO"]] or "").strip().upper()
            fatos["insp"].append((por_email[e]["nome"], d, hora(l[h["DATA DA INSPECAO"]])))
            if rc == "SIM":
                fatos["insp_rc_sim"].append((por_email[e]["nome"], d, None))
            if rc in ("SIM", "NÃO", "NA"):
                fatos["insp_rc_preench"].append((por_email[e]["nome"], d, None))
    # CCFV (.xls)
    avisos.append(f"CCFV: arquivo `{ARQ['ccfv'].name}` lido como **{detectar_formato(ARQ['ccfv'])}** (OLE2/BIFF8) pelo xls_lite.py.")
    cc = ler_planilha(ARQ["ccfv"])
    cc = next(iter(cc.values()))
    i, h = cabecalho(cc, "Event Report Type")
    for l in cc[i + 1:]:
        if l[h["Event Report Type"]] != CCFV_TIPO:
            continue
        e = R.vincula_ccfv(l[h["CreatedBy"]], emails)
        d = serial(l[h["DateOccurred"]])
        todas["ccfv"].append(d)
        if e and manter("CCFV", d):
            fatos["ccfv"].append((por_email[e]["nome"], d, None))
    # Inova (Sheet1; linha 'Formulário' sai; cabeçalho = linha seguinte)
    sh = ler_xlsx(ARQ["inova"])["Sheet1"]
    corpo = [l for l in sh if l[0] != "Formulário"]
    h = {c: j for j, c in enumerate(corpo[0]) if c is not None}
    for l in corpo[1:]:
        if not R.inova_mantem_status(l[h["Status"]]):
            continue
        e = R.vincula_inova(l[h["Remetente"]], emails)
        d = serial(l[h["Data Envio"]])
        todas["inova"].append(d)
        if e and d and d <= ref:
            fatos["inova"].append((por_email[e]["nome"], d, l[h["Data Envio"]]))
    # Notificação / PARE (Export; data = 'Data' — o modelo usa 'Start time', ausente no export)
    ex = ler_xlsx(ARQ["notpare"])["Export"]
    i, h = cabecalho(ex, "Ferramenta")
    datas_np = []
    for l in ex[i + 1:]:
        f = l[h["Ferramenta"]]
        if f not in ("Notificação de Perigo", "PARE", "Pare"):
            continue
        idv = l[h["ID"]]
        idv = str(int(idv)) if isinstance(idv, float) else (str(idv).strip() if idv else None)
        d = serial(l[h["Data"]])
        datas_np.append(d)
        todas["notpare"].append(d)
        p = ids.get(R.vincula_matricula(idv, ids))
        if p and manter("notificacao/pare", d):
            tipo = "notif" if R.conta_ferramenta([f], "Notificação de Perigo") else "pare"
            fatos[tipo].append((p["nome"], d, None))
    datas_np = [d for d in datas_np if d]
    cobertura_np = (min(datas_np), max(datas_np)) if datas_np else (None, None)
    # Justificativas (grade pessoa x dia; cabeçalho de data em número de série)
    gj = ler_xlsx(ARQ["justif"])
    grade = next(iter(gj.values()))
    i, h = cabecalho(grade, "Email")
    cab = grade[i]
    for l in grade[i + 1:]:
        e = R.vincula_relacionamento(l[h["Email"]], emails)
        if not e:
            if any(x is not None for x in l[h["Email"] + 1:]):
                avisos.append(f"Justificativa: e-mail {l[h['Email']]!r} fora do cadastro (linha ignorada pelo filtro de relatório).")
            continue
        linha = {serial(cab[j]): l[j] for j in range(h["Email"] + 1, len(cab)) if serial(cab[j])}
        for d, v in R.justificativas_unpivot(linha):
            por_email[e]["just"].append(d)
    for k, v in todas.items():
        v = [d for d in v if d]
        if v:
            COB[k] = (min(v), max(v))
    return fatos, cobertura_np


# ============================================================== cobertura das cópias locais
COB = {}  # tipo -> (menor data, maior data) de todas as linhas da cópia
DEP = {"DDS": ["dds"], "ATP": ["insp", "ccfv"], "AST": ["insp", "ccfv"], "RISCO CRÍTICO": ["insp", "ccfv"],
       "CCFV": ["ccfv"], "Inova / Atitude": ["inova"], "TEMPOS E MOV.": ["tm"], "NOTIFCAÇÃO": ["notpare"], "PARE": ["notpare"]}
DEP_NORMA = {"ATP": ["atp"], "AST": ["insp"], "RISCO CRÍTICO": ["insp"], "CCFV": ["ccfv"]}


def coberto(tipo, periodo):
    c = COB.get(tipo)
    return bool(c) and c[0] <= min(periodo) and c[1] >= max(periodo)


def faltam(ind, periodo, norma=False):
    return [t for t in (DEP_NORMA if norma else DEP)[ind] if not coberto(t, periodo)]


def real_fmt(ind, c, periodo, norma=False):
    """(valor ou None, texto). None = a cópia local não cobre o período (não é zero)."""
    f = faltam(ind, periodo, norma)
    if not f:
        return realizado(ind, c, norma), str(realizado(ind, c, norma))
    if not norma and f == ["insp"] and ind in ("ATP", "AST", "RISCO CRÍTICO"):
        return None, f"{c.get('ccfv', 0)} + Insp.¹"
    return None, "s/ base¹"


# ============================================================== cálculo por período
def contagens(fatos, nome, periodo):
    ps = set(periodo)
    return {k: sum(1 for nm, d, _ in v if nm == nome and d in ps) for k, v in fatos.items()}


def just_no(p, periodo):
    ps = set(periodo)
    return sum(1 for d in p["just"] if d in ps)


def meta_ind(p, periodo, ind, cadencia):
    """Meta por pessoa do indicador (None = BLANK quando a pessoa não tem meta)."""
    if cadencia == "mensal":
        if ind in ("NOTIFCAÇÃO", "PARE"):
            return 1
        if ind == "TEMPOS E MOV.":
            return R.meta_semanal([p], periodo, ind)
        return R.meta_mensal([p], periodo, ind) if p["funcao"] == "Coordenador" else None
    if cadencia == "semanal":
        if ind in ("NOTIFCAÇÃO", "PARE"):
            return 1
        if ind != "TEMPOS E MOV." and p["funcao"] != "Coordenador":
            return None
        return R.meta_semanal([p], periodo, ind)
    if cadencia == "diaria":
        if p["funcao"] != "Coordenador":
            return None
        return R.meta_diaria([p], periodo, [ind])
    raise ValueError(cadencia)


def meta_ccfv_norma(p, periodo, cadencia):
    """Hipótese R005: 2/semana; mensal = 4 × semanal (mesma convenção da dIndicador: 3->12, 5->20, 1->4)
    = 8/mês; mesmo desconto proporcional de justificativa do modelo. Diário: não se aplica."""
    if p["funcao"] != "Coordenador":
        return None
    if cadencia == "mensal":
        return R.meta_mensal([p], periodo, "CCFV") / 20 * 8
    if cadencia == "semanal":
        return R.meta_semanal([p], periodo, "CCFV") / 5 * 2
    return None


def icone(real, meta, nj, funcao, cadencia):
    m = 0 if meta is None else meta  # BLANK compara como 0
    if cadencia == "mensal":
        return R.icone_mensal(real, m, nj, funcao)
    return R.icone_dia_semana(real, m, nj, funcao)


def realizado(ind, c, norma=False):
    if norma:
        return R.realizado_por_indicador_norma(ind, c)
    return R.realizado_por_indicador(ind, c)


# ============================================================== relatório
def secao_pessoas(pessoas, fatos, periodo, cadencia, escopo, titulo, incluir_inova):
    cols = ["Nome", "Função", "Just. (linhas)"]
    inds = [("DDS", "DDS"), ("ATP", "ATP=AST=RC (modelo)"), ("CCFV", "CCFV")]
    if cadencia == "diaria":
        inds = [("ATP", "ATP=AST=RC (modelo)"), ("CCFV", "CCFV")]
    if incluir_inova:
        inds.append(("Inova / Atitude", "Inova"))
    for _, rot in inds:
        cols += [f"{rot} real", f"{rot} meta", f"{rot} ícone"]
    linhas, agg = [], collections.Counter()
    tot_meta = collections.defaultdict(float)
    for p in pessoas:
        if not no_escopo(p, escopo):
            continue
        c = contagens(fatos, p["nome"], periodo)
        agg.update(c)
        nj = just_no(p, periodo)
        lin = [p["nome"], p["funcao"], nj]
        for ind, _ in inds:
            r, txt = real_fmt(ind, c, periodo)
            m = meta_ind(p, periodo, ind, cadencia)
            ic = icone(r, m, nj, p["funcao"], cadencia) if r is not None else "—"
            if ind == "CCFV" and r == 0 and m is None:
                ic = "(sem linha)"
            lin += [txt, n(m), ic]
            tot_meta[ind] += m or 0
        linhas.append(lin)
    tot = {ind: real_fmt(ind, agg, periodo)[1] for ind, _ in inds}
    total = ["**Total**", "", ""]
    for ind, _ in inds:
        total += [f"**{tot[ind]}**", f"**{n(tot_meta[ind])}**", ""]
    linhas.append(total)
    return f"#### {titulo}\n\n" + tabela_md(cols, linhas), tot, tot_meta


def secao_norma(pessoas, fatos, periodo, cadencia, escopo, titulo):
    cols = ["Nome", "Insp. (AST R005)", "Insp. RC=SIM (RC R005)", "Meta ATP/AST/RC", "AST R005 %", "AST R005 ícone",
            "RC R005 %", "RC R005 ícone", "CCFV real", "CCFV meta R005", "CCFV R005 %", "CCFV R005 ícone"]
    linhas = []
    tot = collections.Counter()
    tm = collections.defaultdict(float)
    for p in pessoas:
        if not no_escopo(p, escopo):
            continue
        c = contagens(fatos, p["nome"], periodo)
        nj = just_no(p, periodo)
        m = meta_ind(p, periodo, "AST", cadencia)
        ast, rc, cc = c.get("insp", 0), c.get("insp_rc_sim", 0), c.get("ccfv", 0)
        mc = meta_ccfv_norma(p, periodo, cadencia)
        if coberto("insp", periodo):
            lin = [p["nome"], ast, rc, n(m), pct(R.dax_divide(ast, m)), icone(ast, m, nj, p["funcao"], cadencia),
                   pct(R.dax_divide(rc, m)), icone(rc, m, nj, p["funcao"], cadencia)]
        else:
            lin = [p["nome"], "s/ base¹", "s/ base¹", n(m), "—", "—", "—", "—"]
        if cadencia == "diaria":
            lin += [cc, "n/a (norma semanal)", "—", "—"]
        else:
            lin += [cc, n(mc), pct(R.dax_divide(cc, mc)), icone(cc, mc, nj, p["funcao"], cadencia)]
        linhas.append(lin)
        tot["ast"] += ast
        tot["rc"] += rc
        tot["cc"] += cc
        tm["m"] += m or 0
        tm["mc"] += mc or 0
    ok_i = coberto("insp", periodo)
    linhas.append(["**Total**", f"**{tot['ast']}**" if ok_i else "s/ base¹", f"**{tot['rc']}**" if ok_i else "s/ base¹",
                   f"**{n(tm['m'])}**", pct(R.dax_divide(tot["ast"], tm["m"])) if ok_i else "—", "",
                   pct(R.dax_divide(tot["rc"], tm["m"])) if ok_i else "—", "",
                   f"**{tot['cc']}**", n(tm["mc"]) if cadencia != "diaria" else "n/a",
                   pct(R.dax_divide(tot["cc"], tm["mc"])) if cadencia != "diaria" else "—", ""])
    return f"#### {titulo}\n\n" + tabela_md(cols, linhas), tot, tm


def totais_pagina(pessoas, fatos, periodo, escopo, ind, medida):
    """Cartões/medidor de uma página de indicador: (realizado, meta, %)."""
    alvo = [p for p in pessoas if no_escopo(p, escopo)]
    agg = collections.Counter()
    for p in alvo:
        agg.update(contagens(fatos, p["nome"], periodo))
    real, txt = real_fmt(ind, agg, periodo)
    if medida == "HSMetaDiária":
        meta = R.meta_diaria(alvo, periodo, [ind])
        f, nome = R.pct_diario, "%HSDiário"
    elif medida == "HSMetaSemanal":
        meta = R.meta_semanal(alvo, periodo, ind)
        f, nome = R.pct_semanal, "%HSSemanal"
    else:
        meta = R.meta_mensal(alvo, periodo, ind)
        f, nome = R.pct_mes, "%HSMês"
    return txt, meta, (f(real, meta) if real is not None else None), nome


def periodo_semana(data_sem, feriados):
    mes = [d for d in R.datas(data_sem.replace(day=1), fim_mes(data_sem))]
    rot = R.semana_do_mes(data_sem)
    return [d for d in mes if R.semana_do_mes(d) == rot], rot


def fim_mes(d):
    prox = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    return prox - dt.timedelta(days=1)


def risco_fuso(fatos, tipo, periodo):
    """Registros com hora >= 21h: se a lista devolver UTC, mudam de dia (+1). Conta entradas/saídas."""
    ps = set(periodo)
    sai = sum(1 for _, d, hh in fatos[tipo] if hh and hh >= 21 and d in ps and d + dt.timedelta(days=1) not in ps)
    entra = sum(1 for _, d, hh in fatos[tipo] if hh and hh >= 21 and d not in ps and d + dt.timedelta(days=1) in ps)
    return sai, entra


def treinamento(ref, avisos):
    v = ler_xlsx(ARQ["trein"])["Export"]
    i, h = cabecalho(v, "Situação")
    sel = [l for l in v[i + 1:] if l[h["Gestor"]] in GESTORES_TREIN]
    cont = lambda ls: collections.Counter(l[h["Situação"]] for l in ls)  # noqa: E731
    pcs = [l for l in sel if l[h["Gerência"]] == "PC&S"]
    mes = [l for l in sel if (lambda d: d and d.year == ref.year and d.month == ref.month)(data_pt(l[h["Dia, Mês e Ano"]]))]
    out = []
    for rot, ls in (("A — sem segmentador (3 gestores)", sel),
                    ("B — página Gestão de Treinamento com o segmentador salvo Gerência = PC&S", pcs),
                    (f"C — medidor da página PESSOAS com Ano={ref.year} e Mês={NOME_MES[ref.month]} (vencimento no mês)", mes)):
        sits = [l[h["Situação"]] for l in ls]
        c = cont(ls)
        out.append([rot, len(ls), c.get("OK", 0), c.get("Vencido", 0), c.get("A Vencer 7 dias", 0),
                    c.get("A Vencer 30 dias", 0), c.get("A Vencer 60 dias", 0), c.get("A Vencer 90 dias", 0),
                    pct(R.pct_treinamento(sits)), pct(R.pct_treinamento_norma(sits))])
    return tabela_md(["Recorte", "Linhas (Qtde Pessoas Treinadas)", "OK", "Vencidos", "7 d", "30 d", "60 d", "90 d",
                      "%Treinamento (modelo: OK÷Vencidos)", "Hipótese R005: OK÷total"], out)


def ferias(ref, avisos):
    fe = ler_xlsx(ARQ["ferias"])
    aba = fe.get("Férias")
    cab = [c for c in (aba[0] if aba else []) if c]
    if {"Nome", "Status", "Fim"} <= set(cab):
        return None, "layout do modelo"  # (não ocorre na cópia de 02/12)
    i, h = cabecalho(aba, "Retorno")
    periodos, nome = [], None
    for l in aba[i + 1:]:
        nome = l[h["Nome"]] or nome
        s, r = serial(l[h["Saída"]]), serial(l[h["Retorno"]])
        if s and r and s.year >= 2025:
            periodos.append((nome, r, None))
    concl = sum(1 for nm, fim, st in periodos if R.status_ferias(ref, fim, st) == "Concluido")
    return (len(periodos), concl, R.dax_divide(concl, len(periodos))), "layout diferente"


def secao_final(ref, mes_pt, rot_s, semana, dia, cob_np):
    np_mes = NOME_MES[cob_np[0].month] if cob_np[0] else "—"
    return f"""
## 6. Premissas e hipóteses

**Réplica do modelo (coluna "modelo")** — regras de `regras_rotina.py`, lidas do backup intacto do modelo:
- Cadastro `dResponsavel` decodificado do TMDL (Json/Deflate): 27 pessoas após o M (sai Falcão; Cardim nem consta); **Camargo** sai pelo filtro de relatório. Escopo de cada página lido dos `page.json`/`visual.json` do relatório.
- Ano = 2026 (DDS, Inspeção, CCFV, Notificação/PARE). Inova e Treinamento sem filtro de ano.
- Vínculo: DDS/Inspeção/Justificativa por e-mail via relacionamento (sem diferença de maiúsculas); CCFV com `Text.Lower` e mescla exata; Inova com mescla exata **antes** do minúsculo (D19); Notificação/PARE pela matrícula.
- Datas: DDS = `DATA DO DDS`; Inspeção = `DATA DA INSPECAO`; CCFV = `DateOccurred`; Inova = `Data Envio`; Notificação/PARE = `Data` do export (modelo usa `Start time`).
- Metas: HSMetaMensal = valor mensal × (DiaUtil − **linhas** de justificativa)/DiaUtil, só Coordenador (DiaUtil do modelo conta feriado como útil: 22 em nov); HSMetaSemanal por "Semana do Mês" (dias de calendário); HSMetaDiária = (dias − datas justificadas) × 1. Planejador sem meta (BLANK); BLANK compara como 0 nos ícones.
- Ícones: IconMensal (OK > JUSTIFICADO > DESCONSIDERAR > PENDENTE); IconSemanal/IconDia (JUSTIFICADO > OK > ...).

**Coluna "pela norma R005"** (procedimento PR-0028 R005, doc 06) — onde a regra difere:
- **CCFV:** 2/semana por Coordenador. Equivalente mensal **não está na norma**; hipótese = **8/mês** (mesma convenção da `dIndicador`, mensal = 4 × semanal: 3→12, 5→20, 1→4), com o mesmo desconto proporcional de justificativa. Sem meta diária.
- **ATP / AST / Risco Crítico separados** (hipótese H1 do doc 06, a validar com o dono do processo): ATP = itens da **lista ATP** (sem export local → "s/ base"); AST = todas as Inspeções de Atividades; RC = Inspeções com `RISCO CRÍTICO IDENTIFICADO` = "SIM". Variante H2 (não tabelada): RC = campo preenchido (SIM/NÃO/NA). Meta mantida (1/dia ≈ 5/semana ≈ 20/mês), DiaUtil e justificativa como no modelo — isola só o efeito da fórmula.
- DDS, T&M e Inova: norma = modelo (coerentes). Notificação/PARE: **sem meta na norma**. Treinamento: R005 pede 100% mensal sem fórmula; tabela mostra a hipótese OK ÷ total.

## 7. Limitações (por que um número do Desktop pode diferir)

1. **Cópias locais de 02/12/2026 14:50** (mtime); o Desktop lê o SharePoint na hora da atualização. Diferença pequena e estável = **EXPLICÁVEL** (cópia × servidor).
2. **Cobertura das cópias** (tabela da seção 0): quando o período passa da maior data de uma cópia, o realizado que depende dela aparece como "s/ base¹" (desconhecido, não zero). Nas cópias de 02/12/2026, **DDS vai só até {COB.get('dds', (None, None))[1]:%d/%m/%Y} e Inspeção até {COB.get('insp', (None, None))[1]:%d/%m/%Y}**: para fechar DDS e ATP/AST/RC, exportar as listas de novo e rodar o script. A parcela CCFV de ATP/AST/RC é exata.
3. **Lista ATP e Produtividade (T&M)** sem export local: ATP (R005) e T&M só com meta.
4. **Notificação/PARE**: export local cobre só {np_mes}/2026 (filtro aplicado na exportação) e é a base da planta (aba Export), não o `Notificação de Perigo e PARE 3.xlsx` (OfficeForms.Table) do modelo; data usada = `Data` (o modelo usa `Start time`).
5. **CCFV**: o modelo pega o **primeiro** arquivo `*safetyincidentselfreport*` do site (`{{0}}`); se não for o (51), os números mudam. O backup marca CCFV e Férias com `PBI_ResultType = Exception` (última atualização com erro?) — conferir se o Desktop carrega essas tabelas.
6. **Treinamento**: o modelo soma todas as cópias "*Perto*" (3 no SharePoint) → contagens até 3×; aqui há 1 cópia.
7. **Férias**: layout da cópia local incompatível com a consulta — sem número esperado.
8. **Fuso**: listas do SharePoint podem devolver hora UTC; inspeção com hora ≥ 21h muda de dia (contagem na seção 1.4). DDS e CCFV não têm hora.

## 8. Roteiro de conferência no Desktop

Antes: Página Inicial › **Atualizar**; anotar o cartão "Data de Atualização". Para cada linha, preencher BI e Δ e classificar **OK** (Δ = 0), **EXPLICÁVEL** (causa na seção 7) ou **DIVERGE** (passar a `qualidade-regras` e `especialista-dados` com a lista de pessoas que diferem).

| # | Página | Segmentadores (ajustar antes!) | Visual | Comparar com | BI | Δ | Status |
|---|---|---|---|---|---|---|---|
| 1 | **Mês** | Ano 2026; Mês **{mes_pt}** (vem salvo "dez"); Semana do Mês **limpa** (vem salva "S1"); Área limpa | Gráfico "Realizado vs Previsto por Indicador" (barra = HSRealizado, linha = Meta Dinâmica, %Aderência) | 1.1 | | | |
| 2 | Mês | idem | Matriz Grupo › Indicador › Função › Nome (expandir CCFV e Inova) | 1.2 (real, meta, ícone por pessoa) | | | |
| 3 | Mês | idem | Cartões "Nº de Registros Realizadas" e "Prevista" | texto abaixo de 1.1 | | | |
| 4 | **ATP / AST / RISCO CRÍTICO** (botões na página HS) | Mês {mes_pt}; Semana e Dia limpos | Cartões Realizadas/Prevista e medidor | 1.4 (Prevista exata; Realizado − CCFV = nº de Inspeções no SharePoint) | | | |
| 5 | **DDS** | Mês {mes_pt}; Semana limpa | Cartão "Nº de DDS Previsto" | 1.4 | | | |
| 6 | **INOVA/ATITUDE** | Mês {mes_pt}; Área **limpa** (vem salva "Redução"); Semana limpa | Cartões e medidor | 1.4 (cartões = linha INOVA/ATITUDE; medidor = linha "medidor") | | | |
| 7 | **Semanal** | Mês {mes_pt}; Semana do Mês **{rot_s}** (vem salva "S2") | Matriz Semana › Indicador › Função › Nome | 2.1 e 2.2 (CCFV exato; DDS/ATP só meta) | | | |
| 8 | **DDS** | Mês {mes_pt}; Semana {rot_s} | Cartão Previsto | texto abaixo de 2.2 | | | |
| 9 | **Diário** | Mês {mes_pt}; Dia **{dia.day}** | Matriz Date › Indicador › Nome; cartões | 3.1 e tabela seguinte | | | |
| 10 | **PESSOAS** | Ano 2026; Mês {mes_pt} | Medidor "CONTROLE DE TREINAMENTO" | 4.1 linha C | | | |
| 11 | **Gestão de Treinamento** | Gerência = PC&S (salvo) | Medidor, cartões OK / Qtde | 4.1 linha B (contagem pode ser múltipla de 208 se houver cópias) | | | |
| 12 | **NOTIFCAÇÃO / PARE** | Mês **{np_mes}** (suplementar) | Cartões Realizadas/Prevista e medidor | 5 | | | |
| 13 | Férias | — | — | não conferir (seção 4.2) | | | |

Registrar o resultado em `checklists/qa-desktop-AAAA-MM-DD.md` (ok / divergente / não conferido). Divergência → antes de mexer em DAX, listar as pessoas que diferem (tabelas por pessoa acima).
"""


def resumo(ind, alvo, fatos, periodo, meta, fpcts, fator_ccfv):
    """Linha-resumo de um indicador: modelo (real, meta, %...) + R005 (real, meta, %)."""
    agg = collections.Counter()
    for p in alvo:
        agg.update(contagens(fatos, p["nome"], periodo))
    r, txt = real_fmt(ind, agg, periodo)
    lin = [ind, txt, n(meta)] + [pct(f(r, meta)) if r is not None else "—" for f in fpcts]
    if ind in ("AST", "RISCO CRÍTICO"):
        rn, txtn = real_fmt(ind, agg, periodo, norma=True)
        lin += [txtn, n(meta), pct(fpcts[0](rn, meta)) if rn is not None else "—"]
    elif ind == "ATP":
        lin += ["s/ base (lista ATP não exportada)", n(meta), "—"]
    elif ind == "CCFV":
        mn = meta * fator_ccfv
        lin += [txt, n(mn), pct(fpcts[0](r, mn)) if r is not None else "—"]
    else:
        lin += ["= modelo", "= modelo", "= modelo"]
    return lin


# ============================================================== principal
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=dt.date.today().isoformat())
    ap.add_argument("--semana")
    ap.add_argument("--dia")
    ap.add_argument("--modelo", default=str(MODELO_PADRAO))
    ap.add_argument("--saida")
    a = ap.parse_args()
    ref = dt.date.fromisoformat(a.data)
    modelo = Path(a.modelo)
    if not modelo.is_absolute():
        modelo = RAIZ / modelo
    feriados = feriados_do_modelo(modelo)
    ano = ano_do_modelo(modelo)
    domingo = ref - dt.timedelta(days=ref.isoweekday() % 7)
    sem_data = dt.date.fromisoformat(a.semana) if a.semana else domingo - dt.timedelta(days=6)
    if a.dia:
        dia = dt.date.fromisoformat(a.dia)
    else:
        dia = ref - dt.timedelta(days=1)
        while dia.isoweekday() > 5 or dia in feriados:
            dia -= dt.timedelta(days=1)
    avisos = []
    if ref.year != ano:
        avisos.append(f"**Atenção:** o modelo filtra Ano = {ano}; referência em {ref.year} -> bases vazias no painel (D17).")

    pessoas = carrega_pessoas(modelo)
    fatos, cob_np = le_bases(pessoas, ano, ref, avisos)
    escopos = escopos_relatorio()

    mes = R.datas(ref.replace(day=1), fim_mes(ref))
    semana, rot_s = periodo_semana(sem_data, feriados)
    seg = sem_data - dt.timedelta(days=sem_data.isoweekday() - 1)
    sem_cal = R.datas(seg, seg + dt.timedelta(days=6))
    if set(semana) != set(sem_cal):
        avisos.append(f"A semana {seg:%d/%m}–{sem_cal[-1]:%d/%m} não coincide com um item do segmentador 'Semana do Mês'; "
                      f"o script usa {rot_s} = {semana[0]:%d/%m}–{semana[-1]:%d/%m} (o que o painel consegue selecionar).")
    dias = [dia]
    mes_pt = NOME_MES[ref.month]
    uteis_modelo = sum(R.dia_util_modelo(d, feriados) for d in mes)
    uteis_reais = sum(R.dia_util_proposta(d, feriados) for d in mes)

    E_MES = escopos["Mês"]
    E_SEM = escopos.get("Semanal|pivotTable", escopos["Semanal"])
    E_DIA = escopos["Diário"]
    out = []
    w = out.append
    w(f"# Reconciliação — Gerenciamento da Rotina — referência {ref:%d/%m/%Y}\n")
    w(f"> Gerado por `python -I qualidade/scripts/reconcilia_rotina.py --data {ref.isoformat()} --semana {sem_data.isoformat()} --dia {dia.isoformat()}` "
      f"em {dt.datetime.now():%d/%m/%Y %H:%M}. Regras: `qualidade/scripts/regras_rotina.py`. Modelo de referência: `{modelo.relative_to(RAIZ) if modelo.is_relative_to(RAIZ) else modelo}` "
      "(medidas/cadastro/metas idênticos ao PBIP; só as consultas M estão sendo otimizadas e não devem mudar números).\n")
    w("## 0. Cópias locais usadas (somente leitura)\n")
    lin = []
    for k, p in ARQ.items():
        st = p.stat()
        lin.append([k, f"`{p.relative_to(RAIZ)}`", dt.datetime.fromtimestamp(st.st_mtime).strftime("%d/%m/%Y %H:%M"), f"{st.st_size/1024:,.0f} KB".replace(",", ".")])
    w(tabela_md(["Base", "Arquivo", "Data/hora da cópia (mtime)", "Tamanho"], lin) + "\n")
    lin = []
    for k, rot in (("dds", "DDS (lista)"), ("insp", "Inspeção de Atividades (lista)"), ("ccfv", "CCFV (todas as linhas CCFV)"),
                   ("inova", "Inova (Data Envio)"), ("notpare", "Notificação/PARE (Data)")):
        c = COB.get(k)
        lin.append([rot, f"{c[0]:%d/%m/%Y}" if c else "—", f"{c[1]:%d/%m/%Y}" if c else "—",
                    "sim" if coberto(k, mes) else "**NÃO**", "sim" if coberto(k, semana) else "**NÃO**", "sim" if coberto(k, dias) else "**NÃO**"])
    lin.append(["Lista ATP / Produtividade (T&M)", "sem export local", "", "**NÃO**", "**NÃO**", "**NÃO**"])
    w("Cobertura de datas de cada cópia (¹ nas tabelas = a cópia local não cobre o período; o valor **não é zero**, é desconhecido):\n\n" +
      tabela_md(["Base", "Menor data", "Maior data", "Cobre o mês?", "Cobre a semana?", "Cobre o dia?"], lin) + "\n")
    w(f"Períodos: **mês** = {mes_pt}/{ref.year} ({len(mes)} dias de calendário; DiaUtil do modelo = {uteis_modelo}, seg–sex sem feriado = {uteis_reais}); "
      f"**semana** = {rot_s} de {mes_pt} = {semana[0]:%d/%m}–{semana[-1]:%d/%m}; **dia** = {dia:%d/%m/%Y}. Registros com data > {ref:%d/%m/%Y} foram cortados.\n")
    if avisos:
        w("Avisos da leitura:\n\n" + "\n".join(f"- {x}" for x in avisos) + "\n")

    # ---------------- 1. Mês
    w(f"## 1. Mês ({mes_pt}/{ref.year})\n")
    w("### 1.1 Página **Mês** — gráfico \"Realizado vs Previsto por Indicador\" (escopo: Coordenador+Planejador, sem Brandão, Viana e Camargo)\n")
    alvo = [p for p in pessoas if no_escopo(p, E_MES)]
    lin = []
    for ind in ["DDS", "ATP", "AST", "RISCO CRÍTICO", "CCFV", "Inova / Atitude"]:
        meta = R.meta_mensal(alvo, mes, ind)
        lin.append(resumo(ind, alvo, fatos, mes, meta, [R.aderencia_indicador, R.pct_mes], 8 / 20))
    for ind in ["TEMPOS E MOV.", "NOTIFCAÇÃO", "PARE"]:
        meta = R.meta_mensal(alvo, mes, ind)
        motivo = "sem base local (lista Produtividade)" if ind == "TEMPOS E MOV." else f"sem base local para {mes_pt} (export cobre {cob_np[0]:%d/%m}–{cob_np[1]:%d/%m/%Y})"
        lin.append([ind, motivo, n(meta), "—", "—", "—" if ind == "TEMPOS E MOV." else "sem meta na R005", "", ""])
    w(tabela_md(["Indicador", "Realizado (HSRealizado)", "Meta (Meta Dinâmica = HSMetaMensal)", "%Aderência Indicador (teto 100%)",
                 "%HSMês (sem teto)", "R005 realizado", "R005 meta", "R005 % (teto)"], lin) + "\n")
    c_tot = collections.Counter()
    for p in alvo:
        c_tot.update(contagens(fatos, p["nome"], mes))
    meta_sem_ind = R.meta_mensal(alvo, mes, None)
    vi = c_tot["insp"] if coberto("insp", mes) else "Insp.¹"
    vd = c_tot["dds"] if coberto("dds", mes) else "DDS¹"
    vc = c_tot["ccfv"] if coberto("ccfv", mes) else "CCFV¹"
    w(f"Cartões da página Mês (sem indicador selecionado): **Nº de Registros Realizadas** = 4×Inspeções + 3×CCFV + DDS + T&M = "
      f"4×{vi} + 3×{vc} + {vd} + T&M¹ = **"
      + (f"{4 * c_tot['insp'] + 3 * c_tot['ccfv'] + c_tot['dds']} + T&M" if coberto("insp", mes) and coberto("dds", mes)
         else f"{3 * c_tot['ccfv']} (parcela CCFV) + 4×Insp. + DDS + T&M") + "**; "
      f"**Nº de Registros Prevista** (HSMetaMensal → HSMetaDiária, 4/dia × {len(mes)} dias por coordenador, menos datas justificadas) = **{n(meta_sem_ind)}**. "
      "O medidor %Aderência Mensal (%Aderencia Indicador 2) depende de T&M, Notificação e PARE: **não calculável** com as cópias locais.\n")

    s, tot_m, totm_m = secao_pessoas(pessoas, fatos, mes, "mensal", E_MES,
                                     "1.2 Matriz da página Mês por pessoa — realizado, meta e ícone (IconMensal) pelo MODELO", True)
    w(s + "\n")
    w("Leitura: meta = valor mensal × Σ meses (DiaUtil − linhas de justificativa)/DiaUtil, só Coordenador; Planejador fica sem meta (BLANK) e, como "
      "real ≥ BLANK, o IconMensal sai **OK**. Justificativas em fim de semana/feriado também descontam (D05) — a meta pode ficar **negativa**. "
      "\"(sem linha)\" = CCFV sem registro e sem meta: a matriz não mostra a linha.\n")
    s, _, _ = secao_norma(pessoas, fatos, mes, "mensal", E_MES, "1.3 Mesma matriz pela NORMA R005 (hipóteses na seção 6)")
    w(s + "\n")

    w("### 1.4 Páginas de indicador (cartões e medidor) no mês\n")
    lin = []
    for pag, ind, med in (("ATP", "ATP", "HSMetaDiária"), ("AST", "AST", "HSMetaDiária"),
                          ("RISCO CRÍTICO", "RISCO CRÍTICO", "HSMetaDiária"), ("DDS", "DDS", "HSMetaSemanal"),
                          ("INOVA/ATITUDE", "Inova / Atitude", "HSMetaMensal")):
        r, m, pc, nome_pct = totais_pagina(pessoas, fatos, mes, escopos[pag], ind, med)
        lin.append([pag, r, f"{n(m)} ({med})", f"{pct(pc)} ({nome_pct})"])
    # medidor Inova: dias seg–sex e sem planejadores Contratada-C
    e_inova_g = escopos.get("INOVA/ATITUDE|gauge", escopos["INOVA/ATITUDE"])
    mes_uteis = [d for d in mes if d.isoweekday() <= 5]
    r, m, pc, _ = totais_pagina(pessoas, fatos, mes_uteis, e_inova_g, "Inova / Atitude", "HSMetaMensal")
    lin.append(["INOVA/ATITUDE — medidor (seg–sex, sem 5 planejadores Contratada-C)", r, f"{n(m)} (HSMetaMensal)", f"{pct(pc)} (%HSMês)"])
    lin.append(["NOTIFCAÇÃO / PARE", f"sem base local para {mes_pt}", f"MetaNotificao/Pare = {sum(1 for p in pessoas if no_escopo(p, escopos['NOTIFCAÇÃO']))}", "—"])
    w(tabela_md(["Página", "Realizado (cartão)", "Prevista (cartão)", "Medidor"], lin) + "\n")
    w("Observação: nas páginas ATP/AST/RISCO CRÍTICO a \"Prevista\" é HSMetaDiária (1 por dia de calendário, inclusive sáb/dom/feriado) — "
      "por isso é maior que a meta mensal de 20 da página Mês. "
      f"Na DDS a \"Prevista\" soma as {len({R.semana_do_mes(d) for d in mes})} \"semanas do mês\" "
      "(semanas partidas no início/fim do mês valem semana cheia se não justificadas).\n")
    fs = risco_fuso(fatos, "insp", mes)
    w(f"Risco de fuso (UTC) no mês: {fs[0]} inspeção(ões) com hora ≥ 21h no último dia sairiam do mês e {fs[1]} entrariam, se a lista devolver hora UTC.\n")

    # ---------------- 2. Semana
    w(f"## 2. Semana {rot_s} ({semana[0]:%d/%m}–{semana[-1]:%d/%m/%Y})\n")
    w(f"Painel: Ano {ref.year}, Mês {mes_pt}, Semana do Mês **{rot_s}** → Meta Dinâmica usa HSMetaSemanal (1 semana < {len({R.semana_do_mes(d) for d in mes})} do mês).\n")
    s, tot_s, totm_s = secao_pessoas(pessoas, fatos, semana, "semanal", E_SEM,
                                     "2.1 Matriz da página Semanal (Coordenador+Planejador, sem Viana, Lacerda, Camargo) — IconSemanal", False)
    w(s + "\n")
    lin = []
    alvo_s = [p for p in pessoas if no_escopo(p, E_SEM)]
    for ind in ["DDS", "ATP", "AST", "RISCO CRÍTICO", "CCFV"]:
        meta = R.meta_semanal(alvo_s, semana, ind)
        lin.append(resumo(ind, alvo_s, fatos, semana, meta, [R.pct_semanal], 2 / 5))
    lin.append(["TEMPOS E MOV.", "s/ base¹", n(R.meta_semanal(alvo_s, semana, "TEMPOS E MOV.")), "—", "= modelo", "", ""])
    w("#### 2.2 Totais por indicador na semana (escopo da matriz Semanal)\n\n" +
      tabela_md(["Indicador", "Realizado", "HSMetaSemanal", "%HSSemanal", "R005 realizado", "R005 meta", "R005 %"], lin) + "\n")
    r, m, pc, _ = totais_pagina(pessoas, fatos, semana, escopos["DDS"], "DDS", "HSMetaSemanal")
    w(f"Página **DDS** com {rot_s}: Realizado **{r}**, Previsto (HSMetaSemanal) **{n(m)}**, medidor %HSSemanal **{pct(pc)}**.\n")
    s, _, _ = secao_norma(pessoas, fatos, semana, "semanal", E_SEM, "2.3 Semana pela NORMA R005")
    w(s + "\n")

    # ---------------- 3. Dia
    w(f"## 3. Dia {dia:%d/%m/%Y}\n")
    s, tot_d, totm_d = secao_pessoas(pessoas, fatos, dias, "diaria", E_DIA,
                                     "3.1 Matriz da página Diário (Coordenador, sem Viana, Brandão, Lacerda, Contratada-C, Camargo) — IconDia", False)
    w(s + "\n")
    lin = []
    for pag, ind in (("Diário (ATP=AST=RC por linha de indicador)", "ATP"), ("ATP", "ATP"), ("AST", "AST"), ("RISCO CRÍTICO", "RISCO CRÍTICO")):
        esc = E_DIA if pag.startswith("Diário") else escopos[pag]
        r, m, pc, _ = totais_pagina(pessoas, fatos, dias, esc, ind, "HSMetaDiária")
        lin.append([pag, r, n(m), pct(pc)])
    r, m, pc, _ = totais_pagina(pessoas, fatos, dias, E_DIA, "CCFV", "HSMetaDiária")
    lin.append(["Diário — linha CCFV", r, n(m), pct(pc)])
    w(tabela_md(["Página / visual", "Realizado", "HSMetaDiária", "%HSDiário"], lin) + "\n")
    s, _, _ = secao_norma(pessoas, fatos, dias, "diaria", E_DIA, "3.2 Dia pela NORMA R005 (CCFV não tem meta diária na norma)")
    w(s + "\n")

    # ---------------- 4. Pessoas
    w("## 4. Pessoas — Treinamento e Férias\n")
    w("### 4.1 Treinamento (`Tabela de Treinamentos ... .xlsx`, aba Export, só os 3 gestores cravados no M)\n")
    w(treinamento(ref, avisos) + "\n")
    w("O modelo junta **todas** as planilhas \"*Perto*\" da pasta TREINAMENTOS (3 cópias no SharePoint) → as contagens do Desktop podem ser até 3× as daqui; o % muda se as cópias diferirem.\n")
    fr, lay = ferias(ref, avisos)
    w("### 4.2 Férias\n")
    if lay == "layout diferente":
        w("A cópia local **não tem o layout que a consulta M espera** (colunas Nome/Cargo/Centro operacional/Status/Cenário/Início/Dias/Fim "
          "após promover a 1ª linha); ela tem título na linha 1 e colunas Célula/ID/Nome/Cargo/Saída/Dias/Retorno + grade diária. "
          "O backup do modelo marca a consulta com `PBI_ResultType = Exception`. **%Ferias não é reproduzível** com esta cópia.\n")
        w(f"Aproximação ROTULADA (não comparar como esperado): períodos com Saída/Retorno válidos = {fr[0]}; concluídos (Retorno < {ref:%d/%m}) = {fr[1]}; "
          f"razão = {pct(fr[2])}. Sem coluna Status (\"Marcar\") e sem as linhas vazias que o COUNTROWS do modelo contaria.\n")

    # ---------------- 5. Notificação/PARE suplementar
    w(f"## 5. Notificação / PARE — conferência suplementar no período que a cópia local cobre ({cob_np[0]:%d/%m}–{cob_np[1]:%d/%m/%Y})\n")
    jun = R.datas(cob_np[0].replace(day=1), fim_mes(cob_np[0]))
    lin = []
    for pag, tipo in (("NOTIFCAÇÃO", "notif"), ("PARE", "pare")):
        alvo_np = [p for p in pessoas if no_escopo(p, escopos[pag])]
        per = jun if pag == "NOTIFCAÇÃO" else [d for d in jun if R.dia_util_modelo(d, feriados)]
        reais = [sum(1 for nm, d, _ in fatos[tipo] if nm == p["nome"] and d in set(per)) for p in alvo_np]
        meses = len({d.month for d in per})
        ad = R.aderencia_notificacao(reais, meses) if tipo == "notif" else R.aderencia_pare(reais, meses)
        com = sum(1 for x in reais if x > 0)
        lin.append([pag + (" (filtro DiaUtil = 1)" if tipo == "pare" else ""), sum(reais), R.meta_notif_pare(len(alvo_np), per), com, pct(ad)])
    w(tabela_md(["Página (Mês = " + NOME_MES[cob_np[0].month] + ")", "Realizado", "MetaNotificao/Pare", "Pessoas com ≥1", "Medidor"], lin) + "\n")
    w("Limitação: o export local tem `Data` (ocorrência) e não `Start time` (abertura do Forms, usada pelo modelo — D15); diferenças de 1 dia na virada do mês são **EXPLICÁVEIS**.\n")

    w(secao_final(ref, mes_pt, rot_s, semana, dia, cob_np))
    texto = "\n".join(out)
    saida = Path(a.saida) if a.saida else RAIZ / "qualidade" / "relatorios" / f"reconciliacao-{ref:%Y-%m}.md"
    if not saida.is_absolute():
        saida = RAIZ / saida
    saida.write_text(texto, encoding="utf-8")
    print(f"gravado: {saida}")
    print(f"Mês {mes_pt}: escopo Mês = {len(alvo)} pessoas; Insp={c_tot['insp']} CCFV={c_tot['ccfv']} DDS={c_tot['dds']} Inova={c_tot['inova']} RC=SIM={c_tot['insp_rc_sim']}")
    for ind in ("DDS", "ATP", "CCFV", "Inova / Atitude"):
        print(f"  {ind}: real={tot_m[ind]} meta={n(totm_m[ind])}")
    print(f"Semana {rot_s}: " + ", ".join(f"{k}={tot_s[k]}/{n(totm_s[k])}" for k in ("DDS", "ATP", "CCFV")))
    print(f"Dia {dia}: " + ", ".join(f"{k}={tot_d[k]}/{n(totm_d[k])}" for k in ("ATP", "CCFV")))


if __name__ == "__main__":
    main()
