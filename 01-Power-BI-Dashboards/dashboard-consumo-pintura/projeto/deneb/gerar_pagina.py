"""Gera a página única "Visão geral" do Dashboard Consumo Pintura (PBIP) a partir das specs Vega de deneb/*.json.

Uso (com o Power BI Desktop FECHADO, depois de fazer backup em _backup/):  python -I deneb/gerar_pagina.py
Regrava a pasta da página `overview` inteira (page.json + um visual.json por visual) com nomes FIXOS: rodar de novo sobrescreve.
As specs em deneb/*.json são a fonte da verdade; edição feita no editor do Deneb dentro do Desktop precisa ser copiada de volta.
Base: referencia-gerador/gerar_pagina.py (adaptado: uma página, medidas em f_os_fechamento, protótipo prototipos/visao-geral/).
Versão de 30/10/2026 (segmentadores): Período (Entre, d_calendario[Data]), Área (d_area[Area]) e Tag (f_os_fechamento[Tag], com pesquisa)
nativos; tabela NATIVA com todos os fechamentos no lugar da tabela Deneb dos 10 maiores; barras com eixo p_area[Area] e sem clique.
Revisão de 03/11/2026 (pendência #15, rótulos do modelo): segmentador de Área em d_area[AreaRotulo]; tabela com WO = f_os_fechamento[WOExibicao]
e Área = d_area[AreaRotulo]; barras com eixo p_area[AreaRotulo] (apelido "Area" na spec). As specs não convertem mais a caixa (o DAX já devolve o rótulo).
Confere os campos usados contra o TMDL antes de gravar (sai com erro se faltar algum).
"""
import json
import pathlib
import shutil
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DENEB = RAIZ / "deneb"
RELATORIO = RAIZ / "db_local" / "BI arquivos" / "Dashboard Consumo Pintura.Report"
DEFINICAO = RELATORIO / "definition"
RECURSOS = RELATORIO / "StaticResources" / "RegisteredResources"

DENEB_GUID = "deneb7E15AEF80B9E4D4F8E12924291ECE89A"
PAGINA = "overview"                       # nome fixo da página existente (não mudar)
TITULO_PAGINA = "Visão geral"
LOGO, PINTOR = "EmpresaXLogo.png", "PintorAnimado.svg"
SCHEMA_VISUAL = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.10.0/schema.json"
SCHEMA_PAGINA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"
FONTE_LOGO = RAIZ / "templates" / "assets" / "empresax-assinatura-cor-456.png"

# tokens de templates/design-system.md
AZUL, BORDA, FUNDO, TEXTO, SECUNDARIO = "#0057A5", "#E3EBF0", "#F3F7F9", "#163247", "#566978"
DESCRITOR, TRACO = "#135B93", "#C5D8EA"
RAIO_BOTAO, RAIO_CARTAO = 4, 6
MODELO = "f_os_fechamento"                # tabela que guarda as medidas (pasta de exibição "03 Visao Geral")

# Animação de entrada (ms) por visual Deneb; 0 = estado final, sem animação. Zerar e regerar se o timer do Vega não rodar no Deneb/serviço.
ANIMAR = True
DURACAO = {"frase-resumo": 600, "cartoes-kpi": 600, "colunas-mes": 700, "barras-area": 700, "rodape": 600}
SPECS = tuple(DURACAO)

# ---------------------------------------------------------------- geometria (página 1600 x 900, protótipo prototipos/visao-geral/)
# Grade do protótipo aprovado (30/10/2026, segmentadores + tabela completa): linhas 80 · 26 · 120 · 232 · 318 · 36, espaço 8.
LARGURA, ALTURA, MARGEM, ESPACO = 1600, 900, 24, 12
X0, X1 = MARGEM, LARGURA - MARGEM          # 24 .. 1576
POS_LOGO = (X0, 24, 114, 77)               # assinatura 114 x 77 (>= 113 px)
POS_TRACO = (X0 + 124, 30, 1, 66)
POS_DESCRITOR = (X0 + 135, 24, 190, 77)    # "Dashboard / Consumo Pintura" 20 px, 2 linhas
POS_PINTOR = (384, 24, 77, 77)             # 326 (fim do descritor) + 10 + 48, como no protótipo
# filtros à direita, base alinhada com a da assinatura (y = 101); da direita para a esquerda: Limpar, Tag, Área, Período
POS_LIMPAR = (1446, 61, 130, 40)
POS_SEG_TAG = (1154, 31, 280, 70)
POS_SEG_AREA = (932, 31, 210, 70)
POS_SEG_PERIODO = (650, 31, 270, 70)
POS_FRASE = (X0, 112, 1552, 26)
POS_KPIS = (X0, 146, 1552, 120)
POS_COLUNAS = (X0, 274, 1000, 232)         # gráfico mensal de 186 px + título
POS_BARRAS = (1036, 274, 540, 232)
POS_TABELA = (X0, 514, 1552, 318)          # tabela nativa com todos os fechamentos (~11 linhas visíveis)
POS_RODAPE = (X0, 838, 1552, 40)

# ids fixos (20 hex): nunca mudar depois de publicado (os novos entram no fim da lista)
ID = {n: f"c0a1b2c3d4e5f6a7{i:04d}" for i, n in enumerate(
    ["logo", "traco", "descritor", "pintor", "seg-area", "limpar", "frase", "kpis", "colunas", "barras", "tabela", "rodape",
     "seg-periodo", "seg-tag"], 1)}

# Tabela nativa: colunas na ordem do protótipo (rótulo, largura em px). Os rótulos seguem o formato das medidas do modelo
# ("R$" já aparece em cada célula de Executado e Custo): sem repetir a unidade no cabeçalho. Quando o especialista-dados criar
# medidas de exibição sem "R$" no formato, trocar para "Executado (R$)" e "R$/m²" (protótipo).
COLUNAS_TABELA = [
    ("coluna", "f_os_fechamento", "OS", "OS", 64),
    ("coluna", "f_os_fechamento", "WOExibicao", "WO", 116),      # WO sem apóstrofo inicial e vazio no lugar de "-"/"—"
    ("coluna", "d_calendario", "MesRotulo", "Mês", 84),
    ("coluna", "d_area", "AreaRotulo", "Área", 176),             # rótulo de exibição (Title Case com siglas)
    ("coluna", "f_os_fechamento", "Tag", "Tag", 216),
    ("coluna", "f_os_fechamento", "Descricao", "Descrição do orçamento", 490),
    ("medida", None, "Valor Executado Informado", "Executado", 150),
    ("medida", None, "Metragem Informada", "m²", 80),
    ("medida", None, "Executado por m2 Informado", "Custo por m²", 120),
]


# ---------------------------------------------------------------- helpers PBIR
def lit(valor):
    if isinstance(valor, bool):
        texto = "true" if valor else "false"
    elif isinstance(valor, (int, float)):
        texto = f"{valor}D"
    else:
        texto = "'" + str(valor).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": texto}}}


def cor(hexa):
    return {"solid": {"color": lit(hexa)}}


def coluna(tabela, campo, nome=None):
    proj = {"field": {"Column": {"Expression": {"SourceRef": {"Entity": tabela}}, "Property": campo}},
            "queryRef": f"{tabela}.{campo}", "nativeQueryRef": nome or campo}
    if nome:
        proj["displayName"] = nome
    return proj


def medida(campo, nome=None):
    proj = {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": MODELO}}, "Property": campo}},
            "queryRef": f"{MODELO}.{campo}", "nativeQueryRef": nome or campo}
    if nome:
        proj["displayName"] = nome
    return proj


def conteiner(borda=True, fundo=True):
    return {
        "title": [{"properties": {"show": lit(False)}}],
        "background": [{"properties": {"show": lit(fundo), "color": cor("#FFFFFF"), "transparency": lit(0)}}],
        "border": [{"properties": {"show": lit(borda), "color": cor(BORDA), "radius": lit(RAIO_CARTAO)}}],
        "dropShadow": [{"properties": {"show": lit(False)}}],
        "padding": [{"properties": {k: lit(0) for k in ("top", "bottom", "left", "right")}}],
    }


def visual(nome, pos, z, conteudo, objetos_conteiner=None, alt=None):
    x, y, w, h = pos
    v = {"$schema": SCHEMA_VISUAL, "name": nome,
         "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z}, "visual": conteudo}
    if objetos_conteiner:
        v["visual"]["visualContainerObjects"] = objetos_conteiner
    if alt:
        v["visual"].setdefault("visualContainerObjects", {})["general"] = [{"properties": {"altText": lit(alt)}}]
    return v


def deneb(spec, projecoes, interativo=False):
    dados = json.loads((DENEB / f"{spec}.json").read_text(encoding="utf-8"))
    for s in dados.get("signals", []):
        if s["name"] == "duracaoEntrada":
            s["value"] = DURACAO[spec] if ANIMAR else 0
    return {
        "visualType": DENEB_GUID,
        "query": {"queryState": {"dataset": {"projections": projecoes}}},
        "objects": {"vega": [{"properties": {
            "provider": lit("vega"),
            "jsonSpec": lit(json.dumps(dados, ensure_ascii=False, indent=2)),
            "jsonConfig": lit(json.dumps({"autosize": {"type": "none"}}, indent=2)),
            "renderMode": lit("svg"),
            "enableTooltips": lit(True),
            "enableContextMenu": lit(True),
            "enableSelection": lit(interativo),
            "selectionMode": lit("advanced"),
            "enableHighlight": lit(False),
            "version": lit("6.4.0"),     # versão do Vega que o Deneb grava ao salvar; manter evita aviso
        }}]},
        "drillFilterOtherVisuals": True,
    }


def segmentador(projecao, modo="Dropdown", busca=False):
    """Segmentador nativo SEM seleção salva (nada de filtro gravado no PBIR). Cabeçalho 14 px (10,5 pt) em text-secondary;
    itens 16 px (12 pt) em text-primary (design system). modo: 'Dropdown' (lista suspensa) ou 'Between' (Entre, para datas).
    busca=True liga a caixa de pesquisa (general.selfFilterEnabled)."""
    objetos = {
        "data": [{"properties": {"mode": lit(modo)}}],
        "header": [{"properties": {"show": lit(True), "fontColor": cor(SECUNDARIO), "fontFamily": lit("Arial"), "textSize": lit(10.5)}}],
        "items": [{"properties": {"fontColor": cor(TEXTO), "fontFamily": lit("Arial"), "textSize": lit(12)}}],
    }
    if modo == "Between":
        # caixas de data (de/até) no tamanho do conteúdo; o controle deslizante sai (a faixa de datas já está nas caixas)
        objetos["date"] = [{"properties": {"fontColor": cor(TEXTO), "fontFamily": lit("Arial"), "textSize": lit(12)}}]
        objetos["slider"] = [{"properties": {"show": lit(False)}}]
    if busca:
        objetos["general"] = [{"properties": {"selfFilterEnabled": lit(True)}}]
    return {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [dict(projecao, active=True)]}}},
        "objects": objetos,
        "drillFilterOtherVisuals": True,
    }


def ref_campo(tipo, tabela, campo):
    chave = "Column" if tipo == "coluna" else "Measure"
    return {chave: {"Expression": {"SourceRef": {"Entity": tabela or MODELO}}, "Property": campo}}


def texto_medida(nome_medida):
    """Texto dinâmico (título/subtítulo do contêiner) vindo de uma medida."""
    return {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": MODELO}}, "Property": nome_medida}}}


def tabela_nativa():
    """Tabela nativa (tableEx) com todos os fechamentos: uma linha por OS + mês, ordenada por executado (decrescente),
    SEM linha de total e SEM coluna de status financeiro (protótipo aprovado). Texto 14 px (10,5 pt); cabeçalho em text-secondary
    com traço brand-divider (o cabeçalho da tabela nativa fica fixo na rolagem); linhas separadas por border-subtle; sem listras.
    Título = [Titulo Tabela]; subtítulo = [Subtitulo Tabela] (contagem)."""
    projecoes, larguras, formatos = [], [], []
    for tipo, tabela, campo, rotulo, largura in COLUNAS_TABELA:
        proj = coluna(tabela, campo, rotulo) if tipo == "coluna" else medida(campo, rotulo)
        projecoes.append(proj)
        larguras.append({"properties": {"value": lit(largura)}, "selector": {"metadata": proj["queryRef"]}})
        if campo == "Metragem Informada":   # m² inteiro na tabela (a medida tem 2 casas no modelo)
            formatos.append({"properties": {"labelPrecision": {"expr": {"Literal": {"Value": "0L"}}}},
                             "selector": {"metadata": proj["queryRef"]}})
    fonte = {"fontFamily": lit("Arial"), "fontSize": lit(10.5)}
    return {
        "visualType": "tableEx",
        "query": {
            "queryState": {"Values": {"projections": projecoes}},
            "sortDefinition": {"sort": [{"field": ref_campo("medida", None, "Valor Executado Informado"), "direction": "Descending"}],
                               "isDefaultSort": True},
        },
        "objects": {
            "grid": [{"properties": {
                "gridVertical": lit(False), "gridHorizontal": lit(True), "gridHorizontalColor": cor(BORDA), "gridHorizontalWeight": lit(1),
                "outlineColor": cor(TRACO), "outlineWeight": lit(1), "rowPadding": lit(2), "textSize": lit(10.5)}}],
            "columnHeaders": [{"properties": dict(fonte, fontColor=cor(SECUNDARIO), backColor=cor("#FFFFFF"), bold=lit(False),
                                                  wordWrap=lit(False), outline=lit("BottomOnly"))}],
            "values": [{"properties": dict(fonte, fontColorPrimary=cor(TEXTO), backColorPrimary=cor("#FFFFFF"),
                                           fontColorSecondary=cor(TEXTO), backColorSecondary=cor("#FFFFFF"), wordWrap=lit(False))}],
            "total": [{"properties": {"totals": lit(False)}}],
            "columnWidth": larguras,
            "columnFormatting": formatos,
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit(True), "text": texto_medida("Titulo Tabela"), "fontColor": cor(TEXTO),
                                      "fontFamily": lit("Arial"), "fontSize": lit(15), "bold": lit(True), "alignment": lit("left")}}],
            "subTitle": [{"properties": {"show": lit(True), "text": texto_medida("Subtitulo Tabela"), "fontColor": cor(SECUNDARIO),
                                         "fontFamily": lit("Arial"), "fontSize": lit(10.5), "alignment": lit("left")}}],
            "background": [{"properties": {"show": lit(True), "color": cor("#FFFFFF"), "transparency": lit(0)}}],
            "border": [{"properties": {"show": lit(True), "color": cor(BORDA), "radius": lit(RAIO_CARTAO)}}],
            "dropShadow": [{"properties": {"show": lit(False)}}],
            "padding": [{"properties": {"top": lit(8), "bottom": lit(6), "left": lit(16), "right": lit(16)}}],
        },
        "drillFilterOtherVisuals": True,
    }


def descritor():
    """"Dashboard / Consumo Pintura": #135B93, negrito, 15 pt (= 20 px), 2 linhas, ao lado da assinatura (design system)."""
    return {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": linha, "textStyle": {"fontFamily": "Arial", "fontSize": "15pt", "fontWeight": "bold", "color": cor(DESCRITOR)}}]}
            for linha in ("Dashboard", "Consumo Pintura")]}}]},
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit(False)}}],
            "background": [{"properties": {"show": lit(False)}}],
            "border": [{"properties": {"show": lit(False)}}],
            "dropShadow": [{"properties": {"show": lit(False)}}],
            "padding": [{"properties": {"top": lit(12), "left": lit(0), "bottom": lit(0), "right": lit(0)}}],
        },
        "drillFilterOtherVisuals": True,
    }


def traco():
    return {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": " "}]}]}}]},
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit(False)}}],
            "background": [{"properties": {"show": lit(True), "color": cor(TRACO), "transparency": lit(0)}}],
            "border": [{"properties": {"show": lit(False)}}],
            "dropShadow": [{"properties": {"show": lit(False)}}],
            "padding": [{"properties": {k: lit(0) for k in ("top", "bottom", "left", "right")}}],
        },
        "drillFilterOtherVisuals": True,
    }


def imagem(arquivo):
    """Imagem nativa de um recurso registrado (a assinatura PNG e o pintor SVG). Sem preenchimento interno, ajustada à caixa."""
    return {
        "visualType": "image",
        "objects": {"general": [{"properties": {"imageUrl": {"expr": {"ResourcePackageItem": {
            "PackageName": "RegisteredResources", "PackageType": 1, "ItemName": arquivo}}}}}],
            "imageScaling": [{"properties": {"imageScalingType": lit("Fit")}}]},
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit(False)}}],
            "background": [{"properties": {"show": lit(False)}}],
            "border": [{"properties": {"show": lit(False)}}],
            "padding": [{"properties": {k: lit(0) for k in ("top", "bottom", "left", "right")}}],
        },
        "drillFilterOtherVisuals": True,
    }


def indicador_estado_inicial():
    """Indicador "Estado inicial" gravado no Desktop (página limpa), ou None."""
    for f in sorted((DEFINICAO / "bookmarks").glob("*.bookmark.json")):
        dados = json.loads(f.read_text(encoding="utf-8"))
        if dados.get("displayName", "").strip().lower() == "estado inicial":
            return f, dados
    return None


def acao_limpar():
    # Com o indicador, o botão desfaz segmentadores E o clique na coluna do mês; sem ele, só os segmentadores (Período, Área, Tag).
    achado = indicador_estado_inicial()
    if achado:
        return {"show": lit(True), "type": lit("Bookmark"), "bookmark": lit(achado[1]["name"])}
    return {"show": lit(True), "type": lit("ClearAllSlicers")}


def estados(**por_estado):
    return [{"properties": props, "selector": {"id": estado}} for estado, props in por_estado.items()]


def botao_limpar():
    fonte = {"text": lit("Limpar filtros"), "fontColor": cor(AZUL), "fontFamily": lit("Arial"), "fontSize": lit(12), "bold": lit(False)}
    return {
        "visualType": "actionButton",
        "objects": {
            "icon": [{"properties": {"show": lit(False)}}] + estados(default={"shapeType": lit("blank")}),
            "text": [{"properties": {"show": lit(True)}}] + estados(default=fonte, hover=dict(fonte, fontColor=cor("#FFFFFF"))),
            "fill": [{"properties": {"show": lit(True)}}] + estados(
                default={"fillColor": cor("#FFFFFF"), "transparency": lit(0)},
                hover={"fillColor": cor(AZUL), "transparency": lit(0)}),
            "outline": [{"properties": {"show": lit(True)}}] + estados(
                default={"lineColor": cor(AZUL), "weight": lit(1)}, hover={"lineColor": cor(AZUL), "weight": lit(1)}),
            "shape": [{"properties": {"tileShape": lit("rectangleRoundedByPixel"),
                                      "roundEdge": {"expr": {"Literal": {"Value": f"{RAIO_BOTAO}L"}}}}}],
        },
        "visualContainerObjects": {
            "visualLink": [{"properties": acao_limpar()}],
            "title": [{"properties": {"show": lit(False)}}],
        },
        "drillFilterOtherVisuals": True,
    }


# ---------------------------------------------------------------- composição da página
def visuais():
    L = []
    z = iter(range(100))           # z e ordem de tabulação seguem a leitura: topo (esquerda -> direita), frase, cartões, gráficos, tabela, rodapé
    L.append(visual(ID["logo"], POS_LOGO, next(z), imagem(LOGO), alt="Assinatura EMPRESAX"))
    L.append(visual(ID["traco"], POS_TRACO, next(z), traco()))
    L.append(visual(ID["descritor"], POS_DESCRITOR, next(z), descritor()))
    L.append(visual(ID["pintor"], POS_PINTOR, next(z), imagem(PINTOR),
                    alt="Pintor animado (decorativo): pinta uma parede uma vez ao abrir a página"))
    L.append(visual(ID["seg-periodo"], POS_SEG_PERIODO, next(z),
                    segmentador(coluna("d_calendario", "Data", "Período"), modo="Between"),
                    alt="Filtro de período (de/até): filtra toda a página, inclusive as colunas mensais; o mês de referência é o último "
                        "mês com fechamento no período"))
    L.append(visual(ID["seg-area"], POS_SEG_AREA, next(z), segmentador(coluna("d_area", "AreaRotulo", "Área")),
                    alt="Filtro de área: filtra cartões 2 a 4, frase, colunas mensais e tabela; nas barras por área destaca a área escolhida"))
    L.append(visual(ID["seg-tag"], POS_SEG_TAG, next(z), segmentador(coluna(MODELO, "Tag", "Tag"), busca=True),
                    alt="Filtro de tag com pesquisa: filtra cartões 2 a 4, frase, colunas mensais, barras por área e tabela"))
    L.append(visual(ID["limpar"], POS_LIMPAR, next(z), botao_limpar(), alt="Limpar filtros"))
    L.append(visual(ID["frase"], POS_FRASE, next(z), deneb("frase-resumo", [medida("Frase Resumo", "Frase")]),
                    alt="Frase-resumo do mês de referência: consumo e área que mais concentra, ou valor do recorte de área e tag"))
    kpi = [medida("Tag KPI Consumo vs Media", "TagKPI1"), medida("Tag Area Selecionada", "TagArea")]
    for n in (1, 2, 3, 4):
        kpi += [medida(f"KPI{n} Valor", f"Val{n}"), medida(f"KPI{n} Linha 1", f"Ref{n}"), medida(f"KPI{n} Linha 2", f"Var{n}")]
    L.append(visual(ID["kpis"], POS_KPIS, next(z), deneb("cartoes-kpi", kpi), conteiner(borda=False, fundo=False),
                    alt="Quatro indicadores do mês de referência: consumo vs média do contrato (todas as áreas e tags), valor executado, "
                        "m² executados e custo por m², cada um com o mês anterior e a variação"))
    L.append(visual(ID["colunas"], POS_COLUNAS, next(z), deneb("colunas-mes", [
        coluna("d_calendario", "MesRotulo", "Rot"), coluna("d_calendario", "AnoMes", "AnoMes"),
        medida("Executado Todas Areas", "Tot"), medida("Valor Executado Informado", "Parte"),
        medida("Media Mensal Contrato", "Media"), medida("Pct da Media Mes", "Pct"), medida("Texto Pct da Media", "PctTxt"),
        medida("Flag Ultimo Mes", "Flag"), medida("Fechamentos de OS", "Fech"), medida("Metragem Informada", "M2"),
        medida("Executado por m2 Informado", "Custo"), medida("Titulo Grafico Mes", "Sub"),
    ], interativo=True), conteiner(),
        alt="Colunas do consumo mensal do período em R$ mi com a linha tracejada da média do contrato e a anotação do mês de referência. "
            "Clique numa coluna para filtrar a página por esse mês; clique de novo para limpar."))
    L.append(visual(ID["barras"], POS_BARRAS, next(z), deneb("barras-area", [
        coluna("p_area", "AreaRotulo", "Area"), medida("Executado Area Mes Ref", "Val"), medida("Pct do Mes por Area", "Pct"),
        medida("Rank Area Mes Ref", "Rank"), medida("Flag Area Selecionada", "Flag"), medida("Titulo Grafico Area", "Titulo"),
        medida("Rotulo Mes Referencia", "Rot"), medida("Fechamentos Mes Ref", "Fech"), medida("Metragem Mes Ref", "M2"),
    ], interativo=False), conteiner(),
        alt="Barras do consumo por área no mês de referência, as 8 maiores mais demais áreas, com valor e porcentagem do mês; "
            "a área escolhida no filtro de área aparece destacada"))
    L.append(visual(ID["tabela"], POS_TABELA, next(z), tabela_nativa(),
                    alt="Tabela de todos os fechamentos do período (ou do mês clicado) com área e tag filtradas: OS, WO, mês, área, tag, "
                        "descrição, valor executado, m² e custo por m², ordenada pelo valor executado"))
    L.append(visual(ID["rodape"], POS_RODAPE, next(z), deneb("rodape", [medida("Texto Rodape Dados", "Linha1"), medida("Media Mensal Contrato", "Media")]),
                    conteiner(borda=False, fundo=False), alt="Fonte dos dados, último mês com fechamento e regra do consumo"))
    return L


def interacoes():
    """Só as exceções (o resto fica no padrão = filtrar):
    - segmentador de Área -> barras: PADRÃO (filtra); o eixo p_area é desconectado e [Flag Area Selecionada] faz o destaque;
    - barras: sem clique (enableSelection = false), não geram interação;
    - tabela -> todos: nenhuma (clicar numa linha não filtra a página nem mexe no cartão 1)."""
    alvos = ["seg-periodo", "seg-area", "seg-tag", "frase", "kpis", "colunas", "barras", "rodape"]
    return [{"source": ID["tabela"], "target": ID[a], "type": "NoFilter"} for a in alvos]


# ---------------------------------------------------------------- conferência dos campos contra o modelo (TMDL)
TABELAS_TMDL = RAIZ / "db_local" / "BI arquivos" / "Dashboard Consumo Pintura.SemanticModel" / "definition" / "tables"


def campos_do_modelo():
    """{(tabela, nome): 'column'|'measure'} lido dos .tmdl (nomes simples ou entre aspas simples)."""
    import re
    campos = {}
    for f in TABELAS_TMDL.glob("*.tmdl"):
        tabela = None
        for linha in f.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^table\s+('(?:[^']|'')+'|\S+)", linha)
            if m:
                tabela = m.group(1).strip("'").replace("''", "'")
                continue
            m = re.match(r"^\t(column|measure)\s+('(?:[^']|'')+'|[^\s=]+)", linha)
            if m and tabela:
                campos[(tabela, m.group(2).strip("'").replace("''", "'"))] = m.group(1)
    return campos


def confere_campos(lista):
    usados = set()

    def anda(o):
        if isinstance(o, dict):
            for tipo, nome in (("Column", "column"), ("Measure", "measure")):
                if tipo in o and isinstance(o[tipo], dict) and "Property" in o[tipo]:
                    usados.add((o[tipo]["Expression"]["SourceRef"]["Entity"], o[tipo]["Property"], nome))
            for v in o.values():
                anda(v)
        elif isinstance(o, list):
            for v in o:
                anda(v)
    for v in lista:
        anda(v)
    modelo = campos_do_modelo()
    faltam = sorted(f"{t}[{c}] ({k})" for t, c, k in usados if modelo.get((t, c)) != k)
    if faltam:
        sys.exit("Campos que não existem no modelo: " + "; ".join(faltam))
    print(f"Campos usados na página: {len(usados)} (todos existem no TMDL)")


# ---------------------------------------------------------------- escrita
def grava(caminho, dados):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")


def grava_pagina(lista):
    pasta = DEFINICAO / "pages" / PAGINA
    if pasta.exists():
        shutil.rmtree(pasta)
    pagina = {"$schema": SCHEMA_PAGINA, "name": PAGINA, "displayName": TITULO_PAGINA, "displayOption": "FitToPage",
              "height": ALTURA, "width": LARGURA,
              "objects": {"background": [{"properties": {"color": cor(FUNDO), "transparency": lit(0)}}]},
              "visualInteractions": interacoes()}
    grava(pasta / "page.json", pagina)
    for v in lista:
        grava(pasta / "visuals" / v["name"] / "visual.json", v)
    print(f"Página '{TITULO_PAGINA}' gerada com {len(lista)} visuais em {pasta}")


def main():
    if sys.platform == "win32":
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq PBIDesktop.exe"], capture_output=True)   # bytes: a página de código varia
        if b"PBIDesktop.exe" in r.stdout:
            sys.exit("Feche o Power BI Desktop antes de rodar o gerador (ele salva por cima do que for gravado).")
    for arq in SPECS:
        if not (DENEB / f"{arq}.json").exists():
            sys.exit(f"Falta a spec deneb/{arq}.json")
    lista = visuais()
    confere_campos(lista)
    grava_pagina(lista)

    paginas = json.loads((DEFINICAO / "pages" / "pages.json").read_text(encoding="utf-8"))
    paginas["pageOrder"], paginas["activePageName"] = [PAGINA], PAGINA
    grava(DEFINICAO / "pages" / "pages.json", paginas)

    RECURSOS.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(FONTE_LOGO, RECURSOS / LOGO)
    shutil.copyfile(DENEB / PINTOR, RECURSOS / PINTOR)

    relatorio = json.loads((DEFINICAO / "report.json").read_text(encoding="utf-8"))
    relatorio["publicCustomVisuals"] = sorted(set(relatorio.get("publicCustomVisuals", [])) | {DENEB_GUID})
    for pacote in relatorio["resourcePackages"]:
        if pacote["name"] == "RegisteredResources":
            itens = [i for i in pacote["items"] if i["name"] not in (LOGO, PINTOR)]
            itens += [{"name": LOGO, "path": LOGO, "type": "Image"}, {"name": PINTOR, "path": PINTOR, "type": "Image"}]
            pacote["items"] = itens
    grava(DEFINICAO / "report.json", relatorio)

    # conferências: JSON válido e maior caminho < 260 (limite do Power BI Desktop)
    maior = 0
    for f in RELATORIO.rglob("*"):
        if f.is_file():
            maior = max(maior, len(str(f)))
            if f.suffix in (".json", ".pbir"):
                json.loads(f.read_text(encoding="utf-8"))
    print(f"Maior caminho do relatório: {maior} caracteres (limite 260)")
    if indicador_estado_inicial() is None:
        print("Aviso: não há o indicador 'Estado inicial'; 'Limpar filtros' limpa os segmentadores (Período, Área, Tag), não o clique na coluna. "
              "Crie o indicador no Desktop (veja deneb/README.md) e rode o gerador de novo.")


if __name__ == "__main__":
    main()
