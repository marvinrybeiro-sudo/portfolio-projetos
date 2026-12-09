"""Constrói as 7 specs Vega da página "Atividades eAM": eam-kpis, eam-periodicidade, eam-diretoria, eam-meses, eam-config,
eam-conferir e eam-lista (.json em deneb/).

Protótipo aprovado em 23/11/2026: prototipos/atividades-eam/. As specs JSON desta pasta são a fonte da verdade; este script só as
escreve (expressões repetitivas, como o formato pt-BR, ficam num lugar só; os helpers de marcas vêm de construir_simulacao_dual.py).
Uso:  python -I deneb/construir_atividades_eam.py        (depois: python -I deneb/gerar_pagina.py, com o Desktop fechado)

Campos de cada dataset (nomes das projeções em gerar_pagina.py, função visuais_atividades_eam):
  eam-kpis          Atividades, Tipos, WOs, ComWO, HHCiclo, CiclosExtras, AtivExtras, PesosRotas, Rotas       (só medidas: 1 linha)
  eam-periodicidade Per, Atividades, Tipos, HH
  eam-diretoria     Dir, Atividades, Tipos, HH
  eam-meses         Mes, Ordem, Atividades, Tipos
  eam-config        Atividade + colunas constantes da atividade + medidas por atividade (WOs, fora do padrão, TAGs fora do padrão)
  eam-conferir      Atividade, TipoAtivo + medidas por atividade e escalares de duplicata/semanal
  eam-lista         colunas de Dim_Atividade_eAM + colunas de Fato_WO (produto cartesiano; WOsM = 1 só no par certo) + 3 constantes
"""
import importlib.util
import pathlib

DENEB = pathlib.Path(__file__).resolve().parent
_sp = importlib.util.spec_from_file_location("sim_dual", DENEB / "construir_simulacao_dual.py")
S = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(S)

texto, retangulo, regua, circulo, F, sig, s, v = S.texto, S.retangulo, S.regua, S.circulo, S.F, S.sig, S.s, S.v
AZUL, TITULO, TEXTO, SEC, BORDA, BORDA_AZUL, BLOCO, PAGINA, GRADE = (S.AZUL, S.TITULO, S.TEXTO, S.SEC, S.BORDA, S.BORDA_AZUL,
                                                                     S.BLOCO, S.PAGINA, S.GRADE)
ATENCAO = S.ATENCAO_TXT   # #8A5A00 (contraste ≥ 4,5:1 sobre branco e sobre #E6EFF8)
VENCIDA_TXT = S.VENCIDA_TXT
EM_DIA_TXT = S.EM_DIA_TXT
PASSO_ENTRADA = 45


def animacao():
    sinais = S.animacao()
    for x in sinais:
        if x["name"] == "passoEntrada":
            x["value"] = PASSO_ENTRADA
    return sinais


def pk(idx, passo=None):
    """Progresso 0..1 (ease-out cúbico) da entrada do item `idx` (expressão Vega); duracaoEntrada = 0 devolve 1."""
    passo = "passoEntrada" if passo is None else passo
    return "(1 - pow(1 - clamp((entrada - min(%s, 12) * %s) / duracaoEntrada, 0, 1), 3))" % (idx, passo)


def inteiro(x):
    return F(x, 0)


def data_br(ms):
    return "timeFormat(%s, '%%d/%%m/%%Y')" % ms


def spec(descricao, sinais, dados, marcas):
    return {"$schema": "https://vega.github.io/schema/vega/v5.json", "description": descricao,
            "width": s("pbiContainerWidth"), "height": s("pbiContainerHeight"), "autosize": {"type": "none"}, "padding": 0,
            "signals": sinais, "data": dados, "marks": marcas}


def fundo_clicavel():
    """Retângulo transparente atrás de tudo: clicar no vazio limpa o filtro cruzado."""
    return {"type": "rect", "name": "fundo", "encode": {"update": {
        "x": v(0), "y": v(0), "width": s("width"), "height": s("height"), "fill": v("transparent")}}}


def titulo_bloco(titulo, sub):
    return [texto(16, 30, titulo, 20, TITULO, True, op="pEntrada"),
            texto(16, 50, sub, 14, SEC, op="pEntrada", limit="width - 32")]


def clique_filtro(mark, expr_fila, valor_sinal):
    """Handler do sinal local de seleção: clicar no selecionado limpa; senão aplica o filtro cruzado (padrão de cartoes-situacao.json)."""
    return ("datum.sel ? (pbiCrossFilterClear() ? '' : '') : (pbiCrossFilterApply(event, '%s', {limit: 2500}) ? %s : %s)"
            % (expr_fila, valor_sinal, valor_sinal))


# =====================================================================================================================
# 1. KPIs
# =====================================================================================================================
def spec_kpis():
    desc = (
        "Faixa de 6 indicadores da página Atividades eAM (protótipo aprovado em 23/11/2026): atividades CS-CALIB (com o resumo dos tipos), "
        "ordens de serviço (WO), cobertura de WO, HH por ciclo, WOs de 2º+ ciclo (próximos ciclos da programação preventiva no eAM, "
        "Cycle Id >= 2, fora o semanal) e pesos nas rotas. Só leitura; responde aos filtros da página (periodicidade, diretoria, mês, busca e exceções). "
        "Campos (uma linha, só medidas): Atividades ([Atividades eAM]), Tipos ([Tipos de Atividade (Texto)]), WOs ([WOs eAM]), "
        "ComWO ([Atividades com WO]), HHCiclo ([HH por Ciclo]), CiclosExtras ([Ciclos Extras]), AtivExtras ([Atividades com Ciclo Extra]), "
        "PesosRotas ([Pesos nas Rotas]), Rotas ([Atividades de Rota]). Entrada ao carregar: números contando; duracaoEntrada = 0 desliga.")
    sinais = animacao() + [
        sig("g", value=12),
        sig("w", "(width - 5 * g) / 6"),
        sig("d", "length(data('dataset')) ? data('dataset')[0] : {}"),
    ]
    cards = [
        {"i": 0, "rot": "Atividades CS-CALIB", "dica": "Atividades de calibração do eAM (Quasar, recurso CS-CALIB) no filtro: balanças, rotas de pesos e o atendimento semanal."},
        {"i": 1, "rot": "Ordens de serviço (WO)", "dica": "WOs do eAM das atividades no filtro, sem as canceladas."},
        {"i": 2, "rot": "Cobertura de WO", "dica": "Atividades que já têm pelo menos uma WO no eAM, de todas as atividades no filtro."},
        {"i": 3, "rot": "HH por ciclo", "dica": "Soma do HH de uma execução de cada atividade no filtro (Quasar)."},
        {"i": 4, "rot": "WOs de 2º+ ciclo", "dica": "WOs dos próximos ciclos da programação preventiva no eAM (Cycle Id ≥ 2), além da 1ª execução de cada atividade (fora o atendimento semanal)."},
        {"i": 5, "rot": "Pesos nas rotas", "dica": "Pesos ativos que estão nas rotas de pesos das atividades no filtro."},
    ]
    dados = [
        {"name": "dataset"},
        {"name": "cards", "values": cards, "transform": [
            {"type": "formula", "as": "num",
             "expr": "[d.Atividades, d.WOs, d.ComWO, d.HHCiclo, d.CiclosExtras, d.PesosRotas][datum.i] || 0"},
            {"type": "formula", "as": "x", "expr": "datum.i * (w + g)"}]},
    ]
    p = "(1 - pow(1 - clamp((entrada - datum.i * 60) / max(1, duracaoEntrada - 300), 0, 1), 3))"
    valor = ("datum.i == 2 ? " + inteiro("datum.num * " + p) + " + ' de ' + " + inteiro("d.Atividades || 0")
             + " : datum.i == 3 ? " + F("datum.num * " + p, 1) + " : " + inteiro("datum.num * " + p))
    sub = ("datum.i == 0 ? (d.Tipos || '') : datum.i == 1 ? 'não canceladas' : datum.i == 2 ? 'atividades com WO' : "
           "datum.i == 3 ? 'soma de 1 execução de cada' : datum.i == 4 ? (datum.num > 0 ? 'próximos ciclos · ' + (d.AtivExtras || 0) + ' ativ.' : 'apenas 1º ciclo') : "
           "'em ' + (d.Rotas || 0) + ((d.Rotas || 0) == 1 ? ' rota' : ' rotas')")
    marcas = [
        retangulo("=datum.x + 0.5", 0.5, "=w - 1", "=height - 1", "#FFFFFF", BORDA, 1, 6, op=p, de="cards", interativo=True,
                  tip="datum.dica"),
        texto("=datum.x + 12", 28, "=datum.rot", 14, SEC, op=p, de="cards", limit="w - 20"),
        texto("=datum.x + 12", 70, "=" + valor, 40, TITULO, True, op=p, de="cards", limit="w - 24"),
        texto("=datum.x + 12", 90, "=" + sub, 14, SEC, op=p, de="cards", limit="w - 20"),
    ]
    return spec(desc, sinais, dados, marcas)


# =====================================================================================================================
# 2 e 3. Barras horizontais (periodicidade, diretoria)
# =====================================================================================================================
def spec_barras(campo, titulo, sub, desc, por_dados, rotulo_dica):
    """Barras horizontais de uma cor, começando em zero, uma linha clicável por categoria (filtro cruzado em datum.<campo>)."""
    sinais = animacao() + [
        sig("selecionada", value="", on=[{"events": "@barra:click", "update":
            "datum.n > 0 ? (" + clique_filtro("barra", "datum.%s == _{%s}_" % (campo, campo), "datum.chave") + ") : selecionada"},
            {"events": "@fundo:click", "update": "pbiCrossFilterClear() ? '' : ''"}]),
        sig("nCats", "length(data('cats'))"),
        sig("x0", value=150), sig("wMax", "max(40, width - x0 - 54)"), sig("y0", value=62),
        sig("ln", "min(34, (height - 70) / max(1, nCats))"),
        sig("maxN", "max(1, length(data('maximo')) ? data('maximo')[0].m : 1)"),
        sig("algumSel", "length(data('cats')) && length(data('catsSel')) > 0"),
    ]
    dados = por_dados + [
        {"name": "catsSel", "source": "cats", "transform": [{"type": "filter", "expr": "datum.sel"}]},
        {"name": "maximo", "source": "cats", "transform": [{"type": "aggregate", "ops": ["max"], "fields": ["n"], "as": ["m"]}]},
    ]
    p = pk("datum.i")
    y = "y0 + datum.i * ln"
    dica = ("{'" + rotulo_dica + "': datum.rotulo, 'Atividades': datum.n + ' (' + (datum.tipos || 'nenhuma') + ')', "
            "'HH por ciclo': " + F("datum.hhc || 0") + " + ' HH', "
            "'Filtro': datum.n == 0 ? 'nenhuma atividade com os outros filtros' : datum.sel ? 'clique de novo para limpar' : 'clique para filtrar · Ctrl ou Shift para vários'}")
    barra = retangulo(8, "=%s - 4" % y, "=width - 16", 30, "=datum.sel ? '%s' : 'transparent'" % BLOCO, None, 1, 4, de="cats",
                      interativo=True, nome="barra", tip=dica, cursor="pointer", op="(algumSel && !datum.sel ? 0.4 : 1) * " + p,
                      hover={"fill": s("datum.sel ? '%s' : '%s'" % (BLOCO, PAGINA))})
    rotulo = texto(16, "=%s + 17" % y, "=datum.rotulo", 16, "=datum.sel ? '%s' : '%s'" % (AZUL, TEXTO), False, de="cats",
                   op="(algumSel && !datum.sel ? 0.4 : 1) * " + p, limit=130)
    rotulo["encode"]["update"]["fontWeight"] = s("datum.sel ? 'bold' : 'normal'")
    marcas = [fundo_clicavel()] + titulo_bloco(titulo, sub) + [
        barra, rotulo,
        retangulo("=x0", "=%s + 1" % y, "=max(datum.n ? 3 : 0, round(wMax * datum.n / maxN * %s))" % p, 18, AZUL, None, 1, 2, de="cats",
                  op="algumSel && !datum.sel ? 0.4 : 1"),
        texto("=x0 + max(datum.n ? 3 : 0, round(wMax * datum.n / maxN * %s)) + 8" % p, "=%s + 17" % y, "=" + inteiro("datum.n"), 16, TEXTO, True,
              de="cats", op="(algumSel && !datum.sel ? 0.4 : 1) * " + p),
    ]
    return spec(desc, sinais, dados, marcas)


def lookup_cats(chave, campo):
    return [{"type": "lookup", "from": "dataset", "key": campo, "fields": [chave], "values": ["Atividades", "Tipos", "HH", "__selected__"],
             "as": ["n", "tipos", "hhc", "selx"]},
            {"type": "formula", "as": "n", "expr": "datum.n || 0"},
            {"type": "formula", "as": "sel", "expr": "datum.selx == 'on' || selecionada === datum.chave"}]


def spec_periodicidade():
    desc = (
        "Atividades por periodicidade (intervalo cadastrado no eAM: 7, 84, 168 e 336 dias) em barras horizontais de uma cor, começando em zero, "
        "com o número de atividades ao lado. Clique numa barra filtra a página (filtro cruzado em datum.Per, {limit: 2500}, modo avançado; "
        "Ctrl ou Shift = vários; 2º clique limpa). Dica: tipos de atividade e HH por ciclo. Campos: Per (Dim_Atividade_eAM[PeriodicidadeDias]), "
        "Atividades ([Atividades eAM]), Tipos ([Tipos de Atividade (Texto)]), HH ([HH por Ciclo]). A escala usa o maior valor visível. "
        "Entrada ao carregar: barras crescendo; duracaoEntrada = 0 desliga.")
    nomes = {7: "semanal", 84: "trimestral", 168: "semestral", 336: "anual"}
    cats0 = [{"Per": p, "chave": p, "rotulo": "%d d · %s" % (p, n)} for p, n in nomes.items()]
    dados = [{"name": "dataset"}, {"name": "cats0", "values": cats0},
             {"name": "cats", "source": "cats0", "transform": lookup_cats("Per", "Per") + [
                 {"type": "window", "ops": ["row_number"], "as": ["r"]},
                 {"type": "formula", "as": "i", "expr": "datum.r - 1"}]}]
    return spec_barras("Per", "Periodicidade", "intervalo cadastrado no eAM", desc, dados, "Intervalo")


def spec_diretoria():
    desc = (
        "Atividades por diretoria (pela sigla do código da atividade: REDUÇÃO, REFINARIA, PORTO, PAE), da maior para a menor, em barras "
        "horizontais de uma cor, começando em zero. Clique numa barra filtra a página (filtro cruzado em datum.Dir, {limit: 2500}, modo "
        "avançado; Ctrl ou Shift = vários; 2º clique limpa). Campos: Dir (Dim_Atividade_eAM[DiretoriaCodigo]), Atividades ([Atividades eAM]), "
        "Tipos ([Tipos de Atividade (Texto)]), HH ([HH por Ciclo]). Entrada ao carregar: barras crescendo; duracaoEntrada = 0 desliga.")
    dados = [{"name": "dataset"},
             {"name": "cats", "source": "dataset", "transform": [
                 {"type": "filter", "expr": "isValid(datum.Dir)"},
                 {"type": "formula", "as": "chave", "expr": "datum.Dir"},
                 {"type": "formula", "as": "rotulo", "expr": "datum.Dir"},
                 {"type": "formula", "as": "n", "expr": "datum.Atividades || 0"},
                 {"type": "formula", "as": "tipos", "expr": "datum.Tipos"},
                 {"type": "formula", "as": "hhc", "expr": "datum.HH"},
                 {"type": "formula", "as": "selx", "expr": "datum.__selected__"},
                 {"type": "formula", "as": "sel", "expr": "datum.selx == 'on' || selecionada === datum.chave"},
                 {"type": "collect", "sort": {"field": ["n", "chave"], "order": ["descending", "ascending"]}},
                 {"type": "window", "ops": ["row_number"], "as": ["r"]},
                 {"type": "formula", "as": "i", "expr": "datum.r - 1"}]}]
    return spec_barras("Dir", "Diretoria", "pela sigla do código da atividade", desc, dados, "Diretoria")


# =====================================================================================================================
# 4. Próxima execução por mês
# =====================================================================================================================
def spec_meses():
    desc = (
        "Atividades por mês da próxima execução (data cadastrada no Quasar), em colunas de uma cor que começam em zero, com os meses sem "
        "atividade entre o primeiro e o último mantidos como lacuna e o ano embaixo. Clique numa coluna filtra a página (filtro cruzado em "
        "datum.Ordem, {limit: 2500}, modo avançado; Ctrl ou Shift = vários; 2º clique limpa). Campos: Mes (Dim_Atividade_eAM[MesProximo]), "
        "Ordem (Dim_Atividade_eAM[MesProximoOrdem]), Atividades ([Atividades eAM]), Tipos ([Tipos de Atividade (Texto)]). "
        "Entrada ao carregar: colunas crescendo; duracaoEntrada = 0 desliga.")
    sinais = animacao() + [
        sig("selecionada", value="", on=[{"events": "@coluna:click", "update":
            "datum.n > 0 ? (" + clique_filtro("coluna", "datum.Ordem == _{Ordem}_", "datum.ordem") + ") : selecionada"},
            {"events": "@fundo:click", "update": "pbiCrossFilterClear() ? '' : ''"}]),
        sig("mn", "length(data('faixa')) ? data('faixa')[0].mn : 0"),
        sig("mx", "length(data('faixa')) ? data('faixa')[0].mx : 0"),
        sig("nM", "mn > 0 ? (floor(mx / 100) * 12 + mx % 100) - (floor(mn / 100) * 12 + mn % 100) + 1 : 0"),
        sig("slot", "min(56, (width - 32) / max(1, nM))"),
        sig("bw", "min(20, slot - 6)"),
        sig("y0", value=172), sig("altMax", value=80),
        sig("maxN", "max(1, length(data('maximo')) ? data('maximo')[0].m : 1)"),
        sig("algumSel", "length(data('selMeses')) > 0"),
    ]
    dados = [
        {"name": "dataset"},
        {"name": "faixa", "source": "dataset", "transform": [
            {"type": "filter", "expr": "isValid(datum.Ordem)"},
            {"type": "aggregate", "ops": ["min", "max"], "fields": ["Ordem", "Ordem"], "as": ["mn", "mx"]}]},
        {"name": "meses", "transform": [
            {"type": "sequence", "start": 0, "stop": s("nM"), "as": "k"},
            {"type": "formula", "as": "idx", "expr": "floor(mn / 100) * 12 + (mn % 100 - 1) + datum.k"},
            {"type": "formula", "as": "mes", "expr": "datum.idx % 12"},
            {"type": "formula", "as": "ano", "expr": "floor(datum.idx / 12)"},
            {"type": "formula", "as": "ordem", "expr": "datum.ano * 100 + datum.mes + 1"},
            {"type": "formula", "as": "Ordem", "expr": "datum.ordem"},
            {"type": "lookup", "from": "dataset", "key": "Ordem", "fields": ["ordem"], "values": ["Atividades", "Tipos", "__selected__"],
             "as": ["n", "tipos", "selx"]},
            {"type": "formula", "as": "n", "expr": "datum.n || 0"},
            {"type": "formula", "as": "sel", "expr": "datum.selx == 'on' || selecionada === datum.ordem"},
            {"type": "formula", "as": "x", "expr": "16 + datum.k * slot"},
            {"type": "formula", "as": "nome", "expr": "['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'][datum.mes]"}]},
        {"name": "selMeses", "source": "meses", "transform": [{"type": "filter", "expr": "datum.sel"}]},
        {"name": "maximo", "source": "meses", "transform": [{"type": "aggregate", "ops": ["max"], "fields": ["n"], "as": ["m"]}]},
        {"name": "anos", "source": "meses", "transform": [
            {"type": "aggregate", "groupby": ["ano"], "ops": ["min", "max"], "fields": ["k", "k"], "as": ["k0", "k1"]},
            {"type": "formula", "as": "xc", "expr": "16 + (datum.k0 + datum.k1 + 1) / 2 * slot"}]},
    ]
    p = pk("datum.k", "30")
    dim = "(algumSel && !datum.sel ? 0.4 : 1)"
    dica = ("{'Mês': datum.nome + '/' + datum.ano, 'Atividades': datum.n + ' (' + (datum.tipos || 'nenhuma') + ')', "
            "'Filtro': datum.n == 0 ? 'nenhuma atividade neste mês com os outros filtros' : datum.sel ? 'clique de novo para limpar' : 'clique para filtrar · Ctrl ou Shift para vários'}")
    marcas = [fundo_clicavel()] + titulo_bloco("Próxima execução", "mês da data cadastrada no Quasar") + [
        retangulo("=datum.x", 66, "=slot", 140, "=datum.sel ? '%s' : 'transparent'" % BLOCO, None, 1, 4, de="meses", interativo=True, nome="coluna",
                  tip=dica, cursor="pointer", op=p, hover={"fill": s("datum.sel ? '%s' : '%s'" % (BLOCO, PAGINA))}),
        retangulo("=datum.x + (slot - bw) / 2", "=y0 - round(altMax * datum.n / maxN * %s)" % p, "=bw", "=round(altMax * datum.n / maxN * %s)" % p,
                  AZUL, None, 1, 2, de="meses", op=dim),
        texto("=datum.x + slot / 2", "=y0 - round(altMax * datum.n / maxN * %s) - 6" % p, "=datum.n > 0 ? " + inteiro("datum.n") + " : ''", 14,
              TEXTO, True, "center", op="%s * %s" % (dim, p), de="meses"),
        texto("=datum.x + slot / 2", "=y0 + 18", "=slot < 28 ? pad(datum.mes + 1, 2, '0', 'left') : datum.nome", 14, "=datum.sel ? '%s' : '%s'" % (AZUL, SEC), False, "center", de="meses", op=p),
        regua(16, "=16 + nM * slot", "=y0", None, BORDA_AZUL, op="pEntrada"),
        texto("=datum.xc", "=y0 + 38", "=datum.ano", 14, SEC, align="center", de="anos", op="pEntrada"),
    ]
    marcas[-3]["encode"]["update"]["fontWeight"] = s("datum.sel ? 'bold' : 'normal'")
    return spec(desc, sinais, dados, marcas)


# =====================================================================================================================
# 5. Configuração padrão
# =====================================================================================================================
def modo(nome, campo_expr):
    """Datasets do valor mais frequente de um campo (derivado em `base`): m_<nome> = grupos por frequência, decrescente."""
    return {"name": "m_" + nome, "source": "base", "transform": [
        {"type": "aggregate", "groupby": [campo_expr], "ops": ["count"], "as": ["c"]},
        {"type": "collect", "sort": {"field": "c", "order": "descending"}}]}


def spec_config():
    desc = (
        "Configuração padrão no eAM (retrato do cadastro; não recebe filtro dos outros visuais, visualInteractions NoFilter): o que se repete "
        "em todas as atividades (recurso, departamento atribuído, operação e seq. do recurso, técnicos, schedule e status da Quasar) e nas WOs "
        "(tipo padrão, com o número de WOs fora do padrão e uma linha de exceção; departamento da WO só informativo, pois varia por WO: o mais frequente, os outros e a dica com todos). Clicar na linha de exceção filtra a lista e "
        "os demais visuais pelas atividades envolvidas (filtro cruzado em datum.ForaTipoA/ForaDeptA e no texto TagsTipo/TagsDept, {limit: 2500}); "
        "2º clique limpa. Rodapé: quem criou as atividades e quando. Campos (uma linha por atividade): Atividade, Recurso, Dept "
        "(DepartamentoAtribuido), Op (OperacaoSeq), Seq (SeqRecurso), Pessoas, Sched (ScheduleAtivo), StatusQ (StatusQuasar), Criador "
        "(CriadoPor), Criada (CriacaoAtividade), WOs ([WOs eAM]), ForaTipoA ([Atividades com Tipo de WO Fora do Padrão]), ForaDeptA "
        "([Atividades com Departamento de WO Fora do Padrão]), ForaTipoW ([WOs com Tipo Fora do Padrão]), ForaDeptW ([WOs com Departamento "
        "Fora do Padrão]), TagsTipo ([TAGs com Tipo de WO Fora do Padrão]), TagsDept ([TAGs com Departamento de WO Fora do Padrão]), "
        "TipoPad ([Tipo de WO Padrão]), DeptPad ([Departamento de WO Padrão]). Entrada ao carregar: linhas em fade; duracaoEntrada = 0 desliga.")
    # 29/11 (usuário): o departamento da WO muda com frequência e é normal -> informativo, sem exceção nem clique; só o tipo é exceção.
    aplica = ("datum.sel ? (pbiCrossFilterClear() ? '' : '') : datum.multi ? "
              "(pbiCrossFilterApply(event, 'datum.ForaTipoA > 0', {limit: 2500}) ? datum.id : datum.id) : "
              "(pbiCrossFilterApply(event, 'datum.ForaTipoA > 0 && indexof(datum.TagsTipo, _{chave}_) >= 0', {limit: 2500}) ? datum.id : datum.id)")
    campos = ("recurso", "dept", "op", "pessoas", "sched")
    sinais = animacao() + [
        sig("selecionada", value="", on=[{"events": "@excecaoT:click", "update": aplica},
                                         {"events": "@fundo:click", "update": "pbiCrossFilterClear() ? '' : ''"}]),
        sig("nAtiv", "length(data('dataset'))"),
        sig("tot", "length(data('totais')) ? data('totais')[0] : {}"),
        sig("nSel", "tot.nSel || 0"),
        sig("totWO", "tot.wo || 0"),
        sig("foraT", "tot.ft || 0"),
        sig("foraD", "tot.fd || 0"),
        sig("tipoPad", "(length(data('dataset')) ? data('dataset')[0].TipoPad : '') || 'REPAIR'"),
        sig("deptPad", "(length(data('dataset')) ? data('dataset')[0].DeptPad : '') || 'T801-CIVIL'"),
        sig("yR1", value=104), sig("yR2", value=278),
        sig("nExcT", "min(1, length(data('excT')))"),
        sig("yDept", "yR2 + 28 + nExcT * 28"),
        sig("nDept", "length(data('deptDist'))"),
        sig("dept1", "nDept ? data('deptDist')[0] : {}"),
        sig("deptLista", "nDept ? join(pluck(data('deptDist'), 'vc'), ', ') : ''"),
        sig("deptOutros", "nDept > 1 ? join(pluck(slice(data('deptDist'), 1, 3), 'vc'), ' · ') + (nDept > 3 ? ' · +' + (nDept - 3) + (nDept - 3 == 1 ? ' outro' : ' outros') : '') : ''"),
        sig("criador", "(length(data('dataset')) ? data('dataset')[0].Criador : '') || ''"),
        sig("criada", "length(data('dataset')) && isValid(data('dataset')[0].Criada) ? time(toDate(data('dataset')[0].Criada)) + 43200000 : null"),
    ]
    for nome in campos:
        sinais.append(sig("v_" + nome, "length(data('m_%s')) ? data('m_%s')[0].k : '—'" % (nome, nome)))
        sinais.append(sig("d_" + nome, "max(0, length(data('m_%s')) - 1)" % nome))
    dados = [
        {"name": "dataset"},
        {"name": "base", "source": "dataset", "transform": [
            {"type": "formula", "as": "recurso", "expr": "datum.Recurso || '—'"},
            {"type": "formula", "as": "dept", "expr": "datum.Dept || '—'"},
            {"type": "formula", "as": "op", "expr": "(datum.Op || '—') + ' · ' + (isValid(datum.Seq) ? datum.Seq : '—')"},
            {"type": "formula", "as": "pessoas", "expr": "'' + (isValid(datum.Pessoas) ? datum.Pessoas : '—')"},
            {"type": "formula", "as": "sched", "expr": "(datum.Sched == 'Yes' ? 'Ativo' : datum.Sched || '—') + ' · ' + (datum.StatusQ || '—')"}]},
        {"name": "totais", "source": "dataset", "transform": [
            {"type": "formula", "as": "sel", "expr": "datum.__selected__ == 'on' ? 1 : 0"},
            {"type": "aggregate", "ops": ["sum", "sum", "sum", "sum"], "fields": ["WOs", "ForaTipoW", "ForaDeptW", "sel"],
             "as": ["wo", "ft", "fd", "nSel"]}]},
    ]
    for nome in campos:
        dados.append({"name": "m_" + nome, "source": "base", "transform": [
            {"type": "aggregate", "groupby": [nome], "ops": ["count"], "as": ["c"]},
            {"type": "formula", "as": "k", "expr": "datum.%s" % nome},
            {"type": "collect", "sort": {"field": "c", "order": "descending"}}]})

    def excecoes(nome, tipo, campo_tags, campo_fora):
        """Uma linha por valor fora do padrão: WOs, atividades, rótulo da 1ª atividade; lê o texto 'rótulo (WO n, valor)' da medida."""
        return {"name": nome, "source": "dataset", "transform": [
            {"type": "filter", "expr": "(datum.%s || 0) > 0 && isValid(datum.%s)" % (campo_fora, campo_tags)},
            {"type": "formula", "as": "selr", "expr": "datum.__selected__ == 'on' ? 1 : 0"},
            {"type": "formula", "as": "it", "expr": "split(datum.%s, '; ')" % campo_tags},
            {"type": "flatten", "fields": ["it"], "as": ["item"]},
            {"type": "formula", "as": "val", "expr": "replace(datum.item, regexp('^.*, ([^)]*)[)]$'), '$1')"},
            {"type": "formula", "as": "rot", "expr": "replace(datum.item, regexp(' [(]WO .*$'), '')"},
            {"type": "aggregate", "groupby": ["val", "Atividade", "rot"], "ops": ["count", "max"], "fields": [None, "selr"], "as": ["c", "selr"]},
            # Total de atividades distintas em todos os valores (uma atividade pode ter WOs em dois valores).
            {"type": "joinaggregate", "ops": ["distinct"], "fields": ["Atividade"], "as": ["nAtivTot"]},
            {"type": "aggregate", "groupby": ["val", "nAtivTot"], "ops": ["count", "sum", "min", "max"], "fields": [None, "c", "rot", "selr"],
             "as": ["nAtiv", "nWO", "rotulo", "selr"]},
            {"type": "collect", "sort": {"field": ["nWO", "val"], "order": ["descending", "ascending"]}},
            {"type": "window", "ops": ["row_number"], "as": ["n"]},
            # Vários valores fora do padrão = UMA linha-resumo (antes cada valor era desenhado na mesma posição e os textos se sobrepunham).
            {"type": "formula", "as": "vc", "expr": "datum.val + ' (' + datum.nWO + ')'"},
            {"type": "joinaggregate", "ops": ["count", "sum", "values", "max"], "fields": [None, "nWO", "vc", "selr"],
             "as": ["nVal", "nWOTot", "vals", "selTot"]},
            {"type": "filter", "expr": "datum.n == 1"},
            {"type": "formula", "as": "multi", "expr": "datum.nVal > 1"},
            {"type": "formula", "as": "lista", "expr": "join(pluck(datum.vals, 'vc'), ', ')"},
            {"type": "formula", "as": "chave", "expr": "', ' + datum.val + ')'"},
            {"type": "formula", "as": "id", "expr": "datum.multi ? '%s:*' : '%s:' + datum.val" % (tipo, tipo)},
            {"type": "formula", "as": "tipo", "expr": "'%s'" % tipo},
            {"type": "formula", "as": "sel", "expr": "selecionada === datum.id || (nSel > 0 && datum.selTot > 0 && nSel == (datum.multi ? datum.nAtivTot : datum.nAtiv))"}]}
    dados.append(excecoes("excT", "T", "TagsTipo", "ForaTipoW"))
    dados += [
        {"name": "deptFora", "source": "dataset", "transform": [
            {"type": "filter", "expr": "(datum.ForaDeptW || 0) > 0 && isValid(datum.TagsDept)"},
            {"type": "formula", "as": "it", "expr": "split(datum.TagsDept, '; ')"},
            {"type": "flatten", "fields": ["it"], "as": ["item"]},
            {"type": "formula", "as": "val", "expr": "replace(datum.item, regexp('^.*, ([^)]*)[)]$'), '$1')"},
            {"type": "aggregate", "groupby": ["val"], "ops": ["count"], "as": ["nWO"]}]},
        {"name": "deptBase", "values": [{}], "transform": [
            {"type": "formula", "as": "val", "expr": "deptPad"},
            {"type": "formula", "as": "nWO", "expr": "totWO - foraD"}]},
        {"name": "deptDist", "source": ["deptFora", "deptBase"], "transform": [
            {"type": "filter", "expr": "datum.nWO > 0"},
            {"type": "collect", "sort": {"field": ["nWO", "val"], "order": ["descending", "ascending"]}},
            {"type": "formula", "as": "vc", "expr": "datum.val + ' ' + datum.nWO"}]},
    ]

    marcas = [fundo_clicavel()] + titulo_bloco("Configuração padrão no eAM", "o que se repete e onde há exceção")

    def grupo(y_texto, conteudo):
        return [texto(16, y_texto, conteudo, 14, SEC, True, op="pEntrada", limit=368),
                regua(16, "=width - 16", y_texto + 8, None, BORDA, op="pEntrada")]

    marcas += grupo(74, "='NA ATIVIDADE · iguais nas ' + nAtiv")
    for i, (rot, nome) in enumerate([("Recurso", "recurso"), ("Departamento atribuído", "dept"), ("Operação · seq. do recurso", "op"),
                                     ("Técnicos por execução", "pessoas"), ("Schedule · status", "sched")]):
        y = "yR1 + %d" % (28 * i)
        marcas += [texto(16, "=%s + 4" % y, rot, 14, SEC, op=pk(i)),
                   texto(196, "=%s + 4" % y, "=v_" + nome, 16, TEXTO, True, op=pk(i), limit=150),
                   texto("=width - 16", "=%s + 4" % y, "=d_%s > 0 ? '+' + d_%s + (d_%s == 1 ? ' diferente' : ' diferentes') : ''" % (nome, nome, nome),
                         14, ATENCAO, True, align="right", op=pk(i), tip="'Há ' + d_%s + ' atividade(s) com outro valor neste campo'" % nome)]
    marcas += grupo(248, "='NAS WOs · ' + " + inteiro("totWO"))

    def linha_wo(i, y, rotulo, padrao, fora, exc, tipo):
        yy = "(%s + 28)" % y
        plural = "outros tipos" if tipo == "T" else "outros departamentos"
        txt_exc = ("datum.multi ? datum.nWOTot + ' WOs em ' + datum.nVal + ' %s' : "
                   "datum.nWO + (datum.nWO == 1 ? ' WO ' : ' WOs ') + %s + datum.val + ' · ' + (datum.nAtiv == 1 ? datum.rotulo : datum.nAtiv + ' atividades')"
                   % (plural, "''" if tipo == "T" else "'em '"))
        rect = retangulo(12, "=%s - 14" % yy, "=width - 24", 24, "=datum.sel ? '%s' : 'transparent'" % BLOCO, None, 1, 4, de=exc, interativo=True,
                         nome="excecao" + tipo, cursor="pointer", op=pk(i + 1),
                         tip="datum.multi ? {'WOs': datum.nWOTot + ' fora do padrão', '%s': datum.lista, 'Atividades': datum.nAtivTot, "
                             "'Filtro': datum.sel ? 'clique de novo para limpar' : 'clique para ver as atividades na lista'} : "
                             "{'WOs': datum.nWO + ' com ' + datum.val, 'Atividades': datum.rotulo + (datum.nAtiv > 1 ? ' e mais ' + (datum.nAtiv - 1) : ''), "
                             "'Filtro': datum.sel ? 'clique de novo para limpar' : 'clique para ver as atividades na lista'}" % ("Tipos" if tipo == "T" else "Departamentos"),
                         hover={"fill": s("datum.sel ? '%s' : '%s'" % (BLOCO, PAGINA))})
        tri = {"type": "symbol", "interactive": False, "from": {"data": exc}, "encode": {"update": {
            "x": v(26), "y": s("%s - 3" % yy), "shape": v("triangle-up"), "size": v(110), "fill": v(ATENCAO), "opacity": s(pk(i + 1))}}}
        lin = texto(40, "=%s + 2" % yy, "=" + txt_exc, 14, ATENCAO, False, de=exc, op=pk(i + 1), limit="width - 56")
        lin["encode"]["update"]["fontWeight"] = s("datum.sel ? 'bold' : 'normal'")
        return [texto(16, "=%s + 4" % y, rotulo, 14, SEC, op=pk(i)),
                texto(196, "=%s + 4" % y, "=" + padrao, 16, TEXTO, True, op=pk(i), limit=150),
                texto("=width - 16", "=%s + 4" % y, "=%s > 0 ? %s + ' de ' + %s : ''" % (fora, inteiro("totWO - " + fora), inteiro("totWO")),
                      14, ATENCAO, True, align="right", op=pk(i)),
                rect, tri, lin]

    marcas += linha_wo(5, "yR2", "Tipo de WO", "tipoPad", "foraT", "excT", "T")
    # Departamento da WO: só informação (mais frequente em destaque; outros em cinza; dica com todos).
    dica_dept = "nDept > 1 ? {'Departamentos das WOs': deptLista, 'Obs.': 'o departamento varia por WO; não é exceção'} : ''"
    marcas += [texto(16, "=yDept + 4", "Departamento da WO", 14, SEC, op=pk(7)),
               texto(196, "=yDept + 4", "=dept1.val || '—'", 16, TEXTO, True, op=pk(7), limit=150, tip=dica_dept),
               texto("=width - 16", "=yDept + 4", "=nDept > 1 ? %s + ' de ' + %s : ''" % (inteiro("dept1.nWO"), inteiro("totWO")),
                     14, SEC, False, align="right", op=pk(7), tip=dica_dept),
               texto(16, "=yDept + 30", "=nDept > 1 ? 'varia por WO · ' + deptOutros : ''", 14, SEC, False, op=pk(8), limit="width - 32", tip=dica_dept)]
    marcas.append(texto(16, "=height - 30", "=criador ? 'Atividades criadas por ' + criador : ''", 14, SEC, op="pEntrada", limit="width - 32"))
    marcas.append(texto(16, "=height - 12", "=isValid(criada) ? 'em ' + " + data_br("criada") + " : ''", 14, SEC, op="pEntrada"))
    return spec(desc, sinais, dados, marcas)


# =====================================================================================================================
# 6. Para conferir
# =====================================================================================================================
def spec_conferir():
    desc = (
        "Pontos para conferir no eAM (retrato; não recebe filtro dos outros visuais, visualInteractions NoFilter): (1) atendimento semanal "
        "sem WO depois da última lançada, com a data da próxima esperada; (2) WOs abertas da activity antiga das balanças do Z26 (duplicatas), "
        "no escopo e fora dele, com a lista na dica; (3) atividades sem Dt Último Serviço na Quasar (informativo: será preenchido quando as WOs "
        "concluírem). Os pontos 1 e 2 são clicáveis e filtram a página pelas atividades envolvidas (filtro cruzado em datum.TipoAtivo e "
        "datum.ComDup, {limit: 2500}); o 3 só informa. Sem pontos, mostra 'Nada a conferir'. Campos (uma linha por atividade): Atividade, "
        "TipoAtivo, SemUltimo ([Atividades sem Dt Último Serviço]), ComDup ([Atividades com Duplicata Z26]), DupEscopo ([Duplicatas Z26 no "
        "Escopo]), DupAbertas ([Duplicatas Z26 Abertas]), DupFora ([Duplicatas Z26 Fora do Escopo]), DupTags ([TAGs com Duplicata Z26]), "
        "WOsSem ([WOs da Semanal]), UltSem ([Última WO da Semanal]), ProxSem ([Próxima WO da Semanal Esperada]). Entrada ao carregar: itens "
        "em fade; duracaoEntrada = 0 desliga.")
    sinais = animacao() + [
        sig("selecionada", value="", on=[
            {"events": "@item:click", "update":
                "datum.clic ? (datum.sel ? (pbiCrossFilterClear() ? '' : '') : (datum.id == 'sem' ? "
                "(pbiCrossFilterApply(event, \"datum.TipoAtivo == 'Apoio'\", {limit: 2500}) ? datum.id : datum.id) : "
                "(pbiCrossFilterApply(event, 'datum.ComDup > 0', {limit: 2500}) ? datum.id : datum.id))) : selecionada"},
            {"events": "@fundo:click", "update": "pbiCrossFilterClear() ? '' : ''"}]),
        sig("r", "length(data('totais')) ? data('totais')[0] : {}"),
        sig("d", "length(data('dataset')) ? data('dataset')[0] : {}"),
        sig("nSel", "r.nSel || 0"),
    ]
    dados = [
        {"name": "dataset"},
        {"name": "totais", "source": "dataset", "transform": [
            {"type": "formula", "as": "sel", "expr": "datum.__selected__ == 'on' ? 1 : 0"},
            {"type": "formula", "as": "apoio", "expr": "datum.TipoAtivo == 'Apoio' ? 1 : 0"},
            {"type": "formula", "as": "dup", "expr": "(datum.ComDup || 0) > 0 ? 1 : 0"},
            {"type": "aggregate", "ops": ["sum", "sum", "sum", "sum", "sum"], "fields": ["sel", "apoio", "dup", "SemUltimo", "DupEscopo"],
             "as": ["nSel", "nApoio", "nDup", "nSemUlt", "dupEsc"]}]},
        {"name": "itensBase", "values": [{"id": "sem", "o": 0, "clic": True}, {"id": "dup", "o": 1, "clic": True},
                                         {"id": "ult", "o": 2, "clic": False}]},
        {"name": "itens", "source": "itensBase", "transform": [
            {"type": "formula", "as": "tem", "expr": "datum.id == 'sem' ? (d.WOsSem || 0) > 0 && isValid(d.UltSem) : "
                                                       "datum.id == 'dup' ? (d.DupAbertas || 0) > 0 : (r.nSemUlt || 0) > 0"},
            {"type": "filter", "expr": "datum.tem"},
            {"type": "window", "ops": ["row_number"], "as": ["n"]},
            {"type": "formula", "as": "i", "expr": "datum.n - 1"},
            {"type": "formula", "as": "t", "expr":
                "datum.id == 'sem' ? 'Semanal sem WO depois de ' + timeFormat(time(toDate(d.UltSem)) + 43200000, '%d/%m/%Y') : "
                "datum.id == 'dup' ? (d.DupAbertas || 0) + ((d.DupAbertas || 0) == 1 ? ' duplicata aberta (activity antiga)' : ' duplicatas abertas (activity antiga)') : "
                "'Última execução vazia nas ' + (r.nSemUlt || 0)"},
            {"type": "formula", "as": "sub", "expr":
                "datum.id == 'sem' ? (d.WOsSem || 0) + ' WOs lançadas' + (isValid(d.ProxSem) ? ' · próxima esperada ' + timeFormat(time(toDate(d.ProxSem)) + 43200000, '%d/%m') : '') : "
                "datum.id == 'dup' ? (r.dupEsc || 0) + ' no escopo' + ((d.DupFora || 0) > 0 ? ' · ' + d.DupFora + ' fora do escopo' : '') : "
                "'a Quasar ainda não traz Dt Último Serviço'"},
            {"type": "formula", "as": "dica", "expr":
                "datum.id == 'sem' ? 'Atendimento semanal (7 d): a WO da semana seguinte à última lançada ainda não existe no eAM.' : "
                "datum.id == 'dup' ? 'WOs abertas da activity antiga: ' + replace(d.DupTags || '', regexp('; ', 'g'), '\\n') : "
                "'Dt Último Serviço está vazia na Quasar enquanto nenhuma WO foi concluída; a data é estimada (Próxima Execução − Intervalo) e será preenchida quando as WOs concluírem.'"},
            {"type": "formula", "as": "n_ativ", "expr": "datum.id == 'sem' ? r.nApoio || 0 : datum.id == 'dup' ? r.nDup || 0 : 0"},
            {"type": "formula", "as": "sel", "expr": "datum.clic && (selecionada === datum.id || (nSel > 0 && nSel == datum.n_ativ))"}]},
        {"name": "nItens", "source": "itens", "transform": [{"type": "aggregate", "ops": ["count"], "as": ["n"]}]},
    ]
    y = "58 + datum.i * 42"
    p = pk("datum.i", "80")
    marcas = [fundo_clicavel()] + titulo_bloco("Para conferir no eAM", "") + [
        retangulo(8, "=%s - 6" % y, "=width - 16", 42, "=datum.sel ? '%s' : 'transparent'" % BLOCO, None, 1, 4, de="itens", interativo=True,
                  nome="item", tip="datum.dica", op=p, hover={"fill": s("datum.clic ? (datum.sel ? '%s' : '%s') : 'transparent'" % (BLOCO, PAGINA))}),
        {"type": "symbol", "interactive": False, "from": {"data": "itens"}, "encode": {"update": {
            "x": v(22), "y": s("%s + 5" % y), "shape": v("triangle-up"), "size": v(110), "fill": v(ATENCAO), "opacity": s(p)}}},
        texto(38, "=%s + 10" % y, "=datum.t", 16, TEXTO, True, de="itens", op=p, limit="width - 54"),
        texto(38, "=%s + 28" % y, "=datum.sub", 14, SEC, de="itens", op=p, limit="width - 54"),
        circulo(24, 86, 9, EM_DIA_TXT, "length(data('itens')) == 0 ? pEntrada : 0"),
        texto(24, 87, "✓", 14, "#FFFFFF", True, "center", "middle", "length(data('itens')) == 0 ? pEntrada : 0"),
        texto(42, 92, "=length(data('itens')) == 0 ? 'Nada a conferir com os dados atuais' : ''", 16, TEXTO, True, op="pEntrada", limit="width - 58"),
    ]
    marcas[3]["encode"]["update"]["cursor"] = s("datum.clic ? 'pointer' : 'help'")
    return spec(desc, sinais, dados, marcas)


# =====================================================================================================================
# 7. Lista + detalhe
# =====================================================================================================================
def spec_lista():
    desc = (
        "Lista das atividades do eAM, ordenada pela próxima execução (Dim_Atividade_eAM[ProximoServico]), com rolagem, e o detalhe da atividade "
        "clicada embaixo: descrição, ativo no eAM, intervalo, HH × técnicos, próxima execução, pesos na rota e as WOs lançadas com número, ciclo, "
        "data agendada, status, tipo e departamento (fora do padrão em âmbar) e HH. O clique na linha é local (não filtra "
        "os outros visuais); o segundo clique fecha o detalhe. Filtrada pelos outros visuais e pela busca nativa (Busca_Atividade[Termo]). "
        "Campos: de Dim_Atividade_eAM Atividade, Rotulo (RotuloCurto), RotuloL (RotuloAtividade), Asset (AssetNumber), Per (PeriodicidadeDias), "
        "HH, Pessoas, Prox (ProximoServico), Pesos (PesosNaRota), Tipo (TipoAtivo), Dir (DiretoriaCodigo), Desc (DescricaoAtividade); de Fato_WO "
        "(isolada, sem relacionamento: o modelo devolve o produto cartesiano atividade × WO e [WOs eAM] = WOsM vale 1 só no par certo): "
        "WO (WorkOrder), WOAtiv (Atividade), WOSched (SchedInicio), WOStatus (Status), WOTipo (TipoWO), WODept (DepartamentoWO), WOCiclo "
        "(Ciclo), WOCicloN (CicloNumero), WOExtra (CicloExtra), WOHH (HHEstimado); medidas WOsM ([WOs eAM]), TipoPad ([Tipo de WO Padrão]), "
        "DeptPad ([Departamento de WO Padrão]). A busca é um segmentador nativo posto sobre o cabeçalho da lista. Entrada ao carregar: "
        "linhas em fade/deslize escalonado (até 12); duracaoEntrada = 0 desliga.")
    sinais = [
        {"name": "duracaoEntrada", "value": 600}, {"name": "passoEntrada", "value": 25}, {"name": "t0", "init": "now()"},
        {"name": "t", "init": "now()", "on": [{"events": {"type": "timer", "throttle": 40}, "update": "t - t0 < duracaoEntrada + 80 ? now() : t"}]},
        {"name": "entrada", "update": "duracaoEntrada > 0 ? t - t0 : 1e9"},
        {"name": "duracaoLinha", "update": "max(1, duracaoEntrada - 12 * passoEntrada)"},
        {"name": "pEntrada", "update": "(1 - pow(1 - clamp(entrada / duracaoEntrada, 0, 1), 3))"},
        sig("topo", value=84), sig("alturaLinha", value=32), sig("visiveis", value=9),
        sig("areaLinhas", "alturaLinha * visiveis"),
        sig("y0d", "topo + areaLinhas"),
        sig("nAtiv", "length(data('ativ'))"),
        sig("rolagemMax", "max(0, nAtiv * alturaLinha - areaLinhas)"),
        sig("rolagem", value=0, on=[
            {"events": "wheel!", "force": True, "update": "clamp(rolagem + event.deltaY, 0, rolagemMax)"},
            {"events": {"signal": "rolagemMax"}, "update": "clamp(rolagem, 0, rolagemMax)"}]),
        sig("selA", value="", on=[{"events": "@linha:click", "update": "selA === datum.Atividade ? '' : datum.Atividade"}]),
        sig("selOk", "length(data('selAtiv')) > 0"),
        sig("a", "selOk ? data('selAtiv')[0] : {}"),
        sig("nWOsSel", "length(data('wosSel'))"),
        sig("tipoPad", "length(data('dataset')) ? data('dataset')[0].TipoPad || 'REPAIR' : 'REPAIR'"),
        sig("deptPad", "length(data('dataset')) ? data('dataset')[0].DeptPad || 'T801-CIVIL' : 'T801-CIVIL'"),
    ]
    dados = [
        {"name": "dataset"},
        {"name": "ativ", "source": "dataset", "transform": [
            {"type": "aggregate", "groupby": ["Atividade", "Rotulo", "RotuloL", "Asset", "Per", "HH", "Pessoas", "Prox", "Pesos", "Tipo", "Dir", "Desc"],
             "ops": ["sum"], "fields": ["WOsM"], "as": ["nWO"]},
            {"type": "formula", "as": "proxMs", "expr": "isValid(datum.Prox) ? time(toDate(datum.Prox)) + 43200000 : 9e15"},
            {"type": "collect", "sort": {"field": ["proxMs", "Atividade"]}},
            {"type": "window", "ops": ["row_number"], "as": ["n"]},
            {"type": "formula", "as": "i", "expr": "datum.n - 1"}]},
        {"name": "selAtiv", "source": "ativ", "transform": [{"type": "filter", "expr": "datum.Atividade === selA"}]},
        {"name": "wosSel", "source": "dataset", "transform": [
            {"type": "filter", "expr": "(datum.WOsM || 0) > 0 && datum.WOAtiv === selA"},
            {"type": "formula", "as": "schedMs", "expr": "isValid(datum.WOSched) ? time(toDate(datum.WOSched)) + 43200000 : 9e15"},
            {"type": "collect", "sort": {"field": ["schedMs", "WO"]}},
            {"type": "window", "ops": ["row_number"], "as": ["n"]},
            {"type": "formula", "as": "i", "expr": "datum.n - 1"}]},
        {"name": "wosVis", "source": "wosSel", "transform": [{"type": "filter", "expr": "datum.i < 5"}]},
    ]
    p = "(1 - pow(1 - clamp((entrada - min(datum.i, 12) * passoEntrada) / duracaoLinha, 0, 1), 3))"
    dy = "(1 - %s) * 8" % p
    ly = "datum.i * alturaLinha - rolagem + %s" % dy
    marcas = [retangulo(0, 0, "=width", "=height", "#FFFFFF")]
    # cabeçalho (a busca nativa fica por cima, à direita)
    marcas.append(texto(16, 30, "Atividades", 20, TITULO, True, op="pEntrada"))
    marcas.append(texto(132, 30, "=nAtiv == 1 ? '1 atividade' : nAtiv + ' atividades'", 16, SEC, op="pEntrada"))
    marcas.append(texto(16, 54, "por próxima execução · clique para o detalhe", 14, SEC, op="pEntrada", limit=340))
    marcas.append(retangulo(0, 62, "=width", 22, PAGINA))
    for rot, x, al in [("Ativo / rota", 16, "left"), ("Código no eAM", 186, "left"), ("Intervalo", 492, "right"), ("HH", 526, "right"),
                       ("Próxima", 596, "right"), ("WOs", 640, "right")]:
        marcas.append(texto(x, 79, rot, 14, SEC, True, al, op="pEntrada"))
    # linhas
    filhos = [
        retangulo(0, "=" + ly, "=width", "=alturaLinha", "=selA === datum.Atividade ? '%s' : '#FFFFFF'" % BLOCO, de="ativ", interativo=True, nome="linha",
                  tip="{'Atividade': datum.Desc, 'Código': datum.Atividade, 'WOs': datum.nWO, 'Clique': selA === datum.Atividade ? 'fecha o detalhe' : 'abre o detalhe e as WOs'}",
                  cursor="pointer", op=p, hover={"fill": s("selA === datum.Atividade ? '%s' : '%s'" % (BLOCO, PAGINA))}),
        retangulo(0, "=%s + alturaLinha - 1" % ly, "=width", 1, BORDA, de="ativ", op=p),
        retangulo(0, "=" + ly, 4, "=alturaLinha", AZUL, de="ativ", op="selA === datum.Atividade ? %s : 0" % p),
        texto(16, "=%s + 21" % ly, "=replace(datum.Rotulo || datum.Atividade, 'Pesos da balança', 'Pesos bal.')", 16, "=selA === datum.Atividade ? '%s' : '%s'" % (AZUL, TEXTO),
              de="ativ", op=p, limit=164),
        texto(186, "=%s + 21" % ly, "=datum.Atividade", 14, SEC, de="ativ", op=p, limit=260),
        texto(492, "=%s + 21" % ly, "=isValid(datum.Per) ? datum.Per + ' d' : '—'", 14, TEXTO, align="right", de="ativ", op=p),
        texto(526, "=%s + 21" % ly, "=" + F("datum.HH || 0"), 14, TEXTO, align="right", de="ativ", op=p),
        texto(596, "=%s + 21" % ly, "=datum.proxMs < 9e15 ? " + "timeFormat(datum.proxMs, '%d/%m/%y')" + " : '—'", 14, TEXTO, align="right", de="ativ", op=p),
        texto(640, "=%s + 21" % ly, "=datum.nWO", 14, "=datum.nWO > 0 ? '%s' : '%s'" % (TEXTO, ATENCAO), align="right", de="ativ", op=p),
    ]
    filhos[3]["encode"]["update"]["fontWeight"] = s("selA === datum.Atividade ? 'bold' : 'normal'")
    filhos[-1]["encode"]["update"]["fontWeight"] = s("datum.nWO > 0 ? 'normal' : 'bold'")
    marcas.append({"type": "group", "encode": {"update": {"x": v(0), "y": s("topo"), "width": s("width"), "height": s("areaLinhas"), "clip": v(True)}},
                   "marks": filhos})
    marcas.append(texto("=width / 2", "=topo + 90", "=nAtiv == 0 ? 'Nenhuma atividade com estes filtros' : ''", 16, TEXTO, True, "center"))
    marcas.append(texto("=width / 2", "=topo + 114", "=nAtiv == 0 ? 'Limpe a busca ou escolha outra periodicidade, diretoria ou mês.' : ''", 14, SEC, align="center"))
    marcas.append(retangulo("=width - 8", "=topo", 4, "=areaLinhas", BORDA, raio=2, op="rolagemMax > 0 ? 1 : 0"))
    marcas.append(retangulo("=width - 8", "=topo + (areaLinhas - max(24, areaLinhas * areaLinhas / max(1, nAtiv * alturaLinha))) * rolagem / max(1, rolagemMax)", 4,
                            "=max(24, areaLinhas * areaLinhas / max(1, nAtiv * alturaLinha))", SEC, raio=2, op="rolagemMax > 0 ? 1 : 0"))
    marcas.append(regua(0, "=width", "=y0d + 0.5", None, BORDA_AZUL))
    # detalhe
    marcas.append(texto("=width / 2", "=y0d + 100", "=selOk ? '' : 'Escolha uma atividade na lista'", 16, TEXTO, True, "center"))
    marcas.append(texto("=width / 2", "=y0d + 124", "=selOk ? '' : 'O detalhe mostra a descrição, o ativo no eAM e as WOs lançadas com número e data.'", 14, SEC, align="center",
                        limit="width - 32"))
    marcas.append(texto(16, "=y0d + 30", "=selOk ? a.RotuloL || a.Atividade : ''", 20, TITULO, True, limit=360))
    marcas.append(texto("=min(16 + length(a.RotuloL || a.Atividade || '') * 11.4 + 12, 388)", "=y0d + 30",
                        "=selOk ? (a.Tipo == 'Rota' ? 'rota de pesos' : a.Tipo == 'Apoio' ? 'atendimento semanal' : a.Tipo == 'Balança' ? 'balança' : '') + ' · ' + (a.Dir || '—') : ''",
                        14, SEC, limit=240))
    marcas.append(texto(16, "=y0d + 52", "=selOk ? a.Desc || '' : ''", 14, SEC, limit=612))
    nome_per = "(a.Per == 7 ? 'semanal' : a.Per == 84 ? 'trimestral' : a.Per == 168 ? 'semestral' : a.Per == 336 ? 'anual' : '')"
    campos = [("Ativo no eAM", 16, 214, "a.Asset || '—'"),
              ("Intervalo", 238, 140, "isValid(a.Per) ? a.Per + ' d · ' + %s : '—'" % nome_per),
              ("HH × técnicos", 384, 94, F("a.HH || 0") + " + ' × ' + (isValid(a.Pessoas) ? a.Pessoas : '—')"),
              ("Próxima execução", 484, 114, "isValid(a.Prox) ? " + data_br("time(toDate(a.Prox)) + 43200000") + " : '—'"),
              ("Pesos", 604, 36, "a.Tipo == 'Rota' && isValid(a.Pesos) ? '' + a.Pesos : ''")]
    for rot, x, w, expr in campos:
        marcas.append(texto(x, "=y0d + 80", "=selOk && (%s) ? '%s' : ''" % ("a.Tipo == 'Rota'" if rot == "Pesos" else "true", rot), 14, SEC))
        marcas.append(texto(x, "=y0d + 100", "=selOk ? " + expr + " : ''", 16, TEXTO, True, limit=w))
    marcas.append(regua(16, "=width - 16", "=y0d + 112", None, BORDA, op="selOk ? 1 : 0"))
    for rot, x, al in [("WO", 16, "left"), ("Ciclo", 104, "left"), ("Agendada", 154, "left"), ("Status", 244, "left"), ("Tipo", 338, "left"),
                       ("Departamento", 476, "left"), ("HH", 640, "right")]:
        marcas.append(texto(x, "=y0d + 132", "=selOk ? '%s' : ''" % rot, 14, SEC, True, al))
    marcas.append(texto(16, "=y0d + 158", "=selOk && nWOsSel == 0 ? 'Nenhuma WO lançada para esta atividade' : ''", 14, ATENCAO, True))
    wy = "y0d + 156 + datum.i * 22"
    marcas += [
        texto(16, "=" + wy, "=datum.WO || '—'", 14, TEXTO, de="wosVis",
              tip="upper(slice(datum.WO || '', 0, 2)) == 'WO' ? 'Código com prefixo WO: aberta manualmente' : 'Código sem prefixo WO: gerada automaticamente pelo sistema'"),
        texto(104, "=" + wy, "=isValid(datum.WOCicloN) ? '' + datum.WOCicloN : (datum.WOCiclo || '—')", 14,
              TEXTO, de="wosVis"),
        texto(154, "=" + wy, "=isValid(datum.WOSched) ? " + data_br("datum.schedMs") + " : '—'", 14, TEXTO, de="wosVis"),
        texto(244, "=" + wy, "=datum.WOStatus || '—'", 14, TEXTO, de="wosVis", limit=88),
        texto(338, "=" + wy, "=datum.WOTipo || '—'", 14, "=datum.WOTipo == tipoPad ? '%s' : '%s'" % (TEXTO, ATENCAO), de="wosVis", limit=132,
              tip="datum.WOTipo != tipoPad ? 'Tipo fora do padrão (' + tipoPad + ')' : ''"),
        texto(476, "=" + wy, "=datum.WODept || '—'", 14, TEXTO, de="wosVis", limit=132),
        texto(640, "=" + wy, "=" + F("datum.WOHH || 0"), 14, TEXTO, align="right", de="wosVis"),
    ]
    marcas[-3]["encode"]["update"]["fontWeight"] = s("datum.WOTipo == tipoPad ? 'normal' : 'bold'")
    marcas.append(texto(16, "=y0d + 156 + 5 * 22 + 4", "=nWOsSel > 5 ? 'e mais ' + (nWOsSel - 5) + (nWOsSel - 5 == 1 ? ' WO' : ' WOs') : ''", 14, SEC))
    return spec(desc, sinais, dados, marcas)


def grava(nome, sp):
    S.grava(nome, sp)


if __name__ == "__main__":
    grava("eam-kpis.json", spec_kpis())
    grava("eam-periodicidade.json", spec_periodicidade())
    grava("eam-diretoria.json", spec_diretoria())
    grava("eam-meses.json", spec_meses())
    grava("eam-config.json", spec_config())
    grava("eam-conferir.json", spec_conferir())
    grava("eam-lista.json", spec_lista())
