"""Monta o rascunho da spec da árvore com rotas a partir da spec em vigor (deneb/arvore-ativos.json, só leitura).

Uso (na raiz do projeto):  python -I prototipos/arvore-rotas/deneb/gera_spec.py
Saídas, só dentro de prototipos/arvore-rotas/:
- deneb/arvore-ativos.json: rascunho da spec nova (não é a fonte da verdade; só vale depois de aprovado);
- specs.js: as 4 specs embutidas (o protótipo abre por file://, sem fetch);
- vendor/vega-bundle.js: Vega 6.x vindo do pacote vl-convert (mesma biblioteca que o Deneb usa).
A spec é montada por patch para o diff com a atual ficar visível e pequeno.
"""
import json
import pathlib
import re

AQUI = pathlib.Path(__file__).resolve().parent
PROTO = AQUI.parent
DENEB = PROTO.parent.parent / "deneb"


def ler(nome):
    return json.loads((DENEB / nome).read_text(encoding="utf-8"))


def formula(campo, expr):
    return {"type": "formula", "as": campo, "expr": expr}


def conjunto(spec, nome):
    return next(d for d in spec["data"] if d["name"] == nome)


def troca_formula(d, campo, expr):
    for t in d["transform"]:
        if t.get("type") == "formula" and t["as"] == campo:
            t["expr"] = expr
            return
    raise KeyError(campo)


def sinal(spec, nome):
    return next(s for s in spec["signals"] if s["name"] == nome)


CAMPOS_ROTA = [
    formula("rota", "datum.Rota ? datum.Rota : 'SEM ROTA'"),
]


def por_rota(chave_lugar, comp):
    """Campos comuns às linhas de peso: em que balança (lugar) e em que rota cada uma aparece."""
    return [
        formula("nivel", "5"),
        formula("chaveLugar", chave_lugar),
        formula("qComp", comp),
        formula("idR", "datum.idB + '>R>' + datum.rota"),
        formula("oR", "datum.rota"),
    ]


def monta():
    s = ler("arvore-ativos.json")
    s["description"] = (
        "RASCUNHO do protótipo prototipos/arvore-rotas. Árvore de ativos: Diretoria > Área > Balança > Rota > Peso. "
        "Rota não é ativo: não conta nos totais de balanças/pesos nem nos cartões; a situação dela é a soma das calibrações dos pesos. "
        "Rota compartilhada aparece sob cada balança citada, marcada '(compartilhada)', só com os pesos que se aplicam àquela balança; os pesos contam uma vez nos totais. "
        "Pesos sem balança: 'Pesos não vinculados' da área > Rota > Peso. Clicar na rota seleciona os pesos dela naquela balança (filtro cruzado). "
        "Campos novos em relação à spec atual: Rota, RotaDescricao, RotaTexto, RotaProxTexto, RotaAtrasoDias, CompartilhadaDetalhe (|chave~TAG~área~diretoria|...)."
    )

    # ----- geometria: 1 nível a mais; recuo menor e colunas 36 px à direita compensam -----
    sinal(s, "recuo")["value"] = 20
    sinal(s, "xBarra")["update"] = "width - 316"
    sinal(s, "xSelo")["update"] = "width - 316"
    sinal(s, "larguraSelo")["value"] = 104
    # Só no protótipo: compara rótulo por código e por texto. A spec final fica com um dos dois.
    s["signals"].insert(0, {"name": "rotuloRota", "value": "codigo"})

    # ----- dados -----
    base = conjunto(s, "base")
    base["transform"][1:1] = CAMPOS_ROTA

    # Compartilhados: a balança citada vem na própria linha (CompartilhadaDetalhe), não mais por lookup nas balanças
    # do conjunto filtrado. Assim a rota compartilhada não some quando a balança está fora do filtro.
    nC = {"name": "nC", "source": "base", "transform": [
        {"type": "filter", "expr": "datum.compart"},
        formula("listaBal", "split(slice(datum.CompartilhadaDetalhe, 1, -1), '|')"),
        {"type": "flatten", "fields": ["listaBal"], "as": ["itemBal"]},
        formula("partesBal", "split(datum.itemBal, '~')"),
        formula("chaveBal", "datum.partesBal[0]"),
        formula("bTag", "datum.partesBal[1]"),
        formula("area", "datum.partesBal[2]"),
        formula("dir", "datum.partesBal[3]"),
        formula("oD", "datum.dir"),
        formula("idD", "'D>' + datum.dir"),
        formula("idA", "datum.idD + '>' + datum.area"),
        formula("idB", "datum.idA + '>' + datum.chaveBal"),
        formula("bOrdem", "datum.bTag + '>' + datum.chaveBal"),
        formula("noGrupo", "false"),
        formula("id", "'C>' + datum.ChaveAtivo + '>' + datum.chaveBal"),
        formula("balancaLugar", "datum.bTag"),
        formula("rotulo", "datum.Peso"),
        formula("oA", "datum.area"),
        formula("oB", "datum.bOrdem"),
        formula("oP", "datum.Peso + '>' + datum.ChaveAtivo"),
        formula("cod", "datum.codAtivo"),
        formula("nSel", "datum.qSel"),
        formula("filtro", "'datum.ChaveAtivo == _{ChaveAtivo}_'"),
        *por_rota("datum.chaveBal", "1"),
    ]}
    i = s["data"].index(conjunto(s, "balancasRef"))
    s["data"][i] = nC                                   # balancasRef deixa de ser necessário
    s["data"].remove(next(d for d in s["data"] if d["name"] == "nC" and d is not nC))

    # Balança: linhas próprias + balanças citadas por compartilhados (podem estar fora do filtro: ficam sem selo).
    nB = conjunto(s, "nB")
    i = s["data"].index(nB)
    s["data"][i:i] = [
        {"name": "bProprios", "source": "base", "transform": [{"type": "filter", "expr": "!datum.naoVinc && !datum.compart"}]},
        {"name": "bDeCompart", "source": "nC", "transform": [
            formula("ChaveBalanca", "datum.chaveBal"), formula("Balanca", "datum.bTag"), formula("ordemBalanca", "datum.bOrdem"),
            formula("ehBalanca", "0"), formula("ehPeso", "0"), formula("qV", "0"), formula("q30", "0"), formula("qOk", "0"),
            formula("qSd", "0"), formula("qSel", "0"), formula("codBalanca", "null"),
        ]},
    ]
    nB["source"] = ["bProprios", "bDeCompart"]
    nB["transform"].pop(0)                              # o filtro antigo foi para bProprios

    # Pesos: nível 5, com a rota. O rótulo perde "Peso · " (o círculo P já diz o nível).
    nP = conjunto(s, "nP")
    troca_formula(nP, "rotulo", "datum.Peso")
    nP["transform"] = [t for t in nP["transform"] if t.get("as") != "nivel"]
    nP["transform"] += [formula("balancaLugar", "datum.Balanca"), *por_rota("datum.ChaveBalanca", "0")]

    nG = conjunto(s, "nG")
    troca_formula(nG, "rotulo", "datum.Peso")
    nG["transform"] = [t for t in nG["transform"] if t.get("as") != "nivel"]
    nG["transform"] += [formula("balancaLugar", "'Pesos não vinculados'"), *por_rota("datum.ChaveBalanca", "0")]

    # Rota (nível 4), agregada a partir das linhas de peso de cada lugar.
    i = s["data"].index(conjunto(s, "nos"))
    s["data"][i:i] = [
        {"name": "rotaTotais", "source": "base", "transform": [
            {"type": "filter", "expr": "datum.ehPeso == 1"},
            {"type": "aggregate", "groupby": ["rota"], "ops": ["count"], "as": ["nTotalRota"]},
        ]},
        {"name": "nR", "source": ["nP", "nC", "nG"], "transform": [
            {"type": "aggregate",
             "groupby": ["idD", "idA", "idB", "idR", "dir", "oD", "oA", "oB", "oR", "rota", "chaveLugar"],
             "fields": ["ehPeso", "qV", "q30", "qOk", "qSd", "qSel", "qComp", "RotaDescricao", "RotaTexto", "RotaProxTexto",
                        "RotaAtrasoDias", "CompartilhadaTexto", "balancaLugar", "area"],
             "ops": ["sum", "sum", "sum", "sum", "sum", "sum", "sum", "max", "max", "max", "max", "max", "max", "max"],
             "as": ["nP", "nV", "n30", "nOk", "nSd", "nSel", "nComp", "RotaDescricao", "RotaTexto", "RotaProxTexto",
                    "RotaAtrasoDias", "compTexto", "balancaLugar", "area"]},
            {"type": "lookup", "from": "rotaTotais", "key": "rota", "fields": ["rota"], "values": ["nTotalRota"], "as": ["nTotalRota"]},
            formula("nivel", "4"),
            formula("noGrupo", "false"),
            formula("nB", "0"),
            formula("id", "datum.idR"),
            formula("rotulo", "(rotuloRota == 'texto' && datum.RotaTexto ? datum.RotaTexto : datum.rota) + (datum.nComp > 0 ? ' (compartilhada)' : '')"),
            formula("oP", "''"),
            formula("filtro", "\"(datum.Rota || 'SEM ROTA') == _{rota}_ && (datum.ChaveBalanca == _{chaveLugar}_ || indexof(datum.Compartilhada || '', '|' + _{chaveLugar}_ + '|') >= 0)\""),
        ]},
        {"name": "rPorBal", "source": "nR", "transform": [
            {"type": "aggregate", "groupby": ["idB"], "ops": ["count"], "as": ["nRotas"]},
        ]},
    ]

    nos = conjunto(s, "nos")
    nos["source"] = ["nD", "nA", "nB", "nNV", "nR", "nP", "nC", "nG"]
    nos["transform"][0]["expr"] = (
        "datum.nivel == 1 || (indexof(alternados, '#' + datum.idD + '#') < 0 && (datum.nivel == 2 || "
        "(indexof(alternados, '#' + datum.idA + '#') >= 0 && (datum.nivel == 3 || "
        "(indexof(alternados, '#' + datum.idB + '#') >= 0 && (datum.nivel == 4 || indexof(alternados, '#' + datum.idR + '#') >= 0))))))"
    )
    nos["transform"][1:1] = [
        formula("oR", "datum.oR ? datum.oR : ''"),
        {"type": "lookup", "from": "nR", "key": "idR", "fields": ["idR"], "values": ["nComp", "nP"], "as": ["rComp", "rP"]},
        {"type": "lookup", "from": "rPorBal", "key": "idB", "fields": ["idB"], "values": ["nRotas"], "as": ["nRotas"]},
        # Peso marcado só na rota mista (sob A-1: 16 de 32); sob A-2 e C-13/C-14 a linha da rota já diz.
        formula("marcaComp", "datum.nivel == 5 && datum.qComp == 1 && datum.rComp < datum.rP"),
    ]
    janela = next(t for t in nos["transform"] if t["type"] == "window")
    janela["sort"]["field"] = ["oD", "oA", "oB", "oR", "oP"]
    janela["sort"]["order"] = ["ascending"] * 5
    troca_formula(nos, "total", "datum.nivel < 5 ? datum.nB + datum.nP : 1")
    troca_formula(nos, "letra", "datum.nivel == 1 ? 'D' : datum.nivel == 2 ? 'A' : datum.noGrupo ? '!' : datum.nivel == 3 ? 'B' : datum.nivel == 4 ? 'R' : 'P'")
    troca_formula(nos, "corCirculo", "datum.noGrupo ? '#56697A' : datum.nivel == 1 ? '#123E60' : datum.nivel == 2 ? '#0057A5' : datum.letra == 'B' ? '#1F7BB0' : datum.letra == 'R' ? '#C5D8EA' : '#E3EBF0'")
    troca_formula(nos, "comSelo", "datum.nivel == 5 || (datum.nivel == 3 && !datum.noGrupo && isValid(datum.cod))")
    troca_formula(nos, "direita", (
        "datum.nivel <= 2 || datum.noGrupo ? (datum.nB + ' bal. · ' + datum.nP + (datum.nP == 1 ? ' peso' : ' pesos')) : "
        "datum.nivel == 3 ? (datum.nP + (datum.nC || 0) == 0 ? 'sem pesos' : (datum.nP + (datum.nC || 0)) + (datum.nP + (datum.nC || 0) == 1 ? ' peso' : ' pesos')) : "
        "datum.nivel == 4 ? (datum.nP < datum.nTotalRota ? datum.nP + ' de ' + datum.nTotalRota + ' pesos' : datum.nP + (datum.nP == 1 ? ' peso' : ' pesos')) : "
        "(datum.marcaComp ? 'compart. · ' : '') + (datum.ProximaTexto ? 'Próx. ' + datum.ProximaTexto : 'Sem data')"
    ))
    troca_formula(nos, "sel", "datum.id == noSelecionado || (datum.nivel == 5 ? datum.nSel == 1 : datum.nSel > 0 && datum.nSel == datum.nB + datum.nP)")

    # ----- marcas -----
    subtitulo = next(m for m in s["marks"] if m["type"] == "text" and "Diretoria › Área" in json.dumps(m, ensure_ascii=False))
    subtitulo["encode"]["update"]["text"]["value"] = "Diretoria › Área › Balança › Rota › Peso · + / − expande · clique na linha para filtrar"

    corpo = next(m for m in s["marks"] if m.get("name") == "corpo")
    for m in corpo["marks"]:
        for campo, valor in m["encode"]["update"].items():
            if isinstance(valor, dict) and "signal" in valor:
                sinal_ = valor["signal"]
                sinal_ = sinal_.replace("(datum.nivel <= 2 || datum.noGrupo)", "(datum.nivel <= 2 || datum.noGrupo || datum.nivel == 4)")
                sinal_ = sinal_.replace("datum.nivel == 4 || (datum.nivel == 3 && !datum.noGrupo", "datum.nivel == 5 || (datum.nivel == 3 && !datum.noGrupo")
                sinal_ = sinal_.replace("datum.corCirculo == '#E3EBF0' ?", "datum.corCirculo == '#E3EBF0' || datum.corCirculo == '#C5D8EA' ?")
                sinal_ = sinal_.replace("max(40, xBarra - datum.x0 - 56 - 12)", "max(40, xBarra - datum.x0 - 56 - 8)")
                valor["signal"] = sinal_
    linha = next(m for m in corpo["marks"] if m.get("name") == "linha")
    balanca_peso = "'Balança': datum.compart ? datum.CompartilhadaTexto + ' (pelas observações)' : datum.ehPeso ? datum.Balanca : '—'"
    resto_peso = "'Área': datum.area, 'Rota': datum.rota, 'Situação': datum.Situacao, 'Última calibração': datum.UltimaTexto || '—', 'Próxima calibração': datum.ProximaTexto || 'Sem data'"
    linha["encode"]["update"]["tooltip"]["signal"] = (
        "datum.nivel == 4 ? {'Rota': datum.rota, 'Descrição': datum.RotaDescricao || '—', "
        "'Balança': datum.nComp > 0 ? datum.compTexto + ' (compartilhada)' : datum.balancaLugar, "
        "'Pesos': datum.nP < datum.nTotalRota ? datum.nP + ' de ' + datum.nTotalRota + ' da rota se aplicam a esta balança' : datum.nP, "
        "'Pesos vencidos': datum.nV, 'Pesos até 30 dias': datum.n30, 'Pesos em dia': datum.nOk, "
        "'Serviço da rota (outra data)': (datum.RotaProxTexto || 'Sem data') + (datum.RotaAtrasoDias > 0 ? ' · atrasado há ' + datum.RotaAtrasoDias + ' dias' : ''), "
        "'Sobre a data': 'Cadência da atividade (aba ATIVIDADES). A situação da linha vem das calibrações dos pesos.'} : "
        "datum.nivel < 4 ? {'Nó': datum.rotulo, 'Balanças': datum.nB, 'Pesos': datum.nivel == 3 ? datum.nP + (datum.nC || 0) : datum.nP, "
        "'Rotas': datum.nivel == 3 ? (datum.nRotas || 0) : '—', "
        "'Pesos compartilhados': datum.nivel == 3 ? (datum.nC || 0) : '—', 'Vencidas': datum.nV, 'Até 30 dias': datum.n30, 'Em dia': datum.nOk, 'Sem data': datum.nSd} : "
        f"datum.ehPeso && datum.AssetDescricao ? {{'Ativo': datum.rotulo, 'Descrição': datum.AssetDescricao, {balanca_peso}, {resto_peso}}} : "
        f"{{'Ativo': datum.rotulo, {balanca_peso}, {resto_peso}}}"
    )
    texto_direita = next(m for m in corpo["marks"] if m["type"] == "text" and m["encode"]["update"].get("text", {}).get("field") == "direita")
    texto_direita["encode"]["update"]["limit"]["value"] = 190
    return s


def main():
    nova = monta()
    (AQUI / "arvore-ativos.json").write_text(json.dumps(nova, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    specs = {
        "arvoreNova": nova,
        "arvoreAtual": ler("arvore-ativos.json"),
        "cartoes": ler("cartoes-situacao.json"),
        "agenda": ler("agenda-semanal.json"),
        "lista": ler("proximas-calibracoes.json"),
    }
    (PROTO / "specs.js").write_text("// Gerado por deneb/gera_spec.py — não editar à mão.\nwindow.SPECS = "
                                    + json.dumps(specs, ensure_ascii=False) + ";\n", encoding="utf-8")
    import vl_convert
    (PROTO / "vendor").mkdir(exist_ok=True)
    pacote = vl_convert.javascript_bundle()
    # O pacote expõe window.vega como nulo: aponta para o objeto que tem View, parse e expressionFunction.
    nome_vega = re.search(r"const (\w+)=function\(\)\{return\{Dataflow:", pacote).group(1)
    pacote = pacote.replace("window.vega=__default;", f"window.vega={nome_vega};")
    (PROTO / "vendor" / "vega-bundle.js").write_text(
        f"// Vega {vl_convert.get_vega_version()} empacotado pelo vl-convert {vl_convert.__version__} (licença BSD-3-Clause).\n"
        + pacote, encoding="utf-8")
    print("ok")


if __name__ == "__main__":
    main()
