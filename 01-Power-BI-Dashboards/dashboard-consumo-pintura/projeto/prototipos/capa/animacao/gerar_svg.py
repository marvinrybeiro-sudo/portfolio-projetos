"""Gera o SVG animado em PIXEL ART (SMIL, sem JS, sem raster) da capa e injeta a mesma ilustração no index.html.
Grade de 68 x 68 pixels (1 unidade = 1 pixel; no protótipo cada pixel = 10 px de tela), paleta de 14 cores,
animação ESCALONADA (calcMode=discrete): poses a 4 quadros por segundo, passos de 2 pixels a cada 0,5 s.
Uso: python -I gerar_svg.py [--unico]  (--unico: Visão geral, toca uma vez; também grava pintor-relatorio.svg, candidato a deneb/PintorAnimado.svg)
LOGO = True: placa da fachada com a assinatura EMPRESAX oficial (03/11/2026).
Saídas (nesta pasta): pintor-capa.svg (animado), pintor-capa-final.svg (estático, parede pintada),
pintor-capa.dax.txt (expressão de medida DAX com data URI). Sem dados reais.
Aspas simples nos atributos: o SVG entra em string DAX sem precisar dobrar aspas.
"""
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CAPA = AQUI.parent
T_CICLO, DT = 14.0, 0.25          # ciclo de 14 s, amostras a cada 0,25 s (4 quadros/s)
T_PINTA = 8.0                      # pinta de 0 a 8 s; pausa até 10,5 s; esmaece; recomeça
T_UNICO = 8.25                     # modo único: 8,25 s (pinta até 8 s e fica parado)
T_FIM = 9.0                        # quadro final estático (parede pintada, boneco parado)
G = 68                             # grade
PAL = dict(bg='F3F7F9', par='D2D8DD', rod='B8C2CA', cin='8795A1', tin='6791C0', azl='0057A5', ros='D9435E',
           ama='F2C200', fai='BFC6CC', mng='3E3A78', jea='1F3A5F', bot='1B1F23', bra='FFFFFF', chao='C5D8EA')
TXT = '566978'
YB = 34                            # y do topo do boneco (pés em y = 64)
PAR_X0, PAR_X1, PINT_Y0, PINT_Y1 = 20, 64, 30, 52   # parede e área pintável

# ---- sprite 12 x 30, de costas (letras = cores) ----
SPRITE = [
    "...AAAAAA...", "..AAAAAAAA..", ".RAAAAAAAAR.", ".RAAAAAAAAR.", "....JJJJ....",
    "MMYYYYYYYYMM", "MMYYYYYYYYMM", "MMYYYYYYYY..", "MMFFFFFFFF..", "MMYYYYYYYY..", "MMYYYYYYYY..",
    "MMYYYYYYYY..", "GGYYYYYYYY..", "..JJJJJJJJ..", "..JJJJJJJJ..",
] + ["..JJJ..JJJ.."] * 12 + [".KKKK..KKKK."] * 3
LETRA = dict(A='azl', R='ros', J='jea', M='mng', Y='ama', F='fai', G='cin', K='bot')
SELO = {(7, 14): 'bra', (8, 14): 'bra', (7, 15): 'bra', (8, 15): 'azl'}   # selo EMPRESAX = 4 pixels (sem letras)
POSES_HY = [12, 6, 0, 6]           # altura da mão por pose (rolo desce/sobe)


def runs(px):
    """{(x,y)} -> d de path com uma faixa horizontal por linha contínua."""
    out, ys = [], {}
    for x, y in px: ys.setdefault(y, []).append(x)
    for y in sorted(ys):
        xs = sorted(ys[y]); a = b = xs[0]
        for x in xs[1:] + [None]:
            if x is not None and x == b + 1: b = x; continue
            out.append(f"M{a} {y}h{b - a + 1}v1h-{b - a + 1}z")
            if x is not None: a = b = x
    return "".join(out)


def path(px, cor): return f"<path fill='#{PAL[cor]}' d='{runs(px)}'/>" if px else ""


def corpo(letras, linhas, extra=None):
    por = {}
    for y, ln in enumerate(linhas):
        for x, c in enumerate(ln):
            if c in letras: por.setdefault(letras[c], set()).add((x, y))
    for p, c in (extra or {}).items(): por.setdefault(c, set()).add(p)
    return por


def braco(i):
    hy = POSES_HY[i]
    y0, y1 = min(6, hy), max(6, hy) + 1
    luva = (hy, hy + 1) if hy < 6 else (hy - 1, hy)
    manga = {(x, y) for x in (12, 13) for y in range(y0, y1 + 1) if y not in luva}
    mao = {(x, y) for x in (12, 13) for y in luva}
    rolo = {(x, y) for x in (14, 15, 16) for y in range(hy - 2, hy + 4)}
    return path(manga, 'mng') + path(mao, 'cin') + path(rolo, 'azl')


# ---- estado em função do tempo (fonte única: SVG animado, estático e GIF) ----
def tp(t): return t if t < 12.0 else 0.0                       # t >= 12: cena reiniciada (parede limpa)
def passo(t): return min(15, int(tp(t) / 0.5))
def x0(t): return 16 + 2 * passo(t) if tp(t) < T_PINTA else 46
def larg(t): return 0 if t >= 12 else (12 + 2 * passo(t) if tp(t) < T_PINTA else 44)
def pose(t): return int(tp(t) / DT) % 4 if tp(t) < T_PINTA else 0
def bota(t, lado): return -1 if tp(t) < T_PINTA and passo(t) % 2 == (1 if lado == 'e' else 0) else 0
def opac(t):
    if t < 10.5: return 1.0
    if t < 11.25: return 1 - 0.25 * (int((t - 10.5) / DT) + 1)
    if t < 12.0: return 0.0
    return min(1.0, 0.25 * (int((t - 12.0) / DT) + 1))


def numero(v): return f"{v:.4f}".rstrip("0").rstrip(".")


# Logo EMPRESAX na placa da fachada (pedido do usuário, 03/11/2026). Placa entre a coroa (y 12) e a faixa pintada (y 30).
LOGO = True
LOGO_PNG = AQUI.parents[2] / "templates" / "assets" / "empresax-assinatura-cor-456.png"
LG_H = 15.0                        # altura da assinatura na grade (1 unidade = 77/68 px na Visão geral: ~17 px)
LG_W = round(LG_H * 456 / 308, 2)  # ~22,2 (~25 px)
LG_X, LG_Y = round(42 - LG_W / 2, 2), 13.5
PL_X, PL_Y, PL_W, PL_H = round(LG_X - 1.5, 2), 12.75, round(LG_W + 3, 2), 16.5


def logo_b64():
    """PNG oficial reamostrado a 4x do tamanho exibido (leve), em base64."""
    import base64, io
    from PIL import Image
    w = int(round(LG_W * 77 / 68 * 4)); h = int(round(w * 308 / 456))
    im = Image.open(LOGO_PNG).convert("RGBA").resize((w, h), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "PNG", optimize=True)
    return base64.b64encode(b.getvalue()).decode()


UNICO = False                      # True: toca UMA vez (T_UNICO s, repeatCount=1, fill=freeze) e para no quadro final


def anim(attr, fn, tag="animate", tipo=""):
    """<animate> discreto a partir de amostras de fn(t); funde amostras iguais seguidas. Vazio se constante."""
    ciclo = T_UNICO if UNICO else T_CICLO
    n = int(round(ciclo / DT))           # único: amostras de 0 a T_PINTA (ultimo valor = quadro final)
    seq = []
    for i in range(n):
        v = fn(i * DT)
        if not seq or seq[-1][1] != v: seq.append((i * DT / ciclo, v))
    if len(seq) == 1: return ""
    t_ = f" type='{tipo}'" if tipo else ""
    return (f"<{tag} attributeName='{attr}'{t_} calcMode='discrete' dur='{numero(ciclo)}s' "
            f"{'repeatCount=' + chr(39) + '1' + chr(39) + ' fill=' + chr(39) + 'freeze' + chr(39) if UNICO else 'repeatCount=' + chr(39) + 'indefinite' + chr(39)} "
            f"values='{';'.join(str(v) for _, v in seq)}' keyTimes='{';'.join(numero(k) for k, _ in seq)}'/>")


def build(animado=True, attrs="", t_est=T_FIM):
    f = (lambda fn: fn) if animado else (lambda fn: (lambda t, fn=fn: fn(t_est)))
    A = (lambda *a, **k: anim(*a, **k)) if animado else (lambda *a, **k: "")
    s = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {G} {G}' shape-rendering='crispEdges' {attrs}>"]
    # parede pintada por blocos: o clip cresce em degraus de 2 pixels
    larg0 = 0 if animado else larg(t_est)
    s.append(f"<defs><clipPath id='ct'><rect x='{PAR_X0}' y='{PINT_Y0}' width='{larg0}' height='{PINT_Y1 - PINT_Y0}'>"
             + A('width', larg) + "</rect></clipPath></defs>")
    s.append(f"<rect width='{G}' height='{G}' fill='#{PAL['bg']}'/>")
    op0 = 1 if animado else opac(t_est)
    s.append(f"<g opacity='{numero(op0)}'>" + A('opacity', opac))
    # prédio: chaminé, coroa, parede, rodapé, porta, chão
    s.append(f"<path fill='#{PAL['cin']}' d='M56 3h3v7h-3zM19 10h46v2H19z'/>"
             f"<path fill='#{PAL['par']}' d='M20 12h44v40H20z'/><path fill='#{PAL['rod']}' d='M20 52h44v12H20z'/>"
             f"<path fill='#{PAL['cin']}' d='M22 52h6v12h-6z'/>"
             f"<path fill='#{PAL['tin']}' clip-path='url(#ct)' d='M{PAR_X0} {PINT_Y0}h{PAR_X1 - PAR_X0}v{PINT_Y1 - PINT_Y0}H{PAR_X0}z'/>"
             f"<path fill='#{PAL['chao']}' d='M0 64h68v4H0z'/>")
    if LOGO:
        # placa branca com a assinatura EMPRESAX OFICIAL (PNG da extração vetorial, sem recolorir, recortar nem redesenhar;
        # proporção 456 x 308 mantida). Pixel art da marca seria redesenho (vedado no design system).
        s.append(f"<path fill='#fff' stroke='#{PAL['cin']}' stroke-width='.5' d='M{PL_X} {PL_Y}h{PL_W}v{PL_H}h-{PL_W}z'/>"
                 f"<image x='{LG_X}' y='{LG_Y}' width='{LG_W}' height='{LG_H}' preserveAspectRatio='xMidYMid meet' "
                 f"href='data:image/png;base64,{logo_b64()}'/>")
    else:
        # placa com SLOT da logo EmpresaX (arquivo oficial pendente; não desenhar a logo)
        s.append(f"<path fill='#fff' stroke='#{PAL['azl']}' stroke-width='1' d='M25.5 13.5h33v9h-33z'/>"
                 f"<path fill='none' stroke='#{TXT}' stroke-width='.4' stroke-dasharray='1 .8' d='M27 15h30v6H27z'/>"
                 f"<g font-family='Arial,sans-serif' font-size='1.5' fill='#{TXT}' text-anchor='middle' shape-rendering='auto'>"
                 "<text x='42' y='17.5'>logo EmpresaX — colocar arquivo oficial em</text>"
                 "<text x='42' y='19.9'>prototipos/capa/logo-empresax.png</text></g>")
    # boneco: translate em degraus de 2 px (anda); poses do rolo alternam por opacidade (4 quadros/s)
    xt = f"{x0(t_est) if not animado else 16} {YB}"
    s.append(f"<g transform='translate({xt})'>" + A('transform', lambda t: f"{x0(t)} {YB}", 'animateTransform', 'translate'))
    base = corpo({k: v for k, v in LETRA.items() if k != 'K'}, [ln.replace('K', '.') for ln in SPRITE], SELO)
    for cor in base: s.append(path(base[cor], cor))
    for lado, xs in (('e', range(1, 5)), ('d', range(7, 11))):
        px = {(x, y) for x in xs for y in (27, 28, 29)}
        tr = "" if animado else (f" transform='translate(0 {bota(t_est, lado)})'" if bota(t_est, lado) else "")
        s.append(f"<g{tr}>" + A('transform', lambda t, l=lado: f"0 {bota(t, l)}", 'animateTransform', 'translate') + path(px, 'bot') + "</g>")
    for i in range(4):
        if not animado and pose(t_est) != i: continue
        op = '' if not animado else " opacity='0'" if i else ''
        s.append(f"<g{op}>" + A('opacity', lambda t, i=i: 1 if pose(t) == i else 0) + braco(i) + "</g>")
    s.append("</g></g></svg>")
    return "".join(s)


if __name__ == '__main__':
    import sys
    if '--unico' in sys.argv:       # uma vez por carga; entra inline na Visão geral; não toca nas capas
        UNICO = True
        un = build(True, "class='pintor' id='ilustra' aria-hidden='true' focusable='false'")
        (AQUI / 'pintor-unico.svg').write_text(build(True), encoding='utf-8')
        (AQUI / 'pintor-relatorio.svg').write_text('<?xml version="1.0" encoding="UTF-8"?>\n' + build(True, "role='img' aria-label='Pintor animado'"), encoding='utf-8')
        (AQUI / 'pintor-unico-final.svg').write_text(build(False), encoding='utf-8')
        (AQUI / 'pintor-unico.dax.txt').write_text('"data:image/svg+xml;utf8,' + build(True).replace('#', '%23') + '"', encoding='utf-8')
        vg = CAPA.parent / 'visao-geral' / 'index.html'
        h = vg.read_text(encoding='utf-8')
        h = re.sub(r"(<!--SVG-INI-->)?<svg [^>]*?id='ilustra'.*?</svg>(<!--SVG-FIM-->)?", lambda m: '<!--SVG-INI-->' + un + '<!--SVG-FIM-->', h, count=1, flags=re.S)
        vg.write_text(h, encoding='utf-8'); print('único:', len(un.encode()), 'bytes'); sys.exit()
    svg = build(True)
    (AQUI / "pintor-capa.svg").write_text(svg, encoding="utf-8")
    final = build(False)
    (AQUI / "pintor-capa-final.svg").write_text(final, encoding="utf-8")
    dax_uri = "data:image/svg+xml;utf8," + svg.replace("#", "%23")
    (AQUI / "pintor-capa.dax.txt").write_text('"' + dax_uri + '"', encoding="utf-8")

    inline = build(True, "class='ilustra' id='ilustra' aria-hidden='true' focusable='false'")
    html = (CAPA / "index.html").read_text(encoding="utf-8")
    bloco = "<!--SVG-INI-->" + inline + "<!--SVG-FIM-->"
    html = re.sub(r"<!--SVG-INI-->.*<!--SVG-FIM-->", lambda m: bloco, html, flags=re.S)
    (CAPA / "index.html").write_text(html, encoding="utf-8")
    print(f"animado: {len(svg.encode())/1024:.2f} KB ({len(svg.encode())} bytes) · data URI/DAX: {len(dax_uri)} caracteres · estático: {len(final.encode())/1024:.2f} KB · cores: {len(PAL)}+texto")
