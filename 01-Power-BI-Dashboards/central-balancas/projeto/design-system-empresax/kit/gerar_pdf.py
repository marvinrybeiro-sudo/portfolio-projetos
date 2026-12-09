"""PDF do design system EMPRESAX: imprime o index.html em A4 com o Microsoft Edge headless e confere.

COMO RODAR (mesmo venv do gerar_kit.py, que já chama este script no fim):

    <venv>\\Scripts\\python -I design-system-empresax\\kit\\gerar_pdf.py [--previas PASTA] [--sem-sumario]

O que faz:
  1. Lê a versão na capa do index.html (<dt>Versão</dt><dd>0.3 …) → kit/Design-System-EMPRESAX-v0.3.pdf.
  2. Imprime com o Edge (--headless --print-to-pdf --no-pdf-header-footer). As margens, o cabeçalho e o
     rodapé com "n / total" vêm do @page do estilos.css.
  3. Acha a página em que começa cada seção (o h1 de 22 pt) e corrige os números do sumário
     (<ol class="sumario"> do index.html); se algum mudou, imprime de novo.
  4. Confere: total de páginas, página em branco, texto fora da área útil (cortado na margem).
  5. Remove os links file:/// (o Chromium troca links relativos, como kit/…, pelo caminho do disco
     de quem gerou) e grava título/autor nos metadados.
  --previas PASTA grava PNG de cada página e folhas de contato (8 páginas por imagem) para conferência.

Dependências: pymupdf (e Pillow só para --previas). Edge: Windows 10/11 já tem.
"""
import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
INDEX = RAIZ / "index.html"
EDGES = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
         r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]
MM = 72 / 25.4
MARGENS_MM = (18, 16, 20, 16)      # topo, direita, base, esquerda — iguais ao @page do estilos.css


def versao():
    t = INDEX.read_text(encoding="utf-8")
    m = re.search(r"<dt>Vers[ãa]o</dt>\s*<dd>\s*(\d+(?:\.\d+)+)", t)
    if not m:
        raise SystemExit("Versão não encontrada na capa do index.html.")
    return m.group(1)


def edge():
    for p in EDGES:
        if Path(p).exists():
            return p
    achado = shutil.which("msedge")
    if not achado:
        raise SystemExit("Microsoft Edge não encontrado.")
    return achado


def imprimir(pdf):
    if pdf.exists():
        pdf.unlink()
    # perfil próprio num caminho longo (não mexe no Edge aberto do usuário)
    base = Path(os.environ.get("LOCALAPPDATA", tempfile.gettempdir())) / "Temp"
    base.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base, ignore_cleanup_errors=True) as perfil:
        cmd = [edge(), "--headless", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
               "--disable-extensions", f"--user-data-dir={perfil}", "--no-pdf-header-footer",
               f"--print-to-pdf={pdf}", INDEX.as_uri()]
        r = subprocess.run(cmd, capture_output=True, timeout=300)
        # o msedge.exe passa o trabalho a um processo filho e sai antes de o PDF existir: esperar o
        # arquivo aparecer e o tamanho parar de mudar
        anterior, estavel, limite = -1, 0, time.time() + 240
        while time.time() < limite and estavel < 3:
            time.sleep(1)
            tam = pdf.stat().st_size if pdf.exists() else -1
            estavel = estavel + 1 if (tam > 0 and tam == anterior) else 0
            anterior = tam
        time.sleep(2)                               # deixa o Edge fechar antes de apagar o perfil
    if not pdf.exists() or pdf.stat().st_size == 0:
        raise SystemExit("O Edge não gerou o PDF:\n" + (r.stdout + r.stderr).decode("utf-8", "replace")[-1500:])


def norm(t):
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t).strip()


def secoes():
    t = INDEX.read_text(encoding="utf-8")
    achadas = re.findall(r'<section class="pagina[^"]*" id="([\w-]+)"[^>]*>.*?<h1>(.*?)</h1>', t, re.S)
    return [(i, norm(h)) for i, h in achadas if i != "capa"]


def paginas_das_secoes(doc, lista):
    t22 = []
    for pg in doc:
        partes = [s["text"] for b in pg.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]
                  if 20.5 <= s["size"] <= 23.5]
        t22.append(norm(" ".join(partes)))
    res, inicio = {}, 0
    for sid, h1 in lista:
        for i in range(inicio, len(t22)):
            if h1 in t22[i]:
                res[sid] = i + 1
                inicio = i
                break
    return res


def atualizar_sumario(paginas):
    bruto = INDEX.read_bytes().decode("utf-8")
    m = re.search(r'(<ol class="sumario">)(.*?)(</ol>)', bruto, re.S)
    if not m:
        return []
    mudou = []

    def troca(mm):
        sid, atual = mm.group(2), mm.group(4)
        novo = str(paginas.get(sid, atual))
        if novo != atual:
            mudou.append(f"{sid}: {atual} → {novo}")
        return mm.group(1) + novo + mm.group(5)
    bloco = re.sub(r'(<a href="#([\w-]+)">(.*?)</a><span class="pg">)(\d+)(</span>)', troca, m.group(2))
    if mudou:
        INDEX.write_bytes((bruto[:m.start(2)] + bloco + bruto[m.end(2):]).encode("utf-8"))
    return mudou


def conferir(doc):
    import pymupdf
    branco, fora = [], []
    for n, pg in enumerate(doc, 1):
        r = pg.rect
        top, dir_, base, esq = (v * MM for v in MARGENS_MM)
        util = pymupdf.Rect(r.x0 + esq - 2, r.y0 + top - 2, r.x1 - dir_ + 2, r.y1 - base + 2)   # tolerância 2 pt
        texto = pg.get_text("text", clip=util).strip()
        imgs = [i for i in pg.get_image_info() if pymupdf.Rect(i["bbox"]).intersects(util)]
        desenhos = [d for d in pg.get_drawings() if d["rect"].intersects(util)]
        if len(texto) < 3 and not imgs and not desenhos:
            branco.append(n)
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    caixa = pymupdf.Rect(s["bbox"])
                    if not s["text"].strip() or caixa.is_empty:
                        continue
                    if 7.0 <= s["size"] < 7.9:          # cabeçalho/rodapé do @page (7,5 pt)
                        continue
                    if not util.contains(caixa):
                        fora.append((n, s["text"][:40], [round(v) for v in caixa]))
    return branco, fora


def limpar_links(doc):
    import pymupdf
    removidos = 0
    for pg in doc:
        for lk in pg.get_links():
            # links relativos (kit/…) viram "abrir arquivo" (LINK_LAUNCH) ou file:/// com o caminho do disco
            if lk.get("kind") == pymupdf.LINK_LAUNCH or str(lk.get("uri", "")).lower().startswith("file:"):
                pg.delete_link(lk)
                removidos += 1
    return removidos


def previas(doc, pasta):
    from PIL import Image
    import pymupdf
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    imgs = []
    for n, pg in enumerate(doc, 1):
        pix = pg.get_pixmap(matrix=pymupdf.Matrix(0.9, 0.9))
        f = pasta / f"pagina-{n:02d}.png"
        pix.save(str(f))
        imgs.append(f)
    folhas = []
    for k in range(0, len(imgs), 8):
        grupo = [Image.open(f) for f in imgs[k:k + 8]]
        w, h = grupo[0].size
        folha = Image.new("RGB", (w * 4 + 50, h * 2 + 30), "#888888")
        for j, im in enumerate(grupo):
            folha.paste(im, (10 + (j % 4) * (w + 10), 10 + (j // 4) * (h + 10)))
        f = pasta / f"contato-{k // 8 + 1:02d}.png"
        folha.save(f)
        folhas.append(f)
    return folhas


def main(argv):
    import pymupdf
    ap = argparse.ArgumentParser()
    ap.add_argument("--previas")
    ap.add_argument("--sem-sumario", action="store_true")
    a = ap.parse_args(argv)
    v = versao()
    destino = AQUI / f"Design-System-EMPRESAX-v{v}.pdf"
    bruto = AQUI / "_bruto-edge.pdf"            # provisório (apagado no fim)
    try:
        imprimir(bruto)
        if not a.sem_sumario:
            for volta in range(3):
                with pymupdf.open(bruto) as doc:
                    lista = secoes()
                    pags = paginas_das_secoes(doc, lista)
                faltam = [s for s, _ in lista if s not in pags]
                if faltam:
                    print("Aviso: início não encontrado no PDF para: " + ", ".join(faltam))
                mudou = atualizar_sumario(pags)
                if not mudou:
                    break
                print("Sumário corrigido: " + "; ".join(mudou) + ". Reimprimindo.")
                imprimir(bruto)
        doc = pymupdf.open(bruto)
        branco, fora = conferir(doc)
        links = limpar_links(doc)
        doc.set_metadata({"title": f"Design system EMPRESAX v{v}", "author": "Design system EMPRESAX",
                          "subject": "Marca, cor, tipografia, tokens, componentes e aplicações (rascunho para validação com a Comunicação EMPRESAX)",
                          "keywords": "EMPRESAX; design system; identidade visual",
                          "creator": "design-system-empresax/kit/gerar_pdf.py (Microsoft Edge headless)",
                          "producer": "PyMuPDF"})
        n = doc.page_count
        doc.save(str(destino), garbage=3, deflate=True)
        if a.previas:
            folhas = previas(doc, a.previas)
            print(f"Prévias: {len(folhas)} folhas de contato em {a.previas}")
        doc.close()
    finally:
        if bruto.exists():
            bruto.unlink()
    print(f"PDF: {destino.name} — {n} páginas A4, {destino.stat().st_size / 1024:,.0f} KB; "
          f"{links} links para arquivos locais removidos.".replace(",", "."))
    print("  Páginas em branco: " + (", ".join(map(str, branco)) if branco else "nenhuma"))
    if fora:
        print(f"  Texto fora da área útil: {len(fora)} trecho(s)")
        for f in fora[:15]:
            print(f"   - p. {f[0]}: {f[1]!r} {f[2]}")
    else:
        print("  Texto fora da área útil: nenhum")
    return 0 if not branco else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
