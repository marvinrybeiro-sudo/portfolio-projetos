"""Monta as specs com a rota do peso a partir das specs de ANTES da aprovação (só leitura).

Aprovado em 01/12/2026 e levado para deneb/ (fonte da verdade): as specs de antes ficaram em
_backup/2026-12-01-rota-peso-pagina/deneb/ e são a base daqui; a saída desta pasta é igual às specs de deneb/.
01/12: selo "CORRIGIR NO eAM" no nó "Pesos não vinculados" (pesos sem balança; ver selo_sem_balanca()).

Uso (na raiz do projeto):  python -I prototipos/visao-rotas/deneb/gera_specs.py
Saídas, só dentro de prototipos/visao-rotas/:
- deneb/arvore-ativos.json, deneb/proximas-calibracoes.json, deneb/agenda-semanal.json: rascunhos (não são a fonte
  da verdade; só valem depois de aprovados e copiados para deneb/);
- specs.js: specs atuais e propostas embutidas (o protótipo abre por file://, sem fetch).
Tudo por patch pequeno sobre a spec atual, para o diff ficar legível. A estrutura da árvore não muda.
"""
import json
import pathlib

AQUI = pathlib.Path(__file__).resolve().parent
PROTO = AQUI.parent
DENEB = PROTO.parent.parent / "_backup" / "2026-12-01-rota-peso-pagina" / "deneb"  # specs de antes da aprovação


def ler(nome):
    return json.loads((DENEB / nome).read_text(encoding="utf-8"))


def conjunto(spec, nome):
    return next(d for d in spec["data"] if d["name"] == nome)


def troca_formula(d, campo, expr):
    for t in d["transform"]:
        if t.get("type") == "formula" and t["as"] == campo:
            t["expr"] = expr
            return
    raise KeyError(campo)


def marcas(m):
    for x in m.get("marks", []):
        yield x
        yield from marcas(x)


def marca(spec, nome):
    return next(m for m in marcas(spec) if m.get("name") == nome)


def objeto(pares):
    """Objeto Vega a partir de [(chave, expressão)]."""
    return "{" + ", ".join(f"'{k}': {v}" for k, v in pares) + "}"


def ramos_peso(base_antes, base_depois):
    """Dica do peso: 4 ramos (com/sem descrição × com/sem rota). Chave ausente some da dica; vazia não."""
    rota_sim = [("Rota", "datum.Rota + (datum.RotaTexto ? ' · ' + datum.RotaTexto : '')"),
                ("Próx. execução da rota", "datum.RotaServicoTexto || 'sem data no eAM'")]
    rota_nao = [("Rota", "'sem rota'")]
    desc = [("Descrição", "datum.AssetDescricao")]

    def corpo(com_desc, com_rota):
        return objeto(base_antes + (desc if com_desc else []) + base_depois + (rota_sim if com_rota else rota_nao))

    return ("(datum.AssetDescricao ? (datum.Rota ? " + corpo(True, True) + " : " + corpo(True, False) + ")"
            " : (datum.Rota ? " + corpo(False, True) + " : " + corpo(False, False) + "))")


DESCRICAO_ROTA = (" Rota do peso (aprovada em 01/12/2026, prototipos/visao-rotas): campos Rota (Hierarquia_Ativos[Rota] ="
                  " Fato_Peso_Calibracao[AssetRoute]; vazio = 'sem rota'), RotaTexto e RotaServicoTexto (rótulo e próxima"
                  " execução da rota no eAM, de Dim_Atividade_eAM). Só pesos; balança nunca tem rota.")


def arvore():
    s = ler("arvore-ativos.json")
    s["description"] += DESCRICAO_ROTA + " Árvore: a rota aparece só na dica do peso."
    linha = marca(s, "linha")
    atual = linha["encode"]["update"]["tooltip"]["signal"]
    i = atual.index("datum.ehPeso && datum.AssetDescricao ?")
    grupos = atual[:i]                                    # "datum.nivel < 4 ? {...} : "
    resto = atual[i:]
    j = resto.index(" : {'Ativo'")                        # depois do ramo do peso com descrição: ramo genérico
    generico = resto[j + 3:]
    antes = [("Ativo", "datum.rotulo")]
    depois = [("Balança", "datum.compart ? datum.CompartilhadaTexto + ' (pelas observações)' : datum.Balanca"),
              ("Área", "datum.area"), ("Situação", "datum.Situacao"),
              ("Última calibração", "datum.UltimaTexto || '—'"),
              ("Próxima calibração", "datum.ProximaTexto || 'Sem data'")]
    linha["encode"]["update"]["tooltip"]["signal"] = grupos + "datum.ehPeso ? " + ramos_peso(antes, depois) + " : " + generico
    selo_sem_balanca(s)
    return s


AMBAR = "#8A5A00"  # status-this-week / texto de aviso: 5,9:1 sobre branco, 4,8:1 sobre a linha selecionada #DCEAF6


def selo_sem_balanca(s):
    """Pedido de 01/12/2026: o nó "Pesos não vinculados" (pesos sem Parent Asset e sem indicação nas observações = pesos
    sem balança; hoje os 13 do LINGOTAMENTO) ganha um selo de aviso âmbar, contornado (não é situação de prazo), com a
    ação; a dica lista as TAGs (montadas com os próprios dados da árvore, sem medida nova por linha) e a ação.
    À direita fica só "N pesos" (o "0 bal." era sempre zero) e o "N venc." sai desta linha (o selo ocupa o lugar;
    os vencidos seguem na barra e na dica)."""
    s["description"] += (" Pesos sem balança (01/12/2026): o nó 'Pesos não vinculados' mostra o selo âmbar contornado"
                         " 'CORRIGIR NO eAM' e a dica lista as TAGs (Peso dos próprios dados) com a ação 'corrigir o Parent"
                         " Asset no eAM'; compartilhados (indicados nas observações) não entram.")
    nv = conjunto(s, "nNV")
    agg = next(t for t in nv["transform"] if t["type"] == "aggregate")
    i = nv["transform"].index(agg)
    nv["transform"].insert(i, {"type": "collect", "sort": {"field": "Peso"}})
    agg["fields"].append("Peso"); agg["ops"].append("values"); agg["as"].append("valoresSemBalanca")
    nv["transform"].append({"type": "formula", "as": "tagsSemBalanca",
                            "expr": "join(pluck(datum.valoresSemBalanca, 'Peso'), ', ')"})
    nos = conjunto(s, "nos")
    troca_formula(nos, "direita",
                  "datum.noGrupo ? (datum.nP + (datum.nP == 1 ? ' peso' : ' pesos'))"
                  " : datum.nivel <= 2 ? (datum.nB + ' bal. · ' + datum.nP + (datum.nP == 1 ? ' peso' : ' pesos'))"
                  " : datum.nivel == 3 ? (datum.nP + (datum.nC || 0) == 0 ? 'sem pesos' : (datum.nP + (datum.nC || 0))"
                  " + (datum.nP + (datum.nC || 0) == 1 ? ' peso' : ' pesos')) : (datum.ProximaTexto ? 'Próx. ' + datum.ProximaTexto : 'Sem data')")
    linha = marca(s, "linha")
    linha["encode"]["update"]["tooltip"]["signal"] = (
        "datum.noGrupo ? {'Nó': datum.rotulo + ' · ' + datum.area, 'Pesos': datum.nP, 'Vencidas': datum.nV,"
        " 'Até 30 dias': datum.n30, 'Em dia': datum.nOk, 'Sem data': datum.nSd,"
        " 'Sem balança': datum.tagsSemBalanca, 'O que fazer': 'corrigir o Parent Asset no eAM'} : "
        + linha["encode"]["update"]["tooltip"]["signal"])
    corpo = marca(s, "corpo")
    venc = next(m for m in corpo["marks"] if m["type"] == "text"
                and "' venc.'" in m["encode"]["update"]["text"].get("signal", ""))
    venc["encode"]["update"]["text"]["signal"] = venc["encode"]["update"]["text"]["signal"].replace(
        "(datum.nivel <= 2 || datum.noGrupo) && datum.nV > 0", "datum.nivel <= 2 && datum.nV > 0")
    desliza = "(1 - (1 - pow(1 - clamp((entrada - min(datum.linha - 1, 12) * passoEntrada) / duracaoLinha, 0, 1), 3))) * 8"
    aparece = "(1 - pow(1 - clamp((entrada - min(datum.linha - 1, 12) * passoEntrada) / duracaoLinha, 0, 1), 3))"
    selo = {"type": "rect", "name": "avisoSemBalanca", "from": {"data": "nos"}, "interactive": False, "encode": {"update": {
        "x": {"signal": "xSelo + 8"}, "width": {"value": 144},
        "y": {"signal": "(datum.y0 - rolagem + 6) + " + desliza}, "height": {"signal": "alturaLinha - 12"},
        "cornerRadius": {"value": 12}, "fill": {"value": "#FFFFFF"}, "stroke": {"value": AMBAR}, "strokeWidth": {"value": 1},
        "opacity": {"signal": "datum.noGrupo ? " + aparece + " : 0"}}}}
    texto = {"type": "text", "from": {"data": "nos"}, "interactive": False, "encode": {"update": {
        "x": {"signal": "xSelo + 8 + 72"}, "y": {"signal": "(datum.y0 - rolagem + alturaLinha / 2 + 1) + " + desliza},
        "align": {"value": "center"}, "baseline": {"value": "middle"},
        "text": {"signal": "datum.noGrupo ? 'CORRIGIR NO eAM' : ''"},
        "font": {"value": "Arial"}, "fontSize": {"value": 14}, "fontWeight": {"value": "bold"}, "fill": {"value": AMBAR},
        "opacity": {"signal": aparece}}}}
    j = corpo["marks"].index(venc)
    corpo["marks"][j + 1:j + 1] = [selo, texto]


def lista():
    s = ler("proximas-calibracoes.json")
    s["description"] += DESCRICAO_ROTA + (" Lista: 2ª linha do peso = 'Balança • rota AR-...' (ou 'sem rota');"
                                          " compartilhado mostra só os códigos entre parênteses (A-1 e A-2); área e última"
                                          " calibração ficam na dica.")
    d = conjunto(s, "lista")
    troca_formula(d, "detalhe",
                  "datum.TipoAtivo == 'Balança'"
                  " ? (datum.Area || '—') + ' • Balança • ' + (datum.UltimaTexto ? 'últ. ' + datum.UltimaTexto : 'sem última calibração')"
                  " : (datum.Balanca && datum.Balanca != 'Sem vínculo' ? datum.Balanca"
                  " : datum.CompartilhadaTexto ? replace(datum.CompartilhadaTexto, regexp('[^ ]+ [(]([^)]+)[)]', 'g'), '$1') : 'sem vínculo')"
                  " + ' • ' + (datum.Rota ? 'rota ' + datum.Rota : 'sem rota')")
    # O texto de detalhe vai até o selo de prazo (antes parava 16 px antes, igual ao título).
    for m in marcas(s):
        enc = m.get("encode", {}).get("update", {})
        if enc.get("text", {}).get("field") == "detalhe":
            enc["limit"] = {"signal": "max(40, width - 94 - 176)"}
    linha = marca(s, "linha")
    base = [("Ativo", "datum.titulo")]
    depois = [("Balança", "datum.Balanca && datum.Balanca != 'Sem vínculo' ? datum.Balanca"
                          " : datum.CompartilhadaTexto ? datum.CompartilhadaTexto + ' (pelas observações)' : 'sem vínculo'"),
              ("Diretoria", "datum.Diretoria"), ("Área", "datum.Area"),
              ("Última calibração", "datum.UltimaTexto || '—'"),
              ("Próxima calibração", "datum.ProximaTexto || 'Sem data'"), ("Prazo", "datum.prazo")]
    balanca = objeto([("Ativo", "datum.titulo"), ("Diretoria", "datum.Diretoria"), ("Área", "datum.Area"),
                      ("Última calibração", "datum.UltimaTexto || '—'"),
                      ("Próxima calibração", "datum.ProximaTexto || 'Sem data'"), ("Prazo", "datum.prazo")])
    linha["encode"]["update"]["tooltip"]["signal"] = "datum.TipoAtivo == 'Balança' ? " + balanca + " : " + ramos_peso(base, depois)
    return s


def agenda():
    s = ler("agenda-semanal.json")
    s["description"] += (" Rotas (aprovado em 01/12/2026): campos Rotas ('Rotas na Agenda' = rotas distintas dos pesos da semana)"
                         " e RotasAtraso ('Rotas Atrasadas na Agenda', total, igual em todas as linhas); só na dica.")
    at = conjunto(s, "atrasoTotal")
    agg = next(t for t in at["transform"] if t["type"] == "aggregate")
    at["transform"].insert(at["transform"].index(agg),
                           {"type": "formula", "as": "ra", "expr": "isValid(datum.RotasAtraso) ? datum.RotasAtraso : 0"})
    agg["fields"].append("ra"); agg["ops"].append("max"); agg["as"].append("Rotas")
    se = conjunto(s, "semanas")
    se["transform"].insert(2, {"type": "formula", "as": "Rotas", "expr": "isValid(datum.Rotas) ? datum.Rotas : 0"})
    faixa = marca(s, "faixa")
    faixa["encode"]["update"]["tooltip"]["signal"] = (
        "datum.Pesos > 0 ? {'Coluna': datum.ehAtraso ? 'Atrasadas' : datum.Semana, 'Balanças': datum.Balancas,"
        " 'Pesos': datum.Pesos + (datum.Rotas == 1 ? ' em 1 rota' : ' em ' + datum.Rotas + ' rotas')}"
        " : {'Coluna': datum.ehAtraso ? 'Atrasadas' : datum.Semana, 'Balanças': datum.Balancas, 'Pesos': datum.Pesos}")
    barra = marca(s, "barra")
    barra["encode"]["update"]["tooltip"]["signal"] = (
        "datum.tipo == 'Pesos' && datum.qtd > 0 ? {'Coluna': datum.ehAtraso ? 'Atrasadas' : datum.Semana, 'Tipo': datum.tipoRotulo,"
        " 'Calibrações': datum.qtd, 'Rotas': datum.Rotas}"
        " : {'Coluna': datum.ehAtraso ? 'Atrasadas' : datum.Semana, 'Tipo': datum.tipoRotulo, 'Calibrações': datum.qtd}")
    return s


def main():
    propostas = {"arvore": arvore(), "lista": lista(), "agenda": agenda()}
    nomes = {"arvore": "arvore-ativos.json", "lista": "proximas-calibracoes.json", "agenda": "agenda-semanal.json"}
    for k, spec in propostas.items():
        (AQUI / nomes[k]).write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    specs = {
        "cartoes": ler("cartoes-situacao.json"),
        "arvoreAtual": ler("arvore-ativos.json"), "arvore": propostas["arvore"],
        "listaAtual": ler("proximas-calibracoes.json"), "lista": propostas["lista"],
        "agendaAtual": ler("agenda-semanal.json"), "agenda": propostas["agenda"],
    }
    (PROTO / "specs.js").write_text("// Gerado por deneb/gera_specs.py — não editar à mão.\nwindow.SPECS = "
                                    + json.dumps(specs, ensure_ascii=False) + ";\n", encoding="utf-8")
    print("ok")


if __name__ == "__main__":
    main()
