"""Gera prototipos/_comum/dados.js a partir da cópia local (só leitura).

Uso:  python -I prototipos/_comum/gera_dados.py
Lê   coleta/Contratada-A - Fechamento Mensal.xlsx  (tabelas Contratos, Hist_Medicao, Hist_Execucao,
     Programacao, Tags, Metas). Não grava nada na planilha.
Grava prototipos/_comum/dados.js (fora do Git: dados reais) e imprime os números de referência
que o protótipo mostra, para conferência do QA.

Regras replicadas aqui (o modelo semântico deve dar o mesmo resultado):
- Fechamento "AAAA-MM" = 21 do mês anterior a 20 do mês.
- Saldo R$ = Valor_OC - soma do Valor medido até o fechamento (inclusive).
- Variação em dias (TV) = Término realizado - Término previsto (Programacao), em dias; > 0 = atraso (A4).
  Início previsto não existe na carga inicial (era sobrescrito), por isso a variação é de término.
- Adicional R$ (por item) = MAX(0, Custo real - Custo previsto).
"""
import datetime as dt
import json
import pathlib
import re
import unicodedata

import openpyxl

RAIZ = pathlib.Path(__file__).resolve().parents[2]
PLANILHA = RAIZ / "coleta" / "Contratada-A - Fechamento Mensal.xlsx"
SAIDA = pathlib.Path(__file__).resolve().parent / "dados.js"

# Palavras sem conteúdo para os termos das justificativas (mesma lista vai para a spec Vega).
# "atraso(s)"/"antecipação" saem porque só repetem o sinal da variação em dias (redundância).
STOPWORDS = sorted(set("""
de da do das dos para com por que uma umas uns nos nas pela pelo pelos pelas como mais sem sobre
entre após apos até ate devido impacto impactos será sera foi foram ser está esta este estes estas
isso essa esse esses essas então tambem também onde quando aos às num numa seu sua seus suas
pois porem porém após durante feito feita sendo tendo estava havia teve tem ter além alem outro
outra outros outras ainda mesmo mesma assim cada qual quais contratada-a empresax realizado realizada
realizada realização realizacao referente relação relacao
atraso atrasos antecipação antecipacao
""".split()))
ROTULOS = re.compile(r"(prazo|impacto contratada-a|impacto empresax|custo)\s*:", re.I)


def fech_datas(rotulo):
    a, m = map(int, rotulo.split("-"))
    fim = dt.date(a, m, 20)
    ini = dt.date(a - 1, 12, 21) if m == 1 else dt.date(a, m - 1, 21)
    return ini, fim


def tabela(wb, nome):
    for ws in wb.worksheets:
        if nome in ws.tables:
            ref = ws.tables[nome].ref
            linhas = list(ws[ref])
            cab = [c.value for c in linhas[0]]
            return [dict(zip(cab, [c.value for c in l])) for l in linhas[1:]]
    raise KeyError(nome)


def termos(texto):
    """Mesma lógica da spec Vega: tira rótulos, minúsculas, só letras, >= 4 letras, sem stopwords."""
    if not texto:
        return []
    t = ROTULOS.sub(" ", texto).lower()
    t = re.sub(r"[^a-zà-ÿç]+", " ", t)
    return sorted({w for w in t.split() if len(w) >= 4 and w not in STOPWORDS})


def iso(d):
    return d.strftime("%Y-%m-%dT%H:%M") if d else None


def main():
    wb = openpyxl.load_workbook(PLANILHA, data_only=True, read_only=False)
    contratos = [c for c in tabela(wb, "Contratos") if c["ID_Contrato"]]
    medicao = [m for m in tabela(wb, "Hist_Medicao") if m["ID_Contrato"] and m["Fechamento"]]
    execu = [e for e in tabela(wb, "Hist_Execucao") if e["ID_Programacao"]]
    prog = {p["ID_Programacao"]: p for p in tabela(wb, "Programacao") if p["ID_Programacao"]}
    tags = {t["Tag"]: t for t in tabela(wb, "Tags") if t["Tag"]}
    metas = [m for m in tabela(wb, "Metas") if m["ID_Contrato"]]

    abertos = {m["Fechamento"] for m in tabela(wb, "Medicao") if m["Fechamento"]}  # aba visível (mês aberto)
    fechs = sorted({m["Fechamento"] for m in medicao} | {e["Fechamento"] for e in execu} | abertos)
    ultimo_exec = max(e["Fechamento"] for e in execu)
    ultimo_med = max(m["Fechamento"] for m in medicao)

    itens = []
    for e in execu:
        p = prog[e["ID_Programacao"]]
        prev, real = float(p["Custo_Previsto"] or 0), float(e["Custo real (R$)"] or 0)
        tp, tr = p["Termino_Previsto"], e["Término realizado"]
        dias = round((tr - tp).total_seconds() / 86400, 1) if tp and tr else None
        itens.append({
            "id": e["ID_Programacao"], "fech": e["Fechamento"], "contrato": p["ID_Contrato"],
            "tag": p["Tag"], "area": tags.get(p["Tag"], {}).get("Area"), "servico": p["Servico"],
            "tipo": p["Tipo"], "prev": round(prev, 2), "real": round(real, 2),
            "adic": round(max(0.0, real - prev), 2), "dias": dias,
            "termPrev": iso(tp), "termReal": iso(tr), "iniReal": iso(e["Início realizado"]),
            "hMon": round(float(e["Impacto Contratada-A (h)"] or 0), 1),
            "hAlu": round(float(e["Impacto EmpresaX (h)"] or 0), 1),
            "just": e["Justificativa"] or "", "termos": termos(e["Justificativa"]),
        })

    dados = {
        "fonte": "coleta/Contratada-A - Fechamento Mensal.xlsx (cópia local; carga inicial da planilha de controle de 16/11/2026)",
        "gerado": dt.datetime.now().strftime("%d/%m/%Y %H:%M"),
        "fechamentos": [{"id": f, "ini": fech_datas(f)[0].isoformat(), "fim": fech_datas(f)[1].isoformat()} for f in fechs],
        "ultimoExec": ultimo_exec, "abertos": sorted(abertos), "ultimoMed": ultimo_med,
        "contratos": [{
            "id": c["ID_Contrato"], "rotulo": c["Rotulo"], "frente": c["Frente"], "fornecedor": c["Fornecedor"],
            "recurso": c["Recurso"], "unidade": c["Unidade_Recurso"], "oc": float(c["Valor_OC_R$"] or 0),
            "hhContr": c["HH_Contratadas"], "ini": c["Inicio_Vigencia"].date().isoformat(),
            "fim": c["Fim_Vigencia"].date().isoformat()} for c in contratos],
        "medicao": [{"fech": m["Fechamento"], "contrato": m["ID_Contrato"], "valor": float(m["Valor medido (R$)"] or 0),
                     "pas": m["PAS (%)"]} for m in medicao],
        "tv": itens,
        "metas": [{"fech": m["Periodo_Fech"], "contrato": m["ID_Contrato"], "indicador": m["Indicador"],
                   "meta": m["Meta"], "fonte": m["Fonte_Meta"]} for m in metas],
        "stopwords": STOPWORDS,
        "tt": [], "hj": [], "soi": [],  # Hist_TT, Hist_HJ, Hist_SOI vazios na cópia local
    }
    SAIDA.write_text("// Gerado por gera_dados.py — dados REAIS da cópia local. Fora do Git.\nwindow.DADOS = "
                     + json.dumps(dados, ensure_ascii=False) + ";\n", encoding="utf-8")

    # ---- Números de referência (conferência) ----
    print(f"Fechamentos: {fechs[0]}..{fechs[-1]} | última execução {ultimo_exec} | última medição {ultimo_med}")
    oc_tot = sum(c["oc"] for c in dados["contratos"])
    med_tot = sum(m["valor"] for m in dados["medicao"])
    print(f"OC total R$ {oc_tot:,.2f} | medido acumulado R$ {med_tot:,.2f} | saldo R$ {oc_tot - med_tot:,.2f} ({1 - med_tot / oc_tot:.1%})")
    for c in dados["contratos"]:
        med = sum(m["valor"] for m in dados["medicao"] if m["contrato"] == c["id"])
        print(f"  {c['id']:8} OC {c['oc']:>16,.2f}  medido {med:>15,.2f}  saldo {c['oc'] - med:>16,.2f}  consumido {med / c['oc']:.1%}")
    prev = sum(i["prev"] for i in itens); real = sum(i["real"] for i in itens); adic = sum(i["adic"] for i in itens)
    print(f"TV itens {len(itens)} | previsto {prev:,.2f} | real {real:,.2f} | real-previsto {real - prev:,.2f} | adicional {adic:,.2f}")
    print(f"TV atrasados (>0 d) {sum(1 for i in itens if (i['dias'] or 0) > 0)} | hMon {sum(i['hMon'] for i in itens):.1f} | hAlu {sum(i['hAlu'] for i in itens):.1f}")
    for f in fechs:
        sel = [i for i in itens if i["fech"] == f]
        if sel:
            print(f"  {f}: n={len(sel)} prev={sum(i['prev'] for i in sel):,.0f} real={sum(i['real'] for i in sel):,.0f} "
                  f"adic={sum(i['adic'] for i in sel):,.0f} atras={sum(1 for i in sel if (i['dias'] or 0) > 0)}")
    cont = {}
    for i in itens:
        for w in i["termos"]:
            cont[w] = cont.get(w, 0) + 1
    print("Termos (itens que citam):", sorted(cont.items(), key=lambda x: -x[1])[:15])


if __name__ == "__main__":
    main()
