"""Confere o que está instalado no PC para rodar o fluxo do kit. Só leitura, sem rede, só stdlib.

Uso:  python -I verificar-ambiente.py [--pasta CAMINHO_DO_PROJETO]
Saída: [OK] pronto · [FALTA] obrigatório ausente · [OPCIONAL] recomendado/opcional ausente · [?] confirmar à mão.
Código de saída 1 se faltar algo obrigatório.
"""
import argparse
import glob
import importlib.util
import os
import platform
import shutil
import subprocess
import sys

resultados = []


def registra(nivel, nome, detalhe=""):
    resultados.append((nivel, nome, detalhe))


def versao(cmd):
    try:
        saida = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        return (saida.stdout or saida.stderr).strip().splitlines()[0]
    except Exception:
        return ""


def power_bi_desktop():
    if platform.system() != "Windows":
        return None
    try:
        import winreg
        for raiz, caminho in (
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        ):
            try:
                chave = winreg.OpenKey(raiz, caminho)
            except OSError:
                continue
            for i in range(winreg.QueryInfoKey(chave)[0]):
                try:
                    sub = winreg.OpenKey(chave, winreg.EnumKey(chave, i))
                    nome = winreg.QueryValueEx(sub, "DisplayName")[0]
                    if "Power BI Desktop" in nome:
                        try:
                            return nome + " " + winreg.QueryValueEx(sub, "DisplayVersion")[0]
                        except OSError:
                            return nome
                except OSError:
                    continue
    except ImportError:
        pass
    # Versão da Microsoft Store
    ps = versao(["powershell", "-NoProfile", "-Command",
                 "(Get-AppxPackage -Name Microsoft.MicrosoftPowerBIDesktop).Version"])
    return ("Power BI Desktop (Store) " + ps) if ps and "." in ps else None


def verifica(pasta):
    # --- Obrigatórios ---
    py = sys.version_info
    if py >= (3, 8):
        registra("OK", "Python 3.8+", platform.python_version())
    else:
        registra("FALTA", "Python 3.8+", f"encontrado {platform.python_version()}")

    git = shutil.which("git")
    registra("OK" if git else "FALTA", "Git", versao(["git", "--version"]) if git else "instalar Git for Windows")

    pbi = power_bi_desktop()
    if platform.system() != "Windows":
        registra("FALTA", "Windows (Power BI Desktop só roda em Windows)", platform.system())
    elif pbi:
        registra("OK", "Power BI Desktop", pbi)
    else:
        registra("FALTA", "Power BI Desktop", "não encontrado (instalar pela Microsoft Store ou pelo instalador)")

    claude = shutil.which("claude")
    ext = glob.glob(os.path.join(os.path.expanduser("~"), ".vscode", "extensions", "anthropic.claude-code*"))
    if claude:
        registra("OK", "Claude Code (CLI)", versao(["claude", "--version"]))
    elif ext:
        registra("OK", "Claude Code (extensão do VS Code)", os.path.basename(ext[0]))
    else:
        registra("FALTA", "Claude Code (CLI ou extensão do VS Code)", "instalar e entrar com a conta")

    # --- Recomendados / opcionais ---
    code = shutil.which("code")
    registra("OK" if code else "OPCIONAL", "VS Code", "no PATH" if code else "recomendado como editor")
    gh = shutil.which("gh")
    registra("OK" if gh else "OPCIONAL", "GitHub CLI (gh)", versao(["gh", "--version"]) if gh else "só para criar/enviar repositório")
    node = shutil.which("node")
    registra("OK" if node else "OPCIONAL", "Node.js", versao(["node", "--version"]) if node else "não é necessário para o fluxo")
    registra("OK" if importlib.util.find_spec("vl_convert") else "OPCIONAL",
             "vl-convert-python", "testa specs Vega/Deneb fora do Power BI (pip install vl-convert-python)")
    for mod, pacote in (("pptx", "python-pptx"), ("docx", "python-docx"), ("fitz", "pymupdf"), ("jsonschema", "jsonschema")):
        registra("OK" if importlib.util.find_spec(mod) else "OPCIONAL", pacote, "só para gerar modelos Office/PDF do design system")

    # --- Pasta do projeto ---
    registra("?", "Power BI Desktop: recursos em versão prévia",
             "Arquivo › Opções › Recursos de versão prévia: ativar Projeto do Power BI (.pbip), TMDL e PBIR")
    registra("?", "Visual Deneb", "Inserir › Mais visuais › AppSource; a política do tenant pode bloquear (falar com a TI)")
    registra("?", "Acesso à planilha fonte e ao workspace",
             "abrir a planilha no SharePoint; para publicar, licença Pro/PPU ou capacidade Premium/Fabric")
    if pasta:
        pasta = os.path.abspath(pasta)
        maior = max((len(os.path.join(r, f)) for r, _, fs in os.walk(pasta) for f in fs), default=len(pasta))
        registra("OK" if maior < 240 else "FALTA", "Caminhos curtos (limite 260 do Power BI)",
                 f"maior caminho em {pasta}: {maior} caracteres")
        if "onedrive" in pasta.lower():
            registra("OPCIONAL", "Pasta dentro do OneDrive", "prefira uma cópia de trabalho fora do OneDrive (caminho longo + sincronização)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pasta", help="pasta do projeto para checar o tamanho dos caminhos")
    args = ap.parse_args()
    verifica(args.pasta)
    falta = 0
    for nivel, nome, detalhe in resultados:
        print(f"[{nivel:8}] {nome}" + (f" — {detalhe}" if detalhe else ""))
        falta += nivel == "FALTA"
    print()
    print("Tudo que é obrigatório está instalado." if not falta else f"{falta} item(ns) obrigatório(s) faltando.")
    print("Itens [?] não dá para checar por script: veja metodologia/checklist-instalacao.md.")
    sys.exit(1 if falta else 0)


if __name__ == "__main__":
    main()
