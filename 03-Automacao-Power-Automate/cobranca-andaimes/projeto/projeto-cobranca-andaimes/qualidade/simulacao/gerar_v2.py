# Gerador das definições v2 (envio e lembrete). Uso: python -I qualidade/simulacao/gerar_v2.py <raiz-do-projeto>
# ATENÇÃO: a fonte da verdade é fluxos/<nome>/definition.json. Reescreve definition.json e pacote/ dos dois fluxos:
# só use se nada foi editado no designer (confira antes com ferramentas/flowdiff.py). Lê o fluxo atual e o contrato.
"""Gera fluxos/v2-envio e fluxos/v2-lembrete (definition.json + pacote/) a partir do fluxo atual. Só lê o fluxo atual."""
import copy
import json
import pathlib
import sys
import uuid

RAIZ = pathlib.Path(sys.argv[1])
ATUAL = RAIZ / "fluxos" / "REFINARIA-02-COBRANCA-DE-ANDAIME-CONTRATADA"
atual = json.loads((ATUAL / "definition.json").read_text(encoding="utf-8-sig"))
A = atual["actions"]
excel_atual = A["Listar_linhas_presentes_em_uma_tabela"]
envio_atual = A["For_each_2"]["actions"]["For_each"]["actions"]["Enviar_um_email_de_uma_caixa_de_correio_compartilhada_(V2)"]
sp_atual = A["For_each_2"]["actions"]["Obter_itens"]
P_ENVIO = envio_atual["inputs"]["parameters"]

CORPO_ATUAL = P_ENVIO["emailMessage/Body"]
assert CORPO_ATUAL.count("@{outputs('Compor')}") == 1
FIM_ASSUNTO = "@{items('For_each')?['AREA']}"
assert P_ENVIO["emailMessage/Subject"].endswith(FIM_ASSUNTO)
INICIO_ASSUNTO = P_ENVIO["emailMessage/Subject"][: -len(FIM_ASSUNTO)]
COPIAS = P_ENVIO["emailMessage/Cc"]
CAIXA = P_ENVIO["emailMessage/MailboxAddress"]
SITE = sp_atual["inputs"]["parameters"]["dataset"]
assert len([c for c in COPIAS.split(";") if c.strip()]) == 8

EMAIL_DONO = "usuario@exemplo.com"
_cols = json.loads((RAIZ / "qualidade" / "contrato-dados.json").read_text(encoding="utf-8"))["fontes"]["Andaimes"]["colunas"]
COLUNAS_TABELA_GERENTE = ["AREA", "TAG", "TIPO DE ANDAIME", "DATA DE MONTAGEM 2", "VIGÊNCIA", "RECORRÊNCIA", "SOLICITANTE",
                          "DESCRIÇÃO", "STATUS", "METRAGEM (ml)", "VALOR (R$)"]
COLUNAS_OBRIGATORIAS = list(dict.fromkeys([v.get("nome_exato", k) for k, v in _cols.items() if v.get("obrigatoria")]
                                          + ["STATUS COORDENAÇÃO"] + COLUNAS_TABELA_GERENTE))
assert all(c in _cols for c in COLUNAS_TABELA_GERENTE)
assert "EMAIL DO ENVIO " in COLUNAS_OBRIGATORIAS
LISTA_REGISTRO = "Registro de envios cobrança andaimes"
TZ = "E. South America Standard Time"
COL_EMAIL = "EMAIL DO ENVIO "  # nome exato, com espaço no fim (contrato)
COL_STATUS_COORD = "STATUS COORDENAÇÃO"

# ---------------------------------------------------------------- helpers de expressão (WDL, sem o @ inicial)
NBSP = "decodeUriComponent('%C2%A0')"


def q(s):
    return "'" + s.replace("'", "''") + "'"


def col(c):
    return f"item()?[{q(c)}]"


def S(c):
    """Texto da célula; nulo vira ''. Funciona com texto ou número."""
    return f"if(equals({col(c)}, null), '', string({col(c)}))"


def T(c):
    return f"trim({S(c)})"


TAB = "decodeUriComponent('%09')"
LF = "decodeUriComponent('%0A')"
CR = "decodeUriComponent('%0D')"


def colapsar(x):
    """7 passadas: até 128 espaços seguidos viram 1."""
    for _ in range(7):
        x = f"replace({x}, '  ', ' ')"
    return x


def WS(x):
    """R02: NBSP e tab viram espaço."""
    return f"replace(replace({x}, {NBSP}, ' '), {TAB}, ' ')"


def N(c):
    """R02: NBSP e tab viram espaço, espaços repetidos viram um, sem bordas, maiúsculas. Quebra de linha NÃO é tratada:
    o valor ganha a marca '¬', fica diferente de qualquer opção e cai em 'desconhecido' (como test_regras.normalizar)."""
    marca = f"if(or(contains({S(c)}, {LF}), contains({S(c)}, {CR})), '¬', '')"
    return f"concat({marca}, toUpper(trim({colapsar(WS(S(c)))})))"


def E(x):
    """Escapa para HTML."""
    return f"replace(replace(replace({x}, '&', '&amp;'), '<', '&lt;'), '>', '&gt;')"


EMAIL_BRUTO = f"trim({WS(S(COL_EMAIL))})"
EMAIL_CANON = f"toLower(trim(replace(replace({colapsar(WS(S(COL_EMAIL)))}, ' ;', ';'), '; ', ';')))"


def PL(n, sing, plur):
    return f"if(equals({n}, 1), {q(sing)}, {q(plur)})"


# estilos (prévia aprovada)
DIV = "font-family:Arial,sans-serif;color:#222"
P_TIT = "font-size:15px;line-height:1.45;margin:0 0 6px"
P_CTX = "font-size:13px;line-height:1.45;margin:0 0 8px;color:#444"
P_TXT = "font-size:13px;line-height:1.45;margin:0"
P_ROD = "font-size:12px;color:#555;margin:16px 0 0"
H3 = "font-size:14px;margin:16px 0 6px"
TABELA = "border-collapse:collapse;width:100%;font-size:13px"
TH = "border:1px solid #666;background:#E6E6E6;padding:5px;text-align:left"
THR = "border:1px solid #666;background:#E6E6E6;padding:5px;text-align:right"
TD = "border:1px solid #666;padding:5px"
TDR = TD + ";text-align:right"
# estilo da tabela do gerente: o mesmo do <style> do fluxo atual, agora inline
G_TABELA = "border:3px solid #000000;width:100%;border-collapse:collapse"
G_TH = "background:#CFCFCF;border:1px solid #000000;padding:5px;font-weight:bold"
G_TD = "border:1px solid #000000;padding:5px"


def td(x, estilo=TD):
    return f"'<td style=\"{estilo}\">', {x}, '</td>'"


def th(texto, estilo=TH):
    return f'<th style="{estilo}">{texto}</th>'


TAG_OS = ("concat(if(empty(item()?['tag_html']), '—', item()?['tag_html']), ' · ', "
          "if(empty(item()?['os_html']), '—', concat('OS ', item()?['os_html'])))")
CFG = "outputs('Configuracao')"
PAR = "outputs('Parametros_da_execucao')"
ROT = f"{PAR}?['fechamento_rotulo']"
LINK = f"'<a href=\"', {PAR}?['link_execucao'], '\">', {PAR}?['link_execucao'], '</a>'"


# ---------------------------------------------------------------- blocos de ações
def acao(tipo, depois=None, **campos):
    a = {"type": tipo, "runAfter": {} if depois is None else depois}
    a.update(campos)
    return a


def apos(nome, *estados):
    return {nome: list(estados or ["Succeeded"])}


def em_ordem(acoes, primeiro_runafter=None):
    """Encadeia as ações na ordem do dicionário (cada uma depois da anterior), salvo runAfter explícito."""
    saida, anterior = {}, None
    for nome, a in acoes.items():
        if a.get("runAfter") == "_seq":
            a["runAfter"] = {anterior: ["Succeeded"]} if anterior else (primeiro_runafter or {})
        saida[nome] = a
        anterior = nome
    return saida


def seq(tipo, **campos):
    a = {"type": tipo, "runAfter": "_seq"}
    a.update(campos)
    return a


def compose(valor):
    return seq("Compose", inputs=valor)


def query(origem, onde):
    return seq("Query", inputs={"from": origem, "where": onde})


def select(origem, sel):
    return seq("Select", inputs={"from": origem, "select": sel})


def set_var(nome, valor):
    return seq("SetVariable", inputs={"name": nome, "value": valor})


def iniciar(nome, tipo, valor):
    return seq("InitializeVariable", inputs={"variables": [{"name": nome, "type": tipo, "value": valor}]})


def se(expressao, sim, nao=None):
    a = seq("If", expression=expressao, actions=em_ordem(sim))
    if nao:
        a["else"] = {"actions": em_ordem(nao)}
    return a


def maior_que_zero(expr):
    return {"and": [{"greater": [f"@{expr}", 0]}]}


def email_ao_dono(assunto, corpo):
    return seq("OpenApiConnection", inputs={
        "host": {"apiId": "/providers/Microsoft.PowerApps/apis/shared_office365",
                 "connectionName": "shared_office365", "operationId": "SendEmailV2"},
        "parameters": {"emailMessage/To": f"@{CFG}?['email_dono']",
                       "emailMessage/Subject": assunto,
                       "emailMessage/Body": corpo,
                       "emailMessage/Importance": "Normal"}})


RETRY = {"type": "exponential", "count": 4, "interval": "PT1M", "minimumInterval": "PT1M", "maximumInterval": "PT10M"}


def ler_report_email():
    p = excel_atual["inputs"]["parameters"]
    return seq("OpenApiConnection",
               metadata={k: v for k, v in excel_atual["metadata"].items() if k != "operationMetadataId"},
               inputs={"host": {"apiId": "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness",
                                "connectionName": excel_atual["inputs"]["host"]["connectionName"],
                                "operationId": "GetItems"},
                       "parameters": {"source": p["source"], "drive": p["drive"], "file": p["file"], "table": p["table"],
                                      "dateTimeFormat": "ISO 8601",
                                      "extractSensitivityLabel": False, "fetchSensitivityLabelMetadata": False},
                       "retryPolicy": RETRY},
               runtimeConfiguration={"paginationPolicy": {"minimumItemCount": 5000}})


def normalizar_linhas():
    sel = {
        "fech": f"@{T('FECHAMENTO')}",
        "fech_pad": f"@concat({T('FECHAMENTO')}, 'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXX')",
        "area": f"@{T('AREA')}",
        "area_chave": f"@{N('AREA')}",
        "area_html": f"@{E(T('AREA'))}",
        "os_html": f"@{E(T('N° OS'))}",
        "tag_html": f"@{E(T('TAG'))}",
        "classif": f"@{N('CLASSIFICAÇÃO')}",
        "classif_html": f"@{E(T('CLASSIFICAÇÃO'))}",
        "status_coord": f"@{N(COL_STATUS_COORD)}",
        "status_coord_html": f"@{E(T(COL_STATUS_COORD))}",
        "email": f"@{EMAIL_CANON}",
        "email_bruto": f"@{EMAIL_BRUTO}",
        "email_html": f"@{E(EMAIL_BRUTO)}",
        "tipo": f"@{E(T('TIPO DE ANDAIME'))}",
        "data_montagem": f"@{E(T('DATA DE MONTAGEM 2'))}",
        "vigencia": f"@{E(T('VIGÊNCIA'))}",
        "rec_txt": f"@{T('RECORRÊNCIA')}",
        "rec_html": f"@{E(T('RECORRÊNCIA'))}",
        "solicitante": f"@{E(T('SOLICITANTE'))}",
        "descricao": f"@{E(T('DESCRIÇÃO'))}",
        "status": f"@{E(T('STATUS'))}",
        "metragem": f"@{E(T('METRAGEM (ml)'))}",
        "valor_txt": f"@{T('VALOR (R$)')}",
        "valor_html": f"@{E(T('VALOR (R$)'))}",
    }
    return select("@outputs('Ler_REPORT_EMAIL')?['body/value']", sel)


def sem_digitos(x):
    for d in "0123456789":
        x = f"replace({x}, '{d}', '')"
    return x


def mascara(x):
    for d in "012345678":
        x = f"replace({x}, '{d}', '9')"
    return x


def sem_ponto(x):
    return f"replace({x}, '.', '')"


def numero_ok(x):
    """-?d+(.d+)? sem regex; seguro mesmo se o if avaliar as duas pontas."""
    core = f"if(startsWith({x}, '-'), substring(concat({x}, ' '), 1, max(0, sub(length({x}), 1))), {x})"
    return (f"and(not(empty({core})), empty({sem_digitos(sem_ponto(core))}), "
            f"lessOrEquals(length(split({core}, '.')), 2), not(startsWith({core}, '.')), not(endsWith({core}, '.')))")


def separar_fechamento():
    """R05, parte 1: peças do FECHAMENTO (para manter cada expressão abaixo de 8.192 caracteres). O4: números."""
    f, pad = "item()?['fech']", "item()?['fech_pad']"
    ip = f"first(split({f}, '.'))"
    serial_ok = (f"and(not(empty({ip})), lessOrEquals(length({ip}), 6), lessOrEquals(length(split({f}, '.')), 2), "
                 f"not(endsWith({f}, '.')), empty({sem_digitos(sem_ponto(f))}))")
    y, mo, dd = f"substring({pad}, 0, 4)", f"substring({pad}, 5, 2)", f"substring({pad}, 8, 2)"
    dig = f"empty({sem_digitos(f'concat({y}, {mo}, {dd})')})"
    r = f"substring({pad}, 10, max(0, sub(length({f}), 10)))"
    tem_z = f"endsWith({r}, 'Z')"
    r2 = f"substring(concat({r}, 'X'), 0, if({tem_z}, sub(length({r}), 1), length({r})))"
    tracos = f"and(greaterOrEquals(length({f}), 10), equals(substring({pad}, 4, 1), '-'), equals(substring({pad}, 7, 1), '-'))"
    v, rc = "item()?['valor_txt']", "item()?['rec_txt']"
    props = [("fech_serie_ok", serial_ok), ("f_y", y), ("f_mo", mo), ("f_dd", dd), ("f_dig", dig), ("f_tracos", tracos),
             ("f_z", tem_z), ("f_mascara", mascara(r2)), ("valor_ok", numero_ok(v)), ("rec_ok", numero_ok(rc))]
    expr = "item()"
    for k, x in props:
        expr = f"addProperty({expr}, '{k}', {x})"
    return select("@body('Normalizar_linhas')", "@" + expr)


def validar_formatos():
    """R05, parte 2: ISO 8601 aaaa-mm-dd[Thh:mm[:ss[.f]]][Z] com data válida."""
    dig, y, mo, dd = "item()?['f_dig']", "item()?['f_y']", "item()?['f_mo']", "item()?['f_dd']"
    m, tem_z = "item()?['f_mascara']", "item()?['f_z']"
    ano_ok = f"greaterOrEquals(int(if({dig}, {y}, '0')), 1)"
    mes_n = f"int(if({dig}, {mo}, '0'))"
    mes_ok = f"and(greaterOrEquals({mes_n}, 1), lessOrEquals({mes_n}, 12))"
    ym_seguro = f"if(and({dig}, {ano_ok}, {mes_ok}), concat({y}, '-', {mo}), '2000-01')"
    ultimo = f"dayOfMonth(addDays(addToTime(concat({ym_seguro}, '-01T00:00:00Z'), 1, 'Month'), -1))"
    dia_n = f"int(if({dig}, {dd}, '0'))"
    resto_ok = (f"or(and(empty({m}), not({tem_z})), equals({m}, 'T99:99'), equals({m}, 'T99:99:99'), "
                f"and(startsWith({m}, 'T99:99:99.'), greater(length({m}), 10), "
                f"empty(replace(substring(concat({m}, 'XXXXXXXXXXX'), 10, max(0, sub(length({m}), 10))), '9', ''))))")
    iso_ok = (f"and(item()?['f_tracos'], {dig}, {ano_ok}, {mes_ok}, greaterOrEquals({dia_n}, 1), "
              f"lessOrEquals({dia_n}, {ultimo}), {resto_ok})")
    return select("@body('Separar_fechamento')", f"@addProperty(item(), 'fech_iso_ok', {iso_ok})")


def classificar_linhas():
    f = "item()?['fech']"
    ip = f"first(split({f}, '.'))"
    mes = (f"if(item()?['fech_serie_ok'], addDays('1899-12-30T00:00:00Z', int(if(item()?['fech_serie_ok'], {ip}, '0')), 'yyyy-MM'), "
           f"if(item()?['fech_iso_ok'], substring(concat({f}, 'XXXXXXX'), 0, 7), ''))")
    c = "item()?['classif']"
    classif = (f"if(or(empty({c}), equals({c}, 'FIXO'), equals({c}, 'HH')), 'fora', "
               f"if(contains(createArray('HR NORMAL', 'HR EXTRA', 'PER.NOTURNO EX', 'RECOBRANÇA', "
               f"'HORA NORMAL', 'HORA EXTRA', 'NOTURNO', 'NOTURNO EX'), {c}), 'entra', 'desconhecido'))")
    s_ = "item()?['status_coord']"
    status = (f"if(empty({s_}), 'sem analise', if(equals({s_}, 'ENVIAR'), 'enviar', "
              f"if(equals({s_}, 'NAO ENVIAR'), 'nao enviar', 'desconhecido')))")
    vazio = "empty(replace(replace(item()?['email'], ';', ''), ' ', ''))"
    v, rc = "item()?['valor_txt']", "item()?['rec_txt']"
    valor = (f"if(empty({v}), '—', if(item()?['valor_ok'], concat('R$ ', formatNumber(float(if(item()?['valor_ok'], {v}, '0')), 'N2', 'pt-BR')), '—'))")
    rec = f"if(empty({rc}), '—', if(item()?['rec_ok'], formatNumber(float(if(item()?['rec_ok'], {rc}, '0')), '0'), '—'))"
    num_inv = f"or(and(not(empty({v})), not(item()?['valor_ok'])), and(not(empty({rc})), not(item()?['rec_ok'])))"
    expr = (f"@addProperty(addProperty(addProperty(addProperty(addProperty(addProperty(addProperty(item(), 'mes', {mes}), "
            f"'classif_sit', {classif}), 'status_sit', {status}), 'email_vazio', {vazio}), 'valor', {valor}), "
            f"'recorrencia', {rec}), 'numero_invalido', {num_inv})")
    return select("@body('Validar_formatos')", expr)


def conferir_colunas(assunto, frase_extra):
    """C2: confere as chaves da 1ª linha lida contra as colunas obrigatórias do contrato + STATUS COORDENAÇÃO."""
    linhas = "outputs('Ler_REPORT_EMAIL')?['body/value']"
    lista = ", ".join(q(c) for c in COLUNAS_OBRIGATORIAS)
    n_aus = "length(body('Colunas_ausentes'))"
    aviso = em_ordem({
        "Nomes_das_colunas_ausentes": select("@body('Colunas_ausentes')", "@concat('\"', item(), '\"')"),
        "Montar_aviso_de_colunas": compose(
            f"@concat('<div style=\"{DIV}\"><p style=\"{P_TIT}\"><b>A tabela REPORT_EMAIL não tem ', "
            f"{PL(n_aus, 'esta coluna: ', 'estas colunas: ')}, join(body('Nomes_das_colunas_ausentes'), ', '), "
            f"'.</b> {frase_extra}</p><p style=\"{P_CTX}\">Crie a coluna ou corrija o cabeçalho com o nome exato, como está entre aspas acima "
            "(o EMAIL DO ENVIO termina com um espaço), e execute o fluxo de novo. Renomear um cabeçalho quebra o fluxo (ADR-001).</p>', "
            f"'<p style=\"{P_ROD}\">Execução de ', {PAR}?['data_execucao'], ' às ', {PAR}?['hora_execucao'], '. Link da execução: ', {LINK}, '.</p></div>')"),
        "Avisar_colunas_ausentes": email_ao_dono(assunto, "@outputs('Montar_aviso_de_colunas')"),
    })
    aviso["Encerrar_por_colunas_ausentes"] = acao("Terminate", apos("Avisar_colunas_ausentes", "Succeeded", "Failed", "TimedOut"),
                                                  inputs={"runStatus": "Failed", "runError": {
                                                      "code": "ColunaAusente",
                                                      "message": "Faltam colunas obrigatórias na tabela REPORT_EMAIL: ver o e-mail enviado ao dono."}})
    return {
        "Colunas_ausentes": query(f"@createArray({lista})",
                                  f"@and(not(empty({linhas})), not(contains(if(empty({linhas}), json('{{}}'), first({linhas})), item())))"),
        "Faltam_colunas": seq("If", expression=maior_que_zero(n_aus), actions=aviso),
    }


def validar_emails():
    """R04 sem laço: cada e-mail distinto é quebrado nas partes, e cada parte é conferida."""
    p = "item()?['parte']"
    d = f"last(split({p}, '@'))"
    valida = (f"and(equals(length(split({p}, '@')), 2), not(empty(first(split({p}, '@')))), "
              f"not(contains({p}, ' ')), not(contains({p}, ',')), not(contains({p}, decodeUriComponent('%09'))), "
              f"contains(substring(concat({d}, 'xx'), 1, max(0, sub(length({d}), 2))), '.'))")
    return {
        "Emails_das_linhas_ENVIAR": select("@body('Linhas_marcadas_ENVIAR')", "@item()?['email']"),
        "Emails_unicos": compose("@union(body('Emails_das_linhas_ENVIAR'), body('Emails_das_linhas_ENVIAR'))"),
        "Separar_partes_dos_emails": select("@outputs('Emails_unicos')",
                                            "@concat(item(), '¦', replace(item(), ';', concat('¶', item(), '¦')))"),
        "Partes_dos_emails": select("@split(join(body('Separar_partes_dos_emails'), '¶'), '¶')",
                                    {"email": "@first(split(item(), '¦'))", "parte": "@trim(last(split(item(), '¦')))"}),
        "Partes_invalidas": query("@body('Partes_dos_emails')", f"@and(not(empty({p})), not({valida}))"),
        "Emails_invalidos": select("@body('Partes_invalidas')", "@item()?['email']"),
    }


def parametros(lembrete=False):
    teste = f"not(equals(toLower(string({CFG}?['modo_teste'])), 'false'))"
    agora = f"convertFromUtc(utcNow(), '{TZ}')"
    p = {
        "teste": f"@{teste}",
        "prefixo": f"@if({teste}, '[TESTE] ', '')",
        "data_execucao": f"@convertFromUtc(utcNow(), '{TZ}', 'dd/MM/yyyy')",
        "hora_execucao": f"@convertFromUtc(utcNow(), '{TZ}', 'HH:mm')",
        "fechamento": f"@formatDateTime(addDays(startOfMonth({agora}), -1), 'yyyy-MM')",
        "fechamento_rotulo": f"@formatDateTime(addDays(startOfMonth({agora}), -1), 'MM/yyyy')",
        "link_execucao": ("@concat('https://make.powerautomate.com/environments/', workflow()?['tags']?['environmentName'], "
                          "'/flows/', workflow()?['name'], '/runs/', workflow()?['run']?['name'])"),
    }
    if lembrete:
        p["data_envio"] = f"@concat('10/', convertFromUtc(utcNow(), '{TZ}', 'MM/yyyy'))"
    return compose(p)


def gatilho(dia, hora):
    return {"Recorrencia_mensal": {"type": "Recurrence", "recurrence": {
        "frequency": "Month", "interval": 1, "startTime": f"2026-12-{dia:02d}T{hora}:00", "timeZone": TZ}}}


def falha(escopo, assunto_expr, corpo_expr, depois):
    acoes = em_ordem({
        "Listar_acoes_com_falha": query(f"@result('{escopo}')", "@equals(item()?['status'], 'Failed')"),
        "Nomes_das_acoes_com_falha": select("@body('Listar_acoes_com_falha')", "@item()?['name']"),
        **corpo_expr,
    })
    acoes["Avisar_dono_da_falha"] = email_ao_dono(assunto_expr, "@outputs('Montar_aviso_de_falha')")
    acoes = em_ordem(acoes)
    acoes["Encerrar_como_falha"] = acao("Terminate", apos("Avisar_dono_da_falha", "Succeeded", "Failed", "TimedOut"),
                                        inputs={"runStatus": "Failed", "runError": {
                                            "code": "ProcessoFalhou",
                                            "message": "Ver o e-mail de FALHA enviado ao dono e o histórico desta execução."}})
    return acao("Scope", depois, actions=acoes)


SCHEMA = "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#"


def definicao(gatilhos, acoes):
    return {"$schema": SCHEMA, "contentVersion": "1.0.0.0",
            "parameters": {"$authentication": {"defaultValue": {}, "type": "SecureObject"},
                           "$connections": {"defaultValue": {}, "type": "Object"}},
            "triggers": gatilhos, "actions": acoes}


# ================================================================ FLUXO A: ENVIO
def fluxo_envio():
    cfg = compose({
        "_leia": ("Ponto único de configuração: edite só os valores. modo_teste = true: todos os e-mails vão só para "
                  "email_dono, sem Cc, com [TESTE] no assunto, e o registro usa a chave 'TESTE | ...'. Para produção, "
                  "troque para false (sem aspas). lista_registro: A CONFIRMAR, a lista ainda não existe (pendência 5)."),
        "modo_teste": True,
        "email_dono": EMAIL_DONO,
        "copias": COPIAS,
        "caixa_envio": CAIXA,
        "site_registro": SITE,
        "lista_registro": LISTA_REGISTRO,
    })

    # ---- dentro do laço de grupos
    dados = f"outputs('Dados_do_grupo')"
    linha_gerente = ("@concat('<tr>', " + ", ".join(
        td(f"item()?['{k}']", G_TD) for k in
        ("area_html", "tag_html", "tipo", "data_montagem", "vigencia", "recorrencia", "solicitante",
         "descricao", "status", "metragem", "valor")) + f", '<td style=\"{G_TD}\"></td>', '</tr>')")
    cab = "".join(th(t, G_TH) for t in ("Área", "TAG", "Tipo", "Data de Montagem", "Vigência (dias)", "Recorrência",
                                        "Solicitante", "Descrição", "Status", "Metragem (ml)", "Valor", "Observações"))
    tabela_gerente = (f'<table style="{G_TABELA}"><thead><tr>{cab}</tr></thead><tbody>'
                      "@{join(body('Montar_linhas_da_tabela'), '')}</tbody></table>")
    corpo_gerente = CORPO_ATUAL.replace("@{outputs('Compor')}", "@{outputs('Montar_tabela_do_grupo')}")
    para_html = E(f"replace({dados}?['para'], ';', '; ')")
    linha_falha = ("@concat('<tr>', " + ", ".join([
        td("if(empty(item()?['os_html']), '—', item()?['os_html'])"),
        td("if(empty(item()?['tag_html']), '—', item()?['tag_html'])"),
        td("item()?['area_html']"),
        td(f"if(equals(actions('Enviar_cobranca_ao_gerente')?['status'], 'Skipped'), concat('Falha ao montar o e-mail para ', {para_html}), "
           f"concat('Falha no envio para ', {para_html}, ' (erro do Outlook)'))"),
        td("'Executar de novo: o que já foi enviado não se repete'")]) + ", '</tr>')")

    sim = {
        "Montar_linhas_da_tabela": select("@body('Linhas_do_grupo')", linha_gerente),
        "Montar_tabela_do_grupo": compose(tabela_gerente),
        "Enviar_cobranca_ao_gerente": seq("OpenApiConnection", inputs={
            "host": {"apiId": "/providers/Microsoft.PowerApps/apis/shared_office365",
                     "connectionName": "shared_office365", "operationId": "SharedMailboxSendEmailV2"},
            "parameters": {
                "emailMessage/MailboxAddress": f"@{CFG}?['caixa_envio']",
                "emailMessage/To": f"@if({PAR}?['teste'], {CFG}?['email_dono'], {dados}?['para'])",
                "emailMessage/Subject": "@{" + PAR + "?['prefixo']}" + INICIO_ASSUNTO + "@{" + dados + "?['area']}",
                "emailMessage/Body": corpo_gerente,
                "emailMessage/Cc": f"@if({PAR}?['teste'], '', {CFG}?['copias'])",
                "emailMessage/Importance": "Normal"}}),
        "Guardar_enviado": seq("AppendToArrayVariable", inputs={"name": "enviados", "value": {
            "area_html": f"@{dados}?['area_html']", "para": f"@{dados}?['para']", "linhas": f"@{dados}?['linhas']"}}),
        "Somar_linhas_enviadas": seq("IncrementVariable", inputs={"name": "linhas_enviadas", "value": f"@{dados}?['linhas']"}),
        "Registrar_envio": seq("OpenApiConnection", inputs={
            "host": {"apiId": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline",
                     "connectionName": "shared_sharepointonline", "operationId": "PostItem"},
            "parameters": {"dataset": f"@{CFG}?['site_registro']", "table": f"@{CFG}?['lista_registro']",
                           "item/Title": f"@{dados}?['chave']", "item/Mes": f"@{PAR}?['fechamento']",
                           "item/Area": f"@{dados}?['area']", "item/Email": f"@{dados}?['para']",
                           "item/Linhas": f"@{dados}?['linhas']", "item/EnviadoEm": "@utcNow()",
                           "item/Execucao": f"@{PAR}?['link_execucao']"}}),
    }
    sim = em_ordem(sim)
    CHAVE_HTML = E(dados + "?['chave']")
    sim["Guardar_registro_pendente"] = acao("AppendToStringVariable", apos("Registrar_envio", "Failed", "TimedOut"), inputs={
        "name": "registros_pendentes",
        "value": f"@concat('<li>', {dados}?['area_html'], ' (', {para_html}, '): Título <b>', {CHAVE_HTML}, '</b></li>')"})
    sim["Montar_linhas_da_falha"] = acao("Select", apos("Enviar_cobranca_ao_gerente", "Failed", "TimedOut", "Skipped"),
                                         inputs={"from": "@body('Linhas_do_grupo')", "select": linha_falha})
    sim["Guardar_falha_de_envio"] = acao("AppendToStringVariable", apos("Montar_linhas_da_falha"),
                                         inputs={"name": "falhas_html", "value": "@join(body('Montar_linhas_da_falha'), '')"})
    sim["Somar_linhas_com_falha"] = acao("IncrementVariable", apos("Guardar_falha_de_envio"),
                                         inputs={"name": "linhas_com_falha", "value": f"@{dados}?['linhas']"})
    # C1: única ação terminal do ramo; junta a cadeia do envio e a cadeia da falha
    sim["Contar_grupo_com_falha"] = acao("IncrementVariable", apos("Somar_linhas_com_falha"),
                                         inputs={"name": "grupos_com_falha", "value": 1})
    sim["Fim_do_grupo"] = acao("Compose", {"Guardar_registro_pendente": ["Succeeded", "Skipped", "Failed", "TimedOut"],
                                           "Contar_grupo_com_falha": ["Succeeded", "Skipped"]},
                               inputs="@outputs('Dados_do_grupo')?['chave']")

    grupo = items = "items('Para_cada_grupo')"
    laco_grupos = em_ordem({
        "Linhas_do_grupo": query("@body('Linhas_para_envio')",
                                 f"@and(equals(item()?['area_chave'], {grupo}?['area_chave']), equals(item()?['email'], {grupo}?['email']))"),
        "Destinatarios_do_grupo": query(f"@split({grupo}?['email'], ';')", "@not(empty(trim(item())))"),
        "Dados_do_grupo": compose({
            "area": "@first(body('Linhas_do_grupo'))?['area']",
            "area_html": "@first(body('Linhas_do_grupo'))?['area_html']",
            "para": "@join(union(body('Destinatarios_do_grupo'), body('Destinatarios_do_grupo')), ';')",
            "chave": (f"@concat(if({PAR}?['teste'], 'TESTE | ', ''), {PAR}?['fechamento'], ' | ', "
                      f"{grupo}?['area_chave'], ' | ', {grupo}?['email'])"),
            "linhas": "@length(body('Linhas_do_grupo'))"}),
        "Buscar_registro_do_envio": seq("OpenApiConnection", inputs={
            "host": {"apiId": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline",
                     "connectionName": "shared_sharepointonline", "operationId": "GetItems"},
            "parameters": {"dataset": f"@{CFG}?['site_registro']", "table": f"@{CFG}?['lista_registro']",
                           "$filter": f"@concat('Title eq ''', replace({dados}?['chave'], '''', ''''''), '''')",
                           "$top": 1}}),
        "Ainda_nao_enviado": seq("If", expression={"and": [{"equals": [
            "@length(outputs('Buscar_registro_do_envio')?['body/value'])", 0]}]}, actions=sim,
            **{"else": {"actions": em_ordem({"Contar_ja_enviado": seq("IncrementVariable", inputs={"name": "ja_enviados", "value": 1})})}}),
    })

    # ---- "Precisa de ação" (linhas)
    motivo = ("if(equals(item()?['status_sit'], 'desconhecido'), concat('STATUS COORDENAÇÃO fora da lista: \"', item()?['status_coord_html'], '\"'), "
              "if(equals(item()?['classif_sit'], 'desconhecido'), concat('Classificação desconhecida: \"', item()?['classif_html'], '\" (fora da lista e das equivalências)'), "
              "if(item()?['email_vazio'], 'EMAIL DO ENVIO vazio', "
              "if(contains(item()?['email'], '@'), concat('E-mail inválido em EMAIL DO ENVIO: \"', item()?['email_html'], '\"'), "
              "concat('EMAIL DO ENVIO = \"', item()?['email_html'], '\"')))))")
    lista_sp = "na lista do SharePoint, atualizar a consulta da aba LISTS EMAILS e executar de novo"
    o_que_fazer = ("if(equals(item()?['status_sit'], 'desconhecido'), 'Marcar ENVIAR ou NAO ENVIAR em STATUS COORDENAÇÃO na aba REPORT EMAIL e executar de novo', "
                   "if(equals(item()?['classif_sit'], 'desconhecido'), 'Corrigir a CLASSIFICAÇÃO na aba REPORT EMAIL para uma opção da lista e executar de novo', "
                   "if(item()?['email_vazio'], 'Conferir a fórmula do EMAIL DO ENVIO na aba REPORT EMAIL e executar de novo', "
                   f"if(equals(item()?['email'], 'área/diretoria não cadastrada'), 'Cadastrar a área {lista_sp}', "
                   "if(equals(item()?['email'], 'informe a diretoria'), 'Preencher a DIRETORIA da linha na aba REPORT EMAIL e executar de novo', "
                   f"if(equals(item()?['email'], 'gr jr sem e-mail cadastrado'), 'Cadastrar o e-mail do GR JR da área {lista_sp}', "
                   f"if(contains(item()?['email'], '@'), 'Corrigir o e-mail {lista_sp}', "
                   "'Conferir a fórmula do EMAIL DO ENVIO na aba REPORT EMAIL e executar de novo')))))))")
    linha_acao = ("@concat('<tr>', " + ", ".join([
        td("if(empty(item()?['os_html']), '—', item()?['os_html'])"),
        td("if(empty(item()?['tag_html']), '—', item()?['tag_html'])"),
        td("item()?['area_html']"), td(motivo), td(o_que_fazer)]) + ", '</tr>')")

    area = "items('Para_cada_area_nao_enviada')"
    laco_areas = em_ordem({
        "Linhas_da_area_nao_enviada": query("@body('Linhas_nao_enviadas')", f"@equals(item()?['area_chave'], {area})"),
        "Sem_analise_da_area": query("@body('Linhas_da_area_nao_enviada')", "@equals(item()?['status_sit'], 'sem analise')"),
        "Identificar_sem_analise_da_area": select("@body('Sem_analise_da_area')", f"@{TAG_OS}"),
        "Guardar_area_nao_enviada": seq("AppendToStringVariable", inputs={"name": "nao_enviados_html", "value": (
            "@concat('<tr>', " + ", ".join([
                td("first(body('Linhas_da_area_nao_enviada'))?['area_html']"),
                td("string(sub(length(body('Linhas_da_area_nao_enviada')), length(body('Sem_analise_da_area'))))", TDR),
                td("string(length(body('Sem_analise_da_area')))", TDR),
                td("if(empty(body('Identificar_sem_analise_da_area')), '—', join(body('Identificar_sem_analise_da_area'), ', '))")]) + ", '</tr>')")}),
    })

    NUM_INV_TXT = (f"@concat({TAG_OS}, ' (', if(and(not(empty(item()?['valor_txt'])), not(item()?['valor_ok'])), "
                   "concat('VALOR \"', item()?['valor_html'], '\"'), ''), "
                   "if(and(not(empty(item()?['valor_txt'])), not(item()?['valor_ok']), not(empty(item()?['rec_txt'])), not(item()?['rec_ok'])), ', ', ''), "
                   "if(and(not(empty(item()?['rec_txt'])), not(item()?['rec_ok'])), concat('RECORRÊNCIA \"', item()?['rec_html'], '\"'), ''), ')')")
    com_fechamento = {
        "Linhas_elegiveis": query("@body('Linhas_do_fechamento')", "@not(equals(item()?['classif_sit'], 'fora'))"),
        "Linhas_marcadas_ENVIAR": query("@body('Linhas_elegiveis')", "@equals(item()?['status_sit'], 'enviar')"),
        **validar_emails(),
        "Linhas_para_envio": query("@body('Linhas_marcadas_ENVIAR')",
                                   "@and(equals(item()?['classif_sit'], 'entra'), not(item()?['email_vazio']), "
                                   "not(contains(body('Emails_invalidos'), item()?['email'])))"),
        "Linhas_que_precisam_de_acao": query("@body('Linhas_elegiveis')",
                                             "@or(equals(item()?['status_sit'], 'desconhecido'), and(equals(item()?['status_sit'], 'enviar'), "
                                             "or(equals(item()?['classif_sit'], 'desconhecido'), item()?['email_vazio'], "
                                             "contains(body('Emails_invalidos'), item()?['email']))))"),
        "Montar_precisa_de_acao": select("@body('Linhas_que_precisam_de_acao')", linha_acao),
        "Linhas_com_status_fora_da_lista": query("@body('Linhas_elegiveis')", "@equals(item()?['status_sit'], 'desconhecido')"),
        "Linhas_com_numero_invalido": query("@body('Linhas_elegiveis')", "@item()?['numero_invalido']"),
        "Identificar_numero_invalido": select("@body('Linhas_com_numero_invalido')", NUM_INV_TXT),
        "Linhas_nao_enviadas": query("@body('Linhas_elegiveis')",
                                     "@or(equals(item()?['status_sit'], 'nao enviar'), equals(item()?['status_sit'], 'sem analise'))"),
        "Areas_nao_enviadas": select("@body('Linhas_nao_enviadas')", "@item()?['area_chave']"),
        "Areas_nao_enviadas_unicas": compose("@union(body('Areas_nao_enviadas'), body('Areas_nao_enviadas'))"),
        "Para_cada_area_nao_enviada": seq("Foreach", foreach="@outputs('Areas_nao_enviadas_unicas')", actions=laco_areas,
                                          runtimeConfiguration={"concurrency": {"repetitions": 1}}),
        "Listar_grupos": select("@body('Linhas_para_envio')",
                                {"area_chave": "@item()?['area_chave']", "email": "@item()?['email']"}),
        "Grupos_unicos": compose("@union(body('Listar_grupos'), body('Listar_grupos'))"),
        "Marcar_etapa_envio": set_var("etapa", "Enviar os e-mails aos gerentes"),
        "Para_cada_grupo": seq("Foreach", foreach="@outputs('Grupos_unicos')", actions=laco_grupos,
                               runtimeConfiguration={"concurrency": {"repetitions": 1}}),
    }

    LO = "length(body('Linhas_de_outro_fechamento'))"
    secao_ignoradas = (
        f"@if(greater(length(body('Linhas_de_outro_fechamento')), 0), concat('<h3 style=\"{H3}\">Ignoradas: outro fechamento</h3>"
        f"<p style=\"{P_TXT}\">', string(length(body('Linhas_de_outro_fechamento'))), "
        f"{PL(LO, ' linha do fechamento ', ' linhas do fechamento ')}, "
        f"outputs('Fechamentos_ignorados'), "
        f"{PL(LO, ' sobrou na aba REPORT EMAIL e não foi enviada: ', ' sobraram na aba REPORT EMAIL e não foram enviadas: ')}, "
        "join(body('Identificar_ignoradas'), ', '), '.</p>'), '')")
    rotulo_outro = ("@" + E("if(empty(item()?['mes']), if(empty(item()?['fech']), 'vazio', concat('\"', item()?['fech'], '\"')), "
                            "concat(substring(concat(item()?['mes'], '0000000'), 5, 2), '/', substring(concat(item()?['mes'], '0000000'), 0, 4)))"))

    try_ = em_ordem({
        "Marcar_etapa_leitura": set_var("etapa", "Ler a aba REPORT EMAIL"),
        "Ler_REPORT_EMAIL": ler_report_email(),
        **conferir_colunas(f"@concat({PAR}?['prefixo'], '[Andaimes Contratada-C] FALHA no fechamento ', {ROT}, ': faltam colunas na aba REPORT EMAIL')",
                           "Nenhum e-mail foi enviado aos gerentes."),
        "Marcar_etapa_selecao": set_var("etapa", "Selecionar as linhas do fechamento"),
        "Normalizar_linhas": normalizar_linhas(),
        "Separar_fechamento": separar_fechamento(),
        "Validar_formatos": validar_formatos(),
        "Classificar_linhas": classificar_linhas(),
        "Linhas_do_fechamento": query("@body('Classificar_linhas')", f"@equals(item()?['mes'], {PAR}?['fechamento'])"),
        "Linhas_de_outro_fechamento": query("@body('Classificar_linhas')", f"@not(equals(item()?['mes'], {PAR}?['fechamento']))"),
        "Rotulos_de_outro_fechamento": select("@body('Linhas_de_outro_fechamento')", rotulo_outro),
        "Fechamentos_ignorados": compose("@join(union(body('Rotulos_de_outro_fechamento'), body('Rotulos_de_outro_fechamento')), ', ')"),
        "Identificar_ignoradas": select("@body('Linhas_de_outro_fechamento')", f"@{TAG_OS}"),
        "Montar_secao_de_ignoradas": compose(secao_ignoradas),
        "Fechamento_esta_na_aba": se(maior_que_zero("length(body('Linhas_do_fechamento'))"), com_fechamento),
    })

    # ---- resumo
    n = "length(variables('enviados'))"
    L = "variables('linhas_enviadas')"
    y = "add(length(body('Montar_precisa_de_acao')), variables('linhas_com_falha'))"
    SF = "length(body('Linhas_com_status_fora_da_lista'))"
    NI = "length(body('Linhas_com_numero_invalido'))"
    YE = f"sub({y}, {SF})"
    O = "length(body('Linhas_de_outro_fechamento'))"
    M = "length(body('Linhas_do_fechamento'))"
    linha_enviado = ("@concat('<tr>', " + ", ".join([
        td("item()?['area_html']"), td(E("replace(item()?['para'], ';', '; ')")),
        td("string(item()?['linhas'])", TDR)]) + ", '</tr>')")
    tabela_enviados = (f"concat('<table style=\"{TABELA}\"><tr>{th('Área')}{th('Destinatário (gerente jr)')}{th('Linhas', THR)}</tr>', "
                       "join(body('Listar_enviados'), ''), '</table>')")
    LISTA_HTML = E(CFG + "?['lista_registro']")
    secoes = compose({
        "titulo": (f"@if(greater({y}, 0), concat('<p style=\"{P_TIT}\"><b>', trim(concat("
                   f"if(greater({YE}, 0), concat(string({YE}), {PL(YE, ' linha do fechamento ', ' linhas do fechamento ')}, {ROT}, "
                   f"{PL(YE, ' marcada ENVIAR não foi enviada. ', ' marcadas ENVIAR não foram enviadas. ')}), ''), "
                   f"if(greater({SF}, 0), concat(string({SF}), {PL(SF, ' linha do fechamento ', ' linhas do fechamento ')}, {ROT}, "
                   f"{PL(SF, ' está com STATUS COORDENAÇÃO fora da lista e não foi enviada.', ' estão com STATUS COORDENAÇÃO fora da lista e não foram enviadas.')}), ''))), "
                   "'</b> Corrija conforme \"Precisa de ação\" e execute o fluxo de novo: o que já foi enviado não se repete.</p>'), "
                   f"if(equals(length(body('Linhas_marcadas_ENVIAR')), 0), concat('<p style=\"{P_TIT}\"><b>Nenhuma linha do fechamento ', {ROT}, ' está marcada ENVIAR.</b></p>'), "
                   f"concat('<p style=\"{P_TIT}\"><b>Todas as linhas do fechamento ', {ROT}, ' marcadas ENVIAR foram enviadas.</b></p>')))"),
        "numeros": (f"@if(empty(body('Linhas_com_numero_invalido')), '', concat('<h3 style=\"{H3}\">Valor ou recorrência não numérico</h3>"
                    f"<p style=\"{P_TXT}\">', string(length(body('Linhas_com_numero_invalido'))), "
                    f"{PL(NI, ' linha aparece', ' linhas aparecem')}, "
                    "' com \"—\" na tabela, porque o valor da planilha não é um número: ', join(body('Identificar_numero_invalido'), ', '), "
                    "'. Corrija na aba REPORT EMAIL, se for o caso.</p>'))"),
        "contexto": (f"@concat('<p style=\"{P_CTX}\">Fechamento enviado: <b>', {ROT}, '</b> · Execução: ', {PAR}?['data_execucao'], ' às ', "
                     f"{PAR}?['hora_execucao'], ' · Enviados: ', string({n}), {PL(n, ' e-mail, ', ' e-mails, ')}, string({L}), {PL(L, ' linha.', ' linhas.')}, '</p>')"),
        "registros": (f"@if(empty(variables('registros_pendentes')), '', concat('<h3 style=\"{H3}\">Enviados sem registro</h3>"
                      f"<p style=\"{P_TXT}\">Estes e-mails saíram, mas o registro não foi gravado na lista \"', {LISTA_HTML}, "
                      "'\". Uma nova execução os reenviaria. Antes de executar de novo, crie na lista um item com o Título indicado.</p><ul>', "
                      "variables('registros_pendentes'), '</ul>'))"),
        "precisa": (f"@if(greater({y}, 0), concat('<h3 style=\"{H3}\">Precisa de ação</h3><div style=\"overflow-x:auto\"><table style=\"{TABELA}\"><tr>"
                    f"{th('N° OS')}{th('TAG')}{th('Área')}{th('Motivo')}{th('O que fazer')}</tr>', "
                    "join(body('Montar_precisa_de_acao'), ''), variables('falhas_html'), '</table></div>'), '')"),
        "enviados": (f"@concat('<h3 style=\"{H3}\">Enviados</h3>', if(greater({n}, 0), {tabela_enviados}, "
                     f"'<p style=\"{P_TXT}\">Nenhum e-mail enviado nesta execução.</p>'))"),
        "nao_enviados": (f"@if(empty(variables('nao_enviados_html')), '', concat('<h3 style=\"{H3}\">Não enviados por decisão ou falta de análise</h3>"
                         f"<table style=\"{TABELA}\"><tr>{th('Área')}{th('NAO ENVIAR', THR)}{th('Sem análise', THR)}{th('Linhas sem análise (TAG · N° OS)')}</tr>', "
                         "variables('nao_enviados_html'), '</table>'))"),
        "teste": (f"@if({PAR}?['teste'], '<p style=\"{P_ROD}\">Modo de teste ligado: os e-mails desta execução foram só para o dono, sem cópias. "
                  "A coluna Destinatário mostra quem receberia em produção.</p>', '')"),
        "rodape": (f"@concat('<p style=\"{P_ROD}\">Execução de ', {PAR}?['data_execucao'], ' às ', {PAR}?['hora_execucao'], ', fechamento ', {ROT}, "
                   "'. Já enviados antes neste mês e pulados: ', string(variables('ja_enviados')), "
                   "'. Linhas lidas da aba REPORT EMAIL: ', string(length(outputs('Ler_REPORT_EMAIL')?['body/value'])), "
                   f"', sendo ', string({M}), ' do fechamento ', {ROT}, ' (', string(sub({M}, length(body('Linhas_elegiveis')))), "
                   f"' delas fora da classificação: FIXO, HH ou vazio) e ', string({O}), ' ignoradas de outro fechamento. Link da execução: ', {LINK}, '.</p>')"),
    })
    s = "outputs('Montar_secoes_do_resumo')"
    GT = "length(outputs('Grupos_unicos'))"
    GP = "add(add(length(variables('enviados')), variables('ja_enviados')), variables('grupos_com_falha'))"
    secoes["inputs"]["grupos"] = (
        f"@if(equals({GT}, {GP}), '', concat('<h3 style=\"{H3}\">Grupos sem resultado</h3><p style=\"{P_TXT}\">', "
        f"string(sub({GT}, {GP})), ' de ', string({GT}), "
        f"{PL(f'sub({GT}, {GP})', ' grupo não foi enviado, nem pulado como já enviado, nem registrado como falha: ', ' grupos não foram enviados, nem pulados como já enviados, nem registrados como falha: ')}, "
        "'um passo do grupo falhou sem aviso. Confira o histórico da execução antes de executar de novo.</p>'))")
    resumo_sim = {
        "Listar_enviados": select("@variables('enviados')", linha_enviado),
        "Montar_secoes_do_resumo": secoes,
        "Montar_resumo": compose({
            "assunto": (f"@concat({PAR}?['prefixo'], if(and(empty(variables('registros_pendentes')), equals({GT}, {GP})), "
                        f"concat('[Andaimes Contratada-C] Fechamento ', {ROT}, ': ', string({n}), {PL(n, ' e-mail enviado, ', ' e-mails enviados, ')}, "
                        f"string({y}), {PL(y, ' linha precisa de ação', ' linhas precisam de ação')}), "
                        f"concat('[Andaimes Contratada-C] FALHA no fechamento ', {ROT})))"),
            "corpo": (f"@concat('<div style=\"{DIV}\">', {s}?['titulo'], {s}?['contexto'], {s}?['grupos'], {s}?['registros'], {s}?['precisa'], "
                      f"{s}?['enviados'], {s}?['nao_enviados'], {s}?['numeros'], outputs('Montar_secao_de_ignoradas'), {s}?['teste'], {s}?['rodape'], '</div>')")}),
        "Enviar_resumo_ao_dono": email_ao_dono("@outputs('Montar_resumo')?['assunto']", "@outputs('Montar_resumo')?['corpo']"),
        "Houve_falha_no_envio": se({"or": [{"greater": ["@variables('linhas_com_falha')", 0]},
                                           {"not": {"equals": ["@empty(variables('registros_pendentes'))", True]}},
                                           {"not": {"equals": [f"@{GT}", f"@{GP}"]}}]},
                                   {"Encerrar_com_falha_no_envio": seq("Terminate", inputs={"runStatus": "Failed", "runError": {
                                       "code": "EnvioIncompleto",
                                       "message": "Houve falha de envio, de registro ou grupo sem resultado: ver o resumo enviado ao dono."}})}),
    }
    resumo_nao = {
        "Montar_aviso_sem_fechamento": compose({
            "assunto": f"@concat({PAR}?['prefixo'], '[Andaimes Contratada-C] Fechamento ', {ROT}, ' não está na aba REPORT EMAIL: nada enviado')",
            "corpo": (f"@concat('<div style=\"{DIV}\"><p style=\"{P_TIT}\"><b>Copie o fechamento ', {ROT}, "
                      "' para a aba REPORT EMAIL e execute o fluxo de novo. Nenhum e-mail foi enviado aos gerentes.</b></p>', "
                      f"'<p style=\"{P_CTX}\">A aba REPORT EMAIL não tem o fechamento esperado (', {ROT}, '). "
                      "Cole os valores dentro da tabela existente, depois de limpar as linhas do mês anterior. "
                      "Não apague nem recrie a tabela: o fluxo a identifica pelo ID e pararia de funcionar. O mês passado não é reenviado.</p>', "
                      f"outputs('Montar_secao_de_ignoradas'), "
                      f"if({PAR}?['teste'], '<p style=\"{P_ROD}\">Modo de teste ligado.</p>', ''), "
                      f"'<p style=\"{P_ROD}\">Execução de ', {PAR}?['data_execucao'], ' às ', {PAR}?['hora_execucao'], ', fechamento esperado ', {ROT}, "
                      "'. Linhas lidas da aba REPORT EMAIL: ', string(length(outputs('Ler_REPORT_EMAIL')?['body/value'])), "
                      f"', nenhuma do fechamento esperado. Link da execução: ', {LINK}, '.</p></div>')")}),
        "Enviar_aviso_sem_fechamento": email_ao_dono("@outputs('Montar_aviso_sem_fechamento')?['assunto']",
                                                     "@outputs('Montar_aviso_sem_fechamento')?['corpo']"),
    }
    resumo = em_ordem({
        "Marcar_etapa_resumo": set_var("etapa", "Montar e enviar o resumo ao dono"),
        "Fechamento_foi_encontrado": se(maior_que_zero("length(body('Linhas_do_fechamento'))"), resumo_sim, resumo_nao),
    })

    # ---- falha
    corpo_falha = {
        "Listar_enviados_da_falha": select("@variables('enviados')", linha_enviado),
        "Montar_aviso_de_falha": compose(
            f"@concat('<div style=\"{DIV}\"><p style=\"{P_TIT}\"><b>O fluxo de cobrança falhou no fechamento ', {ROT}, '.</b> Parou em: ', variables('etapa'), '.</p>', "
            f"'<p style=\"{P_CTX}\">Ações com falha: ', if(empty(body('Nomes_das_acoes_com_falha')), '—', join(body('Nomes_das_acoes_com_falha'), ', ')), '.</p>', "
            f"'<h3 style=\"{H3}\">Já enviados nesta execução</h3>', "
            f"if(empty(variables('enviados')), '<p style=\"{P_TXT}\">Nenhum e-mail foi enviado aos gerentes nesta execução.</p>', "
            f"concat('<table style=\"{TABELA}\"><tr>{th('Área')}{th('Destinatário (gerente jr)')}{th('Linhas', THR)}</tr>', join(body('Listar_enviados_da_falha'), ''), '</table>')), "
            f"if(empty(variables('falhas_html')), '', concat('<h3 style=\"{H3}\">Falha no envio</h3><table style=\"{TABELA}\"><tr>"
            f"{th('N° OS')}{th('TAG')}{th('Área')}{th('Motivo')}{th('O que fazer')}</tr>', variables('falhas_html'), '</table>')), "
            f"if(empty(variables('registros_pendentes')), '', concat('<h3 style=\"{H3}\">Enviados sem registro</h3><p style=\"{P_TXT}\">"
            "Estes e-mails saíram, mas o registro não foi gravado: uma nova execução os reenviaria. Crie o registro com o Título indicado antes de executar de novo.</p><ul>', "
            "variables('registros_pendentes'), '</ul>')), "
            f"'<p style=\"{P_CTX}\">Corrija a causa e execute o fluxo de novo: o que já foi enviado e registrado não se repete.</p>', "
            f"'<p style=\"{P_ROD}\">Execução de ', {PAR}?['data_execucao'], ' às ', {PAR}?['hora_execucao'], '. Link da execução: ', {LINK}, '.</p></div>')"),
    }

    raiz = em_ordem({
        "Configuracao": cfg,
        "Parametros_da_execucao": parametros(),
        "Iniciar_enviados": iniciar("enviados", "array", []),
        "Iniciar_linhas_enviadas": iniciar("linhas_enviadas", "integer", 0),
        "Iniciar_falhas_html": iniciar("falhas_html", "string", ""),
        "Iniciar_linhas_com_falha": iniciar("linhas_com_falha", "integer", 0),
        "Iniciar_registros_pendentes": iniciar("registros_pendentes", "string", ""),
        "Iniciar_ja_enviados": iniciar("ja_enviados", "integer", 0),
        "Iniciar_grupos_com_falha": iniciar("grupos_com_falha", "integer", 0),
        "Iniciar_nao_enviados_html": iniciar("nao_enviados_html", "string", ""),
        "Iniciar_etapa": iniciar("etapa", "string", "Iniciar"),
        "Executar_envio": seq("Scope", actions=try_),
        "Enviar_resumo": seq("Scope", actions=resumo),
    })
    raiz["Tratar_falha"] = falha("Executar_envio", f"@concat({PAR}?['prefixo'], '[Andaimes Contratada-C] FALHA no fechamento ', {ROT})",
                                 corpo_falha, apos("Enviar_resumo", "Failed", "TimedOut", "Skipped"))
    return definicao(gatilho(10, "09:00"), raiz)


# ================================================================ FLUXO B: LEMBRETE
def fluxo_lembrete():
    cfg = compose({
        "_leia": ("Ponto único de configuração do lembrete. Este fluxo só envia para email_dono. "
                  "modo_teste = true põe [TESTE] no assunto; para produção, troque para false (sem aspas)."),
        "modo_teste": True,
        "email_dono": EMAIL_DONO,
    })
    DE = f"{PAR}?['data_envio']"
    area = "items('Para_cada_area')"
    laco = em_ordem({
        "Linhas_da_area": query("@body('Linhas_elegiveis')", f"@equals(item()?['area_chave'], {area})"),
        "Sem_analise_da_area": query("@body('Linhas_da_area')", "@equals(item()?['status_sit'], 'sem analise')"),
        "ENVIAR_da_area": query("@body('Linhas_da_area')", "@equals(item()?['status_sit'], 'enviar')"),
        "NAO_ENVIAR_da_area": query("@body('Linhas_da_area')", "@equals(item()?['status_sit'], 'nao enviar')"),
        "Identificar_sem_analise_da_area": select("@body('Sem_analise_da_area')", f"@{TAG_OS}"),
        "Guardar_linha_da_area": seq("AppendToStringVariable", inputs={"name": "linhas_por_area_html", "value": (
            "@concat('<tr>', " + ", ".join([
                td("first(body('Linhas_da_area'))?['area_html']"),
                td("string(length(body('Sem_analise_da_area')))", TDR),
                td("string(length(body('ENVIAR_da_area')))", TDR),
                td("string(length(body('NAO_ENVIAR_da_area')))", TDR),
                td("if(empty(body('Identificar_sem_analise_da_area')), '—', join(body('Identificar_sem_analise_da_area'), ', '))")]) + ", '</tr>')")}),
    })
    Nn = "length(body('Linhas_sem_analise'))"
    SFL = "length(body('Linhas_com_status_fora_da_lista'))"
    K = "length(body('Linhas_ENVIAR_sem_email_valido'))"
    cont = ("sub(length(split(outputs('Texto_das_chaves'), concat('§', item()?['area_chave'], '¦', item()?['email_bruto'], '§'))), 1)")
    AREA_CH_HTML = E("item()?['area_chave']")
    EMAIL_BR_HTML = E("item()?['email_bruto']")
    frase = (f"@concat(string({cont}), {PL(cont, ' linha da ', ' linhas da ')}, {AREA_CH_HTML}, "
             f"{PL(cont, ' está com EMAIL DO ENVIO ', ' estão com EMAIL DO ENVIO ')}, "
             f"if(empty(item()?['email_bruto']), 'vazio', concat('= \"', {EMAIL_BR_HTML}, '\"')))")
    LISTA = (f"'<p style=\"font-size:14px;line-height:1.45;margin:8px 0 0\"><b>Lista de gerentes:</b> se ela mudou no SharePoint, "
             "atualize a consulta da aba LISTS EMAILS antes do envio.</p>'")
    pendente = em_ordem({
        "Areas_elegiveis": select("@body('Linhas_elegiveis')", "@item()?['area_chave']"),
        "Areas_unicas": compose("@union(body('Areas_elegiveis'), body('Areas_elegiveis'))"),
        "Para_cada_area": seq("Foreach", foreach="@outputs('Areas_unicas')", actions=laco,
                              runtimeConfiguration={"concurrency": {"repetitions": 1}}),
        "Grupos_sem_email_valido": select("@body('Linhas_ENVIAR_sem_email_valido')",
                                          {"area_chave": "@item()?['area_chave']", "email_bruto": "@item()?['email_bruto']"}),
        "Grupos_sem_email_unicos": compose("@union(body('Grupos_sem_email_valido'), body('Grupos_sem_email_valido'))"),
        "Chaves_sem_email": select("@body('Linhas_ENVIAR_sem_email_valido')",
                                   "@concat('§', item()?['area_chave'], '¦', item()?['email_bruto'], '§')"),
        "Texto_das_chaves": compose("@join(body('Chaves_sem_email'), '')"),
        "Frases_sem_email": select("@outputs('Grupos_sem_email_unicos')", frase),
        "Montar_lembrete": compose({
            "assunto": (f"@concat({PAR}?['prefixo'], '[Andaimes Contratada-C] Fechamento ', {ROT}, ': ', "
                        f"if(greater({Nn}, 0), concat(string({Nn}), {PL(Nn, ' linha sem análise', ' linhas sem análise')}), "
                        f"if(greater({K}, 0), concat(string({K}), {PL(K, ' linha ENVIAR sem e-mail válido', ' linhas ENVIAR sem e-mail válido')}), "
                        f"concat(string({SFL}), {PL(SFL, ' linha com STATUS COORDENAÇÃO fora da lista', ' linhas com STATUS COORDENAÇÃO fora da lista')}))), "
                        f"'. Envio em ', {DE})"),
            "corpo": (f"@concat('<div style=\"{DIV}\"><p style=\"font-size:13px;line-height:1.45;margin:0 0 8px;padding:6px 8px;background:#E8F4EA;border:1px solid #6A9F72\">"
                      f"Cópia do fechamento ', {ROT}, ' na aba REPORT EMAIL: <b>FEITA</b>.</p>', "
                      f"if(greater({Nn}, 0), concat('<p style=\"{P_TIT}\"><b>', string({Nn}), {PL(Nn, ' linha do fechamento ', ' linhas do fechamento ')}, {ROT}, "
                      f"{PL(Nn, ' na aba REPORT EMAIL ainda não tem STATUS COORDENAÇÃO.</b> Sem análise, ela não será enviada em ', ' na aba REPORT EMAIL ainda não têm STATUS COORDENAÇÃO.</b> Sem análise, elas não serão enviadas em ')}, {DE}, '.</p>'), "
                      f"concat('<p style=\"{P_TIT}\"><b>Todas as linhas do fechamento ', {ROT}, ' na aba REPORT EMAIL têm STATUS COORDENAÇÃO.</b></p>')), "
                      f"'<div style=\"overflow-x:auto\"><table style=\"{TABELA}\"><tr>{th('Área')}{th('Sem análise', THR)}{th('ENVIAR', THR)}{th('NAO ENVIAR', THR)}"
                      f"{th('Linhas sem análise (TAG · N° OS)')}</tr>', variables('linhas_por_area_html'), '</table></div>', "
                      f"if(greater({K}, 0), concat('<p style=\"font-size:14px;line-height:1.45;margin:12px 0 0\"><b>Também precisa de atenção:</b> na aba REPORT EMAIL, ', "
                      "join(body('Frases_sem_email'), '; '), '. Mesmo marcadas ENVIAR, elas não serão enviadas.</p>'), ''), "
                      f"if(greater({SFL}, 0), concat('<p style=\"font-size:14px;line-height:1.45;margin:12px 0 0\"><b>STATUS COORDENAÇÃO fora da lista:</b> ', "
                      f"string({SFL}), {PL(SFL, ' linha não tem ENVIAR nem NAO ENVIAR e não será enviada: ', ' linhas não têm ENVIAR nem NAO ENVIAR e não serão enviadas: ')}, "
                      "join(body('Identificar_status_fora_da_lista'), ', '), '.</p>'), ''), "
                      f"{LISTA}, if({PAR}?['teste'], '<p style=\"{P_ROD}\">Modo de teste ligado.</p>', ''), '</div>')")}),
        "Enviar_lembrete": email_ao_dono("@outputs('Montar_lembrete')?['assunto']", "@outputs('Montar_lembrete')?['corpo']"),
    })
    copia_feita = {
        "Linhas_elegiveis": query("@body('Linhas_do_fechamento')", "@not(equals(item()?['classif_sit'], 'fora'))"),
        "Linhas_sem_analise": query("@body('Linhas_elegiveis')", "@equals(item()?['status_sit'], 'sem analise')"),
        "Linhas_marcadas_ENVIAR": query("@body('Linhas_elegiveis')", "@equals(item()?['status_sit'], 'enviar')"),
        **validar_emails(),
        "Linhas_ENVIAR_sem_email_valido": query("@body('Linhas_marcadas_ENVIAR')",
                                                "@or(item()?['email_vazio'], contains(body('Emails_invalidos'), item()?['email']))"),
        "Linhas_com_status_fora_da_lista": query("@body('Linhas_elegiveis')", "@equals(item()?['status_sit'], 'desconhecido')"),
        "Identificar_status_fora_da_lista": select("@body('Linhas_com_status_fora_da_lista')",
                                                   f"@concat({TAG_OS}, ' (\"', item()?['status_coord_html'], '\")')"),
        "Ha_pendencia": seq("If", expression={"or": [{"greater": [f"@{Nn}", 0]}, {"greater": [f"@{K}", 0]}, {"greater": [f"@{SFL}", 0]}]},
                            actions=pendente),
    }
    copia_nao_feita = {
        "Montar_aviso_de_copia": compose({
            "assunto": f"@concat({PAR}?['prefixo'], '[Andaimes Contratada-C] Copie o fechamento ', {ROT}, ' para a aba REPORT EMAIL. Envio em ', {DE})",
            "corpo": (f"@concat('<div style=\"{DIV}\"><p style=\"{P_TIT}\"><b>Copie o fechamento ', {ROT}, ' para a aba REPORT EMAIL.</b> "
                      f"Sem a cópia, nada será enviado em ', {DE}, '.</p>', {LISTA}, "
                      f"if({PAR}?['teste'], '<p style=\"{P_ROD}\">Modo de teste ligado.</p>', ''), '</div>')")}),
        "Enviar_aviso_de_copia": email_ao_dono("@outputs('Montar_aviso_de_copia')?['assunto']", "@outputs('Montar_aviso_de_copia')?['corpo']"),
    }
    try_ = em_ordem({
        "Ler_REPORT_EMAIL": ler_report_email(),
        **conferir_colunas(f"@concat({PAR}?['prefixo'], '[Andaimes Contratada-C] FALHA no lembrete do fechamento ', {ROT}, ': faltam colunas na aba REPORT EMAIL')",
                           "O lembrete não foi gerado. Sem a correção, o envio do dia 10 também para."),
        "Normalizar_linhas": normalizar_linhas(),
        "Separar_fechamento": separar_fechamento(),
        "Validar_formatos": validar_formatos(),
        "Classificar_linhas": classificar_linhas(),
        "Linhas_do_fechamento": query("@body('Classificar_linhas')", f"@equals(item()?['mes'], {PAR}?['fechamento'])"),
        "Copia_foi_feita": se(maior_que_zero("length(body('Linhas_do_fechamento'))"), copia_feita, copia_nao_feita),
    })
    corpo_falha = {
        "Montar_aviso_de_falha": compose(
            f"@concat('<div style=\"{DIV}\"><p style=\"{P_TIT}\"><b>O lembrete do fechamento ', {ROT}, ' falhou.</b> "
            "Este fluxo só envia ao dono: nenhum gerente recebeu nada por ele. Confira a aba REPORT EMAIL antes do envio de ', "
            f"{DE}, '.</p><p style=\"{P_CTX}\">Ações com falha: ', if(empty(body('Nomes_das_acoes_com_falha')), '—', join(body('Nomes_das_acoes_com_falha'), ', ')), "
            f"'.</p><p style=\"{P_ROD}\">Execução de ', {PAR}?['data_execucao'], ' às ', {PAR}?['hora_execucao'], '. Link da execução: ', {LINK}, '.</p></div>')"),
    }
    raiz = em_ordem({
        "Configuracao": cfg,
        "Parametros_da_execucao": parametros(lembrete=True),
        "Iniciar_linhas_por_area_html": iniciar("linhas_por_area_html", "string", ""),
        "Executar_lembrete": seq("Scope", actions=try_),
    })
    raiz["Tratar_falha"] = falha("Executar_lembrete",
                                 f"@concat({PAR}?['prefixo'], '[Andaimes Contratada-C] FALHA no lembrete do fechamento ', {ROT})",
                                 corpo_falha, apos("Executar_lembrete", "Failed", "TimedOut"))
    return definicao(gatilho(9, "16:00"), raiz)


# ================================================================ pacotes
def pacote(nome, nome_exibicao, defin, sem_sharepoint):
    base = ATUAL / "pacote"
    man = json.loads((base / "manifest.json").read_text(encoding="utf-8-sig"))
    antigo_id = "c2187eb4-5388-40f1-5f07-cf40532be37e"
    novo_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"cobranca-andaimes/{nome}/recurso"))
    nome_fluxo = str(uuid.uuid5(uuid.NAMESPACE_URL, f"cobranca-andaimes/{nome}/fluxo"))
    sp_ids = {"293f7344-3eb8-44d0-ab3e-9dc56d8667a9", "efd19931-926f-4a9f-8d8d-7ed3059bfb61"}
    rec = man["resources"].pop(antigo_id)
    rec["suggestedCreationType"] = "New"
    rec["details"]["displayName"] = nome_exibicao
    if sem_sharepoint:
        rec["dependsOn"] = [d for d in rec["dependsOn"] if d not in sp_ids]
        for i in sp_ids:
            man["resources"].pop(i)
    man["resources"] = {novo_id: rec, **man["resources"]}
    man["details"]["displayName"] = nome_exibicao
    man["details"]["description"] = "Versão 2 (ADR-001, ADR-002). Importar como fluxo novo (Create as New)."
    man["details"]["createdTime"] = "2026-11-09T00:00:00.0000000Z"
    man["details"]["packageTelemetryId"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"cobranca-andaimes/{nome}/pacote"))
    pasta_ant = base / "Microsoft.Flow" / "flows" / antigo_id
    apis = json.loads((pasta_ant / "apisMap.json").read_text(encoding="utf-8-sig"))
    cons = json.loads((pasta_ant / "connectionsMap.json").read_text(encoding="utf-8-sig"))
    d_ant = json.loads((pasta_ant / "definition.json").read_text(encoding="utf-8-sig"))
    refs = copy.deepcopy(d_ant["properties"]["connectionReferences"])
    if sem_sharepoint:
        for m in (apis, cons, refs):
            m.pop("shared_sharepointonline")
    destino = RAIZ / "fluxos" / nome / "pacote"
    pasta = destino / "Microsoft.Flow" / "flows" / novo_id
    pasta.mkdir(parents=True, exist_ok=True)

    def grava(p, dados):
        p.write_text(json.dumps(dados, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")

    grava(destino / "manifest.json", man)
    grava(destino / "Microsoft.Flow" / "flows" / "manifest.json", {"packageSchemaVersion": "1.0", "flowAssets": {"assetPaths": [novo_id]}})
    grava(pasta / "apisMap.json", apis)
    grava(pasta / "connectionsMap.json", cons)
    grava(pasta / "definition.json", {
        "name": nome_fluxo, "id": f"/providers/Microsoft.Flow/flows/{nome_fluxo}", "type": "Microsoft.Flow/flows",
        "properties": {"apiId": "/providers/Microsoft.PowerApps/apis/shared_logicflows", "displayName": nome_exibicao,
                       "definition": defin, "connectionReferences": refs,
                       "flowFailureAlertSubscribed": False, "isManaged": False}})


for nome, exib, fn, sem_sp in (
        ("v2-envio", "[REFINARIA 02] COBRANÇA DE ANDAIME Contratada-C v2 - ENVIO", fluxo_envio, False),
        ("v2-lembrete", "[REFINARIA 02] COBRANÇA DE ANDAIME Contratada-C v2 - LEMBRETE", fluxo_lembrete, True)):
    d = fn()
    pasta = RAIZ / "fluxos" / nome
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "definition.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    pacote(nome, exib, d, sem_sp)
    print("gerado", nome)
