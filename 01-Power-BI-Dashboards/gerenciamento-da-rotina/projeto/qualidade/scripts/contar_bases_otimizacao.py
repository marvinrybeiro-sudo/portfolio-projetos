"""Contagem de linhas esperadas por tabela a partir das bases locais (contextocorporativo/Bases).

Uso (da raiz do projeto):  python -I qualidade/scripts/contar_bases_otimizacao.py [ano]
Reproduz, só com a biblioteca padrão, os filtros das consultas M (documentacao/07-otimizacao-consultas.md)
para dar uma referência de contagem. As bases locais são exports e podem divergir do arquivo do SharePoint
(datas de corte diferentes; PARE local não é a tabela do Forms). Não imprime nomes nem e-mails.
"""
import base64, datetime, json, re, struct, sys, zlib
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "qualidade" / "scripts"))
from xlsx_lite import ler_xlsx  # noqa: E402

BASES = RAIZ / "contextocorporativo" / "Bases"
TMDL = RAIZ / "ProjetoPbipGR" / "Gerenciamento da Rotina.SemanticModel" / "definition" / "tables"
ANO = int(sys.argv[1]) if len(sys.argv) > 1 else 2026
EXCLUIDOS = {"Cardim, Mauro (Contratada-C)", "Falcão, Iara S"}  # mesmos do M de dResponsavel
GESTORES = {"Monteiro, Fabrício Augusto Moraes", "Arruda, Celina R.S.", "Rezende, Rodolfo Fontes"}  # M de Treinamento


def d_responsavel():
    t = (TMDL / "dResponsavel.tmdl").read_text(encoding="utf-8")
    b = re.search(r'Binary.FromText\("([^"]+)"', t).group(1)
    linhas = json.loads(zlib.decompress(base64.b64decode(b), -15))
    out = []
    for nome, area, funcao, email, login, vis, id_, emp in linhas:
        if nome == "Nome" or nome in EXCLUIDOS:
            continue
        out.append({"Email": ("-" if email == "" else email).lower(), "ID": id_})
    return out


def ano_serial(v):
    """Ano de célula Excel: número de série, texto ISO/pt-BR ou None."""
    if isinstance(v, (int, float)):
        return (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(v))).year
    if isinstance(v, str):
        m = re.match(r"(\d{4})-\d{2}-\d{2}", v) or re.match(r"\d{2}/\d{2}/(\d{4})", v)
        return int(m.group(1)) if m else None
    return None


def tabela(linhas):
    cab = linhas[0]
    return [dict(zip(cab, r)) for r in linhas[1:]]


# ---------- leitor mínimo de .xls (BIFF8) ----------
def _ole_stream(path, want=("Workbook", "Book")):
    d = Path(path).read_bytes()
    ss = 1 << struct.unpack_from("<H", d, 30)[0]
    nfat, dirstart = struct.unpack_from("<I", d, 44)[0], struct.unpack_from("<I", d, 48)[0]
    difstart, ndif = struct.unpack_from("<I", d, 68)[0], struct.unpack_from("<I", d, 72)[0]
    sec = lambda i: d[512 + i * ss: 512 + (i + 1) * ss]
    fatsecs = list(struct.unpack_from("<109I", d, 76))
    s = difstart
    for _ in range(ndif):
        b = sec(s)
        fatsecs += list(struct.unpack_from("<%dI" % (ss // 4 - 1), b))
        s = struct.unpack_from("<I", b, ss - 4)[0]
    fat = []
    for f in fatsecs[:nfat]:
        fat += list(struct.unpack_from("<%dI" % (ss // 4), sec(f)))

    def chain(s):
        out = []
        while s < 0xFFFFFFFA:
            out.append(sec(s)); s = fat[s]
        return b"".join(out)
    dirs = chain(dirstart)
    for i in range(0, len(dirs), 128):
        e = dirs[i:i + 128]
        nome = e[:struct.unpack_from("<H", e, 64)[0]].decode("utf-16-le").rstrip("\x00")
        if nome in want:
            return chain(struct.unpack_from("<I", e, 116)[0])[:struct.unpack_from("<I", e, 120)[0]]
    raise ValueError("stream Workbook não encontrado")


def _records(b):
    i = 0
    while i + 4 <= len(b):
        t, n = struct.unpack_from("<HH", b, i)
        yield t, b[i + 4:i + 4 + n]
        i += 4 + n


class _Cursor:
    def __init__(self, partes):
        self.p, self.k, self.o = partes, 0, 0

    def _ok(self):
        while self.o >= len(self.p[self.k]):
            self.k += 1; self.o = 0

    def bytes(self, n):
        out = b""
        while n:
            self._ok()
            pedaco = self.p[self.k][self.o:self.o + n]
            out += pedaco; self.o += len(pedaco); n -= len(pedaco)
        return out

    def chars(self, n, alto):
        out = []
        while n:
            if self.o >= len(self.p[self.k]):
                self.k += 1; self.o = 0
                alto = self.p[self.k][0] & 1; self.o = 1  # CONTINUE recomeça com o byte de opção
            largura = 2 if alto else 1
            cabe = (len(self.p[self.k]) - self.o) // largura
            m = min(n, cabe)
            raw = self.p[self.k][self.o:self.o + m * largura]
            out.append(raw.decode("utf-16-le" if alto else "latin-1"))
            self.o += m * largura; n -= m
        return "".join(out)


def ler_xls(path):
    wb = _ole_stream(path)
    recs = list(_records(wb))
    sst, abas = [], []
    for i, (t, data) in enumerate(recs):
        if t == 0x85:
            n, fl = data[6], data[7]
            abas.append((data[8:8 + n * (2 if fl & 1 else 1)].decode("utf-16-le" if fl & 1 else "latin-1"),
                         struct.unpack_from("<I", data, 0)[0]))
        elif t == 0xFC:
            partes, j = [data[8:]], i + 1
            while recs[j][0] == 0x3C:
                partes.append(recs[j][1]); j += 1
            c = _Cursor(partes)
            for _ in range(struct.unpack_from("<I", data, 4)[0]):
                n = struct.unpack_from("<H", c.bytes(2))[0]
                fl = c.bytes(1)[0]
                nr = struct.unpack_from("<H", c.bytes(2))[0] if fl & 8 else 0
                ne = struct.unpack_from("<I", c.bytes(4))[0] if fl & 4 else 0
                sst.append(c.chars(n, fl & 1))
                c.bytes(4 * nr + ne)
    saida = {}
    for nome, off in abas:
        cel = {}
        for t, data in _records(wb[off:]):
            if t == 0x0A:
                break
            if t == 0xFD:
                r, col = struct.unpack_from("<HH", data, 0)
                cel.setdefault(r, {})[col] = sst[struct.unpack_from("<I", data, 6)[0]]
            elif t == 0x203:
                r, col = struct.unpack_from("<HH", data, 0)
                cel.setdefault(r, {})[col] = struct.unpack_from("<d", data, 6)[0]
        larg = max((max(v) for v in cel.values()), default=-1) + 1
        saida[nome] = [[cel[r].get(k) for k in range(larg)] for r in sorted(cel)]
    return saida


def main():
    resp = d_responsavel()
    emails = [r["Email"] for r in resp]
    ids = [r["ID"] for r in resp]
    print(f"Ano analisado: {ANO}")
    print(f"dResponsavel: {len(resp)} linhas; e-mails duplicados: {len(emails) - len(set(emails))}; IDs vazios: {ids.count('')}")
    res = []

    dds = tabela(ler_xlsx(BASES / "Controle de DDS.xlsx", ["BD"])["BD"])
    res.append(("DDS", "Controle de DDS.xlsx / BD", len(dds), sum(ano_serial(r.get("DATA DO DDS")) == ANO for r in dds)))

    ins = tabela(ler_xlsx(BASES / "Inspeção de Atividades.xlsx", ["Inspeção de Atividades"])["Inspeção de Atividades"])
    res.append(("InspeçãodeAtividades", "Inspeção de Atividades.xlsx", len(ins), sum(ano_serial(r.get("DATA DA INSPECAO")) == ANO for r in ins)))

    tre = tabela(ler_xlsx(BASES / "Tabela de Treinamentos Vencidos ou Perto do Vencimento.xlsx", ["Export"])["Export"])
    res.append(("Treinamento (1 cópia)", "Tabela de Treinamentos….xlsx / Export", len(tre), sum(r.get("Gestor") in GESTORES for r in tre)))

    ino_bruto = ler_xlsx(BASES / "REPORT_INOVEMPRESAX_-_CADASTRO_DE_INICIATIVAS_-_01-01-2026..30-11-2026.xlsx", ["Sheet1"])["Sheet1"]
    ino_bruto = [r[:29] for r in ino_bruto if r and r[0] != "Formulário"]
    ino = tabela(ino_bruto)
    ok = [r for r in ino if r.get("Status") not in ("Cancelado", "Rascunho")]
    casadas = sum(emails.count(r.get("Remetente")) for r in ok)  # NestedJoin LeftOuter + filtro Nome <> null
    res.append(("InovEmpresaX/Atitude", "REPORT_INOVEMPRESAX….xlsx / Sheet1", len(ino), casadas))

    cc = ler_xls(BASES / "safetyincidentselfreport (51).xls")
    aba = next(iter(cc))
    cct = tabela(cc[aba])
    f = [r for r in cct if r.get("Event Report Type") == "CCFV - Critical Control Field Verification"]
    f = [r for r in f for _ in range(emails.count((r.get("CreatedBy") or "").lower()))]
    res.append((f"CCFV (aba {aba})", "safetyincidentselfreport (51).xls", len(cct), sum(ano_serial(r.get("DateOccurred")) == ANO for r in f)))

    pare = tabela(ler_xlsx(BASES / "PARE e NOTIFICAÇÃO .xlsx", ["Export"])["Export"])
    def _id(v):
        return str(int(v)) if isinstance(v, float) else (v or "")
    p = [r for r in pare if ano_serial(r.get("Data")) == ANO and _id(r.get("ID")) in ids and _id(r.get("ID")) != ""]
    res.append(("notificacao/pare (proxy)", "PARE e NOTIFICAÇÃO .xlsx / Export (coluna Data)", len(pare), len(p)))

    print("\n| tabela | base local | linhas brutas | linhas esperadas após filtros do M |")
    print("|---|---|---|---|")
    for t, b, n, e in res:
        print(f"| {t} | {b} | {n} | {e} |")


if __name__ == "__main__":
    main()
