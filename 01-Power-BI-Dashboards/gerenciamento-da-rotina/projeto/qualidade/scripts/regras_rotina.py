"""Réplica em Python (stdlib) das regras de negócio do modelo "Gerenciamento da Rotina".

Cada função reproduz o que o modelo faz HOJE (sufixo/nome sem "_norma") e, quando a regra é
DIVERGENTE, também o que a norma (procedimento PR-0028 R005) ou a recomendação pendente pede
(sufixo "_norma"/"_proposta"). Não decide nada: quem decide é o dono do processo.

Fontes: documentacao/01-regras-de-negocio.md (RN/D), documentacao/06-contexto-corporativo.md (R005)
e o PBIP em ProjetoPbipGR/Gerenciamento da Rotina.SemanticModel/definition (lido em 02/12/2026).
Catálogo: qualidade/regras/regras.md. Testes: qualidade/regras/test_regras.py.
"""
import datetime as dt
import math

# ---------------------------------------------------------------- dados digitados no modelo
# dIndicador (decodificado de tables/dIndicador.tmdl). None = célula vazia. Peso já /100 (passo M).
INDICADORES = {
    "DDS":             {"grupo": "HS", "cat": "Semanal", "diario": None, "semanal": 3, "mensal": 12, "peso": 0.10},
    "ATP":             {"grupo": "HS", "cat": "Diário", "diario": 1, "semanal": 5, "mensal": 20, "peso": 0.10},
    "AST":             {"grupo": "HS", "cat": "Diário", "diario": 1, "semanal": 5, "mensal": 20, "peso": 0.10},
    "RISCO CRÍTICO":   {"grupo": "HS", "cat": "Diário", "diario": 1, "semanal": 5, "mensal": 20, "peso": 0.10},
    "TEMPOS E MOV.":   {"grupo": "PRODUTIVIDADE", "cat": "Semanal", "diario": None, "semanal": 1, "mensal": 4, "peso": 0.10},
    "Inova / Atitude": {"grupo": "PESSOAS", "cat": "Mensal", "diario": None, "semanal": None, "mensal": 2, "peso": 0.10},
    "NOTIFCAÇÃO":      {"grupo": "HS", "cat": "Mensal", "diario": None, "semanal": None, "mensal": 1, "peso": 0.10},
    "PARE":            {"grupo": "HS", "cat": "Mensal", "diario": None, "semanal": None, "mensal": 1, "peso": 0.10},
    "CCFV":            {"grupo": "HS", "cat": "Diário", "diario": 1, "semanal": 5, "mensal": 20, "peso": 0.10},
}

# Matriz "Indicadores da rotina" do procedimento PR-0028 R005 (doc 06, seção 3), só o que o painel acompanha.
# (quantidade, frequência, público). None = não consta na norma.
NORMA_R005 = {
    "DDS": (3, "semanal", "Coordenador"),
    "ATP": (1, "diario", "Coordenador"),
    "AST": (1, "diario", "Coordenador"),
    "RISCO CRÍTICO": (1, "diario", "Coordenador"),
    "CCFV": (2, "semanal", "Coordenador"),
    "TEMPOS E MOV.": (1, "semanal", "Coordenador"),
    "Inova / Atitude": (2, "mensal", "Todos"),
    "NOTIFCAÇÃO": None,
    "PARE": None,
}

# Feriados (tables/Feriados.tmdl) — só 2026, nacionais.
FERIADOS_2026 = {
    dt.date(2026, 1, 1), dt.date(2026, 2, 16), dt.date(2026, 2, 17), dt.date(2026, 4, 3),
    dt.date(2026, 4, 21), dt.date(2026, 5, 1), dt.date(2026, 6, 4), dt.date(2026, 9, 7),
    dt.date(2026, 10, 12), dt.date(2026, 11, 2), dt.date(2026, 11, 15), dt.date(2026, 11, 20),
    dt.date(2026, 12, 25),
}

# Público que tem meta, por medida e indicador (RN07, RN22, RN23).
PUBLICO_META_MENSAL = {  # HSMetaMensal
    "TEMPOS E MOV.": "todos(semanal)", "Inova / Atitude": "Coordenador", "DDS": "Coordenador",
    "CCFV": "Coordenador", "ATP": "Coordenador", "AST": "Coordenador", "RISCO CRÍTICO": "Coordenador",
    "NOTIFCAÇÃO": "todos(1 por pessoa)", "PARE": "todos(1 por pessoa)",
}


# ---------------------------------------------------------------- helpers de semântica DAX
def dax_divide(a, b, alternativo=None):
    """DIVIDE(a, b[, alt]): b = 0/BLANK -> alt (BLANK = None)."""
    if b in (None, 0):
        return alternativo
    return (a or 0) / b


def dax_div_simples(a, b):
    """Operador '/' do DAX: x/0 = +inf (x>0), -inf (x<0), 0/0 = NaN; BLANK/BLANK = BLANK."""
    if a is None:
        return None  # BLANK no numerador -> BLANK
    a = a or 0
    if not b:
        if a == 0:
            return math.nan
        return math.inf if a > 0 else -math.inf
    return a / b


def dax_min2(a, b):
    """MIN(expr1, expr2) do DAX: BLANK comparado como 0; ambos BLANK -> BLANK."""
    if a is None and b is None:
        return None
    return min(0 if a is None else a, 0 if b is None else b)


# ---------------------------------------------------------------- calendário
def dia_util_modelo(d, feriados=FERIADOS_2026):
    """Dcalendario[DiaUtil] HOJE: seg–sex OU feriado (o '||' faz o feriado virar dia útil)."""
    return 1 if (d.isoweekday() <= 5 or d in feriados) else 0


def dia_util_proposta(d, feriados=FERIADOS_2026):
    """Leitura usual de 'dia útil' (recomendação D01): seg–sex E não feriado. R005 não define."""
    return 1 if (d.isoweekday() <= 5 and d not in feriados) else 0


def datas(inicio, fim):
    n = (fim - inicio).days
    return [inicio + dt.timedelta(days=k) for k in range(n + 1)]


def calendario_do_ano(ano):
    return datas(dt.date(ano, 1, 1), dt.date(ano, 12, 31))


def semana_do_mes(d):
    """Dcalendario[Semana do Mês]: semana começa na segunda; S1 = dia 1 até o 1º domingo."""
    primeiro = d.replace(day=1)
    deslocamento = primeiro.isoweekday() - 1
    return "S%d" % (((d.day + deslocamento - 1) // 7) + 1)


def calendario_por_atp(datas_created_atp):
    """Dcalendario = CALENDAR(1/1 do menor ano, 31/12 do maior ano) de ATP[Created]."""
    if not datas_created_atp:
        raise ValueError("ATP vazia: CALENDAR(BLANK, BLANK) quebra o calendário (D16)")
    a0 = min(datas_created_atp).year
    a1 = max(datas_created_atp).year
    return datas(dt.date(a0, 1, 1), dt.date(a1, 12, 31))


# ---------------------------------------------------------------- filtros de ano e de pessoas
TABELAS_COM_FILTRO_2026 = {"ATP", "CCFV", "DDS", "InspeçãodeAtividades", "TMProdutividade", "notificacao/pare"}
TABELAS_SEM_FILTRO_ANO = {"InovEmpresaX/Atitude", "Treinamento"}


def mantem_por_ano(tabela, d):
    """Passo M 'Linhas Filtradas' ([Ano] = 2026) nas 6 tabelas; Inova e Treinamento sem filtro."""
    if tabela in TABELAS_COM_FILTRO_2026:
        return d is not None and d.year == 2026
    return True


REMOVIDOS_NO_M = {"Cardim, Mauro (Contratada-C)", "Falcão, Iara S"}
REMOVIDOS_NO_RELATORIO = {"Camargo, Igor B"}


def no_cadastro_m(nome):
    """dResponsavel: remove a linha de cabeçalho repetida e 2 nomes (comparação exata do M)."""
    return nome != "Nome" and nome not in REMOVIDOS_NO_M


def visivel_no_relatorio(nome):
    """Filtro de relatório: dResponsavel[Nome] NÃO em {vazio, 'Camargo, Igor B'}."""
    return nome not in (None, "") and nome not in REMOVIDOS_NO_RELATORIO


# ---------------------------------------------------------------- vínculo registro -> pessoa
def vincula_ccfv(created_by, emails_cadastro):
    """CCFV: Text.Lower(CreatedBy) e mescla exata (sem Trim) com dResponsavel[Email] (já minúsculo).
    Sem par -> linha removida ([Email] <> null)."""
    if created_by is None:
        return None
    chave = created_by.lower()
    return chave if chave in emails_cadastro else None


def vincula_inova(remetente, emails_cadastro):
    """Inova: mescla ANTES do Text.Lower (D19) -> remetente com maiúscula é descartado."""
    if remetente is None:
        return None
    return remetente.lower() if remetente in emails_cadastro else None


def vincula_relacionamento(email, emails_cadastro):
    """DDS/Inspeção/T&M/Justificativa: relacionamento do modelo (comparação sem caixa).
    Sem par -> membro vazio de dResponsavel, que o filtro de relatório remove."""
    if email is None:
        return None
    alvo = email.lower()
    for e in emails_cadastro:
        if e.lower() == alvo:
            return e
    return None


def vincula_matricula(id1, ids_cadastro):
    """Notificação/PARE: ID1 (matrícula) = dResponsavel[ID]; sem par -> linha removida."""
    return id1 if id1 in ids_cadastro else None


# ---------------------------------------------------------------- realizado
def realizado_por_indicador(ind, c):
    """HSRealizado (RN26). c = dict com contagens: insp, ccfv, dds, tm, notif, pare, inova."""
    insp, ccfv = c.get("insp", 0), c.get("ccfv", 0)
    tabela = {
        "AST": insp + ccfv, "ATP": insp + ccfv, "RISCO CRÍTICO": insp + ccfv,  # RN31
        "DDS": c.get("dds", 0), "TEMPOS E MOV.": c.get("tm", 0), "NOTIFCAÇÃO": c.get("notif", 0),
        "PARE": c.get("pare", 0), "CCFV": ccfv, "Inova / Atitude": c.get("inova", 0),
    }
    if ind is None:  # sem indicador único: AST + Insp + ATP + RC + DDS + TM
        return 3 * (insp + ccfv) + insp + c.get("dds", 0) + c.get("tm", 0)
    return tabela[ind]


def realizado_por_indicador_norma(ind, c):
    """Hipótese a validar (doc 06, D02): ATP = lista ATP; AST = Inspeções; RC = Inspeções com
    RISCO CRÍTICO IDENTIFICADO = SIM; CCFV à parte. NÃO é norma escrita sobre a fonte."""
    return {"ATP": c.get("atp_lista", 0), "AST": c.get("insp", 0),
            "RISCO CRÍTICO": c.get("insp_rc_sim", 0), "CCFV": c.get("ccfv", 0)}[ind]


def conta_ferramenta(ferramentas, alvo):
    """InspecaoNOTIFICACAO/InspecaoPARE: igualdade de texto do DAX (não diferencia caixa)."""
    return sum(1 for f in ferramentas if f is not None and f.lower() == alvo.lower())


def inova_mantem_status(status):
    """M: [Status] <> "Cancelado" and [Status] <> "Rascunho" (sensível a caixa; null fica)."""
    return status != "Cancelado" and status != "Rascunho"


DE_PARA_CONTRATADA = [("CONTRATADA-I", "CONTRATADA-I"), ("CONTRATADA-J", "CONTRATADA-J"), ("CONTRATADA-D", "CONTRATADA-D"),
                      ("CONTRATADA-G", "CONTRATADA-G"), ("CONTRATADA-H", "CONTRATADA-H")]


def padroniza_contratada(txt):
    """Replacer.ReplaceText (troca trecho, sensível a caixa) em sequência; depois Text.Trim e Text.Clean."""
    if txt is None:
        return None
    for de, para in DE_PARA_CONTRATADA:
        txt = txt.replace(de, para)
    txt = txt.strip(" ")  # Text.Trim padrão (espaço comum)
    return "".join(ch for ch in txt if ord(ch) >= 32 and not (0x7F <= ord(ch) <= 0x9F))


# ---------------------------------------------------------------- justificativa
def justificativas_unpivot(linha_grade):
    """Table.UnpivotOtherColumns: toda célula não-null vira justificativa (inclusive ' ')."""
    return [(d, v) for d, v in linha_grade.items() if v is not None]


# ---------------------------------------------------------------- metas
def _soma_ind(indicadores, campo):
    return sum((INDICADORES[i][campo] or 0) for i in indicadores)


def meta_diaria(pessoas, datas_filtro, indicadores):
    """HSMetaDiária (RN21): Σ Coordenadores (datas do filtro − datas justificadas) × Σ Diário.
    pessoas = [{'funcao':..., 'just': [datas]}]. Conta TODOS os dias (fds e feriado)."""
    base = _soma_ind(indicadores, "diario")
    filtro = set(datas_filtro)
    total = 0
    for p in pessoas:
        if p["funcao"] != "Coordenador":
            continue
        validas = len(filtro - set(p.get("just", [])))
        total += validas * base
    return total


def _prop_semanas(p, datas_filtro):
    grupos = {}
    for d in datas_filtro:
        grupos.setdefault(semana_do_mes(d), []).append(d)  # rótulo SEM mês (D07)
    soma = 0.0
    for rot, ds in grupos.items():
        ds_set = set(ds)
        linhas_just = sum(1 for j in p.get("just", []) if j in ds_set)  # COUNTROWS (linhas)
        soma += (len(ds_set) - linhas_just) / len(ds_set)
    return soma


def meta_semanal(pessoas, datas_filtro, indicador):
    """HSMetaSemanal (RN22)."""
    if indicador in ("NOTIFCAÇÃO", "PARE"):
        return len(pessoas)
    base = INDICADORES[indicador]["semanal"] or 0
    alvo = pessoas if indicador == "TEMPOS E MOV." else [p for p in pessoas if p["funcao"] == "Coordenador"]
    return base * sum(_prop_semanas(p, datas_filtro) for p in alvo)


def meta_mensal(pessoas, datas_filtro, indicador, dia_util=dia_util_modelo):
    """HSMetaMensal (RN23). indicador None -> devolve HSMetaDiária (4/dia por Coordenador)."""
    if indicador is None:
        return meta_diaria(pessoas, datas_filtro, ["ATP", "AST", "RISCO CRÍTICO", "CCFV"])
    if indicador == "TEMPOS E MOV.":
        return meta_semanal(pessoas, datas_filtro, indicador)
    if indicador in ("NOTIFCAÇÃO", "PARE"):
        return len(pessoas)  # 1 por pessoa, sem multiplicar pelos meses
    base = INDICADORES[indicador]["mensal"] or 0
    meses = {}
    for d in datas_filtro:
        meses.setdefault(d.month, []).append(d)
    total = 0.0
    for p in pessoas:
        if p["funcao"] != "Coordenador":
            continue
        for m, ds in meses.items():
            uteis = sum(dia_util(d) for d in ds)
            ds_set = set(ds)
            linhas_just = sum(1 for j in p.get("just", []) if j in ds_set)  # inclui fds/feriado (D05)
            total += dax_divide(uteis - linhas_just, uteis, 0)
    return base * total


def meta_mensal_alternativa(pessoas, datas_filtro, indicador):
    """HSMensal/HSProporcao (RN24): todas as funções; dias corridos; datas justificadas DISTINTAS."""
    base = INDICADORES[indicador]["mensal"] or 0
    filtro = set(datas_filtro)
    total = 0.0
    for p in pessoas:
        just = set(p.get("just", [])) & filtro
        total += dax_divide(len(filtro) - len(just), len(filtro), 0) * base
    return total


def meta_notif_pare(n_pessoas, datas_filtro):
    """MetaNotificao/Pare = DISTINCTCOUNT(Nome do Mês) × COUNTROWS(dResponsavel)."""
    return len({d.month for d in datas_filtro}) * n_pessoas


def meta_dinamica(semanas_selecionadas, semanas_do_mes, meta_sem, meta_mes):
    """Meta Dinâmica (RN25): menos semanas que as do mês -> semanal; senão mensal."""
    return meta_sem if semanas_selecionadas < semanas_do_mes else meta_mes


# ---------------------------------------------------------------- variação, %, teto, ponderada
def variacao_mensal(real, meta):
    return real - meta


def variacao_diaria(real, meta):
    return meta - real


variacao_semanal = variacao_diaria


def pct_diario(real, meta):
    """%HSDiário / %HSSemanal: DIVIDE(real, meta, 0)."""
    return dax_divide(real, meta, 0)


pct_semanal = pct_diario


def pct_mes(real, meta):
    """%HSMês: divisão simples (sem DIVIDE)."""
    return dax_div_simples(real, meta)


def aderencia_indicador(real, meta):
    """%Aderencia Indicador: MIN(DIVIDE(real, meta), 1). Meta 0 -> DIVIDE = BLANK -> MIN = 0."""
    return dax_min2(dax_divide(real, meta), 1)


def aderencia_ponderada(itens):
    """%Aderencia Ponderada: Σ peso × MIN(real/meta, 1) ÷ Σ peso. itens = [(indicador, real, meta)]."""
    num = sum(INDICADORES[i]["peso"] * (aderencia_indicador(r, m) or 0) for i, r, m in itens)
    den = sum(INDICADORES[i]["peso"] for i, _, _ in itens)
    return dax_divide(num, den)


def aderencia_notificacao(realizados_por_pessoa, n_meses):
    """%AderenciaNOTIFICAO: AVERAGEX(dResponsavel, DIVIDE(real, meses × 1)). Sem teto."""
    vals = [dax_divide(r, n_meses * 1) for r in realizados_por_pessoa]
    vals = [v for v in vals if v is not None]
    return sum(vals) / len(vals) if vals else None


def aderencia_pare(realizados_por_pessoa, n_meses):
    """%AderenciaPARE: mesma média, teto de 100% aplicado só NA MÉDIA (D24)."""
    v = aderencia_notificacao(realizados_por_pessoa, n_meses)
    return 1 if (v is not None and v > 1) else v


def aderencia_pare_teto_por_pessoa(realizados_por_pessoa, n_meses):
    """Alternativa recomendada em D24 (teto por pessoa). Sem norma — só referência."""
    vals = [min(r / n_meses, 1) for r in realizados_por_pessoa]
    return sum(vals) / len(vals) if vals else None


# ---------------------------------------------------------------- ícones
def icone_mensal(real, meta_din, n_just, funcao):
    """IconMensal: OK > JUSTIFICADO > DESCONSIDERAR (Planejador) > PENDENTE.
    funcao = SELECTEDVALUE(Função): None quando há mais de uma função no contexto."""
    if real >= meta_din:
        return "OK"
    if n_just > 0:
        return "JUSTIFICADO"
    if n_just == 0 and funcao == "Planejador":
        return "DESCONSIDERAR"
    return "PENDENTE"


def icone_dia_semana(real, meta, n_just, funcao):
    """IconDia / IconSemanal: JUSTIFICADO > OK > DESCONSIDERAR > PENDENTE."""
    if n_just > 0:
        return "JUSTIFICADO"
    if real >= meta:
        return "OK"
    if n_just == 0 and funcao == "Planejador":
        return "DESCONSIDERAR"
    return "PENDENTE"


def cor(real, meta):
    """CorHSDiário/Semanal/Mensal: verde se real ≥ meta, senão vermelho."""
    return "#1E9137" if real >= meta else "#C22525"


# ---------------------------------------------------------------- pessoas: treinamento e férias
def pct_treinamento(situacoes):
    """%Treinamento HOJE: COALESCE(DIVIDE(OK, Vencidos), 1). OK/Vencidos por texto exato (DAX, sem caixa)."""
    ok = sum(1 for s in situacoes if s is not None and s.lower() == "ok")
    venc = sum(1 for s in situacoes if s is not None and s.lower() == "vencido")
    v = dax_divide(ok, venc)
    return 1 if v is None else v


def pct_treinamento_norma(situacoes):
    """R005: meta 100% mensal; fórmula NÃO definida. Leitura candidata (doc 06, D09):
    OK ÷ total de linhas consideradas. Rotulada como hipótese até decisão."""
    if not situacoes:
        return None
    ok = sum(1 for s in situacoes if s is not None and s.lower() == "ok")
    return ok / len(situacoes)


def status_ferias(hoje, fim, status):
    """Ferias[Status 2] = IF(TODAY() > Fim && Status <> "Marcar", "Concluido", "Pendente").
    DAX: Fim BLANK compara como data zero -> TODAY() > BLANK é VERDADEIRO."""
    fim_cmp = fim if fim is not None else dt.date(1899, 12, 30)
    st = (status or "")
    return "Concluido" if (hoje > fim_cmp and st.lower() != "marcar") else "Pendente"


def pct_ferias(linhas, hoje):
    """%Ferias = COUNTAX(Concluido, Nome) / COUNTROWS(Ferias). linhas = [(nome, fim, status)]."""
    total = len(linhas)
    concl = sum(1 for nome, fim, st in linhas if nome not in (None, "") and status_ferias(hoje, fim, st) == "Concluido")
    return dax_div_simples(concl if concl else None, total)
