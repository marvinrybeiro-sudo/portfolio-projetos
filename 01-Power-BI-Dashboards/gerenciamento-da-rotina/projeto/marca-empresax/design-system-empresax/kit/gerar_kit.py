"""Kit de aplicação do design system EMPRESAX, gerado de ../tokens/tokens.json.

COMO RODAR (Windows, PowerShell, na raiz do projeto CentralBalancas):

    py -m venv <pasta-temporaria>\\venv-kit
    <pasta-temporaria>\\venv-kit\\Scripts\\python -m pip install python-pptx python-docx pymupdf jsonschema
    <pasta-temporaria>\\venv-kit\\Scripts\\python -I design-system-empresax\\kit\\gerar_kit.py

    Opções:
      --sem-office       não abre PowerPoint/Word (sem miniaturas novas e sem a conferência no Office real)
      --sem-pdf          não gera o PDF (gerar_pdf.py, Edge headless)
      --previas PASTA    PNG de cada página do PDF e folhas de contato, para conferir
      --schema ARQ.json  valida o tema do Power BI contra o reportThemeSchema-2.xxx.json baixado de
                         github.com/microsoft/powerbi-desktop-samples (pasta "Report Theme JSON Schema")

    Dependências: python-pptx (traz lxml e Pillow), python-docx e pymupdf (PDF); jsonschema só com --schema.
    O PowerPoint e o Word (se instalados) são usados por COM para exportar as miniaturas e conferir os
    arquivos; o script fecha o Office só se ele não estava aberto antes.

GRAVA EM design-system-empresax/kit/ (sobrescreve; não editar à mão):

    EMPRESAX-apresentacao.potx            modelo PowerPoint 16:9: tema (cores meio.pptx, Arial), mestre e 12 layouts
    EMPRESAX-apresentacao-exemplo.pptx    1 slide de cada layout com conteúdo genérico e gráfico nativo
    EMPRESAX-documento.dotx               modelo Word A4: estilos meio.word, tema, cabeçalho com a assinatura, rodapé
    EMPRESAX-documento-exemplo.docx       documento curto mostrando os estilos
    EMPRESAX-powerbi-tema.json            tema do Power BI no padrão do dashboard (meio.powerbi + meio.dashboard)
    EMPRESAX-cores-office.xml             esquema de cores do Office (Design › Variantes › Cores › Personalizar)
    EMPRESAX-tema-office.thmx             tema do Office (cores + fontes) para aplicar em arquivos existentes
    EMPRESAX-cores.ase                    amostras para Adobe Illustrator/InDesign/Photoshop
    logos/                              cópia byte a byte das assinaturas de ../img/
    miniaturas/                         PNG dos slides e do documento de exemplo (só com Office instalado)
    LEIA-ME.txt                         o que usar, por público
    Design-System-EMPRESAX-v<versão>.pdf, -site.zip e -kit.zip (versão lida da capa do index.html)

Regras da marca seguidas: assinatura sempre o arquivo oficial, nunca recomposta nem tratada; ≥ 30 mm
de largura (manual p. 10) e área de respiro X = 1/6 da largura (p. 8, medido).
Capa e Encerramento (decisão 13 = C, 23/10/2026): faixa azul EMPRESAX com o título e a assinatura COLORIDA
sobre o branco, acima da faixa, com X livre. Até a v0.2 a capa era toda azul com uma cópia da negativa
cujo campo preto o script tornava transparente; esse tratamento saiu do gerador (o arquivo oficial não é
mais alterado). Se a Comunicação enviar uma negativa oficial com fundo transparente (pergunta 5 do
index.html, seção 15), a capa azul pode voltar com o arquivo dela, sem derivação.
Fonte: Arial, substituta declarada da Helvetica no Office e no Power BI (decisão 4).
"""
import argparse
import hashlib
import io
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import uuid
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape as _escape

AQUI = Path(__file__).resolve().parent          # design-system-empresax/kit
RAIZ = AQUI.parent                              # design-system-empresax
sys.dont_write_bytecode = True                  # sem __pycache__ em tokens/ e kit/
sys.path.insert(0, str(RAIZ / "tokens"))
sys.path.insert(0, str(AQUI))
import gerar as G  # noqa: E402  (carregar, resolver, Modelo)

IMG = RAIZ / "img"
LOGO_COR = IMG / "empresax-assinatura-cor.png"
LOGO_MIN_MM = 30.0          # manual p. 10
LOGO_X = 0.1668             # X = altura do A ÷ largura da assinatura (medido, pp. 2 e 8)

ARQ = {
    "potx": "EMPRESAX-apresentacao.potx",
    "pptx": "EMPRESAX-apresentacao-exemplo.pptx",
    "dotx": "EMPRESAX-documento.dotx",
    "docx": "EMPRESAX-documento-exemplo.docx",
    "pbi": "EMPRESAX-powerbi-tema.json",
    "cores": "EMPRESAX-cores-office.xml",
    "thmx": "EMPRESAX-tema-office.thmx",
    "ase": "EMPRESAX-cores.ase",
    "leia": "LEIA-ME.txt",
}

XMLDECL = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS_WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
NS_PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_OFF = "application/vnd.openxmlformats-officedocument."
CT = {
    "pres": CT_OFF + "presentationml.presentation.main+xml",
    "potx": CT_OFF + "presentationml.template.main+xml",
    "master": CT_OFF + "presentationml.slideMaster+xml",
    "layout": CT_OFF + "presentationml.slideLayout+xml",
    "theme": CT_OFF + "theme+xml",
    "presProps": CT_OFF + "presentationml.presProps+xml",
    "viewProps": CT_OFF + "presentationml.viewProps+xml",
    "tableStyles": CT_OFF + "presentationml.tableStyles+xml",
    "core": "application/vnd.openxmlformats-package.core-properties+xml",
    "app": CT_OFF + "extended-properties+xml",
    "doc": CT_OFF + "wordprocessingml.document.main+xml",
    "dotx": CT_OFF + "wordprocessingml.template.main+xml",
    "styles": CT_OFF + "wordprocessingml.styles+xml",
    "settings": CT_OFF + "wordprocessingml.settings+xml",
    "fontTable": CT_OFF + "wordprocessingml.fontTable+xml",
    "numbering": CT_OFF + "wordprocessingml.numbering+xml",
    "header": CT_OFF + "wordprocessingml.header+xml",
    "footer": CT_OFF + "wordprocessingml.footer+xml",
    "themeManager": CT_OFF + "themeManager+xml",
}
SLOTS = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"]


def esc(t):
    return _escape(str(t), {'"': "&quot;"})


# =============================================================================== tokens

class Tokens:
    def __init__(self):
        self.raiz = G.carregar()
        self.m = G.Modelo(self.raiz)
        ext = self.raiz["$extensions"]["br.com.empresax.design-system"]
        self.versao = ext["versao"]
        self.data = ext["data"]                      # AAAA-MM-DD
        a, me, d = (int(x) for x in self.data.split("-"))
        self.data_zip = (a, me, d, 12, 0, 0)
        self.data_br = f"{d:02d}/{me:02d}/{a}"

    def v(self, caminho):
        return self.m.val(caminho)

    def hx(self, caminho):
        """'RRGGBB' maiúsculo, sem #."""
        return self.v(caminho).upper().lstrip("#")[:6]

    def cor_pptx(self, slot):
        return self.hx(f"meio.pptx.cor.{slot}")


# =============================================================================== pacote OOXML

def empacotar(partes, data_zip):
    """dict nome → bytes|str  →  bytes do zip (ordem e datas fixas: saída reprodutível)."""
    ordem = ["[Content_Types].xml", "_rels/.rels"] + sorted(k for k in partes if k not in ("[Content_Types].xml", "_rels/.rels"))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in ordem:
            dados = partes[nome]
            if isinstance(dados, str):
                dados = dados.encode("utf-8")
            zi = zipfile.ZipInfo(nome, data_zip)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, dados)
    return buf.getvalue()


def reempacotar(dados, data_zip, trocar_ct=None):
    """Reabre um zip OOXML, troca content types ({antigo: novo}) e regrava com datas fixas."""
    partes = {}
    with zipfile.ZipFile(io.BytesIO(dados)) as z:
        for n in z.namelist():
            partes[n] = z.read(n)
    if trocar_ct:
        ct = partes["[Content_Types].xml"].decode("utf-8")
        for a, b in trocar_ct.items():
            ct = ct.replace(f'ContentType="{a}"', f'ContentType="{b}"')
        partes["[Content_Types].xml"] = ct.encode("utf-8")
    return empacotar(partes, data_zip)


def content_types(overrides, defaults=None):
    d = {"rels": "application/vnd.openxmlformats-package.relationships+xml", "xml": "application/xml"}
    d.update(defaults or {})
    linhas = [f'<Default Extension="{e}" ContentType="{c}"/>' for e, c in d.items()]
    linhas += [f'<Override PartName="/{p}" ContentType="{c}"/>' for p, c in overrides.items()]
    return XMLDECL + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">' + "".join(linhas) + "</Types>"


def rels(itens):
    """itens: lista de (id, tipo, alvo[, externo])."""
    out = []
    for it in itens:
        rid, tipo, alvo = it[:3]
        t = tipo if tipo.startswith("http") else REL + tipo
        ext = ' TargetMode="External"' if len(it) > 3 and it[3] else ""
        out.append(f'<Relationship Id="{rid}" Type="{t}" Target="{esc(alvo)}"{ext}/>')
    return XMLDECL + f'<Relationships xmlns="{PKG_REL}">' + "".join(out) + "</Relationships>"


def core_xml(tk, titulo, descricao):
    quando = f"{tk.data}T12:00:00Z"
    return (XMLDECL + '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            f"<dc:title>{esc(titulo)}</dc:title><dc:creator>Design system EMPRESAX</dc:creator>"
            f"<cp:keywords>EMPRESAX; design system; v{tk.versao}</cp:keywords><dc:description>{esc(descricao)}</dc:description>"
            "<cp:lastModifiedBy>Design system EMPRESAX</cp:lastModifiedBy><cp:revision>1</cp:revision>"
            f'<dcterms:created xsi:type="dcterms:W3CDTF">{quando}</dcterms:created>'
            f'<dcterms:modified xsi:type="dcterms:W3CDTF">{quando}</dcterms:modified></cp:coreProperties>')


def app_xml(aplicacao, extra=""):
    return (XMLDECL + '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
            'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
            f"<Application>{aplicacao}</Application>{extra}<Company>EMPRESAX</Company></Properties>")


# =============================================================================== tema do Office

def tema_xml(tk, nome="EMPRESAX"):
    cores = "".join(f'<a:{s}><a:srgbClr val="{tk.cor_pptx(s)}"/></a:{s}>' for s in SLOTS)
    maj, mn = tk.v("meio.pptx.fonte.major"), tk.v("meio.pptx.fonte.minor")

    def fonte(tag, f):
        return f'<a:{tag}><a:latin typeface="{esc(f)}"/><a:ea typeface=""/><a:cs typeface=""/></a:{tag}>'

    def ln(w):
        return (f'<a:ln w="{w}" cap="flat" cmpd="sng" algn="ctr"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
                '<a:prstDash val="solid"/><a:miter lim="800000"/></a:ln>')
    fmt = ('<a:fmtScheme name="EMPRESAX"><a:fillStyleLst>'
           '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
           '<a:solidFill><a:schemeClr val="phClr"><a:tint val="60000"/></a:schemeClr></a:solidFill>'
           '<a:solidFill><a:schemeClr val="phClr"><a:shade val="80000"/></a:schemeClr></a:solidFill>'
           '</a:fillStyleLst><a:lnStyleLst>' + ln(9525) + ln(12700) + ln(19050) + '</a:lnStyleLst>'
           '<a:effectStyleLst>' + '<a:effectStyle><a:effectLst/></a:effectStyle>' * 3 + '</a:effectStyleLst>'
           '<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
           '<a:solidFill><a:schemeClr val="phClr"><a:tint val="95000"/></a:schemeClr></a:solidFill>'
           '<a:solidFill><a:schemeClr val="phClr"><a:shade val="90000"/></a:schemeClr></a:solidFill>'
           '</a:bgFillStyleLst></a:fmtScheme>')
    return (XMLDECL + f'<a:theme xmlns:a="{NS_A}" name="{esc(nome)}"><a:themeElements>'
            f'<a:clrScheme name="{esc(nome)}">{cores}</a:clrScheme>'
            f'<a:fontScheme name="{esc(nome)}">{fonte("majorFont", maj)}{fonte("minorFont", mn)}</a:fontScheme>'
            f"{fmt}</a:themeElements><a:objectDefaults/><a:extraClrSchemeLst/></a:theme>")


def cores_office_xml(tk, nome="EMPRESAX"):
    cores = "".join(f'<a:{s}><a:srgbClr val="{tk.cor_pptx(s)}"/></a:{s}>' for s in SLOTS)
    return XMLDECL + f'<a:clrScheme xmlns:a="{NS_A}" name="{esc(nome)}">{cores}</a:clrScheme>'


def thmx_bytes(tk):
    partes = {
        "[Content_Types].xml": content_types({"theme/theme/themeManager.xml": CT["themeManager"],
                                              "theme/theme/theme1.xml": CT["theme"]}),
        "_rels/.rels": rels([("rId1", "officeDocument", "theme/theme/themeManager.xml")]),
        "theme/theme/themeManager.xml": XMLDECL + f'<a:themeManager xmlns:a="{NS_A}"/>',
        "theme/theme/_rels/themeManager.xml.rels": rels([("rId1", "theme", "theme1.xml")]),
        "theme/theme/theme1.xml": tema_xml(tk),
    }
    return empacotar(partes, tk.data_zip)


def ase_bytes(tk):
    """Adobe Swatch Exchange 1.0: grupo EMPRESAX com marca, neutros, séries e status (RGB)."""
    def bloco(tipo, dados):
        return struct.pack(">HI", tipo, len(dados)) + dados

    def nome_ase(n):
        u = (n + "\0").encode("utf-16-be")
        return struct.pack(">H", len(u) // 2) + u

    def cor(n, hx):
        r, g, b = (int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4))
        return bloco(0x0001, nome_ase(n) + b"RGB " + struct.pack(">fffH", r, g, b, 2))

    itens = [("Azul EMPRESAX", "primitivo.cor.azul-empresax"), ("Azul descritor", "primitivo.cor.azul-descritor"),
             ("Azul 10%", "primitivo.cor.azul-10"), ("Branco", "primitivo.cor.branco"), ("Preto", "primitivo.cor.preto"),
             ("Cinza K90", "primitivo.cor.cinza.k90"), ("Cinza K80", "primitivo.cor.cinza.k80"),
             ("Cinza K60", "primitivo.cor.cinza.k60"), ("Cinza K30", "primitivo.cor.cinza.k30"),
             ("Cinza K10", "primitivo.cor.cinza.k10"), ("Cinza K5", "primitivo.cor.cinza.k05")]
    itens += [("Traco da marca", "primitivo.cor.traco-marca"),
              ("Dashboard texto", "primitivo.cor.dashboard.texto"),
              ("Dashboard texto secundario", "primitivo.cor.dashboard.texto-secundario"),
              ("Dashboard pagina", "primitivo.cor.dashboard.pagina"),
              ("Dashboard borda", "primitivo.cor.dashboard.borda")]
    for i, s in enumerate(("azul", "ceu", "areia", "malva", "petroleo", "cafe"), 1):
        itens.append((f"Serie {i} {s}", f"primitivo.cor.serie.claro.{s}"))
    for i in range(1, 5):
        itens.append((f"Serie com ordem {i}", f"primitivo.cor.serie-seq.claro.{i}"))
    for s in ("vencida", "esta-semana", "ate-30", "em-dia", "sem-data"):
        for k in ("grafico", "texto", "fundo"):
            itens.append((f"Status {s} {k}", f"primitivo.cor.status.claro.{s}.{k}"))
    blocos = [bloco(0xC001, nome_ase(f"EMPRESAX v{tk.versao}"))]
    blocos += [cor(f"{n} #{tk.hx(c)}", tk.hx(c)) for n, c in itens]
    blocos.append(bloco(0xC002, b""))
    return b"ASEF" + struct.pack(">HHI", 1, 0, len(blocos)) + b"".join(blocos), len(itens)


def ler_ase(dados):
    assert dados[:4] == b"ASEF"
    _, _, n = struct.unpack(">HHI", dados[4:12])
    pos, cores = 12, []
    for _ in range(n):
        tipo, tam = struct.unpack(">HI", dados[pos:pos + 6])
        corpo = dados[pos + 6:pos + 6 + tam]
        if tipo == 0x0001:
            nl = struct.unpack(">H", corpo[:2])[0]
            nome = corpo[2:2 + nl * 2].decode("utf-16-be").rstrip("\0")
            r, g, b = struct.unpack(">fff", corpo[2 + nl * 2 + 4:2 + nl * 2 + 16])
            cores.append((nome, "%02X%02X%02X" % tuple(round(x * 255) for x in (r, g, b))))
        pos += 6 + tam
    assert pos == len(dados), "ASE com bytes sobrando"
    return cores


# =============================================================================== logos

def proporcao_png(caminho):
    from PIL import Image
    with Image.open(caminho) as im:
        return im.size[0] / im.size[1]


# =============================================================================== PowerPoint

EMU = 914400


def e(pol):
    return int(round(pol * EMU))


class Grade:
    """Grade do slide em polegadas (meio.pptx.slide)."""
    def __init__(self, tk):
        self.W = tk.v("meio.pptx.slide.largura")
        self.H = tk.v("meio.pptx.slide.altura")
        self.M = tk.v("meio.pptx.slide.margem")
        self.n = int(tk.v("meio.pptx.slide.colunas"))
        self.g = tk.v("meio.pptx.slide.medianiz")
        self.CW = self.W - 2 * self.M
        self.col = (self.CW - (self.n - 1) * self.g) / self.n
        # assinatura no mestre: 1,25 pol = 31,75 mm (≥ 30 mm), canto superior direito
        self.LW = 1.25
        self.LH = self.LW / proporcao_png(LOGO_COR)
        self.X = self.LW * LOGO_X
        self.LX = self.W - self.M - self.LW
        self.TW = self.span(10)                       # título: 10 colunas (sobra > X até a assinatura)
        self.FY = self.M + self.LH + self.X           # filete sob o título, a X da assinatura
        self.BY = self.FY + 0.3                       # topo do corpo
        self.BB = 6.65                                # base do corpo
        self.RY = 6.98                                # rodapé
        assert self.LW * 25.4 >= LOGO_MIN_MM
        assert self.M + self.TW + self.X <= self.LX

    def span(self, k):
        return k * self.col + (k - 1) * self.g

    def x(self, i):
        return self.M + i * (self.col + self.g)


def xfrm(x, y, w, h):
    return f'<a:xfrm><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(w)}" cy="{e(h)}"/></a:xfrm>'


def preench(cor):
    if cor is None:
        return "<a:noFill/>"
    if cor.startswith("#"):
        return f'<a:solidFill><a:srgbClr val="{cor[1:]}"/></a:solidFill>'
    return f'<a:solidFill><a:schemeClr val="{cor}"/></a:solidFill>'


DECORATIVO = ('<a:extLst><a:ext uri="{C183D7F6-B498-43B3-948B-1728B52AA6E4}">'
              '<adec:decorative xmlns:adec="http://schemas.microsoft.com/office/drawing/2017/decorative" val="1"/>'
              '</a:ext></a:extLst>')


def rpr(tag="a:defRPr", sz=None, b=None, cor=None, cap=None, spc=None, lang=False):
    at = []
    if lang:
        at.append('lang="pt-BR"')
    if sz is not None:
        at.append(f'sz="{int(round(sz * 100))}"')
    if b is not None:
        at.append(f'b="{1 if b else 0}"')
    if cap:
        at.append('cap="all"')
    if spc is not None:
        at.append(f'spc="{spc}"')
    filho = preench(cor) if cor else ""
    return f'<{tag} {" ".join(at)}>{filho}</{tag}>' if filho else f'<{tag} {" ".join(at)}/>'


class Arvore:
    """spTree de mestre/layout/slide. Coordenadas em polegadas."""
    def __init__(self):
        self.n = 1
        self.itens = []

    def _id(self):
        self.n += 1
        return self.n

    def xml(self):
        return ('<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/>'
                '<a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>' + "".join(self.itens) + "</p:spTree>")

    def ph(self, nome, tipo, idx, caixa, prompt, *, sz=None, b=None, cor=None, cap=False, spc=None, algn=None,
           anchor="t", marcador=None, lnspc=None, niveis=None, quarter=False, mestre=False):
        """Espaço reservado. marcador: None = herda; False = sem marcador. niveis: prompts por nível."""
        at = []
        if tipo:
            at.append(f'type="{tipo}"')
        if quarter:
            at.append('sz="quarter"')
        if idx is not None:
            at.append(f'idx="{idx}"')
        if not mestre:
            at.append('hasCustomPrompt="1"')
        lst = ""
        if any(v is not None for v in (sz, b, cor, algn, lnspc)) or cap or marcador is False:
            ppr_at = []
            if marcador is False:
                ppr_at += ['marL="0"', 'indent="0"']
            if algn:
                ppr_at.append(f'algn="{algn}"')
            filhos = ""
            if lnspc:
                filhos += f'<a:lnSpc><a:spcPct val="{int(lnspc * 1000)}"/></a:lnSpc>'
            if marcador is False:
                filhos += "<a:buNone/>"
            filhos += rpr(sz=sz, b=b, cor=cor, cap=cap, spc=spc)
            lst = f'<a:lvl1pPr {" ".join(ppr_at)}>{filhos}</a:lvl1pPr>'
        corpo = ""
        for i, texto in enumerate(niveis or [prompt]):
            nivel = f'<a:pPr lvl="{i}"/>' if i else ""
            corpo += f'<a:p>{nivel}<a:r><a:rPr lang="pt-BR" dirty="0"/><a:t>{esc(texto)}</a:t></a:r></a:p>'
        self.itens.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{self._id()}" name="{esc(nome)}"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            f'<p:nvPr><p:ph {" ".join(at)}/></p:nvPr></p:nvSpPr><p:spPr>{xfrm(*caixa)}</p:spPr>'
            f'<p:txBody><a:bodyPr vert="horz" lIns="0" tIns="0" rIns="0" bIns="0" rtlCol="0" anchor="{anchor}"><a:normAutofit/></a:bodyPr>'
            f"<a:lstStyle>{lst}</a:lstStyle>{corpo}</p:txBody></p:sp>")

    def ret(self, nome, caixa, cor, linha=None, decorativo=True):
        ln = "<a:ln><a:noFill/></a:ln>" if not linha else f'<a:ln w="{int(linha[0] * 12700)}">{preench(linha[1])}</a:ln>'
        self.itens.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{self._id()}" name="{esc(nome)}">{DECORATIVO if decorativo else ""}</p:cNvPr>'
            f'<p:cNvSpPr/><p:nvPr userDrawn="1"/></p:nvSpPr><p:spPr>{xfrm(*caixa)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
            f"{preench(cor)}{ln}</p:spPr></p:sp>")

    def texto(self, nome, caixa, txt, *, sz, cor, b=False, algn="l", anchor="ctr", cap=False, spc=None, campo=None):
        r = rpr("a:rPr", sz=sz, b=b, cor=cor, cap=cap, spc=spc, lang=True)
        if campo:
            corpo = f'<a:fld id="{{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}}" type="{campo}">{r}<a:t>{esc(txt)}</a:t></a:fld>'
        else:
            corpo = f"<a:r>{r}<a:t>{esc(txt)}</a:t></a:r>"
        self.itens.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{self._id()}" name="{esc(nome)}"/><p:cNvSpPr txBox="1"/><p:nvPr userDrawn="1"/></p:nvSpPr>'
            f'<p:spPr>{xfrm(*caixa)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" rtlCol="0" anchor="{anchor}"><a:noAutofit/></a:bodyPr>'
            f'<a:lstStyle/><a:p><a:pPr algn="{algn}"/>{corpo}</a:p></p:txBody></p:sp>')

    def imagem(self, nome, descr, rid, caixa):
        self.itens.append(
            f'<p:pic><p:nvPicPr><p:cNvPr id="{self._id()}" name="{esc(nome)}" descr="{esc(descr)}"/>'
            f'<p:cNvPicPr><a:picLocks noGrp="1" noChangeAspect="1"/></p:cNvPicPr><p:nvPr userDrawn="1"/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr>{xfrm(*caixa)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')


ALT_ASSINATURA = "Assinatura EMPRESAX (EmpresaX, Parceira-A, Parceira-B)"


class Slides:
    """Monta o pacote do modelo PowerPoint a partir dos tokens."""

    def __init__(self, tk):
        self.tk = tk
        self.g = Grade(tk)
        esc_ = "tipografia.escala.slides-pt."
        self.pt = {k: tk.v(esc_ + k) for k in ("rotulo", "nota", "corpo-compacto", "corpo", "subtitulo", "titulo", "capa", "numero")}
        em = float(tk.v("tipografia.rotulo.espacamento").replace("em", ""))
        self.spc_rotulo = int(round(em * self.pt["rotulo"] * 100))
        self.k80 = "#" + tk.hx("primitivo.cor.cinza.k80")
        self.k10 = "#" + tk.hx("primitivo.cor.cinza.k10")
        self.logo_prop = proporcao_png(LOGO_COR)
        self.tabela_guid = "{" + str(uuid.uuid5(uuid.NAMESPACE_URL, "https://empresax/design-system/tabela")).upper() + "}"
        self.layouts = []   # (nome, xml, usa_assinatura_propria)
        self._montar_layouts()

    # ------------------------------------------------------------------ peças comuns
    def _titulo(self, a, prompt="Título: escreva a conclusão do slide (frase curta)"):
        g = self.g
        a.ph("Título", "title", None, (g.M, g.M, g.TW, g.LH), prompt, anchor="b")
        a.ret("Filete", (g.M, g.FY, g.TW, 2 / 72), "tx2")

    def _rodape_escuro(self, a):
        g = self.g
        a.texto("Classificação", (g.M, g.RY, 3, 0.25), "Uso interno", sz=self.pt["nota"], cor="bg1")

    def _nota(self, a, idx, caixa):
        a.ph("Fonte e data", "body", idx, caixa, "Fonte: sistema ou planilha · dados até dd/mm/aaaa",
             sz=self.pt["nota"], cor=self.k80, marcador=False, anchor="t", quarter=True)

    def _layout(self, nome, a, tipo=None, fundo=None, mostrar_mestre=True, assinatura=False):
        bg = f'<p:bg><p:bgPr>{preench(fundo)}<a:effectLst/></p:bgPr></p:bg>' if fundo else ""
        at = [f'xmlns:a="{NS_A}"', f'xmlns:r="{NS_R}"', f'xmlns:p="{NS_P}"', 'preserve="1"']
        if tipo:
            at.append(f'type="{tipo}"')
        if not mostrar_mestre:
            at.append('showMasterSp="0"')
        xml = (XMLDECL + f'<p:sldLayout {" ".join(at)}><p:cSld name="{esc(nome)}">{bg}{a.xml()}</p:cSld>'
               '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')
        self.layouts.append((nome, xml, assinatura))

    # ------------------------------------------------------------------ layouts
    def _montar_layouts(self):
        g, pt = self.g, self.pt
        corpo_niveis = ["Texto: uma ideia por tópico", "Segundo nível", "Terceiro nível"]

        # 1 Capa — decisão 13 = C: faixa azul EMPRESAX com o título; assinatura colorida (arquivo oficial, sem
        #   tratamento) no branco, acima da faixa, com a área X livre; sem elementos do mestre
        a = Arvore()
        nw = 2.6                                   # 66 mm, tamanho de destaque da p. 15
        nh = nw / self.logo_prop
        faixa = 3.0                                # topo da faixa azul (pol)
        assert g.M + nh + nw * LOGO_X <= faixa, "capa: a faixa invade a área X da assinatura"
        assert nw * 25.4 >= LOGO_MIN_MM
        a.ret("Faixa azul", (0, faixa, g.W, g.H - faixa), "tx2")
        a.imagem("Assinatura EMPRESAX", ALT_ASSINATURA, "rId2", (g.M, g.M, nw, nh))
        a.ph("Sobretítulo", "body", 13, (g.M, 3.5, g.TW, 0.35), "NOME DA ÁREA OU DO EVENTO",
             sz=pt["rotulo"], b=True, cor="bg1", cap=True, spc=self.spc_rotulo, marcador=False, quarter=True)
        a.ph("Título", "ctrTitle", None, (g.M, 3.95, g.TW, 1.4), "Título da apresentação",
             sz=pt["capa"], b=True, cor="bg1", lnspc=90)
        a.ph("Subtítulo", "subTitle", 1, (g.M, 5.45, g.TW, 0.7), "Subtítulo: o que o público vai decidir ou aprender",
             sz=pt["subtitulo"], b=False, cor="bg1", marcador=False)
        a.ph("Autor e data", "body", 14, (g.M, 6.3, g.TW, 0.35), "Nome de quem apresenta · mês/aaaa",
             sz=pt["corpo-compacto"], cor="bg1", marcador=False, quarter=True)
        self._rodape_escuro(a)
        self._layout("Capa", a, "title", mostrar_mestre=False, assinatura=True)

        # 2 Título e conteúdo
        a = Arvore()
        self._titulo(a)
        a.ph("Conteúdo", None, 1, (g.M, g.BY, g.CW, g.BB - g.BY), "", niveis=corpo_niveis)
        self._layout("Título e conteúdo", a, "obj")

        # 3 Seção
        a = Arvore()
        a.ph("Número da seção", "body", 13, (g.M, 2.5, g.TW, 0.35), "SEÇÃO 01",
             sz=pt["rotulo"], b=True, cor="tx2", cap=True, spc=self.spc_rotulo, marcador=False, quarter=True)
        a.ph("Título da seção", "title", None, (g.M, 2.9, g.TW, 1.35), "Título da seção",
             sz=pt["capa"], cor="tx2", anchor="t", lnspc=90)
        a.ret("Filete", (g.M, 4.4, 1.0, 4 / 72), "tx2")
        a.ph("Descrição", "body", 1, (g.M, 4.65, g.TW, 1.2), "Uma frase sobre o que vem nesta parte",
             sz=pt["subtitulo"], cor=self.k80, marcador=False)
        self._layout("Seção", a, "secHead")

        # 4 Duas colunas
        a = Arvore()
        self._titulo(a)
        a.ph("Coluna esquerda", None, 1, (g.M, g.BY, g.span(6), g.BB - g.BY), "", niveis=corpo_niveis, quarter=False)
        a.ph("Coluna direita", None, 2, (g.x(6), g.BY, g.span(6), g.BB - g.BY), "", niveis=corpo_niveis)
        self._layout("Duas colunas", a, "twoObj")

        # 5 Comparação
        a = Arvore()
        self._titulo(a)
        for i, (col, lado) in enumerate(((0, "A"), (6, "B"))):
            a.ph(f"Cabeçalho {lado}", "body", 1 + 2 * i, (g.x(col), g.BY, g.span(6), 0.45), f"Opção {lado}",
                 sz=pt["subtitulo"], b=True, cor="tx1", marcador=False, anchor="b")
            a.ret(f"Linha {lado}", (g.x(col), g.BY + 0.55, g.span(6), 1.5 / 72), "tx1")
            a.ph(f"Conteúdo {lado}", None, 2 + 2 * i, (g.x(col), g.BY + 0.75, g.span(6), g.BB - g.BY - 0.75), "",
                 niveis=["Critério 1 (mesma ordem nas duas colunas)", "Detalhe"])
        self._layout("Comparação", a, "twoTxTwoObj")

        # 6 e 7 Indicadores — padrão Card da seção 10: rótulo, valor, contexto, status em texto
        for n in (4, 3):
            a = Arvore()
            self._titulo(a, "Título: o que os indicadores dizem, em uma frase")
            cols = 12 // n
            topo, alt = g.BY + 0.1, 3.25
            for i in range(n):
                x, w = g.x(i * cols), g.span(cols)
                a.ret(f"Cartão {i + 1}", (x, topo, w, alt), "bg1", linha=(0.75, self.k10))
                a.ret(f"Faixa do cartão {i + 1}", (x, topo, w, 3 / 72), "tx2")
                p, base = 0.2, 20 + i * 4
                a.ph(f"Rótulo {i + 1}", "body", base, (x + p, topo + 0.3, w - 2 * p, 0.45), "Nome do indicador",
                     sz=pt["corpo-compacto"], b=True, cor="tx1", marcador=False, quarter=True)
                a.ph(f"Valor {i + 1}", "body", base + 1, (x + p, topo + 0.8, w - 2 * p, 1.0), "00",
                     sz=pt["numero"], b=True, cor="tx1", marcador=False, anchor="ctr", lnspc=90, quarter=True)
                a.ph(f"Contexto {i + 1}", "body", base + 2, (x + p, topo + 1.9, w - 2 * p, 0.65),
                     "de 000 · meta ou referência", sz=pt["corpo-compacto"], cor=self.k80, marcador=False, quarter=True)
                a.ph(f"Status {i + 1}", "body", base + 3, (x + p, topo + 2.65, w - 2 * p, 0.4),
                     "● Status em texto", sz=pt["corpo-compacto"], b=True, cor="tx1", marcador=False, quarter=True)
            a.ph("Leitura", "body", 40, (g.M, topo + alt + 0.3, g.CW, g.BB - topo - alt - 0.3),
                 "Leitura e fonte: o que muda na decisão · sistema · dados até dd/mm/aaaa",
                 sz=pt["corpo-compacto"], cor=self.k80, marcador=False, quarter=True)
            self._layout(f"Indicadores ({n} cartões)", a)

        # 8 Gráfico + conclusão
        a = Arvore()
        self._titulo(a, "Título-conclusão: o que o gráfico mostra (ex.: A cresceu nos quatro trimestres)")
        gh = 6.4 - g.BY
        a.ph("Gráfico", "chart", 13, (g.M, g.BY, g.span(8), gh), "Clique no ícone para inserir um gráfico nativo", quarter=True)
        px, pw = g.x(8), g.span(4)
        a.ret("Painel da conclusão", (px, g.BY, pw, gh), "bg2")
        a.texto("Rótulo da conclusão", (px + 0.25, g.BY + 0.25, pw - 0.5, 0.3), "Conclusão",
                sz=pt["rotulo"], cor="tx2", b=True, cap=True, spc=self.spc_rotulo, anchor="t")
        a.ph("Conclusão", "body", 14, (px + 0.25, g.BY + 0.7, pw - 0.5, gh - 0.95),
             "O que fazer com isso: duas ou três frases curtas", sz=pt["corpo"], cor="tx1", marcador=False, quarter=True)
        self._nota(a, 15, (g.M, 6.5, g.span(8), 0.3))
        self._layout("Gráfico + conclusão", a, "chartAndTx")

        # 9 Tabela
        a = Arvore()
        self._titulo(a)
        a.ph("Tabela", "tbl", 13, (g.M, g.BY, g.CW, 6.4 - g.BY), "Clique no ícone para inserir uma tabela", quarter=True)
        self._nota(a, 14, (g.M, 6.5, g.CW, 0.3))
        self._layout("Tabela", a, "tbl")

        # 10 Só título
        a = Arvore()
        self._titulo(a)
        self._layout("Só título", a, "titleOnly")

        # 11 Em branco (mantém assinatura e rodapé do mestre)
        self._layout("Em branco", Arvore(), "blank")

        # 12 Encerramento — mesmo padrão da capa: assinatura colorida centrada no branco, faixa azul embaixo
        a = Arvore()
        nw = 2.6
        nh = nw / self.logo_prop
        topo, faixa = 1.1, 3.75
        assert topo + nh + nw * LOGO_X <= faixa, "encerramento: a faixa invade a área X da assinatura"
        a.ret("Faixa azul", (0, faixa, g.W, g.H - faixa), "tx2")
        a.imagem("Assinatura EMPRESAX", ALT_ASSINATURA, "rId2", ((g.W - nw) / 2, topo, nw, nh))
        a.ph("Mensagem final", "title", None, (g.M, 4.2, g.CW, 0.9), "Obrigado",
             sz=pt["capa"], b=True, cor="bg1", algn="ctr", anchor="b")
        a.ph("Contato", "body", 1, (g.M, 5.3, g.CW, 1.0), "Nome · e-mail · canal do Teams",
             sz=pt["corpo"], cor="bg1", algn="ctr", marcador=False)
        self._rodape_escuro(a)
        self._layout("Encerramento", a, "obj", mostrar_mestre=False, assinatura=True)

    # ------------------------------------------------------------------ mestre
    def _estilo_nivel(self, n, marL, indent, sz, marcador, antes):
        bu = ("<a:buNone/>" if not marcador else
              '<a:buClr><a:schemeClr val="tx2"/></a:buClr><a:buFont typeface="Arial" panose="020B0604020202020204"/>'
              f'<a:buChar char="{marcador}"/>')
        return (f'<a:lvl{n}pPr marL="{marL}" indent="{indent}" algn="l" defTabSz="914400" rtl="0" eaLnBrk="1" latinLnBrk="0" hangingPunct="1">'
                f'<a:lnSpc><a:spcPct val="110000"/></a:lnSpc><a:spcBef><a:spcPts val="{antes}"/></a:spcBef>{bu}'
                f'<a:defRPr sz="{int(sz * 100)}" kern="1200"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill>'
                f'<a:latin typeface="+mn-lt"/><a:ea typeface="+mn-ea"/><a:cs typeface="+mn-cs"/></a:defRPr></a:lvl{n}pPr>')

    def mestre_xml(self):
        g, pt = self.g, self.pt
        a = Arvore()
        a.ph("Título", "title", None, (g.M, g.M, g.TW, g.LH), "Clique para editar o estilo do título", anchor="b", mestre=True)
        a.ph("Texto", "body", 1, (g.M, g.BY, g.CW, g.BB - g.BY), "", mestre=True,
             niveis=["Clique para editar os estilos de texto", "Segundo nível", "Terceiro nível", "Quarto nível", "Quinto nível"])
        a.imagem("Assinatura EMPRESAX", ALT_ASSINATURA, "rIdLogo", (g.LX, g.M, g.LW, g.LH))
        a.texto("Classificação", (g.M, g.RY, 3, 0.25), "Uso interno", sz=pt["nota"], cor=self.k80)
        a.texto("Número do slide", (g.W - g.M - 1.0, g.RY, 1.0, 0.25), "‹nº›", sz=pt["nota"], cor=self.k80,
                algn="r", campo="slidenum")
        titulo = ('<p:titleStyle><a:lvl1pPr algn="l" defTabSz="914400" rtl="0" eaLnBrk="1" latinLnBrk="0" hangingPunct="1">'
                  '<a:lnSpc><a:spcPct val="95000"/></a:lnSpc><a:spcBef><a:spcPct val="0"/></a:spcBef><a:buNone/>'
                  f'<a:defRPr sz="{int(pt["titulo"] * 100)}" b="1" kern="1200"><a:solidFill><a:schemeClr val="tx2"/></a:solidFill>'
                  '<a:latin typeface="+mj-lt"/><a:ea typeface="+mj-ea"/><a:cs typeface="+mj-cs"/></a:defRPr></a:lvl1pPr></p:titleStyle>')
        niveis = [(228600, -228600, pt["corpo"], "•", 900), (457200, -228600, pt["corpo"] - 2, "–", 400),
                  (685800, -228600, pt["corpo-compacto"], "•", 400)] + [(685800 + 228600 * k, -228600, pt["corpo-compacto"], "–", 400) for k in range(1, 7)]
        corpo = "<p:bodyStyle>" + "".join(self._estilo_nivel(i + 1, *nv) for i, nv in enumerate(niveis)) + "</p:bodyStyle>"
        outro = ('<p:otherStyle><a:defPPr><a:defRPr lang="pt-BR"/></a:defPPr><a:lvl1pPr marL="0" algn="l" defTabSz="914400" rtl="0" '
                 'eaLnBrk="1" latinLnBrk="0" hangingPunct="1"><a:defRPr sz="1800" kern="1200"><a:solidFill><a:schemeClr val="tx1"/>'
                 '</a:solidFill><a:latin typeface="+mn-lt"/><a:ea typeface="+mn-ea"/><a:cs typeface="+mn-cs"/></a:defRPr></a:lvl1pPr></p:otherStyle>')
        ids = "".join(f'<p:sldLayoutId id="{2147483649 + i}" r:id="rId{i + 1}"/>' for i in range(len(self.layouts)))
        mapa = ('<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" '
                'accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>')
        return (XMLDECL + f'<p:sldMaster xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}" preserve="1">'
                f'<p:cSld name="EMPRESAX"><p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>{a.xml()}</p:cSld>'
                f"{mapa}<p:sldLayoutIdLst>{ids}</p:sldLayoutIdLst><p:txStyles>{titulo}{corpo}{outro}</p:txStyles></p:sldMaster>")

    def estilos_tabela_xml(self):
        k10, k80 = self.k10[1:], self.k80[1:]
        fino = f'<a:ln w="6350" cmpd="sng"><a:solidFill><a:srgbClr val="{k10}"/></a:solidFill></a:ln>'
        regua = '<a:ln w="19050" cmpd="sng"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill></a:ln>'
        nada = "<a:ln><a:noFill/></a:ln>"
        fonte = '<a:fontRef idx="minor"><a:prstClr val="black"/></a:fontRef>'
        return (XMLDECL + f'<a:tblStyleLst xmlns:a="{NS_A}" def="{self.tabela_guid}">'
                f'<a:tblStyle styleId="{self.tabela_guid}" styleName="Tabela EMPRESAX">'
                f'<a:wholeTbl><a:tcTxStyle>{fonte}<a:schemeClr val="tx1"/></a:tcTxStyle><a:tcStyle><a:tcBdr>'
                f"<a:left>{nada}</a:left><a:right>{nada}</a:right><a:top>{fino}</a:top><a:bottom>{fino}</a:bottom>"
                f"<a:insideH>{fino}</a:insideH><a:insideV>{nada}</a:insideV></a:tcBdr><a:fill><a:noFill/></a:fill></a:tcStyle></a:wholeTbl>"
                f'<a:lastRow><a:tcTxStyle b="on">{fonte}<a:schemeClr val="tx1"/></a:tcTxStyle><a:tcStyle><a:tcBdr>'
                f"<a:top>{regua}</a:top></a:tcBdr><a:fill><a:noFill/></a:fill></a:tcStyle></a:lastRow>"
                f'<a:firstRow><a:tcTxStyle b="on">{fonte}<a:srgbClr val="{k80}"/></a:tcTxStyle><a:tcStyle><a:tcBdr>'
                f"<a:bottom>{regua}</a:bottom></a:tcBdr><a:fill><a:noFill/></a:fill></a:tcStyle></a:firstRow>"
                "</a:tblStyle></a:tblStyleLst>")

    def pacote(self, modelo, miniatura=None):
        """Partes do .potx (modelo=True) ou de um .pptx sem slides (base do exemplo)."""
        g, tk = self.g, self.tk
        cx = 12192000 if abs(e(g.W) - 12192000) < 2000 else e(g.W)
        cy = e(g.H)
        n = len(self.layouts)
        partes = {}
        over = {"ppt/presentation.xml": CT["potx" if modelo else "pres"],
                "ppt/slideMasters/slideMaster1.xml": CT["master"], "ppt/theme/theme1.xml": CT["theme"],
                "ppt/presProps.xml": CT["presProps"], "ppt/viewProps.xml": CT["viewProps"],
                "ppt/tableStyles.xml": CT["tableStyles"], "docProps/core.xml": CT["core"], "docProps/app.xml": CT["app"]}
        for i, (nome, xml, logo) in enumerate(self.layouts, 1):
            over[f"ppt/slideLayouts/slideLayout{i}.xml"] = CT["layout"]
            partes[f"ppt/slideLayouts/slideLayout{i}.xml"] = xml
            itens = [("rId1", "slideMaster", "../slideMasters/slideMaster1.xml")]
            if logo:
                itens.append(("rId2", "image", "../media/image1.png"))   # assinatura colorida oficial
            partes[f"ppt/slideLayouts/_rels/slideLayout{i}.xml.rels"] = rels(itens)
        defaults = {"png": "image/png"}
        raiz = [("rId1", "officeDocument", "ppt/presentation.xml"),
                ("rId2", PKG_REL.replace("relationships", "relationships/metadata/core-properties"), "docProps/core.xml"),
                ("rId3", "extended-properties", "docProps/app.xml")]
        if miniatura:
            defaults["jpeg"] = "image/jpeg"
            partes["docProps/thumbnail.jpeg"] = miniatura
            raiz.append(("rId4", PKG_REL.replace("relationships", "relationships/metadata/thumbnail"), "docProps/thumbnail.jpeg"))
        partes["[Content_Types].xml"] = content_types(over, defaults)
        partes["_rels/.rels"] = rels(raiz)
        partes["ppt/presentation.xml"] = (
            XMLDECL + f'<p:presentation xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}" saveSubsetFonts="1">'
            '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
            f'<p:sldSz cx="{cx}" cy="{cy}"/><p:notesSz cx="6858000" cy="9144000"/>'
            '<p:defaultTextStyle><a:defPPr><a:defRPr lang="pt-BR"/></a:defPPr>'
            '<a:lvl1pPr marL="0" algn="l" defTabSz="914400" rtl="0" eaLnBrk="1" latinLnBrk="0" hangingPunct="1">'
            f'<a:defRPr sz="{int(self.pt["corpo"] * 100)}" kern="1200"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill>'
            '<a:latin typeface="+mn-lt"/><a:ea typeface="+mn-ea"/><a:cs typeface="+mn-cs"/></a:defRPr></a:lvl1pPr>'
            "</p:defaultTextStyle></p:presentation>")
        partes["ppt/_rels/presentation.xml.rels"] = rels([
            ("rId1", "slideMaster", "slideMasters/slideMaster1.xml"), ("rId2", "presProps", "presProps.xml"),
            ("rId3", "viewProps", "viewProps.xml"), ("rId4", "theme", "theme/theme1.xml"),
            ("rId5", "tableStyles", "tableStyles.xml")])
        partes["ppt/slideMasters/slideMaster1.xml"] = self.mestre_xml()
        partes["ppt/slideMasters/_rels/slideMaster1.xml.rels"] = rels(
            [(f"rId{i}", "slideLayout", f"../slideLayouts/slideLayout{i}.xml") for i in range(1, n + 1)]
            + [(f"rId{n + 1}", "theme", "../theme/theme1.xml"), ("rIdLogo", "image", "../media/image1.png")])
        partes["ppt/theme/theme1.xml"] = tema_xml(tk)
        partes["ppt/tableStyles.xml"] = self.estilos_tabela_xml()
        partes["ppt/presProps.xml"] = XMLDECL + f'<p:presentationPr xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"/>'
        guias = [("horz", g.M), ("horz", g.H - g.M), ("horz", g.BY), ("vert", g.M), ("vert", g.W - g.M)]
        guia_xml = "".join(f'<p:guide orient="{o}" pos="{int(round(v * 576))}"/>' if o == "horz" else f'<p:guide pos="{int(round(v * 576))}"/>'
                           for o, v in guias)
        partes["ppt/viewProps.xml"] = (
            XMLDECL + f'<p:viewPr xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:normalViewPr>'
            '<p:restoredLeft sz="15987" autoAdjust="0"/><p:restoredTop sz="94660"/></p:normalViewPr>'
            '<p:slideViewPr><p:cSldViewPr snapToGrid="0"><p:cViewPr varScale="1"><p:scale><a:sx n="100" d="100"/>'
            f'<a:sy n="100" d="100"/></p:scale><p:origin x="0" y="0"/></p:cViewPr><p:guideLst>{guia_xml}</p:guideLst>'
            '</p:cSldViewPr></p:slideViewPr><p:gridSpacing cx="76200" cy="76200"/></p:viewPr>')
        partes["ppt/media/image1.png"] = LOGO_COR.read_bytes()
        partes["docProps/core.xml"] = core_xml(tk, "EMPRESAX — modelo de apresentação",
                                               f"Modelo PowerPoint 16:9 do design system EMPRESAX v{tk.versao}, gerado de tokens.json.")
        partes["docProps/app.xml"] = app_xml("Microsoft Office PowerPoint", "<PresentationFormat>Widescreen</PresentationFormat>")
        return partes


# ------------------------------------------------------------------ exemplo (python-pptx)

def exemplo_pptx(sl, base_pptx):
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    from pptx.dml.color import RGBColor
    from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.util import Inches, Pt
    from lxml import etree

    tk, g = sl.tk, sl.g
    prs = Presentation(io.BytesIO(base_pptx))
    lay = {l.name: l for l in prs.slide_layouts}
    rgb = lambda caminho: RGBColor.from_string(tk.hx(caminho))  # noqa: E731

    def novo(nome, textos):
        s = prs.slides.add_slide(lay[nome])
        phs = {p.placeholder_format.idx: p for p in s.placeholders}
        for idx, conteudo in textos.items():
            tf = phs[idx].text_frame
            linhas = conteudo if isinstance(conteudo, list) else [conteudo]
            for i, linha in enumerate(linhas):
                texto, nivel = (linha if isinstance(linha, tuple) else (linha, 0))
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                p.text = texto
                p.level = nivel
        return s, phs

    TITULO = 0
    novo("Capa", {13: "Nome da área · exemplo", TITULO: "Título da apresentação em até duas linhas",
                  1: "Subtítulo: o que o público vai decidir ou aprender", 14: f"Nome de quem apresenta · {tk.data_br[3:]}"})
    novo("Título e conteúdo", {
        TITULO: "Uma mensagem por slide: o título já diz a conclusão",
        1: ["Título = frase com a conclusão, não o assunto", ("“Indicador A acima da meta”, e não “Indicador A”", 1),
            "Até três tópicos curtos; detalhe vai para o anexo ou a fala",
            "Texto com 14 pt ou mais; fonte e data dos dados no rodapé do slide",
            "Cor com função: azul para o principal, status sempre com texto ou forma"]})
    novo("Seção", {13: "Seção 01", TITULO: "Contexto", 1: "Uma frase sobre o que vem nesta parte (exemplo)"})
    novo("Duas colunas", {
        TITULO: "Exemplo: duas colunas para dois assuntos paralelos",
        1: ["O que já sabemos", ("Ponto 1 (exemplo)", 1), ("Ponto 2 (exemplo)", 1)],
        2: ["O que falta decidir", ("Questão 1 (exemplo)", 1), ("Questão 2 (exemplo)", 1)]})
    novo("Comparação", {
        TITULO: "Exemplo: compare as opções com os mesmos critérios, na mesma ordem",
        1: "Opção A", 2: ["Custo: exemplo", "Prazo: exemplo", "Risco: exemplo"],
        3: "Opção B", 4: ["Custo: exemplo", "Prazo: exemplo", "Risco: exemplo"]})

    status = [("● Dentro da meta", "em-dia"), ("□ Atenção", "ate-30"), ("▲ Fora da meta", "vencida"), ("○ Sem dado", "sem-data")]
    valores = [("72%", "meta 70% · exemplo"), ("18", "de 25 · exemplo"), ("4,2", "limite 3,0 · exemplo"), ("—", "sem medição · exemplo")]
    for n in (4, 3):
        textos = {TITULO: f"Exemplo: {n} indicadores; o status vem escrito, não só na cor",
                  40: "Dados fictícios, só para mostrar o formato. Fonte: sistema · dados até dd/mm/aaaa."}
        for i in range(n):
            base = 20 + i * 4
            textos.update({base: f"Indicador {'ABCD'[i]}", base + 1: valores[i][0], base + 2: valores[i][1], base + 3: status[i][0]})
        s, phs = novo(f"Indicadores ({n} cartões)", textos)
        cols = 12 // n
        for i in range(n):
            chave = status[i][1]
            for r in phs[20 + i * 4 + 3].text_frame.paragraphs[0].runs:
                r.font.color.rgb = rgb(f"empresax.claro.status-{chave}-texto")
            faixa = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(g.x(i * cols)), Inches(g.BY + 0.1), Inches(g.span(cols)), Pt(3))
            faixa.fill.solid()
            faixa.fill.fore_color.rgb = rgb(f"empresax.claro.status-{chave}")
            faixa.line.fill.background()
            faixa.shadow.inherit = False
            faixa.name = f"Faixa de status {i + 1}"

    s, phs = novo("Gráfico + conclusão", {
        TITULO: "Exemplo: a Série A fica acima das outras nos quatro trimestres",
        14: ["A Série A lidera em todos os trimestres.", "A Série C é a única que cai no T4.", "Próximo passo: exemplo."],
        15: "Dados fictícios (exemplo). Fonte: sistema · dados até dd/mm/aaaa."})
    dados = CategoryChartData()
    dados.categories = ["T1", "T2", "T3", "T4"]
    dados.add_series("Série A", (42, 45, 48, 53))
    dados.add_series("Série B", (30, 33, 31, 36))
    dados.add_series("Série C", (22, 24, 27, 21))
    gf = phs[13].insert_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, dados)
    ch = gf.chart
    ch.font.size = Pt(sl.pt["corpo-compacto"])
    ch.font.color.rgb = rgb("primitivo.cor.preto")
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.TOP
    ch.legend.include_in_layout = False
    va, ca = ch.value_axis, ch.category_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = rgb("primitivo.cor.cinza.k10")
    va.major_gridlines.format.line.width = Pt(0.75)
    va.format.line.fill.background()
    va.tick_labels.font.color.rgb = rgb("primitivo.cor.cinza.k80")
    ca.format.line.color.rgb = rgb("primitivo.cor.cinza.k60")
    ca.tick_labels.font.color.rgb = rgb("primitivo.cor.cinza.k80")
    plot = ch.plots[0]
    plot.gap_width = 80
    plot.overlap = -10
    gf.name = "Gráfico de exemplo"
    # texto alternativo do gráfico
    gf._element.nvGraphicFramePr.cNvPr.set("descr", "Colunas agrupadas, dados fictícios: Séries A, B e C de T1 a T4; A sempre a maior.")

    s, phs = novo("Tabela", {TITULO: "Exemplo: tabela com cabeçalho, números à direita e total",
                              14: "Dados fictícios (exemplo). Fonte: sistema · dados até dd/mm/aaaa."})
    linhas = [("Item", "Valor A", "Valor B", "Variação"), ("Item 1", "120", "110", "+9,1%"), ("Item 2", "95", "100", "−5,0%"),
              ("Item 3", "80", "70", "+14,3%"), ("Item 4", "45", "50", "−10,0%"), ("Total", "340", "330", "+3,0%")]
    gf = phs[13].insert_table(rows=len(linhas), cols=4)
    tb = gf.table
    tblPr = tb._tbl.tblPr
    tblPr.set("firstRow", "1")
    tblPr.set("lastRow", "1")
    tblPr.set("bandRow", "0")
    sid = tblPr.find("{%s}tableStyleId" % NS_A)
    if sid is None:
        sid = etree.SubElement(tblPr, "{%s}tableStyleId" % NS_A)
    sid.text = sl.tabela_guid
    larg = [4.333, 2.667, 2.667, 2.666]
    for j, w in enumerate(larg):
        tb.columns[j].width = Inches(w)
    for i, linha in enumerate(linhas):
        tb.rows[i].height = Inches(0.55)
        for j, txt in enumerate(linha):
            c = tb.cell(i, j)
            c.text = txt
            c.margin_left = c.margin_right = Inches(0.08)
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.RIGHT if j else PP_ALIGN.LEFT
            for r in p.runs:
                r.font.size = Pt(sl.pt["corpo-compacto"])
    gf.name = "Tabela de exemplo"

    s, _ = novo("Só título", {TITULO: "Exemplo: só título, para imagem, diagrama ou visual montado à mão"})
    caixa = s.shapes.add_textbox(Inches(g.M), Inches(g.BY), Inches(g.CW), Inches(g.BB - g.BY))
    caixa.fill.solid()
    caixa.fill.fore_color.rgb = rgb("primitivo.cor.cinza.k05")
    tf = caixa.text_frame
    tf.text = "Área livre para imagem ou diagrama (exemplo)"
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    tf.paragraphs[0].runs[0].font.color.rgb = rgb("primitivo.cor.cinza.k80")
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    s, _ = novo("Em branco", {})
    caixa = s.shapes.add_textbox(Inches(g.M), Inches(3.2), Inches(g.CW), Inches(0.8))
    caixa.text_frame.text = "Em branco: a assinatura e o rodapé continuam (exemplo)"
    caixa.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    caixa.text_frame.paragraphs[0].runs[0].font.color.rgb = rgb("primitivo.cor.cinza.k80")
    novo("Encerramento", {TITULO: "Obrigado", 1: "Nome · e-mail · canal do Teams (exemplo)"})

    buf = io.BytesIO()
    prs.save(buf)
    return buf.getvalue(), len(prs.slides)


# =============================================================================== Word

def tw(mm):
    return int(round(mm / 25.4 * 1440))


def hp(pt):
    return int(round(pt * 2))


class Documento:
    def __init__(self, tk):
        self.tk = tk
        self.est = "meio.word.estilo."
        self.k80 = tk.hx("primitivo.cor.cinza.k80")
        self.k10 = tk.hx("primitivo.cor.cinza.k10")
        self.k05 = tk.hx("primitivo.cor.cinza.k05")
        self.azul = tk.hx("primitivo.cor.azul-empresax")
        self.preto = tk.hx("primitivo.cor.preto")
        pg = "meio.word.pagina."
        self.mg = {k: tk.v(pg + "margem-" + k) for k in ("superior", "inferior", "esquerda", "direita")}
        self.util_tw = 11906 - tw(self.mg["esquerda"]) - tw(self.mg["direita"])
        self.logo_mm = 32.0                        # ≥ 30 mm (manual p. 10)
        assert self.logo_mm >= LOGO_MIN_MM

    def t(self, estilo, campo):
        return self.tk.v(self.est + estilo + "." + campo)

    def h(self, estilo, campo):
        return self.tk.v(self.est + estilo + "." + campo).upper().lstrip("#")

    # ------------------------------------------------------------------ estilos
    def estilos_xml(self):
        tk = self.tk

        def estilo(tipo, sid, nome, base=None, prox=None, ppr="", rp="", extra="", ui=None, custom=False, default=False,
                   qf=True, oculto=False):
            at = f'w:type="{tipo}" w:styleId="{sid}"' + (' w:default="1"' if default else "") + (' w:customStyle="1"' if custom else "")
            s = f'<w:style {at}><w:name w:val="{esc(nome)}"/>'
            if base:
                s += f'<w:basedOn w:val="{base}"/>'
            if prox:
                s += f'<w:next w:val="{prox}"/>'
            if ui is not None:
                s += f'<w:uiPriority w:val="{ui}"/>'
            if oculto:
                s += "<w:semiHidden/><w:unhideWhenUsed/>"
            if qf:
                s += "<w:qFormat/>"
            if ppr:
                s += f"<w:pPr>{ppr}</w:pPr>"
            if rp:
                s += f"<w:rPr>{rp}</w:rPr>"
            return s + extra + "</w:style>"

        def cor(hx):
            return f'<w:color w:val="{hx}"/>'

        def tam(pt):
            return f'<w:sz w:val="{hp(pt)}"/><w:szCs w:val="{hp(pt)}"/>'

        def esp(antes=None, depois=None, linha=None):
            at = ""
            if antes is not None:
                at += f' w:before="{int(antes * 20)}"'
            if depois is not None:
                at += f' w:after="{int(depois * 20)}"'
            if linha is not None:
                at += f' w:line="{int(round(240 * linha))}" w:lineRule="auto"'
            return f"<w:spacing{at}/>"

        n_fonte = self.t("normal", "fonte")
        n_tam = self.t("normal", "tamanho")
        n_lin = self.t("normal", "entrelinha")
        n_dep = self.t("normal", "espaco-depois")
        defaults = (
            '<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:asciiTheme="minorHAnsi" w:eastAsiaTheme="minorHAnsi" '
            'w:hAnsiTheme="minorHAnsi" w:cstheme="minorBidi"/>' + cor(self.h("normal", "cor")) + tam(n_tam) +
            '<w:lang w:val="pt-BR" w:eastAsia="en-US" w:bidi="ar-SA"/></w:rPr></w:rPrDefault>'
            f'<w:pPrDefault><w:pPr>{esp(0, n_dep, n_lin)}</w:pPr></w:pPrDefault></w:docDefaults>')
        assert n_fonte == tk.v("meio.pptx.fonte.minor"), "fonte do Normal ≠ fonte do tema"
        b = "<w:b/><w:bCs/>"
        out = [defaults]
        out.append(estilo("paragraph", "Normal", "Normal", default=True, ui=0))
        out.append(estilo("character", "DefaultParagraphFont", "Default Paragraph Font", default=True, ui=1, oculto=True, qf=False))
        out.append(estilo("table", "TableNormal", "Normal Table", default=True, ui=99, oculto=True, qf=False,
                          extra='<w:tblPr><w:tblInd w:w="0" w:type="dxa"/><w:tblCellMar><w:top w:w="0" w:type="dxa"/>'
                                '<w:left w:w="108" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/>'
                                '</w:tblCellMar></w:tblPr>'))
        out.append(estilo("numbering", "NoList", "No List", default=True, ui=99, oculto=True, qf=False))
        # Título / Subtítulo
        out.append(estilo("paragraph", "Title", "Title", "Normal", "Normal", ui=10,
                          ppr=esp(0, 6, self.t("titulo", "entrelinha")) + '<w:contextualSpacing/>',
                          rp=b + cor(self.h("titulo", "cor")) + '<w:kern w:val="28"/>' + tam(self.t("titulo", "tamanho"))))
        out.append(estilo("paragraph", "Subtitle", "Subtitle", "Normal", "Normal", ui=11,
                          ppr=esp(0, 12), rp=cor(self.h("subtitulo", "cor")) + tam(self.t("subtitulo", "tamanho"))))
        # Títulos 1–3
        for nivel, chave in ((1, "titulo-1"), (2, "titulo-2"), (3, "titulo-3")):
            borda = ""
            if nivel == 1:
                borda = (f'<w:pBdr><w:bottom w:val="single" w:sz="16" w:space="4" w:color="{self.h("titulo-1", "cor-filete")}"/></w:pBdr>')
            ppr = ("<w:keepNext/><w:keepLines/>" + borda +
                   esp(self.t(chave, "espaco-antes"), self.t(chave, "espaco-depois"), 1.15) + f'<w:outlineLvl w:val="{nivel - 1}"/>')
            out.append(estilo("paragraph", f"Heading{nivel}", f"heading {nivel}", "Normal", "Normal", ui=9,
                              ppr=ppr, rp=b + cor(self.h(chave, "cor")) + tam(self.t(chave, "tamanho"))))
        # Legenda, nota, aviso, citação
        out.append(estilo("paragraph", "Caption", "caption", "Normal", "Normal", ui=35,
                          ppr=esp(6, 4, 1.2), rp='<w:i w:val="0"/>' + cor(self.h("legenda", "cor")) + tam(self.t("legenda", "tamanho"))))
        nota = self.tk.raiz["meio"]["word"]["estilo"]["nota"]["$extensions"]["word"]
        out.append(estilo("paragraph", nota["id"], nota["nome"], "Normal", "Normal", custom=True, ui=36,
                          ppr=esp(2, 4, 1.25), rp=cor(self.h("nota", "cor")) + tam(self.t("nota", "tamanho"))))
        aviso = self.tk.raiz["meio"]["word"]["estilo"]["aviso"]["$extensions"]["word"]
        ppr_aviso = (f'<w:pBdr><w:left w:val="single" w:sz="24" w:space="8" w:color="{self.h("aviso", "cor-borda")}"/></w:pBdr>'
                     f'<w:shd w:val="clear" w:color="auto" w:fill="{self.h("aviso", "fundo")}"/>' + esp(6, 6) +
                     '<w:ind w:left="227" w:right="113"/>')
        out.append(estilo("paragraph", aviso["id"], aviso["nome"], "Normal", "Normal", custom=True, ui=37, ppr=ppr_aviso))
        out.append(estilo("paragraph", "Quote", "Quote", aviso["id"], "Normal", ui=29, rp=cor(self.k80)))
        # Lista
        out.append(estilo("paragraph", "ListBullet", "List Bullet", "Normal", None, ui=99,
                          ppr='<w:numPr><w:numId w:val="1"/></w:numPr>' + esp(0, 3) + "<w:contextualSpacing/>"))
        # Rótulo (caractere) e hiperlink
        rot = self.tk.raiz["meio"]["word"]["estilo"]["rotulo"]["$extensions"]["word"]
        em = float(tk.v("tipografia.rotulo.espacamento").replace("em", ""))
        spc = int(round(em * self.t("rotulo", "tamanho") * 20))
        out.append(estilo("character", rot["id"], rot["nome"], None, None, custom=True, ui=38,
                          rp=b + "<w:caps/>" + cor(self.h("rotulo", "cor")) + f'<w:spacing w:val="{spc}"/>' + tam(self.t("rotulo", "tamanho"))))
        out.append(estilo("character", "Hyperlink", "Hyperlink", None, None, ui=99, oculto=True, qf=False,
                          rp=cor(self.h("hiperlink", "cor")) + '<w:u w:val="single"/>'))
        # Cabeçalho e rodapé
        tab = f'<w:tabs><w:tab w:val="center" w:pos="{self.util_tw // 2}"/><w:tab w:val="right" w:pos="{self.util_tw}"/></w:tabs>'
        out.append(estilo("paragraph", "Header", "header", "Normal", None, ui=99, oculto=True, qf=False,
                          ppr=tab + esp(0, 0, 1.0)))
        out.append(estilo("paragraph", "Footer", "footer", "Normal", None, ui=99, oculto=True, qf=False,
                          ppr=tab + esp(0, 0, 1.0), rp=cor(self.k80) + tam(self.t("nota", "tamanho"))))
        # Tabela EMPRESAX
        tab_ext = self.tk.raiz["meio"]["word"]["estilo"]["tabela"]["$extensions"]["word"]
        linha, regua = self.h("tabela", "linha"), self.h("tabela", "regua")
        cab_cor, cab_tam = self.h("tabela", "cabecalho-cor"), self.t("tabela", "cabecalho-tamanho")
        tbl = (f'<w:pPr>{esp(2, 2, 1.15)}</w:pPr><w:tblPr><w:tblStyleRowBandSize w:val="1"/><w:tblStyleColBandSize w:val="1"/>'
               f'<w:tblBorders><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="single" w:sz="4" w:space="0" w:color="{linha}"/>'
               f'<w:right w:val="nil"/><w:insideH w:val="single" w:sz="4" w:space="0" w:color="{linha}"/><w:insideV w:val="nil"/></w:tblBorders>'
               '<w:tblCellMar><w:top w:w="57" w:type="dxa"/><w:left w:w="85" w:type="dxa"/><w:bottom w:w="57" w:type="dxa"/>'
               '<w:right w:w="85" w:type="dxa"/></w:tblCellMar></w:tblPr>'
               f'<w:tblStylePr w:type="firstRow"><w:pPr><w:keepNext/></w:pPr><w:rPr>{b}{cor(cab_cor)}{tam(cab_tam)}</w:rPr><w:tblPr/><w:trPr><w:tblHeader/></w:trPr>'
               f'<w:tcPr><w:tcBorders><w:bottom w:val="single" w:sz="12" w:space="0" w:color="{regua}"/></w:tcBorders><w:vAlign w:val="bottom"/></w:tcPr></w:tblStylePr>'
               f'<w:tblStylePr w:type="lastRow"><w:rPr>{b}</w:rPr><w:tblPr/>'
               f'<w:tcPr><w:tcBorders><w:top w:val="single" w:sz="12" w:space="0" w:color="{regua}"/></w:tcBorders></w:tcPr></w:tblStylePr>')
        s = (f'<w:style w:type="table" w:customStyle="1" w:styleId="{tab_ext["id"]}"><w:name w:val="{esc(tab_ext["nome"])}"/>'
             '<w:basedOn w:val="TableNormal"/><w:uiPriority w:val="39"/><w:qFormat/>' + tbl + "</w:style>")
        out.append(s)
        return (XMLDECL + f'<w:styles xmlns:w="{NS_W}" xmlns:r="{NS_R}">' + "".join(out) + "</w:styles>")

    def numeracao_xml(self):
        return (XMLDECL + f'<w:numbering xmlns:w="{NS_W}"><w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="singleLevel"/>'
                '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:pStyle w:val="ListBullet"/><w:lvlText w:val="•"/>'
                '<w:lvlJc w:val="left"/><w:pPr><w:ind w:left="284" w:hanging="284"/></w:pPr>'
                f'<w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:hint="default"/><w:color w:val="{self.azul}"/></w:rPr></w:lvl>'
                '</w:abstractNum><w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>')

    def config_xml(self):
        tab_id = self.tk.raiz["meio"]["word"]["estilo"]["tabela"]["$extensions"]["word"]["id"]
        mapa = ('<w:clrSchemeMapping w:bg1="light1" w:t1="dark1" w:bg2="light2" w:t2="dark2" w:accent1="accent1" '
                'w:accent2="accent2" w:accent3="accent3" w:accent4="accent4" w:accent5="accent5" w:accent6="accent6" '
                'w:hyperlink="hyperlink" w:followedHyperlink="followedHyperlink"/>')
        return (XMLDECL + f'<w:settings xmlns:w="{NS_W}" xmlns:r="{NS_R}"><w:zoom w:percent="100"/>'
                f'<w:defaultTabStop w:val="709"/><w:defaultTableStyle w:val="{tab_id}"/><w:characterSpacingControl w:val="doNotCompress"/>'
                '<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat>'
                f'<w:themeFontLang w:val="pt-BR"/>{mapa}<w:decimalSymbol w:val=","/><w:listSeparator w:val=";"/></w:settings>')

    def fontes_xml(self):
        return (XMLDECL + f'<w:fonts xmlns:w="{NS_W}"><w:font w:name="Arial"><w:panose1 w:val="020B0604020202020204"/>'
                '<w:charset w:val="00"/><w:family w:val="swiss"/><w:pitch w:val="variable"/></w:font></w:fonts>')

    # ------------------------------------------------------------------ cabeçalho e rodapé
    def cabecalho_logo_xml(self):
        w = int(round(self.logo_mm / 25.4 * EMU))
        h = int(round(w / proporcao_png(LOGO_COR)))
        respiro = tw(self.logo_mm * LOGO_X)
        return (XMLDECL + f'<w:hdr xmlns:w="{NS_W}" xmlns:r="{NS_R}" xmlns:wp="{NS_WP}" xmlns:a="{NS_A}" xmlns:pic="{NS_PIC}">'
                f'<w:p><w:pPr><w:pStyle w:val="Header"/><w:spacing w:after="{respiro}"/></w:pPr><w:r><w:drawing>'
                f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{w}" cy="{h}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
                f'<wp:docPr id="1" name="Assinatura EMPRESAX" descr="{ALT_ASSINATURA}"/>'
                '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
                '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic>'
                '<pic:nvPicPr><pic:cNvPr id="0" name="empresax-assinatura-cor.png"/><pic:cNvPicPr/></pic:nvPicPr>'
                '<pic:blipFill><a:blip r:embed="rId1"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
                f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{w}" cy="{h}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
                '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p></w:hdr>')

    def cabecalho_vazio_xml(self):
        return XMLDECL + f'<w:hdr xmlns:w="{NS_W}" xmlns:r="{NS_R}"><w:p><w:pPr><w:pStyle w:val="Header"/></w:pPr></w:p></w:hdr>'

    def rodape_xml(self):
        def campo(instr, valor):
            return f'<w:fldSimple w:instr=" {instr} "><w:r><w:t>{valor}</w:t></w:r></w:fldSimple>'
        return (XMLDECL + f'<w:ftr xmlns:w="{NS_W}" xmlns:r="{NS_R}"><w:p><w:pPr><w:pStyle w:val="Footer"/></w:pPr>'
                '<w:r><w:t>Uso interno</w:t></w:r><w:r><w:tab/></w:r><w:r><w:tab/></w:r>'
                f'<w:r><w:t xml:space="preserve">Página </w:t></w:r>{campo("PAGE", "1")}'
                f'<w:r><w:t xml:space="preserve"> de </w:t></w:r>{campo("NUMPAGES", "1")}</w:p></w:ftr>')

    # ------------------------------------------------------------------ corpo
    @staticmethod
    def p(conteudo, estilo=None, jc=None):
        ppr = ""
        if estilo or jc:
            ppr = "<w:pPr>" + (f'<w:pStyle w:val="{estilo}"/>' if estilo else "") + (f'<w:jc w:val="{jc}"/>' if jc else "") + "</w:pPr>"
        if not conteudo.startswith("<w:"):          # texto puro vira um run; XML de runs passa direto
            conteudo = Documento.r(conteudo)
        return f"<w:p>{ppr}{conteudo}</w:p>"

    @staticmethod
    def r(texto, estilo=None, b=False):
        rp = ""
        if estilo or b:
            rp = "<w:rPr>" + (f'<w:rStyle w:val="{estilo}"/>' if estilo else "") + ("<w:b/>" if b else "") + "</w:rPr>"
        return f'<w:r>{rp}<w:t xml:space="preserve">{esc(texto)}</w:t></w:r>'

    def tabela(self, linhas, larguras_pct):
        tab_id = self.tk.raiz["meio"]["word"]["estilo"]["tabela"]["$extensions"]["word"]["id"]
        cols = [int(self.util_tw * p) for p in larguras_pct]
        grade = "".join(f'<w:gridCol w:w="{c}"/>' for c in cols)
        corpo = ""
        for i, linha in enumerate(linhas):
            tr = "<w:tr>" + ("<w:trPr><w:tblHeader/></w:trPr>" if i == 0 else "")
            for j, txt in enumerate(linha):
                tr += (f'<w:tc><w:tcPr><w:tcW w:w="{cols[j]}" w:type="dxa"/></w:tcPr>'
                       + self.p(txt, jc="right" if j else None) + "</w:tc>")
            corpo += tr + "</w:tr>"
        return (f'<w:tbl><w:tblPr><w:tblStyle w:val="{tab_id}"/><w:tblW w:w="5000" w:type="pct"/>'
                '<w:tblLook w:val="0660" w:firstRow="1" w:lastRow="1" w:firstColumn="0" w:lastColumn="0" w:noHBand="1" w:noVBand="1"/>'
                f"</w:tblPr><w:tblGrid>{grade}</w:tblGrid>{corpo}</w:tbl>")

    def corpo_modelo(self):
        p = self.p
        return "".join([
            p("Título do documento", "Title"),
            p("Subtítulo: finalidade do documento", "Subtitle"),
            p(f"Área responsável · dd/mm/aaaa · versão", "EmpresaXNota"),
            p("Primeira seção", "Heading1"),
            p("Comece a escrever aqui. Os estilos deste modelo estão na galeria Estilos (Página Inicial)."),
        ])

    def corpo_exemplo(self):
        p, r = self.p, self.r
        rot = self.tk.raiz["meio"]["word"]["estilo"]["rotulo"]["$extensions"]["word"]["id"]
        return "".join([
            p(r("Exemplo", rot)),
            p("Título do documento (estilo Título)", "Title"),
            p("Subtítulo: o que o leitor vai decidir ou aprender (estilo Subtítulo)", "Subtitle"),
            p(f"Área responsável · {self.tk.data_br} · versão de exemplo (estilo Nota EMPRESAX)", "EmpresaXNota"),
            p("Contexto (Título 1)", "Heading1"),
            p("Texto corrido no estilo Normal: Arial 10 pt, entrelinha 1,45, alinhado à esquerda e sem justificar. "
              "Frases curtas e afirmativas, números com unidade e data de referência. Este documento é só um exemplo "
              "de formatação; o conteúdo é genérico."),
            p(r("Dúvidas sobre a marca: ") + '<w:hyperlink r:id="rIdLink" w:history="1">' + r("Comunicação EMPRESAX", "Hyperlink")
              + "</w:hyperlink>" + r(" (estilo Hiperlink).")),
            p("Lista (Título 2)", "Heading2"),
            p("Um item por linha, sem ponto final quando for curto", "ListBullet"),
            p("Marcador no azul EMPRESAX, recuo de 5 mm", "ListBullet"),
            p("Até cinco itens; mais que isso, vira tabela", "ListBullet"),
            p("Tabela (Título 2)", "Heading2"),
            p("Tabela 1 — Exemplo com o estilo Tabela EMPRESAX (dados fictícios)", "Caption"),
            self.tabela([("Item", "Valor A", "Valor B", "Variação"), ("Item 1", "120", "110", "+9,1%"),
                         ("Item 2", "95", "100", "−5,0%"), ("Item 3", "80", "70", "+14,3%"), ("Total", "295", "280", "+5,4%")],
                        [0.4, 0.2, 0.2, 0.2]),
            p("Fonte: exemplo · dados fictícios, só para mostrar o formato.", "EmpresaXNota"),
            p("Avisos e citações (Título 3)", "Heading3"),
            p("Aviso EMPRESAX: use para uma informação que o leitor não pode perder, como a data de corte dos dados ou uma "
              "pendência. Um por página, no máximo.", "EmpresaXAviso"),
            p("Citação: trecho de outro documento, com a fonte na linha seguinte.", "Quote"),
            p("Status sempre com texto ou forma: ▲ vencida · □ até 30 dias · ● em dia · ○ sem data.", None),
        ])

    def pacote(self, modelo, miniatura=None):
        tk = self.tk
        sect = (f'<w:sectPr><w:headerReference w:type="default" r:id="rIdH2"/><w:headerReference w:type="first" r:id="rIdH1"/>'
                '<w:footerReference w:type="default" r:id="rIdF1"/><w:footerReference w:type="first" r:id="rIdF2"/>'
                f'<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="{tw(self.mg["superior"])}" w:right="{tw(self.mg["direita"])}" '
                f'w:bottom="{tw(self.mg["inferior"])}" w:left="{tw(self.mg["esquerda"])}" w:header="454" w:footer="454" w:gutter="0"/>'
                '<w:cols w:space="227"/><w:titlePg/><w:docGrid w:linePitch="360"/></w:sectPr>')
        corpo = self.corpo_modelo() if modelo else self.corpo_exemplo()
        doc = (XMLDECL + f'<w:document xmlns:w="{NS_W}" xmlns:r="{NS_R}" xmlns:wp="{NS_WP}" xmlns:a="{NS_A}" xmlns:pic="{NS_PIC}">'
               f"<w:body>{corpo}{sect}</w:body></w:document>")
        drels = [("rId1", "styles", "styles.xml"), ("rId2", "settings", "settings.xml"), ("rId3", "fontTable", "fontTable.xml"),
                 ("rId4", "theme", "theme/theme1.xml"), ("rId5", "numbering", "numbering.xml"),
                 ("rIdH1", "header", "header1.xml"), ("rIdH2", "header", "header2.xml"),
                 ("rIdF1", "footer", "footer1.xml"), ("rIdF2", "footer", "footer2.xml")]
        if not modelo:
            drels.append(("rIdLink", "hyperlink", "mailto:usuario@exemplo.com", True))
        over = {"word/document.xml": CT["dotx" if modelo else "doc"], "word/styles.xml": CT["styles"],
                "word/settings.xml": CT["settings"], "word/fontTable.xml": CT["fontTable"], "word/theme/theme1.xml": CT["theme"],
                "word/numbering.xml": CT["numbering"], "word/header1.xml": CT["header"], "word/header2.xml": CT["header"],
                "word/footer1.xml": CT["footer"], "word/footer2.xml": CT["footer"],
                "docProps/core.xml": CT["core"], "docProps/app.xml": CT["app"]}
        defaults = {"png": "image/png"}
        raiz = [("rId1", "officeDocument", "word/document.xml"),
                ("rId2", PKG_REL.replace("relationships", "relationships/metadata/core-properties"), "docProps/core.xml"),
                ("rId3", "extended-properties", "docProps/app.xml")]
        partes = {}
        if miniatura:
            defaults["jpeg"] = "image/jpeg"
            partes["docProps/thumbnail.jpeg"] = miniatura
            raiz.append(("rId4", PKG_REL.replace("relationships", "relationships/metadata/thumbnail"), "docProps/thumbnail.jpeg"))
        partes.update({
            "[Content_Types].xml": content_types(over, defaults),
            "_rels/.rels": rels(raiz),
            "word/document.xml": doc,
            "word/_rels/document.xml.rels": rels(drels),
            "word/styles.xml": self.estilos_xml(),
            "word/settings.xml": self.config_xml(),
            "word/fontTable.xml": self.fontes_xml(),
            "word/numbering.xml": self.numeracao_xml(),
            "word/theme/theme1.xml": tema_xml(tk),
            "word/header1.xml": self.cabecalho_logo_xml(),
            "word/_rels/header1.xml.rels": rels([("rId1", "image", "media/image1.png")]),
            "word/header2.xml": self.cabecalho_vazio_xml(),
            "word/footer1.xml": self.rodape_xml(),
            "word/footer2.xml": self.rodape_xml(),
            "word/media/image1.png": LOGO_COR.read_bytes(),
            "docProps/core.xml": core_xml(tk, "EMPRESAX — modelo de documento A4" if modelo else "EMPRESAX — exemplo de documento",
                                          f"Documento Word A4 do design system EMPRESAX v{tk.versao}, gerado de tokens.json."),
            "docProps/app.xml": app_xml("Microsoft Office Word"),
        })
        return partes


# =============================================================================== Power BI

def tema_powerbi(tk, versao):
    cor = lambda c: tk.v(c).upper()  # noqa: E731
    pb = "meio.powerbi."
    fonte = tk.v(pb + "fonte")
    fg = cor(pb + "cor.foreground")                       # #163247 (decisão 1: azul-escuro só no dashboard)
    sec = cor("meio.dashboard.cor.texto-secundario")     # #566978
    borda = cor("meio.dashboard.cor.borda")              # #E3EBF0
    pagina = cor("meio.dashboard.cor.pagina")            # #F3F7F9 (decisão 2)
    branco = cor(pb + "cor.background")                  # cartões brancos
    raio = int(str(tk.v("raio.lg")).replace("px", ""))   # 6 (decisão 15)
    tc = {k: tk.v(pb + "textClasses." + k) for k in ("label", "header", "title", "callout")}
    solido = lambda c: {"solid": {"color": c}}  # noqa: E731
    tema = {
        "name": f"EMPRESAX v{versao}",
        "dataColors": [cor(f"{pb}dataColors.{i}") for i in range(1, 7)],
        **{k: cor(pb + "cor." + k) for k in ("background", "foreground", "tableAccent", "good", "neutral", "bad", "maximum", "center", "minimum", "null")},
        "hyperlink": cor("meio.pptx.cor.hlink"),
        "visitedHyperlink": cor("meio.pptx.cor.folHlink"),
        "textClasses": {
            "label": {"fontFace": fonte, "fontSize": tc["label"], "color": sec},
            "header": {"fontFace": fonte, "fontSize": tc["header"], "color": fg},
            "title": {"fontFace": fonte, "fontSize": tc["title"], "color": fg},
            "callout": {"fontFace": fonte, "fontSize": tc["callout"], "color": fg},
        },
        "visualStyles": {
            "*": {"*": {
                "title": [{"show": True, "fontFamily": fonte, "fontSize": tc["title"], "fontColor": solido(fg), "bold": True}],
                "background": [{"show": True, "color": solido(branco), "transparency": 0}],
                "border": [{"show": True, "color": solido(borda), "radius": raio}],
                "dropShadow": [{"show": False}],
            }},
            "page": {"*": {
                "background": [{"color": solido(pagina), "transparency": 0}],
                "outspace": [{"color": solido(pagina), "transparency": 0}],
            }},
            "cardVisual": {"*": {
                "value": [{"fontFamily": fonte, "fontSize": tc["callout"], "bold": True, "fontColor": solido(fg)}],
                "label": [{"fontFamily": fonte, "fontSize": tc["label"], "fontColor": solido(sec)}],
            }},
            "card": {"*": {
                "labels": [{"fontFamily": fonte, "fontSize": tc["callout"], "color": solido(fg)}],
                "categoryLabels": [{"fontFamily": fonte, "fontSize": tc["label"], "color": solido(sec)}],
            }},
            "slicer": {"*": {
                "header": [{"fontFamily": fonte, "textSize": tc["header"], "fontColor": solido(fg), "bold": True}],
                "items": [{"fontFamily": fonte, "textSize": tc["header"], "fontColor": solido(fg)}],
            }},
        },
    }
    return tema


def validar_tema_powerbi(tema, schema_path):
    import jsonschema
    schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
    v = jsonschema.Draft7Validator(schema)
    erros = sorted(v.iter_errors(tema), key=lambda x: list(x.path))
    return [f"{'/'.join(str(p) for p in er.path)}: {er.message[:200]}" for er in erros]


# =============================================================================== validação

def validar_xml_pacote(dados):
    from lxml import etree
    n = 0
    with zipfile.ZipFile(io.BytesIO(dados)) as z:
        assert z.testzip() is None
        for nome in z.namelist():
            if nome.endswith((".xml", ".rels")):
                etree.fromstring(z.read(nome))
                n += 1
        ct = z.read("[Content_Types].xml").decode("utf-8")
    return n, ct


def conferir_pptx(dados, rotulo):
    from pptx import Presentation
    prs = Presentation(io.BytesIO(dados))
    nomes = [l.name for l in prs.slide_layouts]
    return {"arquivo": rotulo, "slides": len(prs.slides), "layouts": nomes,
            "tamanho_pol": (round(prs.slide_width / EMU, 3), round(prs.slide_height / EMU, 3))}


def conferir_docx(dados, rotulo):
    import docx
    d = docx.Document(io.BytesIO(dados))
    nomes = {s.name for s in d.styles}
    sec = d.sections[0]
    return {"arquivo": rotulo, "paragrafos": len(d.paragraphs), "tabelas": len(d.tables),
            "estilos_empresax": sorted(n for n in nomes if "EMPRESAX" in n),
            "estilos_base": [n for n in ("Normal", "Title", "Subtitle", "Heading 1", "Heading 2", "Heading 3", "Caption", "Quote", "List Bullet") if n in nomes],
            "pagina_mm": (round(sec.page_width.mm, 1), round(sec.page_height.mm, 1)),
            "margens_mm": tuple(round(x.mm, 1) for x in (sec.top_margin, sec.right_margin, sec.bottom_margin, sec.left_margin)),
            "primeira_pagina_diferente": sec.different_first_page_header_footer}


# =============================================================================== Office real (COM)

PS_OFFICE = r"""
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$a = ConvertFrom-Json @'
__ARGS__
'@
$res = [ordered]@{}
$ppAntes = @(Get-Process POWERPNT -ErrorAction SilentlyContinue).Count -gt 0
$pp = $null
try {
  $pp = New-Object -ComObject PowerPoint.Application
  $t = $pp.Presentations.Open($a.potx, -1, 0, 0)
  $res.potx_layouts = @($t.SlideMaster.CustomLayouts | ForEach-Object { $_.Name })
  $res.potx_tamanho_pt = @($t.PageSetup.SlideWidth, $t.PageSetup.SlideHeight)
  $res.potx_fonte_titulo = $t.SlideMaster.Theme.ThemeFontScheme.MajorFont.Item(1).Name
  $t.Close()
  $p = $pp.Presentations.Open($a.pptx, -1, 0, 0)
  $res.pptx_slides = $p.Slides.Count
  # PDF, não Slide.Export: o Export em PNG ignora estilos de tabela personalizados (a tela e o PDF aplicam)
  $p.SaveAs($a.pdf_pptx, 32)
  $p.Close()
  $n = $pp.Presentations.Add(0)
  $n.ApplyTheme($a.thmx)
  $res.thmx_cores = @(1..12 | ForEach-Object { $n.SlideMaster.Theme.ThemeColorScheme.Colors($_).RGB })
  $res.thmx_fonte = $n.SlideMaster.Theme.ThemeFontScheme.MinorFont.Item(1).Name
  $n.SlideMaster.Theme.ThemeColorScheme.Load($a.cores)
  $res.xml_cores = @(1..12 | ForEach-Object { $n.SlideMaster.Theme.ThemeColorScheme.Colors($_).RGB })
  $n.Close()
} catch { $res.erro_powerpoint = $_.Exception.Message }
finally { if ($pp) { if (-not $ppAntes) { try { $pp.Quit() } catch {} }; [void][Runtime.InteropServices.Marshal]::ReleaseComObject($pp) } }

$wdAntes = @(Get-Process WINWORD -ErrorAction SilentlyContinue).Count -gt 0
$wd = $null
try {
  $wd = New-Object -ComObject Word.Application
  $wd.Visible = $false
  $wd.DisplayAlerts = 0
  $d = $wd.Documents.Add($a.dotx)
  $est = [ordered]@{}
  foreach ($k in @(-1, -63, -75, -2, -3, -4, -35, -181, -86)) { $s = $d.Styles.Item($k); $est["$k"] = @($s.NameLocal, $s.Font.Name, $s.Font.Size, $s.Font.Bold, $s.Font.Color) }
  foreach ($nome in @('Tabela EMPRESAX', 'Aviso EMPRESAX', 'Rótulo EMPRESAX', 'Nota EMPRESAX (fonte e data de corte)')) { try { $est[$nome] = $d.Styles.Item($nome).NameLocal } catch { $est[$nome] = 'FALTA' } }
  $res.dotx_estilos = $est
  $res.dotx_pagina_pt = @($d.PageSetup.PageWidth, $d.PageSetup.PageHeight, $d.PageSetup.TopMargin, $d.PageSetup.LeftMargin)
  $d.Close(0)
  $e = $wd.Documents.Open($a.docx, $false, $true)
  $res.docx_paginas = $e.ComputeStatistics(2)
  $e.ExportAsFixedFormat($a.pdf_docx, 17)
  $e.Close(0)
} catch { $res.erro_word = $_.Exception.Message }
finally { if ($wd) { if (-not $wdAntes) { try { $wd.Quit() } catch {} }; [void][Runtime.InteropServices.Marshal]::ReleaseComObject($wd) } }
$res | ConvertTo-Json -Depth 5 -Compress
"""


def office_com(arqs, pdf_pptx, pdf_docx):
    import base64
    args = json.dumps({"potx": str(arqs["potx"]), "pptx": str(arqs["pptx"]), "thmx": str(arqs["thmx"]),
                       "cores": str(arqs["cores"]), "dotx": str(arqs["dotx"]), "docx": str(arqs["docx"]),
                       "pdf_pptx": str(pdf_pptx), "pdf_docx": str(pdf_docx)}, ensure_ascii=False)
    script = PS_OFFICE.replace("__ARGS__", args)
    cod = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand", cod],
                       capture_output=True, timeout=600)
    texto = r.stdout.decode("utf-8", "replace").strip().splitlines()
    try:
        return json.loads(texto[-1])
    except (IndexError, json.JSONDecodeError):
        return {"erro": (r.stdout + r.stderr).decode("utf-8", "replace")[-1500:]}


def bgr_hex(v):
    v = int(v)
    return "%02X%02X%02X" % (v & 255, (v >> 8) & 255, (v >> 16) & 255)


def gerar_miniaturas(pdf_pptx, pdf_docx, destino):
    """Rasteriza (PyMuPDF) os PDF exportados pelo PowerPoint e pelo Word: slides 640 × 360, páginas 1–2."""
    import pymupdf
    destino.mkdir(exist_ok=True)
    feitas = []
    if Path(pdf_pptx).exists() and Path(pdf_docx).exists():
        for velho in destino.glob("*.png"):
            velho.unlink()
    if Path(pdf_pptx).exists():
        with pymupdf.open(pdf_pptx) as pdf:
            for i, pg in enumerate(pdf, 1):
                pix = pg.get_pixmap(matrix=pymupdf.Matrix(640 / pg.rect.width, 640 / pg.rect.width))
                alvo = destino / f"slide-{i:02d}.png"
                pix.save(str(alvo))
                feitas.append(alvo)
    if Path(pdf_docx).exists():
        with pymupdf.open(pdf_docx) as pdf:
            for i in range(min(2, pdf.page_count)):
                pix = pdf[i].get_pixmap(matrix=pymupdf.Matrix(1.2, 1.2))
                alvo = destino / f"documento-p{i + 1}.png"
                pix.save(str(alvo))
                feitas.append(alvo)
    return feitas


def jpeg_miniatura(png, largura=256):
    from PIL import Image
    if not png.exists():
        return None
    with Image.open(png) as im:
        im = im.convert("RGB")
        im = im.resize((largura, round(im.size[1] * largura / im.size[0])), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=85)
        return buf.getvalue()


# =============================================================================== LEIA-ME e zips

def leia_me(tk, versao):
    return f"""KIT DO DESIGN SYSTEM EMPRESAX — v{versao} ({tk.data_br})
Gerado de tokens.json por design-system-empresax/kit/gerar_kit.py. Não edite os arquivos à mão:
mude tokens.json e rode o gerador. Regras completas: Design-System-EMPRESAX-v{versao}.pdf (seção 12).
Status: as 16 decisões de 23/10/2026 estão aplicadas (seção 11 do PDF). Falta a aprovação da
Comunicação EMPRESAX (perguntas na seção 15); até lá, não é a versão 1.0.
Azul EMPRESAX #0057A5. Texto preto/K80 no Office; Arial é a substituta declarada da Helvetica.

QUEM FAZ SLIDES (PowerPoint)
  EMPRESAX-apresentacao.potx ........ duplo clique abre uma apresentação nova (o modelo não muda).
                                    Para vê-lo em Arquivo > Novo > Pessoal: copie para a pasta de
                                    "Local padrão dos modelos pessoais" (Arquivo > Opções > Salvar).
  EMPRESAX-apresentacao-exemplo.pptx  um slide de cada layout, com conteúdo de exemplo.
  EMPRESAX-tema-office.thmx ......... só cores e fontes, para uma apresentação que já existe:
                                    Design > Temas > Procurar Temas.
  Capa e Encerramento: faixa azul com o título e a assinatura colorida no branco.
  Regras: uma mensagem por slide; título = frase com a conclusão (28 pt); texto 18 pt, mínimo
  14 pt, nota 11 pt; gráfico nativo (herda a paleta, até 6 categorias); série com ordem nos tons
  do azul (Serie com ordem 1-4 no .ase); status sempre com texto ou forma; não mexa na assinatura.

QUEM FAZ DOCUMENTOS (Word)
  EMPRESAX-documento.dotx ........... duplo clique abre um documento novo A4 com os estilos EMPRESAX.
  EMPRESAX-documento-exemplo.docx ... mostra cada estilo (Título, Título 1-3, Legenda, Nota EMPRESAX,
                                    Aviso EMPRESAX, Tabela EMPRESAX, lista, hiperlink).
  EMPRESAX-cores-office.xml ......... cores do tema; copie para
                                    %APPDATA%\\Microsoft\\Templates\\Document Themes\\Theme Colors
                                    e escolha em Design > Cores (Word) ou Design > Variantes > Cores.

QUEM FAZ DASHBOARDS (Power BI)
  EMPRESAX-powerbi-tema.json ........ Power BI Desktop > Exibição > Temas > Procurar temas.
                                    Padrão do dashboard: página #F3F7F9, visuais brancos, texto
                                    #163247, Arial, 6 séries, gradiente nos tons do azul.
  Regras: cartão = valor + referência + status em texto; até 6 séries; status não é série;
  mínimo 10,5 pt; assinatura >= 113 px na página 1600 x 900, traço #C5D8EA de 1 px e
  "Central de / Balanças" em #135B93. O relatório Central de Balanças é atualizado à parte.

QUEM PROGRAMA (web, shadcn/ui, Tailwind)
  tokens/tokens.json .............. fonte única (W3C Design Tokens).
  shadcn/empresax.css ............... tema shadcn/ui para Tailwind v4 (está no -site.zip, pasta shadcn/,
                                    com README). tokens/tokens.css para HTML/CSS puro.

LOGOS
  logos/ .......................... assinaturas oficiais extraídas do manual (SVG e PNG 600 dpi).
                                    Colorida em fundo claro; negativa em fundo escuro; P&B sem cor.
                                    Mínimo 30 mm de largura (113 px na tela); área livre X (1/6 da
                                    largura) em volta. Cores das parceiras só dentro do arquivo.
                                    Nunca redesenhar, recortar, recolorir ou distorcer.
                                    O nome EMPRESAX sozinho é só para sinalização interna (pp. 11-14).

ADOBE (Illustrator, InDesign, Photoshop)
  EMPRESAX-cores.ase ................ amostras RGB (HEX convertido do CMYK; para gráfica, use o CMYK
                                    do manual).

Dúvidas sobre a marca: Comunicação EMPRESAX — usuario@exemplo.com (manual, p. 17).
"""


def zip_pasta(destino, itens, prefixo, data_zip):
    """itens: lista de (caminho_no_disco, nome_no_zip)."""
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for origem, nome in itens:
            zi = zipfile.ZipInfo(f"{prefixo}/{nome}", data_zip)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, Path(origem).read_bytes())
    with zipfile.ZipFile(destino) as z:
        assert z.testzip() is None
        return len(z.namelist())


def arquivos(pasta, padroes=("*",)):
    out = []
    for pad in padroes:
        out += [p for p in Path(pasta).rglob(pad) if p.is_file()]
    return sorted(set(out))


def gerar_zips(tk, versao):
    prefixo = f"Design-System-EMPRESAX-v{versao}"
    site = []
    for nome in ("index.html", "estilos.css", "script.js"):
        site.append((RAIZ / nome, nome))
    for sub in ("tokens", "shadcn", "img"):
        for f in arquivos(RAIZ / sub):
            if "__pycache__" in f.parts:
                continue
            site.append((f, f.relative_to(RAIZ).as_posix()))
    kit_itens = []
    for nome in ARQ.values():
        kit_itens.append((AQUI / nome, nome))
    for sub in ("logos", "miniaturas"):
        for f in arquivos(AQUI / sub):
            kit_itens.append((f, f"{sub}/{f.name}"))
    # o site abre offline e os links da seção 12 apontam para kit/
    site += [(f, "kit/" + n) for f, n in kit_itens]
    pdf = AQUI / f"Design-System-EMPRESAX-v{versao}.pdf"
    if pdf.exists():
        site.append((pdf, "kit/" + pdf.name))
    z_site = AQUI / f"{prefixo}-site.zip"
    n_site = zip_pasta(z_site, site, prefixo, tk.data_zip)
    kit = [(f, n) for f, n in kit_itens if not n.startswith("miniaturas/")]
    kit += [(RAIZ / "tokens" / "tokens.json", "tokens/tokens.json"), (RAIZ / "tokens" / "tokens.css", "tokens/tokens.css")]
    kit += [(f, f.relative_to(RAIZ).as_posix()) for f in arquivos(RAIZ / "shadcn")]
    z_kit = AQUI / f"{prefixo}-kit.zip"
    n_kit = zip_pasta(z_kit, kit, prefixo + "-kit", tk.data_zip)
    return [(z_site, n_site), (z_kit, n_kit)]


# =============================================================================== index.html (seção 12)

def atualizar_index(tk, versao, nomes_layouts):
    """Preenche <!-- gerado:kit-downloads|kit-slides|kit-powerbi --> do index.html (mesmo mecanismo do gerar.py)."""
    def tam(p):
        return kb(p) if p.exists() else "—"
    prefixo = f"Design-System-EMPRESAX-v{versao}"
    linhas = [
        (ARQ["potx"], "Slides", "Modelo 16:9: tema, mestre e 12 layouts em português", True),
        (ARQ["pptx"], "Slides", "Um slide de cada layout, com gráfico nativo e tabela", True),
        (ARQ["dotx"], "Documentos", "Modelo A4: estilos, assinatura no cabeçalho, rodapé com página", True),
        (ARQ["docx"], "Documentos", "Todos os estilos aplicados", True),
        (ARQ["pbi"], "Dashboards", "Tema do Power BI: página #F3F7F9, visuais brancos, texto #163247, 6 séries, gradiente azul, bom/neutro/ruim, Arial", True),
        (ARQ["thmx"], "Slides, Word, Excel", "Só cores e fontes, para arquivos que já existem", True),
        (ARQ["cores"], "Word, PowerPoint", "Esquema de cores (Design › Cores)", True),
        (ARQ["ase"], "Adobe", "Amostras RGB: marca, neutros, dashboard, séries, tons com ordem e status", True),
        ("logos/", "Todos", "Assinaturas oficiais em SVG e PNG, sem alteração", True),
        (ARQ["leia"], "Todos", "O que usar, por público", True),
        (f"{prefixo}.pdf", "Leitura e impressão", "Este documento em A4", True),
        (f"{prefixo}-kit.zip", "Distribuição", "Modelos, tema, cores, tokens, CSS e logos + LEIA-ME", False),
        (f"{prefixo}-site.zip", "Versão completa", "Este documento em HTML com o kit; abre sem internet", False),
    ]
    rows = []
    for nome, quem, oque, link in linhas:
        p = AQUI / nome.rstrip("/")
        if nome.endswith("/"):
            fs = arquivos(p)
            tamanho = f"{len(fs)} arquivos"
        elif nome.endswith(".zip") or nome.endswith(".pdf"):
            tamanho = "—"
        else:
            tamanho = tam(p)
        arq = f'<a href="kit/{esc(nome)}"><code>{esc(nome)}</code></a>' if link else f"<code>{esc(nome)}</code>"
        rows.append(f'<tr><td>{arq}</td><td>{esc(quem)}</td><td>{esc(oque)}</td><td class="n">{tamanho}</td></tr>')
    figs = []
    for i, nome in enumerate(nomes_layouts, 1):
        img = AQUI / "miniaturas" / f"slide-{i:02d}.png"
        if img.exists():
            figs.append(f'<figure><img src="kit/miniaturas/{img.name}" alt="Slide de exemplo do layout {esc(nome)}">'
                        f"<figcaption>{i:02d} · {esc(nome)}</figcaption></figure>")
    pb = "meio.powerbi."
    cores = [(f"dataColors[{i - 1}]", tk.v(f"{pb}dataColors.{i}")) for i in range(1, 7)]
    cores += [(k, tk.v(pb + "cor." + k)) for k in ("minimum", "center", "maximum", "good", "neutral", "bad", "foreground")]
    cores += [("página", tk.v("meio.dashboard.cor.pagina"))]
    pal = "".join(f'<div><span style="background:{c.upper()}"></span><code>{esc(n)}</code> {c.upper()}</div>' for n, c in cores)
    trechos = {"kit-downloads": "\n" + "\n".join(rows) + "\n", "kit-slides": "\n" + "\n".join(figs) + "\n", "kit-powerbi": pal}
    arq_html = RAIZ / "index.html"
    bruto = arq_html.read_bytes().decode("utf-8")
    crlf = "\r\n" in bruto
    novo, faltando = G.substituir_trechos(bruto.replace("\r\n", "\n"), trechos)
    if faltando:
        print("Aviso: marcadores ausentes no index.html: " + ", ".join(faltando))
    if crlf:
        novo = novo.replace("\n", "\r\n")
    if novo.encode("utf-8") != arq_html.read_bytes():
        arq_html.write_bytes(novo.encode("utf-8"))
        return True
    return False


# =============================================================================== principal

def versao_index():
    t = (RAIZ / "index.html").read_text(encoding="utf-8")
    m = re.search(r"<dt>Vers[ãa]o</dt>\s*<dd>\s*(\d+(?:\.\d+)+)", t)
    if not m:
        raise SystemExit("Versão não encontrada na capa do index.html (<dt>Versão</dt><dd>0.3 …).")
    return m.group(1)


def gravar(caminho, dados):
    caminho.write_bytes(dados if isinstance(dados, bytes) else dados.encode("utf-8"))
    return caminho


def kb(p):
    return f"{p.stat().st_size / 1024:,.1f} KB".replace(",", "X").replace(".", ",").replace("X", ".")


def main(argv):
    ap = argparse.ArgumentParser(description="Gera o kit de aplicação do design system EMPRESAX.")
    ap.add_argument("--sem-office", action="store_true")
    ap.add_argument("--sem-pdf", action="store_true")
    ap.add_argument("--schema", help="reportThemeSchema-2.xxx.json para validar o tema do Power BI")
    ap.add_argument("--previas", help="pasta para PNG das páginas do PDF (conferência visual)")
    args = ap.parse_args(argv)

    tk = Tokens()
    versao = versao_index()
    if versao != tk.versao:
        print(f"Aviso: capa do index.html diz v{versao} e tokens.json diz v{tk.versao}. Uso a da capa nos nomes.")
    contr, cvd, falhas = G.validar(tk.m)
    if falhas:
        raise SystemExit("tokens.json reprovado na validação de contraste/daltonismo (rode tokens/gerar.py): " + "; ".join(falhas))
    print(f"Tokens v{tk.versao} ({tk.data_br}); kit v{versao}.")

    AQUI.mkdir(exist_ok=True)
    mini_dir = AQUI / "miniaturas"
    caminhos = {k: AQUI / v for k, v in ARQ.items()}

    def montar_office(mini_slide, mini_doc):
        sl = Slides(tk)
        base = empacotar(sl.pacote(modelo=False), tk.data_zip)
        potx = empacotar(sl.pacote(modelo=True, miniatura=mini_slide), tk.data_zip)
        ex, n_slides = exemplo_pptx(sl, base)
        ex = reempacotar(ex, tk.data_zip)
        dc = Documento(tk)
        dotx = empacotar(dc.pacote(modelo=True, miniatura=mini_doc), tk.data_zip)
        docx_ = empacotar(dc.pacote(modelo=False), tk.data_zip)
        gravar(caminhos["potx"], potx)
        gravar(caminhos["pptx"], ex)
        gravar(caminhos["dotx"], dotx)
        gravar(caminhos["docx"], docx_)
        return sl, dc, n_slides

    mini_slide = jpeg_miniatura(mini_dir / "slide-01.png")
    mini_doc = jpeg_miniatura(mini_dir / "documento-p1.png")
    sl, dc, n_slides = montar_office(mini_slide, mini_doc)
    print(f"PowerPoint: {len(sl.layouts)} layouts; exemplo com {n_slides} slides. Assinatura {sl.g.LW * 25.4:.1f} mm "
          f"(mín. {LOGO_MIN_MM:.0f}), X = {sl.g.X * 25.4:.1f} mm.")

    tema = tema_powerbi(tk, versao)
    texto_tema = json.dumps(tema, ensure_ascii=False, indent=2) + "\n"
    json.loads(texto_tema)
    gravar(caminhos["pbi"], texto_tema)
    if args.schema:
        erros = validar_tema_powerbi(tema, args.schema)
        print(f"Tema Power BI × {Path(args.schema).name}: " + ("válido" if not erros else f"{len(erros)} erro(s)"))
        for er in erros[:20]:
            print("   - " + er)
        if erros:
            return 1

    gravar(caminhos["cores"], cores_office_xml(tk))
    gravar(caminhos["thmx"], thmx_bytes(tk))
    ase, n_ase = ase_bytes(tk)
    gravar(caminhos["ase"], ase)
    gravar(caminhos["leia"], leia_me(tk, versao).replace("\n", "\r\n").encode("utf-8-sig"))

    # logos: cópia byte a byte
    dl = AQUI / "logos"
    dl.mkdir(exist_ok=True)
    copiados = 0
    for f in sorted(IMG.glob("empresax-*.*")):
        alvo = dl / f.name
        shutil.copy2(f, alvo)
        assert hashlib.sha256(f.read_bytes()).hexdigest() == hashlib.sha256(alvo.read_bytes()).hexdigest()
        copiados += 1
    print(f"Logos: {copiados} arquivos copiados sem alteração para kit/logos/.")

    # ---------------------------------------------------------- validação
    print("\nValidação:")
    for k in ("potx", "pptx", "dotx", "docx", "thmx"):
        n, ct = validar_xml_pacote(caminhos[k].read_bytes())
        esperado = {"potx": CT["potx"], "pptx": CT["pres"], "dotx": CT["dotx"], "docx": CT["doc"], "thmx": CT["themeManager"]}[k]
        assert f'ContentType="{esperado}"' in ct, f"{k}: content type principal errado"
        print(f"  {caminhos[k].name}: {n} partes XML bem formadas; content type principal ok.")
    from lxml import etree
    etree.fromstring(caminhos["cores"].read_bytes())
    lidas = ler_ase(caminhos["ase"].read_bytes())
    assert len(lidas) == n_ase
    print(f"  {ARQ['cores']}: XML ok · {ARQ['ase']}: {len(lidas)} cores relidas.")
    for k in ("potx", "pptx"):
        dados = caminhos[k].read_bytes()
        if k == "potx":
            dados = reempacotar(dados, tk.data_zip, {CT["potx"]: CT["pres"]})
        print("  python-pptx:", conferir_pptx(dados, ARQ[k]))
    for k in ("dotx", "docx"):
        dados = caminhos[k].read_bytes()
        if k == "dotx":
            dados = reempacotar(dados, tk.data_zip, {CT["dotx"]: CT["doc"]})
        print("  python-docx:", conferir_docx(dados, ARQ[k]))

    # ---------------------------------------------------------- Office real
    if not args.sem_office and shutil.which("powershell"):
        with tempfile.TemporaryDirectory() as tmp:
            pdf_docx = Path(tmp) / "documento.pdf"
            pdf_pptx = Path(tmp) / "apresentacao.pdf"
            res = office_com(caminhos, pdf_pptx, pdf_docx)
            for k in ("thmx_cores", "xml_cores"):
                if k in res:
                    res[k] = [bgr_hex(v) for v in res[k]]
            print("  Office (COM):", json.dumps(res, ensure_ascii=False))
            esperado = [tk.cor_pptx(s) for s in SLOTS]
            for k in ("thmx_cores", "xml_cores"):
                if k in res and res[k] != esperado:
                    print(f"  ATENÇÃO: {k} ≠ tokens: {res[k]} × {esperado}")
            feitas = gerar_miniaturas(pdf_pptx, pdf_docx, mini_dir)
            if feitas:
                print(f"  Miniaturas: {len(feitas)} PNG em kit/miniaturas/.")
                novo_s, novo_d = jpeg_miniatura(mini_dir / "slide-01.png"), jpeg_miniatura(mini_dir / "documento-p1.png")
                if (novo_s, novo_d) != (mini_slide, mini_doc):
                    montar_office(novo_s, novo_d)
                    print("  Modelos regravados com a miniatura (docProps/thumbnail.jpeg).")
    else:
        print("  Office (COM): pulado.")

    # ---------------------------------------------------------- index, PDF e zips
    if atualizar_index(tk, versao, [n for n, _, _ in sl.layouts]):
        print("index.html: seção 12 atualizada (downloads, miniaturas, paleta do Power BI).")
    if not args.sem_pdf:
        import gerar_pdf
        if gerar_pdf.main(["--previas", args.previas] if args.previas else []):
            print("ATENÇÃO: o PDF tem página em branco (ver acima).")
    zips = gerar_zips(tk, versao)

    print("\nArquivos em design-system-empresax/kit/:")
    for p in sorted(AQUI.iterdir()):
        if p.is_file() and p.suffix != ".py":
            print(f"  {p.name:<44} {kb(p):>12}")
    for sub in ("logos", "miniaturas"):
        fs = arquivos(AQUI / sub)
        print(f"  {sub + '/':<44} {len(fs)} arquivos, {sum(f.stat().st_size for f in fs) / 1024:,.0f} KB".replace(",", "."))
    for z, n in zips:
        print(f"  ({z.name}: {n} arquivos)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
