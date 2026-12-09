"""Gera os arquivos derivados do design system EMPRESAX a partir de tokens.json.

Uso (na raiz do projeto ou em qualquer pasta):
    python -I design-system-empresax/tokens/gerar.py            valida e gera
    python -I design-system-empresax/tokens/gerar.py --checar   só valida e diz se algo mudaria
    python -I design-system-empresax/tokens/gerar.py --forcar   gera mesmo com falha de contraste

Gera (sobrescreve; não editar à mão):
    shadcn/empresax.css                  tema shadcn/ui para Tailwind CSS v4 (OKLCH, HEX no comentário)
    shadcn/empresax-tailwind-v3.css      variante antiga (HSL sem hsl())
    shadcn/registry/empresax-theme.json  item de registry do shadcn (registry:theme)
    tokens/tokens.css                  variáveis CSS do site (HEX; .dark só na tela)
    index.html                         trechos entre <!-- gerado:NOME --> e <!-- /gerado:NOME -->

Valida antes de gravar: contraste WCAG 2.2 (texto ≥ 4,5:1; marcas gráficas e bordas de
controle ≥ 3:1) nos modos claro e escuro e no meio dashboard (texto sobre a página #F3F7F9
e o cartão), e distância ΔE2000 entre as séries categóricas, entre os tons da escala
sequencial (serie-seq) e entre os status em visão normal, protanopia, deuteranopia e
tritanopia (matrizes de Machado,
Oliveira & Fernandes, 2009, severidade 1,0 — mesmas contas de
.claude/skills/design-auditoria/scripts/paleta.py). Só biblioteca padrão do Python 3.8+.
"""
import html
import itertools
import json
import math
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent          # design-system-empresax/tokens
RAIZ = AQUI.parent                              # design-system-empresax
ARQ_TOKENS = AQUI / "tokens.json"

MIN_TEXTO = 4.5
MIN_GRAFICO = 3.0
MIN_DELTA = 10.0       # abaixo disso o par é "difícil" (paleta.py)
ATENCAO_DELTA = 20.0

AVISO_GERADO = "GERADO por design-system-empresax/tokens/gerar.py a partir de tokens/tokens.json — não editar à mão."


# ----------------------------------------------------------------------------- leitura

def carregar():
    with open(ARQ_TOKENS, encoding="utf-8") as f:
        return json.load(f)


def no(raiz, caminho):
    atual = raiz
    for parte in caminho.split("."):
        if not isinstance(atual, dict) or parte not in atual:
            raise KeyError(f"Referência inexistente: {{{caminho}}}")
        atual = atual[parte]
    return atual


REF = re.compile(r"^\{([^{}]+)\}$")


def resolver(raiz, valor, pilha=()):
    """Resolve referências {a.b.c} (também dentro de listas e objetos)."""
    if isinstance(valor, str):
        m = REF.match(valor)
        if not m:
            return valor
        caminho = m.group(1)
        if caminho in pilha:
            raise ValueError("Referência circular: " + " → ".join(pilha + (caminho,)))
        alvo = no(raiz, caminho)
        if not isinstance(alvo, dict) or "$value" not in alvo:
            raise KeyError(f"{{{caminho}}} não é um token")
        return resolver(raiz, alvo["$value"], pilha + (caminho,))
    if isinstance(valor, list):
        return [resolver(raiz, v, pilha) for v in valor]
    if isinstance(valor, dict):
        return {k: resolver(raiz, v, pilha) for k, v in valor.items()}
    return valor


def origem(raiz, token):
    """Caminho do primitivo de onde vem o valor (último elo da cadeia de referências)."""
    valor, ultimo = token.get("$value"), None
    while isinstance(valor, str) and REF.match(valor):
        ultimo = REF.match(valor).group(1)
        valor = no(raiz, ultimo).get("$value")
    return ultimo


def tokens_do_grupo(grupo):
    """Pares (nome, token) de um grupo plano (ignora chaves $)."""
    return [(k, v) for k, v in grupo.items() if not k.startswith("$") and isinstance(v, dict) and "$value" in v]


def percorrer(n, caminho=(), tipo=None):
    if not isinstance(n, dict):
        return
    tipo = n.get("$type", tipo)
    if "$value" in n:
        yield ".".join(caminho), n, tipo
        return
    for k, v in n.items():
        if not k.startswith("$"):
            yield from percorrer(v, caminho + (k,), tipo)


# ----------------------------------------------------------------------------- cor

def hex_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) not in (6, 8):
        raise ValueError(f"Cor inválida: #{h}")
    rgb = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    alfa = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
    return rgb, alfa


def rgb_hex(rgb):
    return "#" + "".join(f"{round(min(1.0, max(0.0, c)) * 255):02X}" for c in rgb)


def para_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def de_linear(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def lin(h):
    return tuple(para_linear(c) for c in hex_rgb(h)[0])


def oklab(h):
    r, g, b = lin(h)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(v) ** (1 / 3), v) for v in (l, m, s))
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def oklch_para_hex(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bb = -0.0041960863 * l - 0.7034186147 * m + 1.7076127010 * s
    return rgb_hex(de_linear(min(1.0, max(0.0, c))) for c in (r, g, bb))


def num(x, casas):
    t = f"{x:.{casas}f}".rstrip("0").rstrip(".")
    return "0" if t in ("-0", "") else t


def hex_oklch(h):
    """'oklch(L C H)' no estilo do shadcn/ui (3 casas), com mais casas se a volta não der o mesmo HEX."""
    L, a, b = oklab(h)
    C = math.hypot(a, b)
    H = math.degrees(math.atan2(b, a)) % 360
    alfa = hex_rgb(h)[1]
    sufixo = "" if alfa >= 1 else f" / {num(alfa * 100, 1)}%"
    for casas in (3, 4, 5):
        Lr, Cr, Hr = round(L, casas), round(C, casas), round(H, casas)
        if Cr == 0:
            Hr = 0
        if oklch_para_hex(Lr, Cr, Hr) == h.upper()[:7]:
            return f"oklch({num(Lr, casas)} {num(Cr, casas)} {num(Hr, casas)}{sufixo})"
    raise ValueError(f"Conversão OKLCH sem volta exata: {h}")


def hsl_para_hex(H, S, L):
    S, L = S / 100, L / 100
    c = (1 - abs(2 * L - 1)) * S
    x = c * (1 - abs((H / 60) % 2 - 1))
    m = L - c / 2
    r, g, b = [(c, x, 0), (x, c, 0), (0, c, x), (0, x, c), (x, 0, c), (c, 0, x)][int(H // 60) % 6]
    return rgb_hex((r + m, g + m, b + m))


def hex_hsl(h):
    """'H S% L%' sem hsl() (shadcn/ui com Tailwind v3)."""
    (r, g, b), _ = hex_rgb(h)
    mx, mn = max(r, g, b), min(r, g, b)
    L = (mx + mn) / 2
    d = mx - mn
    if d == 0:
        H = S = 0.0
    else:
        S = d / (1 - abs(2 * L - 1))
        if mx == r:
            H = 60 * (((g - b) / d) % 6)
        elif mx == g:
            H = 60 * ((b - r) / d + 2)
        else:
            H = 60 * ((r - g) / d + 4)
    for casas in (1, 2, 3):
        Hr, Sr, Lr = round(H, casas), round(S * 100, casas), round(L * 100, casas)
        if hsl_para_hex(Hr, Sr, Lr) == h.upper()[:7]:
            return f"{num(Hr, casas)} {num(Sr, casas)}% {num(Lr, casas)}%"
    raise ValueError(f"Conversão HSL sem volta exata: {h}")


def contraste(c1, c2):
    def lum(h):
        r, g, b = lin(h)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    a, b = sorted((lum(c1), lum(c2)), reverse=True)
    return (a + 0.05) / (b + 0.05)


# Daltonismo — Machado, Oliveira & Fernandes (2009), severidade 1,0 (como paleta.py)
CVD = {
    "protanopia": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "deuteranopia": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "tritanopia": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}
VISOES = ("normal", "protanopia", "deuteranopia", "tritanopia")


def _lab(rgb_lin):
    r, g, b = rgb_lin
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > (6 / 29) ** 3 else t / (3 * (6 / 29) ** 2) + 4 / 29
    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def _de2000(lab1, lab2):
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2
    c_med = (math.hypot(a1, b1) + math.hypot(a2, b2)) / 2
    g = 0.5 * (1 - math.sqrt(c_med ** 7 / (c_med ** 7 + 25 ** 7)))
    a1p, a2p = (1 + g) * a1, (1 + g) * a2
    c1p, c2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360 if c1p else 0.0
    h2p = math.degrees(math.atan2(b2, a2p)) % 360 if c2p else 0.0
    dl, dc = L2 - L1, c2p - c1p
    if c1p * c2p == 0:
        dh = 0.0
    else:
        dh = h2p - h1p
        dh = dh - 360 if dh > 180 else dh + 360 if dh < -180 else dh
    dH = 2 * math.sqrt(c1p * c2p) * math.sin(math.radians(dh / 2))
    l_med, cp_med = (L1 + L2) / 2, (c1p + c2p) / 2
    if c1p * c2p == 0:
        h_med = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        h_med = (h1p + h2p) / 2
    elif h1p + h2p < 360:
        h_med = (h1p + h2p + 360) / 2
    else:
        h_med = (h1p + h2p - 360) / 2
    t = (1 - 0.17 * math.cos(math.radians(h_med - 30)) + 0.24 * math.cos(math.radians(2 * h_med))
         + 0.32 * math.cos(math.radians(3 * h_med + 6)) - 0.20 * math.cos(math.radians(4 * h_med - 63)))
    d_theta = 30 * math.exp(-(((h_med - 275) / 25) ** 2))
    rc = 2 * math.sqrt(cp_med ** 7 / (cp_med ** 7 + 25 ** 7))
    sl = 1 + 0.015 * (l_med - 50) ** 2 / math.sqrt(20 + (l_med - 50) ** 2)
    sc, sh = 1 + 0.045 * cp_med, 1 + 0.015 * cp_med * t
    rt = -math.sin(math.radians(2 * d_theta)) * rc
    return math.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dH / sh) ** 2 + rt * (dc / sc) * (dH / sh))


def delta(c1, c2, visao):
    a, b = lin(c1), lin(c2)
    if visao != "normal":
        m = CVD[visao]
        a = tuple(min(1.0, max(0.0, sum(x * y for x, y in zip(linha, a)))) for linha in m)
        b = tuple(min(1.0, max(0.0, sum(x * y for x, y in zip(linha, b)))) for linha in m)
    return _de2000(_lab(a), _lab(b))


# ----------------------------------------------------------------------------- modelo

class Modelo:
    def __init__(self, raiz):
        self.raiz = raiz
        self.modos = ("claro", "escuro")
        self.tema = {m: tokens_do_grupo(raiz["tema"][m]) for m in self.modos}
        self.ext = {m: tokens_do_grupo(raiz["empresax"][m]) for m in self.modos}
        nomes = [n for n, _ in self.tema["claro"]]
        if nomes != [n for n, _ in self.tema["escuro"]]:
            raise ValueError("tema.claro e tema.escuro precisam ter as mesmas chaves, na mesma ordem")
        if [n for n, _ in self.ext["claro"]] != [n for n, _ in self.ext["escuro"]]:
            raise ValueError("empresax.claro e empresax.escuro precisam ter as mesmas chaves, na mesma ordem")
        for _, tok, tipo in percorrer(raiz):
            resolver(raiz, tok["$value"])   # falha cedo em referência quebrada
            if tipo == "color":
                v = resolver(raiz, tok["$value"])
                if isinstance(v, str):
                    hex_rgb(v)

    def val(self, caminho):
        return resolver(self.raiz, no(self.raiz, caminho)["$value"])

    def cores(self, modo):
        """dict nome → HEX de tema + empresax (sem radius)."""
        d = {}
        for n, t in self.tema[modo] + self.ext[modo]:
            v = resolver(self.raiz, t["$value"])
            if isinstance(v, str) and v.startswith("#"):
                d[n] = v.upper()
        return d

    def series(self, modo, grupo="serie"):
        g = self.raiz["primitivo"]["cor"][grupo][modo]
        return [(n, resolver(self.raiz, t["$value"]).upper()) for n, t in tokens_do_grupo(g)]

    def dashboard(self):
        """dict nome → HEX de meio.dashboard.cor (só modo claro)."""
        g = self.raiz["meio"]["dashboard"]["cor"]
        return {n: resolver(self.raiz, t["$value"]).upper() for n, t in tokens_do_grupo(g)}

    def fonte_css(self, chave):
        fam = self.val(f"tipografia.familia.{chave}")
        return ", ".join(f'"{f}"' if " " in f else f for f in fam)

    def sombra_css(self, chave):
        v = self.val(f"sombra.{chave}")
        camadas = v if isinstance(v, list) else [v]
        partes = []
        for c in camadas:
            (r, g, b), a = hex_rgb(c["color"])
            cor = f"rgb({round(r * 255)} {round(g * 255)} {round(b * 255)} / {num(a, 2)})"
            partes.append(f'{c["offsetX"]} {c["offsetY"]} {c["blur"]} {c["spread"]} {cor}')
        return ", ".join(partes)


# ----------------------------------------------------------------------------- validação

def regras():
    """(frente, fundo, mínimo, uso). Aplicadas aos dois modos."""
    texto = [
        ("foreground", "background", "Texto principal"),
        ("card-foreground", "card", "Texto no cartão"),
        ("popover-foreground", "popover", "Texto em popover"),
        ("primary-foreground", "primary", "Botão primário"),
        ("primary", "background", "Link / texto de ação"),
        ("primary", "card", "Link no cartão"),
        ("secondary-foreground", "secondary", "Botão secundário"),
        ("muted-foreground", "background", "Texto secundário"),
        ("muted-foreground", "card", "Texto secundário no cartão"),
        ("muted-foreground", "muted", "Texto em bloco discreto"),
        ("accent-foreground", "accent", "Item realçado / ghost"),
        ("destructive-foreground", "destructive", "Botão destrutivo"),
        ("destructive", "background", "Mensagem de erro"),
        ("destructive", "card", "Erro no cartão"),
        ("sidebar-foreground", "sidebar", "Texto da barra lateral"),
        ("sidebar-primary-foreground", "sidebar-primary", "Item atual da barra lateral"),
        ("sidebar-accent-foreground", "sidebar-accent", "Item realçado da barra lateral"),
        ("success", "card", "Texto de sucesso"),
        ("warning", "card", "Texto de atenção"),
        ("info", "card", "Texto informativo"),
        ("success-foreground", "success", "Texto sobre success"),
        ("warning-foreground", "warning", "Texto sobre warning"),
        ("info-foreground", "info", "Texto sobre info"),
    ]
    for s in ("vencida", "esta-semana", "ate-30", "em-dia", "sem-data"):
        texto.append((f"status-{s}-texto", f"status-{s}-fundo", f"Selo {s}"))
        texto.append((f"status-{s}-texto", "card", f"Rótulo {s} no cartão"))
    grafico = [
        ("input", "background", "Borda de controle"),
        ("input", "card", "Borda de controle no cartão"),
        ("ring", "background", "Anel de foco"),
        ("ring", "card", "Anel de foco no cartão"),
        ("sidebar-ring", "sidebar", "Foco na barra lateral"),
    ]
    for i in range(1, 7):
        grafico.append((f"chart-{i}", "card", f"Série {i}"))
    for i in range(1, 4):   # serie-seq-4 fica abaixo de 3:1 de propósito: só com contorno ou rótulo
        grafico.append((f"serie-seq-{i}", "card", f"Escala sequencial {i}"))
    for s in ("vencida", "esta-semana", "ate-30", "em-dia", "sem-data"):
        grafico.append((f"status-{s}", "card", f"Marca {s}"))
    return [(a, b, MIN_TEXTO, u) for a, b, u in texto] + [(a, b, MIN_GRAFICO, u) for a, b, u in grafico]


STATUS = ("vencida", "esta-semana", "ate-30", "em-dia", "sem-data")

# meio dashboard (só claro): (frente, fundo, mínimo, uso)
REGRAS_DASHBOARD = [
    ("texto", "pagina", MIN_TEXTO, "Texto na página"),
    ("texto", "cartao", MIN_TEXTO, "Texto no cartão"),
    ("texto-secundario", "pagina", MIN_TEXTO, "Texto secundário na página"),
    ("texto-secundario", "cartao", MIN_TEXTO, "Texto secundário no cartão"),
    ("primary", "pagina", MIN_TEXTO, "Azul (título, selecionado) na página"),
    ("primary", "cartao", MIN_TEXTO, "Azul no cartão"),
    ("nome-area", "cartao", MIN_TEXTO, "Nome da área ('Central de / Balanças')"),
]


def validar_dashboard(modelo):
    c = modelo.dashboard()
    linhas, falhas = [], []
    for frente, fundo, minimo, uso in REGRAS_DASHBOARD:
        r = contraste(c[frente], c[fundo])
        linhas.append({"frente": frente, "fundo": fundo, "min": minimo, "uso": uso, "r": r, "hex": (c[frente], c[fundo])})
        if r < minimo - 1e-9:
            falhas.append(f"[dashboard] {frente} sobre {fundo}: {r:.2f}:1 < {minimo}:1 ({uso})")
    return linhas, falhas


def validar(modelo):
    falhas = []
    contr = []
    for frente, fundo, minimo, uso in regras():
        linha = {"frente": frente, "fundo": fundo, "min": minimo, "uso": uso}
        for m in modelo.modos:
            c = modelo.cores(m)
            r = contraste(c[frente], c[fundo])
            linha[m] = r
            if r < minimo - 1e-9:
                falhas.append(f"[{m}] {frente} sobre {fundo}: {r:.2f}:1 < {minimo}:1 ({uso})")
        contr.append(linha)

    cvd = {}
    for m in modelo.modos:
        series = modelo.series(m)
        pares = []
        for (n1, c1), (n2, c2) in itertools.combinations(series, 2):
            ds = [delta(c1, c2, v) for v in VISOES]
            pares.append((n1, c1, n2, c2, ds))
            if min(ds) < MIN_DELTA:
                falhas.append(f"[{m}] séries {n1} × {n2}: ΔE2000 {min(ds):.1f} < {MIN_DELTA} ({VISOES[ds.index(min(ds))]})")
        c = modelo.cores(m)
        st = []
        for s1, s2 in itertools.combinations(STATUS, 2):
            a, b = c[f"status-{s1}"], c[f"status-{s2}"]
            ds = [delta(a, b, v) for v in VISOES]
            st.append((s1, a, s2, b, ds))
            if min(ds) < MIN_DELTA:
                falhas.append(f"[{m}] status {s1} × {s2}: ΔE2000 {min(ds):.1f} < {MIN_DELTA} ({VISOES[ds.index(min(ds))]})")
        seq = []
        for (n1, c1), (n2, c2) in itertools.combinations(modelo.series(m, "serie-seq"), 2):
            ds = [delta(c1, c2, v) for v in VISOES]
            seq.append((f"seq-{n1}", c1, f"seq-{n2}", c2, ds))
            if min(ds) < MIN_DELTA:
                falhas.append(f"[{m}] serie-seq {n1} × {n2}: ΔE2000 {min(ds):.1f} < {MIN_DELTA} ({VISOES[ds.index(min(ds))]})")
        cvd[m] = {"series": pares, "status": st, "seq": seq}
    falhas += validar_dashboard(modelo)[1]
    return contr, cvd, falhas


# ----------------------------------------------------------------------------- saídas

def cabecalho_css(titulo, linhas_extra=()):
    linhas = [f"/* {titulo}", f"   {AVISO_GERADO}"] + [f"   {l}" for l in linhas_extra]
    return "\n".join(linhas) + " */\n"


def bloco_vars(modelo, modo, formato, recuo="  ", radius=True):
    """Linhas '--nome: valor; /* #HEX · origem */' para tema + empresax."""
    saida = []

    def linha(nome, tok):
        v = resolver(modelo.raiz, tok["$value"])
        if nome == "radius":
            return f"{recuo}--radius: {v};" if radius else None
        hx = v.upper()
        o = origem(modelo.raiz, tok)
        o = o.replace("primitivo.cor.", "") if o else ""
        valor = {"oklch": hex_oklch, "hsl": hex_hsl, "hex": lambda h: h}[formato](hx)
        nome_css = "sidebar-background" if (formato == "hsl" and nome == "sidebar") else nome
        coment = f" /* {hx} · {o} */" if formato != "hex" else f" /* {o} */"
        return f"{recuo}--{nome_css}: {valor};{coment}"

    # --radius primeiro, como no globals.css do shadcn/ui
    for nome, tok in sorted(modelo.tema[modo], key=lambda nt: nt[0] != "radius"):
        l = linha(nome, tok)
        if l:
            saida.append(l)
    saida.append(f"{recuo}/* Extensões EMPRESAX */")
    for nome, tok in modelo.ext[modo]:
        saida.append(linha(nome, tok))
    return saida


def nomes_cor(modelo):
    return [n for n, _ in modelo.tema["claro"] if n != "radius"] + [n for n, _ in modelo.ext["claro"]]


def gerar_css_v4(modelo):
    p = []
    p.append(cabecalho_css("EMPRESAX — tema shadcn/ui para Tailwind CSS v4", [
        "Formato do shadcn/ui atual: :root (claro), .dark (escuro), @theme inline (utilitários).",
        "Valores em OKLCH; o HEX de origem e o primitivo estão no comentário de cada linha.",
        "Uso: colar no globals.css depois de @import \"tailwindcss\"; (ver shadcn/README.md).",
        "shadcn/ui © shadcn — licença MIT — https://ui.shadcn.com",
    ]))
    p.append("@custom-variant dark (&:is(.dark *));\n")
    p.append(":root {\n" + "\n".join(bloco_vars(modelo, "claro", "oklch")) + "\n}\n")
    p.append(".dark {\n" + "\n".join(bloco_vars(modelo, "escuro", "oklch", radius=False)) + "\n}\n")
    t = ["@theme inline {",
         f"  --font-sans: {modelo.fonte_css('sans')};",
         f"  --font-mono: {modelo.fonte_css('mono')};",
         "  --radius-sm: calc(var(--radius) - 4px);",
         "  --radius-md: calc(var(--radius) - 2px);",
         "  --radius-lg: var(--radius);",
         "  --radius-xl: calc(var(--radius) + 4px);"]
    for n in nomes_cor(modelo):
        t.append(f"  --color-{n}: var(--{n});")
    for s in ("xs", "sm", "md"):
        t.append(f"  --shadow-{s}: {modelo.sombra_css(s)};")
    t.append("}\n")
    p.append("\n".join(t))
    p.append("@layer base {\n  * {\n    @apply border-border outline-ring/50;\n  }\n  body {\n    @apply bg-background text-foreground;\n  }\n}\n")
    return "\n".join(p)


def gerar_css_v3(modelo):
    p = []
    p.append(cabecalho_css("EMPRESAX — tema shadcn/ui para Tailwind CSS v3 (formato antigo)", [
        "Cores em HSL sem hsl() (\"H S% L%\"), como o shadcn/ui usava com Tailwind v3;",
        "no tailwind.config: colors.background = \"hsl(var(--background))\" etc. (ver README.md).",
        "A barra lateral usa --sidebar-background (nome do v3).",
        "shadcn/ui © shadcn — licença MIT — https://ui.shadcn.com",
    ]))
    p.append("@layer base {")
    p.append("  :root {\n" + "\n".join(bloco_vars(modelo, "claro", "hsl", recuo="    ")) + "\n  }\n")
    p.append("  .dark {\n" + "\n".join(bloco_vars(modelo, "escuro", "hsl", recuo="    ", radius=False)) + "\n  }")
    p.append("}\n")
    p.append("@layer base {\n  * {\n    @apply border-border;\n  }\n  body {\n    @apply bg-background text-foreground;\n  }\n}\n")
    return "\n".join(p)


def gerar_registry(modelo):
    def vars_(modo, com_radius):
        d = {}
        for n, t in modelo.tema[modo] + modelo.ext[modo]:
            v = resolver(modelo.raiz, t["$value"])
            if n == "radius":
                if com_radius:
                    d[n] = v
                continue
            d[n] = hex_oklch(v.upper())
        return d
    tema = {"font-sans": modelo.fonte_css("sans"), "font-mono": modelo.fonte_css("mono")}
    for n, _ in modelo.ext["claro"]:
        tema[f"color-{n}"] = f"var(--{n})"
    item = {
        "$schema": "https://ui.shadcn.com/schema/registry-item.json",
        "name": "empresax",
        "type": "registry:theme",
        "title": "EMPRESAX",
        "description": ("Tema EMPRESAX para shadcn/ui (v" + modelo.raiz["$extensions"]["br.com.empresax.design-system"]["versao"]
                        + "): azul EMPRESAX, cinzas K do manual, status de prazo, paleta categórica chart-1…6 e escala sequencial "
                        "serie-seq-1…4 validadas (claro; escuro em cinza azulado). " + AVISO_GERADO),
        "cssVars": {
            "theme": tema,
            "light": vars_("claro", True),
            "dark": vars_("escuro", False),
        },
        "docs": "Tema EMPRESAX instalado. Fonte: Helvetica (oficial) com Arial como substituta declarada; cores de status (status-*) só com texto ou forma; serie-seq-4 só com contorno ou rótulo; a marca usa sempre o arquivo oficial. Ver design-system-empresax/index.html.",
    }
    return json.dumps(item, ensure_ascii=False, indent=2) + "\n"


def gerar_tokens_css(modelo):
    """Variáveis do site: HEX, primitivos + tema; .dark só na tela (a impressão sai sempre clara)."""
    p = [cabecalho_css("Design system EMPRESAX — variáveis CSS do site (HEX)", [
        "Mesmos nomes do shadcn/ui (--background, --primary...) + extensões EMPRESAX.",
        "O modo escuro (.dark) vale só na tela; impresso, sempre claro.",
    ])]
    prim = []
    for caminho, tok, tipo in percorrer(modelo.raiz["primitivo"]["cor"], ("cor",)):
        if tipo != "color" or caminho.split(".")[1] in ("status", "serie", "serie-seq"):
            continue
        prim.append(f"  --{caminho.replace('.', '-')}: {resolver(modelo.raiz, tok['$value']).upper()};")
    p.append(":root {")
    p.append("  /* Primitivos */")
    p.extend(prim)
    p.append("  /* Tema (claro) */")
    p.extend(bloco_vars(modelo, "claro", "hex"))
    p.append(f"  --radius-sm: {modelo.val('raio.sm')};")
    p.append(f"  --radius-md: {modelo.val('raio.md')};")
    p.append(f"  --radius-lg: {modelo.val('raio.lg')};")
    p.append(f"  --radius-xl: {modelo.val('raio.xl')};")
    p.append(f"  --radius-full: {modelo.val('raio.full')};")
    p.append(f"  --font-sans: {modelo.fonte_css('sans')};")
    p.append(f"  --font-mono: {modelo.fonte_css('mono')};")
    for s in ("xs", "sm", "md"):
        p.append(f"  --shadow-{s}: {modelo.sombra_css(s)};")
    p.append("}")
    p.append("")
    p.append("@media screen {")
    p.append("  .dark {")
    p.append("    color-scheme: dark;")
    p.extend(bloco_vars(modelo, "escuro", "hex", recuo="    ", radius=False))
    p.append("  }")
    p.append("}")
    return "\n".join(p) + "\n"


# --------------------------------------------------------------------- trechos do index.html

def esc(t):
    return html.escape(t, quote=True)


def celula_cor(hx, orig):
    o = f' <span class="tok-origem">{esc(orig)}</span>' if orig else ""
    return f'<span class="mini" style="background:{hx}"></span><span class="cod">{hx}</span>{o}'


def frag_tabela_tokens(modelo, grupo):
    linhas = []
    pares = modelo.tema if grupo == "tema" else modelo.ext
    for (nome, tc), (_, te) in zip(pares["claro"], pares["escuro"]):
        if nome == "radius":
            continue
        vc = resolver(modelo.raiz, tc["$value"]).upper()
        ve = resolver(modelo.raiz, te["$value"]).upper()
        oc = (origem(modelo.raiz, tc) or "").replace("primitivo.cor.", "")
        oe = (origem(modelo.raiz, te) or "").replace("primitivo.cor.", "")
        uso = tc.get("$description", "")
        linhas.append(f'<tr><td><code>--{esc(nome)}</code></td><td>{celula_cor(vc, oc)}</td>'
                      f'<td>{celula_cor(ve, oe)}</td><td>{esc(uso)}</td></tr>')
    return "\n".join(linhas)


def fmt(x, casas=2):
    return f"{x:.{casas}f}".replace(".", ",")


def frag_contraste(contr):
    out = []
    for l in contr:
        cel = []
        for m in ("claro", "escuro"):
            r = l[m]
            ok = r >= l["min"] - 1e-9
            cel.append(f'<td class="n">{fmt(r)}:1{"" if ok else " <strong>falha</strong>"}</td>')
        out.append(f'<tr><td><code>{esc(l["frente"])}</code> sobre <code>{esc(l["fundo"])}</code></td>'
                   f'<td>{esc(l["uso"])}</td><td class="n">{fmt(l["min"], 1)}</td>{"".join(cel)}</tr>')
    return "\n".join(out)


def frag_cvd(cvd, chave):
    out = []
    n = len(cvd["claro"][chave])
    for i in range(n):
        n1, c1, n2, c2, dc = cvd["claro"][chave][i]
        _, e1, _, e2, de = cvd["escuro"][chave][i]
        def cels(ds):
            return "".join(f'<td class="n">{"<strong>" if d < ATENCAO_DELTA else ""}{fmt(d, 1)}{"</strong>" if d < ATENCAO_DELTA else ""}</td>' for d in ds)
        par = (f'<span class="mini" style="background:{c1}"></span><span class="mini" style="background:{c2}"></span>'
               f'{esc(n1)} × {esc(n2)}')
        out.append(f"<tr><td>{par}</td>{cels(dc)}<td class=\"sep\"></td>{cels(de)}</tr>")
    return "\n".join(out)


def frag_dashboard(linhas):
    out = []
    for l in linhas:
        ok = l["r"] >= l["min"] - 1e-9
        a, b = l["hex"]
        out.append(f'<tr><td><span class="mini" style="background:{a}"></span><code>{esc(l["frente"])}</code> sobre '
                   f'<span class="mini" style="background:{b}"></span><code>{esc(l["fundo"])}</code></td>'
                   f'<td>{esc(l["uso"])}</td><td class="n">{fmt(l["min"], 1)}</td>'
                   f'<td class="n">{fmt(l["r"])}:1{"" if ok else " <strong>falha</strong>"}</td></tr>')
    return "\n".join(out)


def _hex_tok(modelo, tok):
    v = resolver(modelo.raiz, tok["$value"])
    o = (origem(modelo.raiz, tok) or "").replace("primitivo.cor.", "")
    return celula_cor(v.upper(), o)


def frag_tipografia(modelo):
    esc_ = modelo.raiz["tipografia"]["escala"]
    nomes = {"tela-px": "Tela (web, dashboard)", "impressao-pt": "Impressão e Word", "slides-pt": "Slides 16:9",
             "powerbi-pt": "Power BI"}
    out = []
    for chave, rotulo in nomes.items():
        g = esc_[chave]
        unidade = "" if chave == "tela-px" else " pt"
        itens = " · ".join(f"{esc(n)} <strong>{esc(fmt(t['$value'], 1).replace(',0', '') if not isinstance(t['$value'], str) else t['$value'])}{unidade}</strong>"
                           for n, t in tokens_do_grupo(g))
        out.append(f"<tr><td>{esc(rotulo)}</td><td><code>tipografia.escala.{esc(chave)}</code></td><td>{itens}</td></tr>")
    return "\n".join(out)


def frag_espaco_raio(modelo):
    esp = " · ".join(f"{esc(n)} = {esc(t['$value'])}" for n, t in tokens_do_grupo(modelo.raiz["espaco"]))
    rai = " · ".join(f"{esc(n)} = {esc(t['$value'])}" for n, t in tokens_do_grupo(modelo.raiz["raio"]))
    som = " · ".join(f"{esc(s)}: <code>{esc(modelo.sombra_css(s))}</code>" for s in ("xs", "sm", "md"))
    return (f"<tr><td>Espaço</td><td><code>espaco.*</code></td><td>{esp}</td></tr>\n"
            f"<tr><td>Raio</td><td><code>raio.*</code></td><td>{rai}</td></tr>\n"
            f"<tr><td>Sombra</td><td><code>sombra.*</code></td><td>{som}</td></tr>")


def frag_meios(modelo):
    m = modelo.raiz["meio"]
    out = []
    for n, tok in tokens_do_grupo(m["dashboard"]["cor"]):
        out.append(f'<tr><td>Dashboard</td><td><code>{esc(n)}</code></td><td>{_hex_tok(modelo, tok)}</td><td>{esc(tok.get("$description", ""))}</td></tr>')
    for slot, tok in tokens_do_grupo(m["pptx"]["cor"]):
        out.append(f'<tr><td>PowerPoint</td><td><code>{esc(slot)}</code></td><td>{_hex_tok(modelo, tok)}</td><td>{esc(tok.get("$description", ""))}</td></tr>')
    fonte = modelo.val("meio.pptx.fonte.major")
    out.append(f'<tr><td>PowerPoint</td><td><code>major/minor</code></td><td>{esc(fonte)}</td><td>Fontes do tema (títulos e corpo).</td></tr>')
    for n, tok in tokens_do_grupo(m["powerbi"]["dataColors"]):
        out.append(f'<tr><td>Power BI</td><td><code>dataColors[{int(n) - 1}]</code></td><td>{_hex_tok(modelo, tok)}</td><td>Série {esc(n)}</td></tr>')
    for n, tok in tokens_do_grupo(m["powerbi"]["cor"]):
        out.append(f'<tr><td>Power BI</td><td><code>{esc(n)}</code></td><td>{_hex_tok(modelo, tok)}</td><td>{esc(tok.get("$description", ""))}</td></tr>')
    tc = " · ".join(f"{esc(n)} {esc(fmt(resolver(modelo.raiz, t['$value']), 1).replace(',0', ''))} pt" for n, t in tokens_do_grupo(m["powerbi"]["textClasses"]))
    out.append(f'<tr><td>Power BI</td><td><code>textClasses</code></td><td>{esc(modelo.val("meio.powerbi.fonte"))}</td><td>{tc}</td></tr>')
    for chave, est in m["word"]["estilo"].items():
        if chave.startswith("$"):
            continue
        info = est.get("$extensions", {}).get("word", {})
        partes = []
        for n, t in tokens_do_grupo(est):
            v = resolver(modelo.raiz, t["$value"])
            if isinstance(v, str) and v.startswith("#"):
                partes.append(f'{esc(n)} <span class="mini" style="background:{v.upper()}"></span><span class="cod">{v.upper()}</span>')
            elif isinstance(v, (int, float)):
                partes.append(f"{esc(n)} {esc(fmt(v, 2).rstrip('0').rstrip(','))}")
            else:
                partes.append(f"{esc(n)} {esc(str(v))}")
        out.append(f'<tr><td>Word</td><td>{esc(info.get("nome", chave))} <span class="tok-origem">{esc(info.get("id", ""))}</span></td>'
                   f'<td colspan="2">{" · ".join(partes)}</td></tr>')
    return "\n".join(out)


def substituir_trechos(texto, trechos):
    faltando = []
    for nome, conteudo in trechos.items():
        padrao = re.compile(r"(<!-- gerado:" + re.escape(nome) + r" -->)(.*?)(<!-- /gerado:" + re.escape(nome) + r" -->)", re.S)
        if not padrao.search(texto):
            faltando.append(nome)
            continue
        texto = padrao.sub(lambda m: m.group(1) + conteudo + m.group(3), texto, count=1)
    return texto, faltando


# ----------------------------------------------------------------------------- principal

def main(args):
    checar = "--checar" in args
    forcar = "--forcar" in args
    raiz = carregar()
    modelo = Modelo(raiz)
    contr, cvd, falhas = validar(modelo)

    print(f"Tokens: {sum(1 for _ in percorrer(raiz))} em {ARQ_TOKENS.name}")
    pior_texto = min((l[m], l["frente"], l["fundo"], m) for l in contr for m in modelo.modos if l["min"] == MIN_TEXTO)
    pior_graf = min((l[m], l["frente"], l["fundo"], m) for l in contr for m in modelo.modos if l["min"] == MIN_GRAFICO)
    print(f"Contraste: {len(contr)} pares × 2 modos. Menor texto {pior_texto[0]:.2f}:1 ({pior_texto[1]} sobre {pior_texto[2]}, {pior_texto[3]}); "
          f"menor gráfico/controle {pior_graf[0]:.2f}:1 ({pior_graf[1]} sobre {pior_graf[2]}, {pior_graf[3]}).")
    for m in modelo.modos:
        ms = min(min(p[4]) for p in cvd[m]["series"])
        mq = min(min(p[4]) for p in cvd[m]["seq"])
        mt = min(min(p[4]) for p in cvd[m]["status"])
        print(f"Daltonismo [{m}]: séries ΔE2000 mínimo {ms:.1f}; escala sequencial {mq:.1f}; status {mt:.1f} (limite {MIN_DELTA}).")
    dash = validar_dashboard(modelo)[0]
    pior = min(dash, key=lambda l: l["r"])
    print(f"Dashboard: {len(dash)} pares; menor {pior['r']:.2f}:1 ({pior['frente']} sobre {pior['fundo']}).")
    if falhas:
        print("\nFALHAS:")
        for f in falhas:
            print("  - " + f)
        if not forcar:
            print("\nNada foi gravado. Corrija tokens.json (ou use --forcar).")
            return 1

    saidas = {
        RAIZ / "shadcn" / "empresax.css": gerar_css_v4(modelo),
        RAIZ / "shadcn" / "empresax-tailwind-v3.css": gerar_css_v3(modelo),
        RAIZ / "shadcn" / "registry" / "empresax-theme.json": gerar_registry(modelo),
        AQUI / "tokens.css": gerar_tokens_css(modelo),
    }

    arq_html = RAIZ / "index.html"
    bruto = arq_html.read_bytes().decode("utf-8")
    crlf = "\r\n" in bruto
    texto = bruto.replace("\r\n", "\n")
    trechos = {
        "tokens-tema": "\n" + frag_tabela_tokens(modelo, "tema") + "\n",
        "tokens-empresax": "\n" + frag_tabela_tokens(modelo, "empresax") + "\n",
        "validacao-contraste": "\n" + frag_contraste(contr) + "\n",
        "validacao-series": "\n" + frag_cvd(cvd, "series") + "\n",
        "validacao-status": "\n" + frag_cvd(cvd, "status") + "\n",
        "validacao-seq": "\n" + frag_cvd(cvd, "seq") + "\n",
        "validacao-dashboard": "\n" + frag_dashboard(validar_dashboard(modelo)[0]) + "\n",
        "tipografia": "\n" + frag_tipografia(modelo) + "\n" + frag_espaco_raio(modelo) + "\n",
        "meios": "\n" + frag_meios(modelo) + "\n",
        "css-v4": esc(saidas[RAIZ / "shadcn" / "empresax.css"]),
    }
    novo, faltando = substituir_trechos(texto, trechos)
    if faltando:
        print("Aviso: marcadores ausentes no index.html: " + ", ".join(faltando))
    if crlf:
        novo = novo.replace("\n", "\r\n")
    saidas_bytes = {p: c.encode("utf-8") for p, c in saidas.items()}
    saidas_bytes[arq_html] = novo.encode("utf-8")

    mudou = []
    for caminho, conteudo in saidas_bytes.items():
        atual = caminho.read_bytes() if caminho.exists() else None
        if atual != conteudo:
            mudou.append(caminho)
            if not checar:
                caminho.parent.mkdir(parents=True, exist_ok=True)
                caminho.write_bytes(conteudo)
    rel = [str(p.relative_to(RAIZ.parent)) for p in mudou]
    if checar:
        print("Mudariam: " + (", ".join(rel) if rel else "nenhum arquivo (tudo em dia)"))
        return 1 if mudou else 0
    print("Gravados: " + (", ".join(rel) if rel else "nenhum (já estavam idênticos)"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
