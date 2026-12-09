"""Gera a documentação de um fluxo em Markdown, com diagrama Mermaid. Offline; não altera nada.

Uso:  python -I ferramentas/flowdoc.py <pacote.zip | pasta | definition.json> [--saida ARQ.md]
Endereços e IDs não aparecem: use o resultado em revisões sem expor dados.
"""
import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow_core as fc  # noqa: E402
import contrato as ct  # noqa: E402


def rotulo(texto):
    return str(texto).replace('"', "'").replace("<", "‹").replace(">", "›").replace("_", " ")


def _desc_tipo(no):
    h = fc.host(no.acao)
    if h:
        return f"{fc.conector(no.acao)} · {h.get('operationId', '')}"
    return no.tipo


def diagrama(fluxo):
    linhas = ["flowchart TD"]
    ids = {}

    def nid(no):
        chave = id(no.acao)
        if chave not in ids:
            ids[chave] = f"n{len(ids) + 1}"
        return ids[chave]

    gatilho = next(iter(fluxo.gatilhos), "Gatilho")
    linhas.append(f'  g(["{rotulo(gatilho)}"])')
    arestas = []

    def nivel(acoes, pais, recuo, entrada=None):
        nos = {nome: fc.No(nome, a, acoes, pais) for nome, a in acoes.items() if isinstance(a, dict)}
        for no in nos.values():
            filhos = fc.filhos_de(no.acao)
            if filhos:
                linhas.append(f'{recuo}subgraph {nid(no)}["{rotulo(no.nome)} ({no.tipo})"]')
                for indice, (ramo, sub) in enumerate(filhos):
                    if ramo:
                        sid = f"{nid(no)}r{indice}"
                        linhas.append(f'{recuo}  subgraph {sid}["{rotulo(ramo)}"]')
                        nivel(sub, pais + (no,), recuo + "    ")
                        linhas.append(f"{recuo}  end")
                    else:
                        nivel(sub, pais + (no,), recuo + "  ")
                linhas.append(f"{recuo}end")
            else:
                linhas.append(f'{recuo}{nid(no)}["{rotulo(no.nome)}"]')
            dep = no.acao.get("runAfter") or {}
            if not dep and entrada:
                arestas.append(f"  {entrada} --> {nid(no)}")
            for d, estados in dep.items():
                if d in nos:
                    marca = "" if list(estados or []) == ["Succeeded"] else f'|"{",".join(estados or [])}"|'
                    arestas.append(f"  {nid(nos[d])} -->{marca} {nid(no)}")

    nivel(fluxo.acoes, (), "  ", "g")
    return "\n".join(linhas + arestas)


def documentar(fluxo):
    nos = list(fc.percorrer(fluxo.acoes))
    saida = [f"# {fluxo.nome}", "", "> Documento gerado por `ferramentas/flowdoc.py`. Não edite à mão: gere de novo quando o fluxo mudar.", ""]
    saida += ["## Gatilho", ""]
    for nome, g in fluxo.gatilhos.items():
        rec = g.get("recurrence") or {}
        if g.get("type") == "Recurrence":
            saida.append(f"- **{nome}** — recorrência: a cada {rec.get('interval')} {rec.get('frequency')}; início `{rec.get('startTime')}`; fuso `{rec.get('timeZone')}`.")
        else:
            saida.append(f"- **{nome}** — tipo `{g.get('type')}`" + (f", tipo específico `{g.get('kind')}`" if g.get("kind") else "") + ".")
    saida += ["", "## Diagrama", "", "```mermaid", diagrama(fluxo), "```", "", "## Ações", "",
              f"Total: {len(nos)}. Profundidade máxima: {max((len(n.pais) + 1 for n in nos), default=0)}.", "",
              "| Ação | Onde | Tipo / operação | Depende de |", "|---|---|---|---|"]
    for n in nos:
        dep = ", ".join(f"{k} ({'/'.join(v or [])})" for k, v in (n.acao.get("runAfter") or {}).items()) or "—"
        onde = " > ".join(p.nome for p in n.pais) or "raiz"
        saida.append(f"| {n.nome} | {onde} | {_desc_tipo(n)} | {dep} |")
    saida += ["", "## Conexões", ""]
    if fluxo.conexoes:
        for nome, ref in fluxo.conexoes.items():
            r = ref if isinstance(ref, dict) else {}
            saida.append(f"- `{nome}` → API `{r.get('apiName') or str(r.get('id', '')).rsplit('/', 1)[-1]}`, origem `{r.get('source', '?')}`")
    else:
        saida.append("Nenhuma declarada na definição.")
    saida += ["", "## Dados usados", "", "Colunas lidas nas expressões, por ação de origem:", ""]
    colunas = ct.extrair_colunas(fluxo)
    if colunas:
        for origem, cols in sorted(colunas.items()):
            saida.append(f"- **{origem}**: " + ", ".join(f"`{c}`" for c in sorted(cols)))
    else:
        saida.append("Nenhuma coluna identificada.")
    saida.append("")
    return "\n".join(saida)


def main():
    fc.preparar_console()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("entrada")
    ap.add_argument("--saida")
    a = ap.parse_args()
    try:
        texto = "\n".join(documentar(f) for f in fc.carregar_todos(a.entrada))
    except (fc.ErroFluxo, OSError) as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2
    if a.saida:
        pathlib.Path(a.saida).write_text(texto, encoding="utf-8", newline="\n")
        print(f"gravado: {a.saida}")
    else:
        print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
