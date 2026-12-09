"""Réplica em Python (stdlib) das regras do modelo NOVO (RotinaV2) — decisões D-1…D-7 de 06/12/2026.

`regras_rotina.py` continua descrevendo o modelo ANTIGO (ProjetoPbipGR) e não muda.
Este módulo reproduz o que o M e o DAX de `RotinaV2/Rotina.SemanticModel` fazem; cada função cita o
passo M ou a medida correspondente. Regra mudou → catálogo (qualidade/regras/regras.md, R30+),
esta réplica, o teste (qualidade/regras/test_regras.py) e o TMDL mudam no mesmo passo.

Fontes das regras: decisoes/dashboard-brief.md §4 e §13 (D-1…D-8); premissas marcadas "PREMISSA"
estão em decisoes/data-model.md §Premissas e precisam do aval do usuário.
"""
import datetime as dt
from collections import Counter

NBSP = " "
_ACENTOS = str.maketrans("áàâãäéèêëíìîïóòôõöúùûüçñ", "aaaaaeeeeiiiiooooouuuucn")
SIM = {"SIM", "S", "TRUE", "VERDADEIRO", "1", "X", "YES", "Y"}


# ============================================================== texto e chaves (fnTexto, fnChave, fnDobra)
def texto(v):
    """fnTexto: Text.From → NBSP vira espaço → Text.Clean (tira controle) → Text.Trim; vazio = null."""
    if v is None:
        return None
    if isinstance(v, bool):
        s = "true" if v else "false"
    elif isinstance(v, float) and v.is_integer():
        s = str(int(v))
    else:
        s = str(v)
    s = s.replace(NBSP, " ")
    s = "".join(ch for ch in s if not (ord(ch) < 32 or 0x7F <= ord(ch) <= 0x9F))
    s = s.strip()
    return s or None


def chave(v):
    """fnChave: texto em minúsculas (e-mail, chave de pessoa). Vazio = null."""
    t = texto(v)
    return t.lower() if t else None


def dobra(v):
    """fnDobra: minúsculas, sem acento, espaços repetidos viram 1, sem espaço/ponto nas pontas.
    Usada no de-para de motivos e no apelido do aprovador da ATP."""
    t = texto(v)
    if not t:
        return None
    t = t.lower().translate(_ACENTOS)
    t = " ".join(p for p in t.split(" ") if p)
    t = t.strip(" .")
    return t or None


def eh_sim(v):
    """fnSim: SIM/S/TRUE/VERDADEIRO/1/X (sem diferenciar caixa) = verdadeiro; resto = falso."""
    t = texto(v)
    return bool(t) and t.upper() in SIM


# ============================================================== período de carga (parâmetros AnoInicio/AnoFim)
def periodo_carga(ano_inicio, ano_fim, hoje):
    """DataInicio = 01/01/AnoInicio; DataFim = 31/12/AnoFim (AnoFim = 0 → ano de hoje, UTC−3)."""
    fim = hoje.year if not ano_fim else ano_fim
    return dt.date(ano_inicio, 1, 1), dt.date(fim, 12, 31)


def no_periodo(d, inicio, fim):
    return d is not None and inicio <= d <= fim


# ============================================================== calendário (dCalendario) — D-4
def feriados_confirmados(linhas):
    """stgFeriados: só Situacao = 'Confirmado' entra no cálculo. linhas = [(data, situacao)]."""
    return {d for d, sit in linhas if d is not None and (texto(sit) or "").upper() == "CONFIRMADO"}


def dia_util(d, feriados):
    """dCalendario[DiaUtil]: segunda a sexta E não feriado confirmado (D-4)."""
    return 1 if (d.isoweekday() <= 5 and d not in feriados) else 0


def semana_iso(d):
    """dCalendario[AnoISO], [SemanaISO], [AnoSemanaISO]: ISO 8601 (semana seg–dom; a semana
    pertence ao ano da sua quinta-feira). M: quinta = d + 3 − DayOfWeek(d, Monday)."""
    quinta = d + dt.timedelta(days=3 - d.weekday())
    sem = (quinta.timetuple().tm_yday - 1) // 7 + 1
    return quinta.year, sem, quinta.year * 100 + sem


def calendario(inicio, fim, feriados):
    """{data: registro} de inicio a fim (inclusive)."""
    cal = {}
    d = inicio
    while d <= fim:
        a, s, a_s = semana_iso(d)
        cal[d] = {"util": dia_util(d, feriados), "ano_iso": a, "semana_iso": s, "ano_semana": a_s,
                  "ano_mes": d.year * 100 + d.month}
        d += dt.timedelta(days=1)
    return cal


# ============================================================== pessoas — D-6
def pessoa_ativa(p, d):
    """Participa da rotina e d dentro de [DataEntrada, DataSaida] (null = sem limite)."""
    if not p.get("participa"):
        return False
    if p.get("entrada") and d < p["entrada"]:
        return False
    if p.get("saida") and d > p["saida"]:
        return False
    return True


def publico_inclui(publico, funcao):
    """Metas[Publico]: 'Todos' ou lista separada por ';' de funções (sem diferenciar caixa)."""
    itens = {(texto(x) or "").upper() for x in (publico or "").split(";")}
    return "TODOS" in itens or (texto(funcao) or "").upper() in itens


# ============================================================== metas e cotas (fMetaDia) — D-1, D-4, D-5
def meta_vigente(m, d):
    return (m["inicio"] is None or d >= m["inicio"]) and (m["fim"] is None or d <= m["fim"])


def uteis_por_semana(cal, feriados):
    """Dias úteis de cada semana ISO, contando também os dias da semana que caem fora do calendário carregado
    (ex.: 29–31/12/2025 na semana 2026-S01). M: fMetaDia, passo UteisSemana (datas de Inicio−6 a Fim+6)."""
    ini, fim = min(cal), max(cal)
    n = Counter()
    d = ini - dt.timedelta(days=6)
    while d <= fim + dt.timedelta(days=6):
        if dia_util(d, feriados):
            n[semana_iso(d)[2]] += 1
        d += dt.timedelta(days=1)
    return n


def cotas(pessoas, metas, cal, justificados, feriados=None):
    """fMetaDia: uma linha por pessoa × dia útil × indicador com meta vigente e público que inclui a função.
    Cota: Diária = Q; Semanal = Q ÷ dias úteis da semana ISO inteira (mesmo fora do período); Mensal = Q ÷ dias úteis do mês (PREMISSA P1:
    a meta de um período é a soma das cotas dos seus dias úteis — semana partida entre meses fica proporcional).
    Justificado = 1 se (pessoa, dia) tem justificativa cujo motivo desconta a meta (D-5).
    Devolve lista de dicts {chave, data, ind, cota, just}."""
    util = [d for d, r in cal.items() if r["util"]]
    if feriados is None:  # sem a tabela: feriados dentro do calendário; fora dele, só seg–sex
        feriados = {d for d, r in cal.items() if d.isoweekday() <= 5 and not r["util"]}
    n_sem = uteis_por_semana(cal, feriados)
    n_mes = Counter(cal[d]["ano_mes"] for d in util)
    saida = []
    for p in pessoas:
        for m in metas:
            if m.get("tipo", "Contagem") != "Contagem" or not publico_inclui(m["publico"], p["funcao"]):
                continue
            cad = dobra(m["cadencia"]) or ""
            for d in util:
                if not meta_vigente(m, d) or not pessoa_ativa(p, d):
                    continue
                if cad == "diaria":
                    c = m["qtd"]
                elif cad == "semanal":
                    c = m["qtd"] / n_sem[cal[d]["ano_semana"]]
                elif cad == "mensal":
                    c = m["qtd"] / n_mes[cal[d]["ano_mes"]]
                else:
                    continue
                saida.append({"chave": p["chave"], "data": d, "ind": m["ind"], "cota": c,
                              "just": 1 if (p["chave"], d) in justificados else 0})
    return saida


def meta(cotas_lista, filtro, ref, descontada):
    """[Meta Bruta] / [Meta Descontada]: Σ cotas dos dias ≤ data de referência no contexto, ROUND 4.
    Sem cota no contexto → None (BLANK). Descontada com bruta existente e tudo justificado → 0."""
    sel = [c for c in cotas_lista if filtro(c) and c["data"] <= ref]
    if not sel:
        return None
    if descontada:
        return round(sum(c["cota"] for c in sel if c["just"] == 0), 4)
    return round(sum(c["cota"] for c in sel), 4)


# ============================================================== justificativa — D-5
def motivo(texto_celula, de_para):
    """stgJustificativa: dobra(texto) → CodMotivo pelo de-para; texto novo → 'NAO_MAPEADO' (desconta e gera aviso)."""
    k = dobra(texto_celula)
    if k is None:
        return None
    return de_para.get(k, "NAO_MAPEADO")


def justificados(celulas, de_para, desconta, cal):
    """Conjunto (chave, data) que desconta meta: célula não vazia, dia útil, motivo com DescontaMeta = SIM.
    celulas = [(chave, data, texto)]. Duplicata (mesma pessoa e dia) conta uma vez."""
    out = set()
    for k, d, t in celulas:
        cod = motivo(t, de_para)
        if cod is None or k is None or d not in cal or not cal[d]["util"]:
            continue
        if desconta.get(cod, True):
            out.add((k, d))
    return out


# ============================================================== realizado (fRegistroRotina) — D-2, D-3, D-6
def indicadores_da_inspecao(risco_critico):
    """Lista de Inspeção (transição D-2): toda inspeção conta 1 AST; com RISCO CRÍTICO IDENTIFICADO = SIM
    conta também 1 RC. NÃO/NA/vazio → só AST."""
    return ["AST", "RC"] if (dobra(risco_critico) == "sim") else ["AST"]


def inova_conta(status):
    """Inova: exclui Cancelado e Rascunho (sem diferenciar caixa/acento/espaço); status vazio conta (como hoje)."""
    return dobra(status) not in ("cancelado", "rascunho")


def ferramenta(f):
    """Notificação/PARE (D-3: só contagem): 'Notificação de Perigo' → NOTIF; 'PARE'/'Pare' → PARE; resto fora."""
    k = dobra(f)
    return {"notificacao de perigo": "NOTIF", "pare": "PARE"}.get(k)


def pessoa_atp(aprovador, apelidos):
    """ATP (D-2): crédito ao Aprovador (PREMISSA P3), pelo apelido dobrado → chave da pessoa.
    apelidos = {dobra(texto): chave} montado de config AliasATP + nomes do cadastro."""
    return apelidos.get(dobra(aprovador))


def registro_valido(chave_pessoa, d, pessoas_por_chave, inicio, fim):
    """fRegistroRotina mantém só registros de quem participa da rotina, dentro da vigência e do período de carga."""
    p = pessoas_por_chave.get(chave_pessoa)
    return p is not None and no_periodo(d, inicio, fim) and pessoa_ativa(p, d)


# ============================================================== medidas — D-5
def status(real, bruta, desc):
    """[Status] por pessoa × indicador: sem meta → None; OK se real ≥ meta descontada (e não é 0 × 0);
    senão Justificado se houve desconto (bruta > descontada); senão Pendente."""
    if bruta is None:
        return None
    r = real or 0
    d = desc or 0
    if r >= d and (d > 0 or r > 0):
        return "OK"
    if bruta > d:
        return "Justificado"
    return "Pendente"


def variacao(real, desc):
    """[Variação] = Realizado − Meta Descontada (negativo = falta), mesmo sinal em todas as cadências."""
    if desc is None:
        return None
    return (real or 0) - desc


def aderencia(pares):
    """[Aderência] de UM indicador: Σ_pessoa MIN(real, meta) ÷ Σ_pessoa meta (teto de 100% por pessoa).
    pares = [(real, meta_descontada)]; meta None = pessoa sem meta (contribui 0). Σ meta = 0 → None."""
    m = sum(x for _, x in pares if x is not None)
    if not m:
        return None
    return sum(min(r or 0, x) for r, x in pares if x is not None) / m


# ============================================================== treinamento — D-7
def ultima_foto(datas_foto, fim_periodo):
    """[Data da Foto de Treinamento]: a foto mais recente com data ≤ fim do período (e ≤ data de referência)."""
    c = [d for d in datas_foto if d <= fim_periodo]
    return max(c) if c else None


def pct_treinamento(pessoas, foto, vencidos):
    """[% Treinamento] = pessoas sem treinamento vencido ÷ pessoas do cadastro (participantes ativos na data da foto).
    pessoas = lista de dicts; vencidos = conjunto de chaves com Situação = 'Vencido' na foto."""
    if foto is None:
        return None
    ativos = {p["chave"] for p in pessoas if pessoa_ativa(p, foto)}
    if not ativos:
        return None
    return (len(ativos) - len(ativos & vencidos)) / len(ativos)


# ============================================================== fonte de arquivo — D-7
def arquivo_mais_recente(arquivos, contem):
    """fnArquivoRecente: entre os arquivos da pasta cujo nome contém o trecho (sem diferenciar caixa) e não começa
    com '~$', o de maior 'Date modified'. arquivos = [(nome, modificado)]. Nenhum → None (o M dá erro claro)."""
    c = [a for a in arquivos if contem.lower() in a[0].lower() and not a[0].startswith("~$")]
    return max(c, key=lambda a: a[1]) if c else None


def faltando(obrigatorias, colunas):
    """Trava ColunasObrigatorias: lista do que falta (vazia = ok)."""
    return [c for c in obrigatorias if c not in colunas]


MESES_PT = {m: i + 1 for i, m in enumerate("jan fev mar abr mai jun jul ago set out nov dez".split())}


def data_pt(v):
    """fnDataPt: '12/nov/26' → 2026-11-12; número de série/data passam direto; inválido → None."""
    if isinstance(v, dt.date):
        return v
    if isinstance(v, (int, float)) and v > 1:
        return dt.date(1899, 12, 30) + dt.timedelta(days=int(v))
    t = dobra(v)
    if not t:
        return None
    partes = t.replace(".", "").split("/")
    if len(partes) != 3 or partes[1] not in MESES_PT:
        return None
    try:
        a = int(partes[2])
        return dt.date(a + 2000 if a < 100 else a, MESES_PT[partes[1]], int(partes[0]))
    except ValueError:
        return None
