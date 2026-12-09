"""Gancho PreToolUse do Claude Code: pede confirmação antes de qualquer ação do FlowAgent que possa mudar o serviço.

Só operações claramente de leitura e validação passam direto; o resto, inclusive ferramenta desconhecida, pede confirmação.
Evento ilegível também pede confirmação.
"""
import json
import re
import sys

LEITURA = re.compile(r"(?i)^(list|get|validate|preflight|whoami|doctor|resolve|search|describe|diagnose|microsoft_docs|microsoft_code)")


def pedir(motivo):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "ask",
        "permissionDecisionReason": motivo,
    }}, ensure_ascii=False))


def main():
    try:
        nome = json.load(sys.stdin).get("tool_name", "")
    except (ValueError, AttributeError):
        pedir("Evento ilegível: confirme a ação no Power Automate.")
        return 0
    operacao = nome.rsplit("__", 1)[-1]
    if not LEITURA.match(operacao):
        pedir(f"'{operacao}' pode alterar o Power Automate (Artigo VII). Confirme o ambiente e o fluxo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
