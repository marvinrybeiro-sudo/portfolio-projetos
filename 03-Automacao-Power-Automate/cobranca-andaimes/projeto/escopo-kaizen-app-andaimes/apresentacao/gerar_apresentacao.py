"""Gera Escopo-Kaizen-App-Andaimes.pptx no design system EMPRESAX, só com a biblioteca padrão
(e o Pillow que o próprio gerar_kit.py já usa para ler a proporção da assinatura).

COMO RODAR (PowerShell, em qualquer pasta):

    python -I "<pasta>\\escopo-kaizen-app-andaimes\\apresentacao\\gerar_apresentacao.py"

Método: importa design-system-empresax/kit/gerar_kit.py (sem alterar nada lá), monta o mesmo pacote do
modelo EMPRESAX-apresentacao.potx (tema, mestre, 12 layouts, estilo Tabela EMPRESAX, assinatura oficial) com
Slides(tk).pacote(modelo=False) e acrescenta os slides, as notas do apresentador e o mestre de notas.
Tudo é forma nativa do PowerPoint: caixas, setas, losangos e tabelas.

Fonte do conteúdo: ../ESCOPO.md, versão 0.2 (09/11/2026). Só números que estão no escopo.
Saída: Escopo-Kaizen-App-Andaimes.pptx nesta pasta (sobrescreve).
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True                      # não deixa __pycache__ no design system
AQUI = Path(__file__).resolve().parent
PROJ = AQUI.parent.parent
KIT = PROJ / "design-system-empresax" / "kit"
sys.path.insert(0, str(KIT))
import gerar_kit as K  # noqa: E402

SAIDA = AQUI / "Escopo-Kaizen-App-Andaimes.pptx"
DATA_ZIP = (2026, 11, 9, 12, 0, 0)

tk = K.Tokens()
SL = K.Slides(tk)
g = SL.g
PT = SL.pt                                           # rotulo 12, nota 11, corpo-compacto 14, corpo 18, subtitulo 20, titulo 28


def hx(c):
    return "#" + tk.hx(c)


AZUL = "tx2"                                         # azul EMPRESAX (#0057A5)
BRANCO = "bg1"
PRETO = "tx1"
K5 = "bg2"
K80 = hx("primitivo.cor.cinza.k80")
K60 = hx("primitivo.cor.cinza.k60")
K30 = hx("primitivo.cor.cinza.k30")
K10 = hx("primitivo.cor.cinza.k10")
AZUL10 = hx("primitivo.cor.azul-10")
AZUL_ESC = hx("primitivo.cor.serie-seq.claro.1")
ST = {s: {k: hx(f"primitivo.cor.status.claro.{s}.{k}") for k in ("grafico", "texto", "fundo")}
      for s in ("vencida", "esta-semana", "ate-30", "em-dia", "sem-data")}
RUIM, ATENCAO, BOM, NEUTRO = ST["vencida"], ST["ate-30"], ST["em-dia"], ST["sem-data"]

NS = f'xmlns:a="{K.NS_A}" xmlns:r="{K.NS_R}" xmlns:p="{K.NS_P}"'
LAYOUT = {nome: i for i, (nome, _, _) in enumerate(SL.layouts, 1)}


# =============================================================================== texto

def R(t, sz=None, b=None, cor=None, i=False):
    """Um trecho de texto (run)."""
    return (t, sz, b, cor, i)


def _run(r):
    if isinstance(r, str):
        r = R(r)
    t, sz, b, cor, it = r
    at = ['lang="pt-BR"']
    if sz is not None:
        at.append(f'sz="{int(round(sz * 100))}"')
    if b is not None:
        at.append(f'b="{1 if b else 0}"')
    if it:
        at.append('i="1"')
    filho = K.preench(cor) if cor else ""
    return f'<a:r><a:rPr {" ".join(at)} dirty="0">{filho}</a:rPr><a:t>{K.esc(t)}</a:t></a:r>'


def P(*runs, algn=None, bullet=None, antes=None, depois=None, lnspc=None, nivel=0, sz_fim=None):
    """Um parágrafo. bullet: True = marcador •; None = herda (placeholder); False = sem marcador."""
    at, filhos = [], ""
    if nivel:
        at.append(f'lvl="{nivel}"')
    if bullet is True:
        at += ['marL="228600"', 'indent="-228600"']
    elif bullet is False:
        at += ['marL="0"', 'indent="0"']
    if algn:
        at.append(f'algn="{algn}"')
    if lnspc:
        filhos += f'<a:lnSpc><a:spcPct val="{int(lnspc * 1000)}"/></a:lnSpc>'
    if antes is not None:
        filhos += f'<a:spcBef><a:spcPts val="{int(antes * 100)}"/></a:spcBef>'
    if depois is not None:
        filhos += f'<a:spcAft><a:spcPts val="{int(depois * 100)}"/></a:spcAft>'
    if bullet is True:
        filhos += ('<a:buClr><a:schemeClr val="tx2"/></a:buClr><a:buFont typeface="Arial" panose="020B0604020202020204"/>'
                   '<a:buChar char="&#8226;"/>')
    elif bullet is False:
        filhos += "<a:buNone/>"
    ppr = f'<a:pPr {" ".join(at)}>{filhos}</a:pPr>' if (at or filhos) else ""
    fim = f'<a:endParaRPr lang="pt-BR" sz="{int(sz_fim * 100)}" dirty="0"/>' if sz_fim else ""
    return f"<a:p>{ppr}{''.join(_run(r) for r in runs)}{fim}</a:p>"


def corpo_txt(paras, anchor="t", ins=(0.1, 0.06, 0.1, 0.06), auto=False, wrap=True):
    l, t, r, b = (K.e(v) for v in ins)
    fit = "<a:normAutofit/>" if auto else "<a:noAutofit/>"
    w = "square" if wrap else "none"
    if not paras:
        paras = ['<a:p><a:endParaRPr lang="pt-BR" dirty="0"/></a:p>']
    return (f'<p:txBody><a:bodyPr wrap="{w}" lIns="{l}" tIns="{t}" rIns="{r}" bIns="{b}" rtlCol="0" anchor="{anchor}">'
            f'{fit}</a:bodyPr><a:lstStyle/>{"".join(paras)}</p:txBody>')


# =============================================================================== slide

class Slide:
    def __init__(self, layout, notas=""):
        self.layout = LAYOUT[layout]
        self.notas = notas
        self.itens = []
        self.n = 1

    def _id(self):
        self.n += 1
        return self.n

    # --- espaço reservado do layout (posição e estilo vêm do layout)
    def ph(self, paras, tipo=None, idx=None, quarter=False):
        at = []
        if tipo:
            at.append(f'type="{tipo}"')
        if quarter:
            at.append('sz="quarter"')
        if idx is not None:
            at.append(f'idx="{idx}"')
        nome = {"title": "Título", "ctrTitle": "Título", "subTitle": "Subtítulo"}.get(tipo, f"Espaço reservado {idx}")
        if isinstance(paras, str):
            paras = [P(paras)]
        self.itens.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{self._id()}" name="{K.esc(nome)}"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            f'<p:nvPr><p:ph {" ".join(at)}/></p:nvPr></p:nvSpPr><p:spPr/>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/>{"".join(paras)}</p:txBody></p:sp>')

    def titulo(self, texto):
        self.ph([P(texto)], "title")

    # --- forma nativa com ou sem texto
    def forma(self, nome, x, y, w, h, geom="rect", fill=None, linha=None, paras=None, anchor="t",
              ins=(0.1, 0.06, 0.1, 0.06), adj=None, txbox=False, descr=None, decorativo=False):
        av = "".join(f'<a:gd name="{k}" fmla="val {v}"/>' for k, v in (adj or {}).items())
        if linha:
            lw, lc = linha[0], linha[1]
            ln = f'<a:ln w="{int(lw * 12700)}">{K.preench(lc)}</a:ln>'
        else:
            ln = "<a:ln><a:noFill/></a:ln>"
        d = f' descr="{K.esc(descr)}"' if descr else ""
        dec = K.DECORATIVO if decorativo else ""
        cnv = '<p:cNvSpPr txBox="1"/>' if txbox else "<p:cNvSpPr/>"
        tx = corpo_txt(paras, anchor, ins) if paras is not None else corpo_txt([], anchor, ins)
        self.itens.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{self._id()}" name="{K.esc(nome)}"{d}>{dec}</p:cNvPr>{cnv}<p:nvPr/></p:nvSpPr>'
            f'<p:spPr>{K.xfrm(x, y, w, h)}<a:prstGeom prst="{geom}"><a:avLst>{av}</a:avLst></a:prstGeom>'
            f'{K.preench(fill)}{ln}</p:spPr>{tx}</p:sp>')

    def texto(self, nome, x, y, w, h, paras, anchor="t", ins=(0, 0, 0, 0)):
        self.forma(nome, x, y, w, h, paras=paras, anchor=anchor, ins=ins, txbox=True)

    def seta(self, nome, x1, y1, x2, y2, cor=K60, pt=1.75):
        """Seta reta (conector) da esquerda para a direita ou de cima para baixo."""
        flip = ""
        x, y, w, h = min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1)
        if x2 < x1:
            flip += ' flipH="1"'
        if y2 < y1:
            flip += ' flipV="1"'
        self.itens.append(
            f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{self._id()}" name="{K.esc(nome)}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>'
            f'<p:spPr><a:xfrm{flip}><a:off x="{K.e(x)}" y="{K.e(y)}"/><a:ext cx="{K.e(w)}" cy="{K.e(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="straightConnector1"><a:avLst/></a:prstGeom>'
            f'<a:ln w="{int(pt * 12700)}">{K.preench(cor)}<a:tailEnd type="triangle" w="med" len="med"/></a:ln></p:spPr></p:cxnSp>')

    # --- tabela nativa no estilo Tabela EMPRESAX
    def tabela(self, nome, x, y, larguras, linhas, alturas=0.5, sz=14, descr=None, ph_idx=None, alinhar=None,
               ultima_total=False):
        """linhas: lista de listas; célula = str | list de runs | dict(runs=..., fill=..., b=...)."""
        alinhar = alinhar or ["l"] * len(larguras)
        if not isinstance(alturas, list):
            alturas = [alturas] * len(linhas)
        grid = "".join(f'<a:gridCol w="{K.e(w)}"/>' for w in larguras)
        trs = ""
        for i, (linha, h) in enumerate(zip(linhas, alturas)):
            tcs = ""
            for j, cel in enumerate(linha):
                fill = None
                if isinstance(cel, dict):
                    fill = cel.get("fill")
                    cel = cel["runs"]
                runs = [cel] if isinstance(cel, str) else cel
                if i == 0:                       # cabeçalho: negrito em K80, como a Tabela EMPRESAX
                    runs = [R(r, sz, True, K80) if isinstance(r, str) else r for r in runs]
                runs = [R(r, sz) if isinstance(r, str) else (r[0], r[1] or sz, *r[2:]) for r in runs]
                p = P(*runs, algn=alinhar[j])
                tcpr_fill = K.preench(fill) if fill else "<a:noFill/>"
                # Bordas da Tabela EMPRESAX gravadas na célula: o PowerPoint desta máquina ignora o estilo
                # personalizado de tableStyles.xml (o exemplo do kit também sai com grade preta).
                topo = _borda("lnT", REGUA if i == 1 else FINO)
                base = _borda("lnB", REGUA if i == 0 else FINO)
                tcs += (f'<a:tc><a:txBody><a:bodyPr/><a:lstStyle/>{p}</a:txBody>'
                        f'<a:tcPr marL="{K.e(0.08)}" marR="{K.e(0.08)}" marT="{K.e(0.05)}" marB="{K.e(0.05)}" anchor="ctr">'
                        f'{_borda("lnL", None)}{_borda("lnR", None)}{topo}{base}{tcpr_fill}</a:tcPr></a:tc>')
            trs += f'<a:tr h="{K.e(h)}">{tcs}</a:tr>'
        total = ' lastRow="1"' if ultima_total else ""
        ph = f'<p:ph type="tbl" sz="quarter" idx="{ph_idx}"/>' if ph_idx is not None else ""
        d = f' descr="{K.esc(descr)}"' if descr else ""
        self.itens.append(
            f'<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="{self._id()}" name="{K.esc(nome)}"{d}/>'
            f'<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr>{ph}</p:nvPr></p:nvGraphicFramePr>'
            f'<p:xfrm><a:off x="{K.e(x)}" y="{K.e(y)}"/><a:ext cx="{K.e(sum(larguras))}" cy="{K.e(sum(alturas))}"/></p:xfrm>'
            f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            f'<a:tbl><a:tblPr firstRow="1" bandRow="0"{total}><a:tableStyleId>{SL.tabela_guid}</a:tableStyleId></a:tblPr>'
            f'<a:tblGrid>{grid}</a:tblGrid>{trs}</a:tbl></a:graphicData></a:graphic></p:graphicFrame>')

    def xml(self):
        arvore = ('<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                  '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/>'
                  '<a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>' + "".join(self.itens) + "</p:spTree>")
        return (K.XMLDECL + f'<p:sld {NS}><p:cSld>{arvore}</p:cSld>'
                '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')


FINO = (6350, K10)            # 0,5 pt K10 (Tabela EMPRESAX: linhas internas)
REGUA = (19050, "tx1")         # 1,5 pt preto (Tabela EMPRESAX: régua sob o cabeçalho)


def _borda(tag, estilo):
    if estilo is None:
        return f'<a:{tag} w="6350"><a:noFill/></a:{tag}>'
    w, cor = estilo
    return f'<a:{tag} w="{w}" cmpd="sng">{K.preench(cor)}</a:{tag}>'


def status(simbolo, texto, cor, sz=14):
    """Status sempre com forma (símbolo) e texto, na cor de texto do status."""
    return R(f"{simbolo} {texto}", sz, True, cor["texto"])


def cartao(s, nome, x, y, w, h, fill=K5, linha=None):
    s.forma(nome, x, y, w, h, fill=fill, linha=linha, decorativo=True)


def circulo_num(s, n, x, y, d=0.42, fill=AZUL, sz=16):
    s.forma(f"Número {n}", x, y, d, d, geom="ellipse", fill=fill,
            paras=[P(R(str(n), sz, True, BRANCO), algn="ctr", bullet=False)], anchor="ctr", ins=(0, 0, 0, 0))


# =============================================================================== slides

SLIDES = []
BY = g.BY + 0.1           # topo do conteúdo (≈ 1,95 pol)
FIM = g.BB                # base do conteúdo (6,65 pol)
X0, CW = g.M, g.CW


# ---------------------------------------------------------------- 1 Capa
s = Slide("Capa", notas=(
    "Objetivo desta conversa: alinhar o escopo do Kaizen do app de cobrança e liberação de andaimes e sair com as "
    "decisões que faltam encaminhadas.\n"
    "Este material resume o ESCOPO.md, versão 0.2, com as decisões do dono do processo de 09/11/2026.\n"
    "Quem fala: Marvin Teixeira, dono do processo e administrador do app."))
s.ph([P("Kaizen · Coordenação de contratos")], "body", 13, quarter=True)
s.ph([P("App de cobrança e liberação de andaimes: escopo do Kaizen")], "ctrTitle")
s.ph([P("O que o app vai resolver, o que fica de fora e o que ainda precisamos decidir")], "subTitle", 1)
s.ph([P("Marvin Teixeira, dono do processo · versão 0.2 · 09/11/2026")], "body", 14, quarter=True)
SLIDES.append(s)


# ---------------------------------------------------------------- 2 O problema em números
s = Slide("Indicadores (4 cartões)", notas=(
    "Mensagem: o volume é grande, o cadastro é incompleto e a decisão não deixa rastro.\n"
    "Cerca de 600 linhas por mês: foram 618 no fechamento de 08/2026, em 15 a 20 grupos de área e responsável.\n"
    "26%: 160 das 618 linhas do extrato de 08/2026 ficariam sem responsável. A maior parte é de uma única área sem "
    "cadastro.\n"
    "8 áreas usadas na planilha não estão na lista de responsáveis.\n"
    "Decisões: hoje não há registro estruturado. As respostas ficam espalhadas na caixa de entrada. Vamos medir na "
    "semana 0.\n"
    "Consequência: andaime que não é mais necessário continua montado e continua sendo pago."))
s.titulo("Todo mês, cerca de 600 andaimes precisam de decisão, e 1 em cada 4 não chega a ninguém")
cards = [
    ("Linhas por mês", "~600", "618 no fechamento de 08/2026", ("▲", "Triagem manual", RUIM), RUIM),
    ("Linhas sem responsável", "26%", "160 de 618 linhas (08/2026)", ("▲", "Cobrança não chega", RUIM), RUIM),
    ("Áreas sem cadastro", "8", "áreas usadas fora da lista de responsáveis", ("□", "Cadastro incompleto", ATENCAO), ATENCAO),
    ("Decisões rastreadas", "—", "respostas soltas no e-mail", ("○", "Medir na semana 0", NEUTRO), NEUTRO),
]
for i, (rot, val, ctx, (sim, st, cor), faixa) in enumerate(cards):
    base = 20 + i * 4
    s.ph([P(rot)], "body", base, quarter=True)
    s.ph([P(val)], "body", base + 1, quarter=True)
    s.ph([P(ctx)], "body", base + 2, quarter=True)
    s.ph([P(status(sim, st, cor))], "body", base + 3, quarter=True)
    s.forma(f"Faixa de status {i + 1}", g.x(i * 3), g.BY + 0.1, g.span(3), 3 / 72, fill=faixa["grafico"], decorativo=True)
s.ph([P("Andaime que não é mais necessário continua montado e continua sendo pago. "
        "Fonte: análise do extrato de 08/2026, feita em 09/11/2026.")], "body", 40, quarter=True)
SLIDES.append(s)


# ---------------------------------------------------------------- 3 Como funciona hoje
s = Slide("Só título", notas=(
    "Percorrer a linha do tempo da esquerda para a direita.\n"
    "A Contratada-C lança o fechamento na planilha de controle; o andaime que continua montado entra como linha nova a cada mês.\n"
    "No dia 09 o fechamento é copiado à mão para a aba REPORT EMAIL, e a coordenação marca linha por linha o que envia.\n"
    "No dia 10 o fluxo do Power Automate (a automação de e-mail) manda um e-mail por área ao gerente.\n"
    "O gerente responde por e-mail. Sem manifestação até o dia 16, o andaime é tratado como liberado para desmontagem.\n"
    "Três dos seis passos são manuais, e a resposta não fica registrada em lugar nenhum."))
s.titulo("Hoje, do dia 09 ao dia 16, a decisão passa por cópia manual e por e-mail sem registro")
passos = [
    ("Fechamento", "Contratada-C", "A Contratada-C lança os andaimes do mês na planilha de controle", ("▲", "Manual", RUIM)),
    ("Dia 09", "Coordenação", "O fechamento é copiado à mão para a aba REPORT EMAIL", ("▲", "Manual", RUIM)),
    ("Dia 09", "Coordenação", "Marca ENVIAR ou NÃO ENVIAR, linha por linha", ("▲", "Manual", RUIM)),
    ("Dia 10", "Automação", "O fluxo envia um e-mail por área ao gerente responsável", ("●", "Automático", BOM)),
    ("Até o dia 16", "Gerente", "Responde à mensagem quando precisa manter o andaime", ("▲", "Sem registro", RUIM)),
    ("Dia 16", "Contrato", "Sem resposta, o andaime é tratado como liberado", ("○", "Regra atual", NEUTRO)),
]
n = len(passos)
gap = 0.2
w = (CW - (n - 1) * gap) / n
ly = 2.95                                      # linha do tempo
s.seta("Linha do tempo", X0, ly, X0 + CW, ly, cor=K30, pt=2.5)
for i, (dia, quem, oque, (sim, st, cor)) in enumerate(passos):
    x = X0 + i * (w + gap)
    s.texto(f"Data {i + 1}", x, 2.05, w, 0.5, [P(R(dia, 18, True, AZUL), algn="ctr")], anchor="b")
    s.forma(f"Marco {i + 1}", x + w / 2 - 0.13, ly - 0.13, 0.26, 0.26, geom="ellipse", fill=AZUL,
            linha=(2.0, BRANCO), decorativo=True)
    s.forma(f"Passo {i + 1}", x, 3.3, w, 2.25, geom="rect", fill=K5,
            paras=[P(R(quem, 14, True, K80), bullet=False),
                   P(R(oque, 14, False, PRETO), bullet=False, antes=4),
                   ], ins=(0.12, 0.1, 0.12, 0.1))
    s.texto(f"Status {i + 1}", x + 0.12, 5.12, w - 0.2, 0.35, [P(status(sim, st, cor, 14))], anchor="ctr")
s.forma("Ponte", X0, 5.8, CW, 0.75, fill=AZUL10,
        paras=[P(R("A versão 2 do fluxo, em construção, já envia só o que foi marcado e não duplica. ", 16, True, PRETO),
                 R("A resposta do gerente continua por e-mail: é essa lacuna que o app fecha.", 16, False, PRETO))],
        anchor="ctr", ins=(0.2, 0.05, 0.2, 0.05))
SLIDES.append(s)


# ---------------------------------------------------------------- 4 As dores, agrupadas
s = Slide("Só título", notas=(
    "Agrupamos as dez dores da análise de 09/11/2026 em quatro frentes.\n"
    "Cadastro: 26% das linhas sem responsável; 8 áreas usadas fora da lista; a mesma área escrita de 5 formas; "
    "497 TAGs repetidas na tabela principal, o que dificulta apontar qual andaime numa resposta.\n"
    "Trabalho manual: cerca de 600 linhas em 15 a 20 grupos, com cópia no dia 09 e envio no dia 10.\n"
    "Resposta: ninguém sabe quem decidiu, quando nem o quê; a lista para a Contratada-C é consolidada à mão.\n"
    "Envio e visibilidade: o fluxo atual reenvia tudo se rodar de novo; a gestão só vê o problema na fatura.\n"
    "Importante: o app não corrige cadastro ruim, só o torna visível. Por isso o cadastro é pré-requisito do piloto."))
s.titulo("As dores se concentram em quatro frentes: cadastro, trabalho manual, resposta e visibilidade")
grupos = [
    ("Cadastro e dados", ["26% das linhas sem responsável (160 de 618)",
                          "8 áreas usadas fora da lista de responsáveis",
                          "Mesma área escrita de 5 formas; 497 TAGs repetidas"]),
    ("Trabalho manual", ["~600 linhas por mês, em 15 a 20 grupos",
                         "Aba REPORT EMAIL montada à mão todo mês",
                         "Cadastro chega por consulta atualizada à mão"]),
    ("Resposta sem rastreio", ["As decisões ficam em respostas de e-mail",
                               "Não se sabe quem decidiu, quando nem o quê",
                               "A lista para a Contratada-C é consolidada à mão"]),
    ("Envio e visibilidade", ["O fluxo atual reenvia tudo se rodar de novo",
                              "Não existe painel de pendências por área",
                              "A gestão só vê o problema na fatura"]),
]
gx, gy = 0.3, 0.25
cw, ch = (CW - gx) / 2, (FIM - BY - gy) / 2
for i, (cab, itens) in enumerate(grupos):
    x = X0 + (i % 2) * (cw + gx)
    y = BY + (i // 2) * (ch + gy)
    cartao(s, f"Cartão {i + 1}", x, y, cw, ch)
    circulo_num(s, i + 1, x + 0.25, y + 0.22)
    s.texto(f"Frente {i + 1}", x + 0.82, y + 0.2, cw - 1.0, 0.46, [P(R(cab, 20, True, AZUL))], anchor="ctr")
    s.texto(f"Dores {i + 1}", x + 0.82, y + 0.78, cw - 1.05, ch - 0.9,
            [P(R(t, 16), bullet=True, antes=0 if k == 0 else 5) for k, t in enumerate(itens)])
SLIDES.append(s)


# ---------------------------------------------------------------- 5 A proposta
s = Slide("Só título", notas=(
    "A proposta em uma frase: cada gerente entra num app, vê só o que está no nome dele e decide Liberar ou Manter.\n"
    "Entrada com a conta Microsoft 365 da empresa, sem senha nova.\n"
    "O gerente jr vê as áreas dele; o gerente sr vê todas as áreas sob ele.\n"
    "Manter exige justificativa e nova data prevista. Dá para decidir vários itens de uma vez.\n"
    "A coordenação acompanha em tempo real e a Contratada-C recebe a lista do que foi liberado.\n"
    "Resultado esperado: decisão rastreável (quem, quando e por quê) para 100% dos andaimes do mês.\n"
    "A tela à direita é só uma ilustração da ideia, não o desenho final."))
s.titulo("A proposta: cada gerente vê só o que está no nome dele e decide Liberar ou Manter")
pontos = [
    ("Entra com a conta da empresa", ", sem senha nova"),
    ("Vê só as áreas dele", ": o jr, as próprias; o sr, todas as áreas sob ele"),
    ("Decide item a item ou em lote", ": Manter exige justificativa e nova data"),
    ("Vê o prazo", ": quantos dias faltam até o dia 16"),
    ("Deixa rastro", ": quem decidiu, quando e por quê, para 100% dos andaimes do mês"),
]
s.texto("Pontos da proposta", X0, BY + 0.1, 6.9, 4.4,
        [P(R(a, 18, True), R(b, 18), bullet=True, antes=0 if k == 0 else 12) for k, (a, b) in enumerate(pontos)])
# ilustração da tela, só com formas nativas
mx, my, mw, mh = 8.15, BY, 4.68, 4.35
s.forma("Ilustração da tela", mx, my, mw, mh, geom="roundRect", fill=BRANCO, linha=(1.0, K30), adj={"adj": 4000},
        descr="Ilustração da tela do gerente: lista de andaimes com os botões Liberar e Manter", decorativo=False)
s.forma("Cabeçalho da tela", mx + 0.15, my + 0.15, mw - 0.3, 0.8, fill=AZUL,
        paras=[P(R("Meus andaimes", 16, True, BRANCO), bullet=False),
               P(R("Prazo: dia 16 · pendentes em destaque", 14, False, BRANCO), bullet=False)],
        anchor="ctr", ins=(0.15, 0.03, 0.1, 0.03))
for k in range(3):
    ry = my + 1.12 + k * 0.72
    s.forma(f"Item {k + 1}", mx + 0.15, ry, mw - 0.3, 0.6, fill=K5,
            paras=[P(R(f"Andaime {k + 1}", 14, False, PRETO), bullet=False)],
            anchor="ctr", ins=(0.12, 0, 0, 0))
    s.forma(f"Liberar {k + 1}", mx + mw - 2.2, ry + 0.11, 0.95, 0.38, geom="roundRect", fill=AZUL,
            paras=[P(R("Liberar", 14, True, BRANCO), algn="ctr", bullet=False)], anchor="ctr", ins=(0, 0, 0, 0))
    s.forma(f"Manter {k + 1}", mx + mw - 1.17, ry + 0.11, 0.9, 0.38, geom="roundRect", fill=BRANCO,
            linha=(1.25, AZUL), paras=[P(R("Manter", 14, True, AZUL), algn="ctr", bullet=False)],
            anchor="ctr", ins=(0, 0, 0, 0))
s.forma("Liberar em lote", mx + 0.15, my + 3.4, mw - 0.3, 0.55, geom="roundRect", fill=AZUL_ESC,
        paras=[P(R("Liberar os selecionados", 14, True, BRANCO), algn="ctr", bullet=False)], anchor="ctr")
s.texto("Legenda da ilustração", mx, my + mh + 0.08, mw, 0.25,
        [P(R("Ilustração da ideia, não o desenho final", PT["nota"], False, K80))])
SLIDES.append(s)


# ---------------------------------------------------------------- 6 Jornada futura por papel
s = Slide("Só título", notas=(
    "Jornada futura, papel por papel.\n"
    "A Contratada-C entrega a planilha do fechamento no layout fixo definido pela empresa, numa pasta do SharePoint. A Contratada-C não "
    "acessa o app.\n"
    "No dia 09 o Marvin, dono e administrador do app, importa a planilha. A importação valida layout e regras, gera "
    "relatório de pendências e não deixa importar o mesmo fechamento duas vezes. Isso substitui a cópia manual.\n"
    "A coordenação resolve as pendências, faz a triagem e acompanha por área.\n"
    "O gerente jr recebe a notificação com link e decide; o gerente sr vê todas as áreas sob ele e pode alterar até o "
    "dia 16, se a recomendação da Q14 for aceita.\n"
    "Sem decisão até o dia 16, vale a regra contratual de hoje: liberado. A Contratada-C recebe a lista dos liberados.\n"
    "Gestão e PC&S acompanham um painel com decididos, pendentes, mantidos e justificativas."))
s.titulo("Da planilha da Contratada-C à lista liberada, cada papel age no app e toda decisão fica registrada")
papeis = [
    ("Contratada-C", "Salva a planilha do fechamento no layout fixo, numa pasta do SharePoint", "Pasta do SharePoint", False),
    ("Dono do app", "Marvin importa no dia 09; o app valida e bloqueia fechamento repetido", "App, área do administrador", True),
    ("Coordenação", "Resolve as pendências da importação, faz a triagem e acompanha por área", "App, visão da coordenação", True),
    ("Gerente jr", "Abre o link, vê só as áreas dele e decide, um a um ou em lote", "App, celular ou computador", True),
    ("Gerente sr", "Vê todas as áreas sob ele e pode alterar a decisão do jr até o dia 16", "App", True),
    ("Contratada-C", "Recebe a lista dos andaimes liberados para desmontagem", "E-mail ou arquivo", False),
]
n = len(papeis)
gap = 0.36
w = (CW - (n - 1) * gap) / n
for i, (papel, acao, onde, no_app) in enumerate(papeis):
    x = X0 + i * (w + gap)
    s.forma(f"Papel {i + 1}", x, BY, w, 0.62, fill=AZUL if no_app else K80,
            paras=[P(R(papel, 16, True, BRANCO), algn="ctr", bullet=False)], anchor="ctr", ins=(0.05, 0, 0.05, 0))
    s.forma(f"Ação {i + 1}", x, BY + 0.62, w, 2.15, fill=K5,
            paras=[P(R(acao, 14), bullet=False)], ins=(0.1, 0.1, 0.1, 0.08))
    s.texto(f"Onde {i + 1}", x, BY + 2.85, w, 0.62,
            [P(R("Onde: ", 14, True, K80), R(onde, 14, False, K80))])
    if i < n - 1:
        s.seta(f"Seta {i + 1}", x + w + 0.04, BY + 0.31, x + w + gap - 0.04, BY + 0.31, cor=K60, pt=2.0)
s.texto("Legenda", X0, BY + 3.5, CW, 0.3,
        [P(R("■ ", 14, True, AZUL), R("Azul: dentro do app     ", 14, False, K80),
           R("■ ", 14, True, K80), R("Cinza: fora do app (a Contratada-C não acessa o app)", 14, False, K80))])
bx_w = (CW - 0.3) / 2
s.forma("Prazo", X0, 5.75, bx_w, 0.85, fill=AZUL10,
        paras=[P(R("Prazo: ", 16, True), R("sem decisão até o dia 16, vale a regra de hoje (liberado). "
                                           "O app mostra quantos dias faltam.", 16))], anchor="ctr", ins=(0.18, 0.04, 0.18, 0.04))
s.forma("Gestão", X0 + bx_w + 0.3, 5.75, bx_w, 0.85, fill=AZUL10,
        paras=[P(R("Gestão e PC&S: ", 16, True), R("painel com decididos e pendentes por área, mantidos e "
                                                    "justificativas.", 16))], anchor="ctr", ins=(0.18, 0.04, 0.18, 0.04))
SLIDES.append(s)


# ---------------------------------------------------------------- 7 Escopo do MVP
s = Slide("Comparação", notas=(
    "O MVP cobre o ciclo inteiro da decisão do mês: da importação da planilha até a lista liberada para a Contratada-C.\n"
    "Fica de fora tudo o que é valor, medição e integração: faturamento continua na planilha, sem SAP.\n"
    "Dois itens de fora já são decisões do dono de 09/11/2026: a Contratada-C não acessa o app e só usamos licenças básicas "
    "(sem Dataverse, que é o banco de dados pago da Power Platform, e sem conectores premium).\n"
    "Aprovação obrigatória em vários níveis, fotos, modo offline e BI avançado ficam para ondas futuras, ou nunca."))
s.titulo("O MVP cobre a decisão do mês de ponta a ponta e deixa valores e integrações de fora")
dentro = ["Importação da planilha, com validação e bloqueio de duplicidade",
          "Triagem da coordenação",
          "Tela do gerente jr: Liberar ou Manter",
          "Visão do gerente sr e regra entre jr e sr",
          "Justificativa e nova data obrigatórias ao manter",
          "Histórico: quem, quando, o quê e com qual papel",
          "Notificação com link e lembrete antes do prazo",
          "Visão da coordenação por área e gerente",
          "Lista dos liberados enviada à Contratada-C",
          "Cadastro de áreas e responsáveis num só lugar"]
fora = ["Faturamento, medição e cálculo de valores",
        "Integração com SAP ou outros sistemas",
        "Acesso da Contratada-C ao app (decidido)",
        "Aprovação obrigatória em vários níveis",
        "Dataverse e conectores premium (decidido)",
        "Fotos, anexos e inspeção de campo",
        "Aplicativo offline",
        "Cadastro de preços e contratos",
        "Relatórios avançados de BI",
        "Reescrever a planilha financeira da Contratada-C"]
s.ph([P(R("● ", None, True, BOM["texto"]), R("Dentro do MVP"))], "body", 1)
s.ph([P(R(t, 16), antes=0 if k == 0 else 5) for k, t in enumerate(dentro)], None, 2)
s.ph([P(R("○ ", None, True, NEUTRO["texto"]), R("Fora do MVP (depois, ou nunca)"))], "body", 3)
s.ph([P(R(t, 16), antes=0 if k == 0 else 5) for k, t in enumerate(fora)], None, 4)
SLIDES.append(s)


# ---------------------------------------------------------------- 8 Requisitos principais
s = Slide("Tabela", notas=(
    "Estes são os requisitos obrigatórios do MVP, agrupados por tema. Cada um tem um critério de aceite que vamos "
    "testar.\n"
    "Destaque para a importação (F15 a F17): ela substitui a cópia manual e impede importar o mesmo fechamento duas "
    "vezes.\n"
    "Segurança (N01): a proteção tem de estar na permissão do SharePoint, não só no que a tela mostra.\n"
    "Volume (N03): cerca de 600 linhas por mês e pelo menos 12 meses de histórico, sem esbarrar nos limites de "
    "consulta do Power Apps; a lista do gerente traz todos os itens dele.\n"
    "Desejáveis: painel da gestão (F12), comentário visível para a coordenação (F13), delegação em férias (F14) e "
    "decidir 20 itens em menos de 5 minutos (N07)."))
s.titulo("Os requisitos obrigatórios garantem decisão simples, histórico completo e acesso certo")
cab = ["Tema", "O que o app faz", "Como vamos aceitar"]
linhas = [
    ["Acesso (F01, F02)", "Conta da empresa; o jr vê as áreas dele, o sr todas sob ele",
     "Cada jr de teste vê só os seus itens"],
    ["Decisão (F03 a F05)", "Liberar ou Manter, em lote; Manter exige motivo e nova data",
     "Sem motivo ou data, não salva"],
    ["Prazo e aviso (F06, F07)", "Dias até o dia 16; notificação com link e lembrete",
     "O link leva à lista do gerente"],
    ["Coordenação (F08)", "Triagem, andamento por área e itens sem responsável",
     "Acha as linhas sem responsável"],
    ["Importação (F15 a F17)", "Importa da pasta, valida o layout e bloqueia mês repetido",
     "Reimportar o mesmo mês é bloqueado"],
    ["Regra jr/sr (F18, F10)", "O jr decide; o sr pode alterar até o dia 16; nada é apagado",
     "A decisão anterior fica no histórico"],
    ["Contratada-C e cadastro (F09, F11)", "Lista liberada para a Contratada-C; áreas, jr e sr pelo administrador",
     "Área nova incluída sem planilha"],
    ["Segurança (N01, N03)", "Proteção na permissão da lista; todos os itens do gerente",
     "Teste de acesso direto à lista"],
]
s.tabela("Requisitos obrigatórios", X0, g.BY, [2.75, 5.95, 3.633], [cab] + linhas, alturas=[0.42] + [0.5] * len(linhas),
         sz=14, ph_idx=13, descr="Tabela com os requisitos obrigatórios do MVP por tema e o critério de aceite")
s.ph([P("Todos obrigatórios para o MVP. Desejáveis: painel da gestão, comentário, delegação e decidir 20 itens em "
        "menos de 5 minutos. Lista completa: ESCOPO.md, seção 5.")], "body", 14, quarter=True)
SLIDES.append(s)


# ---------------------------------------------------------------- 9 Dados
s = Slide("Só título", notas=(
    "Decidido pelo dono em 09/11/2026: a planilha da Contratada-C chega numa pasta do SharePoint. Essa pasta é a entrada.\n"
    "Falta decidir onde o app guarda e lê os dados (Q12). Com licença básica, o Dataverse está fora, e sobram duas "
    "opções: o próprio Excel ou listas do SharePoint.\n"
    "O Excel não serve como base: o app só recebe as primeiras 500 a 2.000 linhas, e com cerca de 600 por mês o "
    "histórico de poucos meses já passa disso. Ele também não aceita dezenas de gerentes gravando ao mesmo tempo e "
    "trava o arquivo.\n"
    "Recomendação forte: Excel só como entrada; a importação grava em quatro listas do SharePoint (Fechamento, "
    "Linha/Andaime, Área-Responsáveis e Decisão). A lista Decisão só recebe registros novos: é a auditoria.\n"
    "Falta a confirmação do dono."))
s.titulo("O Excel da Contratada-C serve só de entrada; o app lê e grava em listas do SharePoint")
etapas = [
    ("Planilha da Contratada-C", "Excel numa pasta do SharePoint · entrada", K80),
    ("Importação no dia 09", "Valida o layout e bloqueia fechamento repetido", AZUL),
    ("Listas do SharePoint", "Fechamento, Andaime, Áreas e responsáveis, Decisão", AZUL),
    ("App", "Gerentes, coordenação e gestão leem e decidem", AZUL),
]
n = len(etapas)
gap = 0.4
w = (CW - (n - 1) * gap) / n
for i, (cab_, txt, cor) in enumerate(etapas):
    x = X0 + i * (w + gap)
    s.forma(f"Etapa {i + 1}", x, BY, w, 1.2, fill=K5, linha=(1.5, cor),
            paras=[P(R(cab_, 16, True, cor if cor != K80 else K80), bullet=False),
                   P(R(txt, 14), bullet=False, antes=3)], ins=(0.14, 0.1, 0.12, 0.08))
    if i < n - 1:
        s.seta(f"Seta {i + 1}", x + w + 0.05, BY + 0.6, x + w + gap - 0.05, BY + 0.6, cor=K60, pt=2.0)
cab = ["Critério", "Excel como base do app", "Listas do SharePoint (recomendado)"]
linhas = [
    ["Licença", "Básica do Microsoft 365", "Básica do Microsoft 365"],
    ["Muitos itens", [status("▲", "Só as primeiras 500 a 2.000 linhas", RUIM)],
     [status("●", "Filtro resolvido no servidor", BOM)]],
    ["Vários gerentes gravando", [status("▲", "Não suporta", RUIM)], [status("●", "Suporta", BOM)]],
    ["Bloqueio de arquivo", [status("▲", "Trava o arquivo, também para a Contratada-C", RUIM)],
     [status("●", "Não há arquivo para travar", BOM)]],
    ["Auditoria", [status("▲", "Não tem", RUIM)], [status("●", "Autor, data e versões em cada item", BOM)]],
    ["Risco", [status("▲", "Alto: perda de decisões, sem segurança", RUIM)],
     [status("□", "Médio: desenho de permissões", ATENCAO)]],
]
s.tabela("Comparação da fonte de dados", X0, 3.4, [2.9, 4.65, 4.783], [cab] + linhas, alturas=[0.38] + [0.39] * len(linhas),
         sz=14, descr="Comparação entre o Excel e as listas do SharePoint como base do app")
s.texto("Situação da decisão", X0, 6.33, CW, 0.3,
        [P(R("□ Pendente (Q12): ", 14, True, ATENCAO["texto"]),
           R("recomendação forte pelas listas; falta a confirmação do dono. Licença básica já decidida.", 14, False, K80))])
SLIDES.append(s)


# ---------------------------------------------------------------- 10 Segurança
s = Slide("Só título", notas=(
    "Ponto central: filtrar no app não é segurança. O app só mostra menos itens. Quem tem acesso ao app tem acesso às "
    "listas por trás dele e pode abri-las direto no SharePoint.\n"
    "Como só temos licença básica, não existe segurança por linha pronta. Há três opções.\n"
    "(a) Permissão por item: cerca de 600 permissões novas por mês, que se acumulam; a lista fica lenta e esbarra em "
    "limites do SharePoint. Exige arquivar fechamentos antigos.\n"
    "(b) Uma lista por área ou diretoria: dezenas de listas, app e painéis complexos.\n"
    "(c) Todos os gerentes leem; cada um grava só as próprias decisões. O autor é gravado pelo SharePoint e não pode "
    "ser forjado; um fluxo confere se ele é o jr ou o sr da área.\n"
    "Recomendação: (c), se gestão e PC&S confirmarem que os dados não são sigilosos entre gerentes. Se houver sigilo, "
    "(a) com arquivamento anual. Decisão do Kaizen com a TI (Q13)."))
s.titulo("Recomendamos leitura aberta entre gerentes e gravação controlada, se não houver sigilo")
s.forma("Alerta", X0, BY, CW, 0.62, fill=AZUL10,
        paras=[P(R("Filtrar no app não é segurança. ", 16, True),
                 R("Quem acessa o app pode abrir a lista direto no SharePoint. A proteção real é a permissão da lista.", 16))],
        anchor="ctr", ins=(0.2, 0.03, 0.2, 0.03))
opcoes = [
    ("(a) Permissão por item",
     "O fluxo de importação dá leitura de cada linha só ao jr e ao sr da área.",
     "Cerca de 600 permissões novas por mês deixam a lista lenta e esbarram em limites. Exige arquivar fechamentos.",
     ("□", "Plano B, se houver sigilo", ATENCAO), False),
    ("(b) Uma lista por área",
     "Uma lista por área ou diretoria, com permissão na lista inteira.",
     "Dezenas de listas; app, importação e painéis ficam complexos. Área nova exige lista nova.",
     ("○", "Só com poucas diretorias", NEUTRO), False),
    ("(c) Leitura aberta, gravação controlada",
     "Todos os gerentes leem; cada um grava só as próprias decisões, e um fluxo confere se o autor é o jr ou o sr da área.",
     "Valores e descrições de uma área ficam visíveis para gerentes de outras áreas.",
     ("●", "Recomendada, se não houver sigilo", BOM), True),
]
gap = 0.3
w = (CW - 2 * gap) / 3
top, alt = BY + 0.82, 3.42
for i, (cab_, como, limite, (sim, st, cor), rec) in enumerate(opcoes):
    x = X0 + i * (w + gap)
    s.forma(f"Opção {i + 1}", x, top, w, alt, fill=BRANCO if rec else K5, linha=(2.25, AZUL) if rec else None,
            paras=[P(R(cab_, 18, True, AZUL), bullet=False),
                   P(R("Como funciona: ", 14, True), R(como, 14), bullet=False, antes=8),
                   P(R("Custo e limite: ", 14, True), R(limite, 14), bullet=False, antes=8)],
            ins=(0.18, 0.15, 0.18, 0.1))
    s.texto(f"Situação {i + 1}", x + 0.18, top + alt - 0.48, w - 0.3, 0.35, [P(status(sim, st, cor, 14))], anchor="ctr")
s.texto("Quem decide", X0, 6.33, CW, 0.3,
        [P(R("Decisão do Kaizen com a TI (Q13). ", 14, True, K80),
           R("Antes, PC&S e gestão respondem: os dados de andaimes são sigilosos entre gerentes?", 14, False, K80))])
SLIDES.append(s)


# ---------------------------------------------------------------- 11 Layout fixo da planilha da Contratada-C
s = Slide("Só título", notas=(
    "Decidido pelo dono em 09/11/2026: a empresa define o layout e comunica à Contratada-C (\"nós definimos como receber\"). "
    "A Contratada-C é contratada e não acessa o app.\n"
    "A planilha da Contratada-C leva só fatos: o andaime, onde está, quando foi montado, quanto mede e quanto custa. Sem "
    "fórmulas.\n"
    "A base da especificação é o contrato de dados que já existe no projeto do fluxo.\n"
    "Na importação: planilha fora do layout é rejeitada inteira, com o motivo. Fechamento já importado é bloqueado. "
    "As linhas válidas entram e as linhas com problema geram um relatório de pendências para corrigir ou devolver à "
    "Contratada-C.\n"
    "É o principal risco de qualidade do projeto, porque a Contratada-C continua sendo a origem dos dados."))
s.titulo("A empresa define o layout da Contratada-C; planilha fora do padrão é rejeitada com o motivo")
lw_ = 4.75
cartao(s, "Fundo do layout", X0, BY, lw_, FIM - BY)
regras = ["Colunas obrigatórias, com nomes exatos e ordem fixa",
          "Datas reais e números sem fórmula",
          "Listas fechadas de classificação, status, diretoria e área",
          "Um código único para cada andaime",
          "Pasta do SharePoint e data de vigência definidas",
          "Planilha de exemplo pedida antes do Kaizen"]
s.texto("O que a Contratada-C recebe", X0 + 0.25, BY + 0.2, lw_ - 0.5, 0.75,
        [P(R("O que a empresa define e comunica à Contratada-C", 18, True, AZUL))], anchor="t")
s.texto("Regras do layout", X0 + 0.25, BY + 1.05, lw_ - 0.45, 3.5,
        [P(R(t, 16), bullet=True, antes=0 if k == 0 else 8) for k, t in enumerate(regras)])
# fluxo da importação (formas nativas)
fx = X0 + lw_ + 0.45                      # 5,70
bw = 2.05                                 # largura das caixas
dw, dh = 2.0, 1.0                         # losangos
cx_ = fx + bw + 0.45                      # coluna central (losangos)
rx = cx_ + dw + 0.55                      # coluna da direita (saídas "não")
y1 = BY + 0.05
s.forma("Planilha na pasta", fx, y1 + 0.1, bw, 0.8, geom="roundRect", fill=K5, linha=(1.25, K80),
        paras=[P(R("Planilha da Contratada-C salva na pasta", 14, True), algn="ctr", bullet=False)], anchor="ctr")
s.seta("Seta para o layout", fx + bw + 0.03, y1 + 0.5, cx_ - 0.03, y1 + 0.5)
s.forma("Está no layout?", cx_, y1, dw, dh, geom="diamond", fill=AZUL,
        paras=[P(R("Está no layout?", 14, True, BRANCO), algn="ctr", bullet=False)], anchor="ctr", ins=(0, 0, 0, 0))
s.seta("Não: rejeita", cx_ + dw + 0.03, y1 + 0.5, rx - 0.03, y1 + 0.5)
s.texto("Rótulo não 1", cx_ + dw + 0.08, y1 + 0.12, 0.45, 0.3, [P(R("Não", 14, True, K80), algn="ctr")])
s.forma("Rejeitada", rx, y1 + 0.1, X0 + CW - rx, 0.8, fill=RUIM["fundo"],
        paras=[P(status("▲", "Rejeitada inteira, com o motivo", RUIM, 14), bullet=False)], anchor="ctr", ins=(0.12, 0, 0.1, 0))
y2 = y1 + dh + 0.35
s.seta("Sim: mês novo?", cx_ + dw / 2, y1 + dh + 0.02, cx_ + dw / 2, y2 - 0.02)
s.texto("Rótulo sim 1", cx_ + dw / 2 + 0.08, y1 + dh + 0.03, 0.5, 0.3, [P(R("Sim", 14, True, K80))])
s.forma("Mês novo?", cx_, y2, dw, dh, geom="diamond", fill=AZUL,
        paras=[P(R("Mês novo?", 14, True, BRANCO), algn="ctr", bullet=False)], anchor="ctr", ins=(0, 0, 0, 0))
s.seta("Não: bloqueia", cx_ + dw + 0.03, y2 + 0.5, rx - 0.03, y2 + 0.5)
s.texto("Rótulo não 2", cx_ + dw + 0.08, y2 + 0.12, 0.45, 0.3, [P(R("Não", 14, True, K80), algn="ctr")])
s.forma("Bloqueada", rx, y2 + 0.1, X0 + CW - rx, 0.8, fill=RUIM["fundo"],
        paras=[P(status("▲", "Bloqueada: mês já importado", RUIM, 14), bullet=False)], anchor="ctr", ins=(0.12, 0, 0.1, 0))
y3 = y2 + dh + 0.35
s.seta("Sim: confere linhas", cx_ + dw / 2, y2 + dh + 0.02, cx_ + dw / 2, y3 - 0.02)
s.texto("Rótulo sim 2", cx_ + dw / 2 + 0.08, y2 + dh + 0.03, 0.5, 0.3, [P(R("Sim", 14, True, K80))])
s.forma("Confere cada linha", fx, y3, X0 + CW - fx, 0.62, fill=K5, linha=(1.25, AZUL),
        paras=[P(R("Confere cada linha: ", 14, True),
                 R("classificação, área cadastrada, fechamento do mês anterior e campos obrigatórios", 14), bullet=False)],
        anchor="ctr", ins=(0.15, 0.03, 0.15, 0.03))
y4 = y3 + 0.62 + 0.3
half = (X0 + CW - fx - 0.3) / 2
s.seta("Para válidas", fx + half / 2, y3 + 0.64, fx + half / 2, y4 - 0.02)
s.seta("Para pendências", fx + half + 0.3 + half / 2, y3 + 0.64, fx + half + 0.3 + half / 2, y4 - 0.02)
s.forma("Válidas", fx, y4, half, FIM - y4, fill=BOM["fundo"],
        paras=[P(status("●", "Linhas válidas entram no app", BOM, 14), bullet=False)], anchor="ctr", ins=(0.12, 0, 0.1, 0))
s.forma("Pendências", fx + half + 0.3, y4, half, FIM - y4, fill=ATENCAO["fundo"],
        paras=[P(status("□", "Linhas com problema vão para o relatório de pendências", ATENCAO, 14), bullet=False)],
        anchor="ctr", ins=(0.12, 0, 0.1, 0))
SLIDES.append(s)


# ---------------------------------------------------------------- 12 Indicadores do Kaizen
s = Slide("Tabela", notas=(
    "Só um indicador tem linha de base hoje: 26% de linhas sem responsável, no extrato de 08/2026.\n"
    "Os outros não têm registro estruturado e serão medidos na semana 0, durante a preparação.\n"
    "Metas propostas: pelo menos 90% dos andaimes com decisão registrada até o dia 16 já no 2º ciclo do app; 0% de "
    "linhas sem responsável antes do piloto; 0% de andaimes mantidos sem justificativa.\n"
    "Tempo até a decisão e horas manuais: a meta sai do Kaizen. Custo de aluguel evitado: o método de cálculo será "
    "definido com o PC&S.\n"
    "Alterações do sr sobre o jr: só acompanhamos, sem meta no MVP."))
s.titulo("Só um indicador tem linha de base hoje; os demais serão medidos na semana 0")
semana0 = [status("○", "Medir na semana 0", NEUTRO, 14)]
cab = ["Indicador", "Linha de base", "Meta proposta", "Como medir"]
linhas = [
    ["Andaimes com decisão registrada até o dia 16", semana0, [R("≥ 90% no 2º ciclo do app", 14, True)],
     "Decisões ÷ linhas triadas"],
    ["Tempo entre a notificação e a decisão", semana0, "A definir no Kaizen", "Hora da decisão − hora da notificação"],
    ["Linhas sem responsável", [status("▲", "26% (08/2026)", RUIM, 14)], [R("0% antes do piloto", 14, True)],
     "Sem responsável ÷ linhas do fechamento"],
    ["Horas de trabalho manual por mês", semana0, "Reduzir (meta no Kaizen)", "Cronometragem com coordenação e administrador"],
    ["Andaimes mantidos sem justificativa", semana0, [R("0%", 14, True)], "Decisões Manter sem texto"],
    ["Decisões do jr alteradas pelo sr", "Não existe hoje", "Acompanhar, sem meta no MVP", "Decisões do sr que mudam a do jr"],
    ["Custo de aluguel evitado", semana0, "A definir com PC&S", "Liberados × dias evitados × preço"],
]
s.tabela("Indicadores do Kaizen", X0, g.BY, [3.85, 2.55, 2.7, 3.233], [cab] + linhas, alturas=[0.4] + [0.56] * len(linhas),
         sz=14, ph_idx=13, descr="Indicadores do Kaizen com linha de base, meta proposta e forma de medir")
s.ph([P("Linha de base de 26%: 160 de 618 linhas do extrato de 08/2026. Semana 0 = preparação do Kaizen.")],
     "body", 14, quarter=True)
SLIDES.append(s)


# ---------------------------------------------------------------- 13 Plano do Kaizen
s = Slide("Só título", notas=(
    "Preparação, de 2 a 3 semanas antes: medir as linhas de base, corrigir o cadastro, TI confirmar ambiente e "
    "permissões, comunicar o layout à Contratada-C e responder a questão do sigilo.\n"
    "Semana do evento: dia 1 processo atual; dia 2 processo futuro e as decisões Q12, Q13 e Q14; dia 3 protótipo com "
    "dados fictícios; dia 4 teste com 2 ou 3 gerentes jr e 1 sr, medindo o tempo e testando o acesso direto à lista; "
    "dia 5 ajustes e apresentação aos patrocinadores.\n"
    "Depois: em 30 dias a primeira importação real e o MVP em teste num fechamento real, com a versão 2 do fluxo em "
    "paralelo; em 60 dias o MVP em produção para todas as áreas; em 90 dias os indicadores comparados com a linha de "
    "base."))
s.titulo("O Kaizen tem três tempos: preparar, testar em uma semana e implantar em 90 dias")
pw = 2.85
TOPO_H = 2.2
cartao(s, "Preparação", X0, BY, pw, TOPO_H, fill=AZUL10)
s.texto("Texto da preparação", X0 + 0.18, BY + 0.14, pw - 0.3, TOPO_H - 0.2,
        [P(R("Preparação", 16, True, AZUL)), P(R("2 a 3 semanas antes", 14, False, K80)),
         P(R("Linhas de base", 14), bullet=True, antes=6), P(R("Cadastro corrigido", 14), bullet=True),
         P(R("Layout comunicado à Contratada-C", 14), bullet=True), P(R("TI e sigilo respondidos", 14), bullet=True)])
s.seta("Seta para a semana", X0 + pw + 0.05, BY + 1.1, X0 + pw + 0.35, BY + 1.1, cor=K60, pt=2.0)
dias = [("Dia 1", "Processo atual e dores priorizadas"),
        ("Dia 2", "Processo futuro e decisões Q12, Q13, Q14"),
        ("Dia 3", "Protótipo navegável com dados fictícios"),
        ("Dia 4", "Teste com 2 ou 3 jr e 1 sr; tempo medido"),
        ("Dia 5", "Ajustes e plano 30-60-90 aprovado")]
dx0 = X0 + pw + 0.4
dgap = 0.12
dw_ = (X0 + CW - dx0 - 4 * dgap) / 5
for i, (d, t) in enumerate(dias):
    x = dx0 + i * (dw_ + dgap)
    s.forma(f"Dia {i + 1}", x, BY, dw_, 0.48, fill=AZUL,
            paras=[P(R(d, 16, True, BRANCO), algn="ctr", bullet=False)], anchor="ctr", ins=(0, 0, 0, 0))
    s.forma(f"Atividade {i + 1}", x, BY + 0.48, dw_, TOPO_H - 0.48, fill=K5,
            paras=[P(R(t, 14), bullet=False)], ins=(0.1, 0.1, 0.1, 0.08))
s.texto("Semana do evento", dx0, BY + TOPO_H + 0.06, X0 + CW - dx0, 0.3,
        [P(R("Semana do evento", 14, True, K80), algn="ctr")])
marcos = [("30 dias", "Primeira importação real pelo Marvin. MVP em teste num fechamento real, com a versão 2 do "
                      "fluxo em paralelo"),
          ("60 dias", "MVP em produção para todas as áreas. O fluxo passa a mandar só a notificação com link"),
          ("90 dias", "Indicadores comparados com a linha de base. Decisão sobre as próximas ondas")]
my_ = BY + TOPO_H + 0.6
mg = 0.4
mw_ = (CW - 2 * mg) / 3
for i, (m, t) in enumerate(marcos):
    x = X0 + i * (mw_ + mg)
    s.forma(f"Marco {m}", x, my_, mw_, FIM - my_, fill=BRANCO, linha=(1.25, AZUL),
            paras=[P(R(m, 24, True, AZUL), bullet=False), P(R(t, 14), bullet=False, antes=4)],
            ins=(0.18, 0.1, 0.15, 0.08))
    if i < 2:
        s.seta(f"Seta marco {i + 1}", x + mw_ + 0.05, my_ + 0.4, x + mw_ + mg - 0.05, my_ + 0.4, cor=K60, pt=2.0)
SLIDES.append(s)


# ---------------------------------------------------------------- 14 Riscos
s = Slide("Tabela", notas=(
    "Os três riscos de probabilidade e impacto altos: planilha da Contratada-C fora do padrão, pessoa única e cadastro ruim.\n"
    "A planilha fora do padrão é o principal risco de qualidade, porque a Contratada-C continua sendo a origem dos dados. A "
    "resposta é o layout fixo e a validação na importação.\n"
    "Pessoa única: hoje só o Marvin importa e administra. Precisamos de um substituto nomeado (Q15), com "
    "coproprietário no app e nos fluxos e um roteiro escrito da importação.\n"
    "Outros riscos no escopo: limites do SharePoint (permissões e consultas), conflito de decisão entre jr e sr, "
    "importação duplicada (resolvida pelo bloqueio) e prazo do dia 16 apertado com a importação no dia 09."))
s.titulo("Os maiores riscos são a planilha fora do padrão, a pessoa única e o cadastro ruim")
ALTA = [status("▲", "Alta", RUIM, 14)]
ALTO = [status("▲", "Alto", RUIM, 14)]
MEDIA = [status("□", "Média", ATENCAO, 14)]
cab = ["Risco", "Probabilidade", "Impacto", "Como reduzir"]
linhas = [
    ["Planilha da Contratada-C fora do padrão", ALTA, ALTO, "Layout fixo comunicado com data de vigência; validação e relatório de pendências"],
    ["Pessoa única: só o Marvin importa e administra", ALTA, ALTO, "Substituto nomeado (Q15), coproprietário e roteiro escrito da importação"],
    ["O cadastro continua ruim", ALTA, ALTO, "Pré-requisito do piloto; cadastro mantido pelo administrador"],
    ["Gerentes preferem continuar no e-mail", MEDIA, ALTO, "Link direto, decisão em lote, teste no Kaizen e patrocínio da gestão"],
    ["Segurança feita só na tela", MEDIA, ALTO, "Opção de segurança decidida (Q13) e teste de acesso direto à lista"],
    ["Excel usado como base do app", MEDIA, ALTO, "Listas do SharePoint como fonte do app (Q12)"],
]
s.tabela("Riscos principais", X0, g.BY, [3.75, 1.7, 1.35, 5.533], [cab] + linhas, alturas=[0.4] + [0.62] * len(linhas),
         sz=14, ph_idx=13, descr="Riscos principais com probabilidade, impacto e mitigação")
s.ph([P("Também no escopo: limites do SharePoint, conflito entre jr e sr, importação duplicada e prazo do dia 16 "
        "apertado. Fonte: ESCOPO.md, seção 10.")], "body", 14, quarter=True)
SLIDES.append(s)


# ---------------------------------------------------------------- 15 Decisões
s = Slide("Só título", notas=(
    "À esquerda, o que o dono já decidiu em 09/11/2026. Não reabrir no Kaizen sem motivo novo.\n"
    "À direita, as quatro decisões que destravam o desenvolvimento, cada uma com recomendação.\n"
    "Q12, fonte do app: listas do SharePoint. Falta a confirmação do dono.\n"
    "Q13, segurança: opção (c) se não houver sigilo entre gerentes; senão (a), com arquivamento. Decide o Kaizen com a "
    "TI.\n"
    "Q14, jr e sr: o jr decide e o sr pode alterar até o dia 16, com histórico e aviso ao jr. Exigir os dois atrasa e "
    "depende de duas pessoas dentro do prazo.\n"
    "Q15, substituto: uma pessoa da coordenação, coproprietária do app e dos fluxos, nomeada antes do piloto.\n"
    "Também em aberto, com recomendação no escopo: Q6, item mantido volta no mês seguinte com o histórico; Q7, "
    "manter o prazo do dia 16 no MVP e medir; Q8, o app usa o identificador da própria lista e a Contratada-C preenche sempre "
    "TAG e N° OS; Q9, conta de serviço definida com a TI antes do piloto; Q10, lista liberada por e-mail automático "
    "com arquivo depois do dia 16."))
s.titulo("Licença, papéis e layout já estão decididos; quatro pontos ficam para o Kaizen")
lw_ = 4.85
cartao(s, "Fundo decididas", X0, BY, lw_, FIM - BY - 0.45)
s.texto("Cabeçalho decididas", X0 + 0.22, BY + 0.15, lw_ - 0.4, 0.4,
        [P(status("●", "Decidido pelo dono em 09/11/2026", BOM, 16))], anchor="ctr")
decididas = [("Entrada: ", "planilha numa pasta do SharePoint"),
             ("Licença: ", "só a básica do Microsoft 365"),
             ("Contratada-C: ", "não acessa o app; entrega e recebe a lista"),
             ("Quem decide: ", "gerente jr e gerente sr"),
             ("Quem importa: ", "Marvin, dono do app"),
             ("Layout: ", "definido pela empresa e comunicado à Contratada-C")]
s.texto("Lista decididas", X0 + 0.22, BY + 0.7, lw_ - 0.4, 3.5,
        [P(R(a, 16, True), R(b, 16), bullet=True, antes=0 if k == 0 else 7) for k, (a, b) in enumerate(decididas)])
rx0 = X0 + lw_ + 0.35
rw = X0 + CW - rx0
s.texto("Cabeçalho pendentes", rx0, BY + 0.15, rw, 0.4,
        [P(status("□", "Pendente, com recomendação", ATENCAO, 16))], anchor="ctr")
pend = [("Q12", "Onde o app guarda os dados?", "Listas do SharePoint; o Excel fica só como entrada. Falta a confirmação do dono."),
        ("Q13", "Qual opção de segurança?", "(c), se não houver sigilo entre gerentes; senão (a), com arquivamento. Decide o Kaizen com a TI."),
        ("Q14", "Como jr e sr decidem juntos?", "O jr decide; o sr pode alterar até o dia 16, com histórico e aviso ao jr."),
        ("Q15", "Quem substitui o Marvin?", "Uma pessoa da coordenação, coproprietária do app e dos fluxos, nomeada antes do piloto.")]
ph_ = 0.82
for i, (q, perg, rec) in enumerate(pend):
    y = BY + 0.65 + i * (ph_ + 0.08)
    s.forma(f"Fundo {q}", rx0, y, rw, ph_, fill=K5, decorativo=True)
    s.forma(f"Código {q}", rx0, y, 0.75, ph_, fill=AZUL,
            paras=[P(R(q, 16, True, BRANCO), algn="ctr", bullet=False)], anchor="ctr", ins=(0, 0, 0, 0))
    s.texto(f"Texto {q}", rx0 + 0.9, y + 0.06, rw - 1.0, ph_ - 0.1,
            [P(R(perg, 16, True)), P(R(rec, 14), antes=2)], anchor="ctr")
s.texto("Outras pendências", X0, 6.33, CW, 0.3,
        [P(R("Também em aberto, com recomendação no escopo: ", 14, True, K80),
           R("Q6 a Q10, detalhadas nas notas deste slide.", 14, False, K80))])
SLIDES.append(s)


# ---------------------------------------------------------------- 16 Próximos passos
s = Slide("Só título", notas=(
    "Pedido aos patrocinadores: garantir estas seis ações na preparação, de 2 a 3 semanas antes do Kaizen.\n"
    "Sem linha de base não há como provar o ganho; sem cadastro completo o app herda os 26% sem responsável; sem o "
    "layout comunicado a Contratada-C continua mandando planilhas fora do padrão.\n"
    "TI: ambiente, política de dados (DLP, que diz quais conectores podem ser usados juntos) e permissões do "
    "SharePoint.\n"
    "PC&S e gestão: a resposta sobre sigilo define a opção de segurança (Q13).\n"
    "Marvin: confirmar a fonte do app (Q12) e nomear o substituto (Q15)."))
s.titulo("Antes do Kaizen: medir a linha de base, limpar o cadastro e fechar o layout com a Contratada-C")
passos = [
    ("Medir as linhas de base dos indicadores (semana 0)", "Marvin, com a coordenação"),
    ("Corrigir o cadastro: as 8 áreas que faltam, já com gerente jr e sr, e as grafias unificadas", "Marvin e coordenação"),
    ("Comunicar à Contratada-C o layout fixo, a pasta e a data de vigência; pedir planilha de exemplo", "Coordenação de contratos"),
    ("Confirmar ambiente, política de dados e permissões do SharePoint", "TI / Power Platform"),
    ("Responder se os dados de andaimes são sigilosos entre gerentes (Q13)", "PC&S e gestão"),
    ("Confirmar a fonte do app (Q12) e nomear o substituto do administrador (Q15)", "Marvin"),
]
s.texto("Cabeçalho ação", X0 + 0.75, BY - 0.02, 7.6, 0.3, [P(R("Ação", 14, True, K80))])
s.texto("Cabeçalho quem", X0 + 8.75, BY - 0.02, 3.5, 0.3, [P(R("Quem", 14, True, K80))])
rh, rg = 0.62, 0.1
for i, (acao, quem) in enumerate(passos):
    y = BY + 0.35 + i * (rh + rg)
    s.forma(f"Linha {i + 1}", X0, y, CW, rh, fill=K5, decorativo=True)
    circulo_num(s, i + 1, X0 + 0.15, y + (rh - 0.42) / 2)
    s.texto(f"Ação {i + 1}", X0 + 0.75, y, 7.85, rh, [P(R(acao, 16))], anchor="ctr")
    s.texto(f"Quem {i + 1}", X0 + 8.75, y, CW - 8.9, rh, [P(R(quem, 16, True, AZUL))], anchor="ctr")
SLIDES.append(s)


# ---------------------------------------------------------------- 17 Encerramento
s = Slide("Encerramento", notas=(
    "Encerramento. Abrir para perguntas.\n"
    "Lembrar o que precisamos sair desta conversa: dono e prazo para cada ação da preparação e a resposta sobre sigilo, "
    "que destrava a decisão de segurança."))
s.ph([P("Obrigado")], "title")
s.ph([P("Marvin Teixeira · dono do processo e administrador do app")], "body", 1)
SLIDES.append(s)


# =============================================================================== pacote

def notas_mestre_xml():
    k80 = K80[1:]
    sp = ('<p:sp><p:nvSpPr><p:cNvPr id="2" name="Imagem do slide"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" '
          'noChangeAspect="1"/></p:cNvSpPr><p:nvPr><p:ph type="sldImg" idx="2"/></p:nvPr></p:nvSpPr>'
          '<p:spPr><a:xfrm><a:off x="381000" y="685800"/><a:ext cx="6096000" cy="3429000"/></a:xfrm>'
          '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln w="12700"><a:solidFill><a:prstClr val="black"/>'
          '</a:solidFill></a:ln></p:spPr></p:sp>'
          '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Anotações"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
          '<p:nvPr><p:ph type="body" sz="quarter" idx="3"/></p:nvPr></p:nvSpPr>'
          '<p:spPr><a:xfrm><a:off x="685800" y="4343400"/><a:ext cx="5486400" cy="4114800"/></a:xfrm>'
          '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
          '<p:txBody><a:bodyPr vert="horz" lIns="91440" tIns="45720" rIns="91440" bIns="45720" rtlCol="0"/><a:lstStyle/>'
          '<a:p><a:pPr lvl="0"/><a:r><a:rPr lang="pt-BR"/><a:t>Anotações</a:t></a:r></a:p></p:txBody></p:sp>')
    arvore = ('<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
              '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/>'
              f'</a:xfrm></p:grpSpPr>{sp}</p:spTree>')
    estilo = "".join(
        f'<a:lvl{n}pPr marL="{(n - 1) * 457200}" algn="l" defTabSz="914400" rtl="0" eaLnBrk="1" latinLnBrk="0" '
        f'hangingPunct="1"><a:defRPr sz="1200" kern="1200"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill>'
        f'<a:latin typeface="+mn-lt"/><a:ea typeface="+mn-ea"/><a:cs typeface="+mn-cs"/></a:defRPr></a:lvl{n}pPr>'
        for n in range(1, 10))
    mapa = ('<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" '
            'accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>')
    del k80
    return (K.XMLDECL + f'<p:notesMaster {NS}><p:cSld><p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>'
            f'{arvore}</p:cSld>{mapa}<p:notesStyle>{estilo}</p:notesStyle></p:notesMaster>')


def notas_xml(texto):
    paras = "".join(f'<a:p><a:r><a:rPr lang="pt-BR" dirty="0"/><a:t>{K.esc(l)}</a:t></a:r></a:p>'
                    for l in texto.split("\n"))
    arvore = ('<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
              '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/>'
              '</a:xfrm></p:grpSpPr>'
              '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Imagem do slide"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" '
              'noChangeAspect="1"/></p:cNvSpPr><p:nvPr><p:ph type="sldImg"/></p:nvPr></p:nvSpPr><p:spPr/></p:sp>'
              '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Anotações"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
              '<p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr/>'
              f'<p:txBody><a:bodyPr/><a:lstStyle/>{paras}</p:txBody></p:sp></p:spTree>')
    return (K.XMLDECL + f'<p:notes {NS}><p:cSld>{arvore}</p:cSld>'
            '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>')


def montar():
    partes = SL.pacote(modelo=False)
    ct_extra, rels_pres, ids = [], [], []
    for i, s in enumerate(SLIDES, 1):
        partes[f"ppt/slides/slide{i}.xml"] = s.xml()
        itens = [("rId1", "slideLayout", f"../slideLayouts/slideLayout{s.layout}.xml")]
        ct_extra.append((f"ppt/slides/slide{i}.xml", K.CT_OFF + "presentationml.slide+xml"))
        if s.notas:
            itens.append(("rId2", "notesSlide", f"../notesSlides/notesSlide{i}.xml"))
            partes[f"ppt/notesSlides/notesSlide{i}.xml"] = notas_xml(s.notas)
            partes[f"ppt/notesSlides/_rels/notesSlide{i}.xml.rels"] = K.rels(
                [("rId1", "notesMaster", "../notesMasters/notesMaster1.xml"), ("rId2", "slide", f"../slides/slide{i}.xml")])
            ct_extra.append((f"ppt/notesSlides/notesSlide{i}.xml", K.CT_OFF + "presentationml.notesSlide+xml"))
        partes[f"ppt/slides/_rels/slide{i}.xml.rels"] = K.rels(itens)
        rels_pres.append((f"rIdS{i}", "slide", f"slides/slide{i}.xml"))
        ids.append(f'<p:sldId id="{255 + i}" r:id="rIdS{i}"/>')
    # mestre de notas, com tema próprio (cópia do tema EMPRESAX)
    partes["ppt/notesMasters/notesMaster1.xml"] = notas_mestre_xml()
    partes["ppt/notesMasters/_rels/notesMaster1.xml.rels"] = K.rels([("rId1", "theme", "../theme/theme2.xml")])
    partes["ppt/theme/theme2.xml"] = K.tema_xml(tk)
    ct_extra += [("ppt/notesMasters/notesMaster1.xml", K.CT_OFF + "presentationml.notesMaster+xml"),
                 ("ppt/theme/theme2.xml", K.CT["theme"])]
    rels_pres.append(("rIdNM", "notesMaster", "notesMasters/notesMaster1.xml"))

    ct = partes["[Content_Types].xml"]
    ct = ct.replace("</Types>", "".join(f'<Override PartName="/{p}" ContentType="{c}"/>' for p, c in ct_extra) + "</Types>")
    partes["[Content_Types].xml"] = ct
    rp = partes["ppt/_rels/presentation.xml.rels"]
    novos = K.rels(rels_pres)
    novos = novos[novos.index("<Relationship "):novos.index("</Relationships>")]
    partes["ppt/_rels/presentation.xml.rels"] = rp.replace("</Relationships>", novos + "</Relationships>")
    pres = partes["ppt/presentation.xml"]
    pres = pres.replace("</p:sldMasterIdLst>",
                        '</p:sldMasterIdLst><p:notesMasterIdLst><p:notesMasterId r:id="rIdNM"/></p:notesMasterIdLst>'
                        f'<p:sldIdLst>{"".join(ids)}</p:sldIdLst>', 1)
    partes["ppt/presentation.xml"] = pres
    # propriedades do documento
    quando = "2026-11-09T12:00:00Z"
    partes["docProps/core.xml"] = (
        K.XMLDECL + '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        "<dc:title>Escopo do Kaizen: app de cobrança e liberação de andaimes</dc:title>"
        "<dc:creator>Marvin Teixeira</dc:creator><cp:keywords>Kaizen; andaimes; EMPRESAX</cp:keywords>"
        "<dc:description>Apresentação do ESCOPO.md v0.2 (09/11/2026), no design system EMPRESAX.</dc:description>"
        "<cp:lastModifiedBy>Marvin Teixeira</cp:lastModifiedBy><cp:revision>1</cp:revision>"
        f'<dcterms:created xsi:type="dcterms:W3CDTF">{quando}</dcterms:created>'
        f'<dcterms:modified xsi:type="dcterms:W3CDTF">{quando}</dcterms:modified></cp:coreProperties>')
    partes["docProps/app.xml"] = K.app_xml("Microsoft Office PowerPoint",
                                           f"<PresentationFormat>Widescreen</PresentationFormat><Slides>{len(SLIDES)}</Slides>"
                                           f"<Notes>{sum(1 for s in SLIDES if s.notas)}</Notes>")
    return K.empacotar(partes, DATA_ZIP)


def conferir(dados):
    """XML bem formado em todas as partes e tamanho mínimo de fonte (14 pt; 11 pt só em nota)."""
    import io
    import re
    import zipfile
    from xml.dom import minidom
    with zipfile.ZipFile(io.BytesIO(dados)) as z:
        for nome in z.namelist():
            if nome.endswith((".xml", ".rels")):
                minidom.parseString(z.read(nome))
        for nome in sorted(n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)):
            xml = z.read(nome).decode("utf-8")
            pequenos = [int(v) for v in re.findall(r'<a:rPr[^>]* sz="(\d+)"', xml) if int(v) < 1400 and int(v) != 1100]
            assert not pequenos, f"{nome}: fonte abaixo de 14 pt {pequenos}"


if __name__ == "__main__":
    dados = montar()
    conferir(dados)
    SAIDA.write_bytes(dados)
    print(f"{SAIDA} · {len(SLIDES)} slides · {len(dados) / 1024:.1f} KB")
