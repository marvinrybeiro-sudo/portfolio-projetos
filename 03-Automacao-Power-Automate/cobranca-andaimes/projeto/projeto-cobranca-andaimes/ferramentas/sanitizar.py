"""Cria cópia anonimizada de um pacote ou pasta de fluxo, ou verifica se ainda há dados identificáveis. Offline.

Uso:
    python -I ferramentas/sanitizar.py <entrada> --saida <pasta-nova> [--termos "empresa;contratada"] [--mapa ARQ.json]
    python -I ferramentas/sanitizar.py <entrada> --verificar [--termos "..."]

Troca, de forma consistente: e-mails, GUIDs, URLs do SharePoint, IDs de drive e de item, caminhos de arquivo e os --termos.
`--mapa` grava o de/para; esse arquivo tem os dados reais e fica fora do Git.
Confira o resultado: é uma ajuda, não uma garantia. Nomes de pessoas em texto livre só saem se estiverem em --termos.
--verificar: 0 = nada encontrado · 1 = encontrou · 2 = erro. A saída mostra só contagens.
"""
import argparse
import json
import pathlib
import re
import sys
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow_core as fc  # noqa: E402

PADROES = [
    ("EMAIL", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]*[A-Za-z]")),
    ("URL_SHAREPOINT", re.compile(r"https://[A-Za-z0-9-]+\.sharepoint\.com[^\s\"'<>\\]*")),
    ("DRIVE", re.compile(r"b![A-Za-z0-9_-]{20,}")),
    ("ITEM", re.compile(r"\b01[A-Z0-9]{30,}\b")),
    ("GUID", re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}(?![0-9a-fA-F])")),
    ("HEX", re.compile(r"(?<![0-9a-fA-F-])[0-9a-f]{32}(?![0-9a-fA-F-])")),
    ("CAMINHO", re.compile(r"/[^\"'\n]*\.(?:xlsx|xlsm|xls|csv|docx|pptx|pdf)")),
]


class Sanitizador:
    def __init__(self, termos=()):
        self.mapa = {}
        self.contagem = {}
        self.termos = [re.compile(re.escape(t), re.IGNORECASE) for t in termos if t.strip()]

    def _troca(self, tipo, original):
        chave = original.lower()
        if chave not in self.mapa:
            self.contagem[tipo] = self.contagem.get(tipo, 0) + 1
            self.mapa[chave] = f"<{tipo}_{self.contagem[tipo]}>"
        return self.mapa[chave]

    def limpar(self, texto):
        for tipo, padrao in PADROES:
            texto = padrao.sub(lambda m: self._troca(tipo, m.group(0)), texto)
        for padrao in self.termos:
            texto = padrao.sub(lambda m: self._troca("TERMO", m.group(0)), texto)
        return texto


def _arquivos(entrada):
    """Pares (caminho relativo, bytes) de um .zip, pasta ou arquivo."""
    p = pathlib.Path(entrada)
    if p.is_file() and p.suffix.lower() == ".zip":
        with zipfile.ZipFile(p) as z:
            for nome in z.namelist():
                if not nome.endswith("/"):
                    yield nome, z.read(nome)
    elif p.is_file():
        yield p.name, p.read_bytes()
    elif p.is_dir():
        for f in sorted(p.rglob("*")):
            if f.is_file():
                yield f.relative_to(p).as_posix(), f.read_bytes()
    else:
        raise fc.ErroFluxo(f"não encontrei: {entrada}")


def _texto(dados):
    try:
        return dados.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None


def verificar(entrada, termos=()):
    s = Sanitizador(termos)
    binarios = []
    for nome, dados in _arquivos(entrada):
        texto = _texto(dados)
        if texto is None:
            binarios.append(nome)
        else:
            s.limpar(texto)
    return s.contagem, binarios


def sanitizar(entrada, saida, termos=()):
    destino = pathlib.Path(saida)
    if destino.exists() and any(destino.iterdir()):
        raise fc.ErroFluxo(f"a pasta de saída já existe e não está vazia: {saida}")
    s = Sanitizador(termos)
    ignorados = []
    for nome, dados in _arquivos(entrada):
        texto = _texto(dados)
        if texto is None:
            ignorados.append(nome)
            continue
        limpo = s.limpar(texto)
        relativo = pathlib.PurePosixPath(s.limpar(nome))
        if relativo.is_absolute() or ".." in relativo.parts:
            raise fc.ErroFluxo(f"caminho inseguro na entrada: {nome}")
        alvo = destino.joinpath(*[re.sub(r'[<>:"|?*]', "_", parte) for parte in relativo.parts])
        alvo.parent.mkdir(parents=True, exist_ok=True)
        if nome.lower().endswith(".json"):
            json.loads(limpo)  # a troca não pode quebrar o JSON
        alvo.write_text(limpo, encoding="utf-8", newline="\n")
    return s, ignorados


def main():
    fc.preparar_console()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("entrada")
    ap.add_argument("--saida")
    ap.add_argument("--verificar", action="store_true")
    ap.add_argument("--termos", default="", help="termos separados por ponto e vírgula")
    ap.add_argument("--mapa")
    a = ap.parse_args()
    termos = [t.strip() for t in a.termos.split(";")]
    try:
        if a.verificar:
            contagem, binarios = verificar(a.entrada, termos)
            for tipo, n in sorted(contagem.items()):
                print(f"{tipo}: {n} valor(es) distinto(s)")
            if binarios:
                print(f"Arquivos binários não verificados: {len(binarios)}")
            print("Nada encontrado." if not contagem and not binarios else "Revise antes de compartilhar.")
            return 1 if contagem or binarios else 0
        if not a.saida:
            ap.error("informe --saida ou --verificar")
        s, ignorados = sanitizar(a.entrada, a.saida, termos)
    except (fc.ErroFluxo, OSError, ValueError, zipfile.BadZipFile) as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2
    for tipo, n in sorted(s.contagem.items()):
        print(f"{tipo}: {n} valor(es) trocado(s)")
    if ignorados:
        print(f"Binários não copiados: {', '.join(ignorados)}")
    if a.mapa:
        pathlib.Path(a.mapa).write_text(json.dumps(s.mapa, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
        print(f"Mapa gravado em {a.mapa}: tem dados reais, mantenha fora do Git.")
    print(f"Cópia anonimizada em: {a.saida}. Confira antes de compartilhar.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
