"""Cenários offline dos fluxos v2 (envio e lembrete). Rodar:  python -I qualidade/simulacao/cenarios.py [--eager] [--detalhe]

Executa as definições com `simular.py` e conectores falsos; confere o resultado esperado de cada cenário e sai com 1 se
algum falhar. Usa dados fictícios e, se existir, a cópia local da planilha (dados-locais/, fora do Git): da cópia da planilha (fictícia)
só imprime contagens e assuntos. Não substitui teste no serviço (ver pendencias.md, "Validar no serviço").
--eager: o if() avalia as duas pontas (pior caso). --detalhe: imprime o texto dos e-mails fictícios.
"""
import json
import pathlib
import re
import sys

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(RAIZ / "ferramentas"))
import simular as sim  # noqa: E402

ENVIO = json.loads((RAIZ / "fluxos/v2-envio/definition.json").read_text(encoding="utf-8"))
LEMB = json.loads((RAIZ / "fluxos/v2-lembrete/definition.json").read_text(encoding="utf-8"))
COL_E, COL_S = "EMAIL DO ENVIO ", "STATUS COORDENAÇÃO"
PLANILHA = RAIZ / "dados-locais/PLANILHA FINANCEIRA ANDAIME.xlsx"
DETALHE = "--detalhe" in sys.argv
sim.EAGER = "--eager" in sys.argv
sim_verbose = False
falhas = []


def linha(**k):
    base = {"FECHAMENTO": "46296", "AREA": "ÁREA A", "N° OS": "4500", "TAG": "AND-1", "TIPO DE ANDAIME": "Tubular",
            "CLASSIFICAÇÃO": "HR NORMAL", "DATA DE MONTAGEM 2": "02/10/2026", "VIGÊNCIA": "38", "RECORRÊNCIA": "2",
            "SOLICITANTE": "Sol <X> & Y", "DESCRIÇÃO": "Desc", "STATUS": "MONTADO", "METRAGEM (ml)": "12",
            "VALOR (R$)": "1234.56", COL_E: "gerente.jr1@exemplo.com", COL_S: "ENVIAR"}
    apelido = {"OS": "N° OS", "EMAIL": COL_E, "SC": COL_S, "CLASSIF": "CLASSIFICAÇÃO", "VALOR": "VALOR (R$)", "REC": "RECORRÊNCIA"}
    base.update({apelido.get(a, a): v for a, v in k.items()})
    return base


# execução em 10/11/2026 -> fechamento 10/2026 (série 46296 = 01/10/2026)
SINTETICAS = [
    linha(TAG="AND-0001"),
    linha(TAG="AND-0007", AREA=" área a ", EMAIL="Gerente.JR1@exemplo.com ", SC=" enviar "),
    linha(TAG="AND-0009", STATUS="DESMONTADO", CLASSIF="hora  normal"),
    linha(TAG="AND-B1", AREA="ÁREA B", CLASSIF="RECOBRANÇA"),
    linha(TAG="AND-C1", AREA="ÁREA C", EMAIL="a@exemplo.com; b@exemplo.com;A@exemplo.com;", CLASSIF="NOTURNO EX"),
    linha(TAG="AND-D1", AREA="D'ÁGUA", EMAIL="gerente.jr4@exemplo.com", CLASSIF="PER.NOTURNO EX"),
    linha(TAG="AND-0031", OS="4531", AREA="ÁREA F", EMAIL="Área/diretoria não cadastrada"),
    linha(TAG="AND-0031", OS="4588", AREA="ÁREA F", EMAIL="Área/diretoria não cadastrada"),
    linha(TAG="AND-0033", OS="4533", AREA="ÁREA G", EMAIL="Informe a diretoria"),
    linha(TAG="AND-0034", OS="4534", AREA="ÁREA H", EMAIL="GR JR sem e-mail cadastrado"),
    linha(TAG="AND-0035", OS="", AREA="ÁREA I", EMAIL="gerente.jr5@exemplo"),
    linha(TAG="AND-0036", OS="4536", CLASSIF="HR NORMA"),
    linha(TAG="AND-NA", AREA="ÁREA I", EMAIL="#N/D"),
    linha(TAG="AND-VZ", AREA="ÁREA I", EMAIL=""),
    linha(TAG="AND-MIX", AREA="ÁREA I", EMAIL="ok@exemplo.com; sem-arroba"),
    linha(TAG="AND-NE1", AREA="ÁREA C", SC="NAO\tENVIAR"),                 # R02: tab
    linha(TAG="AND-NE2", AREA="ÁREA C", SC="NAO" + " " * 10 + "ENVIAR"),   # R02: 10 espaços
    linha(TAG="AND-0044", OS="4544", AREA="ÁREA C", SC=""),
    linha(TAG="AND-0045", OS="4545", AREA="ÁREA C", SC="   "),
    linha(TAG="AND-TIL", AREA="ÁREA C", SC="NÃO ENVIAR"),                  # STATUS fora da lista
    linha(TAG="AND-FX", CLASSIF="FIXO"), linha(TAG="AND-HH", CLASSIF=" hh "), linha(TAG="AND-CV", CLASSIF=""),
    linha(TAG="AND-0050", OS="4450", FECHAMENTO="46266"),
    linha(TAG="AND-0051", OS="4451", FECHAMENTO="2026-09-01T00:00:00.000Z"),
    linha(TAG="AND-ISO", FECHAMENTO="2026-10-01T00:00:00.000Z", AREA="ÁREA E", EMAIL="gerente.jr3@exemplo.com"),
    linha(TAG="AND-FR", FECHAMENTO="46296.5", AREA="ÁREA E", EMAIL="gerente.jr3@exemplo.com", VALOR="", REC=""),
    linha(TAG="AND-NUM", AREA="ÁREA E", EMAIL="gerente.jr3@exemplo.com", VALOR="#N/D", REC="abc"),  # O4
    linha(TAG="AND-INV", FECHAMENTO="set/26"), linha(TAG="AND-VAZ", FECHAMENTO=""),
    linha(TAG="AND-DMA", FECHAMENTO="01/10/2026"), linha(TAG="AND-ANO", FECHAMENTO="45931"),
]


class Servico:
    def __init__(self, linhas, registro=None, falhar=()):
        self.linhas, self.registro, self.falhar = linhas, (registro if registro is not None else []), set(falhar)

    def __call__(self, m, nome, op, p):
        if nome in self.falhar:
            raise RuntimeError(f"falha simulada em {nome}")
        if op == "GetItems" and "file" in p:
            return {"body/value": self.linhas, "body": {"value": self.linhas}}
        if op == "GetItems":
            chave = re.fullmatch(r"Title eq '((?:[^']|'')*)'", p["$filter"]).group(1).replace("''", "'")
            achados = [r for r in self.registro if r["item/Title"] == chave][:1]
            return {"body/value": achados, "body": {"value": achados}}
        if op == "PostItem":
            self.registro.append(p)
            return {"body": {}}
        if op in ("SendEmailV2", "SharedMailboxSendEmailV2"):
            if p.get("emailMessage/To") in self.falhar:
                raise RuntimeError("Outlook")
            m.emails.append((op, p))
            return {"body": {}}
        raise KeyError(op)


def rodar(defin, servico, agora, teste=True, forcar=()):
    d = json.loads(json.dumps(defin))
    d["actions"]["Configuracao"]["inputs"]["modo_teste"] = teste
    m = sim.Motor(d, servico, agora)
    m.verbose = False
    m.forcar = set(forcar)
    return m, m.rodar()


def texto(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def ger(m):
    return [p for op, p in m.emails if op == "SharedMailboxSendEmailV2"]


def dono(m):
    return [p for op, p in m.emails if op == "SendEmailV2"]


def conferir(nome, cond, info=""):
    print(f"  [{'OK ' if cond else 'ERR'}] {nome}" + (f" — {info}" if info and not cond else ""))
    if not cond:
        falhas.append(nome)


def cabec(titulo, m, st, real=False):
    print(f"\n=== {titulo}: execução {st}; e-mails a gerentes={len(ger(m))}; ao dono={len(dono(m))}")
    for p in dono(m):
        print(f"    assunto: {p['emailMessage/Subject']}")
        if DETALHE and not real:
            print("    corpo: " + texto(p["emailMessage/Body"])[:3000])


AG, LG = "2026-11-10T12:00:00Z", "2026-11-09T19:00:00Z"

m, st = rodar(ENVIO, sv := Servico(SINTETICAS), AG)
cabec("E1 envio, modo teste", m, st)
corpo = texto(dono(m)[0]["emailMessage/Body"]) if dono(m) else ""
conferir("Succeeded", st == "Succeeded")
conferir("5 grupos, todos para o dono, sem Cc", len(ger(m)) == 5 and all(p["emailMessage/To"] == "usuario@exemplo.com" and not p["emailMessage/Cc"] for p in ger(m)))
conferir("assunto [TESTE] + texto atual", all(p["emailMessage/Subject"].startswith("[TESTE] ALERTA DESMONTAGEM DE ANDAIMES DA Contratada-C -  ") for p in ger(m)))
conferir("chaves TESTE |", all(r["item/Title"].startswith("TESTE | 2026-10 | ") for r in sv.registro) and len(sv.registro) == 5)
conferir("título separa ENVIAR e STATUS fora da lista",
         "9 linhas do fechamento 10/2026 marcadas ENVIAR não foram enviadas. 1 linha do fechamento 10/2026 está com STATUS COORDENAÇÃO fora da lista" in corpo
         and "10 linhas precisam de ação" in dono(m)[0]["emailMessage/Subject"], corpo[:300])
conferir("R02: tab e 10 espaços contam como NAO ENVIAR", "ÁREA C 2 2 AND-0044" in corpo, corpo)
conferir("O4: VALOR/RECORRÊNCIA não numéricos no resumo", 'AND-NUM · OS 4500 (VALOR "#N/D", RECORRÊNCIA "abc")' in corpo)
tab_e = [texto(p["emailMessage/Body"]) for p in ger(m) if p["emailMessage/Subject"].endswith("ÁREA E")][0]
conferir("O4: linha AND-NUM enviada com —", "AND-NUM Tubular 02/10/2026 38 — Sol" in tab_e and "R$ 1.234,56 —" not in tab_e)
conferir("R05: dd/mm/aaaa e ISO fora do mês vão para Ignoradas", "AND-DMA" in corpo and '"01/10/2026"' in corpo)

m2, st2 = rodar(ENVIO, Servico(SINTETICAS, sv.registro), AG)
cabec("E2 reexecução", m2, st2)
conferir("nada reenviado, 5 pulados", len(ger(m2)) == 0 and m2.vars["ja_enviados"] == 5)

m3, st3 = rodar(ENVIO, sv3 := Servico(SINTETICAS, falhar={"gerente.jr3@exemplo.com"}), AG, teste=False)
cabec("E3 produção, Outlook falha num grupo (C1)", m3, st3)
c3 = texto(dono(m3)[0]["emailMessage/Body"]) if dono(m3) else ""
conferir("resumo normal (não FALHA)", len(dono(m3)) == 1 and "FALHA" not in dono(m3)[0]["emailMessage/Subject"])
conferir("falha do Outlook em Precisa de ação", "Falha no envio para gerente.jr3@exemplo.com" in c3)
conferir("execução Failed depois do resumo", st3 == "Failed")
conferir("Para real + 8 cópias, sem prefixo", all(not p["emailMessage/To"].startswith("marvin") and p["emailMessage/Cc"].count(";") == 7
                                                  and not p["emailMessage/Subject"].startswith("[TESTE]") for p in ger(m3)))
conferir("grupo que falhou não registrado", not any("ÁREA E" in r["item/Title"] for r in sv3.registro) and len(sv3.registro) == 4)

for nome, falhar, esperado in (("E4 lista de registro inexistente", {"Buscar_registro_do_envio"}, "FALHA no fechamento 10/2026"),
                               ("E5 registro falha depois do envio", {"Registrar_envio"}, "FALHA no fechamento 10/2026"),
                               ("E6 Excel indisponível", {"Ler_REPORT_EMAIL"}, "FALHA no fechamento 10/2026")):
    mx, stx = rodar(ENVIO, Servico(SINTETICAS, falhar=falhar), AG)
    cabec(nome, mx, stx)
    conferir("Failed + e-mail de FALHA", stx == "Failed" and len(dono(mx)) == 1 and esperado in dono(mx)[0]["emailMessage/Subject"])
    if "Registrar_envio" in falhar:
        conferir("Enviados sem registro listados", "Enviados sem registro" in texto(dono(mx)[0]["emailMessage/Body"]))

sem_col = [{("EMAIL DO ENVIO" if k == COL_E else k): v for k, v in r.items() if k != COL_S} for r in SINTETICAS]
m7, st7 = rodar(ENVIO, Servico(sem_col), AG)
cabec("E7 coluna renomeada/ausente (C2)", m7, st7)
c7 = texto(dono(m7)[0]["emailMessage/Body"]) if dono(m7) else ""
conferir("nada enviado, Failed, FALHA com as colunas", st7 == "Failed" and not ger(m7) and len(dono(m7)) == 1
         and '"EMAIL DO ENVIO ", "STATUS COORDENAÇÃO"' in c7 and "faltam colunas" in dono(m7)[0]["emailMessage/Subject"], c7[:200])

mb1, sb1 = rodar(ENVIO, svb1 := Servico(SINTETICAS), AG, forcar={"Montar_tabela_do_grupo"})
cabec("B1 falha antes do envio (montagem do e-mail) (C3)", mb1, sb1)
cb1 = texto(dono(mb1)[0]["emailMessage/Body"]) if dono(mb1) else ""
conferir("nenhuma cobrança, nenhum registro, execução Failed", not ger(mb1) and not svb1.registro and sb1 == "Failed")
conferir("todas as linhas dos 5 grupos em Precisa de ação como falha de montagem",
         cb1.count("Falha ao montar o e-mail para") == len(mb1.out["Linhas_para_envio"]) == mb1.vars["linhas_com_falha"]
         and mb1.vars["grupos_com_falha"] == 5 and "FALHA" not in dono(mb1)[0]["emailMessage/Subject"], cb1[:400])
mb2, sb2 = rodar(ENVIO, Servico(SINTETICAS, falhar={"gerente.jr3@exemplo.com"}), AG, teste=False, forcar={"Montar_linhas_da_falha"})
cabec("B2 Outlook falha e a montagem da linha de falha também (C3)", mb2, sb2)
cb2 = texto(dono(mb2)[0]["emailMessage/Body"]) if dono(mb2) else ""
conferir("conferência de grupos acusa 1 de 5, assunto FALHA, Failed",
         sb2 == "Failed" and "Grupos sem resultado 1 de 5 grupo não foi enviado" in cb2 and "FALHA" in dono(mb2)[0]["emailMessage/Subject"], cb2[:400])
conferir("caso normal não mostra Grupos sem resultado", "Grupos sem resultado" not in corpo and "Grupos sem resultado" not in c3)
ren = [{("VALOR" if k == "VALOR (R$)" else k): v for k, v in r.items()} for r in SINTETICAS]
m10, st10 = rodar(ENVIO, Servico(ren), AG)
cabec("E10 coluna da tabela do gerente renomeada (C4)", m10, st10)
conferir("FALHA com \"VALOR (R$)\", nada enviado, Failed", st10 == "Failed" and not ger(m10)
         and '"VALOR (R$)"' in texto(dono(m10)[0]["emailMessage/Body"]))

m8, st8 = rodar(ENVIO, Servico([]), AG)
cabec("E8 tabela vazia", m8, st8)
conferir("trava: aviso sem fechamento, Succeeded", st8 == "Succeeded" and "não está na aba REPORT EMAIL" in dono(m8)[0]["emailMessage/Subject"])

m9, st9 = rodar(ENVIO, Servico([linha(FECHAMENTO="46357")]), "2027-01-10T12:00:00Z")
cabec("E9 virada do ano", m9, st9)
conferir("dezembro enviado em janeiro", len(ger(m9)) == 1 and "Fechamento 12/2026" in dono(m9)[0]["emailMessage/Subject"])

if PLANILHA.is_file():
    import xlsx_lite
    aba = xlsx_lite.ler_xlsx(str(PLANILHA))["REPORT EMAIL"]
    cab = aba[5]

    def reais(novas=True):
        areas, saida = {}, []
        for r in aba[6:]:
            d = {h: ("" if v is None else (str(int(v)) if isinstance(v, float) and v.is_integer() else str(v)))
                 for h, v in zip(cab, r) if h is not None}
            if not d.get("AREA", "").strip():
                continue
            if novas:
                a = d["AREA"].strip()
                i = areas.setdefault(a, len(areas) + 1)
                d[COL_E] = "Área/diretoria não cadastrada" if a.upper().startswith("PRECIPITA") else f"gr.jr{i}@exemplo.com"
                d[COL_S] = "ENVIAR" if len(saida) % 10 < 7 else ("NAO ENVIAR" if len(saida) % 10 < 9 else "")
            saida.append(d)
        return saida
    mr, sr = rodar(ENVIO, Servico(reais(novas=False)), AG)
    cabec(f"R1 cópia da planilha (fictícia) como está hoje (sem as 2 colunas novas)", mr, sr, real=True)
    conferir("FALHA por colunas ausentes, nada enviado", sr == "Failed" and not ger(mr))
    mr, sr = rodar(ENVIO, Servico(reais()), AG)
    cabec("R2 cópia da planilha (fictícia) 08/2026 em 10/11/2026", mr, sr, real=True)
    conferir("trava R05: nada enviado", sr == "Succeeded" and not ger(mr))
    mr, sr = rodar(ENVIO, Servico(reais()), "2026-09-10T12:00:00Z")
    cabec("R3 cópia da planilha (fictícia) 08/2026 em 10/09/2026", mr, sr, real=True)
    conferir("envia (um e-mail por grupo com linhas ENVIAR; dados fictícios)", sr == "Succeeded" and len(ger(mr)) >= 1 and mr.vars["linhas_enviadas"] >= 1)

print("\n######## LEMBRETE")
l1, s1 = rodar(LEMB, Servico(SINTETICAS), LG)
cabec("L1 cópia feita, pendências", l1, s1)
cl = texto(dono(l1)[0]["emailMessage/Body"]) if dono(l1) else ""
conferir("1 e-mail ao dono, Succeeded", s1 == "Succeeded" and len(l1.emails) == 1)
conferir("O10: STATUS fora da lista avisado", "STATUS COORDENAÇÃO fora da lista: 1 linha" in cl and "AND-TIL" in cl)
conferir("linha da LISTS EMAILS", "atualize a consulta da aba LISTS EMAILS" in cl)
l2, s2 = rodar(LEMB, Servico([linha(FECHAMENTO="46235")]), LG)
cabec("L2 cópia não feita", l2, s2)
conferir("pede a cópia", "Copie o fechamento 10/2026" in dono(l2)[0]["emailMessage/Subject"])
l3, s3 = rodar(LEMB, Servico([linha(TAG="T1"), linha(TAG="T2", SC="NAO ENVIAR"), linha(TAG="T3", CLASSIF="FIXO", SC="")]), LG)
cabec("L3 sem pendência", l3, s3)
conferir("nenhum e-mail", s3 == "Succeeded" and not l3.emails)
l4, s4 = rodar(LEMB, Servico([linha(TAG="T1", SC="ENVIAR?")]), LG)
cabec("L4 só STATUS fora da lista", l4, s4)
conferir("envia com assunto de STATUS", len(l4.emails) == 1 and "STATUS COORDENAÇÃO fora da lista" in dono(l4)[0]["emailMessage/Subject"])
l5, s5 = rodar(LEMB, Servico(sem_col), LG)
cabec("L5 coluna ausente (C2)", l5, s5)
conferir("FALHA com colunas, Failed", s5 == "Failed" and len(l5.emails) == 1 and "faltam colunas" in dono(l5)[0]["emailMessage/Subject"])
l7, s7 = rodar(LEMB, Servico(ren), LG)
cabec("L7 coluna da tabela do gerente renomeada (C4, aviso antecipado)", l7, s7)
conferir("FALHA com \"VALOR (R$)\", Failed", s7 == "Failed" and '"VALOR (R$)"' in texto(dono(l7)[0]["emailMessage/Body"]))
l6, s6 = rodar(LEMB, Servico(SINTETICAS, falhar={"Ler_REPORT_EMAIL"}), LG)
cabec("L6 Excel indisponível", l6, s6)
conferir("FALHA do lembrete, Failed", s6 == "Failed" and "FALHA no lembrete" in dono(l6)[0]["emailMessage/Subject"])
conferir("lembrete não tem ação de envio a gerentes", "SharedMailboxSendEmailV2" not in json.dumps(LEMB))

print(f"\n{'TODOS OS CENÁRIOS OK' if not falhas else 'FALHARAM: ' + ', '.join(falhas)}")
sys.exit(1 if falhas else 0)
