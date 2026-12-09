"""PLANO B (o principal é o SVG animado): GIF de pixel art da capa, sem navegador.
Quadros = SVG estático de cada instante (gerar_svg.build) rasterizado com vl-convert a 5 px por pixel de arte
(escala inteira); recorte só da ilustração; Pillow monta o GIF sem dither (pixel art comprime muito).
Quadros iguais seguidos são fundidos (somam duração). Uso: python -I gerar_gif.py
"""
import io, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import vl_convert as vlc
from PIL import Image, ImageChops
import gerar_svg as g

AQUI = Path(__file__).resolve().parent
K = 5                                     # pixels de tela por pixel de arte (inteiro)
CROP = (12, 2, 66, 68)                    # em pixels de arte


def quadro(t):
    png = vlc.svg_to_png(g.build(False, f"width='{g.G * K}' height='{g.G * K}'", t), scale=1)
    im = Image.open(io.BytesIO(png)).convert("RGB")
    return im.crop(tuple(v * K for v in CROP))


ts = [i * g.DT for i in range(int(g.T_CICLO / g.DT))]
quadros, dur = [], []
for t in ts:
    q = quadro(t)
    if quadros and ImageChops.difference(q, quadros[-1]).getbbox() is None: dur[-1] += int(g.DT * 1000)
    else: quadros.append(q); dur.append(int(g.DT * 1000))
base = Image.new("RGB", (quadros[0].width, quadros[0].height * len(quadros)))
for i, q in enumerate(quadros): base.paste(q, (0, i * q.height))
pal = base.quantize(colors=24, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
pq = [q.quantize(palette=pal, dither=Image.Dither.NONE) for q in quadros]
pq[0].save(AQUI / "pintor-capa.gif", save_all=True, append_images=pq[1:], duration=dur, loop=0, optimize=True, disposal=1)
quadro(g.T_FIM).save(AQUI / "capa-quadro-final-recorte.png", optimize=True)
tam = (AQUI / "pintor-capa.gif").stat().st_size
print(f"{len(quadros)} quadros distintos, {quadros[0].size}, {tam/1024:.1f} KB, {sum(dur)/1000:.1f} s")
