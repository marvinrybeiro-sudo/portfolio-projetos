"""Valida os JSONs do relatório PBIP contra os schemas públicos do Fabric (PBIR).

O gerador grava "$schema" 2.14.0 do visualContainer, versão que ainda NÃO está publicada em
developer.microsoft.com (404 em 23/11/2026). Este script troca a URL, só na memória, pela última
publicada (2.13.0) e valida a estrutura — as propriedades usadas aqui não mudam entre as duas.
Os schemas são baixados uma vez e guardados em %TEMP%/pbir_schemas (ou /tmp).

Uso (depois de gerar as páginas):
    python -I deneb/validar_pbir.py [pasta-do-projeto]     (padrão: pbip-dual)
Requer: pip install jsonschema
"""
import json
import os
import pathlib
import sys
import tempfile
import urllib.parse
import urllib.request
import warnings

warnings.filterwarnings("ignore", category=DeprecationWarning)

BASE = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"
VISUAL_PUBLICADO = BASE + "visualContainer/2.13.0/schema.json"
PAGINA = BASE + "page/2.1.0/schema.json"
PAGINAS = BASE + "pagesMetadata/1.1.0/schema.json"
CACHE = pathlib.Path(tempfile.gettempdir()) / "pbir_schemas"

RAIZ = pathlib.Path(__file__).resolve().parent.parent
_projeto = sys.argv[1] if len(sys.argv) > 1 else "pbip-dual"
PROJETO = pathlib.Path(_projeto) if pathlib.Path(_projeto).is_absolute() else RAIZ / _projeto


def baixa(url):
    caminho = CACHE / urllib.parse.urlparse(url).path.lstrip("/")
    if not caminho.exists():
        caminho.parent.mkdir(parents=True, exist_ok=True)
        print("baixando", url)
        with urllib.request.urlopen(url, timeout=60) as r:
            caminho.write_bytes(r.read())
    return json.loads(caminho.read_text(encoding="utf-8"))


def coleta_refs(schema, url, vistos):
    """Baixa o schema e todos os $ref relativos (recursivo)."""
    if url in vistos:
        return
    vistos[url] = schema
    stack = [schema]
    while stack:
        doc = stack.pop()
        if isinstance(doc, dict):
            for k, v in doc.items():
                if k == "$ref" and isinstance(v, str) and not v.startswith("#"):
                    alvo = urllib.parse.urljoin(url, v.split("#")[0])
                    if alvo not in vistos:
                        sub = baixa(alvo)
                        vistos[alvo] = sub
                        stack.append(sub)
                else:
                    stack.append(v)
        elif isinstance(doc, list):
            stack.extend(doc)


def main():
    try:
        import jsonschema
        from jsonschema import Draft202012Validator
    except ImportError:
        sys.exit("Instale o jsonschema: python -m pip install jsonschema")

    registro = {}
    for url in (VISUAL_PUBLICADO, PAGINA, PAGINAS):
        coleta_refs(baixa(url), url, registro)

    def valida(arquivo, url_schema):
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        if "$schema" in dados:
            dados = dict(dados, **{"$schema": url_schema})
        schema = registro[url_schema]
        from jsonschema import RefResolver
        erros = sorted(Draft202012Validator(schema, resolver=RefResolver(url_schema, schema, store=registro)).iter_errors(dados),
                       key=lambda e: list(e.path))
        for e in erros:
            print(f"  ERRO {arquivo.relative_to(PROJETO)} {'/'.join(map(str, e.path))}: {e.message[:300]}")
        return len(erros)

    rel = PROJETO / "Central de Balan\u00e7as.Report"
    total = 0
    paginas = rel / "definition" / "pages" / "pages.json"
    total += valida(paginas, PAGINAS)
    for page in sorted((rel / "definition" / "pages").glob("*/page.json")):
        total += valida(page, PAGINA)
    visuais = sorted((rel / "definition" / "pages").glob("*/visuals/*/visual.json"))
    for v in visuais:
        total += valida(v, VISUAL_PUBLICADO)
    print(f"{len(visuais)} visuais, {len(list((rel / 'definition' / 'pages').glob('*/page.json')))} páginas, "
          f"{total} erro(s) de schema.")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
