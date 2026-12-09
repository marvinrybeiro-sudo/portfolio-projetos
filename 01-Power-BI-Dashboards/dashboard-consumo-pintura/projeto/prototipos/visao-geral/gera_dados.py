"""Gera dados.js da Visão geral a partir da cópia local (só leitura). Uso: python -I prototipos/visao-geral/gera_dados.py
Regra: só linhas com STATUS FINANCEIRO preenchido (cabeçalhos de OS+mês). Mês = FECHAMENTO."""
import sys, json, datetime, os
raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(raiz, "qualidade", "scripts"))
from xlsx_lite import ler_xlsx
t = ler_xlsx(os.path.join(raiz, "db_local", "Consumo Pintura.xlsx"))["Sheet1"]
h = {n: i for i, n in enumerate(t[0])}
def mes(s): return (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(s))).strftime("%Y-%m")
def txt(v):  # números vindos do Excel (1701.0, 801330357.0) viram texto sem ".0"; texto só é aparado
    if v is None: return ""
    if isinstance(v, float) and v.is_integer(): return str(int(v))
    return str(v).strip()
reg = []
for l in t[1:]:
    if not l[h["STATUS FINANCEIRO"]] or l[h["FECHAMENTO"]] is None: continue
    reg.append({
        "m": mes(l[h["FECHAMENTO"]]), "a": l[h["ÁREA"]] or "(sem área)",
        "v": round(l[h["VALOR EXECUTADO (R$)"]] or 0, 6), "q": round(l[h["m² TOTAL"]] or 0, 6),
        "wo": txt(l[h["WO/ST/EDAP"]]) or "—", "os": txt(l[h["N° OS"]]) or "—",
        "t": txt(l[h["TAG"]]) or "(sem tag)",
        "d": (l[h["DESCRIÇÃO DO ORÇAMENTO"]] or "").strip()})
tv = sum(r["v"] for r in reg); tq = sum(r["q"] for r in reg)
print(len(reg), round(tv, 2), round(tq, 2), round(tv / tq, 2), len({r["t"] for r in reg}), "tags")
out = {"registros": reg, "mediaMensal": round(24000000 / 60, 2),
       "fonte": "Consumo Pintura.xlsx (dados fictícios gerados por dados-ficticios/gerar_dados_ficticios.py)",
       "gerado": datetime.date.today().isoformat()}
open(os.path.join(os.path.dirname(__file__), "dados.js"), "w", encoding="utf-8").write(
    "// DADOS FICTÍCIOS (dados-ficticios/gerar_dados_ficticios.py). Gerado por gera_dados.py\nwindow.DADOS = " + json.dumps(out, ensure_ascii=False) + ";\n")
