import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import render_deneb as R, dados_deneb as D
from PIL import Image
out = pathlib.Path(__file__).resolve().parent / "deneb_png"; out.mkdir(exist_ok=True)
PAGE = "#F3F7F9"; WHITE = "#FFFFFF"
def go(nome, rows, arq, fundo, sinais=None):
    spec, w, h = R.prepara(nome, rows, fundo, sinais)
    p = R.png(spec, out / arq)
    im = Image.open(p); print(arq, (w, h), im.size, im.convert("L").getextrema())
go("cartoes", D.cartoes(), "cartoes.png", PAGE)
go("arvore", D.arvore(), "arvore.png", WHITE)
go("agenda", D.agenda(), "agenda.png", WHITE)
go("lista", D.lista(), "lista.png", WHITE)
go("home", D.home(), "home.png", PAGE)
go("simulacao", D.simulacao(12), "simulacao.png", PAGE)
go("simulacao-lista", D.simulacao_lista(12), "simulacao-lista.png", WHITE)
