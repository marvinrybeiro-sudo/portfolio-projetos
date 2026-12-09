"""Gancho PostToolUse do Claude Code: revisa o fluxo sempre que um agente grava fluxos/**/definition.json.

Lê o JSON do evento na entrada padrão. Com ERRO, sai com código 2 e o achado volta para o agente corrigir.
Outros arquivos, ou evento ilegível, são ignorados sem bloquear.
"""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow_core as fc  # noqa: E402
import flowlint  # noqa: E402

ALVO = re.compile(r"(^|[\\/])fluxos[\\/].*[\\/]definition\.json$", re.IGNORECASE)


def main():
    fc.preparar_console()
    try:
        evento = json.load(sys.stdin)
        caminho = (evento.get("tool_input") or {}).get("file_path", "")
    except (ValueError, AttributeError):
        return 0
    if not caminho or not ALVO.search(caminho) or not pathlib.Path(caminho).is_file():
        return 0
    try:
        achados = flowlint.revisar(fc.carregar(caminho))
    except fc.ErroFluxo as e:
        print(f"flowlint: {e}", file=sys.stderr)
        return 2
    erros = [a for a in achados if a.nivel == "ERRO"]
    e, av, i = flowlint.contar(achados)
    if erros:
        print(f"flowlint em {caminho}: {e} ERRO. Corrija antes de seguir:", file=sys.stderr)
        for a in erros:
            print(f"  {a.id} {a.local}: {a.mensagem} → {a.correcao}", file=sys.stderr)
        return 2
    print(f"flowlint: 0 ERRO · {av} AVISO · {i} INFO")
    return 0


if __name__ == "__main__":
    sys.exit(main())
