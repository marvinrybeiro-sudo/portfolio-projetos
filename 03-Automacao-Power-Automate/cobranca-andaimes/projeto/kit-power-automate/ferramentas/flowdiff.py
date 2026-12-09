"""Compara dois fluxos pelo significado, ignorando IDs de metadados e a ordem das chaves. Offline.

Uso:  python -I ferramentas/flowdiff.py <antes> <depois> [--valores]
Entradas: pacote .zip, pasta ou definition.json. `--valores` mostra o conteúdo alterado (pode ter dados internos).
Saída: 0 = iguais · 1 = diferentes · 2 = erro. Serve para detectar edição feita no designer (drift) e para revisar mudanças.
"""
import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow_core as fc  # noqa: E402

RUIDO = {"metadata", "evaluatedRecurrence"}
FILHOS = {"actions", "else", "cases", "default"}


def _limpar(valor):
    if isinstance(valor, dict):
        return {k: _limpar(v) for k, v in valor.items() if k not in RUIDO}
    if isinstance(valor, list):
        return [_limpar(v) for v in valor]
    return valor


def achatar(fluxo):
    saida = {}
    for nome, g in fluxo.gatilhos.items():
        saida[f"[gatilho] {nome}"] = _limpar(g)
    for no in fc.percorrer(fluxo.acoes):
        saida[no.caminho] = _limpar({k: v for k, v in no.acao.items() if k not in FILHOS})
    return saida


def _difs(a, b, caminho=""):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            atual = f"{caminho}/{k}" if caminho else k
            if k not in a:
                yield atual, None, b[k]
            elif k not in b:
                yield atual, a[k], None
            else:
                yield from _difs(a[k], b[k], atual)
    elif a != b:
        yield caminho, a, b


def comparar(antes, depois):
    x, y = achatar(antes), achatar(depois)
    return {
        "adicionadas": sorted(set(y) - set(x)),
        "removidas": sorted(set(x) - set(y)),
        "alteradas": {n: list(_difs(x[n], y[n])) for n in sorted(set(x) & set(y)) if x[n] != y[n]},
        "conexoes": sorted(set(antes.conexoes) ^ set(depois.conexoes)),
    }


def tem_diferenca(r):
    return any(r[k] for k in ("adicionadas", "removidas", "alteradas", "conexoes"))


def main():
    fc.preparar_console()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("antes")
    ap.add_argument("depois")
    ap.add_argument("--valores", action="store_true")
    a = ap.parse_args()
    try:
        r = comparar(fc.carregar(a.antes), fc.carregar(a.depois))
    except (fc.ErroFluxo, OSError) as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2
    if not tem_diferenca(r):
        print("Sem diferenças de significado.")
        return 0
    for rotulo, chave in (("Adicionadas", "adicionadas"), ("Removidas", "removidas")):
        if r[chave]:
            print(f"{rotulo} ({len(r[chave])}):")
            for n in r[chave]:
                print(f"  {n}")
    if r["conexoes"]:
        print("Conexões diferentes: " + ", ".join(r["conexoes"]))
    if r["alteradas"]:
        print(f"Alteradas ({len(r['alteradas'])}):")
        for nome, difs in r["alteradas"].items():
            print(f"  {nome}")
            for caminho, antes, depois in difs:
                if a.valores:
                    print(f"    {caminho}\n      - {json.dumps(antes, ensure_ascii=False)}\n      + {json.dumps(depois, ensure_ascii=False)}")
                else:
                    print(f"    {caminho}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
