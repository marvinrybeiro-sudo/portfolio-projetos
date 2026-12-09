"""Grava deneb/certificados-cartoes.json (3 cartões clicáveis da página Certificados; protótipo prototipos/certificados/ aprovado em 05/12/2026).

Mesma mecânica dos cartões da Visão Operacional (cartoes-situacao.json): clique filtra a página por Situacao_Certificado, segundo clique limpa,
estado selecionado por __selected__ com reserva no sinal. Anatomia do protótipo: título, "N de TOTAL ativos", linha "x de B balanças · y de P pesos" e
o intervalo de datas (a partir de [Data de Referência]). Os totais são a soma das linhas do dataset (balanças e pesos nas 3 faixas), sem medida nova.
Campos: Situacao ([Situacao] de Situacao_Certificado), Balancas ([Balanças na Faixa]), Pesos ([Pesos na Faixa]), Ref ([Data de Referência]).
Uso:  python -I deneb/construir_certificados.py     (depois deneb/gerar_pagina.py)
"""
import json
import pathlib

SAIDA = pathlib.Path(__file__).resolve().parent / "certificados-cartoes.json"

# entrada: p = progresso 0..1 do cartão (escalonado 60 ms)
P = "(1 - pow(1 - clamp((entrada - (datum.pos - 1) * 60) / max(1, duracaoEntrada - 120), 0, 1), 3))"
DESLOCA = f"(1 - {P}) * 8"


def texto(x, y, conteudo, tamanho, fill, negrito=False, align=None, opacidade=None):
    u = {
        "x": {"signal": x}, "y": {"signal": f"{y} + {DESLOCA}"},
        "baseline": {"value": "middle"},
        "text": {"signal": conteudo},
        "font": {"value": "Arial"}, "fontSize": {"value": tamanho},
        "fontWeight": {"value": "bold" if negrito else "normal"},
        "fill": {"signal": fill},
        "opacity": {"signal": opacidade or f"(!algumSel || datum.sel ? 1 : 0.6) * {P}"},
    }
    if align:
        u["align"] = {"value": align}
    return {"type": "text", "from": {"data": "cartoes"}, "interactive": False, "encode": {"update": u}}


def spec():
    estilo = [
        {"Situacao": "Vencido", "pos": 1, "titulo": "Vencidas", "cor": "#D84A52", "corTexto": "#B83740"},
        {"Situacao": "Vence em breve", "pos": 2, "titulo": "Vence em breve", "cor": "#C2820F", "corTexto": "#8A5A00"},
        {"Situacao": "Em dia", "pos": 3, "titulo": "Em dia", "cor": "#239874", "corTexto": "#17694F"},
    ]
    branco = "datum.sel ? '#FFFFFF' : "
    marcas = [
        {"type": "rect", "name": "fundo", "encode": {"update": {
            "x": {"value": 0}, "y": {"value": 0}, "width": {"signal": "width"}, "height": {"signal": "height"}, "fill": {"value": "transparent"}}}},
        {"type": "rect", "name": "cartao", "from": {"data": "cartoes"}, "encode": {
            "update": {
                "x": {"signal": "datum.x0 + 1"}, "y": {"signal": f"1 + {DESLOCA}"},
                "width": {"signal": "larguraCartao - 2"}, "height": {"signal": "height - 2"}, "cornerRadius": {"value": 6},
                "fill": {"signal": "datum.sel ? datum.corTexto : '#FFFFFF'"},
                "stroke": {"signal": "datum.sel ? datum.corTexto : '#E3EBF0'"},
                "strokeWidth": {"signal": "datum.sel ? 2 : 1"},
                "cursor": {"value": "pointer"},
                "tooltip": {"signal": "datum.sel ? 'Clique para remover o filtro' : 'Clique para filtrar a lista: ' + datum.titulo"},
                "opacity": {"signal": P}},
            "hover": {"fill": {"signal": "datum.sel ? datum.corTexto : '#F3F7F9'"}}}},
        # barra de status à esquerda (6 px, cantos do cartão)
        {"type": "rect", "from": {"data": "cartoes"}, "interactive": False, "encode": {"update": {
            "x": {"signal": "datum.x0 + 1"}, "y": {"signal": f"1 + {DESLOCA}"}, "width": {"value": 6}, "height": {"signal": "height - 2"},
            "cornerRadiusTopLeft": {"value": 6}, "cornerRadiusBottomLeft": {"value": 6},
            "fill": {"signal": "datum.sel ? '#FFFFFF' : datum.cor"},
            "opacity": {"signal": f"(!algumSel || datum.sel ? 1 : 0.6) * {P}"}}}},
        texto("datum.x0 + 22", "26", "datum.titulo", 16, branco + "datum.corTexto", True),
        texto("datum.x0 + larguraCartao - 16", "26", "datum.sel ? 'clique para limpar' : 'clique para filtrar'", 14,
              branco + "'#566978'", align="right"),
        texto("datum.x0 + 21", "70", "format(round(datum.qT * " + P + "), ',d')", 40, branco + "(datum.qT > 0 ? '#163247' : '#566978')", True),
        texto("datum.x0 + 21 + width(datum.numTexto)", "76", "datum.rotuloT", 16, branco + "'#566978'"),
        texto("datum.x0 + 22", "103", "datum.linhaB", 14, branco + "'#566978'"),
        texto("datum.x0 + 22", "121", "datum.intervalo", 14, branco + "'#566978'"),
    ]
    # largura do número (40 px, Arial negrito ~ 22 px por dígito): calculada no dado para posicionar o "de N ativos" ao lado
    return {
        "$schema": "https://vega.github.io/schema/vega/v5.json",
        "description": (
            "Três cartões clicáveis da página Certificados (Vencidas, Vence em breve, Em dia), mesma regra da Visão Operacional (próxima calibração da planilha, "
            "janela de 30 dias). Clique filtra a página por Situacao_Certificado; novo clique limpa. Mostra ativos na faixa, balanças e pesos e o intervalo de "
            "datas a partir de [Data de Referência]. Campos: Situacao (Situacao_Certificado), Balancas ([Balanças na Faixa]), Pesos ([Pesos na Faixa]), "
            "Ref ([Data de Referência]). Os totais ('de N') somam as faixas do dataset. Escala: 14 px metadados, 16 px títulos, 40 px números; altura 132. "
            "Entrada: fade/deslize escalonado e números contando (duracaoEntrada; 0 = estado final)."),
        "width": {"signal": "pbiContainerWidth"},
        "height": {"signal": "pbiContainerHeight"},
        "autosize": {"type": "none"},
        "padding": 0,
        "signals": [
            {"name": "duracaoEntrada", "value": 600},
            {"name": "t0", "init": "now()"},
            {"name": "t", "init": "now()", "on": [{"events": {"type": "timer", "throttle": 40}, "update": "t - t0 < duracaoEntrada + 80 ? now() : t"}]},
            {"name": "entrada", "update": "duracaoEntrada > 0 ? t - t0 : 1e9"},
            {"name": "espaco", "value": 12},
            {"name": "larguraCartao", "update": "(width - 2 * espaco) / 3"},
            {"name": "selecionada", "value": "", "on": [
                {"events": "@cartao:click", "update": "datum.sel ? (pbiCrossFilterClear() ? '' : '') : (pbiCrossFilterApply(event, 'datum.Situacao == _{Situacao}_', {limit: 2500}) ? datum.Situacao : datum.Situacao)"},
                {"events": "@fundo:click", "update": "pbiCrossFilterClear() ? '' : ''"}]},
            {"name": "algumSel", "update": "length(data('cartoesSel')) > 0"},
        ],
        "data": [
            {"name": "dataset", "transform": [
                {"type": "formula", "as": "qB0", "expr": "isValid(datum.Balancas) ? datum.Balancas : 0"},
                {"type": "formula", "as": "qP0", "expr": "isValid(datum.Pesos) ? datum.Pesos : 0"},
                {"type": "joinaggregate", "fields": ["qB0", "qP0"], "ops": ["sum", "sum"], "as": ["totB", "totP"]}]},
            {"name": "estilo", "values": estilo},
            {"name": "cartoes", "source": "dataset", "transform": [
                {"type": "lookup", "from": "estilo", "key": "Situacao", "fields": ["Situacao"], "values": ["pos", "titulo", "cor", "corTexto"]},
                {"type": "filter", "expr": "isValid(datum.titulo)"},
                {"type": "formula", "as": "x0", "expr": "(datum.pos - 1) * (larguraCartao + espaco)"},
                {"type": "formula", "as": "ref", "expr": "isValid(datum.Ref) ? time(toDate(datum.Ref)) + 43200000 : null"},
                {"type": "formula", "as": "qT", "expr": "datum.qB0 + datum.qP0"},
                {"type": "formula", "as": "numTexto", "expr": "format(datum.qT, ',d')"},
                {"type": "formula", "as": "rotuloT", "expr": "'  de ' + format(datum.totB + datum.totP, ',d') + ' ativos'"},
                {"type": "formula", "as": "linhaB",
                 "expr": "datum.qB0 + ' de ' + datum.totB + (datum.totB == 1 ? ' balança' : ' balanças') + ' · ' + format(datum.qP0, ',d') + ' de ' + format(datum.totP, ',d') + (datum.totP == 1 ? ' peso' : ' pesos')"},
                {"type": "formula", "as": "intervalo",
                 "expr": ("!isValid(datum.ref) ? '' : datum.Situacao == 'Vencido' ? 'próx. calibração antes de ' + timeFormat(datum.ref, '%d/%m/%Y') : "
                          "datum.Situacao == 'Vence em breve' ? 'de ' + timeFormat(datum.ref, '%d/%m/%Y') + ' a ' + timeFormat(datum.ref + 30 * 86400000, '%d/%m/%Y') : "
                          "'próx. calibração após ' + timeFormat(datum.ref + 30 * 86400000, '%d/%m/%Y')")},
                {"type": "formula", "as": "sel", "expr": "datum.__selected__ == 'on' || selecionada == datum.Situacao"}]},
            {"name": "cartoesSel", "source": "cartoes", "transform": [{"type": "filter", "expr": "datum.sel"}]},
        ],
        "marks": marcas,
    }


def grava_cartoes():
        dados = spec()
        # "de N ativos" ao lado do número: largura do número em Arial negrito 40 px ≈ 22 px por dígito (Vega mede por 'width(texto)' só em
        # runtime de texto de marca; aqui usamos uma estimativa no dado)
        for m in dados["marks"]:
            e = m.get("encode", {}).get("update", {})
            if "datum.x0 + 21 + width(datum.numTexto)" in json.dumps(e):
                e["x"] = {"signal": "datum.x0 + 21 + length(datum.numTexto) * 22.5 + 6"}
        SAIDA.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
        print("gravado", SAIDA)


# ---------------------------------------------------------------------------------------------------------------------------------
# Lista da página Certificados em Deneb (decisão de 05/12/2026): substitui a tabela nativa; idêntica ao protótipo prototipos/certificados/.
# Grava deneb/certificados-lista.json. Campos (apelidos do dataset): Ativo (Hierarquia_Ativos[Unidade]), TipoUnidade, Descricao (UnidadeDescricao),
# Ativos ([Ativos no Escopo dos Certificados]), Ultima ([Última Calibração]), Prazo ([Próxima Calibração], da planilha), ProxWO ([Próxima WO Released]),
# NumWO ([Número da Próxima WO]), Dias ([Dias até a Calibração]), Situacao ([Situação da Unidade]), Numero ([Nº do Último Certificado]),
# Tipo ([Tipo do Último Certificado]), Calibrado ([Data do Último Certificado]), Arquivamento ([Conferência (Texto)]), PDF ([Link do Último Certificado]).
# Sem filtro cruzado (a lista só recebe os filtros da página); sem clique na linha.
# ---------------------------------------------------------------------------------------------------------------------------------
SAIDA_LISTA = pathlib.Path(__file__).resolve().parent / "certificados-lista.json"
PAD, CEL, TOPO_LISTA, CAB, LINHA = 8, 6, 40, 36, 36
LARG_BASE = 1332
# (campo, rótulo, largura (None = o que sobra), alinhamento)
COLUNAS = [
    ("Ativo", "Ativo", 176, "l"), ("Descricao", "Descrição", None, "l"), ("Ativos", "Ativos", 56, "r"),
    ("Ultima", "Últ. calibração", 112, "l"), ("Prazo", "Prazo (planilha)", 124, "l"), ("ProxWO", "Próx. WO", 100, "l"),
    ("Dias", "Dias", 50, "r"), ("Situacao", "Situação", 120, "l"), ("Numero", "Nº certificado", 108, "l"),
    ("Tipo", "Tipo", 100, "l"), ("Calibrado", "Calibrado em", 102, "l"), ("Arquivamento", "Arquivamento", 108, "l"), ("PDF", "PDF", 44, "r"),
]
FIXAS = sum(c[2] for c in COLUNAS if c[2])
BASE_DESC = LARG_BASE - 2 * PAD - FIXAS
ICONE = "M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z M14 3v5h5 M9 14h6 M9 17h4"
FD = "(isValid({v}) ? timeFormat(time(toDate({v})) + 43200000, '%d/%m/%Y') : '—')"
ENTRA = "(1 - pow(1 - clamp((entrada - min(datum.linhaN - 1, 12) * passoEntrada) / duracaoLinha, 0, 1), 3))"
YL = f"(datum.y0 - rolagem) + (1 - {ENTRA}) * 8"
COR_SIT = "datum.Situacao == 'Vencido' ? '#B83740' : datum.Situacao == 'Vence em breve' ? '#8A5A00' : datum.Situacao == 'Em dia' ? '#17694F' : '#566978'"


def _x(i):
    ant = sum(c[2] for c in COLUNAS[:i] if c[2])
    return f"{PAD + ant}" + (" + larguraDesc" if i > 1 else "")


def spec_lista():
    sinais = [
        {"name": "duracaoEntrada", "value": 600}, {"name": "passoEntrada", "value": 25},
        {"name": "t0", "init": "now()"},
        {"name": "t", "init": "now()", "on": [{"events": {"type": "timer", "throttle": 40}, "update": "t - t0 < duracaoEntrada + 80 ? now() : t"}]},
        {"name": "entrada", "update": "duracaoEntrada > 0 ? t - t0 : 1e9"},
        {"name": "duracaoLinha", "update": "max(1, duracaoEntrada - 12 * passoEntrada)"},
        {"name": "topo", "value": TOPO_LISTA + CAB}, {"name": "alturaLinha", "value": LINHA},
        {"name": "larguraDesc", "update": f"max(60, width - {2 * PAD + FIXAS})"},
        {"name": "ordemCampo", "value": "Dias", "on": [{"events": "@cabecalho:click", "update": "datum.k == 'PDF' ? ordemCampo : datum.k"}]},
        {"name": "ordemDir", "value": "ascending", "on": [{"events": "@cabecalho:click",
            "update": "datum.k == 'PDF' ? ordemDir : (ordemCampo == datum.k ? (ordemDir == 'ascending' ? 'descending' : 'ascending') : 'ascending')"}]},
        {"name": "totalLinhas", "update": "length(data('lista'))"},
        {"name": "rolagemMax", "update": "max(0, totalLinhas * alturaLinha - (height - topo) + 2)"},
        {"name": "alturaBarra", "update": "max(24, (height - topo - 8) * (height - topo) / max(1, totalLinhas * alturaLinha + 2))"},
        {"name": "rolagem", "value": 0, "on": [
            {"events": "wheel!", "force": True, "update": "clamp(rolagem + event.deltaY, 0, rolagemMax)"},
            {"events": {"signal": "rolagemMax"}, "update": "clamp(rolagem, 0, rolagemMax)"}]},
    ]
    for i in range(len(COLUNAS)):
        sinais.append({"name": f"x{i}", "update": _x(i)})
        sinais.append({"name": f"w{i}", "update": "larguraDesc" if COLUNAS[i][2] is None else str(COLUNAS[i][2])})

    on = ("ordemCampo == 'Ativos' ? datum.Ativos : ordemCampo == 'Dias' ? datum.Dias : ordemCampo == 'Ultima' ? datum.tUltima : "
          "ordemCampo == 'Prazo' ? datum.tPrazo : ordemCampo == 'ProxWO' ? datum.tProxWO : ordemCampo == 'Calibrado' ? datum.tCalibrado : "
          "ordemCampo == 'Situacao' ? datum.oSit : 0")
    dados = [
        {"name": "dataset"},
        {"name": "lista", "source": "dataset", "transform": [
            {"type": "filter", "expr": "isValid(datum.Ativo)"},
            {"type": "formula", "as": "Ativos", "expr": "isValid(datum.Ativos) ? datum.Ativos : 0"},
            {"type": "formula", "as": "Descricao", "expr": "datum.Descricao || ''"},
            {"type": "formula", "as": "Numero", "expr": "datum.Numero || ''"},
            {"type": "formula", "as": "Tipo", "expr": "datum.Tipo || ''"},
            {"type": "formula", "as": "Arquivamento", "expr": "datum.Arquivamento || ''"},
            {"type": "formula", "as": "pend", "expr": "datum.Arquivamento == 'Pendente'"},
            {"type": "formula", "as": "pdfOk", "expr": "isValid(datum.PDF) && datum.PDF != ''"},
            {"type": "formula", "as": "tUltima", "expr": "isValid(datum.Ultima) ? time(toDate(datum.Ultima)) : null"},
            {"type": "formula", "as": "tPrazo", "expr": "isValid(datum.Prazo) ? time(toDate(datum.Prazo)) : null"},
            {"type": "formula", "as": "tProxWO", "expr": "isValid(datum.ProxWO) ? time(toDate(datum.ProxWO)) : null"},
            {"type": "formula", "as": "tCalibrado", "expr": "isValid(datum.Calibrado) ? time(toDate(datum.Calibrado)) : null"},
            {"type": "formula", "as": "oSit", "expr": "datum.Situacao == 'Vencido' ? 0 : datum.Situacao == 'Vence em breve' ? 1 : datum.Situacao == 'Em dia' ? 2 : 3"},
            # chaves de ordenação: números e textos separados; valor vazio sempre por último
            {"type": "formula", "as": "kN", "expr": f"isValid({on}) ? {on} : (ordemDir == 'ascending' ? 1e15 : -1e15)"},
            {"type": "formula", "as": "kS", "expr": (
                "indexof(['Ativo','Descricao','Numero','Tipo','Arquivamento'], ordemCampo) < 0 ? '' : "
                "(datum[ordemCampo] == '' ? (ordemDir == 'ascending' ? '￿' : '') : lower(datum[ordemCampo]))")},
            {"type": "formula", "as": "kD", "expr": "isValid(datum.Dias) ? datum.Dias : 1e9"},
            {"type": "collect", "sort": {"field": ["kS", "kN", "kD"], "order": [{"signal": "ordemDir"}, {"signal": "ordemDir"}, "ascending"]}},
            {"type": "window", "ops": ["row_number"], "as": ["linhaN"]},
            {"type": "formula", "as": "y0", "expr": "(datum.linhaN - 1) * alturaLinha"},
        ]},
        {"name": "comPdf", "source": "lista", "transform": [{"type": "filter", "expr": "datum.pdfOk"}]},
        {"name": "resumo", "source": "lista", "transform": [
            {"type": "formula", "as": "eB", "expr": "datum.TipoUnidade == 'Balança' ? 1 : 0"},
            {"type": "formula", "as": "eR", "expr": "datum.TipoUnidade == 'Rota de pesos' ? 1 : 0"},
            {"type": "formula", "as": "eP", "expr": "datum.TipoUnidade == 'Rota de pesos' ? datum.Ativos : 0"},
            {"type": "aggregate", "fields": ["eB", "eR", "eP"], "ops": ["sum", "sum", "sum"], "as": ["nB", "nR", "nP"]},
            {"type": "formula", "as": "texto", "expr": "datum.nB + (datum.nB == 1 ? ' balança' : ' balanças') + ' · ' + datum.nR + (datum.nR == 1 ? ' rota' : ' rotas') + ' (' + format(datum.nP, ',d') + (datum.nP == 1 ? ' peso)' : ' pesos)')"}]},
        {"name": "colunas", "values": [{"k": c[0], "rotulo": c[1], "i": i, "dir": c[3] == "r", "x0": _x(i) if False else None} for i, c in enumerate(COLUNAS)],
         "transform": [
             {"type": "formula", "as": "x", "expr": "datum.i == 0 ? %d : datum.i == 1 ? %d : %s" % (
                 PAD, PAD + COLUNAS[0][2], "0")},
         ]},
    ]
    # geometria do cabeçalho: x e largura por coluna, a partir dos mesmos sinais x_i / w_i
    dados[-1]["transform"] = [
        {"type": "formula", "as": "x", "expr": "[" + ",".join(f"x{i}" for i in range(len(COLUNAS))) + "][datum.i]"},
        {"type": "formula", "as": "w", "expr": "[" + ",".join(f"w{i}" for i in range(len(COLUNAS))) + "][datum.i]"},
    ]

    def texto(i, expr, fill="'#163247'", negrito=False, limite=True):
        u = {"x": {"signal": f"x{i} + {CEL}" if COLUNAS[i][3] == "l" else f"x{i} + w{i} - {CEL}"},
             "y": {"signal": f"{YL} + {LINHA / 2}"}, "baseline": {"value": "middle"}, "align": {"value": "left" if COLUNAS[i][3] == "l" else "right"},
             "text": {"signal": expr}, "font": {"value": "Arial"}, "fontSize": {"value": 14},
             "fontWeight": {"value": "bold" if negrito else "normal"}, "fill": {"signal": fill}, "opacity": {"signal": ENTRA}}
        if negrito is None:
            u["fontWeight"] = {"signal": "datum.Situacao == 'Vencido' || datum.Situacao == 'Vence em breve' ? 'bold' : 'normal'"}
        if limite:
            u["limit"] = {"signal": f"w{i} - {2 * CEL}"}
            u["ellipsis"] = {"value": "…"}
        return {"type": "text", "from": {"data": "lista"}, "interactive": False, "encode": {"update": u}}

    dica = {"signal": (
        "{'Ativo': datum.Ativo + (datum.TipoUnidade == 'Rota de pesos' ? ' · ' + datum.Ativos + (datum.Ativos == 1 ? ' peso' : ' pesos') : ''), "
        "'Descrição': datum.Descricao || '—', "
        f"'Calibração (planilha)': 'última em ' + {FD.format(v='datum.Ultima')} + ' · próxima em ' + {FD.format(v='datum.Prazo')} + ' (regra da Visão Operacional)', "
        f"'Próxima WO': isValid(datum.ProxWO) ? {FD.format(v='datum.ProxWO')} + ' · WO ' + datum.NumWO : 'sem WO Released futura', "
        f"'Último certificado': datum.Numero ? datum.Tipo + ' ' + datum.Numero + ' · calibrado em ' + {FD.format(v='datum.Calibrado')} : 'nenhum arquivado', "
        f"'Arquivamento': datum.pend ? 'Pendente: a planilha registra calibração em ' + {FD.format(v='datum.Ultima')} + ', mais nova que o último certificado' : 'Arquivado'}}")}

    def fixo(x, y, texto_, tam, cor_, negrito=False, align="left", sig=False):
        u = {"x": {"signal": x} if isinstance(x, str) else {"value": x}, "y": {"value": y}, "baseline": {"value": "middle"}, "align": {"value": align},
             "font": {"value": "Arial"}, "fontSize": {"value": tam}, "fontWeight": {"value": "bold" if negrito else "normal"}, "fill": {"value": cor_},
             "text": {"signal": texto_} if sig else {"value": texto_}}
        return {"type": "text", "interactive": False, "encode": {"update": u}}

    marcas = [
        {"type": "rect", "name": "fundo", "encode": {"update": {"x": {"value": 0}, "y": {"value": 0}, "width": {"signal": "width"}, "height": {"signal": "height"}, "fill": {"value": "#FFFFFF"}}}},
        fixo(12, TOPO_LISTA / 2, "totalLinhas + (totalLinhas == 1 ? ' item' : ' itens')", 16, "#163247", True, sig=True),
        {"type": "text", "from": {"data": "resumo"}, "interactive": False, "encode": {"update": {
            "x": {"signal": "12 + length('' + totalLinhas) * 8.9 + 50 + 14"}, "y": {"value": TOPO_LISTA / 2}, "baseline": {"value": "middle"},
            "font": {"value": "Arial"}, "fontSize": {"value": 14}, "fill": {"value": "#566978"}, "text": {"signal": "datum.texto"}}}},
        fixo("width - 12", TOPO_LISTA / 2, "Pesos de uma rota são calibrados juntos · clique no cabeçalho para ordenar", 14, "#566978", align="right"),
        {"type": "rule", "interactive": False, "encode": {"update": {"x": {"value": 0}, "x2": {"signal": "width"}, "y": {"value": TOPO_LISTA - 0.5}, "stroke": {"value": "#E3EBF0"}}}},
        {"type": "rect", "interactive": False, "encode": {"update": {"x": {"value": 0}, "y": {"value": TOPO_LISTA}, "width": {"signal": "width"}, "height": {"value": CAB}, "fill": {"value": "#E6EFF8"}}}},
        {"type": "rect", "name": "cabecalho", "from": {"data": "colunas"}, "encode": {
            "update": {"x": {"signal": "datum.x - 2"}, "y": {"value": TOPO_LISTA}, "width": {"signal": "datum.w + 4"}, "height": {"value": CAB},
                       "fill": {"value": "transparent"}, "cursor": {"signal": "datum.k == 'PDF' ? 'default' : 'pointer'"}},
            "hover": {"fill": {"signal": "datum.k == 'PDF' ? 'transparent' : '#D6E4F2'"}}}},
        {"type": "text", "from": {"data": "colunas"}, "interactive": False, "encode": {"update": {
            "x": {"signal": f"datum.dir ? datum.x + datum.w - {CEL} : datum.x + {CEL}"}, "y": {"value": TOPO_LISTA + CAB / 2},
            "baseline": {"value": "middle"}, "align": {"signal": "datum.dir ? 'right' : 'left'"}, "font": {"value": "Arial"}, "fontSize": {"value": 14}, "fontWeight": {"value": "bold"},
            "fill": {"value": "#123E60"},
            "text": {"signal": "datum.rotulo + (ordemCampo == datum.k ? (ordemDir == 'ascending' ? ' ▲' : ' ▼') : '')"}}}},
        {"type": "group", "encode": {"update": {
            "x": {"value": 0}, "y": {"signal": "topo"}, "width": {"signal": "width"}, "height": {"signal": "height - topo"}, "clip": {"value": True}}},
         "marks": [
            {"type": "rect", "name": "linha", "from": {"data": "lista"}, "encode": {
                "update": {"x": {"value": 0}, "width": {"signal": "width"}, "y": {"signal": YL}, "height": {"signal": "alturaLinha"}, "fill": {"value": "#FFFFFF"},
                           "tooltip": dica, "opacity": {"signal": ENTRA}},
                "hover": {"fill": {"value": "#F3F8FC"}}}},
            {"type": "rule", "from": {"data": "lista"}, "interactive": False, "encode": {"update": {
                "x": {"value": 0}, "x2": {"signal": "width"}, "y": {"signal": f"{YL} + alturaLinha - 0.5"}, "stroke": {"value": "#E3EBF0"}, "opacity": {"signal": ENTRA}}}},
            {"type": "rect", "from": {"data": "lista"}, "interactive": False, "encode": {"update": {
                "x": {"signal": "x7"}, "width": {"signal": "w7"}, "y": {"signal": YL}, "height": {"signal": "alturaLinha - 1"},
                "fill": {"signal": "datum.Situacao == 'Vencido' ? '#FBEAEB' : datum.Situacao == 'Vence em breve' ? '#FDF3DC' : datum.Situacao == 'Em dia' ? '#E4F4EE' : '#EEF2F5'"},
                "opacity": {"signal": ENTRA}}}},
            texto(0, "datum.Ativo", negrito=True),
            texto(1, "datum.Descricao", "'#566978'"),
            texto(2, "datum.Ativos", limite=False),
            texto(3, FD.format(v="datum.Ultima"), limite=False),
            texto(4, FD.format(v="datum.Prazo"), limite=False),
            texto(5, f"isValid(datum.ProxWO) ? {FD.format(v='datum.ProxWO')} : 'sem WO'", "isValid(datum.ProxWO) ? '#163247' : '#566978'", limite=False),
            texto(6, "isValid(datum.Dias) ? (datum.Dias < 0 ? '−' + format(-datum.Dias, ',d') : format(datum.Dias, ',d')) : '—'",
                  "datum.Situacao == 'Vencido' ? '#B83740' : datum.Situacao == 'Vence em breve' ? '#8A5A00' : '#163247'", negrito=None, limite=False),
            texto(7, "datum.Situacao || '—'", COR_SIT, negrito=True),
            texto(8, "datum.Numero || '—'"),
            texto(9, "datum.Tipo || '—'"),
            texto(10, FD.format(v="datum.Calibrado"), "datum.pend ? '#566978' : '#163247'", limite=False),
            {"type": "rect", "from": {"data": "lista"}, "interactive": False, "encode": {"update": {
                "x": {"signal": f"x11 + {CEL}"}, "y": {"signal": f"{YL} + 5"}, "width": {"signal": f"w11 - {2 * CEL}"}, "height": {"value": LINHA - 10}, "cornerRadius": {"value": 4},
                "fill": {"signal": "datum.pend ? '#E6EFF8' : 'transparent'"}, "stroke": {"signal": "datum.pend ? '#C5D8EA' : 'transparent'"}, "opacity": {"signal": ENTRA}}}},
            {"type": "text", "from": {"data": "lista"}, "interactive": False, "encode": {"update": {
                "x": {"signal": f"x11 + {CEL} + 8"}, "y": {"signal": f"{YL} + {LINHA / 2}"}, "baseline": {"value": "middle"}, "font": {"value": "Arial"}, "fontSize": {"value": 14},
                "fontWeight": {"signal": "datum.pend ? 'bold' : 'normal'"}, "fill": {"signal": "datum.pend ? '#0057A5' : '#566978'"},
                "text": {"signal": "datum.pend ? 'Pendente' : (datum.Arquivamento || '—')"}, "opacity": {"signal": ENTRA}}}},
            {"type": "path", "from": {"data": "comPdf"}, "interactive": False, "encode": {"update": {
                "path": {"value": ICONE}, "x": {"signal": f"x12 + w12 - {CEL} - 22"}, "y": {"signal": f"{YL} + 7"}, "scaleX": {"value": 22 / 24}, "scaleY": {"value": 22 / 24},
                "fill": {"value": None}, "stroke": {"value": "#0057A5"}, "strokeWidth": {"value": 2}, "strokeCap": {"value": "round"}, "strokeJoin": {"value": "round"},
                "opacity": {"signal": ENTRA}}}},
            {"type": "rect", "name": "pdf", "from": {"data": "comPdf"}, "encode": {
                "update": {"x": {"signal": f"x12 + w12 - {CEL} - 27"}, "y": {"signal": f"{YL} + 3"}, "width": {"value": 32}, "height": {"value": LINHA - 6}, "cornerRadius": {"value": 4},
                           "fill": {"value": "transparent"}, "cursor": {"value": "pointer"}, "href": {"field": "PDF"},
                           "tooltip": {"signal": "'Abrir o PDF de ' + datum.Ativo + ' (nova aba)'"}, "opacity": {"signal": ENTRA}},
                "hover": {"fill": {"value": "#E6EFF8"}}}},
         ]},
        fixo("width / 2", "topo + 60", "totalLinhas == 0 ? 'Nenhum certificado com estes filtros' : ''", 20, "#163247", True, "center", sig=True),
        fixo("width / 2", "topo + 90", "totalLinhas == 0 ? 'Limpe os filtros ou escolha outra situação.' : ''", 16, "#566978", False, "center", sig=True),
        {"type": "rect", "interactive": False, "encode": {"update": {
            "x": {"signal": "width - 6"}, "width": {"value": 4}, "cornerRadius": {"value": 2},
            "y": {"signal": "topo + 4 + (rolagemMax > 0 ? rolagem / rolagemMax * (height - topo - 8 - alturaBarra) : 0)"},
            "height": {"signal": "rolagemMax > 0 ? alturaBarra : 0"}, "fill": {"value": "#C5D8EA"}}}},
    ]
    # fixo() com y em texto (sinal) precisa de "signal": ajusta
    for m in marcas:
        up = m.get("encode", {}).get("update", {})
        if isinstance(up.get("y"), dict) and isinstance(up["y"].get("value"), str):
            up["y"] = {"signal": up["y"]["value"]}
    return {
        "$schema": "https://vega.github.io/schema/vega/v5.json",
        "description": (
            "Lista de certificados por balança ou rota de pesos, idêntica ao protótipo prototipos/certificados/ (05/12/2026): cartão branco com resumo, cabeçalho "
            "clicável que ordena, linhas de 36 px, selo de Situação pelo prazo da planilha (Vencido, Vence em breve, Em dia), Prazo (planilha) e Próx. WO "
            "(Released futura; vazio = sem WO), selo Pendente de arquivar, ícone do PDF que abre o link em nova aba, rolagem e entrada animada "
            "(duracaoEntrada; 0 = estado final). Campos: Ativo, TipoUnidade, Descricao, Ativos, Ultima, Prazo, ProxWO, NumWO, Dias, Situacao, Numero, Tipo, "
            "Calibrado, Arquivamento, PDF. Sem filtro cruzado: só recebe os filtros da página (cartões de situação, Diretoria/Área, busca, conferência)."),
        "width": {"signal": "pbiContainerWidth"}, "height": {"signal": "pbiContainerHeight"},
        "autosize": {"type": "none"}, "padding": 0, "background": "#FFFFFF",
        "signals": sinais, "data": dados, "marks": marcas,
    }


if __name__ == "__main__":
    grava_cartoes()
    SAIDA_LISTA.write_text(json.dumps(spec_lista(), ensure_ascii=False, indent=1), encoding="utf-8")
    print("gravado", SAIDA_LISTA)
