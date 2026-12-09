"""Contrato de dados: descobre as colunas que o fluxo usa e confere a planilha contra o contrato. Offline.

Uso:
    python -I ferramentas/contrato.py extrair <fluxo>                     # colunas por ação de origem
    python -I ferramentas/contrato.py esqueleto <fluxo> --saida c.json    # rascunho do contrato para completar
    python -I ferramentas/contrato.py verificar <contrato.json> <planilha.xlsx> [--relatorio ARQ.md]

Exemplo de contrato: qualidade/contrato-dados.json. Saída de verificar: 0 = OK · 1 = só atenção · 2 = bloqueia.
O relatório mostra valores reais da planilha: fica em qualidade/relatorios/, fora do Git.
"""
import argparse
import collections
import datetime as dt
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow_core as fc  # noqa: E402
from xlsx_lite import ler_xlsx  # noqa: E402

MAX_EXEMPLOS = 10


def extrair_colunas(fluxo):
    """{ação de origem: {colunas}}. Liga item() ao 'from' de Select/Query e items('X') ao foreach de X."""
    nos = list(fc.percorrer(fluxo.acoes))
    por_nome = {n.nome: n for n in nos}
    colunas = collections.defaultdict(set)

    def origem_de(expr):
        refs = fc.refs_da_expressao(expr) if isinstance(expr, str) else []
        return refs[0] if refs else None

    for no in nos:
        inputs = no.acao.get("inputs") if isinstance(no.acao.get("inputs"), dict) else {}
        origem_item = origem_de(inputs.get("from")) if no.tipo in ("Select", "Query") else None
        for _, s in fc.textos_da_acao(no.acao):
            if not fc.eh_expressao(s):
                continue
            for c in fc.RE_COLUNA_ITEM.findall(s):
                colunas[origem_item or "(sem origem)"].add(fc.decodificar_nome_sp(c))
            for laco, c in fc.RE_COLUNA_ITEMS.findall(s):
                alvo = por_nome.get(laco)
                origem = origem_de(alvo.acao.get("foreach")) if alvo else None
                colunas[origem or laco].add(fc.decodificar_nome_sp(c))
    return dict(colunas)


def esqueleto(fluxo):
    fontes = {}
    for origem, cols in sorted(extrair_colunas(fluxo).items()):
        fontes[origem] = {
            "aba": "<nome da aba ou da lista>",
            "linha_cabecalho": 1,
            "chave": None,
            "colunas": {c: {"tipo": "texto", "obrigatoria": True} for c in sorted(cols)},
        }
    return {"_leia": "Rascunho gerado do fluxo. Confirme tipos, obrigatórias e chave com o dono dos dados.", "fontes": fontes, "cobertura": []}


def _norm(v):
    return v.replace(" ", " ").strip() if isinstance(v, str) else v


def _vazio(v):
    return v is None or (isinstance(v, str) and not _norm(v))


def _tipo_ok(v, tipo):
    if tipo == "numero":
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return True
        try:
            float(str(v).replace(".", "").replace(",", ".") if "," in str(v) else str(v))
            return True
        except ValueError:
            return False
    if tipo == "data":
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return 1 <= v < 80000
        for formato in ("%Y-%m-%d", "%d/%m/%Y", "%Y-%m-%dT%H:%M:%S"):
            try:
                dt.datetime.strptime(str(v).strip(), formato)
                return True
            except ValueError:
                pass
        return False
    if tipo == "email":
        return bool(re.fullmatch(r"[^@\s;,]+@[^@\s;,]+\.[^@\s;,]+", str(_norm(v))))
    return True


def _tabela(abas, cfg):
    linhas = abas[cfg["aba"]]
    idx = cfg.get("linha_cabecalho", 1) - 1
    cab = [(_norm(c) if c is not None else "") for c in linhas[idx]] if len(linhas) > idx else []
    dados = [l for l in linhas[idx + 1:] if any(not _vazio(x) for x in l)]
    return cab, dados


def verificar(contrato, planilha):
    """Devolve lista de (nível, fonte, mensagem) e o resumo por fonte. Nível: BLOQUEIA ou ATENCAO."""
    abas = ler_xlsx(planilha)
    achados, resumo = [], {}
    tabelas = {}
    for nome, cfg in (contrato.get("fontes") or {}).items():
        if cfg.get("aba") not in abas:
            achados.append(("BLOQUEIA", nome, f"Aba '{cfg.get('aba')}' não existe na planilha."))
            continue
        cab, dados = _tabela(abas, cfg)
        tabelas[nome] = (cab, dados)
        resumo[nome] = len(dados)
        posicao = {c: i for i, c in enumerate(cab) if c}
        for coluna, regra in (cfg.get("colunas") or {}).items():
            if coluna not in posicao:
                if regra.get("obrigatoria", True):
                    achados.append(("BLOQUEIA", nome, f"Coluna obrigatória '{coluna}' não existe (renomeada?)."))
                continue
            i = posicao[coluna]
            valores = [(n, l[i] if i < len(l) else None) for n, l in enumerate(dados, cfg.get("linha_cabecalho", 1) + 1)]
            vazios = [n for n, v in valores if _vazio(v)]
            if vazios and regra.get("obrigatoria", True):
                achados.append(("BLOQUEIA", nome, f"'{coluna}': {len(vazios)} vazio(s); posições {vazios[:MAX_EXEMPLOS]}."))
            tipo = regra.get("tipo", "texto")
            ruins = [(n, v) for n, v in valores if not _vazio(v) and not _tipo_ok(v, tipo)]
            if ruins:
                achados.append(("BLOQUEIA", nome, f"'{coluna}': {len(ruins)} valor(es) fora do tipo {tipo}; exemplos {ruins[:MAX_EXEMPLOS]}."))
            sujos = [n for n, v in valores if isinstance(v, str) and v != _norm(v) and _norm(v)]
            if sujos:
                achados.append(("ATENCAO", nome, f"'{coluna}': {len(sujos)} valor(es) com espaço nas bordas; isso cria grupos separados e buscas sem resultado."))
        chave = cfg.get("chave")
        if chave and chave in posicao:
            i = posicao[chave]
            cont = collections.Counter(_norm(l[i]) for l in dados if i < len(l) and not _vazio(l[i]))
            repetidas = [k for k, n in cont.items() if n > 1]
            if repetidas:
                achados.append(("BLOQUEIA", nome, f"Chave '{chave}' repetida em {len(repetidas)} valor(es); exemplos {repetidas[:MAX_EXEMPLOS]}."))
        extras = sorted(set(posicao) - set(cfg.get("colunas") or {}))
        if extras:
            achados.append(("ATENCAO", nome, f"{len(extras)} coluna(s) fora do contrato: {extras[:MAX_EXEMPLOS]}."))
    for cob in contrato.get("cobertura") or []:
        achados.extend(_cobertura(cob, tabelas))
    return achados, resumo


def _valores(tabelas, fonte, coluna):
    cab, dados = tabelas[fonte]
    if coluna not in cab:
        return None
    i = cab.index(coluna)
    return collections.Counter(_norm(l[i]) for l in dados if i < len(l) and not _vazio(l[i]))


def _cobertura(cob, tabelas):
    """Todo valor de origem.coluna precisa ter exatamente uma linha em destino.coluna."""
    ida, volta = cob.get("de", {}), cob.get("em", {})
    if ida.get("fonte") not in tabelas or volta.get("fonte") not in tabelas:
        return [("ATENCAO", "cobertura", f"Fonte da regra de cobertura não verificada: {ida.get('fonte')} → {volta.get('fonte')}.")]
    a = _valores(tabelas, ida["fonte"], ida.get("coluna"))
    b = _valores(tabelas, volta["fonte"], volta.get("coluna"))
    if a is None or b is None:
        return [("BLOQUEIA", "cobertura", f"Coluna da regra de cobertura não existe: {ida} → {volta}.")]
    saida = []
    sem = sorted(str(k) for k in a if k not in b)
    if sem:
        saida.append(("BLOQUEIA", "cobertura", f"{len(sem)} valor(es) de {ida['coluna']} sem linha em {volta['fonte']}: ninguém receberia. Exemplos {sem[:MAX_EXEMPLOS]}."))
    dup = sorted(str(k) for k in a if b.get(k, 0) > 1)
    if dup:
        saida.append(("BLOQUEIA", "cobertura", f"{len(dup)} valor(es) de {ida['coluna']} com mais de uma linha em {volta['fonte']}: envio duplicado. Exemplos {dup[:MAX_EXEMPLOS]}."))
    return saida


def relatorio(contrato, planilha, achados, resumo):
    linhas = [f"# Verificação do contrato de dados — {dt.date.today().isoformat()}", "", f"Planilha: `{pathlib.Path(planilha).name}`", ""]
    linhas += [f"- {n}: {q} linha(s) com dados" for n, q in resumo.items()]
    linhas += ["", "| Nível | Fonte | Achado |", "|---|---|---|"]
    linhas += [f"| {a} | {b} | {str(c).replace('|', chr(92) + '|')} |" for a, b, c in achados] or ["| OK | — | Sem achados |"]
    return "\n".join(linhas) + "\n"


def main():
    fc.preparar_console()
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("extrair")
    p.add_argument("fluxo")
    p = sub.add_parser("esqueleto")
    p.add_argument("fluxo")
    p.add_argument("--saida", required=True)
    p = sub.add_parser("verificar")
    p.add_argument("contrato")
    p.add_argument("planilha")
    p.add_argument("--relatorio")
    a = ap.parse_args()
    try:
        if a.cmd == "extrair":
            for origem, cols in sorted(extrair_colunas(fc.carregar(a.fluxo)).items()):
                print(f"{origem}:")
                for c in sorted(cols):
                    print(f"  {c}")
            return 0
        if a.cmd == "esqueleto":
            destino = pathlib.Path(a.saida)
            if destino.exists():
                raise fc.ErroFluxo(f"já existe: {destino}")
            destino.write_text(json.dumps(esqueleto(fc.carregar(a.fluxo)), ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
            print(f"gravado: {destino}. Complete os tipos, a aba e a chave com o dono dos dados.")
            return 0
        contrato = json.loads(pathlib.Path(a.contrato).read_text(encoding="utf-8-sig"))
        achados, resumo = verificar(contrato, a.planilha)
    except (fc.ErroFluxo, OSError, ValueError, KeyError) as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2
    for n, q in resumo.items():
        print(f"{n}: {q} linha(s)")
    for nivel, fonte, msg in achados:
        print(f"[{nivel}] {fonte}: {msg}")
    if a.relatorio:
        pathlib.Path(a.relatorio).write_text(relatorio(contrato, a.planilha, achados, resumo), encoding="utf-8", newline="\n")
    if any(x[0] == "BLOQUEIA" for x in achados):
        return 2
    if achados:
        return 1
    print("Contrato OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
