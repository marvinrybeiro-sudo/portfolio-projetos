"""Perfil de conteúdo da planilha: chaves, vínculos pai/filho, datas e domínios, conforme qualidade/config.json.

Uso:  python -I qualidade/scripts/perfil.py arquivo.xlsx [--config qualidade/config.json]
Saída: qualidade/relatorios/AAAA-MM-DD-perfil.md. Código de saída: 0 = OK, 1 = ATENÇÃO, 2 = BLOQUEIA.
Estenda este script com as verificações específicas do domínio (cada regra nova também vira teste em regras/).
"""
import argparse
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import nucleo as n  # noqa: E402

B, A, I = "BLOQUEIA", "ATENÇÃO", "INFO"


def exemplos(lista, limite=10):
    return ", ".join(str(x) for x in lista[:limite]) + (f" … (+{len(lista) - limite})" if len(lista) > limite else "")


def perfilar(abas, config):
    achados = []  # (gravidade, aba, achado, quem corrige)

    def add(g, aba, col, texto, quem):
        """Registra achado ajustando a gravidade pela importância da coluna (config.colunas)."""
        achados.append((n.ajustar(g, config, col), aba, texto + n.rotulo(config, col), quem))

    hoje = n.hoje()
    amin = config.get("ano_min", 2000)
    amax = hoje.year + config.get("anos_a_frente", 5)
    for nome, cfg in config["abas"].items():
        if nome not in abas:
            achados.append((B, nome, "aba configurada não existe no arquivo", "usuário"))
            continue
        cab, regs = abas[nome]
        chave = cfg["chave"]
        if n.indice_coluna(cab, chave) is None:
            achados.append((B, nome, f"coluna-chave ausente: {chave}", "usuário/modelo"))
            continue
        # chaves
        brutas = [n.valor(r, chave) for r in regs]
        vazias = [r["_linha"] for r, v in zip(regs, brutas) if not n.limpar(v)]
        if vazias:
            add(A, nome, chave, f"{len(vazias)} linha(s) preenchida(s) sem chave '{chave}' (linhas {exemplos(vazias)})", "usuário")
        com_borda = [r["_linha"] for r, v in zip(regs, brutas) if isinstance(v, str) and v != n.limpar(v)]
        if com_borda:
            add(I, nome, chave, f"{len(com_borda)} chave(s) com espaço/NBSP nas bordas (linhas {exemplos(com_borda)}); o modelo deve aparar", "modelo")
        esc = cfg.get("escopo_vazios")  # opcional: vazios/duplicidade só em linhas de cabeçalho
        marc = esc["coluna_cabecalho"] if esc else None
        eh_cab = (lambda r: bool(n.limpar(n.valor(r, marc)))) if esc else (lambda r: True)
        chave_comp = esc.get("chave_duplicidade") if esc else None
        vistas, dup = {}, {}
        for r, v in zip(regs, brutas):
            if chave_comp:
                if not eh_cab(r):
                    continue
                partes = [n.limpar(n.valor(r, c)) for c in chave_comp]
                k = "|".join(partes) if all(partes) else ""
            else:
                k = n.limpar(v)
            if k:
                if k in vistas:
                    dup.setdefault(k, [vistas[k]]).append(r["_linha"])
                else:
                    vistas[k] = r["_linha"]
        if dup:
            add(B, nome, chave, f"{len(dup)} chave(s) duplicada(s)" + (f" por {'+'.join(chave_comp)} (só cabeçalhos)" if chave_comp else "") + ": " + exemplos([f"{k} (linhas {v})" for k, v in dup.items()]), "usuário")
        # obrigatórias vazias
        for col in cfg.get("obrigatorias", []):
            if n.indice_coluna(cab, col) is None:
                continue
            vz = [r["_linha"] for r in regs if n.limpar(n.valor(r, chave)) and not n.limpar(n.valor(r, col))]
            if esc and col in esc.get("colunas", []):
                itens = [x for x in vz if x in {r["_linha"] for r in regs if not eh_cab(r)}]
                vz = [x for x in vz if x not in set(itens)]
                if itens:
                    achados.append((I, nome, f"{len(itens)} linha(s) de item com '{col}' vazio (esperado: linha de item)", "—"))
            if vz:
                add(A, nome, col, f"{len(vz)} linha(s) com '{col}' vazio (linhas {exemplos(vz)})", "usuário")
        # datas
        cu, cp = cfg.get("coluna_ultima"), cfg.get("coluna_proxima")
        for col in (c for c in (cu, cp) if c):
            ruins, fora = [], []
            for r in regs:
                v = n.valor(r, col)
                if not n.limpar(v):
                    continue
                d = n.parse_data(v)
                if d is None:
                    ruins.append(r["_linha"])
                elif not (amin <= d.year <= amax):
                    fora.append(r["_linha"])
            if ruins:
                add(A, nome, col, f"{len(ruins)} valor(es) de '{col}' que não são data (linhas {exemplos(ruins)})", "usuário")
            if fora:
                add(A, nome, col, f"{len(fora)} data(s) de '{col}' fora de {amin}–{amax} (linhas {exemplos(fora)})", "usuário")
        if cu and cp:
            inv = []
            for r in regs:
                u, p = n.parse_data(n.valor(r, cu)), n.parse_data(n.valor(r, cp))
                if u and p and p < u:
                    inv.append(r["_linha"])
            if inv:
                add(A, nome, cp, f"{len(inv)} linha(s) com '{cp}' anterior a '{cu}' (linhas {exemplos(inv)})", "usuário")
        # domínios
        for col, permitidos in cfg.get("dominios", {}).items():
            if n.indice_coluna(cab, col) is None:
                continue
            perm = {p.casefold() for p in permitidos}
            fora = [f"{n.limpar(n.valor(r, col))!r} (linha {r['_linha']})" for r in regs
                    if n.limpar(n.valor(r, col)).casefold() not in perm]
            if fora:
                add(A, nome, col, f"{len(fora)} valor(es) de '{col}' fora de {permitidos}: {exemplos(fora)}", "usuário")
    # pai/filho
    for v in config.get("pai_filho", []):
        af, ap = v["aba_filho"], v["aba_pai"]
        if af not in abas or ap not in abas:
            continue
        chave_pai = {n.limpar(n.valor(r, v["chave_pai"])) for r in abas[ap][1]}
        sep = re.compile("|".join(re.escape(s) for s in v.get("separadores", [";"])))
        vazios, multiplos, orfaos = [], [], []
        for r in abas[af][1]:
            bruto = n.limpar(n.valor(r, v["coluna"]))
            if not bruto:
                vazios.append(r["_linha"])
                continue
            partes = [p.strip() for p in sep.split(bruto) if p.strip()]
            if len(partes) > 1:
                multiplos.append(f"{bruto} (linha {r['_linha']})")
            elif bruto not in chave_pai:
                orfaos.append(f"{bruto} (linha {r['_linha']})")
        if vazios:
            add(I, af, v["coluna"], f"{len(vazios)} linha(s) sem '{v['coluna']}' → ficarão 'não vinculadas' (linhas {exemplos(vazios)})", "usuário")
        if multiplos:
            add(A, af, v["coluna"], f"{len(multiplos)} linha(s) com mais de um pai em '{v['coluna']}': {exemplos(multiplos)}", "usuário decide a regra")
        if orfaos:
            add(A, af, v["coluna"], f"{len(orfaos)} linha(s) cujo pai não existe em '{ap}': {exemplos(orfaos)}", "usuário")
    for c in n.conflitos_de_importancia(config):
        achados.append((A, "(config)", f"CONFLITO A CONFIRMAR: {c}", "usuário decide"))
    return achados


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivo")
    ap.add_argument("--config")
    a = ap.parse_args()
    config = n.carregar_config(a.config)
    _, abas = n.carregar_abas(a.arquivo, config)
    achados = perfilar(abas, config)
    pior = B if any(g == B for g, *_ in achados) else A if any(g == A for g, *_ in achados) else "OK"
    cabs = [abas[x][0] for x in config["abas"] if x in abas]
    linhas = [f"# Perfil do conteúdo — {n.hoje().isoformat()}", "", f"Arquivo: `{pathlib.Path(a.arquivo).name}` · **Semáforo: {pior}**", ""]
    if achados:
        linhas += ["| Gravidade | Aba | Achado | Quem corrige |", "|---|---|---|---|"]
        linhas += [f"| {g} | {ab} | {t} | {q} |" for g, ab, t, q in sorted(achados, key=lambda x: (x[0] != B, x[0] != A))]
    else:
        linhas.append("Nenhum achado.")
    linhas += n.secao_classificacao(cabs, config)
    destino = n.gravar_relatorio("perfil", "\n".join(linhas) + "\n")
    print(f"{pior}: {len(achados)} achado(s). Relatório: {destino}")
    sys.exit({"OK": 0, A: 1, B: 2}[pior])


if __name__ == "__main__":
    main()
