# ======================================================================================================
# REFERÊNCIA ANOTADA — cópia do gerador de páginas do projeto de origem (Central de Balanças, EMPRESAX).
# NÃO é uma biblioteca: o agente do projeto novo COPIA este arquivo para deneb/gerar_pagina.py e ADAPTA.
# Legenda dos marcadores "# >>>" que foram acrescentados nesta cópia (o resto do arquivo é o original):
#   [GENÉRICO]    reaproveitar como está (helpers PBIR, construtores de visual, escrita, tema/logo/schema)
#   [ADAPTAR]     estrutura reaproveitável, valores do projeto (caminhos, ids, menu, constantes de geometria)
#   [MARCA]       cores/tokens/logo do design system — trocar pelos do templates/design-system.md
#   [ESPECÍFICO]  páginas e visuais deste domínio (calibração): use como EXEMPLO de como compor uma página
# Regras que o gerador assume (ver metodologia/licoes-tecnicas.md): Power BI Desktop FECHADO; backup antes;
# nomes de página/visual FIXOS (rodar de novo sobrescreve); specs em deneb/*.json são a fonte da verdade.
# Os nomes de tabelas/medidas/campos abaixo (Hierarquia_Ativos, Dim_Area_Diretoria, …) são do modelo de origem.
# ======================================================================================================
"""Gera as páginas "Início", "Visão Operacional", "Simulação" (quando SIMULACAO_APROVADA) e "Como usar" do testepbip
a partir das specs Vega desta pasta.

Uso (com o Power BI Desktop FECHADO):  python -I deneb/gerar_pagina.py
Os nomes de página/visuais são fixos: rodar de novo sobrescreve os mesmos visuais.
O menu (botões do topo e cartões da Início) vem da lista MENU; a animação de entrada, de DURACAO_ENTRADA.
"""
import json
import pathlib
import shutil

# >>> [ADAPTAR] caminhos: RAIZ é a raiz do projeto; RELATORIO aponta para <pasta>/<nome>.Report do SEU .pbip
RAIZ = pathlib.Path(__file__).resolve().parent.parent
DENEB = RAIZ / "deneb"
RELATORIO = RAIZ / "testepbip" / "Central de Balanças.Report"
DEFINICAO = RELATORIO / "definition"
RECURSOS = RELATORIO / "StaticResources" / "RegisteredResources"

# >>> [GENÉRICO] GUID do visual Deneb e schemas PBIR (conferir versões publicadas); [ADAPTAR] ids de página (20 hex, fixos), TEMA e LOGO
DENEB_GUID = "deneb7E15AEF80B9E4D4F8E12924291ECE89A"
PAGINA = "a1c0b2a1ad0e5e1a0001"
TEMA = "CentralBalancasEmpresaX.json"
LOGO = "EmpresaXLogo.png"
SCHEMA_VISUAL = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.14.0/schema.json"
SCHEMA_PAGINA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"

# >>> [MARCA] tokens de cor usados pelo gerador — vêm de templates/design-system.md
AZUL, BORDA, FUNDO = "#0057A5", "#E3EBF0", "#F3F7F9"
FUNDO_BLOCO = "#E6EFF8"  # bloco "período → agenda e lista"; #566978 sobre ele = 4,9:1
# Decisões do design system EMPRESAX de 23/10/2026 (protótipo prototipos/cabecalho/ aprovado em 27/10): azul #0057A5,
# nome da área "Central de / Balanças" em #135B93, raios selo 2 · botão/campo 4 · cartão 6 · painel 10.
DESCRITOR = "#135B93"
RAIO_BOTAO, RAIO_CARTAO, RAIO_PAINEL = 4, 6, 10

# >>> [ESPECÍFICO] ids fixos de visuais e páginas do projeto de origem; crie os seus e nunca os mude depois
SEGMENTADOR_DATA = "a1c0b2a1ad0e5e1a0109"
CARTOES, ARVORE = "a1c0b2a1ad0e5e1a0201", "a1c0b2a1ad0e5e1a0301"

HOME, AJUDA, SIMULACAO = "a1c0b2a1ad0e5e1a0002", "a1c0b2a1ad0e5e1a0003", "a1c0b2a1ad0e5e1a0004"
# Menu do relatório, na ordem das abas: (página, rótulo do botão, largura do botão, cartão na Início).
# Para uma página nova: uma linha aqui (cartão None = só botão no topo).
# >>> [ADAPTAR] menu do relatório: (página, rótulo, largura do botão, cartão da página inicial). Página nova = uma linha
MENU = [
    (HOME, "Início", 112, None),
    (PAGINA, "Visão Operacional", 196, {
        "titulo": "Visão Operacional", "icone": "visao",
        "descricao": "Cartões de situação, árvore de ativos,\nagenda por semana e lista de calibrações"}),
    (AJUDA, "Como usar", 140, {
        "titulo": "Como usar", "icone": "ajuda",
        "descricao": "Cliques, filtros e busca por TAG\nexplicados em um minuto"}),
]
# >>> [ESPECÍFICO] flags de páginas liberadas após protótipo aprovado — padrão útil: só gera a página aprovada
# Regra do usuário (21/10/2026): nenhum visual vai para o Power BI antes de o protótipo HTML ser aprovado.
# Página Simulação: protótipo prototipos/simulacao/ aprovado em 21/10/2026 (barras de cor única).
SIMULACAO_APROVADA = True
# Decisão futura reservada (usuário, 21/10): empilhar cada coluna semanal por ÁREA. Desligado; antes de ligar,
# protótipo + paleta validada (o design system não tem paleta categórica; ~12 áreas → avaliar "Outras").
EMPILHAR_POR_AREA = False
if SIMULACAO_APROVADA:
    MENU.insert(2, (SIMULACAO, "Simulação", 132, {
        "titulo": "Simulação", "icone": "simulacao",
        "descricao": "Carga de HH das atividades no\nhorizonte que você escolher"}))
TITULOS = {pagina: rotulo for pagina, rotulo, _, _ in MENU}

# >>> [GENÉRICO] durações de animação; 0 = estado final. Zerar e regerar se o timer do Vega não rodar no Deneb/serviço
# Animação de entrada (ms) ao abrir a página; 0 = sem animação (tudo já no estado final).
# Se o Deneb não rodar o timer do Vega, os visuais ficam no primeiro quadro: zerar estas duas constantes.
DURACAO_ENTRADA = 600            # cartões, árvore, agenda e lista da Visão Operacional
DURACAO_HOME = 1200              # página Início
ANIMAR_ILUSTRACAO = True         # balança da Início em loop (False = parada, peso pousado)


# >>> [GENÉRICO] literais, cores, colunas e medidas no formato do PBIR (lit/cor/coluna/medida)
# ---------- auxiliares de expressão PBIR ----------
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
    proj = {
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": tabela}}, "Property": campo}},
        "queryRef": f"{tabela}.{campo}",
        "nativeQueryRef": nome or campo,
    }
    if nome:
        proj["displayName"] = nome
    return proj


def medida(campo, nome=None):
    proj = {
        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": campo}},
        "queryRef": f"_Medidas.{campo}",
        "nativeQueryRef": nome or campo,
    }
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


def visual(nome, x, y, w, h, z, conteudo, objetos_conteiner=None, alt=None):
    v = {
        "$schema": SCHEMA_VISUAL,
        "name": nome,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": conteudo,
    }
    if objetos_conteiner:
        v["visual"]["visualContainerObjects"] = objetos_conteiner
    if alt:
        # texto alternativo lido por leitores de tela (WCAG 1.1.1)
        v["visual"].setdefault("visualContainerObjects", {})["general"] = [{"properties": {"altText": lit(alt)}}]
    return v


# >>> [GENÉRICO] construtores: deneb() lê a spec e monta o visual; segmentador(); texto; botões
# ---------- visuais ----------
def deneb(spec, projecoes, sinais=None, valores=None):
    dados = json.loads((DENEB / spec).read_text(encoding="utf-8"))
    for s in dados.get("signals", []):
        if sinais and s["name"] in sinais:
            s["value"] = sinais[s["name"]]
    for d in dados.get("data", []):
        if valores and d["name"] in valores:
            d["values"] = valores[d["name"]]
    return {
        "visualType": DENEB_GUID,
        "query": {"queryState": {"dataset": {"projections": projecoes}}},
        "objects": {
            "vega": [{
                "properties": {
                    "provider": lit("vega"),
                    "jsonSpec": lit(json.dumps(dados, ensure_ascii=False, indent=2)),
                    "jsonConfig": lit(json.dumps({"autosize": {"type": "none"}}, indent=2)),
                    "renderMode": lit("svg"),
                    "enableTooltips": lit(True),
                    "enableContextMenu": lit(True),
                    "enableSelection": lit(True),
                    "selectionMode": lit("advanced"),
                    "enableHighlight": lit(False),
                    # versão do Vega gravada pelo Deneb ao salvar no Desktop (20/10/2026); manter para não gerar aviso
                    "version": lit("6.4.0"),
                }
            }]
        },
        "drillFilterOtherVisuals": True,
    }


def segmentador(projecao, modo="Dropdown", busca=False):
    objetos = {
        "data": [{"properties": {"mode": lit(modo)}}],
        "header": [{"properties": {"fontColor": cor("#566978"), "fontFamily": lit("Arial"), "textSize": lit(10.5)}}],
        "items": [{"properties": {"fontColor": cor("#163247"), "fontFamily": lit("Arial"), "textSize": lit(12)}}],
    }
    if busca:
        # caixa de pesquisa dentro do segmentador
        objetos["general"] = [{"properties": {"selfFilterEnabled": lit(True)}}]
    return {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [dict(projecao, active=True)]}}},
        "objects": objetos,
        "drillFilterOtherVisuals": True,
    }


# >>> [GENÉRICO] caixas de texto do topo (descritor/nome da página)
def texto_topo(linhas, cor_texto, padding_topo):
    """Caixa de texto do topo, sem fundo e sem borda; o padding de cima centra o texto na altura da assinatura."""
    return {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": linha,
                           "textStyle": {"fontFamily": "Arial", "fontSize": "15pt", "fontWeight": "bold", "color": cor_texto}}]}
            for linha in linhas
        ]}}]},
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit(False)}}],
            "background": [{"properties": {"show": lit(False)}}],
            "border": [{"properties": {"show": lit(False)}}],
            "dropShadow": [{"properties": {"show": lit(False)}}],
            "padding": [{"properties": {"top": lit(padding_topo), "left": lit(0), "bottom": lit(0), "right": lit(0)}}],
        },
        "drillFilterOtherVisuals": True,
    }


def cabecalho():
    """Nome da área ao lado da assinatura (manual EMPRESAX p. 16; decisão 7 A): "Central de / Balanças", 2 linhas, #135B93.
    O nome da página fica fora da composição (botão atual do menu ou nome_pagina() na Visão Operacional)."""
    return texto_topo(["Central de", "Balanças"], DESCRITOR, PAD_DESCRITOR)


def nome_pagina(texto):
    return texto_topo([texto], "#123E60", PAD_NOME_PAGINA)


def indicador_estado_inicial():
    """Arquivo do indicador "Estado inicial" gravado no Desktop (página limpa), ou None."""
    for f in sorted((DEFINICAO / "bookmarks").glob("*.bookmark.json")):
        dados = json.loads(f.read_text(encoding="utf-8"))
        if dados.get("displayName", "").strip().lower() == "estado inicial":
            return f, dados
    return None


def acao_limpar():
    # Com o indicador, o botão desfaz segmentadores E cliques nos visuais; sem ele, só os segmentadores.
    achado = indicador_estado_inicial()
    if achado:
        return {"show": lit(True), "type": lit("Bookmark"), "bookmark": lit(achado[1]["name"])}
    return {"show": lit(True), "type": lit("ClearAllSlicers")}


def forma(raio):
    """Cantos arredondados do actionButton, em px. O raio fica no objeto shape, não em outline (lá o Desktop descartava o
    roundEdge ao salvar, 22/10/2026). reportThemeSchema 2.159: tileShape 'rectangleRoundedByPixel' (raio em px, roundEdge) ×
    'rectangleRounded' (rectangleRoundedCurve, proporcional). A CONFIRMAR NO DESKTOP: Formatar › Forma deve mostrar
    "Retângulo arredondado" com o raio informado; se o Desktop descartar, trocar para 'rectangleRounded' + rectangleRoundedCurve."""
    inteiro = {"expr": {"Literal": {"Value": f"{int(raio)}L"}}}
    return [{"properties": {"tileShape": lit("rectangleRoundedByPixel"), "roundEdge": inteiro}}]


def botao_limpar():
    def objeto(mostrar, props):
        # "show" vale para o botão todo (sem estado); cor, fonte e texto ficam no estado padrão.
        return [{"properties": {"show": lit(mostrar)}}, {"properties": props, "selector": {"id": "default"}}]
    return {
        "visualType": "actionButton",
        "objects": {
            "icon": objeto(False, {"shapeType": lit("blank")}),
            "text": objeto(True, {"text": lit("Limpar filtros"), "fontColor": cor(AZUL),
                                  "fontFamily": lit("Arial"), "fontSize": lit(12), "bold": lit(True)}),
            "fill": objeto(True, {"fillColor": cor("#FFFFFF"), "transparency": lit(0)}),
            "outline": objeto(True, {"lineColor": cor(AZUL), "weight": lit(1)}),
            "shape": forma(RAIO_BOTAO),
        },
        "visualContainerObjects": {
            "visualLink": [{"properties": acao_limpar()}],
            "title": [{"properties": {"show": lit(False)}}],
        },
        "drillFilterOtherVisuals": True,
    }


# >>> [ESPECÍFICO] bloco que agrupa o segmentador de período com agenda e lista
def bloco_periodo():
    """Fundo que agrupa o segmentador de período, a agenda e a lista (Gestalt: região comum)."""
    def par(texto, tamanho, negrito, cor_texto):
        estilo = {"fontFamily": "Arial", "fontSize": tamanho, "color": cor_texto}
        if negrito:
            estilo["fontWeight"] = "bold"
        return {"textRuns": [{"value": texto, "textStyle": estilo}]}
    return {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [
            par("Agenda e lista: filtradas pelo período", "12pt", True, AZUL),
            par("O período não altera os cartões nem a árvore.", "10.5pt", False, "#566978"),
        ]}}]},
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit(False)}}],
            "background": [{"properties": {"show": lit(True), "color": cor(FUNDO_BLOCO), "transparency": lit(0)}}],
            "border": [{"properties": {"show": lit(True), "color": cor("#C5D8EA"), "radius": lit(RAIO_PAINEL)}}],
            "dropShadow": [{"properties": {"show": lit(False)}}],
            "padding": [{"properties": {"top": lit(10), "left": lit(12), "bottom": lit(0), "right": lit(0)}}],
        },
        "drillFilterOtherVisuals": True,
    }


# >>> [MARCA] imagem da marca (PNG a 4× do tamanho de uso) e traço divisor — decisões do design system
def logo(destino=None):
    v = {
        "visualType": "image",
        "objects": {"general": [{"properties": {"imageUrl": {"expr": {"ResourcePackageItem": {
            "PackageName": "RegisteredResources", "PackageType": 1, "ItemName": LOGO}}}}}],
            "imageScaling": [{"properties": {"imageScalingType": lit("Fit")}}]},
        "drillFilterOtherVisuals": True,
    }
    # sem padding: a caixa 114 x 77 tem a proporção do PNG (456 x 308), então "Ajustar" desenha 114 px de largura (>= 113 px = 30 mm)
    v["visualContainerObjects"] = {"padding": [{"properties": {k: lit(0) for k in ("top", "bottom", "left", "right")}}]}
    if destino:
        # clicar na marca volta para a página Início
        v["visualContainerObjects"]["visualLink"] = [{"properties": navegacao(destino)}]
    return v


def traco():
    """Traço vertical entre a marca e o descritor "Central de Balanças" (manual p. 16; decisão 8 B: #C5D8EA, 1 px, menor que a marca)."""
    return {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": " "}]}]}}]},
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit(False)}}],
            "background": [{"properties": {"show": lit(True), "color": cor("#C5D8EA"), "transparency": lit(0)}}],
            "border": [{"properties": {"show": lit(False)}}],
            "dropShadow": [{"properties": {"show": lit(False)}}],
            "padding": [{"properties": {k: lit(0) for k in ("top", "bottom", "left", "right")}}],
        },
        "drillFilterOtherVisuals": True,
    }


# ---------- menu e navegação ----------
# >>> [GENÉRICO] botões de menu (estados default/hover/selected) e botões transparentes sobre desenhos Deneb
def navegacao(destino):
    return {"show": lit(True), "type": lit("PageNavigation"), "navigationSection": lit(destino),
            "tooltip": lit("Ir para " + TITULOS[destino])}


def estados(**por_estado):
    """Objeto de botão com valores por estado: default, hover (passar o mouse) e selected (pressionado)."""
    return [{"properties": props, "selector": {"id": estado}} for estado, props in por_estado.items()]


def botao_menu(destino, atual):
    # Página atual em azul cheio; as outras em branco, com hover azul-claro (a microanimação nativa do botão).
    ativo = destino == atual
    fundo = (AZUL, "#004A8C", "#003F7A") if ativo else ("#FFFFFF", FUNDO_BLOCO, "#DCEAF6")
    texto = "#FFFFFF" if ativo else AZUL
    linha = AZUL if ativo else "#C5D8EA"
    fonte = {"text": lit(TITULOS[destino]), "fontColor": cor(texto), "fontFamily": lit("Arial"),
             "fontSize": lit(12), "bold": lit(True)}
    return {
        "visualType": "actionButton",
        "objects": {
            "icon": [{"properties": {"show": lit(False)}}] + estados(default={"shapeType": lit("blank")}),
            "text": [{"properties": {"show": lit(True)}}] + estados(default=fonte, hover=fonte, selected=fonte),
            "fill": [{"properties": {"show": lit(True)}}] + estados(
                default={"fillColor": cor(fundo[0]), "transparency": lit(0)},
                hover={"fillColor": cor(fundo[1]), "transparency": lit(0)},
                selected={"fillColor": cor(fundo[2]), "transparency": lit(0)}),
            "outline": [{"properties": {"show": lit(True)}}] + estados(
                default={"lineColor": cor(linha), "weight": lit(1)},
                hover={"lineColor": cor(AZUL), "weight": lit(1)}),
            "shape": forma(RAIO_BOTAO),
        },
        "visualContainerObjects": {
            "visualLink": [{"properties": navegacao(destino)}],
            "title": [{"properties": {"show": lit(False)}}],
        },
        "drillFilterOtherVisuals": True,
    }


def botao_transparente(destino):
    """Área clicável sobre um desenho do Deneb (o Deneb não navega): invisível, com realce no hover."""
    return {
        "visualType": "actionButton",
        "objects": {
            "icon": [{"properties": {"show": lit(False)}}] + estados(default={"shapeType": lit("blank")}),
            "text": [{"properties": {"show": lit(False)}}],
            "fill": [{"properties": {"show": lit(True)}}] + estados(
                default={"fillColor": cor(AZUL), "transparency": lit(100)},
                hover={"fillColor": cor(AZUL), "transparency": lit(92)},
                selected={"fillColor": cor(AZUL), "transparency": lit(85)}),
            "outline": [{"properties": {"show": lit(True)}}] + estados(
                default={"lineColor": cor(AZUL), "transparency": lit(100), "weight": lit(2)},
                hover={"lineColor": cor(AZUL), "transparency": lit(0), "weight": lit(2)}),
            "shape": forma(RAIO_CARTAO),   # mesmo raio dos cartões desenhados na home.json
        },
        "visualContainerObjects": {
            "visualLink": [{"properties": navegacao(destino)}],
            "title": [{"properties": {"show": lit(False)}}],
            "background": [{"properties": {"show": lit(False)}}],
        },
        "drillFilterOtherVisuals": True,
    }


# >>> [ESPECÍFICO] nomes de tabelas do modelo de origem — troque pelos do seu modelo
H = "Hierarquia_Ativos"
AREA = "Dim_Area_Diretoria"

# >>> [GENÉRICO] geometria por constantes (página 1600×900, margem, espaço, topo, respiro da marca): mudar tamanho = trocar constantes
# ---------- layout (página 1600 x 900, pedido do usuário em 20/10) ----------
# Escala de texto (20/10, revisão): 14 px metadados (10,5 pt nativo), 16 px conteúdo (12 pt), 20 px títulos (15 pt).
LARGURA, ALTURA = 1600, 900
MARGEM = 24                      # respiro lateral, superior e inferior
ESPACO = 12                      # entre blocos
INTERNO = 8                      # respiro dentro do bloco do período
X0, X1 = MARGEM, LARGURA - MARGEM            # 24 .. 1576
Y0, Y1 = MARGEM, ALTURA - MARGEM             # 24 .. 876
# Topo (protótipo prototipos/cabecalho/, variação A aprovada em 27/10/2026): assinatura 114 x 77 (>= 113 px = 30 mm, decisão 6),
# respiro X abaixo dela = altura do A do wordmark (0,2393 x 77 = 18,4 px -> 19). O conteúdo começa em y = 120 (antes 100).
ALT_TOPO = 77
RESPIRO_MARCA = 19
Y_CARTOES = Y0 + ALT_TOPO + RESPIRO_MARCA    # 120
ALT_CARTOES = 132
Y_CORPO = Y_CARTOES + ALT_CARTOES + ESPACO   # 264
ALT_CORPO = Y1 - Y_CORPO                     # 612
LARG_COLUNA = (X1 - X0 - ESPACO) // 2        # 770
X_DIREITA = X0 + LARG_COLUNA + ESPACO        # 806
LARG_BOTAO = 160
ALT_SEG_PERIODO = 56
ALT_AGENDA = 220


ENTRADA = {"duracaoEntrada": DURACAO_ENTRADA}


# >>> [ESPECÍFICO] exemplo de página completa (topo + cartões + árvore + agenda + lista) — copie a estrutura, não os campos
def visuais():
    # topo: assinatura | descritor · nome da página · 4 segmentadores · botão (alinhado à margem direita)
    # 3 segmentadores ocupam o mesmo vão de antes (856 px = 4 anteriores − o de vínculo): sem buraco antes do botão.
    x_seg, larguras = X_SEG_VO, (260, 260, 336)
    segs = []
    for largura in larguras:
        segs.append((x_seg, largura))
        x_seg += largura + ESPACO
    (x_dir, l_dir), (x_area, l_area), (x_tag, l_tag) = segs
    # bloco da direita: período (canto superior direito) › agenda › lista
    x_int, l_int = X_DIREITA + INTERNO, LARG_COLUNA - 2 * INTERNO
    y_agenda = Y_CORPO + INTERNO + ALT_SEG_PERIODO + INTERNO
    y_lista = y_agenda + ALT_AGENDA + INTERNO
    alt_lista = Y1 - INTERNO - y_lista
    lista = [
        # Assinatura 114 x 77 | traço vertical | "Central de / Balanças" (manual EMPRESAX p. 16); nome da página fora da composição.
        visual("a1c0b2a1ad0e5e1a0101", *POS_LOGO, 0, logo(HOME), alt="Assinatura EMPRESAX — voltar ao início"),
        visual("a1c0b2a1ad0e5e1a0111", *POS_TRACO, 1, traco()),
        visual("a1c0b2a1ad0e5e1a0102", *POS_DESCRITOR, 1, cabecalho()),
        # A Visão Operacional não tem menu: o nome da página aparece em texto, a 40 px do descritor.
        visual("a1c0b2a1ad0e5e1a0112", *POS_NOME_PAGINA, 1, nome_pagina(TITULOS[PAGINA])),
        visual("a1c0b2a1ad0e5e1a0103", x_dir, Y_SEG_TOPO, l_dir, ALT_SEG_TOPO, 2, segmentador(coluna(AREA, "Diretoria", "Diretoria"))),
        visual("a1c0b2a1ad0e5e1a0104", x_area, Y_SEG_TOPO, l_area, ALT_SEG_TOPO, 3, segmentador(coluna(AREA, "Area", "Área"))),
        # Segmentador "Vínculo dos pesos" (a0106) retirado em 28/10: os pesos agora têm Asset Number próprio.
        visual("a1c0b2a1ad0e5e1a0107", x_tag, Y_SEG_TOPO, l_tag, ALT_SEG_TOPO, 4,
               segmentador(coluna("Busca_Tag", "Tag", "Buscar TAG"), busca=True)),
        # Bloco da direita: período + agenda + lista. O segmentador de período só filtra agenda e lista
        # (visualInteractions NoFilter para cartões e árvore, em main()) — decisão do usuário em 20/10.
        visual("a1c0b2a1ad0e5e1a0110", X_DIREITA, Y_CORPO, LARG_COLUNA, ALT_CORPO, 9, bloco_periodo()),
        # Período da próxima calibração (Dim_Calendario se relaciona com a próxima calibração das fatos).
        visual(SEGMENTADOR_DATA, X1 - INTERNO - 330, Y_CORPO + INTERNO, 330, ALT_SEG_PERIODO, 16,
               segmentador(coluna("Dim_Calendario", "Data", "Próxima calibração entre"), modo="Between")),
        # Sem caixa "Incluir desativados" (decisão do usuário em 20/10): a página mostra só o que está nas
        # abas BALANÇAS - GERAL e PESOS - GERAL; sem Opcao_Pesos filtrado, [Total de Pesos] conta só ativos.
        visual("a1c0b2a1ad0e5e1a0108", X1 - LARG_BOTAO, Y0 + (ALT_TOPO - 48) // 2, LARG_BOTAO, 48, 8, botao_limpar()),
    ]
    # Os 4 cartões são um visual só: o clique num cartão filtra a página por Situacao_Prazo
    # sem zerar os outros cartões (um visual não filtra a si mesmo).
    lista.append(visual(
        CARTOES, X0, Y_CARTOES, X1 - X0, ALT_CARTOES, 10,
        deneb("cartoes-situacao.json", [
            coluna("Situacao_Prazo", "Situacao"), coluna("Situacao_Prazo", "Ordem"),
            medida("Balanças na Situação", "Balancas"), medida("Pesos na Situação", "Pesos"),
            medida("Total de Balanças", "TotalB"), medida("Total de Pesos", "TotalP"),
            medida("Data de Referência", "Ref"),
        ], ENTRADA),
        conteiner(borda=False, fundo=False),
        alt="Cartões de situação do prazo: vencidas, esta semana, até 30 dias e em dia, com balanças e pesos. "
            "Clique num cartão para filtrar a página.",
    ))
    lista.append(visual(
        ARVORE, X0, Y_CORPO, LARG_COLUNA, ALT_CORPO, 20,
        deneb("arvore-ativos.json", [
            coluna(AREA, "Diretoria", "Diretoria"), coluna(AREA, "Area", "Area"),
            coluna(H, "ChaveBalanca"), coluna(H, "Balanca"), coluna(H, "Peso"),
            coluna(H, "TipoAtivo"), coluna(H, "ChaveAtivo"),
            medida("Ativos no Filtro de Situação", "Ativos"), medida("Situação do Prazo", "Situacao"),
            medida("Próxima Calibração Texto", "ProximaTexto"),
            medida("Última Calibração Texto", "UltimaTexto"),
            coluna(H, "Compartilhada"), coluna(H, "CompartilhadaTexto"), coluna(H, "AssetDescricao"),
        ], ENTRADA),
        conteiner(),
        alt="Árvore de ativos por diretoria, área, balança e peso, com a situação do prazo de cada item. "
            "Clique numa linha para filtrar a página.",
    ))
    lista.append(visual(
        "a1c0b2a1ad0e5e1a0302", x_int, y_agenda, l_int, ALT_AGENDA, 21,
        deneb("agenda-semanal.json", [
            coluna("Dim_Calendario", "AnoSemanaISO", "Semana"), coluna("Dim_Calendario", "AnoSemanaISOOrdem", "Ordem"),
            medida("Balanças na Agenda", "Balancas"), medida("Pesos na Agenda", "Pesos"),
            medida("Balanças Atrasadas na Agenda", "BalancasAtraso"), medida("Pesos Atrasados na Agenda", "PesosAtraso"),
        ], ENTRADA),
        conteiner(),
        alt="Agenda de calibrações por semana: coluna de atrasadas e barras de balanças e pesos por semana.",
    ))
    lista.append(visual(
        "a1c0b2a1ad0e5e1a0303", x_int, y_lista, l_int, alt_lista, 22,
        deneb("proximas-calibracoes.json", [
            coluna(AREA, "Diretoria", "Diretoria"), coluna(AREA, "Area", "Area"),
            coluna(H, "TipoAtivo"), coluna(H, "Balanca"), coluna(H, "Peso"), coluna(H, "ChaveAtivo"),
            medida("Ativos no Filtro de Situação", "Ativos"), medida("Situação do Prazo", "Situacao"),
            medida("Dias até a Calibração", "Dias"), medida("Próxima Calibração Texto", "ProximaTexto"),
            medida("Última Calibração Texto", "UltimaTexto"),
            coluna(H, "CompartilhadaTexto"), coluna(H, "AssetDescricao"),
        ], ENTRADA),
        conteiner(),
        alt="Lista de calibrações: atrasadas no topo, depois por data da próxima calibração.",
    ))
    return lista


# ---------- páginas Início e Como usar ----------
ESPACO_HOME = 16
Y_CORPO_HOME = Y0 + ALT_TOPO + RESPIRO_MARCA  # 120
# Topo de todas as páginas (decisões 6, 7 e 8 do design system, 23/10/2026): assinatura 114 x 77 (PNG da extração vetorial,
# 456 x 308), traço #C5D8EA 1 x 66 a 10 px dela (0,083 x 114, proporção da p. 16) e "Central de / Balanças" 10 px depois.
POS_LOGO = (X0, Y0, 114, 77)
POS_TRACO = (X0 + 124, Y0 + 6, 1, 66)               # (148, 30)
POS_DESCRITOR = (X0 + 135, Y0, 124, ALT_TOPO)       # x = 159
POS_NOME_PAGINA = (300, Y0, 196, ALT_TOPO)          # só na Visão Operacional; 40 px depois do texto do descritor
PAD_DESCRITOR, PAD_NOME_PAGINA = 12, 24             # padding de cima: centra 2 linhas / 1 linha de 15 pt em 77 px (validar no Desktop)
X_SEG_VO = 510                                      # segmentadores do topo da Visão Operacional: mesmas x e larguras de antes
ALT_SEG_TOPO = 64
Y_SEG_TOPO = Y0 + (ALT_TOPO - ALT_SEG_TOPO) // 2    # 30: centrados na altura da assinatura
LARG_HOME, ALT_HOME = X1 - X0, Y1 - Y_CORPO_HOME   # 1552 x 756
# Geometria da spec home.json (sinais): os botões transparentes usam as mesmas medidas.
GEO_HOME = {
    "espaco": ESPACO_HOME, "heroAltura": 320,
    "botaoX": 48, "botaoY": 236, "botaoL": 300, "botaoA": 52,
    "paineisY": 336, "paineisA": 220,
    "cartoesY": 572, "cartoesA": ALT_HOME - 572,   # 184 com o topo de 27/10 (antes 204)
}


def topo(prefixo, atual):
    """Assinatura | descritor e menu (um botão por página do MENU, alinhados à margem direita).
    O nome da página não se repete em texto: o botão da página atual (azul cheio) já mostra onde se está."""
    lista = [
        visual(f"{prefixo}01", *POS_LOGO, 0, logo(None if atual == HOME else HOME),
               alt="Assinatura EMPRESAX" if atual == HOME else "Assinatura EMPRESAX — voltar ao início"),
        visual(f"{prefixo}03", *POS_TRACO, 1, traco()),
        visual(f"{prefixo}02", *POS_DESCRITOR, 1, cabecalho()),
    ]
    x = X1 - sum(l for _, _, l, _ in MENU) - 8 * (len(MENU) - 1)
    for i, (pagina, rotulo, largura, _) in enumerate(MENU):
        alt = f"Menu: {rotulo}" + (" (página atual)" if pagina == atual else "")
        lista.append(visual(f"{prefixo}{11 + i:02d}", x, Y0 + (ALT_TOPO - 44) // 2, largura, 44, 2 + i, botao_menu(pagina, atual), alt=alt))
        x += largura + 8
    return lista


# >>> [ESPECÍFICO] exemplo de página inicial com herói e cartões do menu (botões transparentes por cima do Deneb)
def visuais_home():
    cartoes = [(pagina, c) for pagina, _, _, c in MENU if c]
    n = len(cartoes)
    larg = (LARG_HOME - (n - 1) * ESPACO_HOME) / n
    g = GEO_HOME
    lista = topo("a1c0b2a1ad0e5e1a10", HOME)
    lista.append(visual(
        "a1c0b2a1ad0e5e1a1020", X0, Y_CORPO_HOME, LARG_HOME, ALT_HOME, 10,
        deneb("home.json", [
            medida("Total de Balanças", "TotalB"), medida("Balanças Vencidas", "VencB"),
            medida("Balanças Vencendo em Até 30 Dias", "Ate30B"), medida("Balanças em Dia", "EmDiaB"),
            medida("Balanças sem Data de Próxima Calibração", "SemDataB"),
            medida("Balanças a Calibrar Nesta Semana", "SemanaB"),
            medida("Total de Pesos", "TotalP"), medida("Pesos Vencidos", "VencP"),
            medida("Pesos Vencendo em Até 30 Dias", "Ate30P"), medida("Pesos em Dia", "EmDiaP"),
            medida("Pesos sem Data de Próxima Calibração", "SemDataP"),
            medida("Pesos a Calibrar Nesta Semana", "SemanaP"),
            medida("Data de Referência", "Ref"),
        ], dict(GEO_HOME, duracaoEntrada=DURACAO_HOME, animarIlustracao=ANIMAR_ILUSTRACAO,
                botaoTexto=f"Abrir {TITULOS[PAGINA]}  →"),
            {"menu": [c for _, c in cartoes]}),
        conteiner(borda=False, fundo=False),
        alt="Resumo das calibrações: ativos vencidos, balanças e pesos por situação do prazo, "
            "e atalhos para as páginas do relatório.",
    ))
    # Botões nativos transparentes por cima do desenho (z acima do Deneb): eles fazem a navegação.
    lista.append(visual("a1c0b2a1ad0e5e1a1030", X0 + g["botaoX"], Y_CORPO_HOME + g["botaoY"], g["botaoL"], g["botaoA"],
                        30, botao_transparente(PAGINA), alt=f"Abrir {TITULOS[PAGINA]}"))
    for i, (pagina, c) in enumerate(cartoes):
        lista.append(visual(f"a1c0b2a1ad0e5e1a10{31 + i}", X0 + i * (larg + ESPACO_HOME), Y_CORPO_HOME + g["cartoesY"],
                            larg, g["cartoesA"], 31 + i, botao_transparente(pagina), alt=f"Abrir {c['titulo']}"))
    return lista


def texto_ajuda(titulo, itens):
    """Coluna da página Como usar: título e itens (negrito + explicação)."""
    def run(valor, tamanho, negrito, cor_texto):
        estilo = {"fontFamily": "Arial", "fontSize": tamanho, "color": cor_texto}
        if negrito:
            estilo["fontWeight"] = "bold"
        return {"value": valor, "textStyle": estilo}
    paragrafos = [{"textRuns": [run(titulo, "15pt", True, "#123E60")]}, {"textRuns": [run(" ", "10.5pt", False, "#163247")]}]
    for nome, explicacao in itens:
        paragrafos.append({"textRuns": [run(nome, "12pt", True, AZUL)]})
        paragrafos.append({"textRuns": [run(explicacao, "12pt", False, "#163247")]})
        paragrafos.append({"textRuns": [run(" ", "10.5pt", False, "#163247")]})
    return {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": paragrafos}}]},
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit(False)}}],
            "background": [{"properties": {"show": lit(True), "color": cor("#FFFFFF"), "transparency": lit(0)}}],
            "border": [{"properties": {"show": lit(True), "color": cor(BORDA), "radius": lit(RAIO_CARTAO)}}],
            "dropShadow": [{"properties": {"show": lit(False)}}],
            "padding": [{"properties": {"top": lit(20), "left": lit(24), "bottom": lit(16), "right": lit(24)}}],
        },
        "drillFilterOtherVisuals": True,
    }


AJUDA_COLUNAS = [
    ("Cartões e árvore", [
        ("Cartões de situação", "Vencidas, Esta semana, Até 30 dias e Em dia. Clique num cartão para filtrar a página "
                                "por essa situação; clique de novo para limpar."),
        ("Árvore de ativos", "Diretoria › Área › Balança › Peso. Use + e − para abrir e fechar. Clique numa linha para "
                             "filtrar a página; Ctrl ou Shift + clique seleciona vários itens."),
        ("(compartilhado)", "Peso que as observações indicam para mais de uma balança: aparece sob cada uma delas e "
                            "conta uma vez só nos totais."),
        ("Pesos não vinculados", "Pesos sem Parent Asset, reunidos num nó dentro de cada área."),
    ]),
    ("Agenda, lista e período", [
        ("Agenda por semana", "Balanças e pesos pela semana da próxima calibração; a coluna Atrasadas reúne as vencidas. "
                              "Role para os lados para ver mais semanas e clique numa semana para filtrar."),
        ("Lista de calibrações", "Atrasadas no topo, depois pela data da próxima calibração."),
        ("Próxima calibração entre", "O período filtra só a agenda e a lista. Os cartões e a árvore mostram sempre a "
                                     "situação completa."),
    ]),
    ("Filtros e dados", [
        ("Diretoria, Área e Vínculo dos pesos", "Segmentadores no topo da Visão Operacional."),
        ("Buscar TAG", "Digite a TAG. A TAG de uma balança traz a balança e os pesos dela."),
        ("Limpar filtros", "Volta a página ao estado inicial: segmentadores e cliques nos visuais."),
        ("Prazos", "Contados a partir da data de referência (hoje). Fonte: planilha CONTROLE AUXILIAR DE "
                   "PLANEJAMENTO, abas BALANÇAS - GERAL e PESOS - GERAL (pesos ativos)."),
    ]),
]


# ---------- página Simulação: a demanda de HH cabe na capacidade? (protótipo aprovado em 21 e 22/10/2026) ----------
OC = "Atividade_Ocorrencia"
# Valores salvos nos segmentadores de valor único (iguais aos padrões das medidas sem seleção)
HORIZONTE_PADRAO, TECNICOS_PADRAO, HORAS_UTEIS_PADRAO, HORAS_SABADO_PADRAO = 12, 1, 7, 5
# Parâmetros só como campo de digitar: segmentador de valor único com título + caixa (com ~100 px o Desktop mostra também o
# controle deslizante). 76 px: o usuário aumentou no Desktop em 22/10/2026 porque com 64 px voltava a aparecer só o funil.
ALT_CONTROLES_SIM = 76
Y_SIM = Y_CORPO_HOME + ALT_CONTROLES_SIM + ESPACO   # 208: abaixo da linha de controles (gráfico com 668 px)
LARG_LISTA_SIM = 420
LARG_SIM = LARG_HOME - LARG_LISTA_SIM - ESPACO      # 1120
# linha de controles (x, largura): horizonte | período | bloco de capacidade (3 parâmetros) | Diretoria | Área — somam LARG_SIM
# cada campo numérico >= 140 px (132 x 64 era o mínimo que o Desktop aceitou com título + caixa); 148+240+428+128+128 + 4x12 = 1120
L_PARAM, L_HORIZONTE, L_PERIODO, L_FILTRO_SIM = 140, 148, 240, 128
L_CAPACIDADE = 3 * L_PARAM + 8
X_HORIZONTE = X0
X_PERIODO = X_HORIZONTE + L_HORIZONTE + ESPACO
X_CAPACIDADE = X_PERIODO + L_PERIODO + ESPACO
X_DIR_SIM = X_CAPACIDADE + L_CAPACIDADE + ESPACO
X_AREA_SIM = X_DIR_SIM + L_FILTRO_SIM + ESPACO


def segmentador_valor_unico(tabela, campo, nome, valor):
    """Segmentador de valor único (parâmetro what-if) com o valor salvo; 64 px de altura = só título + caixa."""
    v = segmentador(coluna(tabela, campo, nome), modo="Single")
    literal = f"{valor}L" if isinstance(valor, int) and tabela in ("Param_Horizonte", "Param_Tecnicos") else f"{float(valor)}D"
    v["objects"]["general"] = [{"properties": {"filter": {"filter": {
        "Version": 2,
        "From": [{"Name": "p", "Entity": tabela, "Type": 0}],
        "Where": [{"Condition": {"Comparison": {
            "ComparisonKind": 0,
            "Left": {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": campo}},
            "Right": {"Literal": {"Value": literal}}}}}],
    }}}}]
    return v


def segmentador_periodo():
    """Segmentador de data no modo Entre sobre a tabela de datas própria Param_Periodo (sem relação com nenhuma outra tabela)."""
    return segmentador(coluna("Param_Periodo", "Data", "Período (opcional)"), modo="Between")


def bloco_capacidade():
    """Fundo do bloco de capacidade (região comum dos 3 parâmetros), como o bloco do período na Visão Operacional."""
    return {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": " "}]}]}}]},
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit(False)}}],
            "background": [{"properties": {"show": lit(True), "color": cor(FUNDO_BLOCO), "transparency": lit(0)}}],
            "border": [{"properties": {"show": lit(True), "color": cor("#C5D8EA"), "radius": lit(RAIO_PAINEL)}}],
            "dropShadow": [{"properties": {"show": lit(False)}}],
        },
        "drillFilterOtherVisuals": True,
    }


def sem_fundo(v):
    """Segmentador sobre o bloco azul-claro: sem fundo próprio."""
    v.setdefault("visualContainerObjects", {})["background"] = [{"properties": {"show": lit(False)}}]
    return v


# >>> [ESPECÍFICO] exemplo de página com segmentadores de valor único (altura mínima ~76 px)
def visuais_simulacao():
    lista = topo("a1c0b2a1ad0e5e1a40", SIMULACAO)
    l_param = L_PARAM                                     # 3 parâmetros dentro do bloco (4 px de borda de cada lado)
    lista += [
        visual("a1c0b2a1ad0e5e1a4021", X_HORIZONTE, Y_CORPO_HOME, L_HORIZONTE, ALT_CONTROLES_SIM, 10,
               segmentador_valor_unico("Param_Horizonte", "Semanas", "Horizonte (sem.)", HORIZONTE_PADRAO),
               alt="Horizonte da simulação em semanas, de 1 a 52, a partir da data de referência; ignorado quando há período"),
        visual("a1c0b2a1ad0e5e1a4028", X_PERIODO, Y_CORPO_HOME, L_PERIODO, ALT_CONTROLES_SIM, 11, segmentador_periodo(),
               alt="Período opcional (de, até): substitui o horizonte. Datas antes de hoje mostram o passado simulado pela periodicidade"),
        visual("a1c0b2a1ad0e5e1a4024", X_CAPACIDADE, Y_CORPO_HOME, L_CAPACIDADE, ALT_CONTROLES_SIM, 9, bloco_capacidade()),
    ]
    for i, (tabela, campo, nome, valor, alt) in enumerate([
            ("Param_Tecnicos", "Tecnicos", "Técnicos", TECNICOS_PADRAO, "Número de técnicos da simulação, de 1 a 10"),
            ("Param_Horas_Uteis", "Horas", "Horas seg–sex", HORAS_UTEIS_PADRAO, "Horas por dia de segunda a sexta, de 0 a 12"),
            ("Param_Horas_Sabado", "Horas", "Horas sáb.", HORAS_SABADO_PADRAO, "Horas no sábado, de 0 a 12 (domingo não conta)")]):
        lista.append(visual(f"a1c0b2a1ad0e5e1a40{25 + i}", X_CAPACIDADE + 4 + i * l_param, Y_CORPO_HOME, l_param, ALT_CONTROLES_SIM, 13 + i,
                            sem_fundo(segmentador_valor_unico(tabela, campo, nome, valor)), alt=alt))
    lista += [
        visual("a1c0b2a1ad0e5e1a4022", X_DIR_SIM, Y_CORPO_HOME, L_FILTRO_SIM, ALT_CONTROLES_SIM, 16,
               segmentador(coluna(AREA, "Diretoria", "Diretoria"))),
        visual("a1c0b2a1ad0e5e1a4023", X_AREA_SIM, Y_CORPO_HOME, L_FILTRO_SIM, ALT_CONTROLES_SIM, 17,
               segmentador(coluna(AREA, "Area", "Área"))),
        # Resumo + demanda × capacidade por semana; o clique numa semana filtra a lista.
        visual("a1c0b2a1ad0e5e1a4031", X0, Y_SIM, LARG_SIM, Y1 - Y_SIM, 20,
               deneb("simulacao.json", [
                   coluna(OC, "SemanaISO", "Semana"), coluna(OC, "SemanaISOOrdem", "Ordem"),
                   coluna(AREA, "Area", "Area"), coluna(AREA, "Diretoria", "Diretoria"),
                   medida("HH no Horizonte", "HH"), medida("HH Atrasado", "HHAtraso"), medida("HH Passado", "PassadoHH"),
                   medida("Ocorrências no Horizonte", "Ocorr"), medida("Atividades Atrasadas", "Atras"),
                   medida("Horizonte (Semanas)", "Semanas"), medida("Data de Referência", "Ref"),
                   medida("Início da Análise", "Ini"), medida("Fim da Análise", "Fim"), medida("Técnicos", "Tecnicos"),
                   medida("Horas Seg-Sex", "HorasUteis"), medida("Horas Sábado", "HorasSabado"),
                   medida("Aviso da Simulação", "Aviso"), medida("TAGs com Diretoria Divergente", "AvisoTags"),
               ], dict(ENTRADA, empilharPorArea=EMPILHAR_POR_AREA)),
               conteiner(borda=False, fundo=False),
               alt="A demanda de HH cabe na capacidade do técnico? Resumo com demanda, capacidade, saldo e atrasadas, e gráfico de "
                   "demanda por semana com a linha de capacidade; semanas acima da capacidade marcadas com o excesso; semanas passadas "
                   "em cinza, previstas pela periodicidade (não é execução). Clique numa semana para ver o resumo e filtrar a lista."),
        visual("a1c0b2a1ad0e5e1a4032", X1 - LARG_LISTA_SIM, Y_CORPO_HOME, LARG_LISTA_SIM, ALT_HOME, 21,
               deneb("simulacao-lista.json", [
                   coluna(OC, "Data"), coluna(OC, "Ordem"), coluna(OC, "AssetNumber"), coluna(OC, "TagAtivo"),
                   coluna(OC, "Recurso"), coluna(OC, "Pessoas"), coluna(OC, "DuracaoHoras"),
                   coluna(AREA, "Area", "Area"), coluna(AREA, "Diretoria", "Diretoria"),
                   medida("HH no Horizonte", "HH"), medida("HH Atrasado", "HHAtraso"), medida("HH Passado", "PassadoHH"),
                   medida("Dias até a Ocorrência", "Dias"), medida("Filtro de Semana Ativo", "Filtro"),
                   medida("Técnicos (Linha)", "TecnicosL"), medida("Horas Seg-Sex (Linha)", "HorasUteisL"),
                   medida("Horas Sábado (Linha)", "HorasSabadoL"), medida("Início da Análise (Linha)", "IniL"),
                   medida("Fim da Análise (Linha)", "FimL"),
               ], ENTRADA),
               conteiner(),
               alt="Lista das ocorrências: atrasadas no topo, depois as do período por data e, no fim, o passado simulado pela "
                   "periodicidade (não é execução), com TAG, diretoria e HH."),
    ]
    return lista


# >>> [ESPECÍFICO] exemplo de página 'Como usar' em colunas de texto
def visuais_ajuda():
    lista = topo("a1c0b2a1ad0e5e1a20", AJUDA)
    n = len(AJUDA_COLUNAS)
    larg = (LARG_HOME - (n - 1) * ESPACO_HOME) / n
    for i, (titulo, itens) in enumerate(AJUDA_COLUNAS):
        lista.append(visual(f"a1c0b2a1ad0e5e1a20{21 + i}", X0 + i * (larg + ESPACO_HOME), Y_CORPO_HOME, larg, ALT_HOME,
                            10 + i, texto_ajuda(titulo, itens)))
    return lista


# >>> [GENÉRICO] grava page.json e visual.json (regrava a pasta da página inteira)
# ---------- escrita ----------
def grava(caminho, dados):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")


def grava_pagina(nome, lista, interacoes=None):
    pasta_pagina = DEFINICAO / "pages" / nome
    if pasta_pagina.exists():
        shutil.rmtree(pasta_pagina)
    pagina = {
        "$schema": SCHEMA_PAGINA,
        "name": nome,
        "displayName": TITULOS[nome],
        "displayOption": "FitToPage",
        "height": ALTURA,
        "width": LARGURA,
        "objects": {"background": [{"properties": {"color": cor(FUNDO), "transparency": lit(0)}}]},
    }
    if interacoes:
        pagina["visualInteractions"] = interacoes
    grava(pasta_pagina / "page.json", pagina)
    for v in lista:
        grava(pasta_pagina / "visuals" / v["name"] / "visual.json", v)
    print(f"Página '{TITULOS[nome]}' gerada com {len(lista)} visuais em {pasta_pagina}")


# >>> [ADAPTAR] ordem de geração, interações (visualInteractions), indicador 'Estado Inicial', pages.json (página ativa = inicial), tema, logo e publicCustomVisuals
def main():
    # O período não recorta cartões nem árvore: eles mostram sempre a situação completa.
    grava_pagina(PAGINA, visuais(), [
        {"source": SEGMENTADOR_DATA, "target": alvo, "type": "NoFilter"} for alvo in (CARTOES, ARVORE)
    ])
    grava_pagina(HOME, visuais_home())
    if SIMULACAO_APROVADA:
        grava_pagina(SIMULACAO, visuais_simulacao())
    grava_pagina(AJUDA, visuais_ajuda())

    # O indicador "Estado inicial" precisa valer para todos os visuais: sem targetVisualNames e sem
    # preserveNewVisualVisibility (o schema só aceita essa opção junto com targetVisualNames).
    achado = indicador_estado_inicial()
    if achado:
        opcoes = achado[1].get("options", {})
        mudou = opcoes.pop("targetVisualNames", None) is not None
        mudou = (opcoes.pop("preserveNewVisualVisibility", None) is not None) or mudou
        if "options" in achado[1] and not opcoes:
            del achado[1]["options"]
            mudou = True
        if mudou:
            grava(achado[0], achado[1])
            print("Indicador 'Estado inicial' ajustado para todos os visuais.")

    paginas = json.loads((DEFINICAO / "pages" / "pages.json").read_text(encoding="utf-8"))
    # Abas na ordem do MENU (Início primeiro); o relatório abre na Início.
    ordem = [pagina for pagina, _, _, _ in MENU]
    paginas["pageOrder"] = ordem + [p for p in paginas["pageOrder"] if p not in ordem]
    paginas["activePageName"] = HOME
    grava(DEFINICAO / "pages" / "pages.json", paginas)

    RECURSOS.mkdir(parents=True, exist_ok=True)
    tema = json.loads((RAIZ / "templates" / "central-balancas-empresax-theme.json").read_text(encoding="utf-8"))
    grava(RECURSOS / TEMA, tema)
    # Assinatura: PNG da extração vetorial (design-system-empresax/img/empresax-assinatura-cor.png, 2224 x 1500) reamostrado a 4x
    # (456 x 308, LANCZOS, fundo transparente) até chegar o master da Comunicação. Nome registrado mantido: EmpresaXLogo.png.
    shutil.copyfile(RAIZ / "templates" / "assets" / "empresax-assinatura-cor-456.png", RECURSOS / LOGO)

    relatorio = json.loads((DEFINICAO / "report.json").read_text(encoding="utf-8"))
    relatorio["publicCustomVisuals"] = sorted(set(relatorio.get("publicCustomVisuals", [])) | {DENEB_GUID})
    relatorio["themeCollection"]["customTheme"] = {
        "name": TEMA,
        "reportVersionAtImport": relatorio["themeCollection"]["baseTheme"]["reportVersionAtImport"],
        "type": "RegisteredResources",
    }
    pacotes = [p for p in relatorio["resourcePackages"] if p["name"] != "RegisteredResources"]
    pacotes.append({"name": "RegisteredResources", "type": "RegisteredResources", "items": [
        {"name": TEMA, "path": TEMA, "type": "CustomTheme"},
        {"name": LOGO, "path": LOGO, "type": "Image"},
    ]})
    relatorio["resourcePackages"] = pacotes
    grava(DEFINICAO / "report.json", relatorio)


if __name__ == "__main__":
    main()
