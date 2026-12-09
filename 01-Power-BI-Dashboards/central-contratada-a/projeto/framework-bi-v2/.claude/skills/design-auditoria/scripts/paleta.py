"""Contraste WCAG e distinção de cores com simulação de daltonismo.

Uso:
    python -I paleta.py contraste COR1 COR2
    python -I paleta.py paleta COR COR ... [--fundo COR]

Cores em hexadecimal (#RRGGBB, RRGGBB ou #RGB).
Sem dependências externas.
"""
import itertools
import math
import sys

# Machado, Oliveira & Fernandes (2009), severidade 1,0, aplicadas em RGB linear.
CVD = {
    "protanopia": ((0.152286, 1.052583, -0.204868),
                   (0.114503, 0.786281, 0.099216),
                   (-0.003882, -0.048116, 1.051998)),
    "deuteranopia": ((0.367322, 0.860646, -0.227968),
                     (0.280085, 0.672501, 0.047413),
                     (-0.011820, 0.042940, 0.968881)),
    "tritanopia": ((1.255528, -0.076749, -0.178779),
                   (-0.078411, 0.930809, 0.147602),
                   (0.004733, 0.691367, 0.303900)),
}


def hex_para_rgb(cor):
    h = cor.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"Cor inválida: {cor}")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminancia(rgb_lin):
    r, g, b = rgb_lin
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def razao_contraste(lin1, lin2):
    l1, l2 = sorted((luminancia(lin1), luminancia(lin2)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def simular(lin, matriz):
    return tuple(min(1.0, max(0.0, sum(m * c for m, c in zip(linha, lin)))) for linha in matriz)


def lab(lin):
    r, g, b = lin
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > (6 / 29) ** 3 else t / (3 * (6 / 29) ** 2) + 4 / 29

    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def delta_e2000(lab1, lab2):
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2
    c_med = (math.hypot(a1, b1) + math.hypot(a2, b2)) / 2
    g = 0.5 * (1 - math.sqrt(c_med ** 7 / (c_med ** 7 + 25 ** 7)))
    a1p, a2p = (1 + g) * a1, (1 + g) * a2
    c1p, c2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360 if c1p else 0.0
    h2p = math.degrees(math.atan2(b2, a2p)) % 360 if c2p else 0.0

    dl = L2 - L1
    dc = c2p - c1p
    if c1p * c2p == 0:
        dh = 0.0
    else:
        dh = h2p - h1p
        if dh > 180:
            dh -= 360
        elif dh < -180:
            dh += 360
    dH = 2 * math.sqrt(c1p * c2p) * math.sin(math.radians(dh / 2))

    l_med = (L1 + L2) / 2
    cp_med = (c1p + c2p) / 2
    if c1p * c2p == 0:
        h_med = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        h_med = (h1p + h2p) / 2
    elif h1p + h2p < 360:
        h_med = (h1p + h2p + 360) / 2
    else:
        h_med = (h1p + h2p - 360) / 2

    t = (1 - 0.17 * math.cos(math.radians(h_med - 30))
         + 0.24 * math.cos(math.radians(2 * h_med))
         + 0.32 * math.cos(math.radians(3 * h_med + 6))
         - 0.20 * math.cos(math.radians(4 * h_med - 63)))
    d_theta = 30 * math.exp(-(((h_med - 275) / 25) ** 2))
    rc = 2 * math.sqrt(cp_med ** 7 / (cp_med ** 7 + 25 ** 7))
    sl = 1 + 0.015 * (l_med - 50) ** 2 / math.sqrt(20 + (l_med - 50) ** 2)
    sc = 1 + 0.045 * cp_med
    sh = 1 + 0.015 * cp_med * t
    rt = -math.sin(math.radians(2 * d_theta)) * rc
    return math.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dH / sh) ** 2
                     + rt * (dc / sc) * (dH / sh))


def classe_delta(d):
    if d < 10:
        return "DIFÍCIL"
    if d < 20:
        return "atenção"
    return "ok"


def cmd_contraste(c1, c2):
    r = razao_contraste(tuple(map(linear, hex_para_rgb(c1))),
                        tuple(map(linear, hex_para_rgb(c2))))
    print(f"Contraste {c1} × {c2}: {r:.2f}:1")
    print(f"  Texto normal (≥ 4,5:1)                 : {'passa' if r >= 4.5 else 'NÃO passa'}")
    print(f"  Texto grande / elemento gráfico (≥ 3:1): {'passa' if r >= 3 else 'NÃO passa'}")


def cmd_paleta(cores, fundo):
    lins = {c: tuple(map(linear, hex_para_rgb(c))) for c in cores}
    if fundo:
        lf = tuple(map(linear, hex_para_rgb(fundo)))
        print(f"Contraste com o fundo {fundo} (WCAG 1.4.11 pede ≥ 3:1 para elementos gráficos):")
        for c in cores:
            r = razao_contraste(lins[c], lf)
            print(f"  {c}: {r:5.2f}:1  {'ok' if r >= 3 else 'ABAIXO de 3:1'}")
        print()

    visoes = ["normal"] + list(CVD)
    print("ΔE2000 entre pares (< 10 difícil · 10–20 atenção · ≥ 20 ok):")
    print("  " + "par".ljust(22) + "".join(v[:12].rjust(14) for v in visoes))
    for a, b in itertools.combinations(cores, 2):
        linha = f"  {a} × {b}".ljust(24)
        for v in visoes:
            la, lb = lins[a], lins[b]
            if v != "normal":
                la, lb = simular(la, CVD[v]), simular(lb, CVD[v])
            d = delta_e2000(lab(la), lab(lb))
            linha += f"{d:6.1f} {classe_delta(d):<7}"
        print(linha)


def main(args):
    if len(args) >= 3 and args[0] == "contraste":
        cmd_contraste(args[1], args[2])
        return 0
    if len(args) >= 2 and args[0] == "paleta":
        resto = args[1:]
        fundo = None
        if "--fundo" in resto:
            i = resto.index("--fundo")
            fundo = resto[i + 1]
            resto = resto[:i] + resto[i + 2:]
        if len(resto) < 1:
            print(__doc__)
            return 2
        cmd_paleta(resto, fundo)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
