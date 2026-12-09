"""Confere o que está instalado para rodar o kit. Só leitura, sem rede, só biblioteca padrão.

Uso:  python -I verificar-ambiente.py
Saída: [OK] pronto · [FALTA] obrigatório ausente · [OPCIONAL] de um nível que você pode não usar · [?] confirmar à mão.
Código de saída 1 se faltar algo do Nível 0.
"""
import glob
import os
import platform
import re
import shutil
import subprocess
import sys

resultados = []


def registra(nivel, nome, detalhe=""):
    resultados.append((nivel, nome, detalhe))


def versao(cmd):
    caminho = shutil.which(cmd[0])
    if not caminho:
        return ""
    try:
        # .cmd e .bat no Windows precisam do interpretador de comandos
        usar_shell = caminho.lower().endswith((".cmd", ".bat"))
        r = subprocess.run([caminho] + cmd[1:], capture_output=True, text=True, timeout=30, shell=usar_shell)
        linhas = (r.stdout or r.stderr or "").strip().splitlines()
        return linhas[0] if linhas else "(sem versão informada)"
    except (OSError, subprocess.SubprocessError):
        return "(não consegui ler a versão)"


def verifica():
    # Nível 0
    if sys.version_info >= (3, 10):
        registra("OK", "Python 3.10+", platform.python_version())
    else:
        registra("FALTA", "Python 3.10+", f"encontrado {platform.python_version()}")
    git = shutil.which("git")
    registra("OK" if git else "FALTA", "Git", versao(["git", "--version"]) if git else "instale o Git for Windows")
    claude = shutil.which("claude")
    extensao = glob.glob(os.path.join(os.path.expanduser("~"), ".vscode", "extensions", "anthropic.claude-code*"))
    if claude:
        registra("OK", "Claude Code (CLI)", versao(["claude", "--version"]))
    elif extensao:
        registra("OK", "Claude Code (extensão do VS Code)", os.path.basename(extensao[0]))
    else:
        registra("FALTA", "Claude Code", "instale a extensão do VS Code ou o CLI")
    code = shutil.which("code")
    registra("OK" if code else "OPCIONAL", "VS Code", "no PATH" if code else "recomendado como editor")

    # Nível 1
    node = shutil.which("node")
    if node:
        v = versao(["node", "--version"])
        m = re.search(r"v(\d+)", v)
        registra("OK" if m and int(m.group(1)) >= 18 else "OPCIONAL", "Nível 1: Node.js 18+", v)
    else:
        registra("OPCIONAL", "Nível 1: Node.js 18+", "só para o plugin oficial")
    az = shutil.which("az")
    registra("OK" if az else "OPCIONAL", "Nível 1: Azure CLI", versao(["az", "--version"]) if az else "só para o plugin oficial; depois, `az login`")

    # Nível 2
    pac = shutil.which("pac")
    registra("OK" if pac else "OPCIONAL", "Nível 2: Power Platform CLI (pac)", "encontrado" if pac else "só para soluções; ver metodologia/checklist-instalacao.md")
    dotnet = shutil.which("dotnet")
    registra("OK" if dotnet else "OPCIONAL", "Nível 2: .NET SDK", versao(["dotnet", "--version"]) if dotnet else "usado para instalar o pac")
    gh = shutil.which("gh")
    registra("OK" if gh else "OPCIONAL", "GitHub CLI (gh)", versao(["gh", "--version"]) if gh else "só para criar repositório privado")

    # Não dá para checar por script
    registra("?", "Acesso ao Power Automate", "conseguir exportar um fluxo em My flows > Export > Package (.zip)")
    registra("?", "Importação de pacotes", 'se "Create in Dataverse solutions" estiver ativo, pacotes fora de solução não importam')
    registra("?", "DLP, licença do dono, telemetria e Azure CLI", "confirmar com a TI (metodologia/checklist-instalacao.md)")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    verifica()
    falta = 0
    for nivel, nome, detalhe in resultados:
        print(f"[{nivel:8}] {nome}" + (f" — {detalhe}" if detalhe else ""))
        falta += nivel == "FALTA"
    print()
    print("Nível 0 pronto: dá para usar o kit." if not falta else f"{falta} item(ns) do Nível 0 faltando.")
    print("Itens [?] não dá para checar por script.")
    sys.exit(1 if falta else 0)


if __name__ == "__main__":
    main()
