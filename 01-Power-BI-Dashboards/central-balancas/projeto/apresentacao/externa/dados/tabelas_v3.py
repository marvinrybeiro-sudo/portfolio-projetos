"""Anexa ao v2 (intacto) os slides de tabelas e grava o v3.
Uso: python -I tabelas_v3.py [controle.xlsx]   (rodar da raiz do projeto)"""
import sys, re, collections, datetime as dt, warnings
import openpyxl
from pptx import Presentation
from pptx.util import Inches as I, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
warnings.filterwarnings("ignore")

CTRL = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\usuario\OneDrive - EmpresaX Corporation\BALANÇAS E PESOS - EMPRESAX - General\CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx"
V2 = "apresentacao/externa/calibracao-gerencia-v2.pptx"
V3 = "apresentacao/externa/calibracao-gerencia-v3.pptx"
AZUL, PRETO, CINZA, BRANCO, ZEBRA = (RGBColor.from_string(c) for c in ("0057A5", "000000", "595959", "FFFFFF", "F2F2F2"))
TOTAL = RGBColor.from_string("DCE8F4")

def s(x): return str(x).strip() if x not in (None, "") else ""
def rows(f, aba):
    it = openpyxl.load_workbook(f, read_only=True, data_only=True)[aba].iter_rows(values_only=True)
    h = [s(x) for x in next(it)]
    return [dict(zip(h, r)) for r in it]
def manut(r): return s(r.get("Manutenível")).upper().replace(",0", "") not in ("0", "FALSE", "NÃO", "N")

# ---------- Tabela 1: pesos por balança ----------
bal_all = [r for r in rows(CTRL, "BALANÇAS - GERAL") if s(r["TAG"])]
bal = [r for r in bal_all if manut(r)]
pes = [r for r in rows(CTRL, "PESOS - GERAL") if s(r["TAG"]) and manut(r)]
by_asset = {s(b["Asset Number"]): b for b in bal}
assert len(by_asset) == len(bal)
com_tag = [p for p in pes if s(p["Asset Number"])]
assert len(com_tag) == len(pes) and len({s(p["Asset Number"]) for p in pes}) == len(pes)

def codigos(b):  # codigos citaveis em OBSERVACOES: entre parenteses no TAG, ou LOCALIZACAO
    c = re.findall(r"\(([^)]+)\)", s(b["TAG"])) + [s(b.get("LOCALIZAÇÃO"))]
    return {x.upper().replace("-", "").replace(" ", "") for x in c if x}

proprios = collections.Counter(); compart = collections.Counter(); comp_unicos = collections.Counter(); sem = collections.Counter()
for p in com_tag:
    pa = s(p["Parent Asset"])
    if pa in by_asset:
        proprios[pa] += 1; continue
    obs = {x for x in re.split(r"\s+E\s+|[/,;]", s(p["OBSERVAÇÕES"]).upper()) if x}
    obs = {x.replace("-", "").replace(" ", "") for x in obs}
    alvo = [a for a, b in by_asset.items() if codigos(b) & obs] if pa else []
    if alvo:
        for a in alvo: compart[a] += 1
        areas = {s(by_asset[a]["ÁREA"]) for a in alvo}; assert len(areas) == 1
        comp_unicos[areas.pop()] += 1
    else:
        sem[s(p["ÁREA"])] += 1
n_prop, n_comp, n_sem = sum(proprios.values()), sum(comp_unicos.values()), sum(sem.values())
assert n_prop + n_comp + n_sem == len(com_tag)
print("T1", len(bal), "balancas;", len(com_tag), "pesos =", n_prop, "+", n_comp, "+", n_sem)

def nome_bal(b):
    tag, an = s(b["TAG"]), s(b["Asset Number"])
    core = tag.split(" (")[0]
    if core in an: return tag
    m = re.search(r"\(.*\)", tag)
    return an + (" " + m.group(0) if m else "")

AREA_NOME = {"LABORATORIO": "LABORATÓRIO", "AMBULATORIO": "AMBULATÓRIO"}
an_ = lambda a: AREA_NOME.get(a, a)
areas = collections.defaultdict(list)
for b in bal: areas[s(b["ÁREA"])].append(b)
def total_area(a): return sum(proprios[s(b["Asset Number"])] for b in areas[a]) + comp_unicos[a] + sem[a]
ordem_a = sorted(areas, key=lambda a: (-total_area(a), a))
grupos1, resumo1 = [], []
for a in ordem_a:
    bs = sorted(areas[a], key=lambda b: s(b["TAG"]))
    linhas = []
    for b in bs:
        k = s(b["Asset Number"])
        linhas.append((nome_bal(b), str(proprios[k]), str(compart[k]) if compart[k] else "–"))
    if sem[a]: linhas.append(("Pesos sem vínculo", str(sem[a]), "–"))
    own = sum(proprios[s(b["Asset Number"])] for b in bs)
    sub = (f"Subtotal: {total_area(a)} pesos", str(own + sem[a]), str(comp_unicos[a]) if comp_unicos[a] else "–")
    grupos1.append((an_(a), linhas, sub))
    resumo1.append([an_(a), len(bs), sum(1 for b in bs if proprios[s(b["Asset Number"])] or compart[s(b["Asset Number"])]), own, comp_unicos[a], sem[a], total_area(a)])
assert set(sem) <= set(areas)
tot1 = ["Total", *[sum(r[i] for r in resumo1) for i in range(1, 7)]]
assert tot1[6] == len(com_tag)
print(resumo1, tot1)

# ---------- Tabela 2: WOs por departamento x asset ----------
quas = {r["Atividade"]: r for r in rows("basesorbit/quasar_atividades_contratada_c_cs_calib.xlsx", "ReportOutput") if r["Recurso"] == "CS-CALIB"}
wos_all = rows("basesorbit/WOs_contratada_c_cs_calib.xlsx", "ReportOutput")
wos = [r for r in wos_all if r["Asset Activity"] in quas and not str(r["Status"]).startswith("Cancelled")]
assert len({r["Work Order No"] for r in wos}) == len(wos)
tipo = lambda a: {"SCAL": "Balança", "AR": "Rota", "BLDG": "Apoio"}[a.split("-")[0]]
fora_manut = {s(b["Asset Number"]) for b in bal_all if not manut(b)}
d = collections.defaultdict(list)
for r in wos: d[(s(r["Asset Owning Department"]), s(r["Asset Number"]))].append(r["Sched Start Date"])
assert len({a for _, a in d}) == len(d)
dep = collections.defaultdict(list)
for (dp, a), ds in d.items(): dep[dp].append((a, min(ds), len(ds)))
fmt = lambda x: x.strftime("%d/%m/%y")
ordem_d = sorted(dep, key=lambda x: (-sum(n for *_, n in dep[x]), x))
grupos2, resumo2, marcados = [], [], []
for dp in ordem_d:
    it = sorted(dep[dp], key=lambda t: (t[1], t[0]))
    linhas = []
    for a, d1, n in it:
        rot = a
        if a in fora_manut: rot = a + " *"; marcados.append((a, n))
        elif a.startswith("BLDG"): rot = a + " (semanal)"
        linhas.append((rot, fmt(d1), str(n)))
    nw = sum(n for *_, n in it); d1 = min(t[1] for t in it)
    grupos2.append((dp, linhas, (f"Subtotal: {len(it)} asset number" + ("s" if len(it) > 1 else ""), fmt(d1), str(nw))))
    c = collections.Counter(tipo(a) for a, *_ in it)
    resumo2.append([dp, c["Balança"], c["Rota"], c["Apoio"], nw, d1])
tot2 = ["Total", *[sum(r[i] for r in resumo2) for i in range(1, 5)], min(r[5] for r in resumo2)]
assert tot2[4] == len(wos)
owd = collections.Counter(s(r["Owning Department"]) for r in wos)
corte = dt.datetime(2026, 12, 21)
apos = [r for r in wos if r["Sched Start Date"] >= corte]
owd_apos = collections.Counter(s(r["Owning Department"]) for r in apos)
print("T2", len(d), "assets;", len(wos), "WOs;", owd, "apos", len(apos), owd_apos, "marcados", marcados)
for r in resumo2: print(r)
print(tot2)

# ---------- Slides ----------
prs = Presentation(V2)
n_orig = len(prs.slides)
layout = next(l for l in prs.slide_layouts if l.name == "Só título")
DATA_CTRL = dt.datetime.fromtimestamp(__import__("os").path.getmtime(CTRL)).strftime("%d/%m/%Y")
F1 = f"Fonte: CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx, salvo em {DATA_CTRL}. Ativos manuteníveis; peso com TAG = peso ativo com Asset Number."
F2 = "Fonte: eAM/Orbit, WOs (extração 25/11/2026) e atividades Quasar (23/11/2026)."

def texto(slide, x, y, w, h, t, size=11, cor=CINZA):
    tf = slide.shapes.add_textbox(I(x), I(y), I(w), I(h)).text_frame
    tf.word_wrap = True
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"): setattr(tf, m, 0)
    for k, linha in enumerate(t.split("\n")):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        r = p.add_run(); r.text = linha; r.font.size = Pt(size); r.font.name = "Arial"; r.font.color.rgb = cor

def novo(titulo, notas):
    sl = prs.slides.add_slide(layout)
    sl.shapes.title.text = titulo
    return sl

def tabela(slide, x, y, larguras, dados, estilos, alinhar, size, alt, desc):
    gf = slide.shapes.add_table(len(dados), len(larguras), I(x), I(y), I(sum(larguras)), I(alt * len(dados)))
    gf._element.nvGraphicFramePr.cNvPr.set("descr", desc)
    t = gf.table
    tp = t._tbl.tblPr
    tp.set("firstRow", "1"); tp.set("bandRow", "0")
    for i, w in enumerate(larguras): t.columns[i].width = I(w)
    for i, linha in enumerate(dados):
        t.rows[i].height = I(alt)
        e = estilos[i]
        for j, v in enumerate(linha):
            c = t.cell(i, j)
            c.margin_left = c.margin_right = I(0.06); c.margin_top = c.margin_bottom = I(0.01)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            c.fill.fore_color.rgb = {"h": AZUL, "s": ZEBRA, "t": TOTAL}.get(e, BRANCO)
            tf = c.text_frame; tf.word_wrap = True
            tf.text = ""
            p = tf.paragraphs[0]; p.alignment = alinhar[j]
            r = p.add_run(); r.text = str(v) or chr(160)
            f = r.font; f.size = Pt(size); f.name = "Arial"
            f.bold = e in ("h", "s", "t")
            f.color.rgb = BRANCO if e == "h" else PRETO

L, C_, R = PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT
POR_COL = 19   # linhas de dados por coluna (+ cabecalho)

def paginar(grupos, ncols):
    colunas, atual = [], []
    for nome, linhas, sub in grupos:
        itens = [("", l) for l in linhas] + [("s", sub)]
        # grupo que cabe numa coluna nao e partido
        if atual and len(itens) <= POR_COL and len(atual) + len(itens) > POR_COL:
            colunas.append(atual); atual = []
        while itens:
            livre = POR_COL - len(atual)
            if livre < min(3, len(itens)):
                colunas.append(atual); atual = []; continue
            n = min(livre, len(itens))
            if len(itens) - n == 1: n -= 1   # nao deixar o subtotal sozinho
            for k, (e, l) in enumerate(itens[:n]):
                rot = nome if k == 0 else ""
                atual.append((e, (rot, *l)))
            itens = itens[n:]
    if atual: colunas.append(atual)
    return [colunas[i:i + ncols] for i in range(0, len(colunas), ncols)]

def detalhe(grupos, titulo, cab, larg, alinhar, rodape, notas, desc, fim):
    pags = paginar(grupos, 2)
    if fim:  # linha de total geral na ultima coluna
        if len(pags[-1][-1]) < POR_COL: pags[-1][-1].append(("t", fim))
        else: raise SystemExit("sem espaco para o total")
    for n, pag in enumerate(pags, 1):
        sl = novo(f"{titulo} ({n}/{len(pags)})", notas)
        for k, col in enumerate(pag):
            tabela(sl, 0.5 + k * 6.28, 1.64, larg, [cab] + [l for _, l in col], ["h"] + [e for e, _ in col],
                   alinhar, 11.5, 0.248, f"{desc}, parte {n}.{k + 1}")
        texto(sl, 0.5, 6.56, 12.33, 0.4, rodape)
    return len(pags)

# resumo 1
sl = novo(f"{len(com_tag)} pesos já têm TAG cadastrada",
          "Resumo por área. Peso compartilhado aparece sob cada balança citada, mas conta uma vez no total.\n" + F1)
dados = [["Área", "Balanças", "Balanças com pesos", "Pesos vinculados", "Compartilhados", "Sem vínculo", "Total de pesos"]]
dados += [[r[0], *[x if x else "–" for x in r[1:]]] for r in resumo1] + [tot1]
tabela(sl, 0.5, 1.7, [2.93, 1.3, 1.7, 1.65, 1.8, 1.35, 1.6], dados, ["h"] + [""] * len(resumo1) + ["t"],
       [L] + [R] * 6, 14, 0.345, "Pesos com TAG por área")
texto(sl, 0.5, 6.1, 12.33, 0.45,
      f"Total = {n_prop} vinculados + {n_comp} compartilhados (balanças A-1/A-2 e C-13/C-14; cada peso contado uma vez) + {n_sem} sem vínculo.", 14, PRETO)
texto(sl, 0.5, 6.56, 12.33, 0.4, F1)

# detalhe 1
n1 = detalhe(grupos1, "Pesos com TAG por balança", ["Área", "TAG da balança", "Pesos", "Compart."],
             [1.55, 2.75, 0.75, 1.0], [L, L, R, R],
             "Compart.: peso que atende duas balanças; repete na linha de cada uma e conta uma vez no subtotal.\n" + F1,
             F1, "Pesos com TAG por balança", ("Total geral", f"{len(bal)} balanças · {len(com_tag)} pesos", str(n_prop + n_sem), str(n_comp)))

# resumo 2
sl = novo(f"{len(wos)} WOs lançadas, por departamento do ativo",
          "Departamento = departamento dono do ativo no eAM (Asset Owning Department), não o departamento da WO.\n" + F2)
dados = [["Departamento do ativo", "Balanças", "Rotas de pesos", "Atend. semanal", "WOs criadas", "1ª WO programada"]]
dados += [[r[0], *[x if x else "–" for x in r[1:5]], fmt(r[5])] for r in resumo2] + [[*tot2[:5], fmt(tot2[5])]]
tabela(sl, 0.5, 1.64, [3.33, 1.6, 1.9, 1.9, 1.6, 2.0], dados, ["h"] + [""] * len(resumo2) + ["t"],
       [L] + [R] * 5, 13, 0.31, "WOs criadas por departamento do ativo")
nota_wo = (f"Atenção: na extração de 25/11, o campo departamento da própria WO ainda é T801-CIVIL em {owd['T801-CIVIL']} das {len(wos)} "
           f"({owd_apos['T801-CIVIL']} das {len(apos)} a partir de 21/12); as outras {len(wos) - owd['T801-CIVIL']} são 010A-MANUT.")
texto(sl, 0.5, 6.1, 12.33, 0.45, nota_wo, 13, PRETO)
balancas = f"{tot2[1]} balanças incluem {len(marcados)} hoje não manuteníveis no controle (por isso {len(bal)} no resumo de pesos)."
texto(sl, 0.5, 6.56, 12.33, 0.4, chr(10).join([F2 + " Sem as duplicatas da atividade antiga de inspeção.", balancas]))

# detalhe 2
rod2 = ("Depto. do ativo no eAM (não o da WO). 1ª WO = menor data programada. * Balança hoje marcada como não manutenível no controle.\n"
        + F2 + f" Total: {len(wos)} WOs não canceladas, sem as duplicatas da atividade antiga.")
n2 = detalhe(grupos2, "WOs por departamento e asset", ["Departamento", "Asset Number", "1ª WO", "WOs"],
             [1.45, 3.1, 0.9, 0.6], [L, L, R, R], rod2, F2, "WOs por departamento e asset number",
             ("Total geral", f"{len(d)} asset numbers", fmt(tot2[5]), str(len(wos))))
prs.save(V3)
print("slides", n_orig, "->", len(prs.slides), "detalhes", n1, n2)
