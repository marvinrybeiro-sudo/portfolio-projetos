"""Leitor mínimo de .xls (Excel 97-2003, OLE2/BIFF8) só com a biblioteca padrão. Sem xlrd.

Também reconhece .xls "disfarçado" (HTML ou XML Spreadsheet 2003) e .xlsx com extensão .xls,
devolvendo o mesmo formato. Lê apenas valores (texto, número, booleano); fórmulas devolvem o
último valor calculado. Datas chegam como número de série do Excel (float), como no xlsx_lite.

Uso:
    python -I qualidade/scripts/xls_lite.py arquivo.xls            # abas, cabeçalho e nº de linhas
    python -I qualidade/scripts/xls_lite.py arquivo.xls "Aba"      # 5 primeiras linhas da aba

Como módulo:
    from xls_lite import ler_planilha
    abas = ler_planilha("arquivo.xls")   # {"Aba": [[valor, ...], ...]}
"""
import html
import re
import struct
import sys
import zipfile

ASSINATURA_OLE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"


def detectar_formato(caminho):
    with open(caminho, "rb") as f:
        ini = f.read(2048)
    if ini.startswith(ASSINATURA_OLE):
        return "biff"
    if ini.startswith(b"PK"):
        return "xlsx"
    txt = ini.decode("latin-1", "ignore").lower()
    if "<?xml" in txt and "urn:schemas-microsoft-com:office:spreadsheet" in txt:
        return "xmlss"
    if "<html" in txt or "<table" in txt:
        return "html"
    return "desconhecido"


# ----------------------------------------------------------------------------- OLE2 (CFB)
def _ole_stream(dados, nome_alvo=("Workbook", "Book")):
    setor = 1 << struct.unpack_from("<H", dados, 0x1E)[0]
    mini_setor = 1 << struct.unpack_from("<H", dados, 0x20)[0]
    n_fat = struct.unpack_from("<I", dados, 0x2C)[0]
    dir_ini = struct.unpack_from("<I", dados, 0x30)[0]
    corte_mini = struct.unpack_from("<I", dados, 0x38)[0]
    minifat_ini = struct.unpack_from("<I", dados, 0x3C)[0]
    difat_ini = struct.unpack_from("<I", dados, 0x44)[0]
    n_difat = struct.unpack_from("<I", dados, 0x48)[0]

    def off(s):
        return (s + 1) * setor

    difat = list(struct.unpack_from("<109I", dados, 0x4C))
    s = difat_ini
    for _ in range(n_difat):
        if s >= 0xFFFFFFFA:
            break
        bloco = struct.unpack_from("<%dI" % (setor // 4), dados, off(s))
        difat.extend(bloco[:-1])
        s = bloco[-1]
    fat = []
    for s in difat[:n_fat]:
        if s >= 0xFFFFFFFA:
            continue
        fat.extend(struct.unpack_from("<%dI" % (setor // 4), dados, off(s)))

    def cadeia(inicio):
        out = []
        s = inicio
        vistos = set()
        while s < 0xFFFFFFFA and s not in vistos:
            vistos.add(s)
            out.append(s)
            s = fat[s]
        return out

    def ler(inicio, tamanho=None):
        b = b"".join(dados[off(s):off(s) + setor] for s in cadeia(inicio))
        return b if tamanho is None else b[:tamanho]

    diretorio = ler(dir_ini)
    entradas = []
    for i in range(0, len(diretorio), 128):
        e = diretorio[i:i + 128]
        if len(e) < 128:
            break
        nlen = struct.unpack_from("<H", e, 64)[0]
        nome = e[:max(nlen - 2, 0)].decode("utf-16-le", "ignore")
        tipo = e[66]
        ini = struct.unpack_from("<I", e, 116)[0]
        tam = struct.unpack_from("<I", e, 120)[0]
        entradas.append((nome, tipo, ini, tam))
    raiz = entradas[0]
    for nome, tipo, ini, tam in entradas:
        if tipo == 2 and nome in nome_alvo:
            if tam >= corte_mini:
                return ler(ini, tam)
            # mini stream
            mini_stream = ler(raiz[2], raiz[3])
            minifat = []
            if minifat_ini < 0xFFFFFFFA:
                mf = ler(minifat_ini)
                minifat = list(struct.unpack("<%dI" % (len(mf) // 4), mf))
            out = []
            s = ini
            while s < 0xFFFFFFFA:
                out.append(mini_stream[s * mini_setor:(s + 1) * mini_setor])
                s = minifat[s]
            return b"".join(out)[:tam]
    raise ValueError("stream Workbook não encontrado no arquivo OLE2")


# ----------------------------------------------------------------------------- BIFF8
def _rk(v):
    if v & 0x02:
        n = v >> 2
        if n & 0x20000000:
            n -= 0x40000000
        num = float(n)
    else:
        num = struct.unpack("<d", struct.pack("<Q", (v & 0xFFFFFFFC) << 32))[0]
    if v & 0x01:
        num /= 100.0
    return num


class _Leitor:
    """Lê através de uma lista de blocos (registro + CONTINUE), tratando a quebra de texto."""

    def __init__(self, blocos):
        self.blocos = blocos
        self.b = 0
        self.p = 0

    def _garante(self):
        while self.p >= len(self.blocos[self.b]):
            self.b += 1
            self.p = 0

    def bytes(self, n):
        out = b""
        while n > 0:
            self._garante()
            bl = self.blocos[self.b]
            pedaco = bl[self.p:self.p + n]
            out += pedaco
            self.p += len(pedaco)
            n -= len(pedaco)
        return out

    def u8(self):
        return self.bytes(1)[0]

    def u16(self):
        return struct.unpack("<H", self.bytes(2))[0]

    def u32(self):
        return struct.unpack("<I", self.bytes(4))[0]

    def chars(self, n, alto):
        partes = []
        while n > 0:
            if self.p >= len(self.blocos[self.b]):
                self.b += 1
                self.p = 0
                alto = self.blocos[self.b][0] & 1   # novo byte de opção no CONTINUE
                self.p = 1
            bl = self.blocos[self.b]
            disp = (len(bl) - self.p) // (2 if alto else 1)
            k = min(n, disp)
            if alto:
                partes.append(bl[self.p:self.p + 2 * k].decode("utf-16-le", "replace"))
                self.p += 2 * k
            else:
                partes.append(bl[self.p:self.p + k].decode("latin-1"))
                self.p += k
            n -= k
        return "".join(partes)

    def unicode_string(self, cch_bytes=2):
        cch = self.u8() if cch_bytes == 1 else self.u16()
        flags = self.u8()
        alto = flags & 0x01
        n_run = self.u16() if flags & 0x08 else 0
        n_ext = self.u32() if flags & 0x04 else 0
        s = self.chars(cch, alto)
        if n_run:
            self.bytes(4 * n_run)
        if n_ext:
            self.bytes(n_ext)
        return s


def _registros(wb):
    i = 0
    n = len(wb)
    while i + 4 <= n:
        tipo, tam = struct.unpack_from("<HH", wb, i)
        yield tipo, wb[i + 4:i + 4 + tam]
        i += 4 + tam


def _ler_biff(caminho):
    with open(caminho, "rb") as f:
        dados = f.read()
    wb = _ole_stream(dados)
    regs = list(_registros(wb))
    # SST e folhas
    sst = []
    folhas = []  # (offset, nome)
    k = 0
    while k < len(regs):
        tipo, d = regs[k]
        if tipo == 0x0085:  # BOUNDSHEET
            pos = struct.unpack_from("<I", d, 0)[0]
            tipo_folha = d[5]
            cch = d[6]
            alto = d[7] & 1
            nome = d[8:8 + cch * (2 if alto else 1)].decode("utf-16-le" if alto else "latin-1")
            if tipo_folha == 0:
                folhas.append((pos, nome))
        elif tipo == 0x00FC:  # SST
            blocos = [d]
            j = k + 1
            while j < len(regs) and regs[j][0] == 0x003C:
                blocos.append(regs[j][1])
                j += 1
            lr = _Leitor(blocos)
            lr.u32()
            unicos = lr.u32()
            for _ in range(unicos):
                try:
                    sst.append(lr.unicode_string())
                except IndexError:
                    break
            k = j - 1
        k += 1
    # posição de cada registro no stream, para achar o BOF de cada folha
    posicoes = []
    i = 0
    for tipo, d in regs:
        posicoes.append(i)
        i += 4 + len(d)
    idx_por_pos = {p: n for n, p in enumerate(posicoes)}
    abas = {}
    for pos, nome in folhas:
        n = idx_por_pos.get(pos)
        if n is None:
            continue
        cel = {}
        formula_pendente = None
        n += 1
        while n < len(regs):
            tipo, d = regs[n]
            if tipo == 0x000A:  # EOF
                break
            if tipo == 0x00FD:  # LABELSST
                r, c, _, isst = struct.unpack_from("<HHHI", d, 0)
                cel[(r, c)] = sst[isst] if isst < len(sst) else None
            elif tipo == 0x0203:  # NUMBER
                r, c, _ = struct.unpack_from("<HHH", d, 0)
                cel[(r, c)] = struct.unpack_from("<d", d, 6)[0]
            elif tipo == 0x027E:  # RK
                r, c, _, v = struct.unpack_from("<HHHI", d, 0)
                cel[(r, c)] = _rk(v)
            elif tipo == 0x00BD:  # MULRK
                r, c0 = struct.unpack_from("<HH", d, 0)
                c1 = struct.unpack_from("<H", d, len(d) - 2)[0]
                for j, c in enumerate(range(c0, c1 + 1)):
                    v = struct.unpack_from("<I", d, 4 + j * 6 + 2)[0]
                    cel[(r, c)] = _rk(v)
            elif tipo in (0x0204, 0x00D6):  # LABEL / RSTRING
                r, c, _ = struct.unpack_from("<HHH", d, 0)
                cel[(r, c)] = _Leitor([d[6:]]).unicode_string()
            elif tipo == 0x0205:  # BOOLERR
                r, c, _, v, e = struct.unpack_from("<HHHBB", d, 0)
                cel[(r, c)] = bool(v) if e == 0 else None
            elif tipo == 0x0006:  # FORMULA
                r, c, _ = struct.unpack_from("<HHH", d, 0)
                if d[12:14] == b"\xff\xff":
                    t = d[6]
                    if t == 0:
                        formula_pendente = (r, c)
                    elif t == 1:
                        cel[(r, c)] = bool(d[8])
                    else:
                        cel[(r, c)] = None
                else:
                    cel[(r, c)] = struct.unpack_from("<d", d, 6)[0]
            elif tipo == 0x0207 and formula_pendente:  # STRING
                blocos = [d]
                j = n + 1
                while j < len(regs) and regs[j][0] == 0x003C:
                    blocos.append(regs[j][1])
                    j += 1
                cel[formula_pendente] = _Leitor(blocos).unicode_string()
                formula_pendente = None
            n += 1
        abas[nome] = _matriz(cel)
    return abas


def _matriz(cel):
    if not cel:
        return []
    nl = max(r for r, _ in cel) + 1
    nc = max(c for _, c in cel) + 1
    m = [[None] * nc for _ in range(nl)]
    for (r, c), v in cel.items():
        m[r][c] = v
    return m


# ----------------------------------------------------------------------------- HTML / XML 2003
def _ler_html(caminho):
    txt = open(caminho, "rb").read().decode("utf-8", "ignore")
    linhas = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", txt, re.S | re.I):
        cels = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S | re.I)
        linhas.append([html.unescape(re.sub(r"<[^>]+>", "", x)).strip() or None for x in cels])
    return {"Planilha1": linhas}


def _ler_xmlss(caminho):
    import xml.etree.ElementTree as ET
    ns = {"ss": "urn:schemas-microsoft-com:office:spreadsheet"}
    raiz = ET.parse(caminho).getroot()
    abas = {}
    for ws in raiz.findall("ss:Worksheet", ns):
        linhas = []
        for row in ws.iter("{%s}Row" % ns["ss"]):
            lin = []
            for c in row.findall("ss:Cell", ns):
                idx = c.get("{%s}Index" % ns["ss"])
                if idx:
                    while len(lin) < int(idx) - 1:
                        lin.append(None)
                d = c.find("ss:Data", ns)
                lin.append(d.text if d is not None else None)
            linhas.append(lin)
        abas[ws.get("{%s}Name" % ns["ss"])] = linhas
    return abas


def ler_planilha(caminho):
    fmt = detectar_formato(caminho)
    if fmt == "biff":
        return _ler_biff(caminho)
    if fmt == "xlsx":
        from xlsx_lite import ler_xlsx
        return ler_xlsx(caminho)
    if fmt == "xmlss":
        return _ler_xmlss(caminho)
    if fmt == "html":
        return _ler_html(caminho)
    raise ValueError("formato não reconhecido: " + caminho)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    print("formato:", detectar_formato(sys.argv[1]))
    dados = ler_planilha(sys.argv[1])
    if len(sys.argv) >= 3:
        for linha in dados[sys.argv[2]][:5]:
            print(linha)
    else:
        for nome, linhas in dados.items():
            cab = next((l for l in linhas if any(x not in (None, "") for x in l)), [])
            print(f"{nome!r}: {len(linhas)} linhas; cabeçalho: {[x for x in cab if x not in (None, '')]}")
