"""Gera as planilhas SEMENTE de configuração do modelo v2 em config/ (para o usuário revisar e subir ao SharePoint).

Uso:  python -I qualidade/scripts/gerar_config_semente.py
Lê (somente leitura): _backup/SemanticModel-2026-12-02/definition (cadastro, de-para da ATP e feriados digitados
no modelo antigo), contextocorporativo/DMS e planejamento/Projeto Gerencial PC&S.xlsx (Organograma, Planilha2) e
Gerenciamento da Rotina.xlsx (textos livres de justificativa). Grava: config/Pessoas.xlsx, config/Metas.xlsx,
config/Feriados.xlsx, config/Motivos.xlsx.

ATENÇÃO: rodar de novo SOBRESCREVE config/. Depois que o usuário editar as planilhas, a fonte da verdade é a
cópia no SharePoint — não regere sem combinar.
Decisões aplicadas: D-1 (metas R005 com vigência), D-4 (feriados), D-5 (motivos), D-6 (cadastro base Organograma).
"""
import base64
import datetime as dt
import json
import pathlib
import re
import sys
import zlib
from collections import Counter, defaultdict

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from xlsx_lite import escrever_xlsx, ler_xlsx  # noqa: E402
import regras_v2 as v2  # noqa: E402

RAIZ = AQUI.parent.parent
MODELO_ANTIGO = RAIZ / "_backup" / "SemanticModel-2026-12-02" / "definition"
PG = RAIZ / "contextocorporativo" / "DMS e planejamento" / "Projeto Gerencial PC&S.xlsx"
JUST = RAIZ / "contextocorporativo" / "DMS e planejamento" / "Gerenciamento da Rotina.xlsx"
SAIDA = RAIZ / "config"
INICIO_V1 = dt.date(2026, 1, 1)


def _b64(texto):
    return json.loads(zlib.decompress(base64.b64decode(re.search(r'Binary\.FromText\("([^"]+)"', texto).group(1)), -15))


def _chave_nome(t):
    """Sobrenome + 1º nome, sem acento/caixa/sufixo '(Contratada-C)' — casa 'Valadares, Sérgio A.B.' com 'Sérgio A.B. Valadares'."""
    t = re.sub(r"\(.*?\)", "", v2.dobra(t) or "")
    if "," in t:
        sob, pri = [x.strip() for x in t.split(",", 1)]
    else:
        partes = t.split()
        sob, pri = (partes[-1], partes[0]) if len(partes) > 1 else (t, "")
    return sob.split()[-1] if sob else "", pri.split()[0] if pri else ""


# ------------------------------------------------------------------------------------------- Pessoas
def _tabela(linhas, colunas):
    """Acha a linha de cabeçalho que contém todas as colunas e devolve as linhas seguintes com essas colunas."""
    i = next(j for j, l in enumerate(linhas) if all(c in l for c in colunas))
    idx = [linhas[i].index(c) for c in colunas]
    return [[l[k] for k in idx] for l in linhas[i + 1:] if l and v2.texto(l[idx[0]])]


def pessoas():
    antigo = _b64((MODELO_ANTIGO / "tables" / "dResponsavel.tmdl").read_text(encoding="utf-8"))
    excl_m = {"Cardim, Mauro (Contratada-C)", "Falcão, Iara S"}  # passo M do modelo antigo (R24)
    excl_rel = {"Camargo, Igor B"}  # filtro de relatório do modelo antigo (R24)
    pg = ler_xlsx(str(PG), so_abas=["Organograma", "Planilha2"])
    org = _tabela(pg["Organograma"], ["Nome", "Área", "Função"])
    p2 = _tabela(pg["Planilha2"], ["Nome", "Email"])
    email_p2 = {_chave_nome(n): v2.chave(e) for n, e in p2}
    ant = {}
    for nome, area, func, email, _login, _vs, mid, emp in antigo[1:]:
        ant[_chave_nome(nome)] = {"nome": nome, "area": area, "funcao": func, "email": v2.chave(email),
                                  "mat": v2.texto(mid), "emp": emp}
    linhas, vistos = [], set()
    for nome, area, func in org:
        k = _chave_nome(nome)
        vistos.add(k)
        a = ant.get(k, {})
        area_ok = "Refinaria" if v2.dobra(area) == "refnaria" else area
        conferir = []
        if v2.dobra(area) == "refnaria":
            conferir.append("Área corrigida de 'Refnaria' (Organograma)")
        if a and v2.dobra(a["area"]) != v2.dobra(area_ok):
            conferir.append(f"Área no painel antigo = {a['area']}")
        if a and v2.dobra(a["funcao"]) != v2.dobra(func):
            muda = "Coordenador" in (a["funcao"], func)
            conferir.append(f"Função no painel antigo = {a['funcao']}" + (" (muda a meta)" if muda else ""))
        email = a.get("email") or email_p2.get(k)
        emp = a.get("emp") or ("Contratada-C" if "(Contratada-C)" in nome else None)
        if not a.get("emp") and emp:
            conferir.append("Empresa inferida do sufixo (Contratada-C) do nome")
        if not a:
            conferir.append("Fora do cadastro do painel antigo")
        if not email:
            conferir.append("Sem e-mail: não entra no modelo até preencher")
        if not a.get("mat"):
            conferir.append("Sem matrícula: Notificação/PARE, Treinamento e Férias não vinculam")
        participa = "SIM"
        if nome in excl_m:
            participa = "NÃO"
            conferir.append("Excluída por nome no modelo antigo (motivo não documentado)")
        if nome in excl_rel:
            participa = "NÃO"
            conferir.append("Excluída pelo filtro do relatório antigo (motivo não documentado)")
        linhas.append([a.get("mat"), nome, email, area_ok, func, emp, participa, INICIO_V1, None,
                       "Organograma + painel antigo" if a else "Só Organograma", "; ".join(conferir) or None])
    for k, a in ant.items():
        if k in vistos:
            continue
        conferir = ["Fora do Organograma: confirmar se participa da rotina"]
        if not a["mat"]:
            conferir.append("Sem matrícula: Notificação/PARE, Treinamento e Férias não vinculam")
        participa = "NÃO" if a["nome"] in excl_m | excl_rel else "SIM"
        linhas.append([a["mat"], a["nome"], a["email"], a["area"], a["funcao"], a["emp"], participa, INICIO_V1, None,
                       "Só painel antigo", "; ".join(conferir)])
    linhas.sort(key=lambda l: (l[3] or "", l[4] or "", l[1]))
    cab = ["Matricula", "Nome", "Email", "Area", "Funcao", "Empresa", "ParticipaRotina", "DataEntrada", "DataSaida",
           "Origem", "Conferir"]
    # apelidos do aprovador da ATP (CheckAtpNome do modelo antigo) -> e-mail do cadastro
    de_para = _b64((MODELO_ANTIGO / "expressions.tmdl").read_text(encoding="utf-8"))
    por_nome = {_chave_nome(l[1]): l for l in linhas}
    alias = []
    for digitado, check in de_para:
        alvo = por_nome.get(_chave_nome(digitado))
        obs = []
        if v2.texto(check) is None:
            obs.append("No modelo antigo o de-para apagava o nome (check vazio)")
        if alvo is None:
            obs.append("Fora do cadastro: não credita ninguém")
        elif v2.texto(check) and _chave_nome(check) != _chave_nome(alvo[1]):
            obs.append(f"Modelo antigo mapeava para '{v2.texto(check)}', que não casa com o cadastro")
        alias.append([digitado, alvo[2] if alvo else None, alvo[1] if alvo else None, "; ".join(obs) or None])
    alias.sort(key=lambda l: v2.dobra(l[0]))
    return ([cab] + linhas, [["TextoDigitado", "Email", "NomeNoCadastro", "Observacao"]] + alias)


# ------------------------------------------------------------------------------------------- Metas
R005 = "Procedimento PR-0028 R005 (aprovado em 30/03/2026), tabela 'Indicadores da rotina'"
OBS_INICIO = "De 01/01 a 29/03/2026 vale a R005 por decisão D-1 (meta anterior não documentada) — marcar na tela"


def metas():
    ind = [
        ["Indicador", "Nome", "Grupo", "Tipo", "Ordem", "FonteRealizado", "RegraContagem", "Observacao"],
        ["ATP", "Inspeção de ATP", "EHS", "Contagem", 1, "Lista ATP (TIMEPLAN)", "1 item da lista = 1; crédito ao Aprovador (apelido → cadastro)", "Regra de transição D-2 — marcar na tela; crédito ao Aprovador a confirmar"],
        ["AST", "Inspeção de AST", "EHS", "Contagem", 2, "Lista Inspeção de Atividades (TIMEPLAN)", "Toda inspeção = 1, pelo autor (e-mail)", "Regra de transição D-2 até existir o campo 'tipo de inspeção' — marcar na tela"],
        ["RC", "Inspeção de Riscos Críticos", "EHS", "Contagem", 3, "Lista Inspeção de Atividades (TIMEPLAN)", "Inspeção com RISCO CRÍTICO IDENTIFICADO = SIM = 1, pelo autor", "Regra de transição D-2 — marcar na tela"],
        ["CCFV", "Registro de CCFV", "EHS", "Contagem", 4, "Export safetyincidentselfreport (PCI), Event Report Type = CCFV", "1 linha = 1, pelo CreatedBy (e-mail)", None],
        ["DDS", "Participação em DDS", "EHS", "Contagem", 5, "Lista DDS (TIMEPLAN)", "1 item = 1, pelo autor (e-mail)", None],
        ["TM", "Registro de tempos e movimentos", "Produtividade", "Contagem", 6, "Lista Produtividade (TIMEPLAN)", "1 item = 1, pelo autor (e-mail)", "Data = Data de Inicio (a confirmar)"],
        ["INOVA", "Inova / Atitude", "Pessoas", "Contagem", 7, "Export REPORT_INOVEMPRESAX (PCI), Sheet1", "1 iniciativa = 1, pelo Remetente; exclui Cancelado e Rascunho", "Status elegível a confirmar (D-6)"],
        ["NOTIF", "Notificação de Perigo", "EHS", "Contagem", 8, "Forms Notificação de Perigo e PARE (SITESEGURANCA)", "Ferramenta = Notificação de Perigo, pela matrícula", "Só contagem: sem meta nem status (D-3)"],
        ["PARE", "PARE", "EHS", "Contagem", 9, "Forms Notificação de Perigo e PARE (SITESEGURANCA)", "Ferramenta = PARE, pela matrícula", "Só contagem: sem meta nem status (D-3)"],
        ["TREIN", "Controle de treinamento", "Pessoas", "Percentual", 10, "Tabela de Treinamentos Vencidos ou Perto do Vencimento (TIMEPLAN), aba Export", "Pessoas sem vencido ÷ pessoas do cadastro (D-7)", "Foto: arquivo mais recente + fotos mensais guardadas"],
        ["FERIAS", "Controle de férias", "Pessoas", "Percentual", 11, "Controle de férias PC&S <ano> (TIMEPLAN), aba Férias", "Fórmula do 100% a definir (D-7 não definiu)", "Carregado como foto; sem medida até decisão"],
    ]
    met = [["Indicador", "Quantidade", "Cadencia", "Publico", "VigenciaInicio", "VigenciaFim", "Fonte", "Observacao"]]
    for cod, q, cad, pub in [("ATP", 1, "Diária", "Coordenador"), ("AST", 1, "Diária", "Coordenador"),
                             ("RC", 1, "Diária", "Coordenador"), ("CCFV", 2, "Semanal", "Coordenador"),
                             ("DDS", 3, "Semanal", "Coordenador"), ("TM", 1, "Semanal", "Coordenador"),
                             ("INOVA", 2, "Mensal", "Todos"), ("TREIN", 1, "Mensal", "Todos"),
                             ("FERIAS", 1, "Anual", "Todos")]:
        met.append([cod, q, cad, pub, INICIO_V1, None, R005, OBS_INICIO])
    return ind, met


# ------------------------------------------------------------------------------------------- Feriados
def pascoa(a):
    """Algoritmo de Meeus/Jones/Butcher (calendário gregoriano)."""
    b, c = divmod(a, 100)
    d, e = divmod(b, 4)
    g = (8 * b + 13) // 25
    h = (19 * (a % 19) + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a % 19 + 11 * h + 22 * l) // 451
    mes, dia = divmod(h + l - 7 * m + 114, 31)
    return dt.date(a, mes, dia + 1)


def feriados():
    antigos = {dt.date(int(a), int(m), int(d)) for a, m, d in re.findall(
        r"#date\((\d{4}), (\d{1,2}), (\d{1,2})\)", (MODELO_ANTIGO / "tables" / "Feriados.tmdl").read_text(encoding="utf-8"))}
    lei = "Feriado nacional (Leis 662/1949, 6.802/1980 e 14.759/2023)"
    linhas = []
    for ano in (2026, 2027):
        p = pascoa(ano)
        fixos = [((1, 1), "Confraternização Universal"), ((4, 21), "Tiradentes"), ((5, 1), "Dia do Trabalho"),
                 ((9, 7), "Independência do Brasil"), ((10, 12), "Nossa Senhora Aparecida"), ((11, 2), "Finados"),
                 ((11, 15), "Proclamação da República"), ((11, 20), "Dia Nacional de Zumbi e da Consciência Negra"),
                 ((12, 25), "Natal")]
        for (m, d), nome in fixos:
            linhas.append([dt.date(ano, m, d), nome, "Nacional", "Confirmado", lei])
        moveis = [(p - dt.timedelta(days=48), "Carnaval (segunda-feira)", "Nacional — ponto facultativo federal"),
                  (p - dt.timedelta(days=47), "Carnaval (terça-feira)", "Nacional — ponto facultativo federal"),
                  (p - dt.timedelta(days=2), "Sexta-feira Santa (Paixão de Cristo)", "Nacional"),
                  (p + dt.timedelta(days=60), "Corpus Christi", "Nacional — ponto facultativo federal")]
        for d, nome, abr in moveis:
            fonte = ("Já era feriado no modelo antigo (Feriados.tmdl)" if d in antigos
                     else "Mesmo critério do modelo antigo; data calculada pela Páscoa")
            linhas.append([d, nome, abr, "Confirmado", fonte])
        candidatos = [((6, 29), "São Pedro", "Municipal — sede",
                       "Candidato: 3 pessoas marcaram 'feriado' em 29/06/2026 na planilha de justificativas; confirmar no calendário municipal"),
                      ((7, 28), "Data magna estadual", "Estadual",
                       "Candidato: não encontrado nos arquivos do projeto; confirmar na lei estadual"),
                      ((9, 8), "Aniversário do município-sede", "Municipal — sede",
                       "Candidato: não encontrado nos arquivos do projeto; confirmar no calendário municipal"),
                      ((12, 8), "Nossa Senhora da Conceição", "Municipal — sede",
                       "Candidato: não encontrado nos arquivos do projeto; confirmar no calendário municipal")]
        for (m, d), nome, abr, fonte in candidatos:
            linhas.append([dt.date(ano, m, d), nome, abr, "A confirmar", fonte])
    faltam = antigos - {l[0] for l in linhas}
    assert not faltam, f"feriado do modelo antigo sem linha: {faltam}"
    linhas.sort(key=lambda l: l[0])
    return [["Data", "Nome", "Abrangencia", "Situacao", "Fonte"]] + linhas


# ------------------------------------------------------------------------------------------- Motivos
MOTIVOS = [
    # código, nome, ordem, descrição
    ("FERIAS", "Férias", 1, "Férias da própria pessoa"),
    ("SAUDE", "Saúde", 2, "Atestado, exame, restrição médica, acompanhamento de saúde (sem detalhar o motivo)"),
    ("RESTRITO", "Restrito (sentido a confirmar)", 3, "Células 'Restrita'/'Restrito' — confirmar se é restrição médica, de acesso ou outra"),
    ("PAS", "Avaliação PAS", 4, "Avaliação PAS de contratada"),
    ("RDO", "RDO / medição", 5, "Análise, aprovação ou baixa de RDO"),
    ("REUNIAO", "Reunião / apresentação / workshop", 6, "Reuniões, apresentações (squad, Raio-X contratual) e workshops"),
    ("TREINAMENTO", "Treinamento / evento / visita", 7, "Treinamentos, Copa de Segurança, programa de novatos, visitas técnicas"),
    ("APOIO", "Apoio a outra área / cobertura", 8, "Apoio a processo ou área, cobertura de férias de outra pessoa, investigação"),
    ("FOLGA", "Folga / plantão", 9, "Folga, folga de plantão, plantão"),
    ("FERIADO", "Feriado", 10, "Rótulo 'feriado' (em dia útil sinaliza feriado local que falta na tabela de feriados)"),
    ("FIM_SEMANA", "Fim de semana", 11, "Rótulo de sábado/domingo; em dia útil é provável erro de digitação"),
    ("OUTROS", "Outros (revisar)", 12, "Texto que não se encaixa (home office, 'Ausente', números) — revisar com o dono"),
    ("NAO_MAPEADO", "Texto novo sem categoria", 13, "Gerado pelo modelo quando aparece texto fora do de-para; atualizar a aba DePara"),
]
REGRAS = [
    ("FIM_SEMANA", r"^(sab|sabado|dom|domingo)$"),
    ("FERIADO", r"feriado"),
    ("APOIO", r"^ferias de (?!programada)"),
    ("FERIAS", r"ferias"),
    ("RESTRITO", r"^restrit[ao]$"),
    ("SAUDE", r"atestado|restricao|medic|doente|exame|cirurgia|saude"),
    ("PAS", r"avaliacao pas"),
    ("RDO", r"rdo"),
    ("APOIO", r"acompanhamento fechamento|investiga|apoio|processo|fluxo|recobranca|almoxarifado|acompanhamento de atividade|atualizacao de e-mails|trabalhista|escopo|analise de resultados|alerta desmontagem"),
    ("REUNIAO", r"reuniao|apresenta|workshop|squad|raio"),
    ("TREINAMENTO", r"treinamento|novatos|copa|visita|capacitacao"),
    ("FOLGA", r"folga|plantao"),
]


def classifica(k):
    for cod, rx in REGRAS:
        if re.search(rx, k):
            return cod
    return "OUTROS"


def motivos():
    abas = ler_xlsx(str(JUST))
    g = next(iter(abas.values()))
    i = next(j for j, l in enumerate(g) if "Email" in l)
    cont, exemplo = Counter(), {}
    ie = g[i].index("Email")
    for l in g[i + 1:]:
        for v in l[ie + 1:]:
            if v is None:
                continue
            k = v2.dobra(v)
            if k is None:
                continue
            cont[k] += 1
            exemplo.setdefault(k, v2.texto(v))
    cab_m = ["CodMotivo", "Motivo", "DescontaMeta", "Ordem", "Descricao"]
    mot = [cab_m] + [[c, n, "SIM", o, d] for c, n, o, d in MOTIVOS]
    dp = [["TextoNormalizado", "CodMotivo", "ExemploOriginal", "Ocorrencias2026", "Conferir"]]
    for k, n in sorted(cont.items(), key=lambda x: (-x[1], x[0])):
        cod = classifica(k)
        conf = "Proposta do especialista-dados — revisar"
        if k in ("copa do brasil", "home office", "ausente") or cod in ("OUTROS", "RESTRITO"):
            conf += "; confirmar se este texto justifica ausência"
        dp.append([k, cod, exemplo[k], int(n), conf])
    return mot, dp, sum(cont.values()), len(cont)


def main():
    SAIDA.mkdir(exist_ok=True)
    pes, alias = pessoas()
    escrever_xlsx(str(SAIDA / "Pessoas.xlsx"), {"Pessoas": pes, "AliasATP": alias},
                  larguras={"Pessoas": [11, 28, 34, 11, 13, 10, 15, 12, 12, 26, 70], "AliasATP": [26, 34, 28, 60]})
    ind, met = metas()
    escrever_xlsx(str(SAIDA / "Metas.xlsx"), {"Indicadores": ind, "Metas": met},
                  larguras={"Indicadores": [10, 32, 13, 11, 7, 50, 55, 60], "Metas": [10, 11, 10, 13, 14, 12, 60, 70]})
    fer = feriados()
    escrever_xlsx(str(SAIDA / "Feriados.xlsx"), {"Feriados": fer}, larguras={"Feriados": [12, 42, 34, 13, 90]})
    mot, dp, celulas, distintos = motivos()
    escrever_xlsx(str(SAIDA / "Motivos.xlsx"), {"Motivos": mot, "DePara": dp},
                  larguras={"Motivos": [13, 34, 13, 7, 90], "DePara": [45, 13, 45, 15, 50]})
    print(f"Pessoas: {len(pes) - 1} ({sum(1 for l in pes[1:] if l[6] == 'SIM')} participam) · AliasATP: {len(alias) - 1}")
    print(f"Indicadores: {len(ind) - 1} · Metas: {len(met) - 1}")
    print(f"Feriados: {len(fer) - 1} ({sum(1 for l in fer[1:] if l[3] == 'Confirmado')} confirmados)")
    print(f"Motivos: {len(mot) - 1} · DePara: {len(dp) - 1} textos normalizados de {distintos} ({celulas} células)")
    print("Categorias:", dict(Counter(l[1] for l in dp[1:])))


if __name__ == "__main__":
    main()
