"""Gera a versão HTML (design system EMPRESAX) de cada documento .md desta pasta.

Uso:  python -I documentacao/gerar_html.py
Saída: documentacao/html/<nome>.html + index.html + assets/
Sem dependências: conversor Markdown mínimo (títulos, tabelas, listas aninhadas,
código, citações, negrito, itálico, links, mermaid).
"""
import html
import re
import shutil
import sys
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
SAIDA = AQUI / "html"
RELATORIOS = RAIZ / "qualidade" / "relatorios"
DESC_QUAL = {
    "reconciliacao": "Números que o painel deve mostrar (por indicador e responsável), calculados direto nas bases, com o impacto da norma R005 e o roteiro de conferência no Desktop.",
    "perfil": "Qualidade das bases: vazios, duplicatas, registros que não casam com o cadastro, estrutura fora do esperado — com severidade e recomendação.",
}
TOKENS = RAIZ / "marca-empresax" / "design-system-empresax" / "tokens" / "tokens.css"
LOGO = RAIZ / "marca-empresax" / "design-system-empresax" / "img" / "empresax-assinatura-negativa.png"

SELOS = {
    "🔴": ("vencida", "Crítico"),
    "🟠": ("ate-30", "Alto"),
    "🟡": ("esta-semana", "Médio"),
    "🟢": ("em-dia", "Ok"),
}


# ---------------------------------------------------------------- inline
def inline(txt: str) -> str:
    codigos = []

    def guarda(m):
        codigos.append("<code>" + html.escape(m.group(1)) + "</code>")
        return f"\x00{len(codigos) - 1}\x00"

    txt = re.sub(r"`([^`]+)`", guarda, txt)
    out = []
    for p in [txt]:
        p = html.escape(p, quote=False)
        p = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", p)
        p = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", p)

        def link(m):
            alvo = m.group(2)
            if alvo.endswith(".md"):
                alvo = alvo[:-3] + ".html"
            return f'<a href="{alvo}">{m.group(1)}</a>'

        p = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, p)
        for emo, (cls, rot) in SELOS.items():
            p = p.replace(emo, f'<span class="selo selo-{cls}">{rot}</span>')
        out.append(p)
    return re.sub(r"\x00(\d+)\x00", lambda m: codigos[int(m.group(1))], "".join(out))


def slug(txt: str, usados: set) -> str:
    s = re.sub(r"<[^>]+>", "", txt).lower()
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE).strip()
    s = re.sub(r"[\s_]+", "-", s)[:60] or "secao"
    base, n = s, 2
    while s in usados:
        s = f"{base}-{n}"
        n += 1
    usados.add(s)
    return s


# ---------------------------------------------------------------- blocos
def celulas(linha: str):
    linha = linha.strip()
    if linha.startswith("|"):
        linha = linha[1:]
    if linha.endswith("|"):
        linha = linha[:-1]
    # não quebrar em | dentro de `código`
    cels, atual, em_cod = [], "", False
    for ch in linha:
        if ch == "`":
            em_cod = not em_cod
        if ch == "|" and not em_cod:
            cels.append(atual)
            atual = ""
        else:
            atual += ch
    cels.append(atual)
    return [c.strip().replace("\\|", "|") for c in cels]


def lista(linhas, i):
    """Lê uma lista (aninhada por indentação) a partir de linhas[i]."""
    padrao = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
    m0 = padrao.match(linhas[i])
    base = len(m0.group(1))
    tag = "ol" if m0.group(2)[0].isdigit() else "ul"
    itens = []
    while i < len(linhas):
        ln = linhas[i]
        m = padrao.match(ln)
        if m and len(m.group(1)) == base:
            itens.append([m.group(3), ""])
            i += 1
        elif m and len(m.group(1)) > base:
            sub, i = lista(linhas, i)
            itens[-1][1] += sub
        elif ln.strip() and len(ln) - len(ln.lstrip()) > base and itens:
            itens[-1][0] += " " + ln.strip()
            i += 1
        else:
            break
    corpo = "".join(f"<li>{inline(t)}{s}</li>" for t, s in itens)
    return f"<{tag}>{corpo}</{tag}>", i


def converter(md: str):
    linhas = md.replace("\r\n", "\n").split("\n")
    out, toc, usados = [], [], set()
    titulo = None
    i, par = 0, []

    def fecha_par():
        if par:
            out.append("<p>" + inline(" ".join(x.strip() for x in par)) + "</p>")
            par.clear()

    while i < len(linhas):
        ln = linhas[i]
        st = ln.strip()

        if st.startswith("```"):
            fecha_par()
            lang = st[3:].strip()
            i += 1
            bloco = []
            while i < len(linhas) and not linhas[i].strip().startswith("```"):
                bloco.append(linhas[i])
                i += 1
            i += 1
            txt = "\n".join(bloco)
            if lang == "mermaid":
                out.append(f'<figure class="diagrama"><pre class="mermaid">{html.escape(txt)}</pre></figure>')
            else:
                out.append(f'<pre class="codigo"><code>{html.escape(txt)}</code></pre>')
            continue

        m = re.match(r"^(#{1,4})\s+(.*)$", st)
        if m:
            fecha_par()
            n, txt = len(m.group(1)), m.group(2).strip()
            if n == 1 and titulo is None:
                titulo = txt
                i += 1
                continue
            h = inline(txt)
            sid = slug(h, usados)
            if n in (2, 3):
                toc.append((n, sid, re.sub(r"<[^>]+>", "", h)))
            out.append(f'<h{n} id="{sid}">{h}</h{n}>')
            i += 1
            continue

        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", st):
            fecha_par()
            out.append("<hr>")
            i += 1
            continue

        if st.startswith("|") and i + 1 < len(linhas) and re.match(r"^\|?\s*:?-{2,}", linhas[i + 1].strip()):
            fecha_par()
            cab = celulas(st)
            alin = []
            for c in celulas(linhas[i + 1]):
                alin.append("right" if c.endswith(":") and not c.startswith(":") else "center" if c.startswith(":") and c.endswith(":") else "")
            i += 2
            corpo = []
            while i < len(linhas) and linhas[i].strip().startswith("|"):
                corpo.append(celulas(linhas[i]))
                i += 1

            def td(tag, c, k):
                a = alin[k] if k < len(alin) and alin[k] else ""
                st_ = f' style="text-align:{a}"' if a else ""
                return f"<{tag}{st_}>{inline(c)}</{tag}>"

            th = "".join(td("th", c, k) for k, c in enumerate(cab))
            trs = "".join("<tr>" + "".join(td("td", c, k) for k, c in enumerate(r)) + "</tr>" for r in corpo)
            out.append(f'<div class="tabela"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
            continue

        if st.startswith(">"):
            fecha_par()
            bloco = []
            while i < len(linhas) and linhas[i].strip().startswith(">"):
                bloco.append(linhas[i].strip()[1:].strip())
                i += 1
            interno, _, _ = converter("\n".join(bloco))
            out.append(f'<aside class="nota">{interno}</aside>')
            continue

        if re.match(r"^\s*([-*+]|\d+[.)])\s+", ln):
            fecha_par()
            bloco, i = lista(linhas, i)
            out.append(bloco)
            continue

        if not st:
            fecha_par()
            i += 1
            continue

        par.append(ln)
        i += 1

    fecha_par()
    return "\n".join(out), toc, titulo


# ---------------------------------------------------------------- página
CSS = """
html{font-size:15px;scroll-behavior:smooth}
*,*::before,*::after{box-sizing:border-box}
body{margin:0;font-family:var(--font-sans);color:var(--cor-dashboard-texto);background:var(--cor-dashboard-pagina);line-height:1.5;font-variant-numeric:tabular-nums}
a{color:var(--cor-azul-empresax)}
.topo{background:var(--cor-azul-empresax);color:#fff;display:flex;align-items:center;gap:24px;padding:14px 32px;position:sticky;top:0;z-index:10;box-shadow:var(--shadow-md)}
.topo img{height:46px;width:auto}
.topo .traco{width:1px;height:40px;background:var(--cor-traco-marca);opacity:.8}
.topo .area{font-size:.8rem;text-transform:uppercase;letter-spacing:.08em;opacity:.9}
.topo .area b{display:block;font-size:1.05rem;letter-spacing:0;text-transform:none;opacity:1}
.topo nav{margin-left:auto;display:flex;gap:4px;flex-wrap:wrap}
.topo nav a{color:#fff;text-decoration:none;font-size:.8rem;padding:6px 10px;border-radius:var(--radius-md);opacity:.85}
.topo nav a:hover{background:rgb(255 255 255/.12);opacity:1}
.topo nav a.ativo{background:#fff;color:var(--cor-azul-empresax);opacity:1;font-weight:700}
.grade{display:grid;grid-template-columns:260px minmax(0,1fr);gap:32px;max-width:1440px;margin:0 auto;padding:28px 32px 64px}
.sumario{position:sticky;top:96px;align-self:start;max-height:calc(100vh - 120px);overflow:auto;font-size:.82rem;padding-right:8px}
.sumario h2{font-size:.72rem;text-transform:uppercase;letter-spacing:.08em;color:var(--cor-dashboard-texto-secundario);margin:0 0 8px}
.sumario a{display:block;text-decoration:none;color:var(--cor-dashboard-texto);padding:4px 8px;border-left:2px solid var(--cor-dashboard-borda)}
.sumario a.n3{padding-left:20px;color:var(--cor-dashboard-texto-secundario);font-size:.78rem}
.sumario a:hover{border-left-color:var(--cor-azul-empresax);color:var(--cor-azul-empresax);background:var(--cor-azul-10)}
main{background:var(--cor-dashboard-cartao);border:1px solid var(--cor-dashboard-borda);border-radius:var(--radius-xl);padding:36px 44px;box-shadow:var(--shadow-xs);min-width:0}
.cab-doc{border-bottom:3px solid var(--cor-azul-empresax);padding-bottom:16px;margin-bottom:24px}
.cab-doc .rotulo{font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;color:var(--cor-azul-descritor);font-weight:700}
.cab-doc h1{font-size:2rem;line-height:1.15;margin:6px 0 0;color:var(--cor-preto)}
h2{font-size:1.4rem;color:var(--cor-azul-empresax);margin:40px 0 14px;padding-top:8px;border-top:1px solid var(--cor-dashboard-borda);scroll-margin-top:96px}
h3{font-size:1.1rem;color:var(--cor-preto);margin:28px 0 10px;scroll-margin-top:96px}
h4{font-size:1rem;margin:20px 0 8px}
p,ul,ol{margin:0 0 14px;max-width:95ch}
ul,ol{padding-left:1.4em}
li+li{margin-top:4px}
li>ul,li>ol{margin:6px 0 0}
strong{color:var(--cor-preto)}
code{font-family:var(--font-mono);font-size:.86em;background:var(--cor-cinza-k05);border:1px solid var(--cor-cinza-k10);border-radius:var(--radius-sm);padding:0 4px;word-break:break-word}
pre.codigo{background:var(--cor-escuro-fundo);color:#E6EEF6;padding:16px 18px;border-radius:var(--radius-lg);overflow:auto;font-size:.84rem;line-height:1.45;margin:0 0 16px}
pre.codigo code{background:none;border:0;padding:0;color:inherit}
.tabela{overflow-x:auto;margin:0 0 18px;border:1px solid var(--cor-dashboard-borda);border-radius:var(--radius-lg)}
table{border-collapse:collapse;width:100%;font-size:.85rem}
th{background:var(--cor-azul-10);color:var(--cor-azul-descritor);text-align:left;font-weight:700;padding:9px 12px;border-bottom:2px solid var(--cor-azul-empresax);position:sticky;top:0;white-space:nowrap}
td{padding:8px 12px;border-bottom:1px solid var(--cor-dashboard-borda);vertical-align:top}
tbody tr:nth-child(even) td{background:#FAFCFD}
tbody tr:hover td{background:var(--cor-azul-10)}
hr{border:0;border-top:1px solid var(--cor-dashboard-borda);margin:28px 0}
.nota{border-left:4px solid var(--cor-azul-empresax);background:var(--cor-azul-10);padding:12px 16px;border-radius:0 var(--radius-md) var(--radius-md) 0;margin:0 0 18px;font-size:.9rem}
.nota p:last-child,.nota ul:last-child{margin-bottom:0}
.selo{display:inline-block;font-size:.72rem;font-weight:700;padding:2px 8px;border-radius:var(--radius-full);white-space:nowrap}
.selo-vencida{background:var(--status-vencida-fundo);color:var(--status-vencida-texto)}
.selo-ate-30{background:var(--status-ate-30-fundo);color:var(--status-ate-30-texto)}
.selo-esta-semana{background:var(--status-esta-semana-fundo);color:var(--status-esta-semana-texto)}
.selo-em-dia{background:var(--status-em-dia-fundo);color:var(--status-em-dia-texto)}
.diagrama{margin:0 0 18px;padding:16px;border:1px solid var(--cor-dashboard-borda);border-radius:var(--radius-lg);overflow:auto;background:#fff}
.diagrama pre{margin:0;font-size:.8rem}
.rodape{max-width:1440px;margin:0 auto;padding:0 32px 32px;font-size:.75rem;color:var(--cor-dashboard-texto-secundario)}
.confidencial{display:inline-block;background:var(--status-vencida-fundo);color:var(--status-vencida-texto);font-weight:700;font-size:.7rem;text-transform:uppercase;letter-spacing:.06em;padding:3px 8px;border-radius:var(--radius-sm);margin-left:8px}
.cartoes{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px;margin-top:8px}
.cartao{display:block;text-decoration:none;color:inherit;border:1px solid var(--cor-dashboard-borda);border-top:4px solid var(--cor-azul-empresax);border-radius:var(--radius-lg);padding:18px 20px;background:#fff;box-shadow:var(--shadow-xs);transition:box-shadow .15s,transform .15s}
.cartao:hover{box-shadow:var(--shadow-md);transform:translateY(-2px)}
.cartao .num{font-size:.72rem;font-weight:700;color:var(--cor-azul-descritor);letter-spacing:.1em}
.cartao h3{margin:6px 0 8px;font-size:1.05rem;color:var(--cor-azul-empresax)}
.cartao p{margin:0;font-size:.85rem;color:var(--cor-dashboard-texto-secundario)}
@media (max-width:1000px){.grade{grid-template-columns:1fr}.sumario{position:static;max-height:none}.topo nav{display:none}main{padding:24px}}
@media print{
  html{font-size:10pt}body{background:#fff}
  .topo{position:static;box-shadow:none;-webkit-print-color-adjust:exact;print-color-adjust:exact}
  .topo nav,.sumario{display:none}.grade{display:block;padding:0}
  main{border:0;box-shadow:none;padding:0}
  th,.selo,.nota,.confidencial{-webkit-print-color-adjust:exact;print-color-adjust:exact}
  h2,h3{break-after:avoid}tr,pre{break-inside:avoid}
  @page{size:A4;margin:14mm}
}
"""

MERMAID = """<script type="module">
try{const m=await import('https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs');
m.default.initialize({startOnLoad:false,theme:'base',themeVariables:{primaryColor:'#E6EEF6',primaryBorderColor:'#0057A5',primaryTextColor:'#163247',lineColor:'#57585A',fontFamily:'Helvetica, Arial, sans-serif'}});
await m.default.run({querySelector:'pre.mermaid'});}catch(e){console.warn('Mermaid offline: diagrama exibido como texto.',e)}
</script>"""


def pagina(titulo, rotulo, corpo, toc, nav, ativo, tokens, tem_mermaid):
    links = "".join(
        f'<a href="{arq}" class="{"ativo" if arq == ativo else ""}">{curto}</a>' for arq, curto in nav
    )
    sumario = ""
    if toc:
        itens = "".join(f'<a class="n{n}" href="#{sid}">{html.escape(t)}</a>' for n, sid, t in toc)
        sumario = f'<aside class="sumario"><h2>Nesta página</h2>{itens}</aside>'
    grade_estilo = "" if toc else ' style="grid-template-columns:1fr"'
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(re.sub(r'<[^>]+>', '', titulo))} · Gerenciamento da Rotina</title>
<style>{tokens}</style><style>{CSS}</style></head>
<body>
<header class="topo">
  <img src="assets/empresax-assinatura-negativa.png" alt="EMPRESAX">
  <span class="traco"></span>
  <div class="area">Documentação BI<b>Gerenciamento da Rotina</b></div>
  <nav>{links}</nav>
</header>
<div class="grade"{grade_estilo}>
{sumario}
<main>
<div class="cab-doc"><div class="rotulo">{html.escape(rotulo)}<span class="confidencial">Uso interno</span></div><h1>{inline(titulo)}</h1></div>
{corpo}
</main>
</div>
<footer class="rodape">Gerado em {date.today():%d/%m/%Y} a partir de <code>documentacao/*.md</code> · Design system EMPRESAX (tokens v0.3) · Documento interno — não publicar fora da EMPRESAX.</footer>
{MERMAID if tem_mermaid else ""}
</body></html>"""


def main():
    docs = sorted(p for p in AQUI.glob("[0-9][0-9]-*.md"))
    if not docs:
        sys.exit("Nenhum documento NN-*.md encontrado.")
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / "assets").mkdir(exist_ok=True)
    shutil.copy2(LOGO, SAIDA / "assets" / LOGO.name)
    tokens = TOKENS.read_text(encoding="utf-8")

    # (arquivo .md, nome do html, rótulo do cabeçalho, rótulo do menu, grupo)
    fontes = []
    for p in docs:
        curto = re.sub(r"^\d+-", "", p.stem).replace("-", " ").capitalize()
        fontes.append((p, p.stem + ".html", f"Documento {p.stem[:2]}", p.stem[:2] + " · " + curto.split(" ")[0], "doc"))
    for p in sorted(RELATORIOS.glob("reconciliacao-*.md")) + sorted(RELATORIOS.glob("perfil-*.md")):
        tipo, data = p.stem.split("-", 1)
        rot = "Reconciliação" if tipo == "reconciliacao" else "Perfil das bases"
        fontes.append((p, f"q-{p.stem}.html", f"Qualidade · {rot} · {data}", f"Q · {rot.split()[0]} {data[:7]}", "qual"))

    meta = []
    for p, arq, rotulo, menu, grupo in fontes:
        md = p.read_text(encoding="utf-8")
        corpo, toc, titulo = converter(md)
        titulo = titulo or p.stem
        primeira = ""
        m = re.search(r"^>\s*(.+)$", md, re.M) or re.search(r"^(?:- )?([A-ZÀ-Ú*][^\n|#]{30,})$", md, re.M)
        if m:
            primeira = re.sub(r"[*`]", "", m.group(1))[:180]
        if grupo == "qual":
            primeira = DESC_QUAL.get(arq.split("-")[1], primeira)
        meta.append((arq, rotulo, menu, grupo, corpo, toc, titulo, primeira, "```mermaid" in md))

    nav = [("index.html", "Início")] + [(arq, menu) for arq, _, menu, *_ in meta]

    for arq, rotulo, _, _, corpo, toc, titulo, _, merm in meta:
        (SAIDA / arq).write_text(pagina(titulo, rotulo, corpo, toc, nav, arq, tokens, merm), encoding="utf-8")
        print("ok", arq)

    def cartoes(g):
        return "".join(
            f'<a class="cartao" href="{arq}"><div class="num">{html.escape(rot.upper())}</div>'
            f"<h3>{inline(t)}</h3><p>{html.escape(d)}</p></a>"
            for arq, rot, _, grupo, _, _, t, d, _ in meta
            if grupo == g
        )

    corpo_idx = (
        "<p>Documentação gerada a partir da leitura do projeto PBIP <strong>Gerenciamento da Rotina</strong>: "
        "regras de negócio, mapa das fontes de dados, melhorias do modelo e do relatório, e o briefing de perguntas para o negócio.</p>"
        f'<div class="cartoes">{cartoes("doc")}</div>'
    )
    if any(m[3] == "qual" for m in meta):
        corpo_idx += (
            '<h2 id="qualidade">Qualidade dos dados</h2>'
            "<p>Relatórios do squad de qualidade, gerados de <code>qualidade/relatorios/</code>: "
            "números esperados para conferir no Desktop e perfil das bases.</p>"
            f'<div class="cartoes">{cartoes("qual")}</div>'
        )
    (SAIDA / "index.html").write_text(
        pagina("Documentação do painel", "Índice", corpo_idx, [], nav, "index.html", tokens, False), encoding="utf-8"
    )
    print("ok index.html")


if __name__ == "__main__":
    main()
