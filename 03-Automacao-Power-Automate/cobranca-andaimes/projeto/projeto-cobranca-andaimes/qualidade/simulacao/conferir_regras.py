"""Confere, valor a valor, as expressões do fluxo v2-envio contra as funções de referência de qualidade/regras/test_regras.py.
Rodar:  python -I qualidade/simulacao/conferir_regras.py [--eager]      Sai com 1 se houver divergência.
Cobre R01, R02, R03, R04 e R05 com os valores dos testes e bordas extras. O lembrete usa as mesmas expressões (conferido
abaixo). Não substitui teste no serviço.
"""
import datetime as dt
import importlib.util
import json
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI))
import simular as sim  # noqa: E402

sim.EAGER = "--eager" in sys.argv
spec = importlib.util.spec_from_file_location("tr", RAIZ / "qualidade/regras/test_regras.py")
tr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tr)
ENV = json.loads((RAIZ / "fluxos/v2-envio/definition.json").read_text(encoding="utf-8"))
LEM = json.loads((RAIZ / "fluxos/v2-lembrete/definition.json").read_text(encoding="utf-8"))
t = ENV["actions"]["Executar_envio"]["actions"]
tl = LEM["actions"]["Executar_lembrete"]["actions"]
etapas = [t[n]["inputs"]["select"] for n in ("Normalizar_linhas", "Separar_fechamento", "Validar_formatos", "Classificar_linhas")]
iguais = all(t[n]["inputs"] == tl[n]["inputs"] for n in ("Ler_REPORT_EMAIL", "Normalizar_linhas", "Separar_fechamento", "Validar_formatos", "Classificar_linhas", "Colunas_ausentes"))
m = sim.Motor(ENV, None, "2026-10-10T12:00:00Z")
m.tipo = {}
c = sim.Ctx(m)
COLS = ["FECHAMENTO", "AREA", "N° OS", "TAG", "TIPO DE ANDAIME", "CLASSIFICAÇÃO", "DATA DE MONTAGEM 2", "VIGÊNCIA", "RECORRÊNCIA",
        "SOLICITANTE", "DESCRIÇÃO", "STATUS", "METRAGEM (ml)", "VALOR (R$)", "EMAIL DO ENVIO ", "STATUS COORDENAÇÃO"]
BASE = {k: "" for k in COLS}


def run(**k):
    row = dict(BASE, **k)
    for sel in etapas:
        c.item = row
        row = sim.avaliar(sel, c)
    return row


n = dif = 0


def cmp(regra, valor, fluxo, ref):
    global n, dif
    n += 1
    if fluxo != ref:
        dif += 1
        print(f"  {regra} DIVERGE {valor!r}: fluxo={fluxo!r} referência={ref!r}")


for v in ["ENVIAR", "  enviar ", "NAO ENVIAR", "NAO  ENVIAR", None, "   ", "NÃO ENVIAR", "ENVIAR?", "Enviar ", "NAO\tENVIAR",
          "NAO" + " " * 10 + "ENVIAR", "NAO" + " " * 40 + "ENVIAR", "NAO\nENVIAR", "ENVIAR\n", "\n", "\t enviar \t"]:
    cmp("R01/R02", v, run(**{"STATUS COORDENAÇÃO": v})["status_sit"], tr.status_coordenacao(v))
for v in ["HR NORMAL", "HR EXTRA", "PER.NOTURNO EX", "RECOBRANÇA", "FIXO", " fixo ", "HORA NORMAL", "HORA EXTRA", "NOTURNO", "NOTURNO EX",
          " noturno  ex ", " hora  normal ", "Recobrança", "per.noturno ex", "PER NOTURNO EX", "HH", None, "", "RECOBRANCA",
          "NOTURNO EXTRA", "HR NORMA", "\t hr  \t normal \t", "HR\nNORMAL"]:
    cmp("R03/R02", v, run(**{"CLASSIFICAÇÃO": v})["classif_sit"], tr.classificacao(v))
for v, ex in [("46266", (2026, 10, 10)), ("46266.5", (2026, 10, 10)), ("46266.0", (2026, 10, 10)), ("46357", (2027, 1, 10)),
              ("2026-09-01T00:00:00.000Z", (2026, 10, 10)), ("2026-09-01T00:00:00Z", (2026, 10, 10)), ("2026-09-01T00:00:00", (2026, 10, 10)),
              ("2026-09-01T00:00:00.000", (2026, 10, 10)), ("2026-09-01T00:00Z", (2026, 10, 10)), ("2026-09-01", (2026, 10, 10)),
              ("2026-13-01", (2026, 10, 10)), ("2026-09-01T", (2026, 10, 10)), ("2026-09", (2026, 10, 10)), ("2026/09/01", (2026, 10, 10)),
              ("2026-09-31", (2026, 10, 10)), ("2026-02-29", (2026, 3, 10)), ("2028-02-29", (2028, 3, 10)), ("2026-09-01Z", (2026, 10, 10)),
              ("2026-09-01T00:00:00.", (2026, 10, 10)), ("46235", (2026, 10, 10)), ("46296", (2026, 10, 10)), ("45901", (2026, 10, 10)),
              (None, (2026, 10, 10)), ("", (2026, 10, 10)), ("set/26", (2026, 10, 10)), ("01/09/2026", (2026, 10, 10)), ("46266.", (2026, 10, 10)),
              (".5", (2026, 10, 10)), ("1.2.3", (2026, 10, 10))]:
    m.agora = f"{ex[0]:04d}-{ex[1]:02d}-{ex[2]:02d}T12:00:00Z"
    alvo = tr.fechamento_alvo(dt.date(*ex))
    fl = run(FECHAMENTO=v)["mes"] == f"{alvo.year:04d}-{alvo.month:02d}"
    cmp("R05", v, fl, tr.entra_no_fechamento(v, dt.date(*ex)))
m.agora = "2026-10-10T12:00:00Z"
e = t["Fechamento_esta_na_aba"]["actions"]
for v in ["Fulano.X@exemplo.com", "a@exemplo.com; b@exemplo.com", "a@exemplo.com;A@exemplo.com;", "Área/diretoria não cadastrada",
          "Informe a diretoria", "GR JR sem e-mail cadastrado", "#N/D", None, "  ", "a@exemplo.com; sem-arroba", "a@b", "a@@b.com",
          "@b.com", "a@.com", "a@b.", "a b@c.com", "a@b.c", "a,b@c.com", "x@y.co ", "a@x.com;\tb@x.com"]:
    r = run(**{"EMAIL DO ENVIO ": v})
    m.out["Emails_unicos"] = [r["email"]]
    for k in ("Separar_partes_dos_emails", "Partes_dos_emails", "Partes_invalidas", "Emails_invalidos"):
        m.exec(k, e[k])
    cmp("R04", v, not r["email_vazio"] and r["email"] not in m.out["Emails_invalidos"], tr.emails_do_envio(v) is not None)
print(f"lembrete usa as mesmas expressões do envio: {iguais}")
print(f"casos: {n}; divergências: {dif}")
sys.exit(1 if dif or not iguais else 0)
