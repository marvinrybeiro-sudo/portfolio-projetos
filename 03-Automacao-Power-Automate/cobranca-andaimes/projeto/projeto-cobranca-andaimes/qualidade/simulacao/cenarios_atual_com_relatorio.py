"""Cenários offline de fluxos/atual-com-relatorio. Rodar: python -I qualidade/simulacao/cenarios_atual_com_relatorio.py [--eager]"""
import json, pathlib, re, sys
AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI))
import simular as sim  # noqa: E402
sim.EAGER = "--eager" in sys.argv
D = json.loads((RAIZ / "fluxos/atual-com-relatorio/definition.json").read_text(encoding="utf-8"))
ORIG = json.loads((RAIZ / "fluxos/REFINARIA-02-COBRANCA-DE-ANDAIME-CONTRATADA/definition.json").read_text(encoding="utf-8-sig"))
falhas = []


def linha(area, tag):
    return {"AREA": area, "TAG": tag, "TIPO DE ANDAIME": "Tubular", "DATA DE MONTAGEM 2": "02/10/2026", "VIGÊNCIA": "38",
            "RECORRÊNCIA": "2", "SOLICITANTE": "S", "DESCRIÇÃO": "D", "STATUS": "MONTADO", "METRAGEM (ml)": "12", "VALOR (R$)": "100.5"}


LINHAS = [linha("ÁREA A", "A1"), linha("ÁREA A", "A2"), linha("ÁREA B", "B1"), linha("ÁREA C", "C1"), linha("ÁREA C", "C2"), linha("ÁREA C", "C3")]
RESP = {"ÁREA A": [("sr.a@exemplo.com", "jr.a@exemplo.com")], "ÁREA B": [("sr.b@exemplo.com", "jr.b@exemplo.com")],
        "ÁREA C": [("sr.c@exemplo.com", "jr.c@exemplo.com")]}


class Servico:
    def __init__(self, resp, falhar=()):
        self.resp, self.falhar = resp, set(falhar)

    def __call__(self, m, nome, op, p):
        if op == "GetItems" and "file" in p:
            return {"body/value": LINHAS, "body": {"value": LINHAS}}
        if op == "GetItems":
            area = re.search(r"AREA eq '(.*)'", p["$filter"]).group(1)
            v = [{"AREA": area, "E_x002d__x0020_MAIL_x0020_GR_x00": a, "E_x002d_MAIL_x0020_GR_x0020_JR": b} for a, b in self.resp.get(area, [])]
            return {"body/value": v, "body": {"value": v}}
        if any(f in p.get("emailMessage/To", "") for f in self.falhar):
            raise RuntimeError("Outlook: caixa indisponível (503)")
        m.emails.append((op, p))
        return {"body": {}}


def rodar(sv):
    m = sim.Motor(json.loads(json.dumps(D)), sv, "2026-11-10T12:00:00Z")
    m.verbose = False
    return m, m.rodar()


def ok(nome, c, info=""):
    print(f"  [{'OK ' if c else 'ERR'}] {nome}" + ("" if c else f" — {info}"))
    if not c:
        falhas.append(nome)


def txt(h):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).strip()


def ger(m):
    return [p for op, p in m.emails if op == "SharedMailboxSendEmailV2"]


def rel(m):
    return [p for op, p in m.emails if op == "SendEmailV2"]


def mo(nome, m, st):
    print(f"\n=== {nome}: {st}; e-mails a gerentes={len(ger(m))}; relatório={len(rel(m))}")
    for p in rel(m):
        print("    assunto:", p["emailMessage/Subject"])
        print("    corpo:", txt(p["emailMessage/Body"])[:600])


m0 = sim.Motor(json.loads(json.dumps(ORIG)), Servico(RESP), "2026-11-10T12:00:00Z"); m0.verbose = False; s0 = m0.rodar()
m, st = rodar(Servico(RESP))
mo("S1 tudo enviado", m, st)
ok("Succeeded", st == "Succeeded")
ok("envios aos gerentes idênticos aos do fluxo original (Para, Cc, assunto, corpo)", [p for _, p in m.emails if _ != "SendEmailV2"] == [p for _, p in m0.emails] and s0 == "Succeeded")
c = txt(rel(m)[0]["emailMessage/Body"]) if rel(m) else ""
ok("relatório: 3 e-mails, 6 linhas, 0 falhas, mês", rel(m) and rel(m)[0]["emailMessage/Subject"] == "[Andaimes Contratada-C] Relatório de envio – 11/2026: 3 e-mails, 0 falhas"
   and "E-mails enviados: 3 · Linhas enviadas: 6 · Falhas: 0 · Mês: 11/2026" in c, c[:200])
ok("Para do relatório = dono; Para da linha = os dois e-mails como saíram", rel(m)[0]["emailMessage/To"] == "usuario@exemplo.com"
   and "sr.b@exemplo.com ; jr.b@exemplo.com" in c)
m, st = rodar(Servico(RESP, falhar={"sr.b@"}))
mo("S2 1 falha no meio", m, st)
c = txt(rel(m)[0]["emailMessage/Body"]) if rel(m) else ""
ok("A e C enviados, laço continua", len(ger(m)) == 2)
ok("relatório com 2 e-mails, 1 falha e a mensagem de erro", "2 e-mails, 1 falhas" in rel(m)[0]["emailMessage/Subject"] and "Falhou : Outlook: caixa indisponível (503)" in c and "Linhas enviadas: 5" in c, c)
ok("execução Failed depois do relatório", st == "Failed")
m, st = rodar(Servico({k: v for k, v in RESP.items() if k != "ÁREA B"}))
mo("S3 área sem responsável (laço interno vazio)", m, st)
ok("2 e-mails, relatório enviado, Succeeded", len(ger(m)) == 2 and len(rel(m)) == 1 and st == "Succeeded" and "2 e-mails, 0 falhas" in rel(m)[0]["emailMessage/Subject"])
m, st = rodar(Servico({}))
mo("S4 nenhuma área com responsável", m, st)
ok("relatório 'nenhum e-mail', Succeeded", len(rel(m)) == 1 and "Nenhum e-mail foi tentado" in txt(rel(m)[0]["emailMessage/Body"]))
print("\n" + ("TODOS OS CENÁRIOS OK" if not falhas else "FALHARAM: " + ", ".join(falhas)))
sys.exit(1 if falhas else 0)
