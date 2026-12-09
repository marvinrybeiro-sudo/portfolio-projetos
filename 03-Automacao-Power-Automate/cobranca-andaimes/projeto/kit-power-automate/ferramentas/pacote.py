"""Extrai e monta pacotes .zip de fluxos fora de solução. Offline; não toca no serviço.

Uso:
    python -I ferramentas/pacote.py info <pacote.zip | pasta>
    python -I ferramentas/pacote.py extrair <pacote.zip> <pasta-nova>
    python -I ferramentas/pacote.py empacotar <pasta-do-pacote> <saida.zip> [--definicao novo.json] [--forcar]

`empacotar` copia o pacote original e pode trocar só a definição (mantém manifesto e conexões). Recusa sobrescrever e
recusa montar se a revisão (flowlint) achar ERRO, salvo --forcar. A importação é feita por você: My flows > Import >
Import Package (Legacy). Prefira "Create as New" em teste. Montar o .zip não prova que o serviço vai aceitar.
"""
import argparse
import json
import pathlib
import re
import sys
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow_core as fc  # noqa: E402
import flowlint  # noqa: E402

RE_DEF = re.compile(r"^Microsoft\.Flow/flows/[^/]+/definition\.json$")


def extrair(pacote, destino):
    destino = pathlib.Path(destino)
    if destino.exists() and any(destino.iterdir()):
        raise fc.ErroFluxo(f"a pasta já existe e não está vazia: {destino}")
    raiz = destino.resolve()
    with zipfile.ZipFile(pacote) as z:
        for nome in z.namelist():
            normal = nome.replace("\\", "/")
            if normal.endswith("/"):
                continue
            alvo = (raiz / normal).resolve()
            if raiz != alvo and raiz not in alvo.parents:
                raise fc.ErroFluxo(f"caminho inseguro no .zip: {nome}")
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_bytes(z.read(nome))
    return raiz


def _conexoes_do_mapa(pasta_fluxo):
    arq = pasta_fluxo / "connectionsMap.json"
    if not arq.is_file():
        return set()
    return set(json.loads(arq.read_text(encoding="utf-8-sig")))


def validar_pasta(pasta):
    pasta = pathlib.Path(pasta)
    faltam = [n for n in ("manifest.json", "Microsoft.Flow/flows/manifest.json") if not (pasta / n).is_file()]
    defs = sorted(pasta.glob("Microsoft.Flow/flows/*/definition.json"))
    if faltam or not defs:
        raise fc.ErroFluxo("a pasta não tem a estrutura de pacote; faltam: " + (", ".join(faltam) or "definition.json"))
    if len(defs) > 1:
        raise fc.ErroFluxo("o pacote tem mais de um fluxo; este comando trata um por vez")
    return defs[0]


def montar(pasta, saida, nova_definicao=None, forcar=False):
    pasta, saida = pathlib.Path(pasta), pathlib.Path(saida)
    if saida.exists():
        raise fc.ErroFluxo(f"já existe, não sobrescrevo: {saida}")
    arq_def = validar_pasta(pasta)
    bruto = json.loads(arq_def.read_text(encoding="utf-8-sig"))
    if nova_definicao:
        novo = json.loads(pathlib.Path(nova_definicao).read_text(encoding="utf-8-sig"))
        if isinstance(novo.get("properties"), dict) and isinstance(novo["properties"].get("definition"), dict):
            novo = novo["properties"]["definition"]
        if "actions" not in novo or "triggers" not in novo:
            raise fc.ErroFluxo(f"{nova_definicao}: não tem triggers e actions")
        bruto["properties"]["definition"] = novo
    props = bruto.get("properties") or {}
    fluxo = fc.Fluxo(props.get("displayName", ""), props.get("definition") or {}, props, props.get("connectionReferences") or {}, {}, str(arq_def))
    achados = flowlint.revisar(fluxo)
    erros = [a for a in achados if a.nivel == "ERRO"]
    if erros and not forcar:
        raise fc.ErroFluxo("a revisão achou ERRO: " + "; ".join(f"{a.id} {a.local}" for a in erros))
    mapa = _conexoes_do_mapa(arq_def.parent)
    if mapa:
        usados = {fc.host(n.acao).get("connectionName") for n in fc.percorrer(fluxo.acoes)} - {None}
        fora = sorted(usados - mapa)
        if fora:
            raise fc.ErroFluxo("conexões novas sem mapeamento no pacote: " + ", ".join(fora) + ". Crie a ação no designer e exporte de novo.")
    saida.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for arq in sorted(p for p in pasta.rglob("*") if p.is_file()):
            rel = arq.relative_to(pasta).as_posix()
            if RE_DEF.match(rel):
                z.writestr(rel, json.dumps(bruto, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
            else:
                z.write(arq, rel)
    return saida, achados


def info(entrada):
    for f in fc.carregar_todos(entrada):
        nos = list(fc.percorrer(f.acoes))
        e, a, i = flowlint.contar(flowlint.revisar(f))
        print(f"Fluxo: {f.nome}\n  gatilhos: {', '.join(f.gatilhos) or '—'}\n  ações: {len(nos)}\n  conexões: {', '.join(f.conexoes) or '—'}\n  revisão: {e} ERRO · {a} AVISO · {i} INFO")


def main():
    fc.preparar_console()
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("info")
    p.add_argument("entrada")
    p = sub.add_parser("extrair")
    p.add_argument("pacote")
    p.add_argument("destino")
    p = sub.add_parser("empacotar")
    p.add_argument("pasta")
    p.add_argument("saida")
    p.add_argument("--definicao")
    p.add_argument("--forcar", action="store_true")
    a = ap.parse_args()
    try:
        if a.cmd == "info":
            info(a.entrada)
        elif a.cmd == "extrair":
            print(f"extraído em: {extrair(a.pacote, a.destino)}")
        else:
            saida, achados = montar(a.pasta, a.saida, a.definicao, a.forcar)
            e, av, i = flowlint.contar(achados)
            print(f"montado: {saida}\nrevisão: {e} ERRO · {av} AVISO · {i} INFO\nImporte primeiro como fluxo novo, em teste. O serviço ainda pode recusar.")
    except (fc.ErroFluxo, OSError, ValueError, zipfile.BadZipFile) as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
