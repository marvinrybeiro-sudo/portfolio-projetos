"""Gera os dados FICTÍCIOS do Gerenciamento da Rotina (versão de portfólio).

Uso (na raiz do projeto):  python -I dados-ficticios/gerar_dados_ficticios.py

Grava (mesmas abas, colunas e formatos das planilhas reais, com conteúdo inventado):
  config/Pessoas.xlsx   (Pessoas, AliasATP)        config/Metas.xlsx    (Indicadores, Metas)
  config/Motivos.xlsx   (Motivos, DePara)           config/Feriados.xlsx (Feriados)
  contextocorporativo/DMS e planejamento/Gerenciamento da Rotina.xlsx  (grade de justificativas)
  contextocorporativo/DMS e planejamento/Projeto Gerencial PC&S.xlsx   (só as abas que os scripts leem:
                                                                        Organograma e Planilha2)
e reescreve prototipos/rotina-visao-geral/dados.js com contagens sorteadas (status e agregados recalculados).

Pessoas, matrículas (F0001…), e-mails (@exemplo.com), logins e contagens são fictícios (semente fixa).
As regras de negócio (metas por indicador, cadências, motivos que descontam a meta) seguem o projeto.
As bases brutas (DDS, Inspeção, CCFV, Inova, Notificação/PARE, Treinamento, Férias) não são publicadas.
"""
import datetime as dt
import json
import math
import os
import random
import unicodedata

from openpyxl import Workbook

random.seed(20261206)
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
D = dt.datetime

# (matrícula, nome, área, função, empresa, participa, origem, conferir)
PESSOAS = [
    ("F0012", "Bastos, Leonel R.", "Porto", "Coordenador", "EMPRESAX", "SIM", "Organograma + painel antigo", None),
    ("F0015", "Sobrinho, Valter M", "Porto", "Coordenador", "EMPRESAX", "SIM", "Organograma + painel antigo", None),
    ("F0016", "Siqueira, Vitor D", "Porto", "Coordenador", "EMPRESAX", "SIM", "Organograma + painel antigo", None),
    ("F0013", "Galvão, Wagner D", "Redução", "Coordenador", "EMPRESAX", "SIM", "Organograma + painel antigo", None),
    ("F0003", "Borges, Otávio R", "Redução", "Coordenador", "EMPRESAX", "SIM", "Organograma + painel antigo", None),
    ("F0023", "Peixoto, Davi S", "Redução", "Coordenador", "EMPRESAX", "SIM", "Só painel antigo", "Fora do Organograma: confirmar se participa da rotina"),
    ("F0011", "Fontes, Murilo C. F.", "Redução", "Coordenador", "EMPRESAX", "SIM", "Organograma + painel antigo", "Área no painel antigo = Refinaria"),
    ("F0014", "Fontes, Simone", "Redução", "Coordenador", "EMPRESAX", "SIM", "Organograma + painel antigo", None),
    ("F0024", "Andrade, Débora B", "Redução", "Coordenador", "EMPRESAX", "SIM", "Só painel antigo", "Fora do Organograma: confirmar se participa da rotina"),
    ("F0001", "Andrade, Caio N.", "Redução", "Coordenador", "EMPRESAX", "SIM", "Organograma + painel antigo", None),
    ("F0002", "Andrade, Luana C", "Redução", "Coordenador", "EMPRESAX", "SIM", "Organograma + painel antigo", None),
    ("F0004", "Andrade, Regina d", "Redução", "Coordenador", "EMPRESAX", "SIM", "Organograma + painel antigo", None),
    ("F0026", "Pimentel, Silvio R", "Refinaria", "Analista", "EMPRESAX", "SIM", "Só painel antigo", "Fora do Organograma: confirmar se participa da rotina"),
    (None, "Cardim, Mauro (Contratada-C)", "Refinaria", "Coordenador", "Contratada-C", "NÃO", "Só Organograma", "Empresa inferida do sufixo do nome; Fora do cadastro do painel antigo; Sem matrícula: Notificação/PARE, Treinamento e Férias não vinculam"),
    (None, "Falcão, Iara S", "Refinaria", "Coordenador", "EMPRESAX", "NÃO", "Organograma + painel antigo", "Sem e-mail: não entra no modelo até preencher; Sem matrícula: Notificação/PARE, Treinamento e Férias não vinculam"),
    ("F0025", "Viana, Edgar S", "Refinaria", "Coordenador", "EMPRESAX", "SIM", "Só painel antigo", "Fora do Organograma: confirmar se participa da rotina"),
    (None, "Brandão, Osvaldo S", "Refinaria", "Coordenador", "EMPRESAX", "SIM", "Só painel antigo", "Fora do Organograma: confirmar se participa da rotina; Sem matrícula: Notificação/PARE, Treinamento e Férias não vinculam"),
    ("F0006", "Valadares, Sérgio A.B.", "Refinaria", "Coordenador", "EMPRESAX", "SIM", "Organograma + painel antigo", None),
    ("F0005", "Queiroz, Gustavo", "Refinaria", "Coordenador", "EMPRESAX", "SIM", "Organograma + painel antigo", None),
    ("F0008", "Teles, Paula L", "Refinaria", "Coordenador", "EMPRESAX", "SIM", "Organograma + painel antigo", None),
    ("F0010", "Mendonça, Heitor P", "Refinaria", "Coordenador", "EMPRESAX", "SIM", "Organograma + painel antigo", None),
    ("F0009", "Camargo, Igor B", "Refinaria", "Coordenador", "EMPRESAX", "NÃO", "Organograma + painel antigo", "Excluída pelo filtro do relatório antigo (motivo não documentado)"),
    ("F0020", "Duarte, Nelson (Contratada-C)", "Refinaria", "Planejador", "Contratada-C", "SIM", "Organograma + painel antigo", None),
    ("F0018", "Moraes, Helena (Contratada-C)", "Refinaria", "Planejador", "Contratada-C", "SIM", "Organograma + painel antigo", None),
    ("F0019", "Borges, Yara (Contratada-C)", "Refinaria", "Planejador", "Contratada-C", "SIM", "Organograma + painel antigo", "Área corrigida de 'Refnaria' (Organograma)"),
    ("F0007", "Prates, Rui d", "Refinaria", "Planejador", "EMPRESAX", "SIM", "Organograma + painel antigo", "Função no painel antigo = Coordenador (muda a meta)"),
    ("F0021", "Siqueira, Bárbara (Contratada-C)", "Refinaria", "Planejador", "Contratada-C", "SIM", "Organograma + painel antigo", None),
    ("F0022", "Rezende, Lívia (Contratada-C)", "Refinaria", "Planejador", "Contratada-C", "SIM", "Organograma + painel antigo", None),
    ("F0017", "Lacerda, Rosana", "Refinaria", "Planejador", "EMPRESAX", "SIM", "Organograma + painel antigo", "Função no painel antigo = Analista"),
]
SEM_EMAIL = {"Falcão, Iara S"}
ALIAS = [  # (texto digitado na lista ATP, nome no cadastro ou None, observação)
    ("Rodolfo Rezende", None, "Fora do cadastro: não credita ninguém"),
    ("Caio N. Andrade", "Andrade, Caio N.", None),
    ("Murilo C. F. Fontes", "Fontes, Murilo C. F.", "No modelo antigo o de-para apagava o nome (check vazio)"),
    ("Wagner Galvão", "Galvão, Wagner D", None), ("Otávio Borges", "Borges, Otávio R", None),
    ("Paula Teles", "Teles, Paula L", None), ("Gustavo Queiroz", "Queiroz, Gustavo", None),
    ("Valter Sobrinho", "Sobrinho, Valter M", None),
    ("Rui Marçal", None, "No modelo antigo o de-para apagava o nome (check vazio); Fora do cadastro: não credita ninguém"),
    ("Rui Prates", "Prates, Rui d", None), ("Simone Fontes", "Fontes, Simone", None),
    ("Luana Andrade", "Andrade, Luana C", None), ("Regina Andrade", "Andrade, Regina d", None),
    ("Sérgio A.B. Valadares", "Valadares, Sérgio A.B.", None), ("Vitor Siqueira", "Siqueira, Vitor D", None),
    ("Igor Camargo", "Camargo, Igor B", None), ("Mendonça, Tatiane F", None, "Fora do cadastro: não credita ninguém"),
    ("Heitor Mendonça", "Mendonça, Heitor P", None),
]
PROC = "Procedimento PR-0028 R005 (aprovado em 30/03/2026), tabela 'Indicadores da rotina'"
OBS_META = "De 01/01 a 29/03/2026 vale a R005 por decisão D-1 (meta anterior não documentada) — marcar na tela"
INDICADORES = [
    ("ATP", "Inspeção de ATP", "EHS", "Contagem", 1, "Lista ATP (TIMEPLAN)", "1 item da lista = 1; crédito ao Aprovador (apelido → cadastro)", "Regra de transição D-2 — marcar na tela; crédito ao Aprovador a confirmar"),
    ("AST", "Inspeção de AST", "EHS", "Contagem", 2, "Lista Inspeção de Atividades (TIMEPLAN)", "Toda inspeção = 1, pelo autor (e-mail)", "Regra de transição D-2 até existir o campo 'tipo de inspeção' — marcar na tela"),
    ("RC", "Inspeção de Riscos Críticos", "EHS", "Contagem", 3, "Lista Inspeção de Atividades (TIMEPLAN)", "Inspeção com RISCO CRÍTICO IDENTIFICADO = SIM = 1, pelo autor", "Regra de transição D-2 — marcar na tela"),
    ("CCFV", "Registro de CCFV", "EHS", "Contagem", 4, "Export safetyincidentselfreport (PCI), Event Report Type = CCFV", "1 linha = 1, pelo CreatedBy (e-mail)", None),
    ("DDS", "Participação em DDS", "EHS", "Contagem", 5, "Lista DDS (TIMEPLAN)", "1 item = 1, pelo autor (e-mail)", None),
    ("TM", "Registro de tempos e movimentos", "Produtividade", "Contagem", 6, "Lista Produtividade (TIMEPLAN)", "1 item = 1, pelo autor (e-mail)", "Data = Data de Inicio (a confirmar)"),
    ("INOVA", "Inova / Atitude", "Pessoas", "Contagem", 7, "Export REPORT_INOVEMPRESAX (PCI), Sheet1", "1 iniciativa = 1, pelo Remetente; exclui Cancelado e Rascunho", "Status elegível a confirmar (D-6)"),
    ("NOTIF", "Notificação de Perigo", "EHS", "Contagem", 8, "Forms Notificação de Perigo e PARE (SITESEGURANCA)", "Ferramenta = Notificação de Perigo, pela matrícula", "Só contagem: sem meta nem status (D-3)"),
    ("PARE", "PARE", "EHS", "Contagem", 9, "Forms Notificação de Perigo e PARE (SITESEGURANCA)", "Ferramenta = PARE, pela matrícula", "Só contagem: sem meta nem status (D-3)"),
    ("TREIN", "Controle de treinamento", "Pessoas", "Percentual", 10, "Tabela de Treinamentos Vencidos ou Perto do Vencimento (TIMEPLAN), aba Export", "Pessoas sem vencido ÷ pessoas do cadastro (D-7)", "Foto: arquivo mais recente + fotos mensais guardadas"),
    ("FERIAS", "Controle de férias", "Pessoas", "Percentual", 11, "Controle de férias PC&S <ano> (TIMEPLAN), aba Férias", "Fórmula do 100% a definir (D-7 não definiu)", "Carregado como foto; sem medida até decisão"),
]
METAS = [("ATP", 1, "Diária", "Coordenador"), ("AST", 1, "Diária", "Coordenador"), ("RC", 1, "Diária", "Coordenador"),
         ("CCFV", 2, "Semanal", "Coordenador"), ("DDS", 3, "Semanal", "Coordenador"), ("TM", 1, "Semanal", "Coordenador"),
         ("INOVA", 2, "Mensal", "Todos"), ("TREIN", 1, "Mensal", "Todos"), ("FERIAS", 1, "Anual", "Todos")]
MOTIVOS = [
    ("FERIAS", "Férias", "SIM", 1, "Férias da própria pessoa"),
    ("SAUDE", "Saúde", "SIM", 2, "Atestado, exame, restrição médica, acompanhamento de saúde (sem detalhar o motivo)"),
    ("RESTRITO", "Restrito (sentido a confirmar)", "SIM", 3, "Células 'Restrita'/'Restrito' — confirmar se é restrição médica, de acesso ou outra"),
    ("PAS", "Avaliação PAS", "SIM", 4, "Avaliação PAS de contratada"),
    ("RDO", "RDO / medição", "SIM", 5, "Análise, aprovação ou baixa de RDO"),
    ("REUNIAO", "Reunião / apresentação / workshop", "SIM", 6, "Reuniões, apresentações (squad, Raio-X contratual) e workshops"),
    ("TREINAMENTO", "Treinamento / evento / visita", "SIM", 7, "Treinamentos, Copa de Segurança, programa de novatos, visitas técnicas"),
    ("APOIO", "Apoio a outra área / cobertura", "SIM", 8, "Apoio a processo ou área, cobertura de férias de outra pessoa, investigação"),
    ("FOLGA", "Folga / plantão", "SIM", 9, "Folga, folga de plantão, plantão"),
    ("FERIADO", "Feriado", "SIM", 10, "Rótulo 'feriado' (em dia útil sinaliza feriado local que falta na tabela de feriados)"),
    ("FIM_SEMANA", "Fim de semana", "SIM", 11, "Rótulo de sábado/domingo; em dia útil é provável erro de digitação"),
    ("OUTROS", "Outros (revisar)", "SIM", 12, "Texto que não se encaixa (home office, 'Ausente', números) — revisar com o dono"),
    ("NAO_MAPEADO", "Texto novo sem categoria", "SIM", 13, "Gerado pelo modelo quando aparece texto fora do de-para; atualizar a aba DePara"),
]
TEXTOS = [  # (texto como digitado na grade, código do motivo, peso no sorteio)
    ("Avaliação PAS", "PAS", 30), ("Férias", "FERIAS", 12), ("Restrita", "RESTRITO", 8), ("Restrito", "RESTRITO", 4),
    ("Atestado Médico", "SAUDE", 4), ("restrição medica", "SAUDE", 3), ("feriado", "FERIADO", 2),
    ("Apresentação squad", "REUNIAO", 3), ("Reunião/ apresentação de Raio X contratual", "REUNIAO", 2),
    ("Análise de RDOs", "RDO", 2), ("Workshop de planejamento", "REUNIAO", 2), ("Apoio Almoxarifado", "APOIO", 2),
    ("Cobertura de férias de colega", "APOIO", 1), ("Folga Plantão", "FOLGA", 1), ("Aprovação RDO", "RDO", 1),
    ("Treinamento Disseminadores", "TREINAMENTO", 1), ("Visita técnica a fornecedor", "TREINAMENTO", 1),
    ("Avaliação PAS Contratada-D", "PAS", 1), ("Investigação de incidente", "APOIO", 1), ("Home office", "OUTROS", 1),
    ("Ausente", "OUTROS", 1), ("Programa novatos", "TREINAMENTO", 1),
]
FERIADOS_NAC = [((1, 1), "Confraternização Universal"), ((4, 21), "Tiradentes"), ((5, 1), "Dia do Trabalho"),
                ((9, 7), "Independência do Brasil"), ((10, 12), "Nossa Senhora Aparecida"), ((11, 2), "Finados"),
                ((11, 15), "Proclamação da República"), ((11, 20), "Dia Nacional de Zumbi e da Consciência Negra"),
                ((12, 25), "Natal")]
MOVEIS = {2026: [((2, 16), "Carnaval (segunda-feira)"), ((2, 17), "Carnaval (terça-feira)"),
                 ((4, 3), "Sexta-feira Santa (Paixão de Cristo)"), ((6, 4), "Corpus Christi")],
          2027: [((2, 8), "Carnaval (segunda-feira)"), ((2, 9), "Carnaval (terça-feira)"),
                 ((3, 26), "Sexta-feira Santa (Paixão de Cristo)"), ((5, 27), "Corpus Christi")]}
LOCAIS = [((6, 29), "Feriado municipal (padroeiro)", "Municipal — sede"),
          ((7, 28), "Data magna estadual", "Estadual"),
          ((9, 8), "Aniversário do município-sede", "Municipal — sede"),
          ((12, 8), "Feriado municipal (padroeira)", "Municipal — sede")]
LEI = "Feriado nacional (Leis 662/1949, 6.802/1980 e 14.759/2023)"


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def email(nome):
    if nome in SEM_EMAIL:
        return None
    base = nome.split(" (")[0]
    sob, pre = [x.strip() for x in base.split(",")]
    return f"{sem_acento(pre.split()[0]).lower()}.{sem_acento(sob).lower()}@exemplo.com"


def salva(wb, rel):
    p = os.path.join(RAIZ, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    wb.save(p)
    print("gravado:", rel)


def planilha(abas):
    wb = Workbook()
    wb.remove(wb.active)
    for nome, linhas, formatos in abas:
        ws = wb.create_sheet(nome)
        for l in linhas:
            ws.append(list(l))
        for col, fmt in (formatos or {}).items():
            for i in range(2, ws.max_row + 1):
                ws.cell(i, col).number_format = fmt
    return wb


def config():
    cab = ("Matricula", "Nome", "Email", "Area", "Funcao", "Empresa", "ParticipaRotina", "DataEntrada", "DataSaida", "Origem", "Conferir")
    pes = [cab] + [(m, n, email(n), a, f, e, part, D(2026, 1, 1), None, o, c) for m, n, a, f, e, part, o, c in PESSOAS]
    ali = [("TextoDigitado", "Email", "NomeNoCadastro", "Observacao")] + \
          [(t, email(n) if n else None, n, o) for t, n, o in ALIAS]
    salva(planilha([("Pessoas", pes, {8: "dd/mm/yyyy"}), ("AliasATP", ali, None)]), "config/Pessoas.xlsx")

    ind = [("Indicador", "Nome", "Grupo", "Tipo", "Ordem", "FonteRealizado", "RegraContagem", "Observacao")] + INDICADORES
    met = [("Indicador", "Quantidade", "Cadencia", "Publico", "VigenciaInicio", "VigenciaFim", "Fonte", "Observacao")] + \
          [(i, q, c, p, D(2026, 1, 1), None, PROC, OBS_META) for i, q, c, p in METAS]
    salva(planilha([("Indicadores", ind, None), ("Metas", met, {5: "dd/mm/yyyy"})]), "config/Metas.xlsx")

    mot = [("CodMotivo", "Motivo", "DescontaMeta", "Ordem", "Descricao")] + MOTIVOS
    dep = [("TextoNormalizado", "CodMotivo", "ExemploOriginal", "Ocorrencias2026", "Conferir")]
    for t, cod, peso in TEXTOS:
        dep.append((sem_acento(t).lower(), cod, t, peso * random.randint(3, 9),
                    "Proposta do especialista-dados — revisar" + ("; confirmar se este texto justifica ausência" if cod in ("OUTROS", "RESTRITO") else "")))
    for t in ("Sábado", "Domingo", "sab", "dom"):
        dep.append((sem_acento(t).lower(), "FIM_SEMANA", t, random.randint(5, 40), "Proposta do especialista-dados — revisar"))
    salva(planilha([("Motivos", mot, None), ("DePara", dep, None)]), "config/Motivos.xlsx")

    fer = [("Data", "Nome", "Abrangencia", "Situacao", "Fonte")]
    for ano in (2026, 2027):
        itens = [(D(ano, m, d), n, "Nacional", "Confirmado", LEI) for (m, d), n in FERIADOS_NAC]
        itens += [(D(ano, m, d), n, "Nacional — ponto facultativo federal" if "Carnaval" in n or "Corpus" in n else "Nacional",
                   "Confirmado", "Já era feriado no modelo antigo (Feriados.tmdl)" if ano == 2026 else "Mesmo critério do modelo antigo; data calculada pela Páscoa")
                  for (m, d), n in MOVEIS[ano]]
        itens += [(D(ano, m, d), n, a, "A confirmar", "Candidato: confirmar no calendário local") for (m, d), n, a in LOCAIS]
        fer += sorted(itens)
    salva(planilha([("Feriados", fer, {1: "dd/mm/yyyy"})]), "config/Feriados.xlsx")


def justificativas():
    """Grade pessoa × dia de 2026 (linha 2 = cabeçalho; e-mail na coluna D; datas a partir da coluna E)."""
    dias = [dt.date(2026, 1, 1) + dt.timedelta(days=i) for i in range(365)]
    wb = Workbook()
    ws = wb.active
    ws.title = "Gerenciamento da Rotina"
    ws.append([None])
    ws.append([None, "Área", "Função", "Email"] + [D(d.year, d.month, d.day) for d in dias])
    textos, pesos = [t for t, _, _ in TEXTOS], [p for _, _, p in TEXTOS]
    for m, n, a, f, e, part, o, c in PESSOAS:
        if part != "SIM" or email(n) is None:
            continue
        linha = [None, a, f, email(n)] + [None] * 365
        marca_fds = random.random() < 0.25          # algumas pessoas marcam sábado/domingo, como na planilha real
        for i, d in enumerate(dias):
            if d.weekday() >= 5:
                if marca_fds:
                    linha[4 + i] = "Sábado" if d.weekday() == 5 else "Domingo"
                continue
            if random.random() < 0.06:
                linha[4 + i] = random.choices(textos, pesos)[0]
        ferias_ini = random.randint(30, 320)           # um bloco de férias contínuo
        for i in range(ferias_ini, ferias_ini + random.choice([10, 15, 20])):
            if dias[i].weekday() < 5:
                linha[4 + i] = "Férias"
        ws.append(linha)
    for j in range(5, 5 + 365):
        ws.cell(2, j).number_format = "d-mmm"
    ws.freeze_panes = "MA3"
    salva(wb, "contextocorporativo/DMS e planejamento/Gerenciamento da Rotina.xlsx")


def projeto_gerencial():
    org = [[None], [None, None, "Nome", "Área", "Função"]]
    pl2 = [[None], [None] * 6 + ["Nome", "Área", "Função", "Email", "login"]]
    k = 0
    for m, n, a, f, e, part, o, c in PESSOAS:
        if o.startswith("Só painel"):
            continue
        org.append([None, None, n, "Refnaria" if "Yara" in n else a, f])   # erro de digitação real preservado no fictício
        k += 1
        pl2.append([None] * 6 + [n, a, f, email(n) or "", f"usuario{k:02d}" if e == "EMPRESAX" else None])
    salva(planilha([("Organograma", org, None), ("Planilha2", pl2, None)]),
          "contextocorporativo/DMS e planejamento/Projeto Gerencial PC&S.xlsx")


def prototipo():
    """Sorteia o realizado de cada célula do protótipo e recalcula status, faltas e agregados (mesmas regras do gera_dados.py)."""
    p = os.path.join(RAIZ, "prototipos", "rotina-visao-geral", "dados.js")
    if not os.path.exists(p):
        return
    s = open(p, encoding="utf-8").read()
    j = json.loads(s[s.index("{"):s.rstrip().rstrip(";").rindex("}") + 1])
    pessoas = j["pessoas"]
    tipo = {per["id"]: per["tipo"] for per in j["periodos"]}
    cad = {i["id"]: i["cad"] for i in j["indicadores"]}

    def status(r, m, dj):
        if r >= m - 1e-9 and (m > 0 or r > 0):
            return "ok"
        return "just" if dj > 0 else "pend"
    for pid, linhas in j["celulas"].items():
        for l in linhas:
            l["dj"] = random.choice([0] * 6 + [1, 2, 3])
            for iid, c in l["c"].items():
                if c["s"] in ("ok", "just", "pend", "prog"):
                    m = c["m"]
                    c["r"] = max(0, int(round(m * random.uniform(0.2, 1.3))))
                    if c["s"] == "prog":
                        continue
                    djp = l["dj"] if cad[iid] != "mes" or tipo[pid] == "mes" else 0
                    c["s"] = status(c["r"], m, djp)
                    c.pop("f", None)
                    if c["s"] in ("pend", "just"):
                        c["f"] = math.ceil(m - c["r"] - 1e-9)
            ss = [c["s"] for c in l["c"].values()]
            l["sit"] = "pend" if "pend" in ss else "just" if "just" in ss else "ok" if "ok" in ss else "sd"
        for area in ["Todas"] + j["areas"]:
            ls = [l for l in linhas if area == "Todas" or pessoas[l["p"]]["area"] == area]
            ch = f"{pid}|{area}"
            j["resumo"][ch] = {"pessoas": len(ls), "pend": sum(l["sit"] == "pend" for l in ls),
                               "just": sum(l["sit"] == "just" for l in ls), "ok": sum(l["sit"] == "ok" for l in ls)}
            for a in j["aderencia"][ch]:
                if a["estado"] != "ok":
                    continue
                cs = [l["c"][a["i"]] for l in ls if l["c"][a["i"]]["s"] in ("ok", "just", "pend")]
                sm = sum(c["m"] for c in cs)
                a.update({"ad": round(sum(min(c["r"], c["m"]) for c in cs) / sm, 4) if sm else 0,
                          "real": sum(c["r"] for c in cs), "meta": round(sm, 1), "n": len(cs),
                          "nok": sum(c["s"] == "ok" for c in cs)})
            for t, v in j["contagens"][ch].items():
                if v is not None:
                    j["contagens"][ch][t] = random.randint(0, 3 * max(1, len(ls)))
    j["copia_em"] = "dados fictícios"
    open(p, "w", encoding="utf-8").write(
        "// DADOS FICTÍCIOS (dados-ficticios/gerar_dados_ficticios.py): nomes e contagens inventados.\nwindow.DADOS = "
        + json.dumps(j, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print("reescrito: prototipos/rotina-visao-geral/dados.js")


if __name__ == "__main__":
    config()
    justificativas()
    projeto_gerencial()
    prototipo()
