import sys, pathlib, collections; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import render_deneb as R, dados_deneb as D
from PIL import Image
out = pathlib.Path(__file__).resolve().parent / "deneb_png"
PAGE = "#F3F7F9"; WHITE = "#FFFFFF"
def go(nome, rows, arq, fundo, sinais=None):
    spec, w, h = R.prepara(nome, rows, fundo, sinais)
    p = R.png(spec, out / arq); im = Image.open(p); print(arq, (w, h), im.size, im.convert("L").getextrema())

go("cartoes", D.cartoes(), "cartoes-vencidas.png", PAGE, {"selecionada": "Vencida"})
# árvore expandida: REFINARIA > CALCINAÇÃO > A-1 e A-2 (peso compartilhado)
L = D.arvore()
b = {l["Balanca"]: l for l in L if l["TipoAtivo"] == "Balança"}
a1, a2 = b["Z16-BL-011 (A-1)"], b["Z16-BL-021 (A-2)"]
idD = "D>" + a1["Diretoria"]; idA = idD + ">" + a1["Area"]
alt = "".join(f"#D>{d}#" for d in sorted({l['Diretoria'] for l in L}) if "D>" + d != idD) + f"#{idA}#" + f"#{idA}>{a1['ChaveBalanca']}#"
go("arvore", L, "arvore-expandida.png", WHITE, {"alternados": alt})
# simulação 52 semanas
go("simulacao", D.simulacao(52), "simulacao-52.png", PAGE)
go("simulacao-lista", D.simulacao_lista(52), "simulacao-lista-52.png", WHITE)
# semana clicada (12 semanas)
rows = D.simulacao(12); tot = collections.Counter()
for r in rows: tot[r["Ordem"]] += r["HH"] or 0
ordem = max(tot, key=lambda k: (tot[k], -k)); print("semana", ordem, tot[ordem])
for r in rows:
    if r["Ordem"] == ordem: r["__selected__"] = "on"
go("simulacao", rows, "simulacao-semana.png", PAGE, {"semanaInterna": ordem})
go("simulacao-lista", D.simulacao_lista(12, semana=ordem), "simulacao-lista-semana.png", WHITE)
# Início no meio da animação de entrada (700 ms de 1200)
go("home", D.home(), "home-animando.png", PAGE, {"duracaoEntrada": 1200, "t0": 0, "t": 700})
