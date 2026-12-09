"""Drift de estrutura da planilha: compara com o último snapshot e checa as colunas obrigatórias.

Uso:  python -I qualidade/scripts/drift.py arquivo.xlsx [--config qualidade/config.json] [--sem-salvar]
Saída: relatório em qualidade/relatorios/AAAA-MM-DD-drift.md, snapshot em qualidade/snapshots/AAAA-MM-DD.json.
Código de saída: 0 = OK, 1 = ATENÇÃO, 2 = BLOQUEIA.
"""
import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import nucleo as n  # noqa: E402

BLOQUEIA, ATENCAO, INFO = "BLOQUEIA", "ATENÇÃO", "INFO"


def snapshot(arquivo, config):
    brutas, abas = n.carregar_abas(arquivo, config)
    snap = {"data": n.hoje().isoformat(), "arquivo": pathlib.Path(arquivo).name,
            "abas_do_arquivo": sorted(brutas), "abas": {}}
    for nome, cfg in config["abas"].items():
        if nome not in abas:
            continue
        cab, regs = abas[nome]
        chaves = sorted({n.limpar(n.valor(r, cfg["chave"])) for r in regs if n.limpar(n.valor(r, cfg["chave"]))})
        snap["abas"][nome] = {"cabecalho": cab, "linhas_com_chave": len(chaves), "chaves": chaves}
    return snap


def comparar(snap, anterior, config):
    achados = []  # (gravidade, aba, texto)
    for nome, cfg in config["abas"].items():
        if nome not in snap["abas"]:
            achados.append((BLOQUEIA, nome, "aba configurada não existe no arquivo"))
            continue
        cab = snap["abas"][nome]["cabecalho"]
        for col in cfg.get("obrigatorias", []):
            if n.indice_coluna(cab, col) is None:
                achados.append((n.ajustar(BLOQUEIA, config, col), nome, f"coluna obrigatória ausente ou renomeada: {col}{n.rotulo(config, col)}"))
    extras = [a for a in snap["abas_do_arquivo"] if a not in config["abas"]]
    if extras:
        achados.append((ATENCAO, "(arquivo)", f"abas não configuradas (novas ou ignoradas): {', '.join(extras)}"))
    if anterior:
        limite = config.get("volume_variacao_pct", 10)
        for nome, atual in snap["abas"].items():
            antes = anterior.get("abas", {}).get(nome)
            if not antes:
                achados.append((ATENCAO, nome, "aba não estava no snapshot anterior"))
                continue
            novas = [c for c in atual["cabecalho"] if c and c not in antes["cabecalho"]]
            sumidas = [c for c in antes["cabecalho"] if c and c not in atual["cabecalho"]]
            for rot, lista in (("coluna nova", novas), ("coluna que sumiu", sumidas)):
                for c in lista:
                    achados.append((n.ajustar(ATENCAO, config, c), nome, f"{rot}: {c}{n.rotulo(config, c)}"))
            if not novas and not sumidas and atual["cabecalho"] != antes["cabecalho"]:
                achados.append((ATENCAO, nome, "ordem das colunas mudou"))
            a, b = antes["linhas_com_chave"], atual["linhas_com_chave"]
            if a and abs(b - a) * 100 / a > limite:
                achados.append((ATENCAO, nome, f"volume mudou de {a} para {b} linhas com chave (> {limite}%)"))
            novas_ch = sorted(set(atual["chaves"]) - set(antes["chaves"]))
            sumidas_ch = sorted(set(antes["chaves"]) - set(atual["chaves"]))
            if novas_ch:
                achados.append((ATENCAO, nome, f"chaves novas ({len(novas_ch)}): {', '.join(novas_ch[:10])}{' …' if len(novas_ch) > 10 else ''}"))
            if sumidas_ch:
                achados.append((ATENCAO, nome, f"chaves que sumiram ({len(sumidas_ch)}): {', '.join(sumidas_ch[:10])}{' …' if len(sumidas_ch) > 10 else ''}"))
        for nome in anterior.get("abas", {}):
            if nome not in snap["abas"] and nome in config["abas"]:
                achados.append((BLOQUEIA, nome, "aba que existia no snapshot anterior sumiu"))
    return achados


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivo")
    ap.add_argument("--config")
    ap.add_argument("--sem-salvar", action="store_true", help="não grava o snapshot")
    a = ap.parse_args()
    config = n.carregar_config(a.config)
    snap = snapshot(a.arquivo, config)
    pasta = n.RAIZ_QUALIDADE / "snapshots"
    pasta.mkdir(parents=True, exist_ok=True)
    anteriores = sorted(p for p in pasta.glob("*.json") if p.stem < snap["data"])
    anterior = json.loads(anteriores[-1].read_text(encoding="utf-8")) if anteriores else None
    achados = comparar(snap, anterior, config)
    if not a.sem_salvar:
        (pasta / f"{snap['data']}.json").write_text(json.dumps(snap, ensure_ascii=False, indent=1), encoding="utf-8")
    pior = BLOQUEIA if any(g == BLOQUEIA for g, _, _ in achados) else ATENCAO if any(g == ATENCAO for g, _, _ in achados) else "OK"
    linhas = [f"# Drift de estrutura — {snap['data']}", "",
              f"Arquivo: `{snap['arquivo']}` · comparado com: {anteriores[-1].stem if anterior else 'nenhum snapshot anterior (este é o primeiro)'}",
              f"**Semáforo: {pior}**", ""]
    if achados:
        linhas += ["| Gravidade | Aba | Achado |", "|---|---|---|"] + [f"| {g} | {ab} | {t} |" for g, ab, t in achados]
    else:
        linhas.append("Nenhuma mudança de estrutura.")
    linhas += n.secao_classificacao([v["cabecalho"] for v in snap["abas"].values()], config)
    destino = n.gravar_relatorio("drift", "\n".join(linhas) + "\n")
    print(f"{pior}: {len(achados)} achado(s). Relatório: {destino}")
    sys.exit({"OK": 0, ATENCAO: 1, BLOQUEIA: 2}[pior])


if __name__ == "__main__":
    main()
