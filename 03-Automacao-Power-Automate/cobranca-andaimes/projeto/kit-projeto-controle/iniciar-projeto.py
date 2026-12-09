"""Cria um projeto novo de controle (Power BI + planilha/SharePoint + Deneb) a partir deste kit.

Uso (na pasta do kit):
    python -I iniciar-projeto.py --nome "Meu Projeto" --destino C:\\Projetos --marca empresax --git
Sem argumentos, pergunta o que faltar. Só biblioteca padrão.

Opções:
    --nome         nome do projeto (aparece nos documentos e no tema)
    --destino      pasta onde a pasta do projeto será criada (padrão: pasta atual)
    --pasta        nome da pasta do projeto (padrão: nome sem acentos e espaços). Mantenha CURTA: limite de 260 caracteres
    --marca        empresax | nenhuma (padrão: nenhuma). empresax instala design system, tema, logo e skill da marca
    --cliente      cliente/marca citado nos textos (padrão: EMPRESAX se --marca empresax; senão pergunta/“o cliente”)
    --data         data de início dd/mm/aaaa (padrão: hoje)
    --git          roda `git init -b main` no projeto (sem commit)
    --sem-memoria  não instala as memórias semente do Claude Code
    --claude-home  pasta .claude do usuário (padrão: ~/.claude) — usada para instalar as memórias
"""
import argparse
import datetime as dt
import os
import pathlib
import re
import shutil
import subprocess
import sys
import unicodedata

KIT = pathlib.Path(__file__).resolve().parent
IGNORAR = {"iniciar-projeto.py", "CLAUDE.md.tmpl", "marca-empresax", "__pycache__", "LEIA-ME.md"}
EXT_TEXTO = {".md", ".tmpl", ".txt", ".html", ".css", ".js", ".json"}
SEM_SUBSTITUIR = {"referencia-gerador", "memoria-semente"}  # pastas copiadas como estão


def sem_acentos(t):
    return "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))


def slug(nome):
    s = re.sub(r"[^A-Za-z0-9]+", "-", sem_acentos(nome)).strip("-")
    return s or "projeto"


def nome_em_2_linhas(nome):
    palavras = nome.split()
    if len(palavras) < 2:
        return nome
    melhor = min(range(1, len(palavras)),
                 key=lambda i: abs(len(" ".join(palavras[:i])) - len(" ".join(palavras[i:]))))
    return " ".join(palavras[:melhor]) + " / " + " ".join(palavras[melhor:])


def perguntar(texto, padrao=None):
    if not sys.stdin.isatty():
        if padrao is None:
            sys.exit(f"Falta informar: {texto} (use os argumentos; veja --help no cabeçalho do script)")
        return padrao
    try:
        r = input(f"{texto}" + (f" [{padrao}]" if padrao else "") + ": ").strip()
    except EOFError:
        if padrao is None:
            sys.exit(f"Falta informar: {texto} (use os argumentos)")
        return padrao
    return r or padrao or perguntar(texto, padrao)


def copiar_arvore(origem, destino):
    for item in sorted(origem.iterdir()):
        if item.name in IGNORAR or item.name.endswith(".zip"):
            continue
        alvo = destino / item.name
        if item.is_dir():
            alvo.mkdir(exist_ok=True)
            copiar_arvore(item, alvo)
        else:
            shutil.copyfile(item, alvo)


def sobrepor_marca(marca_dir, destino):
    for item in marca_dir.rglob("*"):
        if item.is_file():
            alvo = destino / item.relative_to(marca_dir)
            alvo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(item, alvo)


def substituir(destino, valores):
    n = 0
    for arq in destino.rglob("*"):
        if not arq.is_file() or arq.suffix.lower() not in EXT_TEXTO:
            continue
        if any(p in SEM_SUBSTITUIR for p in arq.relative_to(destino).parts):
            continue
        texto = arq.read_text(encoding="utf-8")
        novo = texto
        for k, v in valores.items():
            novo = novo.replace("{{" + k + "}}", v)
        if novo != texto:
            arq.write_text(novo, encoding="utf-8", newline="\n")
            n += 1
    return n


def sobrou_placeholder(destino):
    achados = []
    for arq in destino.rglob("*"):
        if arq.is_file() and arq.suffix.lower() in EXT_TEXTO | {".py"}:
            if any(p in SEM_SUBSTITUIR for p in arq.relative_to(destino).parts):
                continue
            if "{{" in arq.read_text(encoding="utf-8", errors="replace"):
                achados.append(arq)
    return achados


A_CRIAR = ("deneb/", "historico/", "dados-locais/", "prototipos/<", "qualidade/relatorios/", "qualidade/snapshots/",
           "_backup/", "decisoes/ADR-00", "portfolio/", "<", "templates/assets/", "docs/")


def checar_referencias(destino):
    """Caminhos entre crases no CLAUDE.md que parecem arquivos devem existir (exceto os que o projeto vai criar)."""
    faltando = []
    texto = (destino / "CLAUDE.md").read_text(encoding="utf-8")
    for ref in sorted(set(re.findall(r"`([^`\s]+)`", texto))):
        if not re.search(r"\.(md|json|py|js|css|html|png)$|/$", ref) or ref.startswith(("http", "{")):
            continue
        if ref.startswith(A_CRIAR) or "*" in ref or "AAAA" in ref or "<" in ref:
            continue
        if "gerar_pagina" in ref or ref.endswith(".pbip") or ref.startswith(("{", "..")):
            continue
        if not (destino / ref).exists():
            faltando.append(ref)
    return faltando


def pasta_memoria(destino, claude_home):
    """Nome da pasta de projeto do Claude Code: caminho absoluto com tudo que não é letra/dígito trocado por '-'."""
    saida = []
    base = str(destino)
    variantes = [base]
    if re.match(r"^[A-Za-z]:", base):
        variantes.append(base[0].swapcase() + base[1:])
    for v in variantes:
        p = claude_home / "projects" / re.sub(r"[^A-Za-z0-9]", "-", v) / "memory"
        if p not in saida:
            saida.append(p)
    return saida


def instalar_memoria(destino, claude_home):
    origem = destino / "memoria-semente"
    instalados = []
    for pasta in pasta_memoria(destino, claude_home):
        pasta.mkdir(parents=True, exist_ok=True)
        indice = pasta / "MEMORY.md"
        linhas_existentes = indice.read_text(encoding="utf-8").splitlines() if indice.exists() else []
        for arq in origem.glob("*.md"):
            if arq.name == "MEMORY.md":
                continue
            alvo = pasta / arq.name
            if not alvo.exists():
                shutil.copyfile(arq, alvo)
        novas = []
        for l in (origem / "MEMORY.md").read_text(encoding="utf-8").splitlines():
            m = re.search(r"\(([^)]+\.md)\)", l)
            if m and not any(f"({m.group(1)})" in e for e in linhas_existentes):
                novas.append(l)
        if novas:
            indice.write_text("\n".join(linhas_existentes + novas) + "\n", encoding="utf-8", newline="\n")
        instalados.append(pasta)
    return instalados


def main():
    ap = argparse.ArgumentParser(description="Cria um projeto de controle a partir do kit.")
    ap.add_argument("--nome")
    ap.add_argument("--destino")
    ap.add_argument("--pasta")
    ap.add_argument("--marca", choices=["empresax", "nenhuma"])
    ap.add_argument("--cliente")
    ap.add_argument("--data")
    ap.add_argument("--git", action="store_true")
    ap.add_argument("--sem-memoria", action="store_true")
    ap.add_argument("--claude-home")
    a = ap.parse_args()

    nome = a.nome or perguntar("Nome do projeto")
    marca = a.marca or perguntar("Marca (empresax/nenhuma)", "nenhuma")
    if marca not in ("empresax", "nenhuma"):
        sys.exit("--marca deve ser empresax ou nenhuma")
    cliente = a.cliente or ("EMPRESAX" if marca == "empresax" else perguntar("Cliente (nome citado nos textos)", "o cliente"))
    base = pathlib.Path(a.destino or os.getcwd()).resolve()
    pasta = a.pasta or slug(nome)
    destino = base / pasta
    if destino.exists() and any(destino.iterdir()):
        sys.exit(f"Destino já existe e não está vazio: {destino}")
    if len(str(destino)) > 120:
        print(f"AVISO: caminho com {len(str(destino))} caracteres. O Power BI Desktop falha acima de 260 contando as subpastas do PBIP: use uma pasta mais curta.")
    data = dt.datetime.strptime(a.data, "%d/%m/%Y").date() if a.data else dt.date.today()

    destino.mkdir(parents=True, exist_ok=True)
    copiar_arvore(KIT, destino)
    if marca == "empresax":
        sobrepor_marca(KIT / "marca-empresax", destino)
    # LEIA-ME do kit vai para metodologia/ (o projeto tem o CLAUDE.md como porta de entrada)
    shutil.copyfile(KIT / "LEIA-ME.md", destino / "metodologia" / "LEIA-ME-kit.md")

    valores = {
        "NOME_PROJETO": nome,
        "NOME_EM_2_LINHAS": nome_em_2_linhas(nome),
        "DATA_INICIO": data.strftime("%d/%m/%Y"),
        "DATA_ISO": data.isoformat(),
        "MARCA": "EMPRESAX (design system em templates/design-system.md)" if marca == "empresax" else "sem marca definida (preencher templates/design-system.md)",
        "CLIENTE": cliente,
        "PASTA_PROJETO": str(destino),
        "SLUG": slug(nome),
    }
    (destino / "CLAUDE.md").write_text((KIT / "CLAUDE.md.tmpl").read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
    n = substituir(destino, valores)

    for d in ["_backup", "prototipos", "deneb", "historico", "dados-locais", "decisoes",
              "qualidade/scripts", "qualidade/regras", "qualidade/snapshots", "qualidade/relatorios",
              "portfolio/docs", "portfolio/linkedin", "portfolio/newsletter"]:
        (destino / d).mkdir(parents=True, exist_ok=True)
    for d in ["_backup", "historico", "dados-locais", "deneb", "qualidade/snapshots", "qualidade/relatorios",
              "portfolio/docs", "portfolio/linkedin", "portfolio/newsletter"]:
        (destino / d / ".gitkeep").write_text("", encoding="utf-8")
    # protótipos com dados fictícios do modelo continuam versionáveis
    gi = destino / ".gitignore"
    gi.write_text(gi.read_text(encoding="utf-8") + "!prototipos/_modelo/dados.js\n", encoding="utf-8", newline="\n")

    problemas = sobrou_placeholder(destino)
    faltando = checar_referencias(destino)

    if a.git:
        r = subprocess.run(["git", "init", "-b", "main"], cwd=destino, capture_output=True, text=True)
        print("git init:", "ok" if r.returncode == 0 else r.stderr.strip())

    print(f"\nProjeto criado em: {destino}\n  arquivos com placeholders substituídos: {n}")
    if problemas:
        print("  ATENÇÃO — sobraram '{{' em:", *[str(p.relative_to(destino)) for p in problemas], sep="\n    ")
    if faltando:
        print("  ATENÇÃO — o CLAUDE.md cita arquivos que não existem:", *faltando, sep="\n    ")
    if not a.sem_memoria:
        home = pathlib.Path(a.claude_home) if a.claude_home else pathlib.Path.home() / ".claude"
        try:
            for p in instalar_memoria(destino, home):
                print(f"  memórias semente instaladas em: {p}")
            print("  Confira no Claude Code (abra o projeto e use /memory). Se o nome da pasta de projeto do seu Claude Code for outro,\n"
                  f"  copie os arquivos de {destino / 'memoria-semente'} para a pasta 'memory' correspondente em {home / 'projects'}.")
        except OSError as e:
            print(f"  Não consegui instalar as memórias ({e}). Copie {destino / 'memoria-semente'} para a pasta 'memory' do projeto em {home / 'projects'}.")
    print("\nPróximos passos:\n"
          f"  1. Abra a pasta no VS Code / Claude Code:  {destino}\n"
          "  2. Preencha 'Contexto do projeto' no CLAUDE.md e peça: \"use o especialista-discovery para preencher o dashboard-brief\"\n"
          "  3. Coloque as planilhas de análise em dados-locais/ (fora do Git) e ajuste qualidade/config.json\n"
          "  4. Siga metodologia/ordem-de-trabalho-tipica.md\n")
    if marca == "empresax":
        print("  Marca EMPRESAX: nome de área/traço divergentes do manual precisam de aval da Comunicação antes de publicar (ver templates/design-system.md).")


if __name__ == "__main__":
    main()
