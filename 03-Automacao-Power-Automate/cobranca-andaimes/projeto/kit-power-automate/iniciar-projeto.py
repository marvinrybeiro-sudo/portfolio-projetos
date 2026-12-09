"""Cria um projeto novo de automação no Power Automate a partir deste kit.

Uso (na pasta do kit):
    python -I iniciar-projeto.py --nome "Meu Fluxo" --destino C:\\Projetos [--importar pacote.zip] [--git]
Sem argumentos, pergunta o que faltar. Só biblioteca padrão. Sem rede, sem commit, sem acesso ao Power Automate.

Opções:
    --nome         nome do projeto (aparece nos documentos)
    --destino      pasta onde a pasta do projeto será criada (padrão: pasta atual)
    --pasta        nome da pasta do projeto (padrão: nome sem acentos e espaços)
    --cliente      cliente citado nos textos (padrão: "o cliente")
    --data         data de início dd/mm/aaaa (padrão: hoje)
    --importar     pacote .zip ou pasta de um fluxo existente: copia para exports/, extrai em fluxos/ e revisa
    --git          roda `git init -b main` no projeto (sem commit)
    --sem-memoria  não instala as memórias semente do Claude Code
    --claude-home  pasta .claude do usuário (padrão: ~/.claude)
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import unicodedata

KIT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(KIT / "ferramentas"))

IGNORAR = {"iniciar-projeto.py", "CLAUDE.md.tmpl", "__pycache__", "LEIA-ME.md"}
EXT_TEXTO = {".md", ".tmpl", ".txt", ".html", ".css", ".js", ".json"}
SEM_SUBSTITUIR = {"ferramentas", "padroes", "memoria-semente"}
PASTAS_VAZIAS = ["_backup", "historico", "dados-locais", "exports", "saida", "fluxos",
                 "qualidade/relatorios", "qualidade/snapshots"]


def sem_acentos(t):
    return "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))


def slug(nome):
    return re.sub(r"[^A-Za-z0-9]+", "-", sem_acentos(nome)).strip("-") or "projeto"


def perguntar(texto, padrao=None):
    if not sys.stdin.isatty():
        if padrao is None:
            sys.exit(f"Falta informar: {texto} (veja as opções no cabeçalho do script)")
        return padrao
    try:
        resposta = input(f"{texto}" + (f" [{padrao}]" if padrao else "") + ": ").strip()
    except EOFError:
        if padrao is None:
            sys.exit(f"Falta informar: {texto}")
        return padrao
    return resposta or padrao or perguntar(texto, padrao)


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


def sobrou_marcador(destino):
    achados = []
    for arq in destino.rglob("*"):
        if arq.is_file() and arq.suffix.lower() in EXT_TEXTO:
            if any(p in SEM_SUBSTITUIR for p in arq.relative_to(destino).parts):
                continue
            if "{{" in arq.read_text(encoding="utf-8", errors="replace"):
                achados.append(arq)
    return achados


A_CRIAR = ("historico/", "dados-locais/", "previas/<", "qualidade/relatorios/", "_backup/", "decisoes/ADR-00", "fluxos/", "<", "saida/", "exports/")


def checar_referencias(destino):
    """Caminhos entre crases no CLAUDE.md e no guia que parecem arquivos devem existir."""
    faltando = []
    for nome in ("CLAUDE.md", "01-guia-mestre.md"):
        texto = (destino / nome).read_text(encoding="utf-8")
        for ref in sorted(set(re.findall(r"`([^`\s]+)`", texto))):
            if not re.search(r"\.(md|json|py|html)$|/$", ref) or ref.startswith(("http", "{")):
                continue
            if ref.startswith(A_CRIAR) or "*" in ref or "AAAA" in ref or "<" in ref:
                continue
            if "/" not in ref and ref.endswith(".py"):  # nome curto de ferramenta, em ferramentas/
                continue
            if not (destino / ref).exists():
                faltando.append(f"{nome}: {ref}")
    return faltando


def pasta_memoria(destino, claude_home):
    """Pasta de projeto do Claude Code: caminho absoluto com tudo que não é letra/dígito trocado por '-'."""
    base = str(destino)
    variantes = [base]
    if re.match(r"^[A-Za-z]:", base):
        variantes.append(base[0].swapcase() + base[1:])
    saida = []
    for v in variantes:
        p = claude_home / "projects" / re.sub(r"[^A-Za-z0-9]", "-", v) / "memory"
        if p not in saida:
            saida.append(p)
    return saida


def instalar_memoria(destino, claude_home):
    origem = destino / "memoria-semente"
    instaladas = []
    for pasta in pasta_memoria(destino, claude_home):
        pasta.mkdir(parents=True, exist_ok=True)
        indice = pasta / "MEMORY.md"
        existentes = indice.read_text(encoding="utf-8").splitlines() if indice.exists() else []
        for arq in origem.glob("*.md"):
            if arq.name != "MEMORY.md" and not (pasta / arq.name).exists():
                shutil.copyfile(arq, pasta / arq.name)
        novas = []
        for linha in (origem / "MEMORY.md").read_text(encoding="utf-8").splitlines():
            m = re.search(r"\(([^)]+\.md)\)", linha)
            if m and not any(f"({m.group(1)})" in e for e in existentes):
                novas.append(linha)
        if novas:
            indice.write_text("\n".join(existentes + novas) + "\n", encoding="utf-8", newline="\n")
        instaladas.append(pasta)
    return instaladas


def importar_fluxo(entrada, destino):
    """Copia o pacote para exports/ (fora do Git), extrai em fluxos/, revisa e gera a documentação."""
    import flow_core as fc
    import flowdoc
    import flowlint
    import pacote

    origem = pathlib.Path(entrada).resolve()
    fluxos = fc.carregar_todos(origem)
    if len(fluxos) != 1:
        raise fc.ErroFluxo(f"o pacote tem {len(fluxos)} fluxos; importe um por vez")
    fluxo = fluxos[0]
    nome = slug(fluxo.nome)[:50].strip("-") or "fluxo"
    pasta = destino / "fluxos" / nome
    if origem.is_file() and origem.suffix.lower() == ".zip":
        shutil.copyfile(origem, destino / "exports" / origem.name)
        pacote.extrair(origem, pasta / "pacote")
    elif origem.is_dir():
        shutil.copytree(origem, pasta / "pacote")
    else:
        raise fc.ErroFluxo("use um pacote .zip ou a pasta extraída do pacote")
    (pasta / "definition.json").write_text(
        json.dumps(fluxo.definicao, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    (pasta / "DOC.md").write_text(flowdoc.documentar(fluxo), encoding="utf-8", newline="\n")
    relatorio = destino / "qualidade" / "relatorios" / f"{dt.date.today().isoformat()}-lint-inicial.md"
    achados = flowlint.revisar(fluxo)
    relatorio.write_text(flowlint.relatorio_md(fluxo, achados), encoding="utf-8", newline="\n")
    return pasta, relatorio, flowlint.contar(achados)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Cria um projeto de automação a partir do kit.")
    ap.add_argument("--nome")
    ap.add_argument("--destino")
    ap.add_argument("--pasta")
    ap.add_argument("--cliente")
    ap.add_argument("--data")
    ap.add_argument("--importar")
    ap.add_argument("--git", action="store_true")
    ap.add_argument("--sem-memoria", action="store_true")
    ap.add_argument("--claude-home")
    a = ap.parse_args()

    nome = a.nome or perguntar("Nome do projeto")
    cliente = a.cliente or perguntar("Cliente (nome citado nos textos)", "o cliente")
    destino = pathlib.Path(a.destino or os.getcwd()).resolve() / (a.pasta or slug(nome))
    if destino.exists() and any(destino.iterdir()):
        sys.exit(f"Destino já existe e não está vazio: {destino}")
    if a.importar and not pathlib.Path(a.importar).exists():
        sys.exit(f"Não encontrei o pacote: {a.importar}")
    data = dt.datetime.strptime(a.data, "%d/%m/%Y").date() if a.data else dt.date.today()

    destino.mkdir(parents=True, exist_ok=True)
    copiar_arvore(KIT, destino)
    shutil.copyfile(KIT / "LEIA-ME.md", destino / "metodologia" / "LEIA-ME-kit.md")
    (destino / "CLAUDE.md").write_text((KIT / "CLAUDE.md.tmpl").read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
    n = substituir(destino, {
        "NOME_PROJETO": nome,
        "DATA_INICIO": data.strftime("%d/%m/%Y"),
        "CLIENTE": cliente,
    })
    for d in PASTAS_VAZIAS:
        (destino / d).mkdir(parents=True, exist_ok=True)
        (destino / d / ".gitkeep").write_text("", encoding="utf-8")

    problemas = sobrou_marcador(destino)
    faltando = checar_referencias(destino)

    if a.git:
        r = subprocess.run(["git", "init", "-b", "main"], cwd=destino, capture_output=True, text=True)
        print("git init:", "ok" if r.returncode == 0 else r.stderr.strip())

    print(f"\nProjeto criado em: {destino}\n  arquivos com marcadores substituídos: {n}")
    if problemas:
        print("  ATENÇÃO — sobraram marcadores em:", *[str(p.relative_to(destino)) for p in problemas], sep="\n    ")
    if faltando:
        print("  ATENÇÃO — referências a arquivos inexistentes:", *faltando, sep="\n    ")

    importado = None
    if a.importar:
        import flow_core as fc
        try:
            importado, relatorio, (e, av, i) = importar_fluxo(a.importar, destino)
            print(f"  fluxo importado em: {importado}\n  revisão inicial: {e} ERRO · {av} AVISO · {i} INFO → {relatorio}")
        except (fc.ErroFluxo, OSError) as erro:
            print(f"  ATENÇÃO — não importei o fluxo: {erro}")

    if not a.sem_memoria:
        home = pathlib.Path(a.claude_home) if a.claude_home else pathlib.Path.home() / ".claude"
        try:
            for p in instalar_memoria(destino, home):
                print(f"  memórias semente em: {p}")
        except OSError as erro:
            print(f"  Não instalei as memórias ({erro}). Copie {destino / 'memoria-semente'} para a pasta 'memory' do projeto em {home / 'projects'}.")

    print("\nPróximos passos:\n"
          f"  1. Abra a pasta no VS Code / Claude Code:  {destino}\n"
          "  2. Preencha 'Contexto do projeto' no CLAUDE.md")
    if importado:
        print('  3. Peça: "use o qualidade-lider para diagnosticar o fluxo importado"')
    else:
        print('  3. Peça: "use o especialista-discovery para preencher o brief"')
    print("  4. Siga metodologia/ordem-de-trabalho-tipica.md\n"
          "  Nunca use a pasta exports/ no Git: tem dados internos.\n")


if __name__ == "__main__":
    main()
