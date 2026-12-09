"""Reconciliação: calcula na planilha o que o Power BI deve mostrar para uma data de referência.

Uso:  python -I qualidade/scripts/reconcilia.py arquivo.xlsx [--data AAAA-MM-DD] [--config qualidade/config.json]
Para cada aba com 'coluna_proxima' no config: total, vencidas, até N dias, em dia, sem data e "esta semana"
(só linhas incluídas pela flag de exclusão e com chave preenchida). Quebra por 'quebra' se configurada.
Saída: qualidade/relatorios/AAAA-MM-DD-reconciliacao.md com a coluna "BI (preencher)" e "Δ".
"""
import argparse
import datetime as dt
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import nucleo as n  # noqa: E402

CATEGORIAS = [("total", "Total"), ("vencida", "Vencidas"), ("ate_n", "Até N dias"), ("em_dia", "Em dia"),
              ("sem_data", "Sem data"), ("esta_semana", "Esta semana")]


def contar(regs, cfg, ref, dias):
    c = {k: 0 for k, _ in CATEGORIAS}
    for r in regs:
        if not n.limpar(n.valor(r, cfg["chave"])):
            continue
        if cfg.get("flag_exclusao") and not n.eh_incluido(n.valor(r, cfg["flag_exclusao"])):
            continue
        d = n.parse_data(n.valor(r, cfg["coluna_proxima"]))
        c["total"] += 1
        c[n.classificar_prazo(d, ref, dias)] += 1
        if n.esta_semana(d, ref):
            c["esta_semana"] += 1
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivo")
    ap.add_argument("--data", help="data de referência AAAA-MM-DD (padrão: hoje)")
    ap.add_argument("--config")
    a = ap.parse_args()
    config = n.carregar_config(a.config)
    ref = dt.date.fromisoformat(a.data) if a.data else n.hoje()
    dias = config.get("dias_atencao", 30)
    _, abas = n.carregar_abas(a.arquivo, config)
    out = [f"# Reconciliação BI × planilha — referência {ref.isoformat()}", "",
           f"Arquivo: `{pathlib.Path(a.arquivo).name}` · gerado em {n.hoje().isoformat()} · janela de atenção: {dias} dias",
           "Preencha a coluna **BI** com o que o Power BI mostra (mesma data de referência, após Atualizar) e calcule Δ.", ""]
    for nome, cfg in config["abas"].items():
        if "coluna_proxima" not in cfg or nome not in abas:
            continue
        regs = abas[nome][1]
        out += [f"## {nome}", "", "| Indicador | Esperado (planilha) | BI (preencher) | Δ | Status |", "|---|---:|---:|---:|---|"]
        total = contar(regs, cfg, ref, dias)
        for k, rot in CATEGORIAS:
            out.append(f"| {rot.replace('N', str(dias))} | {total[k]} | | | |")
        if cfg.get("quebra") and n.indice_coluna(abas[nome][0], cfg["quebra"]) is not None:
            grupos = {}
            for r in regs:
                grupos.setdefault(n.limpar(n.valor(r, cfg["quebra"])) or "(vazio)", []).append(r)
            out += ["", f"Por **{cfg['quebra']}**:", "", "| Grupo | Total | Vencidas | Até N | Em dia | Sem data |".replace("N", str(dias)), "|---|---:|---:|---:|---:|---:|"]
            for g, rs in sorted(grupos.items()):
                c = contar(rs, cfg, ref, dias)
                if c["total"]:
                    out.append(f"| {g} | {c['total']} | {c['vencida']} | {c['ate_n']} | {c['em_dia']} | {c['sem_data']} |")
        out.append("")
    usadas = {c for cfg in config["abas"].values() for c in (cfg.get("chave"), cfg.get("coluna_proxima"), cfg.get("flag_exclusao")) if c}
    ign = sorted(c for c in usadas if n.importancia(config, c) == "ignorar")
    if ign:
        out += [f"ATENÇÃO: a reconciliação usa coluna(s) marcada(s) como ignorar: {', '.join(ign)} (confirmar com o usuário).", ""]
    crit = sorted(c for c in usadas if n.importancia(config, c) == "critica")
    if crit:
        out += [f"Colunas críticas usadas: {', '.join(crit)}. Δ ≠ 0 em indicador que dependa delas é DIVERGE, nunca EXPLICÁVEL sem causa comprovada.", ""]
    out += n.secao_classificacao([cab for cab, _ in abas.values()], config) + [""]
    out += ["Status: **OK** (Δ = 0) · **EXPLICÁVEL** (cópia local mais antiga que o servidor, fuso UTC, referência diferente) · **DIVERGE** (investigar com `qualidade-regras` e `especialista-dados`)."]
    destino = n.gravar_relatorio("reconciliacao", "\n".join(out) + "\n")
    print(f"Relatório: {destino}")


if __name__ == "__main__":
    main()
