"""Composições de página 1600x900: renders Deneb reais nas posições do visual.json + elementos nativos representados em HTML.
NÃO é captura do Power BI Desktop: os segmentadores, botões e textos nativos são aproximações."""
import json, pathlib, html, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from shot import shot
AQUI = pathlib.Path(__file__).resolve().parent
PNG = (AQUI / "deneb_png").as_posix()
LOGO = pathlib.Path("C:/Users/usuario/Downloads/CentralBalancas/testepbip/Central de Balanças.Report/StaticResources/RegisteredResources/EmpresaXLogo.png").as_posix()
PAGES = pathlib.Path("C:/Users/usuario/Downloads/CentralBalancas/testepbip/Central de Balanças.Report/definition/pages")
AZUL, TXT, SEC, BORDA, PAGINA, CLARO = "#0057A5", "#163247", "#566978", "#C5D8EA", "#F3F7F9", "#E6EFF8"

CSS = f"""html,body{{margin:0;width:1600px;height:900px;overflow:hidden;background:{PAGINA};font-family:Arial,Helvetica,sans-serif;color:{TXT}}}
.a{{position:absolute;box-sizing:border-box}}
.card{{background:#fff;border:1px solid #E3EBF0;border-radius:6px;overflow:hidden}}
.card img,.nb img{{width:100%;height:100%;display:block}}
.bt{{border:1px solid {AZUL};border-radius:4px;background:#fff;color:{AZUL};font-weight:bold;font-size:16px;display:flex;align-items:center;justify-content:center}}
.bt.at{{background:{AZUL};color:#fff}}
.sl .r{{font-size:14px;color:{SEC};line-height:18px}} .sl .c{{margin-top:2px;height:34px;border:1px solid {BORDA};border-radius:4px;background:#fff;font-size:16px;line-height:32px;padding:0 10px;display:flex;justify-content:space-between}}
.sl .c i{{font-style:normal;color:{SEC}}} .num .c{{justify-content:center}}
.blk{{background:{CLARO};border-radius:10px}}
.nota{{position:absolute;left:24px;right:24px;bottom:2px;font-size:14px;line-height:20px;color:{SEC};text-align:right}}
.tx p{{margin:0}}
"""

def cabecalho(pagina, nome_vo=False, menu=True):
    h = f'<img class="a" src="file:///{LOGO}" style="left:24px;top:24px;width:114px;height:77px">'
    h += f'<div class="a" style="left:148px;top:30px;width:1px;height:66px;background:{BORDA}"></div>'
    h += f'<div class="a" style="left:159px;top:24px;height:77px;padding-top:12px;font-size:20px;line-height:26px;font-weight:bold;color:#135B93">Central de<br>Balanças</div>'
    if nome_vo:
        h += f'<div class="a" style="left:300px;top:24px;height:77px;padding-top:24px;font-size:20px;font-weight:bold;color:#123E60">Visão Operacional</div>'
    x = 972
    for rot, larg in (() if not menu else (("Início", 112), ("Visão Operacional", 196), ("Simulação", 132), ("Como usar", 140))):
        h += f'<div class="a bt{" at" if rot == pagina else ""}" style="left:{x}px;top:40px;width:{larg}px;height:44px">{rot}</div>'
        x += larg + 8
    return h

def slicer(x, y, w, hh, rotulo, valor, num=False, chevron=True):
    return (f'<div class="a sl{" num" if num else ""}" style="left:{x}px;top:{y}px;width:{w}px;height:{hh}px"><div class="r">{html.escape(rotulo)}</div>'
            f'<div class="c"><span>{html.escape(valor)}</span>{"<i>⌄</i>" if chevron and not num else ""}</div></div>')

def deneb(x, y, w, h, arq, card=False):
    if card:
        return f'<div class="a card" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img src="file:///{PNG}/{arq}"></div>'
    return f'<div class="a nb" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img src="file:///{PNG}/{arq}"></div>'

def pagina(nome, corpo, saida, tipos):
    nota = f"Composição: renders Deneb com dados locais de 23/11/2026 (specs do PBIP) + elementos nativos representados ({tipos}). Não é captura do Power BI Desktop."
    pathlib.Path(AQUI / f"{saida}.html").write_text(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style><body>{corpo}<div class='nota'>{nota}</div></body>", encoding="utf-8")
    shot(AQUI / f"{saida}.html", AQUI / "shots" / f"{saida}.png", espera=2500)

# ---- Visão Operacional ----
b = cabecalho("Visão Operacional", True, menu=False)
b += slicer(510, 30, 260, 64, "Diretoria", "Todos") + slicer(782, 30, 260, 64, "Área", "Todos") + slicer(1054, 30, 336, 64, "Buscar TAG", "", chevron=False)
b += f'<div class="a bt" style="left:1416px;top:38px;width:160px;height:48px">Limpar filtros</div>'
b += deneb(24, 120, 1552, 132, "cartoes.png")
b += deneb(24, 264, 770, 612, "arvore.png", True)
b += f'<div class="a blk" style="left:806px;top:264px;width:770px;height:612px"></div>'
b += f'<div class="a tx" style="left:822px;top:272px;width:400px"><p style="font-size:16px;font-weight:bold;color:{AZUL}">Agenda e lista: filtradas pelo período</p><p style="font-size:14px;color:{SEC};margin-top:2px">O período não altera os cartões nem a árvore.</p></div>'
b += slicer(1238, 272, 330, 56, "Próxima calibração entre", "Todas as datas")
b += deneb(814, 336, 754, 220, "agenda.png", True) + deneb(814, 564, 754, 304, "lista.png", True)
pagina("vo", b, "c-visao-operacional", "cabeçalho, segmentadores, botão Limpar filtros e bloco azul; a página salva no PBIP não tem o menu do topo")

# ---- Início ----
b = cabecalho("Início") + deneb(24, 120, 1552, 756, "home.png")
pagina("inicio", b, "c-inicio", "cabeçalho e menu; botões transparentes de navegação não aparecem")

# ---- Início animando ----
b = cabecalho("Início") + deneb(24, 120, 1552, 756, "home-animando.png")
pagina("inicio", b, "c-inicio-animando", "cabeçalho e menu")

# ---- Simulação ----
def sim(img_g, img_l, saida):
    b = cabecalho("Simulação")
    b += slicer(24, 120, 148, 76, "Horizonte (semanas)", "12", num=True) + slicer(184, 120, 240, 76, "Período (opcional)", "dd/mm/aaaa  até  dd/mm/aaaa", chevron=False)
    b += f'<div class="a blk" style="left:436px;top:120px;width:428px;height:76px"></div>'
    b += slicer(440, 120, 140, 76, "Técnicos", "1", num=True) + slicer(580, 120, 140, 76, "Horas seg–sex", "7", num=True) + slicer(720, 120, 140, 76, "Horas sábado", "0", num=True)
    b += slicer(876, 120, 128, 76, "Diretoria", "Todas") + slicer(1016, 120, 128, 76, "Área", "Todas")
    b += deneb(24, 208, 1120, 668, img_g) + deneb(1156, 120, 420, 756, img_l, True)
    pagina("sim", b, saida, "cabeçalho, menu e segmentadores de valor único")
sim("simulacao.png", "simulacao-lista.png", "c-simulacao-12")
sim("simulacao-52.png", "simulacao-lista-52.png", "c-simulacao-52")
sim("simulacao-semana.png", "simulacao-lista-semana.png", "c-simulacao-semana")

# ---- Como usar (textos lidos do PBIP) ----
def paragrafos(v):
    j = json.loads((PAGES / "a1c0b2a1ad0e5e1a0003" / "visuals" / v / "visual.json").read_text(encoding="utf-8"))
    out = ""
    for p in j["visual"]["objects"]["general"][0]["properties"]["paragraphs"]:
        for r in p["textRuns"]:
            st = r.get("textStyle", {}); pt = float(st.get("fontSize", "12pt").replace("pt", "")); cor = st.get("color", TXT)
            out += f'<p style="font-size:{pt*4/3:.1f}px;color:{cor};font-weight:{"bold" if st.get("fontWeight") else "normal"};line-height:{pt*4/3*1.35:.0f}px;min-height:{pt*4/3:.0f}px">{html.escape(r["value"])}</p>'
    return out
b = cabecalho("Como usar")
for i, x in enumerate((24, 546, 1069)):
    b += f'<div class="a card tx" style="left:{x}px;top:120px;width:506px;height:756px;padding:16px">{paragrafos(f"a1c0b2a1ad0e5e1a202{i+1}")}</div>'
pagina("ajuda", b, "c-como-usar", "cabeçalho, menu e três caixas de texto (conteúdo lido do PBIP)")
