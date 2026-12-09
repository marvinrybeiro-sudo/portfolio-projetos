"""Reconciliação do MODELO NOVO (RotinaV2): calcula direto nas cópias locais o que o modelo v2 deve mostrar.

Uso:  python -I qualidade/scripts/reconcilia_v2.py [--saida qualidade/relatorios/reconciliacao-v2-AAAA-MM-DD.md]

Regras: qualidade/scripts/regras_v2.py (R30–R46). Configuração: config/*.xlsx (sementes — o modelo lê a cópia
do SharePoint; se o usuário mudar as planilhas, rode de novo). Bases: contextocorporativo/ (somente leitura).
Períodos (fixos, escolhidos pela cobertura das cópias de 02/12/2026 14:50):
  fev/2026 (ref 28/02/2026) — DDS, AST, RC, CCFV, Inova cobertos;
  nov/2026 (ref 30/11/2026) e semana ISO 2026-S48 (23–29/11) — CCFV e Inova cobertos;
  jun/2026 — Notificação/PARE pelo extrato PROXY (aba Export, não é a tabela do Forms);
  % Treinamento na foto da cópia local (02/12/2026).
Sem export local: ATP e T&M ("s/ base"). Não imprime nomes nem e-mails: pessoas aparecem por código (P01…).
"""
import argparse
import datetime as dt
import sys
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from xlsx_lite import ler_xlsx  # noqa: E402
from xls_lite import ler_planilha  # noqa: E402
import regras_v2 as v2  # noqa: E402

RAIZ = AQUI.parents[1]
CFG = RAIZ / "config"
BASES = RAIZ / "contextocorporativo" / "Bases"
JUSTIF = RAIZ / "contextocorporativo" / "DMS e planejamento" / "Gerenciamento da Rotina.xlsx"
D = dt.date
COPIA = "02/12/2026 14:50"
FOTO_TREIN = D(2026, 12, 2)
CCFV_TIPO = "CCFV - Critical Control Field Verification"
IND = ["ATP", "AST", "RC", "CCFV", "DDS", "TM", "INOVA", "NOTIF", "PARE"]


def serial(x):
    if isinstance(x, (int, float)) and x > 1:
        return D(1899, 12, 30) + dt.timedelta(days=int(x))
    if isinstance(x, str) and len(x) >= 10 and x[4] == "-":
        try:
            return D.fromisoformat(x[:10])
        except ValueError:
            return None
    return None


def tabela(linhas, marcador):
    i = next(j for j, l in enumerate(linhas) if marcador in l)
    cab = linhas[i]
    return [dict(zip(cab, l)) for l in linhas[i + 1:]]


def carrega_config():
    p = tabela(ler_xlsx(str(CFG / "Pessoas.xlsx"))["Pessoas"], "Email")
    pessoas = []
    for r in p:
        k = v2.chave(r["Email"])
        if not k:
            continue
        pessoas.append({"chave": k, "nome": r["Nome"], "mat": v2.texto(r["Matricula"]), "funcao": v2.texto(r["Funcao"]),
                        "area": v2.texto(r["Area"]), "participa": v2.eh_sim(r["ParticipaRotina"]),
                        "entrada": serial(r["DataEntrada"]), "saida": serial(r["DataSaida"])})
    m = ler_xlsx(str(CFG / "Metas.xlsx"))
    tipo = {r["Indicador"]: r["Tipo"] for r in tabela(m["Indicadores"], "Tipo")}
    metas = [{"ind": r["Indicador"], "qtd": r["Quantidade"], "cadencia": r["Cadencia"], "publico": r["Publico"],
              "inicio": serial(r["VigenciaInicio"]), "fim": serial(r["VigenciaFim"]), "tipo": tipo.get(r["Indicador"])}
             for r in tabela(m["Metas"], "Quantidade")]
    fer = v2.feriados_confirmados([(serial(r["Data"]), r["Situacao"]) for r in tabela(ler_xlsx(str(CFG / "Feriados.xlsx"))["Feriados"], "Situacao")])
    mo = ler_xlsx(str(CFG / "Motivos.xlsx"))
    desconta = {r["CodMotivo"]: v2.eh_sim(r["DescontaMeta"]) for r in tabela(mo["Motivos"], "CodMotivo")}
    de_para = {v2.dobra(r["TextoNormalizado"]): r["CodMotivo"] for r in tabela(mo["DePara"], "CodMotivo")}
    return pessoas, metas, fer, desconta, de_para


def le_bases(pessoas, ini, fim):
    por = {p["chave"]: p for p in pessoas}
    por_mat = {p["mat"]: p["chave"] for p in pessoas if p["mat"]}
    reg = []  # (chave, data, ind)
    cob = {}

    def add(k, d, ind, fonte):
        if d:
            a, b = cob.get(fonte, (d, d))
            cob[fonte] = (min(a, d), max(b, d))
        if v2.registro_valido(k, d, por, ini, fim):
            reg.append((k, d, ind))

    for r in tabela(ler_xlsx(str(BASES / "Controle de DDS.xlsx"))["BD"], "DATA DO DDS"):
        add(v2.chave(r["Created By.email"]), serial(r["DATA DO DDS"]), "DDS", "DDS")
    for r in tabela(ler_xlsx(str(BASES / "Inspeção de Atividades.xlsx"))["Inspeção de Atividades"], "DATA DA INSPECAO"):
        for ind in v2.indicadores_da_inspecao(r["RISCO CRÍTICO IDENTIFICADO"]):
            add(v2.chave(r["Created By.email"]), serial(r["DATA DA INSPECAO"]), ind, "Inspeção")
    cc = next(iter(ler_planilha(str(BASES / "safetyincidentselfreport (51).xls")).values()))
    for r in tabela(cc, "Event Report Type"):
        if r["Event Report Type"] == CCFV_TIPO:
            add(v2.chave(r["CreatedBy"]), serial(r["DateOccurred"]), "CCFV", "CCFV")
    ino = ler_xlsx(str(BASES / "REPORT_INOVEMPRESAX_-_CADASTRO_DE_INICIATIVAS_-_01-01-2026..30-11-2026.xlsx"), so_abas=["Sheet1"])["Sheet1"]
    for r in tabela(ino, "Remetente"):
        if v2.inova_conta(r["Status"]):
            add(v2.chave(r["Remetente"]), serial(r["Data Envio"]), "INOVA", "Inova")
    ex = ler_xlsx(str(BASES / "PARE e NOTIFICAÇÃO .xlsx"), so_abas=["Export"])["Export"]
    for r in tabela(ex, "Ferramenta"):
        ind = v2.ferramenta(r["Ferramenta"])
        if ind:
            add(por_mat.get(v2.texto(r["ID"])), serial(r["Data"]), ind, "Notificação/PARE (proxy)")
    return reg, cob


def justificativas(pessoas, de_para, desconta, cal):
    g = next(iter(ler_xlsx(str(JUSTIF)).values()))
    i = next(j for j, l in enumerate(g) if "Email" in l)
    ie = g[i].index("Email")
    datas = [serial(x) for x in g[i]]
    cel, por_motivo = [], Counter()
    for l in g[i + 1:]:
        k = v2.chave(l[ie])
        for j in range(ie + 1, len(l)):
            if datas[j] and v2.texto(l[j]):
                cel.append((k, datas[j], l[j]))
    just = v2.justificados(cel, de_para, desconta, cal)
    ativos = {p["chave"]: p for p in pessoas}
    for k, d, t in cel:
        if (k, d) in just and k in ativos and v2.pessoa_ativa(ativos[k], d):
            por_motivo[v2.motivo(t, de_para)] += 1
    return just, por_motivo, cel


def resumo(pessoas, cot, reg, a, b, ref, ind):
    ps = [p for p in pessoas if p["participa"]]
    linhas = []
    for p in ps:
        f = lambda c, k=p["chave"]: c["chave"] == k and c["ind"] == ind and a <= c["data"] <= b
        bruta = v2.meta(cot, f, ref, False)
        desc = v2.meta(cot, f, ref, True)
        real = sum(1 for k, d, i in reg if k == p["chave"] and i == ind and a <= d <= b and d <= ref) or None
        linhas.append((p, real, bruta, desc, v2.status(real, bruta, desc)))
    real_t = sum(r or 0 for _, r, *_ in linhas)
    bruta_t = sum(x for _, _, x, _, _ in linhas if x is not None)
    desc_t = sum(x for _, _, _, x, _ in linhas if x is not None)
    tem_meta = any(x is not None for _, _, x, _, _ in linhas)
    st = Counter(s for *_, s in linhas if s)
    ader = v2.aderencia([(r, d) for _, r, _, d, _ in linhas])
    return {"real": real_t, "bruta": round(bruta_t, 4) if tem_meta else None, "desc": round(desc_t, 4) if tem_meta else None,
            "var": round(real_t - desc_t, 4) if tem_meta else None, "ader": ader, "st": st, "linhas": linhas}


def n(v):
    if v is None:
        return "—"
    if isinstance(v, float):
        return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return str(v)


def pct(v):
    return "—" if v is None else f"{v * 100:.1f}%".replace(".", ",")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default=None)
    args = ap.parse_args()
    pessoas, metas, fer, desconta, de_para = carrega_config()
    ini, fim = v2.periodo_carga(2026, 2026, D(2026, 12, 2))
    cal = v2.calendario(ini, fim, fer)
    just, por_motivo, cel = justificativas(pessoas, de_para, desconta, cal)
    cot = v2.cotas([p for p in pessoas if p["participa"]], metas, cal, just, fer)
    reg, cob = le_bases(pessoas, ini, fim)
    cod = {p["chave"]: f"P{i:02d}" for i, p in enumerate(sorted(pessoas, key=lambda x: x["chave"]), start=1)}
    cobertos = {"fev": {"AST", "RC", "CCFV", "DDS", "INOVA"}, "nov": {"CCFV", "INOVA"}, "s48": {"CCFV", "INOVA"},
                "jun": {"NOTIF", "PARE"}}
    periodos = [("fev/2026", "fev", D(2026, 2, 1), D(2026, 2, 28), D(2026, 2, 28)),
                ("nov/2026", "nov", D(2026, 11, 1), D(2026, 11, 30), D(2026, 11, 30)),
                ("2026-S48 (23–29/11)", "s48", D(2026, 11, 23), D(2026, 11, 29), D(2026, 11, 30)),
                ("jun/2026", "jun", D(2026, 6, 1), D(2026, 6, 30), D(2026, 6, 30))]
    out = [f"# Reconciliação do modelo v2 (RotinaV2) — cópias locais de {COPIA}", "",
           "Gerado por `python -I qualidade/scripts/reconcilia_v2.py` (regras R30–R46, `regras_v2.py`; configuração = sementes em `config/`).",
           f"Participantes: {sum(p['participa'] for p in pessoas)} de {len(pessoas)} no cadastro com e-mail; "
           f"dias úteis 2026 = {sum(r['util'] for r in cal.values())}; cotas geradas (fMetaDia 2026) = {len(cot)}; "
           f"dias úteis justificados que descontam = {len(just)}; registros (fRegistroRotina, participantes, 2026) = {len(reg)}.", "",
           "Cobertura das cópias (todas as linhas da planta): " + "; ".join(f"{k} {a:%d/%m/%Y}–{b:%d/%m/%Y}" for k, (a, b) in sorted(cob.items())) + ". ATP e T&M: sem export local.", "",
           "## Tabela de referência", "",
           "| Período (ref.) | Indicador | Realizado | Meta bruta | Meta descontada | Variação | Aderência | OK | Justificado | Pendente |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    detalhes = []
    for rot, chave_p, a, b, ref in periodos:
        for ind in IND:
            r = resumo(pessoas, cot, reg, a, b, ref, ind)
            if ind not in cobertos[chave_p]:
                if chave_p in ("fev", "nov") and ind not in ("NOTIF", "PARE"):
                    out.append(f"| {rot} ({ref:%d/%m}) | {ind} | s/ base | {n(r['bruta'])} | {n(r['desc'])} | — | — | — | — | — |")
                continue
            st = r["st"]
            out.append(f"| {rot} ({ref:%d/%m}) | {ind} | {r['real']} | {n(r['bruta'])} | {n(r['desc'])} | {n(r['var'])} | {pct(r['ader'])} | "
                       f"{st.get('OK', 0) if r['bruta'] is not None else '—'} | {st.get('Justificado', 0) if r['bruta'] is not None else '—'} | {st.get('Pendente', 0) if r['bruta'] is not None else '—'} |")
            if r["bruta"] is not None:
                det = [f"{cod[p['chave']]} {p['funcao']}: real {rr or 0} · meta {n(bb)} → {n(dd)} · {s}" for p, rr, bb, dd, s in r["linhas"] if bb is not None]
                detalhes.append((f"{rot} — {ind}", det))
    # treinamento
    tr = ler_xlsx(str(BASES / "Tabela de Treinamentos Vencidos ou Perto do Vencimento.xlsx"), so_abas=["Export"])["Export"]
    por_mat = {p["mat"]: p["chave"] for p in pessoas if p["mat"] and p["participa"]}
    linhas_tr = [r for r in tabela(tr, "Situação") if v2.texto(r["ID"]) in por_mat]
    venc = {por_mat[v2.texto(r["ID"])] for r in linhas_tr if v2.dobra(r["Situação"]) == "vencido"}
    ativos = [p for p in pessoas if v2.pessoa_ativa(p, FOTO_TREIN)]
    com_linha = {por_mat[v2.texto(r["ID"])] for r in linhas_tr}
    p_tr = v2.pct_treinamento(pessoas, FOTO_TREIN, venc)
    out += ["", f"**% Treinamento** (foto = cópia local de {FOTO_TREIN:%d/%m/%Y}): participantes ativos {len(ativos)}; com linha no export {len(com_linha)}; "
            f"com vencido {len(venc)} → **{pct(p_tr)}**. Situações das {len(linhas_tr)} linhas: "
            + ", ".join(f"{k} {v}" for k, v in Counter(r['Situação'] for r in linhas_tr).most_common()) + ".",
            "", "**Justificativas que descontam meta em 2026 (participantes, dia útil, por motivo):** "
            + ", ".join(f"{k} {v}" for k, v in por_motivo.most_common()) + f" (total {sum(por_motivo.values())}).", "",
            "## Detalhe por pessoa (código estável por e-mail; mapa só na máquina, não publicado)", ""]
    for tit, det in detalhes:
        out.append(f"<details><summary>{tit}</summary>\n\n" + "\n".join(f"- {x}" for x in det) + "\n\n</details>")
    txt = "\n".join(out) + "\n"
    if args.saida:
        Path(args.saida).write_text(txt, encoding="utf-8")
    print("\n".join(out[: out.index("## Detalhe por pessoa (código estável por e-mail; mapa só na máquina, não publicado)")]))


if __name__ == "__main__":
    main()
