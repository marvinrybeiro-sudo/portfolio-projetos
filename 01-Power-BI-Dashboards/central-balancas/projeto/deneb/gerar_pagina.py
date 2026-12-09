"""Gera as páginas "Início", "Visão Operacional", "Horizonte de Atividades", "Programação semanal" e "Como usar" de um projeto PBIP
(padrão: pbip-dual) a partir das specs Vega desta pasta.

Uso (com o Power BI Desktop FECHADO):  python -I deneb/gerar_pagina.py [pasta-do-projeto]
  pasta-do-projeto: nome ou caminho da pasta do PBIP (contém "Central de Balanças.Report"); padrão pbip-dual.
  Também vale a variável de ambiente CB_PROJETO. Para voltar ao projeto antigo: python -I deneb/gerar_pagina.py testepbip
As specs da Simulação (simulacao.json e simulacao-lista.json) vêm de deneb/construir_simulacao_dual.py.
Os nomes de página/visuais são fixos: rodar de novo sobrescreve os mesmos visuais.
O menu lateral (25/11/2026) é a imagem de fundo de cada página (deneb/fundos/, de gerar_fundos.py) com botões nativos transparentes por cima;
os cartões da Início vêm da mesma lista MENU; a animação de entrada, de DURACAO_ENTRADA. Specs da Programação: deneb/construir_programacao.py.
"""
import json
import os
import pathlib
import shutil
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DENEB = RAIZ / "deneb"
PROJETO_PADRAO = "pbip-dual"
_projeto = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CB_PROJETO") or PROJETO_PADRAO)
PROJETO = pathlib.Path(_projeto) if pathlib.Path(_projeto).is_absolute() else RAIZ / _projeto
RELATORIO = PROJETO / "Central de Balanças.Report"
DEFINICAO = RELATORIO / "definition"
RECURSOS = RELATORIO / "StaticResources" / "RegisteredResources"

DENEB_GUID = "deneb7E15AEF80B9E4D4F8E12924291ECE89A"
PAGINA = "a1c0b2a1ad0e5e1a0001"
TEMA = "CentralBalancasEmpresaX.json"
LOGO = "EmpresaXLogo.png"
SCHEMA_VISUAL = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.14.0/schema.json"
SCHEMA_PAGINA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"

AZUL, BORDA, FUNDO = "#0057A5", "#E3EBF0", "#F3F7F9"
FUNDO_BLOCO = "#E6EFF8"  # bloco "período → agenda e lista"; #566978 sobre ele = 4,9:1
# Decisões do design system EMPRESAX de 23/10/2026 (protótipo prototipos/cabecalho/ aprovado em 27/10): azul #0057A5,
# nome da área "Central de / Balanças" em #135B93, raios selo 2 · botão/campo 4 · cartão 6 · painel 10.
DESCRITOR = "#135B93"
RAIO_BOTAO, RAIO_CARTAO, RAIO_PAINEL = 4, 6, 10

SEGMENTADOR_DATA = "a1c0b2a1ad0e5e1a0109"
CARTOES, ARVORE = "a1c0b2a1ad0e5e1a0201", "a1c0b2a1ad0e5e1a0301"

HOME, AJUDA, SIMULACAO = "a1c0b2a1ad0e5e1a0002", "a1c0b2a1ad0e5e1a0003", "a1c0b2a1ad0e5e1a0004"
PROGRAMACAO = "a1c0b2a1ad0e5e1a0006"   # Programação semanal (protótipo prototipos/v3-programacao/ aprovado em 25/11/2026)
CERT = "a1c0b2a1ad0e5e1a0007"   # página Certificados (protótipo prototipos/certificados/ aprovado em 05/12/2026)
EAM = "a1c0b2a1ad0e5e1a0005"   # página Atividades eAM (protótipo prototipos/atividades-eam/ aprovado em 23/11/2026)
# Menu do relatório, na ordem das abas e do menu lateral: (página, rótulo, nome do fundo em deneb/fundos/, cartão na Início).
# Página nova: uma linha aqui + um item em gerar_fundos.py (mesma ordem).
MENU = [
    (HOME, "Início", "inicio", None),
    (PAGINA, "Visão Operacional", "visao", {
        "titulo": "Visão Operacional", "icone": "visao",
        "descricao": "Situação dos ativos, agenda\ne próximas calibrações"}),
    (SIMULACAO, "Horizonte de Atividades", "horizonte", {
        "titulo": "Horizonte de\nAtividades", "icone": "simulacao",
        "descricao": "Carga de HH das atividades\nno horizonte escolhido"}),
    # Atividades eAM (EAM) retirada do relatório em 29/11/2026 (usuário: "não faz muito sentido"); fica só como protótipo
    # arquivado em prototipos/atividades-eam/ (abrir index.html no navegador). Specs eam-*.json e visuais_atividades_eam() guardadas.
    (PROGRAMACAO, "Programação semanal", "programacao", {
        "titulo": "Programação\nsemanal", "icone": "programacao",
        "descricao": "Serviços da semana por dia,\ncom exportação para Excel"}),
    (CERT, "Certificados", "certificados", {
        "titulo": "Certificados", "icone": "atividades",
        "descricao": "Último certificado de cada\nbalança e peso, com o PDF"}),
    (AJUDA, "Como usar", "ajuda", {
        "titulo": "Como usar", "icone": "ajuda",
        "descricao": "Cliques, filtros e busca\nexplicados em um minuto"}),
]
# Regra do usuário (21/10/2026): nenhum visual vai para o Power BI antes de o protótipo HTML ser aprovado.
# Decisão futura reservada (usuário, 21/10): empilhar o Horizonte por ÁREA; antes, protótipo + paleta validada.
TITULOS = {pagina: rotulo for pagina, rotulo, _, _ in MENU}

# Animação de entrada (ms) ao abrir a página; 0 = sem animação (tudo já no estado final).
# Se o Deneb não rodar o timer do Vega, os visuais ficam no primeiro quadro: zerar estas duas constantes.
DURACAO_ENTRADA = 600            # cartões, árvore, agenda e lista da Visão Operacional
DURACAO_HOME = 1200              # página Início
ANIMAR_ILUSTRACAO = True         # balança da Início em loop (False = parada, peso pousado)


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


def filtro_visual(tabela, campo, valor, nome="filtro_visual"):
    """Filtro de nível do visual (filterConfig): campo = valor. Restringe a lista do segmentador sem filtrar a página."""
    return {"filters": [{
        "name": nome,
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": tabela}}, "Property": campo}},
        "type": "Categorical",
        "filter": {
            "Version": 2,
            "From": [{"Name": "t", "Entity": tabela, "Type": 0}],
            "Where": [{"Condition": {"In": {
                "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": campo}}],
                "Values": [[{"Literal": {"Value": "'" + valor + "'"}}]]}}}],
        },
    }]}


def visual(nome, x, y, w, h, z, conteudo, objetos_conteiner=None, alt=None, filtros=None, oculto=False):
    v = {
        "$schema": SCHEMA_VISUAL,
        "name": nome,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": conteudo,
    }
    if oculto:
        v["isHidden"] = True   # aparece só pelo indicador (mostrar/ocultar)
    if filtros:
        v["filterConfig"] = filtros
    if objetos_conteiner:
        v["visual"]["visualContainerObjects"] = objetos_conteiner
    if alt:
        # texto alternativo lido por leitores de tela (WCAG 1.1.1)
        v["visual"].setdefault("visualContainerObjects", {})["general"] = [{"properties": {"altText": lit(alt)}}]
    return v


# ---------- visuais ----------
def deneb(spec, projecoes, sinais=None, valores=None, selecao=True):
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
                    "enableSelection": lit(selecao),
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
    O nome da página fica fora da composição: o botão da página atual no menu (azul cheio) mostra onde se está."""
    return texto_topo(["Central de", "Balanças"], DESCRITOR, PAD_DESCRITOR)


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
def navegacao(destino):
    return {"show": lit(True), "type": lit("PageNavigation"), "navigationSection": lit(destino),
            "tooltip": lit("Ir para " + TITULOS[destino])}


def estados(**por_estado):
    """Objeto de botão com valores por estado: default, hover (passar o mouse) e selected (pressionado)."""
    return [{"properties": props, "selector": {"id": estado}} for estado, props in por_estado.items()]


def botao_menu(destino):
    """Área clicável de um item do menu lateral (o desenho está na imagem de fundo): transparente, realce branco no hover."""
    return {
        "visualType": "actionButton",
        "objects": {
            "icon": [{"properties": {"show": lit(False)}}] + estados(default={"shapeType": lit("blank")}),
            "text": [{"properties": {"show": lit(False)}}],
            "fill": [{"properties": {"show": lit(True)}}] + estados(
                default={"fillColor": cor("#FFFFFF"), "transparency": lit(100)},
                hover={"fillColor": cor("#FFFFFF"), "transparency": lit(86)},
                selected={"fillColor": cor("#FFFFFF"), "transparency": lit(78)}),
            "outline": [{"properties": {"show": lit(False)}}],
            "shape": forma(RAIO_CARTAO),
        },
        "visualContainerObjects": {
            "visualLink": [{"properties": navegacao(destino)}],
            "title": [{"properties": {"show": lit(False)}}],
            "background": [{"properties": {"show": lit(False)}}],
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


H = "Hierarquia_Ativos"
AREA = "Dim_Area_Diretoria"

# ---------- layout (página 1600 x 900, pedido do usuário em 20/10) ----------
# Escala de texto (20/10, revisão): 14 px metadados (10,5 pt nativo), 16 px conteúdo (12 pt), 20 px títulos (15 pt).
LARGURA, ALTURA = 1600, 900
MARGEM = 24                      # respiro lateral, superior e inferior
ESPACO = 12                      # entre blocos
INTERNO = 8                      # respiro dentro do bloco do período
LATERAL = 220                    # menu lateral (imagem de fundo, deneb/gerar_fundos.py)
X0, X1 = LATERAL + MARGEM, LARGURA - MARGEM  # 244 .. 1576 (1332 px de conteúdo)
Y0, Y1 = MARGEM, ALTURA - MARGEM             # 24 .. 876
# Topo (protótipo prototipos/cabecalho/, variação A aprovada em 27/10/2026): assinatura 114 x 77 (>= 113 px = 30 mm, decisão 6),
# respiro X abaixo dela = altura do A do wordmark (0,2393 x 77 = 18,4 px -> 19). O conteúdo começa em y = 120 (antes 100).
ALT_TOPO = 77
RESPIRO_MARCA = 19
Y_CARTOES = Y0 + ALT_TOPO + RESPIRO_MARCA    # 120
ALT_CARTOES = 132
# Visão Operacional com o menu lateral (25/11/2026): os filtros voltam ao cabeçalho, à direita do nome da página.
ALT_FILTROS_VO = 64
Y_FILTROS_VO = Y0 + (ALT_TOPO - ALT_FILTROS_VO) // 2    # 30
Y_CARTOES_VO = Y_CARTOES                                # 120
Y_CORPO_VO = Y_CARTOES_VO + ALT_CARTOES + ESPACO        # 264
ALT_CORPO_VO = Y1 - Y_CORPO_VO                          # 612
LARG_COLUNA = 690                # árvore (nomes longos dos pesos)
LARG_DIREITA = X1 - X0 - ESPACO - LARG_COLUNA   # 630
X_DIREITA = X0 + LARG_COLUNA + ESPACO        # 946
LARG_BOTAO = 148
ALT_SEG_PERIODO = 56
ALT_AGENDA = 220


ENTRADA = {"duracaoEntrada": DURACAO_ENTRADA}


def visuais():
    # Filtros no cabeçalho, alinhados à margem direita: Diretoria | Área | Buscar TAG | Limpar filtros.
    larguras = (176, 176, 228)
    x_seg = X1 - LARG_BOTAO - ESPACO - sum(larguras) - 2 * ESPACO
    segs = []
    for largura in larguras:
        segs.append((x_seg, largura))
        x_seg += largura + ESPACO
    (x_dir, l_dir), (x_area, l_area), (x_tag, l_tag) = segs
    # bloco da direita: período (canto superior direito) › agenda › lista
    x_int, l_int = X_DIREITA + INTERNO, LARG_DIREITA - 2 * INTERNO
    y_agenda = Y_CORPO_VO + INTERNO + ALT_SEG_PERIODO + INTERNO
    y_lista = y_agenda + ALT_AGENDA + INTERNO
    alt_lista = Y1 - INTERNO - y_lista
    lista = topo("a1c0b2a1ad0e5e1a11", PAGINA)
    lista += [
        # Área virtual (REFINARIA do atendimento semanal, sem balança nem peso) só existe na Simulação: aqui fica fora da lista.
        visual("a1c0b2a1ad0e5e1a0103", x_dir, Y_FILTROS_VO, l_dir, ALT_FILTROS_VO, 2, segmentador(coluna(AREA, "Diretoria", "Diretoria")),
               filtros=filtro_visual(AREA, "AreaVirtual", "Não"), alt="Filtrar por diretoria (REDUÇÃO, REFINARIA, PORTO, PAE)"),
        visual("a1c0b2a1ad0e5e1a0104", x_area, Y_FILTROS_VO, l_area, ALT_FILTROS_VO, 3, segmentador(coluna(AREA, "Area", "Área")),
               filtros=filtro_visual(AREA, "AreaVirtual", "Não"), alt="Filtrar por área"),
        # Segmentador "Vínculo dos pesos" (a0106) retirado em 28/10: os pesos agora têm Asset Number próprio.
        visual("a1c0b2a1ad0e5e1a0107", x_tag, Y_FILTROS_VO, l_tag, ALT_FILTROS_VO, 4,
               segmentador(coluna("Busca_Tag", "Tag", "Buscar TAG"), busca=True),
               alt="Buscar por TAG: a TAG de uma balança traz a balança e os pesos dela"),
        # Bloco da direita: período + agenda + lista. O segmentador de período só filtra agenda e lista
        # (visualInteractions NoFilter para cartões e árvore, em main()) — decisão do usuário em 20/10.
        visual("a1c0b2a1ad0e5e1a0110", X_DIREITA, Y_CORPO_VO, LARG_DIREITA, ALT_CORPO_VO, 9, bloco_periodo()),
        # Período da próxima calibração (Dim_Calendario se relaciona com a próxima calibração das fatos).
        visual(SEGMENTADOR_DATA, X1 - INTERNO - 300, Y_CORPO_VO + INTERNO, 300, ALT_SEG_PERIODO, 16,
               segmentador(coluna("Dim_Calendario", "Data", "Próxima calibração entre"), modo="Between"),
               alt="Período da próxima calibração: filtra só a agenda e a lista"),
        # Sem caixa "Incluir desativados" (decisão do usuário em 20/10): a página mostra só o que está nas
        # abas BALANÇAS - GERAL e PESOS - GERAL; sem Opcao_Pesos filtrado, [Total de Pesos] conta só ativos.
        visual("a1c0b2a1ad0e5e1a0108", X1 - LARG_BOTAO, Y_FILTROS_VO + (ALT_FILTROS_VO - 48) // 2, LARG_BOTAO, 48, 8, botao_limpar(),
               alt="Limpar filtros: volta a página ao estado inicial"),
    ]
    # Os 4 cartões são um visual só: o clique num cartão filtra a página por Situacao_Prazo
    # sem zerar os outros cartões (um visual não filtra a si mesmo).
    lista.append(visual(
        CARTOES, X0, Y_CARTOES_VO, X1 - X0, ALT_CARTOES, 10,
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
        ARVORE, X0, Y_CORPO_VO, LARG_COLUNA, ALT_CORPO_VO, 20,
        deneb("arvore-ativos.json", [
            coluna(AREA, "Diretoria", "Diretoria"), coluna(AREA, "Area", "Area"),
            coluna(H, "ChaveBalanca"), coluna(H, "Balanca"), coluna(H, "Peso"),
            coluna(H, "TipoAtivo"), coluna(H, "ChaveAtivo"),
            medida("Ativos no Filtro de Situação", "Ativos"), medida("Situação do Prazo", "Situacao"),
            medida("Próxima Calibração Texto", "ProximaTexto"),
            medida("Última Calibração Texto", "UltimaTexto"),
            coluna(H, "Compartilhada"), coluna(H, "CompartilhadaTexto"), coluna(H, "AssetDescricao"),
            coluna(H, "Rota"), coluna(H, "RotaTexto"), coluna(H, "RotaServicoTexto"),  # rota do peso (01/12/2026)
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
            medida("Rotas na Agenda", "Rotas"), medida("Rotas Atrasadas na Agenda", "RotasAtraso"),  # só na dica (01/12/2026)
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
            coluna(H, "Rota"), coluna(H, "RotaTexto"), coluna(H, "RotaServicoTexto"),  # rota do peso (01/12/2026)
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
PAD_DESCRITOR = 12                                  # padding de cima: centra as 2 linhas de 15 pt em 77 px (validar no Desktop)
LARG_HOME, ALT_HOME = X1 - X0, Y1 - Y_CORPO_HOME   # 1332 x 756
# Geometria da spec home.json (sinais): os botões transparentes usam as mesmas medidas.
GEO_HOME = {
    "espaco": ESPACO_HOME, "heroAltura": 320,
    "botaoX": 48, "botaoY": 236, "botaoL": 300, "botaoA": 52,
    "paineisY": 336, "paineisA": 220,
    "cartoesY": 572, "cartoesA": ALT_HOME - 572,   # 184 com o topo de 27/10 (antes 204)
}


POS_TITULO = (X0 + 290, Y0, 262, ALT_TOPO)          # nome da página (534..796), fora da composição da marca
PAD_NOME_PAGINA = 24
MENU_Y, MENU_PASSO, MENU_ALT = 120, 60, 52          # iguais a deneb/gerar_fundos.py


def topo(prefixo, atual):
    """Assinatura | descritor, nome da página (menos na Início) e os botões transparentes do menu lateral (a página atual não tem botão)."""
    lista = [
        visual(f"{prefixo}01", *POS_LOGO, 0, logo(None if atual == HOME else HOME),
               alt="Assinatura EMPRESAX" if atual == HOME else "Assinatura EMPRESAX — voltar ao início"),
        visual(f"{prefixo}03", *POS_TRACO, 1, traco()),
        visual(f"{prefixo}02", *POS_DESCRITOR, 1, cabecalho()),
    ]
    if atual != HOME:
        lista.append(visual(f"{prefixo}04", *POS_TITULO, 1, texto_topo([TITULOS[atual]], "#123E60", PAD_NOME_PAGINA)))
    for i, (pagina, rotulo, _, _) in enumerate(MENU):
        if pagina != atual:
            lista.append(visual(f"{prefixo}{11 + i:02d}", 12, MENU_Y + i * MENU_PASSO, 188, MENU_ALT, 2 + i, botao_menu(pagina),
                                alt=f"Menu: ir para {rotulo}"))
    return lista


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
                            larg, g["cartoesA"], 31 + i, botao_transparente(pagina), alt=f"Abrir {TITULOS[pagina]}"))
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
        ("Diretoria e Área", "No cabeçalho da Visão Operacional e do Horizonte de Atividades."),
        ("Buscar TAG", "Digite a TAG. A TAG de uma balança traz a balança e os pesos dela."),
        ("Limpar filtros", "Volta a página ao estado inicial: segmentadores e cliques nos visuais."),
        ("Prazos", "Contados a partir da data de referência (hoje). Fonte: planilha CONTROLE AUXILIAR DE "
                   "PLANEJAMENTO, abas BALANÇAS - GERAL e PESOS - GERAL (pesos ativos)."),
        ("Programação semanal", "Escolha a semana em Semana ISO; sem escolha, vale a semana de hoje (Hoje limpa a escolha). Exportar mostra a tabela da semana: "
                                "no menu … da tabela, escolha Exportar dados."),
    ]),
]


# ---------- página Simulação dual: Ideal x Planejado (protótipo prototipos/simulacao-dual/ aprovado em 23/11/2026) ----------
OC = "Atividade_Ocorrencia"
# Valores salvos nos segmentadores de valor único (iguais aos padrões das medidas sem seleção). Sábado 0: 35 HH por semana.
HORIZONTE_PADRAO, TECNICOS_PADRAO, HORAS_UTEIS_PADRAO, HORAS_SABADO_PADRAO = 12, 1, 7, 0
VISAO_PADRAO = "Planejado"
PERIODO_INICIO = "2026-12-14"   # início do período salvo pelo usuário no Desktop (visto em 25/11/2026); None = período vazio
# Parâmetros só como campo de digitar: segmentador de valor único com título + caixa (com ~100 px o Desktop mostra também o
# controle deslizante). 76 px: o usuário aumentou no Desktop em 22/10/2026 porque com 64 px voltava a aparecer só o funil.
ALT_CONTROLES_SIM = 76
Y_SIM = Y_CORPO_HOME + ALT_CONTROLES_SIM + ESPACO   # 208: abaixo da linha de controles (gráfico com 668 px)
LARG_LISTA_SIM = 420                                # 02/12/2026: +20 px para o departamento da WO ao lado do selo (protótipo dicas-wo)
LARG_SIM = LARG_HOME - LARG_LISTA_SIM - ESPACO      # 900
# Diretoria e Área no cabeçalho (à direita do nome da página); linha de controles: Visão | Horizonte | Período | capacidade (3 parâmetros) = 1332
L_VISAO, L_HORIZONTE, L_PERIODO, L_PARAM, L_FILTRO_SIM = 278, 160, 400, 150, 220
L_CAPACIDADE = 3 * L_PARAM + 8
X_VISAO = X0
X_HORIZONTE = X_VISAO + L_VISAO + ESPACO
X_PERIODO = X_HORIZONTE + L_HORIZONTE + ESPACO
X_CAPACIDADE = X_PERIODO + L_PERIODO + ESPACO
X_AREA_SIM = X1 - L_FILTRO_SIM
X_DIR_SIM = X_AREA_SIM - ESPACO - L_FILTRO_SIM


def filtro_salvo(tabela, campo, valor):
    """Seleção salva no segmentador (general.filter): campo = valor (número ou texto)."""
    if isinstance(valor, str):
        literal = "'" + valor.replace("'", "''") + "'"
    elif isinstance(valor, int) and tabela in ("Param_Horizonte", "Param_Tecnicos"):
        literal = f"{valor}L"
    else:
        literal = f"{float(valor):g}D"   # 7D / 0D / 0.5D (como o Desktop grava; "7.0D" não era lido e o segmentador mostrava 0,0)
    return {"filter": {"filter": {
        "Version": 2,
        "From": [{"Name": "p", "Entity": tabela, "Type": 0}],
        "Where": [{"Condition": {"Comparison": {
            "ComparisonKind": 0,
            "Left": {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": campo}},
            "Right": {"Literal": {"Value": literal}}}}}],
    }}}


def segmentador_valor_unico(tabela, campo, nome, valor):
    """Segmentador de valor único (parâmetro what-if) com o valor salvo; 76 px de altura = só título + caixa."""
    v = segmentador(coluna(tabela, campo, nome), modo="Single")
    v["objects"]["general"] = [{"properties": filtro_salvo(tabela, campo, valor)}]
    if tabela == "Param_Horas_Uteis":
        v["objects"]["data"][0]["properties"]["numericStart"] = lit(valor)   # como o Desktop gravou (25/11/2026)
    return v


def filtro_visao():
    """Seleção salva no formato In (o mesmo que o Desktop grava num segmentador de lista)."""
    return {"filter": {"filter": {
        "Version": 2,
        "From": [{"Name": "p", "Entity": "Param_Visao", "Type": 0}],
        "Where": [{"Condition": {"In": {
            "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Visao"}}],
            "Values": [[{"Literal": {"Value": "'" + VISAO_PADRAO + "'"}}]]}}}],
    }}}


def segmentador_visao():
    """Ideal × Planejado: segmentador nativo de 2 valores (lista horizontal, seleção única) sobre a tabela desconectada Param_Visao.
    O valor salvo é Planejado; as medidas tratam 'sem seleção' e 'as duas' também como Planejado ([Visão Selecionada])."""
    v = segmentador(coluna("Param_Visao", "Visao", "Visão"), modo="Basic")
    v["objects"]["general"] = [{"properties": dict(filtro_visao(), orientation=lit(1))}]
    v["objects"]["selection"] = [{"properties": {"singleSelect": lit(True), "selectAllCheckboxEnabled": lit(False)}}]
    return v


def segmentador_periodo():
    """Segmentador de data no modo Entre sobre a tabela de datas própria Param_Periodo (sem relação com nenhuma outra tabela)."""
    v = segmentador(coluna("Param_Periodo", "Data", "Período (só futuro)"), modo="Between")
    if PERIODO_INICIO:
        literal = f"datetime'{PERIODO_INICIO}T00:00:00'"
        v["objects"]["data"][0]["properties"]["startDate"] = {"expr": {"Literal": {"Value": literal}}}
        filtro = filtro_salvo("Param_Periodo", "Data", 0)
        comparacao = filtro["filter"]["filter"]["Where"][0]["Condition"]["Comparison"]
        comparacao["ComparisonKind"] = 2   # maior ou igual
        comparacao["Right"]["Literal"]["Value"] = literal
        v["objects"]["general"] = [{"properties": filtro}]
    return v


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


def visuais_simulacao():
    lista = topo("a1c0b2a1ad0e5e1a40", SIMULACAO)
    l_param = L_PARAM                                     # 3 parâmetros dentro do bloco (4 px de borda de cada lado)
    lista += [
        visual("a1c0b2a1ad0e5e1a4020", X_VISAO, Y_CORPO_HOME, L_VISAO, ALT_CONTROLES_SIM, 8, segmentador_visao(),
               alt="Horizonte de Atividades, visão: Ideal (grade da Quasar, sem olhar as WOs) ou Planejado (WOs do eAM mais o que falta lançar)"),
        visual("a1c0b2a1ad0e5e1a4021", X_HORIZONTE, Y_CORPO_HOME, L_HORIZONTE, ALT_CONTROLES_SIM, 10,
               segmentador_valor_unico("Param_Horizonte", "Semanas", "Horizonte (semanas)", HORIZONTE_PADRAO),
               alt="Horizonte em semanas, de 1 a 52, a partir da data de referência; ignorado quando há período"),
        visual("a1c0b2a1ad0e5e1a4028", X_PERIODO, Y_CORPO_HOME, L_PERIODO, ALT_CONTROLES_SIM, 11, segmentador_periodo(),
               alt="Período opcional (de, até), só do futuro: substitui o horizonte e vale em semanas ISO inteiras"),
        visual("a1c0b2a1ad0e5e1a4024", X_CAPACIDADE, Y_CORPO_HOME, L_CAPACIDADE, ALT_CONTROLES_SIM, 9, bloco_capacidade()),
    ]
    for i, (tabela, campo, nome, valor, alt) in enumerate([
            ("Param_Tecnicos", "Tecnicos", "Técnicos", TECNICOS_PADRAO, "Número de técnicos do horizonte, de 1 a 10"),
            ("Param_Horas_Uteis", "Horas", "Horas seg–sex", HORAS_UTEIS_PADRAO, "Horas por dia de segunda a sexta, de 0 a 12"),
            ("Param_Horas_Sabado", "Horas", "Horas sábado", HORAS_SABADO_PADRAO, "Horas no sábado, de 0 a 12 (domingo não conta)")]):
        lista.append(visual(f"a1c0b2a1ad0e5e1a40{25 + i}", X_CAPACIDADE + 4 + i * l_param, Y_CORPO_HOME, l_param, ALT_CONTROLES_SIM, 13 + i,
                            sem_fundo(segmentador_valor_unico(tabela, campo, nome, valor)), alt=alt))
    lista += [
        # Na Simulação a Área REFINARIA (atendimento semanal) aparece: sem o filtro AreaVirtual da Visão Operacional.
        visual("a1c0b2a1ad0e5e1a4022", X_DIR_SIM, Y0, L_FILTRO_SIM, ALT_CONTROLES_SIM, 16,
               segmentador(coluna(AREA, "Diretoria", "Diretoria")),
               alt="Filtrar por diretoria; na Simulação a diretoria REFINARIA inclui o atendimento semanal"),
        visual("a1c0b2a1ad0e5e1a4023", X_AREA_SIM, Y0, L_FILTRO_SIM, ALT_CONTROLES_SIM, 17,
               segmentador(coluna(AREA, "Area", "Área")),
               alt="Filtrar por área; REFINARIA (atendimento semanal) aparece aqui"),
        # Resumo + demanda × capacidade por semana (empilhada por periodicidade); o clique numa semana filtra a lista.
        visual("a1c0b2a1ad0e5e1a4031", X0, Y_SIM, LARG_SIM, Y1 - Y_SIM, 20,
               deneb("simulacao.json", [
                   coluna(OC, "SemanaISO", "Semana"), coluna(OC, "SemanaISOOrdem", "Ordem"),
                   coluna(OC, "PeriodicidadeDias", "Per"), coluna(OC, "Origem", "Origem"),
                   medida("Visão Selecionada", "VisaoSel"),
                   medida("HH no Horizonte", "HH"), medida("HH Atrasado", "HHAtraso"),
                   medida("Ocorrências no Horizonte", "Ocorr"), medida("Atividades Atrasadas", "Atras"),
                   medida("Horizonte (Semanas)", "Semanas"), medida("Data de Referência", "Ref"),
                   medida("Início da Análise", "Ini"), medida("Fim da Análise", "Fim"), medida("Técnicos", "Tecnicos"),
                   medida("Horas Seg-Sex", "HorasUteis"), medida("Horas Sábado", "HorasSabado"),
                   medida("Aviso da Simulação", "Aviso"), medida("TAGs com WO Reagendada", "Reag"),
                   medida("WOs Reagendadas", "WOReag"), medida("Cobertura de WO", "Cobertura"),
                   medida("HH Lançado (WO)", "HHWO"), medida("HH da Grade", "HHGrade"),
                   medida("Data da Extração eAM", "Extracao"),
               ], ENTRADA),
               conteiner(borda=False, fundo=False),
               alt="A demanda de HH cabe na capacidade? Resumo com demanda, capacidade, folga e cobertura de WO, e gráfico de demanda "
                   "por semana empilhada por periodicidade (WO do eAM e a lançar no Planejado) com a linha de capacidade e a folga; "
                   "coluna Atrasadas e alertas quando houver. Clique numa semana para ver o resumo e filtrar a lista."),
        visual("a1c0b2a1ad0e5e1a4032", X1 - LARG_LISTA_SIM, Y_SIM, LARG_LISTA_SIM, Y1 - Y_SIM, 21,
               deneb("simulacao-lista.json", [
                   coluna(OC, "Data"), coluna(OC, "AssetNumber"), coluna(OC, "TagAtivo"),
                   coluna(OC, "PeriodicidadeDias", "Per"), coluna(OC, "Origem"), coluna(OC, "WorkOrder"),
                   # dica da linha (protótipo dicas-wo, 02/12/2026): colunas que dependem só da atividade ou da WO (nenhuma linha nova)
                   coluna(OC, "StatusWO"), coluna(OC, "Visao"), coluna(OC, "Pessoas"), coluna(OC, "DescricaoLegivel"),
                   coluna(OC, "Localizacao"), coluna(OC, "DepartamentoWO"), coluna(OC, "HorarioWO"),
                   coluna(AREA, "Area", "Area"), coluna(AREA, "Diretoria", "Diretoria"),
                   medida("Visão Selecionada", "VisaoSel"),
                   medida("HH no Horizonte", "HH"), medida("HH Atrasado", "HHAtraso"),
                   medida("Dias até a Ocorrência", "Dias"), medida("Filtro de Semana Ativo", "Filtro"),
                   medida("Técnicos (Linha)", "TecnicosL"), medida("Horas Seg-Sex (Linha)", "HorasUteisL"),
                   medida("Horas Sábado (Linha)", "HorasSabadoL"), medida("Início da Análise (Linha)", "IniL"),
                   medida("Fim da Análise (Linha)", "FimL"), medida("TAGs com WO Reagendada", "Reag"),
               ], ENTRADA),
               conteiner(),
               alt="Lista das ocorrências: atrasadas no topo, depois por semana, com TAG, dia, periodicidade, diretoria, HH e a origem "
                   "(WO nº com o departamento da WO, a lançar, sem WO ou reagendada); a dica de cada linha traz os dados da WO."),
    ]
    return lista


# ---------- página Atividades eAM (protótipo prototipos/atividades-eam/ aprovado em 23/11/2026) ----------
AT = "Dim_Atividade_eAM"
WO = "Fato_WO"
BUSCA_AT = "Busca_Atividade"
# Geometria do protótipo: faixa de KPIs (100 px) e três colunas — distribuição (276) | configuração e conferência (376) |
# lista pesquisável (656) —, todas começando em y = 232 e terminando em 876 (margem inferior).
Y_EAM = Y_CORPO_HOME                       # 120
ALT_KPIS_EAM = 100
Y_COL_EAM = Y_EAM + ALT_KPIS_EAM + ESPACO  # 232
COL_A, COL_B, COL_C = 276, 376, 656
X_B = X0 + COL_A + ESPACO                  # 532
X_C = X_B + COL_B + ESPACO                 # 920
# Ids dos visuais da página (prefixo do topo: a1c0b2a1ad0e5e1a50; menu = ...511 a ...515).
EAM_KPIS, EAM_PER, EAM_DIR, EAM_MESES = "a1c0b2a1ad0e5e1a5020", "a1c0b2a1ad0e5e1a5021", "a1c0b2a1ad0e5e1a5022", "a1c0b2a1ad0e5e1a5023"
EAM_CONFIG, EAM_CONFERIR, EAM_LISTA, EAM_BUSCA = "a1c0b2a1ad0e5e1a5024", "a1c0b2a1ad0e5e1a5025", "a1c0b2a1ad0e5e1a5026", "a1c0b2a1ad0e5e1a5027"


def cartao_texto(campo, nome=None):
    """Cartão nativo com uma medida de texto (carimbo "Dados do eAM de dd/mm/aaaa"), sem título nem fundo."""
    return {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [medida(campo, nome)]}}},
        "objects": {
            "labels": [{"properties": {"color": cor("#566978"), "fontFamily": lit("Arial"), "fontSize": lit(10.5)}}],
            "categoryLabels": [{"properties": {"show": lit(False)}}],
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit(False)}}],
            "background": [{"properties": {"show": lit(False)}}],
            "border": [{"properties": {"show": lit(False)}}],
            "dropShadow": [{"properties": {"show": lit(False)}}],
            "padding": [{"properties": {k: lit(0) for k in ("top", "bottom", "left", "right")}}],
        },
        "drillFilterOtherVisuals": True,
    }


def interacoes_eam():
    """Configuração padrão e Para conferir são o retrato do cadastro: não recebem filtro de nenhum visual (nem um do outro)."""
    fontes = [EAM_KPIS, EAM_PER, EAM_DIR, EAM_MESES, EAM_LISTA, EAM_BUSCA]
    alvos = [EAM_CONFIG, EAM_CONFERIR]
    return ([{"source": f, "target": t, "type": "NoFilter"} for t in alvos for f in fontes]
            + [{"source": EAM_CONFIG, "target": EAM_CONFERIR, "type": "NoFilter"},
               {"source": EAM_CONFERIR, "target": EAM_CONFIG, "type": "NoFilter"}])


def visuais_atividades_eam():
    lista = topo("a1c0b2a1ad0e5e1a50", EAM)
    # Carimbo da extração: no cabeçalho, à direita.
    lista.append(visual("a1c0b2a1ad0e5e1a5028", X1 - 264, 40, 264, 44, 1, cartao_texto("Texto da Extração eAM"),
                        alt="Data da extração dos dados do eAM"))
    # Faixa de 6 KPIs (Deneb, 1 linha): responde aos filtros dos gráficos, da busca e da lista.
    lista.append(visual(
        EAM_KPIS, X0, Y_EAM, LARG_HOME, ALT_KPIS_EAM, 8,
        deneb("eam-kpis.json", [
            medida("Atividades eAM", "Atividades"), medida("Tipos de Atividade (Texto)", "Tipos"),
            medida("WOs eAM", "WOs"), medida("Atividades com WO", "ComWO"),
            medida("HH por Ciclo", "HHCiclo"), medida("Ciclos Extras", "CiclosExtras"),
            medida("Atividades com Ciclo Extra", "AtivExtras"), medida("Pesos nas Rotas", "PesosRotas"),
            medida("Atividades de Rota", "Rotas"),
        ], ENTRADA),
        conteiner(borda=False, fundo=False),
        alt="Indicadores das atividades do eAM: atividades (com a divisão por tipo), ordens de serviço, cobertura de WO, "
            "HH por ciclo, WOs de 2º+ ciclo e pesos nas rotas.",
    ))
    # Coluna A: como as atividades se distribuem (três Deneb clicáveis).
    lista.append(visual(
        EAM_PER, X0, Y_COL_EAM, COL_A, 200, 10,
        deneb("eam-periodicidade.json", [
            coluna(AT, "PeriodicidadeDias", "Per"), medida("Atividades eAM", "Atividades"),
            medida("Tipos de Atividade (Texto)", "Tipos"), medida("HH por Ciclo", "HH"),
        ], ENTRADA),
        conteiner(),
        alt="Atividades por periodicidade do eAM (semanal, trimestral, semestral e anual). Clique numa barra para filtrar a página.",
    ))
    lista.append(visual(
        EAM_DIR, X0, Y_COL_EAM + 200 + ESPACO, COL_A, 200, 11,
        deneb("eam-diretoria.json", [
            coluna(AT, "DiretoriaCodigo", "Dir"), medida("Atividades eAM", "Atividades"),
            medida("Tipos de Atividade (Texto)", "Tipos"), medida("HH por Ciclo", "HH"),
        ], ENTRADA),
        conteiner(),
        alt="Atividades por diretoria, pela sigla do código da atividade. Clique numa barra para filtrar a página.",
    ))
    lista.append(visual(
        EAM_MESES, X0, Y1 - 220, COL_A, 220, 12,
        deneb("eam-meses.json", [
            coluna(AT, "MesProximo", "Mes"), coluna(AT, "MesProximoOrdem", "Ordem"),
            medida("Atividades eAM", "Atividades"), medida("Tipos de Atividade (Texto)", "Tipos"),
        ], ENTRADA),
        conteiner(),
        alt="Atividades por mês da próxima execução, com os meses sem atividade como lacuna. Clique numa coluna para filtrar a página.",
    ))
    # Coluna B: configuração padrão e pontos para conferir (retrato do cadastro: não recebem filtro).
    lista.append(visual(
        EAM_CONFIG, X_B, Y_COL_EAM, COL_B, 440, 13,
        deneb("eam-config.json", [
            coluna(AT, "Atividade"), coluna(AT, "Recurso"), coluna(AT, "DepartamentoAtribuido", "Dept"),
            coluna(AT, "OperacaoSeq", "Op"), coluna(AT, "SeqRecurso", "Seq"), coluna(AT, "Pessoas"),
            coluna(AT, "ScheduleAtivo", "Sched"), coluna(AT, "StatusQuasar", "StatusQ"),
            coluna(AT, "CriadoPor", "Criador"), coluna(AT, "CriacaoAtividade", "Criada"),
            medida("WOs eAM", "WOs"),
            medida("Atividades com Tipo de WO Fora do Padrão", "ForaTipoA"),
            medida("Atividades com Departamento de WO Fora do Padrão", "ForaDeptA"),
            medida("WOs com Tipo Fora do Padrão", "ForaTipoW"),
            medida("WOs com Departamento Fora do Padrão", "ForaDeptW"),
            medida("TAGs com Tipo de WO Fora do Padrão", "TagsTipo"),
            medida("TAGs com Departamento de WO Fora do Padrão", "TagsDept"),
            medida("Tipo de WO Padrão", "TipoPad"), medida("Departamento de WO Padrão", "DeptPad"),
        ], ENTRADA),
        conteiner(),
        alt="Configuração padrão das atividades e das WOs no eAM: o que se repete em todas e as exceções de tipo e departamento. "
            "Clique numa exceção para ver as atividades na lista.",
    ))
    lista.append(visual(
        EAM_CONFERIR, X_B, Y1 - 192, COL_B, 192, 14,
        deneb("eam-conferir.json", [
            coluna(AT, "Atividade"), coluna(AT, "TipoAtivo"),
            medida("Atividades sem Dt Último Serviço", "SemUltimo"),
            medida("Atividades com Duplicata Z26", "ComDup"),
            medida("Duplicatas Z26 no Escopo", "DupEscopo"),
            medida("Duplicatas Z26 Abertas", "DupAbertas"),
            medida("Duplicatas Z26 Fora do Escopo", "DupFora"),
            medida("TAGs com Duplicata Z26", "DupTags"),
            medida("WOs da Semanal", "WOsSem"), medida("Última WO da Semanal", "UltSem"),
            medida("Próxima WO da Semanal Esperada", "ProxSem"),
        ], ENTRADA),
        conteiner(),
        alt="Pontos para conferir no eAM: atendimento semanal sem WO, duplicatas abertas do Z26 e última execução vazia. "
            "Clique num ponto para ver as atividades envolvidas.",
    ))
    # Coluna C: lista + detalhe da atividade, com a busca nativa por cima do cabeçalho.
    lista.append(visual(
        EAM_LISTA, X_C, Y_COL_EAM, COL_C, Y1 - Y_COL_EAM, 20,
        deneb("eam-lista.json", [
            coluna(AT, "Atividade"), coluna(AT, "RotuloCurto", "Rotulo"), coluna(AT, "RotuloAtividade", "RotuloL"),
            coluna(AT, "AssetNumber", "Asset"), coluna(AT, "PeriodicidadeDias", "Per"), coluna(AT, "HH"),
            coluna(AT, "Pessoas"), coluna(AT, "ProximoServico", "Prox"), coluna(AT, "PesosNaRota", "Pesos"),
            coluna(AT, "TipoAtivo", "Tipo"), coluna(AT, "DiretoriaCodigo", "Dir"),
            coluna(AT, "DescricaoAtividade", "Desc"),
            coluna(WO, "WorkOrder", "WO"), coluna(WO, "Atividade", "WOAtiv"), coluna(WO, "SchedInicio", "WOSched"),
            coluna(WO, "Status", "WOStatus"), coluna(WO, "TipoWO", "WOTipo"),
            coluna(WO, "DepartamentoWO", "WODept"), coluna(WO, "Ciclo", "WOCiclo"),
            coluna(WO, "CicloNumero", "WOCicloN"), coluna(WO, "CicloExtra", "WOExtra"),
            coluna(WO, "HHEstimado", "WOHH"),
            medida("WOs eAM", "WOsM"), medida("Tipo de WO Padrão", "TipoPad"),
            medida("Departamento de WO Padrão", "DeptPad"),
        ], ENTRADA),
        conteiner(),
        alt="Lista das atividades do eAM por próxima execução, com código, intervalo, HH, próxima execução e WOs. "
            "Clique numa linha para ver o detalhe e as WOs lançadas.",
    ))
    lista.append(visual(
        EAM_BUSCA, X1 - 12 - 264, Y_COL_EAM + 12, 264, 48, 21,
        segmentador(coluna(BUSCA_AT, "Termo", "Buscar código, TAG ou WO"), busca=True),
        alt="Buscar atividade pelo código do eAM, TAG, rota, descrição ou número da WO",
    ))
    return lista


# ---------- página Programação semanal (protótipo prototipos/v3-programacao/ aprovado em 25/11/2026) ----------
# A semana vem do segmentador nativo Param_Semana[Semana] (sem seleção = semana de hoje): clicar num visual não a desfaz. A tabela de
# exportação fica nesta mesma página, alternada com a grade por dois indicadores que guardam só a visibilidade. Visão/Diretoria/Área NÃO
# sincronizam com o Horizonte (lá convivem com horizonte, período e parâmetros próprios).
PG = "a1c0b2a1ad0e5e1a60"
PG_VISAO, PG_DIR, PG_AREA, PG_TEXTO, PG_SEMANA, PG_HOJE = PG + "21", PG + "22", PG + "23", PG + "24", PG + "25", PG + "26"
PG_GRADE, PG_EXPORTAR, PG_VOLTAR, PG_INSTRUCAO, PG_TABELA = PG + "30", PG + "31", PG + "32", PG + "33", PG + "34"
IND_TABELA, IND_GRADE, IND_HOJE = "a1c0b2a1ad0e5e1a6e01", "a1c0b2a1ad0e5e1a6e02", "a1c0b2a1ad0e5e1a6e03"   # indicadores "Programação: ..."
PG_ALTERNADOS = {PG_GRADE: "grade", PG_EXPORTAR: "grade", PG_VOLTAR: "tabela", PG_INSTRUCAO: "tabela", PG_TABELA: "tabela"}
ALT_INSTRUCAO = 48


def botao_indicador(rotulo, indicador, cheio):
    fundo, fonte = (AZUL, "#FFFFFF") if cheio else ("#FFFFFF", AZUL)
    passa = "#004A8C" if cheio else FUNDO_BLOCO
    letra = {"text": lit(rotulo), "fontColor": cor(fonte), "fontFamily": lit("Arial"), "fontSize": lit(12), "bold": lit(True)}
    return {
        "visualType": "actionButton",
        "objects": {
            "icon": [{"properties": {"show": lit(False)}}] + estados(default={"shapeType": lit("blank")}),
            "text": [{"properties": {"show": lit(True)}}] + estados(default=letra, hover=letra, selected=letra),
            "fill": [{"properties": {"show": lit(True)}}] + estados(
                default={"fillColor": cor(fundo), "transparency": lit(0)}, hover={"fillColor": cor(passa), "transparency": lit(0)}),
            "outline": [{"properties": {"show": lit(True)}}] + estados(default={"lineColor": cor(AZUL), "weight": lit(1)}),
            "shape": forma(RAIO_BOTAO),
        },
        "visualContainerObjects": {
            "visualLink": [{"properties": {"show": lit(True), "type": lit("Bookmark"), "bookmark": lit(indicador), "tooltip": lit(rotulo)}}],
            "title": [{"properties": {"show": lit(False)}}],
        },
        "drillFilterOtherVisuals": True,
    }


def instrucao_exportar():
    def run(valor, negrito=False):
        estilo = {"fontFamily": "Arial", "fontSize": "12pt", "color": "#163247"}
        if negrito:
            estilo["fontWeight"] = "bold"
        return {"value": valor, "textStyle": estilo}
    return {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [
            run("Passe o mouse sobre a tabela e use "), run("… › Exportar dados", True), run(" (.xlsx). Depois, "), run("Voltar à grade", True),
            run(".")]}]}}]},
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit(False)}}],
            "background": [{"properties": {"show": lit(True), "color": cor(FUNDO_BLOCO), "transparency": lit(0)}}],
            "border": [{"properties": {"show": lit(True), "color": cor("#C5D8EA"), "radius": lit(RAIO_CARTAO)}}],
            "dropShadow": [{"properties": {"show": lit(False)}}],
            "padding": [{"properties": {"top": lit(12), "left": lit(16), "bottom": lit(0), "right": lit(8)}}],
        },
        "drillFilterOtherVisuals": True,
    }


def tabela_exportar():
    """Tabela nativa da exportação. Sem código da atividade: (número do ativo, descrição) é único nas 95 atividades, então com Data e WO cada
    linha é uma ocorrência (conferido em 25/11/2026 sobre a extração de 23/11)."""
    colunas = [coluna(OC, "WorkOrder", "WO"), coluna(OC, "DepartamentoWO", "Departamento da WO"),
               coluna(OC, "AssetNumber", "Número do ativo"), coluna(AREA, "Area", "Área"),
               coluna(AREA, "Diretoria", "Diretoria"), coluna(OC, "Recurso", "Recurso"), coluna(AT, "DescricaoAtividade", "Descrição"),
               coluna(OC, "Data", "Data"), coluna(OC, "SemanaISO", "Semana ISO"), medida("HH da Semana", "HH"),
               medida("Situação da Ocorrência", "Origem/situação")]
    larguras = [88, 136, 206, 136, 108, 92, 188, 92, 96, 52, 132]   # 1326; departamento (02/12/2026) tirou 136 px da descrição
    return {
        "visualType": "tableEx",
        "query": {
            "queryState": {"Values": {"projections": colunas}},
            "sortDefinition": {"sort": [{"field": next(c for c in colunas if c["queryRef"] == OC + ".Data")["field"], "direction": "Ascending"}]},
        },
        "objects": {
            "total": [{"properties": {"totals": lit(False)}}],
            "columnHeaders": [{"properties": {"fontFamily": lit("Arial"), "fontSize": lit(10.5), "bold": lit(True), "fontColor": cor("#123E60"),
                                              "backColor": cor(FUNDO_BLOCO), "autoSizeColumnWidth": lit(False)}}],
            "values": [{"properties": {"fontFamily": lit("Arial"), "fontSize": lit(10.5), "fontColorPrimary": cor("#163247"),
                                       "fontColorSecondary": cor("#163247"), "backColorPrimary": cor("#FFFFFF"),
                                       "backColorSecondary": cor("#FFFFFF"), "wordWrap": lit(False)}}],
            "columnWidth": [{"properties": {"value": lit(larg)}, "selector": {"metadata": c["queryRef"]}}
                            for c, larg in zip(colunas, larguras)],
        },
        "drillFilterOtherVisuals": True,
    }


def interacoes_programacao():
    """Clicar numa linha da tabela não mexe na grade (mesmo oculta), no texto nem nos segmentadores. Os segmentadores sempre filtram; a grade não
    seleciona (enableSelection falso): nenhuma outra entrada é necessária."""
    return [{"source": PG_TABELA, "target": t, "type": "NoFilter"} for t in (PG_SEMANA, PG_VISAO, PG_DIR, PG_AREA, PG_TEXTO, PG_GRADE)]


def segmentador_semana():
    """Lista suspensa com pesquisa sobre Param_Semana[Semana], sem seleção salva (= semana de hoje). Sem strictSingleSelect: ela obrigaria uma
    semana marcada; singleSelect = um clique troca de semana (várias só com Ctrl)."""
    v = segmentador(coluna("Param_Semana", "Semana", "Semana ISO"), busca=True)
    v["objects"]["selection"] = [{"properties": {"singleSelect": lit(True), "selectAllCheckboxEnabled": lit(False)}}]
    return v


def visuais_programacao():
    lista = topo(PG, PROGRAMACAO)
    y, h = Y_CORPO_HOME, ALT_CONTROLES_SIM          # 120, 76
    l_semana, l_hoje, l_visao, l_filtro, l_botao = 268, 76, 220, 140, 148
    x_visao = X0 + l_semana + ESPACO + l_hoje + ESPACO
    x_dir = x_visao + l_visao + ESPACO
    x_area = x_dir + l_filtro + ESPACO
    x_botao = x_area + l_filtro + ESPACO
    x_texto = x_botao + l_botao + ESPACO
    cartao = cartao_texto("Texto da Exportação")
    cartao["objects"]["wordWrap"] = [{"properties": {"show": lit(True)}}]
    lista += [
        visual(PG_SEMANA, X0, y, l_semana, h, 9, segmentador_semana(),
               alt="Semana ISO da programação; sem escolha, a semana de hoje"),
        visual(PG_HOJE, X0 + l_semana + ESPACO, y + 24, l_hoje, 44, 10, botao_indicador("Hoje", IND_HOJE, False),
               alt="Hoje: limpa a semana escolhida e volta para a semana de hoje"),
        visual(PG_VISAO, x_visao, y, l_visao, h, 11, segmentador_visao(),
               alt="Programação semanal, visão: Ideal (grade da Quasar) ou Planejado (WOs do eAM mais o que falta lançar)"),
        visual(PG_DIR, x_dir, y, l_filtro, h, 12, segmentador(coluna(AREA, "Diretoria", "Diretoria")),
               alt="Programação semanal: filtrar por diretoria"),
        visual(PG_AREA, x_area, y, l_filtro, h, 13, segmentador(coluna(AREA, "Area", "Área")),
               alt="Programação semanal: filtrar por área; REFINARIA (atendimento semanal) aparece aqui"),
        visual(PG_EXPORTAR, x_botao, y + 24, l_botao, 44, 14, botao_indicador("Exportar", IND_TABELA, True),
               alt="Exportar: mostra a tabela da semana para usar Exportar dados"),
        visual(PG_VOLTAR, x_botao, y + 24, l_botao, 44, 15, botao_indicador("Voltar à grade", IND_GRADE, False),
               alt="Voltar à grade da semana", oculto=True),
        visual(PG_TEXTO, x_texto, y, X1 - x_texto, h, 16, cartao,
               alt="O que será exportado: semana, visão, filtros, linhas e HH"),
        visual(PG_GRADE, X0, Y_SIM, LARG_HOME, Y1 - Y_SIM, 20,
               deneb("programacao-semanal.json", [
                   coluna(OC, "Atividade"), coluna(OC, "AssetNumber", "Asset"), coluna(OC, "TagAtivo", "Tag"), coluna(OC, "Recurso"),
                   coluna(OC, "PeriodicidadeDias", "Per"), coluna(OC, "Origem"), coluna(OC, "WorkOrder", "WO"), coluna(OC, "StatusWO", "Status"),
                   coluna(OC, "Data"),
                   # dica da linha e departamento da WO (protótipo dicas-wo, 02/12/2026): só colunas de Atividade_Ocorrencia
                   coluna(OC, "Visao"), coluna(OC, "Pessoas"), coluna(OC, "DescricaoLegivel"), coluna(OC, "Localizacao"),
                   coluna(OC, "DepartamentoWO"), coluna(OC, "HorarioWO"),
                   medida("HH da Semana", "HH"), medida("Situação da Ocorrência", "Situacao"), medida("Ocorrência Atrasada", "Atras"),
                   medida("Área da Ocorrência", "Area"), medida("Diretoria da Ocorrência", "Dir"), medida("Descrição da Atividade", "Desc"),
                   medida("Início da Semana Ativa (Linha)", "IniL"), medida("Total da Semana (HH)", "Total"),
                   medida("Capacidade da Semana Ativa (HH)", "Cap"), medida("Capacidade do Dia Útil (HH)", "CapU"),
                   medida("Capacidade do Sábado (HH)", "CapS"), medida("Atrasadas em Outras Semanas", "AtrFora"),
                   medida("HH Atrasado em Outras Semanas", "HHFora"),
                   medida("Semana da Atrasada Mais Antiga", "AtrSem"), medida("Próxima Semana com Atividades", "Prox"),
               ], ENTRADA, selecao=False),
               conteiner(),
               alt="Programação da semana: uma linha por serviço com WO (e o departamento da WO), número do ativo, área, recurso, descrição e data, e a barra com o HH no "
                   "dia, de segunda a sábado; rodapé com total e capacidade por dia."),
        visual(PG_INSTRUCAO, X0, Y_SIM, LARG_HOME, ALT_INSTRUCAO, 21, instrucao_exportar(), oculto=True),
        visual(PG_TABELA, X0, Y_SIM + ALT_INSTRUCAO + ESPACO, LARG_HOME, Y1 - Y_SIM - ALT_INSTRUCAO - ESPACO, 22, tabela_exportar(),
               conteiner(), alt="Tabela da semana para exportar: WO, departamento da WO, ativo, área, diretoria, recurso, descrição, data, semana, HH e situação",
               oculto=True),
    ]
    return lista


def grava_indicadores_exportar():
    """Exportação: 2 indicadores só de visibilidade (suppressData), restritos aos 5 visuais alternados; se já existem, ficam como o Desktop
    salvou. Hoje: indicador só de dados do segmentador de semana, sem seleção (não mexe em Visão, Diretoria, Área nem na página ativa)."""
    pasta = DEFINICAO / "bookmarks"
    tipos = {v["name"]: v["visual"]["visualType"] for v in visuais_programacao()}
    for nome, titulo, mostra in ((IND_TABELA, "Programação: tabela para exportar", "tabela"), (IND_GRADE, "Programação: grade da semana", "grade")):
        if (pasta / f"{nome}.bookmark.json").exists():
            continue
        conteineres = {}
        for vid, grupo in PG_ALTERNADOS.items():
            unico = {"visualType": tipos[vid], "objects": {}}
            if grupo != mostra:
                unico["display"] = {"mode": "hidden"}
            conteineres[vid] = {"singleVisual": unico}
        grava(pasta / f"{nome}.bookmark.json", {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmark/2.1.0/schema.json",
            "displayName": titulo,
            "name": nome,
            "options": {"applyOnlyToTargetVisuals": True, "targetVisualNames": list(PG_ALTERNADOS), "suppressData": True,
                        "suppressActiveSection": True},
            "explorationState": {"version": "1.0", "activeSection": PROGRAMACAO,
                                 "sections": {PROGRAMACAO: {"visualContainers": conteineres}}},
        })
    campo = coluna("Param_Semana", "Semana")["field"]
    grava(pasta / f"{IND_HOJE}.bookmark.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmark/2.1.0/schema.json",
        "displayName": "Programação: semana de hoje",
        "name": IND_HOJE,
        "options": {"applyOnlyToTargetVisuals": True, "targetVisualNames": [PG_SEMANA], "suppressActiveSection": True, "suppressDisplay": True},
        "explorationState": {"version": "1.0", "activeSection": PROGRAMACAO, "sections": {PROGRAMACAO: {"visualContainers": {PG_SEMANA: {
            "filters": {"byExpr": [{"name": "filtro_semana", "type": "Categorical", "expression": campo, "howCreated": 0}]},
            "singleVisual": {"visualType": "slicer",
                             "objects": {"merge": {"data": [{"properties": {"mode": lit("Dropdown")}}]},
                                         "remove": [{"object": "general", "property": "filter"}]},
                             "activeProjections": {"Values": [campo]}}}}}}},
    })
    indice = json.loads((pasta / "bookmarks.json").read_text(encoding="utf-8"))
    for nome in (IND_TABELA, IND_GRADE, IND_HOJE):
        if not any(x.get("name") == nome for x in indice["items"]):
            indice["items"].append({"name": nome})
    grava(pasta / "bookmarks.json", indice)


def visuais_ajuda():
    lista = topo("a1c0b2a1ad0e5e1a20", AJUDA)
    n = len(AJUDA_COLUNAS)
    larg = (LARG_HOME - (n - 1) * ESPACO_HOME) / n
    for i, (titulo, itens) in enumerate(AJUDA_COLUNAS):
        lista.append(visual(f"a1c0b2a1ad0e5e1a20{21 + i}", X0 + i * (larg + ESPACO_HOME), Y_CORPO_HOME, larg, ALT_HOME,
                            10 + i, texto_ajuda(titulo, itens)))
    return lista


# ---------- página Certificados (protótipo prototipos/certificados/ aprovado em 05/12/2026) ----------
# Situação = a da Visão Operacional (PRÓX. CALIBRAÇÃO da planilha, 30 dias); o certificado é o documento (nº, tipo, data, PDF) e a faixa de baixo
# confere "pendente de arquivar". Lista e 3 cartões em Deneb (lista filtrada por [Unidade no Filtro] não vazio); busca em Busca_Certificado.
CT = "a1c0b2a1ad0e5e1a70"
CT_DIR, CT_AREA, CT_BUSCA, CT_LIMPAR = CT + "21", CT + "22", CT + "23", CT + "24"
CT_CARTOES, CT_LISTA = CT + "30", CT + "31"
CT_FAIXA, CT_PEND, CT_AVISO, CT_ARQUIVO = CT + "40", CT + "41", CT + "42", CT + "43"
CT_ARQ_COMPLETAR, CT_ULTIMO = CT + "44", CT + "45"      # faixa Conferência: 3 números e o carimbo do último certificado (protótipo)
ALT_FAIXA_CT = 44
Y_LISTA_CT = Y_CARTOES + ALT_CARTOES + ESPACO                     # 264
Y_FAIXA_CT = Y1 - ALT_FAIXA_CT                                    # 832
ALT_LISTA_CT = Y_FAIXA_CT - ESPACO - Y_LISTA_CT                   # 556


def filtro_medida_nao_vazia(campo):
    """Filtro de visual "a medida não é vazia" (o que o Desktop grava em Filtros › é não vazio)."""
    ref = {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": campo}}
    return {"filters": [{
        "name": "filtro_unidade", "field": ref, "type": "Advanced",
        "filter": {"Version": 2, "From": [{"Name": "m", "Entity": "_Medidas", "Type": 0}],
                   "Where": [{"Condition": {"Not": {"Expression": {"Comparison": {
                       "ComparisonKind": 0,
                       "Left": {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": campo}},
                       "Right": {"Literal": {"Value": "null"}}}}}}}]},
    }]}


def cor_pela_medida(campo_cor):
    """Formatação condicional "Valor do campo": a cor do texto vem de uma medida."""
    return {"solid": {"color": {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": campo_cor}}}}}


def tabela_certificados():
    # Colunas, rótulos e larguras do protótipo (COLS em prototipos/certificados/app.js; "Descrição" fica com o que sobra, 106 px).
    colunas = [
        (coluna(H, "Unidade", "Ativo"), 176), (coluna(H, "UnidadeDescricao", "Descrição"), 106),
        (medida("Ativos no Escopo dos Certificados", "Ativos"), 56), (medida("Última Calibração", "Últ. calibração"), 126),
        (medida("Próxima Calibração", "Próx. calibração"), 134), (medida("Dias até a Calibração", "Dias"), 52),
        (medida("Situação da Unidade", "Situação"), 124), (medida("Nº do Último Certificado", "Nº certificado"), 118),
        (medida("Tipo do Último Certificado", "Tipo"), 150), (medida("Data do Último Certificado", "Calibrado em"), 108),
        (medida("Conferência (Texto)", "Arquivamento"), 108), (medida("Link do Último Certificado", "PDF"), 50),
    ]
    projecoes = [c for c, _ in colunas]
    ref = lambda campo: next(c for c in projecoes if c["queryRef"].endswith("." + campo))
    def seletor(c):
        return {"metadata": c["queryRef"]}
    letra = {"fontFamily": lit("Arial"), "fontSize": lit(10.5)}
    return {
        "visualType": "tableEx",
        "query": {
            "queryState": {"Values": {"projections": projecoes}},
            # próximas calibrações primeiro (vencidos no topo), como a lista da Visão Operacional
            "sortDefinition": {"sort": [{"field": ref("Dias até a Calibração")["field"], "direction": "Ascending"}], "isDefaultSort": True},
        },
        "objects": {
            "total": [{"properties": {"totals": lit(False)}}],
            "columnHeaders": [{"properties": dict(letra, bold=lit(True), fontColor=cor("#123E60"), backColor=cor(FUNDO_BLOCO), autoSizeColumnWidth=lit(False))}],
            "values": [
                {"properties": dict(letra, fontColorPrimary=cor("#163247"), fontColorSecondary=cor("#163247"),
                                    backColorPrimary=cor("#FFFFFF"), backColorSecondary=cor("#FFFFFF"), wordWrap=lit(False))},
                {"properties": {"fontColorPrimary": cor_pela_medida("Cor da Situação da Unidade"), "fontColorSecondary": cor_pela_medida("Cor da Situação da Unidade"),
                                "backColorPrimary": cor_pela_medida("Fundo da Situação da Unidade"), "backColorSecondary": cor_pela_medida("Fundo da Situação da Unidade")},
                 "selector": seletor(ref("Situação da Unidade"))},
                {"properties": {"fontColorPrimary": cor_pela_medida("Cor dos Dias"), "fontColorSecondary": cor_pela_medida("Cor dos Dias")},
                 "selector": seletor(ref("Dias até a Calibração"))},
                {"properties": {"fontColorPrimary": cor_pela_medida("Cor da Conferência"), "fontColorSecondary": cor_pela_medida("Cor da Conferência")},
                 "selector": seletor(ref("Conferência (Texto)"))},
            ],
            # PDF como ícone clicável (se o Desktop ignorar: Formatar › Elementos de célula › URL da Web › ligar "Ícone")
            "webURL": [{"properties": {"enabled": lit(True)}, "selector": seletor(ref("Link do Último Certificado"))}],
            "columnWidth": [{"properties": {"value": lit(larg)}, "selector": seletor(c)} for c, larg in colunas],
            # Ativos e Dias à direita, como no protótipo
            "columnFormatting": [{"properties": {"alignment": lit("Right")}, "selector": seletor(ref(campo))} for campo in ("Ativos no Escopo dos Certificados", "Dias até a Calibração")],
        },
        "drillFilterOtherVisuals": True,
    }


def cartao_conferencia(campo, cor_texto, dica=None, tamanho=10.5):
    """Cartão nativo de texto da faixa Conferência (até 2 linhas); `dica` = medida de texto no campo de dica do cartão."""
    v = cartao_texto(campo)
    v["objects"]["labels"] = [{"properties": {"color": cor(cor_texto), "fontFamily": lit("Arial"), "fontSize": lit(tamanho)}}]
    v["objects"]["wordWrap"] = [{"properties": {"show": lit(True)}}]
    if dica:
        v["query"]["queryState"]["Tooltips"] = {"projections": [medida(dica, campo_dica(dica))]}
    return v


def campo_dica(dica):
    return {"Dica TAGs Fora do Cadastro": "TAGs fora do cadastro", "Dica Arquivos para Completar": "Arquivos para completar"}[dica]


def texto_fixo(valor, tamanho="10.5pt", cor_texto="#566978", negrito=False, alinha=None, topo=11, esquerda=12, direita=0):
    """Caixa de texto estática (rótulos do protótipo)."""
    par = {"textRuns": [{"value": valor, "textStyle": {"fontFamily": "Arial", "fontSize": tamanho, "color": cor_texto, **({"fontWeight": "bold"} if negrito else {})}}]}
    if alinha:
        par["horizontalTextAlignment"] = alinha
    return {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [par]}}]},
        "visualContainerObjects": dict(conteiner(), padding=[{"properties": {"top": lit(topo), "left": lit(esquerda), "bottom": lit(0), "right": lit(direita)}}]),
        "drillFilterOtherVisuals": True,
    }


def faixa_conferencia():
    """Fundo branco da faixa Conferência com o rótulo; os cartões e o segmentador ficam por cima."""
    return texto_fixo("Conferência", "12pt", "#123E60", negrito=True, topo=11, esquerda=16)


def segmentador_arquivo():
    """Pendente de arquivar / Em ordem: 2 valores em linha, sem título (a faixa já se chama Conferência)."""
    v = segmentador(coluna("Situacao_Arquivo", "Situacao", "Arquivamento"), modo="Basic")
    v["objects"]["general"] = [{"properties": {"orientation": lit(1)}}]
    v["objects"]["header"] = [{"properties": {"show": lit(False)}}]
    return sem_fundo(v)


def visuais_certificados():
    larguras = (176, 176, 228)
    x_seg = X1 - LARG_BOTAO - ESPACO - sum(larguras) - 2 * ESPACO
    (x_dir, l_dir), (x_area, l_area), (x_tag, l_tag) = [(x_seg + sum(larguras[:i]) + i * ESPACO, larguras[i]) for i in range(3)]
    lista = topo(CT, CERT)
    lista += [
        visual(CT_DIR, x_dir, Y_FILTROS_VO, l_dir, ALT_FILTROS_VO, 2, segmentador(coluna(AREA, "Diretoria", "Diretoria")),
               filtros=filtro_visual(AREA, "AreaVirtual", "Não"), alt="Filtrar por diretoria"),
        visual(CT_AREA, x_area, Y_FILTROS_VO, l_area, ALT_FILTROS_VO, 3, segmentador(coluna(AREA, "Area", "Área")),
               filtros=filtro_visual(AREA, "AreaVirtual", "Não"), alt="Filtrar por área"),
        visual(CT_BUSCA, x_tag, Y_FILTROS_VO, l_tag, ALT_FILTROS_VO, 4, segmentador(coluna("Busca_Certificado", "Tag", "Buscar TAG"), busca=True),
               alt="Buscar por TAG de balança, rota de pesos, peso ou TAG escrita no certificado"),
        visual(CT_LIMPAR, X1 - LARG_BOTAO, Y_FILTROS_VO + (ALT_FILTROS_VO - 48) // 2, LARG_BOTAO, 48, 8, botao_limpar_pagina(),
               alt="Limpar filtros dos segmentadores desta página"),
        visual(CT_CARTOES, X0, Y_CARTOES, X1 - X0, ALT_CARTOES, 10,
               deneb("certificados-cartoes.json", [
                   coluna("Situacao_Certificado", "Situacao"), medida("Balanças na Faixa", "Balancas"),
                   medida("Pesos na Faixa", "Pesos"), medida("Data de Referência", "Ref")], ENTRADA),
               conteiner(borda=False, fundo=False),
               alt="Cartões de situação do prazo dos certificados: vencidas, vence em breve e em dia, com ativos, balanças e pesos. "
                   "Clique num cartão para filtrar a lista."),
        # Lista em Deneb (decisão de 05/12/2026; spec certificados-lista.json, idêntica ao protótipo): cartão branco com resumo, cabeçalho que ordena e linhas.
        # Recebe os filtros da página (cartões de situação, Diretoria/Área, busca, conferência) e não filtra os outros visuais.
        visual(CT_LISTA, X0, Y_LISTA_CT, X1 - X0, ALT_LISTA_CT, 20,
               deneb("certificados-lista.json", [
                   coluna(H, "Unidade", "Ativo"), coluna(H, "TipoUnidade", "TipoUnidade"), coluna(H, "UnidadeDescricao", "Descricao"),
                   medida("Ativos no Escopo dos Certificados", "Ativos"), medida("Última Calibração", "Ultima"), medida("Próxima Calibração", "Prazo"),
                   medida("Próxima WO Released", "ProxWO"), medida("Número da Próxima WO", "NumWO"), medida("Dias até a Calibração", "Dias"),
                   medida("Situação da Unidade", "Situacao"), medida("Nº do Último Certificado", "Numero"), medida("Tipo do Último Certificado", "Tipo"),
                   medida("Data do Último Certificado", "Calibrado"), medida("Conferência (Texto)", "Arquivamento"),
                   medida("Link do Último Certificado", "PDF")], ENTRADA, selecao=False),
               conteiner(),
               filtros=filtro_medida_nao_vazia("Unidade no Filtro"),
               alt="Lista de balanças e rotas de pesos com situação do prazo pela planilha, próxima WO, último certificado (número, tipo, data, ícone do PDF que abre o link) e conferência de arquivamento. Clique no cabeçalho para ordenar."),
        visual(CT_FAIXA, X0, Y_FAIXA_CT, X1 - X0, ALT_FAIXA_CT, 30, faixa_conferencia(), alt="Faixa de conferência dos certificados"),
        # Faixa Conferência (protótipo): rótulo | arquivos para completar | TAGs fora do cadastro | pendentes (+ filtro) | último certificado
        visual(CT_ARQ_COMPLETAR, X0 + 112, Y_FAIXA_CT, 196, ALT_FAIXA_CT, 31, cartao_conferencia("Texto Arquivos para Completar", "#163247", "Dica Arquivos para Completar"),
               alt="Arquivos da pasta sem TAG, sem data ou fora da estrutura de pastas; zero com visto quando está tudo completo"),
        visual(CT_AVISO, X0 + 308, Y_FAIXA_CT, 258, ALT_FAIXA_CT, 32, cartao_conferencia("Texto TAGs Fora do Cadastro", "#163247", "Dica TAGs Fora do Cadastro"),
               alt="TAGs de certificados que não estão no cadastro de balanças e pesos ativos; a dica lista as TAGs"),
        visual(CT_PEND, X0 + 566, Y_FAIXA_CT, 280, ALT_FAIXA_CT, 33, cartao_conferencia("Texto Pendentes de Arquivar", "#163247"),
               alt="Ativos e itens cuja calibração na planilha é mais nova que o último certificado arquivado"),
        visual(CT_ARQUIVO, X0 + 846, Y_FAIXA_CT + 4, 240, ALT_FAIXA_CT - 8, 34, segmentador_arquivo(),
               alt="Mostrar só os itens com certificado pendente de arquivar ou só os em ordem"),
        visual(CT_ULTIMO, X0 + 1094, Y_FAIXA_CT, X1 - X0 - 1094 - 8, ALT_FAIXA_CT, 35, cartao_conferencia("Texto Último Certificado", "#163247"),
               alt="Data do último certificado arquivado na pasta e data de referência"),
    ]
    return lista


def botao_limpar_pagina():
    """Limpar filtros da página Certificados: limpa os segmentadores (o indicador Estado Inicial pertence à Visão Operacional e navegaria para ela)."""
    v = botao_limpar()
    v["visualContainerObjects"]["visualLink"] = [{"properties": {"show": lit(True), "type": lit("ClearAllSlicers")}}]
    return v


# ---------- escrita ----------
def grava(caminho, dados):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")


def arquivo_fundo(pagina):
    return "Menu-" + next(f for p, _, f, _ in MENU if p == pagina) + ".png"


def recurso(item):
    return {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": item}}}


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
    pagina["objects"]["background"][0]["properties"]["image"] = {"image": {
        "name": lit(arquivo_fundo(nome)), "url": recurso(arquivo_fundo(nome)), "scaling": lit("Fit")}}
    if interacoes:
        pagina["visualInteractions"] = interacoes
    grava(pasta_pagina / "page.json", pagina)
    # tabOrder único por página: controles e gráficos em ordem de leitura (y, x); textos/imagens decorativos por último.
    def _decor(v):
        return v["visual"]["visualType"] in ("textbox", "image") and "altText" not in json.dumps(v["visual"].get("visualContainerObjects", {}))
    def _conteudo(v):
        return v["position"]["x"] >= LATERAL   # menu lateral primeiro, depois o conteúdo
    for i, v in enumerate(sorted(lista, key=lambda v: (_decor(v), _conteudo(v), v["position"]["y"], v["position"]["x"], v["position"]["z"])), start=1):
        v["position"]["tabOrder"] = i
    for v in lista:
        grava(pasta_pagina / "visuals" / v["name"] / "visual.json", v)
    print(f"Página '{TITULOS[nome]}' gerada com {len(lista)} visuais em {pasta_pagina}")


def ajusta_indicador(arquivo, dados):
    """Indicador "Estado Inicial": tira visuais que não existem mais e repõe o filtro de visual AreaVirtual = 'Não' nos
    segmentadores Diretoria/Área da Visão Operacional (sem ele o bookmark poderia mostrar a área virtual REFINARIA)."""
    mudou = False
    for pagina, sec in dados.get("explorationState", {}).get("sections", {}).items():
        pasta = DEFINICAO / "pages" / pagina / "visuals"
        for vid in list(sec.get("visualContainers", {})):
            if not (pasta / vid).exists():
                del sec["visualContainers"][vid]
                mudou = True
        if pagina != PAGINA:
            continue
        for vid in ("a1c0b2a1ad0e5e1a0103", "a1c0b2a1ad0e5e1a0104"):
            vc = sec.get("visualContainers", {}).get(vid)
            if not vc:
                continue
            filtros = vc.setdefault("filters", {}).setdefault("byExpr", [])
            if any(f.get("name") == "filtro_visual" for f in filtros):
                continue
            ref = filtro_visual(AREA, "AreaVirtual", "Não")["filters"][0]
            filtros.append({"name": ref["name"], "type": ref["type"], "expression": ref["field"], "filter": ref["filter"], "howCreated": 1})
            mudou = True
    if mudou:
        grava(arquivo, dados)
        print("Indicador 'Estado Inicial': visuais inexistentes removidos e filtro AreaVirtual incluído.")


def main():
    # O período não recorta cartões nem árvore: eles mostram sempre a situação completa.
    grava_pagina(PAGINA, visuais(), [
        {"source": SEGMENTADOR_DATA, "target": alvo, "type": "NoFilter"} for alvo in (CARTOES, ARVORE)
    ])
    grava_pagina(HOME, visuais_home())
    grava_pagina(SIMULACAO, visuais_simulacao())
    grava_pagina(PROGRAMACAO, visuais_programacao(), interacoes_programacao())
    grava_pagina(CERT, visuais_certificados())
    grava_pagina(AJUDA, visuais_ajuda())
    grava_indicadores_exportar()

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

    achado = indicador_estado_inicial()
    if achado:
        ajusta_indicador(*achado)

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
    ] + [{"name": arquivo_fundo(p), "path": arquivo_fundo(p), "type": "Image"} for p, _, _, _ in MENU]})
    pacotes[-1]["items"].sort(key=lambda x: x["name"])   # ordem que o Desktop grava
    for p, _, fundo, _ in MENU:
        shutil.copyfile(DENEB / "fundos" / f"menu-{fundo}.png", RECURSOS / arquivo_fundo(p))
    relatorio["resourcePackages"] = pacotes
    grava(DEFINICAO / "report.json", relatorio)


if __name__ == "__main__":
    main()
