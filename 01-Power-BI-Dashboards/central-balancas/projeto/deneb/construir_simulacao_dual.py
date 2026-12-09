"""Constrói as duas specs Vega da página Simulação dual (Ideal x Planejado): simulacao.json e simulacao-lista.json.

Protótipo aprovado em 23/11/2026: prototipos/simulacao-dual/. As specs JSON desta pasta são a fonte da verdade: este script só
as escreve (expressões repetitivas, como o formato pt-BR e a soma de capacidade por dia, ficam num lugar só).
Uso:  python -I deneb/construir_simulacao_dual.py        (depois: python -I deneb/gerar_pagina.py, com o Desktop fechado)

Campos do dataset (nomes das projeções em gerar_pagina.py):
  gráfico  Semana, Ordem, Per, Origem, VisaoSel, HH, HHAtraso, Ocorr, Atras, Semanas, Ref, Ini, Fim, Tecnicos, HorasUteis,
           HorasSabado, Aviso, Reag, WOReag, Cobertura, HHWO, HHGrade, Extracao
  lista    Data, Ordem, AssetNumber, TagAtivo, Per, Origem, WorkOrder, StatusWO, Visao, Pessoas, DescricaoLegivel, Localizacao,
           DepartamentoWO, HorarioWO, Area, Diretoria, VisaoSel, HH, HHAtraso, Dias, Filtro,
           TecnicosL, HorasUteisL, HorasSabadoL, IniL, FimL, Reag
"""
import json
import pathlib

DENEB = pathlib.Path(__file__).resolve().parent

# ---- tokens do design system EMPRESAX ----
AZUL, TITULO, TEXTO, SEC, BORDA, BORDA_AZUL = "#0057A5", "#123E60", "#163247", "#566978", "#E3EBF0", "#C5D8EA"
BLOCO, PAGINA, GRADE = "#E6EFF8", "#F3F7F9", "#EEF2F5"
VENCIDA, VENCIDA_TXT, EM_DIA, EM_DIA_TXT, ATENCAO_TXT = "#D84A52", "#B83740", "#239874", "#17694F", "#8A5A00"
# Periodicidade = sequencial azul (serie-seq-1…4); a série clara #A9C6E8 (1,76:1 sobre branco) leva contorno #5590CC (3,36:1).
PER = {336: ("#092340", "#092340", "Anual", "336 d"), 168: ("#0057A5", "#0057A5", "Semestral", "168 d"),
       84: ("#5590CC", "#5590CC", "Trimestral", "84 d"), 7: ("#A9C6E8", "#5590CC", "Semanal", "7 d")}
ORDEM_PER = [336, 168, 84, 7]
OUTRA = ("#7D8D99", "#566978")
OPAC_SIM = 0.42
DIA, SEMANA_MS = 86400000, 604800000


# ---------- auxiliares ----------
def F(x, casas=1):
    """Número em pt-BR (1.234,5) a partir de uma expressão Vega."""
    return ("replace(replace(replace(format(%s, ',.%d~f'), regexp(',', 'g'), '§'), regexp('[.]', 'g'), ','), regexp('§', 'g'), '.')"
            % (x, casas))


def cor_per(campo, i=0):
    """Expressão de cor (fill = 0, contorno = 1) da periodicidade em `campo`."""
    partes = ["%s == %d ? '%s'" % (campo, p, PER[p][i]) for p in ORDEM_PER]
    return " : ".join(partes) + " : '%s'" % OUTRA[i]


def nome_per(campo):
    partes = ["%s == %d ? '%s · %s'" % (campo, p, PER[p][2], PER[p][3]) for p in ORDEM_PER]
    return " : ".join(partes) + " : (%s ? %s + ' d' : 'Sem periodicidade')" % (campo, campo)


def v(x):
    return {"value": x}


def s(x):
    return {"signal": x}


def enc(**kw):
    """Codifica propriedades: str que começa com '=' vira signal; resto vira value."""
    out = {}
    for k, val in kw.items():
        k = k.rstrip("_")
        if isinstance(val, dict):
            out[k] = val
        elif isinstance(val, str) and val.startswith("="):
            out[k] = s(val[1:])
        else:
            out[k] = v(val)
    return out


def texto(x, y, conteudo, tam=14, cor=TEXTO, negrito=False, align="left", base="alphabetic", op=None, limit=None,
          tip=None, nome=None, de=None, cursor=None, interativo=None):
    e = enc(x=x, y=y, text=conteudo, font="Arial", fontSize=tam, fontWeight="bold" if negrito else "normal", fill=cor,
            align=align, baseline=base)
    if op is not None:
        e["opacity"] = s(op) if isinstance(op, str) else v(op)
    if limit is not None:
        e["limit"] = s(limit) if isinstance(limit, str) else v(limit)
    if tip is not None:
        e["tooltip"] = s(tip) if not isinstance(tip, dict) else tip
        e["cursor"] = v("help")
    if cursor:
        e["cursor"] = v(cursor)
    m = {"type": "text", "interactive": bool(tip) if interativo is None else interativo, "encode": {"update": e}}
    if nome:
        m["name"] = nome
    if de:
        m["from"] = {"data": de}
    return m


def retangulo(x, y, w, h, preenche="transparent", contorno=None, largura=1, raio=0, op=None, y2=None, nome=None, de=None,
              interativo=False, tip=None, cursor=None, dash=None, fill_op=None, hover=None):
    e = enc(x=x, y=y, fill=preenche, cornerRadius=raio)
    e["width"] = enc(w=w)["w"]
    if y2 is not None:
        e["y2"] = enc(y2=y2)["y2"]
    else:
        e["height"] = enc(h=h)["h"]
    if contorno:
        e["stroke"] = enc(c=contorno)["c"]
        e["strokeWidth"] = enc(c=largura)["c"]
    if dash:
        e["strokeDash"] = dash if isinstance(dash, dict) else v(dash)
    if op is not None:
        e["opacity"] = s(op) if isinstance(op, str) else v(op)
    if fill_op is not None:
        e["fillOpacity"] = s(fill_op) if isinstance(fill_op, str) else v(fill_op)
    if tip:
        e["tooltip"] = s(tip)
    if cursor:
        e["cursor"] = v(cursor)
    m = {"type": "rect", "interactive": interativo, "encode": {"update": e}}
    if hover:
        m["encode"]["hover"] = hover
    if nome:
        m["name"] = nome
    if de:
        m["from"] = {"data": de}
    return m


def regua(x, x2, y, y2=None, cor=BORDA, largura=1, dash=None, op=None, de=None, nome=None):
    e = enc(x=x, x2=x2, y=y, y2=y if y2 is None else y2, stroke=cor, strokeWidth=largura)
    if dash:
        e["strokeDash"] = v(dash)
    if op is not None:
        e["opacity"] = s(op) if isinstance(op, str) else v(op)
    m = {"type": "rule", "interactive": False, "encode": {"update": e}}
    if de:
        m["from"] = {"data": de}
    if nome:
        m["name"] = nome
    return m


def circulo(x, y, r, cor, op=None):
    e = enc(x=x, y=y, shape="circle", size=(2 * r) ** 2, fill=cor)
    if op is not None:
        e["opacity"] = s(op) if isinstance(op, str) else v(op)
    return {"type": "symbol", "interactive": False, "encode": {"update": e}}


def soma_dias(inicio, cond_dia, valor_dia):
    """Soma (dias 0..6 a partir de `inicio`) de valor_dia(j) onde cond_dia(j); expressões Vega."""
    return " + ".join("(%s ? %s : 0)" % (cond_dia(j), valor_dia(j)) for j in range(7))


def horas_dia(j, hu="horasUteis", hs="horasSabado"):
    return hu if j < 5 else hs if j == 5 else "0"


def animacao(extra_final=""):
    return [
        {"name": "duracaoEntrada", "value": 600},
        {"name": "passoEntrada", "value": 15},
        {"name": "t0", "init": "now()"},
        {"name": "t", "init": "now()", "on": [{"events": {"type": "timer", "throttle": 40},
                                                "update": "t - t0 < duracaoEntrada + 30 * passoEntrada + 80 ? now() : t"}]},
        {"name": "entrada", "update": "duracaoEntrada > 0 ? t - t0 : 1e9"},
        {"name": "pEntrada", "update": "(1 - pow(1 - clamp(entrada / duracaoEntrada, 0, 1), 3))"},
        {"name": "pResumo", "update": "(1 - pow(1 - clamp(entrada / (duracaoEntrada * 0.7), 0, 1), 3))"},
    ]


def sig(nome, update=None, value=None, on=None):
    d = {"name": nome}
    if update is not None:
        d["update"] = update
    if value is not None:
        d["value"] = value
    if on:
        d["on"] = on
    return d


# ---------- dica da linha com os dados da WO (protótipo prototipos/dicas-wo/ aprovado em 02/12/2026) ----------
# Lista do Horizonte e grade da Programação usam a MESMA dica. O Deneb mostra a dica como chave–valor na ordem escrita
# (Object.entries) e poda chave com valor undefined: linha sem valor some (datum.__nada). Sem chave "title" (não é especial no Deneb).
STATUS_WO = {"Released": "liberada", "Unreleased": "não liberada", "On Hold": "em espera", "Draft": "rascunho",
             "Complete": "concluída", "Complete - No Charges": "concluída sem custo", "Closed": "fechada",
             "Cancelled": "cancelada", "Cancelled By PM": "cancelada pelo PM", "Pending Close": "aguardando fechamento"}
NADA = "datum.__nada"


def _js(txt):
    return "'" + txt.replace("\\", "\\\\").replace("'", "\\'") + "'"


def dica_wo(wo, status, atraso, reag, coberta, desc, per, data, hh, pessoas, ativo, local, area, diretoria, dep, horario):
    """Objeto da dica (expressão Vega) de uma ocorrência. Argumentos = expressões Vega:
    wo: nº da WO em texto ('' sem WO) · status: StatusWO · atraso: dias de atraso (> 0 só na atrasada) · reag: 'dd/mm' do plano
    quando a WO foi reagendada ('' se não) · coberta: (sem WO, visão Ideal) data já coberta por WO = Atividade_Ocorrencia[Visao] "Ideal" ·
    desc: DescricaoLegivel · per: periodicidade em dias · data: ms (meio-dia) · hh, pessoas · ativo: Asset Number · local: LOCALIZAÇÃO ·
    area, diretoria · dep: Owning Department · horario: HorarioWO."""
    dic = "{" + ", ".join("%s: %s" % (_js(k), _js(val)) for k, val in STATUS_WO.items()) + "}"
    st = "(isValid(%s) && %s != '' ? (%s[%s] || lower(%s)) : '')" % (status, status, dic, status, status)
    atr = "((%s) > 0 ? ' · atrasada há ' + (%s) + ((%s) == 1 ? ' dia' : ' dias') : '')" % (atraso, atraso, atraso)
    tem = "(%s) != ''" % wo
    linha_wo = ("%s ? (%s) + (%s != '' ? ' · ' + %s : '') + %s + ((%s) != '' ? ' · reagendada (plano: ' + (%s) + ')' : '') : "
                "((%s) ? 'já lançada no eAM (veja na visão Planejado)' : 'ainda sem WO: falta lançar no eAM') + %s"
                % (tem, wo, st, st, atr, reag, reag, coberta, atr))
    ok = lambda x: "(isValid(%s) && trim('' + %s) != '')" % (x, x)
    dias = "['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'][day(%s)]" % data
    linha_data = ("%s + ' ' + timeFormat(%s, '%%d/%%m/%%Y') + ((%s) > 0 ? ' · a cada ' + (%s) + ' dias' : '') + (%s ? '' : ' (plano do eAM)')"
                  % (dias, data, per, per, tem))
    pe = "((%s) > 0 ? (%s) : 1)" % (pessoas, pessoas)
    linha_hh = (F(hh) + " + ' HH (' + %s + (%s == 1 ? ' pessoa' : ' pessoas') + ' × ' + %s + ' h)'" % (pe, pe, F("(%s) / %s" % (hh, pe))))
    onde0 = ("(%s ? trim('' + %s) : '') + (%s ? (%s ? ' · ' : '') + %s : '') + (%s && %s != %s ? ((%s || %s) ? ' · ' : '') + %s : '')"
             % (ok(local), local, ok(area), ok(local), area, ok(diretoria), diretoria, area, ok(local), ok(area), diretoria))
    onde = "(length(%s) > 60 ? slice(%s, 0, 59) + '…' : %s)" % (onde0, onde0, onde0)
    return ("{'WO': " + linha_wo
            + ", 'Atividade': " + ok(desc) + " ? " + desc + " : " + NADA
            + ", 'Data': " + linha_data
            + ", 'Início e fim': " + tem + " && " + ok(horario) + " ? " + horario + " : " + NADA
            + ", 'HH': " + linha_hh
            + ", 'Asset Number': " + ok(ativo) + " ? " + ativo + " : " + NADA
            + ", 'Onde': " + onde + " != '' ? " + onde + " : " + NADA
            + ", 'Departamento da WO': " + tem + " && " + ok(dep) + " ? " + dep + " : " + NADA + "}")


# jargão das dicas do gráfico (protótipo dicas-wo): grade da Quasar → plano do eAM, Sched → data programada
JARGAO = [("fora da grade da própria atividade (grade =", "fora do plano da própria atividade (plano ="), ("da grade da Quasar", "do plano do eAM"), ("pela grade da Quasar", "pelo plano do eAM"),
          ("a grade da Quasar não muda", "o plano do eAM não muda"), ("'Próxima Execução da Quasar", "'Próxima execução no eAM"),
          ("Próxima Execução da Quasar", "próxima execução no eAM"), ("grade da Quasar", "plano do eAM"),
          ("Sched Start", "data programada"), ("Sched", "data programada"), ("na Quasar", "no eAM"), ("Quasar", "eAM")]


def jargao(t):
    for de, para in JARGAO:
        t = t.replace(de, para)
    return t


def grava(nome, spec):
    (DENEB / nome).write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    print("gravado", nome)


# =====================================================================================================================
# GRÁFICO + RESUMO (simulacao.json)
# =====================================================================================================================
def spec_grafico():
    PK = "(1 - pow(1 - clamp((entrada - min(datum.k, 30) * passoEntrada) / duracaoEntrada, 0, 1), 3))"
    data_mmdd = lambda x: "timeFormat(%s, '%%d/%%m')" % x
    data_dmy = lambda x: "timeFormat(%s, '%%d/%%m/%%Y')" % x

    descricao = (
        "Simulação dual (protótipo aprovado em 23/11/2026): a demanda de HH cabe na capacidade? Visão Ideal (grade da Quasar) ou "
        "Planejado (WOs do eAM + o que falta lançar), escolhida no segmentador nativo Param_Visao (sem seleção = Planejado). "
        "Resumo (conclusão + demanda, capacidade, folga, cobertura de WO) e gráfico por semana ISO: barras empilhadas por "
        "periodicidade (serie-seq do design system); no Planejado, WO sólida e 'a lançar' esmaecida com contorno tracejado; folga "
        "até a linha de capacidade; coluna 'Atrasadas' (estoque de hoje, fora das semanas) só com N > 0; selo âmbar de alertas "
        "(Aviso da Simulação, WOs reagendadas); rodapé com a data da extração do eAM e 'último serviço estimado'. Clique numa semana "
        "(ou na coluna Atrasadas) filtra a lista (filtro cruzado em Ordem / HHAtraso > 0); 2º clique limpa. "
        "Campos: Semana, Ordem (Atividade_Ocorrencia[SemanaISO]/[SemanaISOOrdem]), Per (PeriodicidadeDias), Origem (WO | Simulada), "
        "VisaoSel ([Visão Selecionada]), HH ([HH no Horizonte]), HHAtraso ([HH Atrasado]), Ocorr ([Ocorrências no Horizonte]), "
        "Atras ([Atividades Atrasadas]), Semanas ([Horizonte (Semanas)]), Ref ([Data de Referência]), Ini ([Início da Análise]), "
        "Fim ([Fim da Análise]), Tecnicos ([Técnicos]), HorasUteis ([Horas Seg-Sex]), HorasSabado ([Horas Sábado]), Aviso "
        "([Aviso da Simulação]), Reag ([TAGs com WO Reagendada]), WOReag ([WOs Reagendadas]), Cobertura ([Cobertura de WO]), "
        "HHWO ([HH Lançado (WO)]), HHGrade ([HH da Grade]), Extracao ([Data da Extração eAM]). Sem passado: a fonte (Quasar + WOs) "
        "não tem execução registrada. Entrada ao carregar: resumo contando, barras crescendo por semana; duracaoEntrada = 0 desliga.")

    sinais = animacao() + [
        sig("resumoA", value=112),
        sig("painelY", "resumoA + 12"),
        sig("painelA", "height - painelY"),
        sig("plotX", value=64),
        sig("plotY", "painelY + 112"),
        sig("plotH", "max(40, painelA - 112 - 92)"),
        sig("d", "length(data('dataset')) ? data('dataset')[0] : {}"),
        sig("ref", "isValid(d.Ref) ? time(toDate(d.Ref)) + 43200000 : now()"),
        sig("fim", "isValid(d.Fim) ? time(toDate(d.Fim)) + 43200000 : ref + 83 * 86400000"),
        sig("ini", "isValid(d.Ini) ? time(toDate(d.Ini)) + 43200000 : ref"),
        sig("fut0", "max(ref, ini)"),
        sig("extracao", "isValid(d.Extracao) ? time(toDate(d.Extracao)) + 43200000 : null"),
        sig("futuroVazio", "fim < fut0"),
        sig("planejado", "(d.VisaoSel || 'Planejado') != 'Ideal'"),
        sig("tecnicos", "isValid(d.Tecnicos) ? d.Tecnicos : 1"),
        sig("horasUteis", "isValid(d.HorasUteis) ? d.HorasUteis : 7"),
        sig("horasSabado", "isValid(d.HorasSabado) ? d.HorasSabado : 0"),
        sig("capCheia", "tecnicos * (5 * horasUteis + horasSabado)"),
        sig("aviso", "d.Aviso || ''"),
        sig("reagTags", "d.Reag || ''"),
        sig("nReag", "d.WOReag || 0"),
        sig("estimado", "indexof(aviso, 'último serviço estimado') >= 0"),
        # semanas ISO da janela (a partir da data de referência ou do início do período, o que vier depois)
        sig("segRef", "fut0 - ((day(fut0) + 6) % 7) * 86400000"),
        sig("segFim", "max(fim, fut0) - ((day(max(fim, fut0)) + 6) % 7) * 86400000"),
        sig("nSemanas", "max(1, round((segFim - segRef) / 604800000) + 1)"),
        sig("r", "length(data('resumo')) ? data('resumo')[0] : {}"),
        sig("demanda", "r.hh || 0"),
        sig("ocorr", "r.oc || 0"),
        sig("hhAtraso", "r.hha || 0"),
        sig("nAtrasadas", "r.at || 0"),
        sig("temAtr", "nAtrasadas > 0 && hhAtraso > 0"),
        sig("atrW", "temAtr ? 88 : 0"),
        sig("plotW", "width - plotX - 124"),
        sig("px", "plotX + atrW"),
        sig("semX0", "px + 8"),
        sig("banda", "(plotW - atrW - 8) / nSemanas"),
        sig("barraW", "max(3, min(56, banda * 0.7))"),
        sig("passoRotulo", "max(1, ceil(48 / banda))"),
        sig("capacidade", "length(data('capTotal')) ? data('capTotal')[0].cap : 0"),
        sig("folgaTot", "round(capacidade) - round(demanda)"),
        sig("nAcima", "length(data('acima'))"),
        sig("maior", "length(data('maiorExcesso')) && data('maiorExcesso')[0].arg ? data('maiorExcesso')[0].arg : {}"),
        sig("pico", "length(data('picoSemana')) && data('picoSemana')[0].arg ? data('picoSemana')[0].arg : {}"),
        sig("primeira", "length(data('primeiraSemana')) && data('primeiraSemana')[0].arg ? data('primeiraSemana')[0].arg : {}"),
        sig("cabe", "nAcima == 0"),
        sig("vazio", "demanda == 0"),
        sig("mx", "length(data('maximos')) ? data('maximos')[0] : {}"),
        sig("yMax", "max(1, mx.total || 0, mx.cap || 0)"),
        sig("magnitude", "pow(10, floor(log(yMax / 4) / LN10))"),
        sig("passoY", "(yMax / 4) / magnitude <= 1 ? magnitude : (yMax / 4) / magnitude <= 2 ? 2 * magnitude : "
                      "(yMax / 4) / magnitude <= 5 ? 5 * magnitude : 10 * magnitude"),
        sig("yTopo", "ceil(yMax * 1.12 / passoY) * passoY"),
        sig("yCapAtr", "plotY + 28"),
        sig("estouraAtr", "temAtr && plotY + plotH - hhAtraso / yTopo * plotH < yCapAtr"),
        # HH da Grade / HH Lançado (WO) são medidas por linha (semana × periodicidade × origem): somar o dataset inteiro.
        sig("hhGrade", "r.hg || 0"),
        sig("hhWO", "r.hw || 0"),
        sig("cobertura", "hhGrade > 0 ? min(1, hhWO / hhGrade) : 0"),
        sig("nSelAtr", "r.sa || 0"),
        sig("semanasSel", "pluck(data('selSemanas'), 'Ordem')"),
        sig("selAtr", "semanaInterna === 'atr' || (semanaInterna === '' && nSelAtr > 0)"),
        sig("algumaSel", "length(semanasSel) > 0 || selAtr"),
        sig("semanaInterna", value="", on=[
            {"events": "@semana:click, @seg:click, @folga:click, @excRot:click",
             "update": "indexof(semanasSel, datum.Ordem) >= 0 ? '' : datum.Ordem"},
            {"events": "@atrCol:click, @atrSeg:click", "update": "selAtr ? '' : 'atr'"},
            {"events": "@fundo:click", "update": "''"}]),
        sig("filtroPbi", on=[
            {"events": "@semana:click, @seg:click, @folga:click, @excRot:click",
             "update": "indexof(semanasSel, datum.Ordem) >= 0 ? pbiCrossFilterClear() : "
                       "pbiCrossFilterApply(event, 'datum.Ordem == _{Ordem}_', {limit: 2500})"},
            {"events": "@atrCol:click, @atrSeg:click",
             "update": "selAtr ? pbiCrossFilterClear() : pbiCrossFilterApply(event, 'datum.HHAtraso > 0', {limit: 2500})"},
            {"events": "@fundo:click", "update": "pbiCrossFilterClear()"}]),
        sig("avisoN", "length(data('avisoLinhas'))"),
        sig("avisoMax", "avisoN + (nReag > 0 ? 1 : 0) > 3 ? 3 - (nReag > 0 ? 1 : 0) - 1 : avisoN"),
        sig("avisoMais", "max(0, avisoN - avisoMax)"),
    ]

    dados = {"name": "dados", "source": "dataset", "transform": [
        {"type": "filter", "expr": "isValid(datum.Ordem)"},
        {"type": "formula", "as": "hh", "expr": "datum.HH || 0"},
        {"type": "formula", "as": "hha", "expr": "datum.HHAtraso || 0"},
        {"type": "formula", "as": "oc", "expr": "datum.Ocorr || 0"},
        {"type": "formula", "as": "at", "expr": "datum.Atras || 0"},
        {"type": "formula", "as": "per", "expr": "datum.Per || 0"},
        {"type": "formula", "as": "aL", "expr": "planejado && datum.Origem == 'Simulada' ? 1 : 0"},
        {"type": "formula", "as": "hg", "expr": "datum.HHGrade || 0"},
        {"type": "formula", "as": "hw", "expr": "datum.HHWO || 0"},
        {"type": "formula", "as": "sel", "expr": "datum.__selected__ == 'on' ? 1 : 0"},
        {"type": "formula", "as": "sa", "expr": "datum.hha > 0 && datum.hh == 0 && datum.sel == 1 ? 1 : 0"}]}
    semanas = {"name": "semanas", "transform": [
        {"type": "sequence", "start": 0, "stop": s("nSemanas"), "as": "k"},
        {"type": "formula", "as": "inicio", "expr": "segRef + datum.k * 604800000"},
        {"type": "formula", "as": "anoISO", "expr": "year(datum.inicio + 3 * 86400000)"},
        {"type": "formula", "as": "seg1", "expr": "datetime(datum.anoISO, 0, 4, 12) - ((day(datetime(datum.anoISO, 0, 4, 12)) + 6) % 7) * 86400000"},
        {"type": "formula", "as": "sem", "expr": "floor((datum.inicio - datum.seg1) / 604800000 + 0.5) + 1"},
        {"type": "formula", "as": "Ordem", "expr": "datum.anoISO * 100 + datum.sem"},
        {"type": "formula", "as": "rotulo", "expr": "'S' + (datum.sem < 10 ? '0' : '') + datum.sem"},
        {"type": "formula", "as": "x", "expr": "semX0 + datum.k * banda"},
        {"type": "formula", "as": "dias", "expr": soma_dias("datum.inicio", lambda j: "(datum.inicio + %d * 86400000 >= fut0 - 3600000 && datum.inicio + %d * 86400000 <= fim + 3600000)" % (j, j), lambda j: "1")},
        {"type": "formula", "as": "cap", "expr": "tecnicos * (" + soma_dias("datum.inicio", lambda j: "(datum.inicio + %d * 86400000 >= fut0 - 3600000 && datum.inicio + %d * 86400000 <= fim + 3600000)" % (j, j), lambda j: horas_dia(j)) + ")"}]}
    pilha_base = {"name": "pilhaBase", "source": "dados", "transform": [
        {"type": "filter", "expr": "datum.hh > 0"},
        {"type": "aggregate", "groupby": ["Ordem", "per", "aL"], "ops": ["sum", "max"], "fields": ["hh", "sel"], "as": ["hh", "s"]}]}
    dados_data = [
        {"name": "dataset"}, dados,
        {"name": "resumo", "source": "dados", "transform": [
            {"type": "aggregate", "ops": ["sum"] * 8, "fields": ["hh", "oc", "at", "hha", "sa", "sel", "hg", "hw"], "as": ["hh", "oc", "at", "hha", "sa", "sel", "hg", "hw"]}]},
        semanas,
        {"name": "capTotal", "source": "semanas", "transform": [
            {"type": "aggregate", "ops": ["sum", "sum"], "fields": ["cap", "dias"], "as": ["cap", "diasFut"]}]},
        pilha_base,
        {"name": "pivotado", "source": "pilhaBase", "transform": [
            {"type": "formula", "as": "chave", "expr": "datum.per + '_' + datum.aL"},
            {"type": "pivot", "field": "chave", "value": "hh", "groupby": ["Ordem"]}]},
        {"name": "porSemana", "source": "pilhaBase", "transform": [
            {"type": "aggregate", "groupby": ["Ordem"], "ops": ["sum", "max"], "fields": ["hh", "s"], "as": ["total", "s"]}]},
        {"name": "semanasT", "source": "semanas", "transform": [
            {"type": "lookup", "from": "porSemana", "key": "Ordem", "fields": ["Ordem"], "values": ["total", "s"]},
            {"type": "lookup", "from": "pivotado", "key": "Ordem", "fields": ["Ordem"], "as": ["pv"]},
            {"type": "formula", "as": "total", "expr": "datum.total || 0"},
            {"type": "formula", "as": "folga", "expr": "datum.cap - datum.total"},
            {"type": "formula", "as": "fora", "expr": "max(0, datum.total - datum.cap)"},
            {"type": "formula", "as": "selecionada", "expr": "datum.s == 1 || semanaInterna === datum.Ordem"}]},
        {"name": "selSemanas", "source": "semanasT", "transform": [{"type": "filter", "expr": "datum.selecionada"}]},
        {"name": "maximos", "source": "semanasT", "transform": [
            {"type": "aggregate", "ops": ["max", "max"], "fields": ["total", "cap"], "as": ["total", "cap"]}]},
        {"name": "acima", "source": "semanasT", "transform": [{"type": "filter", "expr": "datum.dias > 0 && datum.fora > 0.000001"}]},
        {"name": "maiorExcesso", "source": "acima", "transform": [{"type": "aggregate", "ops": ["argmax"], "fields": ["fora"], "as": ["arg"]}]},
        {"name": "picoSemana", "source": "semanasT", "transform": [
            {"type": "filter", "expr": "datum.total > 0"},
            {"type": "aggregate", "ops": ["argmax"], "fields": ["total"], "as": ["arg"]}]},
        {"name": "primeiraSemana", "source": "semanasT", "transform": [
            {"type": "filter", "expr": "datum.total > 0"},
            {"type": "aggregate", "ops": ["argmin"], "fields": ["k"], "as": ["arg"]}]},
        {"name": "comFolga", "source": "semanasT", "transform": [{"type": "filter", "expr": "datum.total > 0 && datum.fora <= 0.000001 && datum.dias > 0"}]},
        {"name": "degraus", "source": "semanasT", "transform": [
            {"type": "filter", "expr": "datum.dias > 0"},
            {"type": "formula", "as": "xs", "expr": "[datum.x, datum.x + banda]"},
            {"type": "flatten", "fields": ["xs"], "as": ["xx"]},
            {"type": "collect", "sort": {"field": "xx"}}]},
        {"name": "pilha", "source": "pilhaBase", "transform": [
            {"type": "lookup", "from": "semanas", "key": "Ordem", "fields": ["Ordem"], "values": ["k", "x", "rotulo", "inicio"]},
            {"type": "filter", "expr": "isValid(datum.k)"},
            {"type": "stack", "groupby": ["Ordem"], "sort": {"field": ["per", "aL"], "order": ["descending", "ascending"]},
             "field": "hh", "as": ["y0", "y1"]},
            {"type": "formula", "as": "selecionada", "expr": "datum.s == 1 || semanaInterna === datum.Ordem"}]},
        {"name": "pilhaAtr", "source": "dados", "transform": [
            {"type": "filter", "expr": "datum.hha > 0"},
            {"type": "aggregate", "groupby": ["per"], "ops": ["sum"], "fields": ["hha"], "as": ["hh"]},
            {"type": "stack", "sort": {"field": "per", "order": "descending"}, "field": "hh", "as": ["y0", "y1"]}]},
        {"name": "atrTexto", "source": "pilhaAtr", "transform": [
            {"type": "collect", "sort": {"field": "per", "order": "descending"}},
            {"type": "formula", "as": "linha", "expr": nome_per("datum.per") + " + ': ' + " + F("datum.hh") + " + ' HH'"}]},
        {"name": "grade", "transform": [{"type": "sequence", "start": 0, "stop": s("yTopo + passoY / 2"), "step": s("passoY"), "as": "v"}]},
        {"name": "legenda", "values": [{"p": 336}, {"p": 168}, {"p": 84}, {"p": 7}, {"p": -1}, {"p": -2}, {"p": -3}], "transform": [
            {"type": "filter", "expr": "datum.p > 0 || datum.p == -3 || planejado"},
            {"type": "formula", "as": "nome", "expr": "datum.p > 0 ? (" + nome_per("datum.p") + ") : datum.p == -1 ? 'WO do eAM' : datum.p == -2 ? 'A lançar (sem WO)' : 'Folga'"},
            {"type": "formula", "as": "larg", "expr": "22 + length(datum.nome) * 6.9 + 14 + (datum.p == -1 ? 8 : 0)"},
            {"type": "window", "ops": ["sum"], "fields": ["larg"], "as": ["fimX"], "frame": [None, 0]},
            {"type": "formula", "as": "lx", "expr": "20 + datum.fimX - datum.larg"}]},
        {"name": "numeros", "values": [{"i": 0, "rotulo": "Demanda (HH)"}, {"i": 1, "rotulo": "Capacidade (HH)"},
                                       {"i": 2, "rotulo": "Folga (HH)"}, {"i": 3, "rotulo": "Cobertura WO"}],
         "transform": [{"type": "formula", "as": "x", "expr": "372 + datum.i * ((width - 384) / 4)"}]},
        # alertas: itens do Aviso da Simulação, sem o "último serviço estimado" (vai no rodapé) e sem as reagendadas (linha própria)
        {"name": "avisoBase", "transform": [
            {"type": "sequence", "start": 0, "stop": s("length(split(aviso, ' · '))"), "as": "i"},
            {"type": "formula", "as": "t", "expr": "split(aviso, ' · ')[datum.i]"},
            {"type": "filter", "expr": "datum.t && indexof(datum.t, 'último serviço estimado') < 0 && indexof(datum.t, 'reagendad') < 0"},
            {"type": "window", "ops": ["row_number"], "as": ["n"]}]},
        {"name": "avisoLinhas", "source": "avisoBase", "transform": [
            {"type": "formula", "as": "yy", "expr": "(nReag > 0 ? 1 : 0) * 18 + (datum.n - 1) * 18"}]},
        {"name": "avisoMostra", "source": "avisoLinhas", "transform": [{"type": "filter", "expr": "datum.n <= avisoMax"}]},
    ]

    # ---------- tooltips ----------
    def parte(p):
        w = "((datum.pv && datum.pv['%d_0']) || 0)" % p
        sm = "((datum.pv && datum.pv['%d_1']) || 0)" % p
        return ("(%s + %s) > 0 ? " % (w, sm)) + F("(%s + %s)" % (w, sm)) + " + ' HH' + (planejado ? ' (WO ' + " + F(w) + " + ' · a lançar ' + " + F(sm) + " + ')' : '') : '—'"
    cab_sem = "datum.anoISO + '-' + datum.rotulo + ' (' + %s + ' a ' + %s + ')'" % (data_mmdd("datum.inicio"), data_mmdd("datum.inicio + 6 * 86400000"))
    tip_semana = ("datum.total == 0 ? {'Semana': %s, 'Demanda': 'sem atividades nesta semana'} : "
                  "{'Semana': %s, 'Demanda': " % (cab_sem, cab_sem)
                  + F("datum.total") + " + ' de ' + " + F("datum.cap") + " + ' HH' + (datum.fora > 0.000001 ? ' · ACIMA: +' + " + F("datum.fora") + " : ' · folga de ' + " + F("datum.folga") + " + ' HH'), "
                  + ", ".join("'%s · %s': %s" % (PER[p][2], PER[p][3], parte(p)) for p in ORDEM_PER)
                  + ", 'Filtro': datum.selecionada ? 'clique de novo para limpar' : 'clique para ver o resumo da semana'}")
    # nas barras empilhadas o datum é o segmento: o tooltip da semana vem do hit rect; aqui, o do segmento
    tip_seg = ("{'Semana': datum.rotulo + ' (' + %s + ' a ' + %s + ')', 'Periodicidade': %s, 'HH': %s + ' HH'"
               % (data_mmdd("datum.inicio"), data_mmdd("datum.inicio + 6 * 86400000"), nome_per("datum.per"), F("datum.hh"))
               + ", 'Origem': planejado ? (datum.aL ? 'a lançar (sem WO)' : 'WO do eAM') : 'grade da Quasar'"
               + ", 'Filtro': datum.selecionada ? 'clique de novo para limpar' : 'clique para ver o resumo da semana'}")
    tip_atr = ("{'Atrasadas': nAtrasadas + (nAtrasadas == 1 ? ' ocorrência' : ' ocorrências') + ' · ' + %s + ' HH' + ' ≈ ' + %s + ' semana(s) de capacidade'"
               % (F("hhAtraso"), F("(capCheia > 0 ? hhAtraso / capCheia : 0)"))
               + ", 'O que é': planejado ? 'WO aberta com Sched antes de hoje, ou Próxima Execução da Quasar já vencida sem WO' : 'Próxima Execução da Quasar antes de hoje (a WO não entra no Ideal)'"
               + ", 'Nota': 'fora da escala das semanas e fora da demanda (não conta duas vezes)'"
               + ", 'Filtro': selAtr ? 'clique de novo para limpar' : 'clique para ver as atrasadas na lista'}")

    marcas = []
    marcas.append(retangulo(0, 0, "=width", "=height", "transparent", interativo=True, nome="fundo"))
    # ----- resumo -----
    op = "pResumo"
    dy = "(1 - pResumo) * 10"
    marcas.append(retangulo(0.5, "=0.5 + " + dy, "=width - 1", "=resumoA - 1", "#FFFFFF", BORDA, 1, 6, op=op))
    marcas.append(circulo(38, "=36 + " + dy, 14, "=vazio ? '#566978' : cabe ? '%s' : '%s'" % (EM_DIA, VENCIDA), op))
    marcas.append(texto(38, "=37 + " + dy, "=vazio ? 'i' : cabe ? '✓' : '!'", 16, "#FFFFFF", True, "center", "middle", op))
    titulo = ("futuroVazio ? 'Período inteiro no passado' : vazio ? 'Sem atividades na janela' : cabe ? 'Cabe na capacidade' : "
              "nAcima + (nAcima == 1 ? ' semana' : ' semanas') + ' acima do limite'")
    linha2 = ("futuroVazio ? 'O Horizonte só olha de hoje em diante' : vazio ? 'Nenhuma atividade prevista com estes filtros' : cabe ? "
              "'Pico de ' + " + F("pico.total || 0") + " + ' HH na ' + (pico.rotulo || '') + ' (limite ' + " + F("capCheia") + " + ')' : "
              "'Maior excesso: +' + " + F("maior.fora || 0") + " + ' HH na ' + (maior.rotulo || '') + ' (' + " + data_mmdd("maior.inicio || 0") + " + ')'")
    linha3 = "(planejado ? 'Planejado' : 'Ideal') + ' · ' + %s + ' a ' + %s" % (data_dmy("fut0"), data_dmy("max(fim, fut0)"))
    dica3 = ("planejado ? 'Planejado: WOs do eAM + o que falta lançar (grade da Quasar depois da cobertura por WO de cada atividade).' : "
             "'Ideal: grade da Quasar (último serviço + k × Intervalo), sem olhar as WOs.'")
    marcas.append(texto(64, "=42 + " + dy, "=" + titulo, 20, TITULO, True, op=op, limit=300))
    marcas.append(texto(64, "=64 + " + dy, "=" + linha2, 14, SEC, op=op, limit=300))
    marcas.append(texto(64, "=84 + " + dy, "=" + linha3, 14, SEC, op=op, limit=300, tip=dica3))
    marcas.append(texto(64, "=103 + " + dy, "=temAtr ? 'Atrasadas: ' + nAtrasadas + (nAtrasadas == 1 ? ' ocorrência · ' : ' ocorrências · ') + %s + ' HH' : ''" % F("hhAtraso"),
                        14, VENCIDA_TXT, True, op=op, limit=300,
                        tip="'Atrasadas: ' + (planejado ? 'WO aberta com Sched antes de hoje, ou Próxima Execução da Quasar já vencida sem WO' : "
                            "'Próxima Execução da Quasar antes de hoje (a WO não entra no Ideal)') + '. Ficam fora das semanas e da demanda; não dependem do horizonte nem do período.'"))
    # 4 números
    marcas.append(regua("=datum.x", "=datum.x", 20, "=resumoA - 20", BORDA, de="numeros", op=op))
    marcas.append(texto("=datum.x + 14", "=34 + " + dy, "=datum.rotulo", 14, TITULO, True, op=op, de="numeros"))
    val = ("datum.i == 0 ? (vazio ? '—' : format(round(demanda * pResumo), ',.0f')) : datum.i == 1 ? format(round(capacidade * pResumo), ',.0f') : "
           "datum.i == 2 ? (vazio ? '—' : (round(folgaTot * pResumo) > 0 ? '+' : round(folgaTot * pResumo) < 0 ? '−' : '') + format(abs(round(folgaTot * pResumo)), ',.0f')) : "
           "round(100 * cobertura * pResumo) + '%'")
    val = "replace(%s, regexp(',', 'g'), '.')" % val
    marcas.append(texto("=datum.x + 14", "=78 + " + dy, "=" + val, 40,
                        "=datum.i == 2 && !vazio ? (folgaTot >= 0 ? '%s' : '%s') : vazio && datum.i != 1 ? '%s' : '%s'" % (EM_DIA_TXT, VENCIDA_TXT, SEC, TEXTO),
                        True, op=op, de="numeros"))
    sub = ("datum.i == 0 ? (vazio ? '' : " + F("demanda / max(1, (diasFut() / 7))") + " + ' por semana') : "
           "datum.i == 1 ? " + F("capCheia") + " + ' por semana' : "
           "datum.i == 2 ? (vazio ? '' : folgaTot >= 0 ? 'livres' : 'acima') : "
           + F("min(hhWO, hhGrade)") + " + ' de ' + " + F("hhGrade"))
    sub = sub.replace("diasFut()", "(length(data('capTotal')) ? data('capTotal')[0].diasFut : 7)")
    tip_num = ("datum.i == 0 ? 'Demanda: ' + " + F("demanda") + " + ' HH em ' + ocorr + ' ocorrências, de ' + " + data_dmy("fut0") + " + ' a ' + " + data_dmy("max(fim, fut0)") + " + (temAtr ? '. Não inclui as atrasadas (coluna e linha próprias).' : '') : "
               "datum.i == 1 ? 'Capacidade: ' + " + F("capacidade") + " + ' HH (' + tecnicos + ' × ' + " + F("horasUteis") + " + ' h seg–sex + ' + " + F("horasSabado") + " + ' h sáb por semana; 1ª e última semana só com os dias da janela; sem feriados).' : "
               "datum.i == 2 ? 'Folga = capacidade − demanda: ' + " + F("capacidade - demanda") + " + ' HH. É o espaço que sobra para decidir quais WOs editar no eAM; nada é preenchido nem sugerido.' : "
               "'WOs do eAM cobrem ' + " + F("hhWO") + " + ' de ' + " + F("hhGrade") + " + ' HH previstos pela grade da Quasar na janela (limitada a 100%). O resto ainda precisa de WO.'")
    marcas.append(texto("=datum.x + 14", "=98 + " + dy, "=" + sub, 14, SEC, op=op, limit="(width - 384) / 4 - 16", tip=tip_num, de="numeros"))

    # ----- painel do gráfico -----
    pe = "pEntrada"
    marcas.append(retangulo(0.5, "=painelY + 0.5", "=width - 1", "=painelA - 1", "#FFFFFF", BORDA, 1, 6, op=pe))
    marcas.append(texto(20, "=painelY + 32", "Demanda × capacidade por semana", 20, TITULO, True, op=pe))
    marcas.append(texto(20, "=painelY + 58", "HH por periodicidade · clique numa semana para ver o resumo", 14, SEC, op=pe, limit=400))
    # legenda: periodicidades, origem (só no Planejado) e folga
    marcas.append(retangulo("=datum.lx", "=painelY + 84", 14, 14,
                            "=datum.p > 0 ? (%s) : datum.p == -3 ? '#FFFFFF' : '%s'" % (cor_per("datum.p", 0), AZUL),
                            "=datum.p > 0 ? (%s) : datum.p == -3 ? '%s' : '%s'" % (cor_per("datum.p", 1), BORDA_AZUL, AZUL), 1.5, 0,
                            op=pe, de="legenda", fill_op="datum.p == -2 ? %s : datum.p == -3 ? 0.01 : 1" % OPAC_SIM))
    marcas[-1]["encode"]["update"]["strokeDash"] = s("datum.p == -2 ? [3, 2] : [1, 0]")
    marcas.append(texto("=datum.lx + 22", "=painelY + 96", "=datum.nome", 14, TEXTO, op=pe, de="legenda",
                        tip="datum.p == 7 ? 'Atendimento semanal (REFINARIA): 7 HH por semana, como na Quasar. Não é preenchido até a capacidade.' : "
                            "datum.p == -2 ? 'Parte da grade da Quasar que cai depois da cobertura por WO da atividade (última Sched, ou a data esperada do ciclo, a maior): ainda sem WO. Comparação só por data.' : ''"))
    # grade horizontal e rótulos do eixo
    marcas.append(regua("=plotX", "=plotX + plotW", "=scale('y', datum.v)", None, "=datum.v == 0 ? '%s' : '%s'" % (BORDA_AZUL, GRADE), de="grade", op=pe))
    marcas.append(texto("=plotX - 10", "=scale('y', datum.v) + 5", "=" + F("datum.v", 0), 14, SEC, align="right", op=pe, de="grade"))

    # ----- coluna Atrasadas (só com N > 0) -----
    pa = "(temAtr ? pEntrada : 0)"
    marcas.append(regua("=plotX + 88 - 3", "=plotX + 88 - 3", "=plotY", "=plotY + plotH", BORDA_AZUL, 1.5, [3, 3], op="temAtr ? pEntrada : 0"))
    marcas.append(retangulo("=plotX + 4", "=plotY", "=temAtr ? 76 : 0", "=plotH", "=selAtr ? '%s' : 'transparent'" % BLOCO, "=selAtr ? '%s' : 'transparent'" % AZUL, 1.5, 2,
                            op="temAtr ? 1 : 0", interativo=True, nome="atrCol", tip=tip_atr, cursor="pointer"))
    seg_atr = retangulo("=plotX + 4 + 38 - 22", "=max(yCapAtr, scale('y', datum.y1 * pEntrada))", 44, 0,
                        "=" + cor_per("datum.per", 0), "#FFFFFF", 1, 0, y2="=max(yCapAtr, scale('y', datum.y0 * pEntrada))",
                        op="temAtr ? (algumaSel && !selAtr ? 0.45 : 1) : 0", de="pilhaAtr", interativo=True, nome="atrSeg", tip=tip_atr, cursor="pointer")
    marcas.append(seg_atr)
    marcas.append({"type": "path", "interactive": False, "encode": {"update": enc(
        path="=estouraAtr && pEntrada > 0.98 ? 'M' + (plotX + 4 + 38 - 27) + ',' + (yCapAtr + 18) + ' L' + (plotX + 4 + 38 + 27) + ',' + (yCapAtr + 10) + ' L' + (plotX + 4 + 38 + 27) + ',' + (yCapAtr + 17) + ' L' + (plotX + 4 + 38 - 27) + ',' + (yCapAtr + 25) + ' Z' : ''",
        fill="#FFFFFF")}})
    for dd in (0, 7):
        marcas.append(regua("=plotX + 4 + 38 - 27", "=plotX + 4 + 38 + 27", "=yCapAtr + 18 + %d" % dd, "=yCapAtr + 10 + %d" % dd, SEC, 1.5,
                            op="estouraAtr && pEntrada > 0.98 ? 1 : 0"))
    marcas.append(texto("=plotX + 4 + 38", "=max(yCapAtr, scale('y', hhAtraso * pEntrada)) - 8", "=temAtr ? " + F("hhAtraso") + " + ' HH' : ''", 14, VENCIDA_TXT, True, "center", op="pEntrada"))
    marcas.append(texto("=plotX + 4 + 38", "=plotY + plotH + 22", "=temAtr ? 'Atrasadas' : ''", 14, VENCIDA_TXT, True, "center", op=pe))
    marcas.append(texto("=plotX + 4 + 38", "=plotY + plotH + 40", "=temAtr ? nAtrasadas + ' ocorr.' : ''", 14, SEC, align="center", op=pe))

    # ----- semanas -----
    marcas.append(retangulo("=datum.x", "=plotY", "=banda", "=plotH", "=datum.selecionada ? '%s' : 'transparent'" % BLOCO,
                            "=datum.selecionada ? '%s' : 'transparent'" % AZUL, 1.5, 2, de="semanasT", interativo=True, nome="semana",
                            tip=tip_semana, cursor="pointer", hover={"fill": s("datum.selecionada ? '%s' : '%s'" % (BLOCO, PAGINA))}))
    marcas.append(retangulo("=datum.x + (banda - barraW) / 2", "=scale('y', datum.cap)", "=barraW", 0, "#FFFFFF", BORDA_AZUL, 1.5, 0,
                            y2="=scale('y', datum.total * %s)" % PK, op="algumaSel && !datum.selecionada ? 0.45 : 1", de="comFolga",
                            interativo=True, nome="folga", tip=tip_semana, cursor="pointer", fill_op=0.01))
    marcas.append(texto("=datum.x + banda / 2", "=scale('y', datum.cap) + 16", "=" + F("datum.folga"), 14, SEC, align="center",
                        op="banda >= 34 && scale('y', datum.total) - scale('y', datum.cap) >= 20 ? pEntrada : 0", de="comFolga"))
    estilo_seg = retangulo("=datum.x + (banda - barraW) / 2", "=scale('y', datum.y1 * %s)" % PK, "=barraW", 0, "=" + cor_per("datum.per", 0),
                           "=datum.aL ? (%s) : (datum.per == 7 ? '%s' : '#FFFFFF')" % (cor_per("datum.per", 1), PER[7][1]),
                           "=datum.aL || datum.per == 7 ? 1.5 : 1", 0, y2="=scale('y', datum.y0 * %s)" % PK,
                           op="algumaSel && !datum.selecionada ? 0.45 : 1", de="pilha", interativo=True, nome="seg", tip=tip_seg,
                           cursor="pointer", fill_op="datum.aL ? %s : 1" % OPAC_SIM, dash="=datum.aL ? [4, 3] : [1, 0]")
    estilo_seg["encode"]["update"]["strokeDash"] = s("datum.aL ? [4, 3] : [1, 0]")
    marcas.append(estilo_seg)
    marcas.append(texto("=datum.x + banda / 2", "=scale('y', datum.total * %s) - 8" % PK, "=banda >= 56 ? '▲ +' + " + F("datum.fora") + " : banda >= 36 ? '+' + " + F("datum.fora") + " : '▲'", 14, VENCIDA_TXT, True, "center",
                        op="pEntrada", de="acima", nome="excRot", interativo=True, cursor="pointer", tip=tip_semana))
    marcas.append(texto("=datum.x + banda / 2", "=plotY + plotH + 22", "=datum.rotulo", 14,
                        "=datum.fora > 0.000001 ? '%s' : datum.selecionada ? '%s' : '%s'" % (VENCIDA_TXT, AZUL, TEXTO), True, "center",
                        op="datum.k % passoRotulo == 0 ? pEntrada : 0", de="semanasT"))
    marcas.append(texto("=datum.x + banda / 2", "=plotY + plotH + 40", "=" + data_mmdd("datum.inicio"), 14, SEC, align="center",
                        op="datum.k % passoRotulo == 0 ? pEntrada : 0", de="semanasT"))
    marcas.append(texto("=semX0 + 6", "=plotY + 18", "='A partir da ' + (primeira.rotulo || '') + ' (' + timeFormat(primeira.inicio || 0, '%d/%m') + ')'",
                        14, SEC, op="isValid(primeira.k) && primeira.k * banda >= 150 ? pEntrada : 0", limit="max(0, (primeira.k || 0) * banda - 12)"))
    # linha de capacidade em degraus (1ª e última semana só com os dias da janela) + rótulo
    marcas.append({"type": "line", "interactive": False, "from": {"data": "degraus"}, "encode": {"update": enc(
        x="=datum.xx", y="=scale('y', datum.cap)", stroke=TITULO, strokeWidth=2, strokeDash=[6, 4], opacity="=pEntrada")}})
    marcas.append(texto("=plotX + plotW + 10", "=scale('y', capCheia) - 2", "Capacidade", 14, TITULO, True, op=pe))
    marcas.append(texto("=plotX + plotW + 10", "=scale('y', capCheia) + 16", "=" + F("capCheia") + " + ' HH/sem.'", 14, TITULO, op=pe))
    marcas.append(texto("=semX0 + (plotW - atrW) / 2", "=plotY + plotH / 2", "=vazio ? 'Nenhuma atividade prevista nesta janela' : ''", 16, SEC, align="center", op=pe))

    # ----- selo de alertas (âmbar), à direita do título -----
    selo_x = "(width - 440)"
    tem_selo = "(nReag > 0 || avisoN > 0)"
    marcas.append(circulo("=%s - 16" % selo_x, "=painelY + 17", 8, ATENCAO_TXT, op="%s ? pEntrada : 0" % tem_selo))
    marcas.append(texto("=%s - 16" % selo_x, "=painelY + 18", "!", 14, "#FFFFFF", True, "center", "middle", op="%s ? pEntrada : 0" % tem_selo))
    marcas.append(texto("=%s" % selo_x, "=painelY + 22", "=nReag > 0 ? nReag + (nReag == 1 ? ' WO reagendada' : ' WOs reagendadas') : ''", 14, ATENCAO_TXT,
                        op=pe, limit=420,
                        tip="'WO aberta com Sched fora da grade da própria atividade (grade = último serviço estimado + k × Intervalo): ' + replace(reagTags, regexp('; ', 'g'), '\\n') + '\\nSó avisado: a grade da Quasar não muda.'"))
    marcas.append(texto("=%s" % selo_x, "=painelY + 22 + datum.yy", "=datum.t", 14, ATENCAO_TXT, op=pe, limit=420, de="avisoMostra", tip="datum.t"))
    marcas.append(texto("=%s" % selo_x, "=painelY + 22 + (nReag > 0 ? 1 : 0) * 18 + avisoMax * 18", "=avisoMais > 0 ? 'e mais ' + avisoMais + (avisoMais == 1 ? ' aviso' : ' avisos') : ''",
                        14, ATENCAO_TXT, op=pe, limit=420, tip="replace(aviso, regexp(' · ', 'g'), '\\n')"))
    # ----- rodapé do painel -----
    rodape = ("(isValid(extracao) ? 'Dados do eAM de ' + %s + ' · ' : '') + (planejado ? 'Planejado = WOs do eAM + o que falta lançar' : 'Ideal = grade da Quasar') + "
              "(estimado ? ' · último serviço estimado (Próxima − Intervalo) até a Quasar trazer a data real' : '')" % data_dmy("extracao"))
    marcas.append(texto(20, "=height - 16", "=" + rodape, 14, SEC, op=pe, limit="width - 40"))

    # dicas sem jargão (protótipo dicas-wo, 02/12/2026): só o texto das dicas muda; rótulos e rodapé ficam como estão
    for m in marcas:
        u = m["encode"]["update"]
        if isinstance(u.get("tooltip"), dict) and "signal" in u["tooltip"]:
            u["tooltip"]["signal"] = jargao(u["tooltip"]["signal"])

    return {
        "$schema": "https://vega.github.io/schema/vega/v5.json", "description": descricao,
        "width": s("pbiContainerWidth"), "height": s("pbiContainerHeight"), "autosize": {"type": "none"}, "padding": 0,
        "signals": sinais, "data": dados_data,
        "scales": [{"name": "y", "type": "linear", "domain": [0, s("yTopo")], "zero": True, "nice": False,
                    "range": [s("plotY + plotH"), s("plotY")]}],
        "marks": marcas}


# =====================================================================================================================
# LISTA DE OCORRÊNCIAS (simulacao-lista.json)
# =====================================================================================================================
REAG_IDX = "indexof(datum.Reag || '', '(WO ' + datum.WorkOrder + ' em ')"
GRADE_TXT = ("slice(slice(datum.Reag, %s), indexof(slice(datum.Reag, %s), 'grade ') + 6, indexof(slice(datum.Reag, %s), 'grade ') + 11)"
             % (REAG_IDX, REAG_IDX, REAG_IDX))
EH_REAG = "datum.Origem == 'WO' && datum.WorkOrder && %s >= 0" % REAG_IDX


def spec_lista():
    NOMES_DIA = "['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom']"
    descricao = (
        "Lista das ocorrências da Simulação dual (protótipo aprovado em 23/11/2026): ATRASADAS no topo (HH Atrasado: WO aberta vencida ou "
        "Próxima Execução da Quasar vencida; nos dois modos), depois as ocorrências do horizonte/período agrupadas por semana ISO, com a "
        "folga ou o excesso de cada semana. Cada linha: TAG, dia, periodicidade (barra à esquerda na cor da série), Diretoria, HH e o selo de "
        "origem no Planejado: 'nº da WO' (sólido, com o departamento dono da WO em cinza ao lado), 'a lançar' (tracejado), 'sem WO' "
        "(atrasada sem WO); WO reagendada ganha 'reagendada de dd/mm' em âmbar. Dica da linha (protótipo dicas-wo, 02/12/2026): WO e status, "
        "atividade, data e periodicidade, início e fim, HH × pessoas, Asset Number, onde e departamento da WO. No Ideal não há selo de origem. Filtrada pelo clique no gráfico ([Filtro de Semana Ativo]); com uma semana "
        "clicada, o resumo da semana mostra o HH por dia (empilhado por periodicidade) contra a capacidade do dia e a folga. Clique na "
        "coluna Atrasadas do gráfico = só as atrasadas. Campos: Data, Ordem, AssetNumber, TagAtivo, Per (PeriodicidadeDias), Origem, "
        "WorkOrder, StatusWO, Visao, Pessoas, DescricaoLegivel, Localizacao, DepartamentoWO, HorarioWO (Atividade_Ocorrencia), Area, Diretoria (Dim_Area_Diretoria), VisaoSel ([Visão Selecionada]), HH ([HH no Horizonte]), "
        "HHAtraso ([HH Atrasado]), Dias ([Dias até a Ocorrência]), Filtro ([Filtro de Semana Ativo]), TecnicosL/HorasUteisL/HorasSabadoL/"
        "IniL/FimL ([Técnicos (Linha)], [Horas Seg-Sex (Linha)], [Horas Sábado (Linha)], [Início da Análise (Linha)], [Fim da Análise "
        "(Linha)]: guardadas por [HH Previsto] para não multiplicar linhas), Reag ([TAGs com WO Reagendada]). Entrada ao carregar: "
        "linhas em fade/deslize escalonado (até 12); duracaoEntrada = 0 desliga.")

    pe = "pEntrada"
    sinais = [
        {"name": "duracaoEntrada", "value": 600},
        {"name": "passoEntrada", "value": 25},
        {"name": "t0", "init": "now()"},
        {"name": "t", "init": "now()", "on": [{"events": {"type": "timer", "throttle": 40}, "update": "t - t0 < duracaoEntrada + 80 ? now() : t"}]},
        {"name": "entrada", "update": "duracaoEntrada > 0 ? t - t0 : 1e9"},
        {"name": "duracaoLinha", "update": "max(1, duracaoEntrada - 12 * passoEntrada)"},
        {"name": "pEntrada", "update": "(1 - pow(1 - clamp(entrada / duracaoEntrada, 0, 1), 3))"},
        sig("topoBase", value=72),
        sig("topo", "topoBase + resumoA"),
        sig("alturaLinha", value=52),
        sig("res", "length(data('resumo')) ? data('resumo')[0] : {}"),
        sig("planejado", "(isValid(res.visaoNum) ? res.visaoNum : 1) != 0"),
        sig("nA", "res.nA || 0"),
        sig("nH", "res.nH || 0"),
        sig("nHraw", "res.nHraw || 0"),
        sig("filtrada", "(res.f || 0) > 0"),
        sig("soAtr", "filtrada && nHraw == 0 && nA > 0"),
        sig("segFiltro", "isValid(res.dMin) ? res.dMin - ((day(res.dMin) + 6) % 7) * 86400000 : null"),
        sig("mostraResumo", "filtrada && nH > 0 && isValid(segFiltro)"),
        sig("resumoA", "mostraResumo ? 248 : 0"),
        sig("opR", "mostraResumo ? pEntrada : 0"),
        sig("tec", "res.tec || 0"),
        sig("hu", "res.hu || 0"),
        sig("hs", "res.hs || 0"),
        sig("refMs", "res.ref || 0"),
        sig("iniMs", "res.ini || 0"),
        sig("fimMs", "res.fim || 0"),
        sig("cs", "length(data('capSemana')) ? data('capSemana')[0] : {}"),
        sig("rs", "length(data('resumoSem')) ? data('resumoSem')[0] : {}"),
        sig("totalSem", "rs.hhS || 0"),
        sig("capSem", "cs.cap || 0"),
        sig("folga", "cs.folga || 0"),
        sig("nAcima", "cs.acima || 0"),
        sig("cabeSem", "totalSem <= capSem + 0.000001"),
        sig("mx", "length(data('maxDiaD')) ? data('maxDiaD')[0] : {}"),
        sig("maxDia", "max(1, mx.m || 0)"),
        sig("topoG", "topoBase + 82"),
        sig("altG", value=86),
        sig("baseG", "topoG + altG"),
        sig("nVis", "length(data('diasVis'))"),
        sig("bandaD", "(width - 32) / max(1, nVis)"),
        sig("bw", "min(40, bandaD * 0.62)"),
        sig("totalSlots", "isValid(res.mxSlot) ? res.mxSlot + 1 : 0"),
        sig("rolagemMax", "max(0, totalSlots * alturaLinha - (height - topo) + 6)"),
        sig("alturaBarraRolagem", "max(18, (height - topo - 8) * (height - topo) / max(1, totalSlots * alturaLinha + 6))"),
        sig("rolagem", value=0, on=[
            {"events": "wheel!", "force": True, "update": "clamp(rolagem + event.deltaY, 0, rolagemMax)"},
            {"events": {"signal": "rolagemMax"}, "update": "clamp(rolagem, 0, rolagemMax)"}]),
    ]

    cap_semana = ("datum.tecL * (" + soma_dias("datum.seg0", lambda j: "(datum.seg0 + %d * 86400000 >= max(datum.refL, datum.iniL) - 3600000 && datum.seg0 + %d * 86400000 <= datum.fimL + 3600000)" % (j, j),
                                                 lambda j: horas_dia(j, "datum.huL", "datum.hsL")) + ")")

    dados = [
        {"name": "dataset"},
        {"name": "linhas", "source": "dataset", "transform": [
            {"type": "formula", "as": "f", "expr": "datum.Filtro || 0"},
            {"type": "formula", "as": "hhH", "expr": "datum.HH || 0"},
            {"type": "formula", "as": "hhA", "expr": "datum.HHAtraso || 0"},
            {"type": "filter", "expr": "datum.hhH > 0 || datum.hhA > 0"},
            {"type": "formula", "as": "data", "expr": "time(toDate(datum.Data)) + 43200000"},
            {"type": "formula", "as": "isH0", "expr": "datum.hhH > 0 ? 1 : 0"},
            {"type": "joinaggregate", "ops": ["sum"], "fields": ["isH0"], "as": ["nHraw"]},
            # atrasadas: sem filtro de semana, ou quando o clique foi na coluna Atrasadas (nenhuma linha do horizonte sobra)
            {"type": "filter", "expr": "datum.hhH > 0 || (datum.hhA > 0 && (!datum.f || datum.nHraw == 0))"},
            {"type": "formula", "as": "grupo", "expr": "datum.hhA > 0 ? 0 : 1"},
            {"type": "formula", "as": "hh", "expr": "datum.grupo == 0 ? datum.hhA : datum.hhH"},
            {"type": "formula", "as": "per", "expr": "datum.Per || 0"},
            {"type": "formula", "as": "aL", "expr": "datum.VisaoSel != 'Ideal' && datum.Origem == 'Simulada' ? 1 : 0"},
            {"type": "formula", "as": "visaoNum", "expr": "datum.VisaoSel == 'Ideal' ? 0 : 1"},
            {"type": "formula", "as": "tecL", "expr": "datum.TecnicosL || 0"},
            {"type": "formula", "as": "huL", "expr": "datum.HorasUteisL || 0"},
            {"type": "formula", "as": "hsL", "expr": "datum.HorasSabadoL || 0"},
            {"type": "formula", "as": "iniL", "expr": "isValid(datum.IniL) ? time(toDate(datum.IniL)) + 43200000 : 0"},
            {"type": "formula", "as": "fimL", "expr": "isValid(datum.FimL) ? time(toDate(datum.FimL)) + 43200000 : 0"},
            {"type": "formula", "as": "refL", "expr": "isValid(datum.Dias) ? datum.data - datum.Dias * 86400000 : 0"},
            {"type": "formula", "as": "seg0", "expr": "datum.data - ((day(datum.data) + 6) % 7) * 86400000"},
            {"type": "formula", "as": "capW", "expr": cap_semana},
            {"type": "formula", "as": "isA", "expr": "datum.grupo == 0 ? 1 : 0"},
            {"type": "formula", "as": "isH", "expr": "datum.grupo == 1 ? 1 : 0"},
            {"type": "formula", "as": "dH", "expr": "datum.grupo == 1 ? datum.data : null"},
            {"type": "formula", "as": "hhH1", "expr": "datum.grupo == 1 ? datum.hh : 0"},
            # dica da linha (protótipo dicas-wo, 02/12/2026) e departamento da WO (cinza, ao lado do selo)
            {"type": "formula", "as": "woN", "expr": "datum.Origem == 'WO' && isValid(datum.WorkOrder) ? '' + datum.WorkOrder : ''"},
            {"type": "formula", "as": "dep", "expr": "datum.woN != '' && isValid(datum.DepartamentoWO) ? trim('' + datum.DepartamentoWO) : ''"},
            {"type": "formula", "as": "reagDe", "expr": "(" + EH_REAG + ") ? " + GRADE_TXT + " : ''"},
            {"type": "formula", "as": "dica", "expr": dica_wo(
                "datum.woN", "datum.StatusWO", "(datum.grupo == 0 && isValid(datum.Dias) ? -datum.Dias : 0)", "datum.reagDe",
                "datum.Visao == 'Ideal'", "datum.DescricaoLegivel", "datum.per", "datum.data", "datum.hh", "datum.Pessoas",
                "datum.AssetNumber", "datum.Localizacao", "datum.Area", "datum.Diretoria", "datum.dep", "datum.HorarioWO")},
            {"type": "collect", "sort": {"field": ["grupo", "data", "TagAtivo"]}},
            {"type": "joinaggregate", "groupby": ["seg0", "grupo"], "ops": ["sum"], "fields": ["hh"], "as": ["totW"]},
            {"type": "joinaggregate", "groupby": ["grupo"], "ops": ["sum"], "fields": ["hh"], "as": ["totG"]},
            {"type": "joinaggregate", "ops": ["sum", "sum"], "fields": ["isA", "isH"], "as": ["nAtr", "nHor"]},
            {"type": "window", "ops": ["row_number", "lag"], "fields": [None, "seg0"], "params": [None, 1], "as": ["n", "segAnt"]},
            {"type": "window", "groupby": ["grupo"], "sort": {"field": "seg0"}, "ops": ["dense_rank"], "as": ["wr"]},
            {"type": "formula", "as": "novaSemana", "expr": "datum.grupo == 1 && (datum.n - datum.nAtr == 1 || datum.segAnt != datum.seg0) ? 1 : 0"},
            {"type": "formula", "as": "offH", "expr": "datum.nAtr > 0 ? datum.nAtr + 1 : 0"},
            {"type": "formula", "as": "slot", "expr": "datum.grupo == 0 ? datum.n : datum.offH + (datum.n - datum.nAtr) + datum.wr - 1"}]},
        {"name": "resumo", "source": "linhas", "transform": [
            {"type": "aggregate", "ops": ["sum", "sum", "max", "max", "min", "max", "max", "max", "max", "max", "max", "sum", "max", "max"],
             "fields": ["isA", "isH", "f", "nHraw", "dH", "tecL", "huL", "hsL", "iniL", "fimL", "refL", "hhH1", "visaoNum", "slot"],
             "as": ["nA", "nH", "f", "nHraw", "dMin", "tec", "hu", "hs", "ini", "fim", "ref", "hhH", "visaoNum", "mxSlot"]}]},
        # total da semana ativa: só as linhas dessa semana (nunca o horizonte inteiro)
        {"name": "resumoSem", "source": "linhas", "transform": [
            {"type": "filter", "expr": "datum.grupo == 1 && isValid(segFiltro) && abs(datum.seg0 - segFiltro) < 3600000"},
            {"type": "aggregate", "ops": ["sum"], "fields": ["hhH1"], "as": ["hhS"]}]},
        # cabeçalhos: ATRASADAS e uma faixa por semana
        {"name": "secoes", "source": "linhas", "transform": [
            {"type": "filter", "expr": "(datum.grupo == 0 && datum.n == 1) || datum.novaSemana == 1"},
            {"type": "formula", "as": "slotH", "expr": "datum.grupo == 0 ? 0 : datum.slot - 1"},
            {"type": "formula", "as": "titulo", "expr": "datum.grupo == 0 ? 'ATRASADAS · ' + datum.nAtr + (datum.nAtr == 1 ? ' ocorrência' : ' ocorrências') : "
                                                     "'S' + timeFormat(datum.seg0 + 3 * 86400000, '%V') + ' · ' + timeFormat(datum.seg0, '%d/%m') + ' a ' + timeFormat(datum.seg0 + 6 * 86400000, '%d/%m') + ' · ' + " + F("datum.totW") + " + ' HH'"},
            {"type": "formula", "as": "direita", "expr": "datum.grupo == 0 ? " + F("datum.totG") + " + ' HH' : datum.capW <= 0 ? '' : datum.totW > datum.capW + 0.000001 ? '▲ +' + " + F("datum.totW - datum.capW") + " + ' HH' : 'folga ' + " + F("datum.capW - datum.totW") + " + ' HH'"},
            {"type": "formula", "as": "cor", "expr": "datum.grupo == 0 ? '%s' : datum.capW > 0 && datum.totW > datum.capW + 0.000001 ? '%s' : '%s'" % (VENCIDA_TXT, VENCIDA_TXT, AZUL)}]},
        # resumo da semana clicada: HH por dia
        {"name": "demDia", "source": "linhas", "transform": [
            {"type": "filter", "expr": "datum.grupo == 1"},
            {"type": "formula", "as": "dk", "expr": "round(datum.data / 86400000)"},
            {"type": "aggregate", "groupby": ["dk", "per", "aL"], "ops": ["sum"], "fields": ["hh"], "as": ["hh"]},
            {"type": "stack", "groupby": ["dk"], "sort": {"field": ["per", "aL"], "order": ["descending", "ascending"]}, "field": "hh", "as": ["y0", "y1"]}]},
        {"name": "totDia", "source": "demDia", "transform": [{"type": "aggregate", "groupby": ["dk"], "ops": ["sum"], "fields": ["hh"], "as": ["dem"]}]},
        {"name": "dias", "transform": [
            {"type": "sequence", "start": 0, "stop": 7, "as": "k"},
            {"type": "formula", "as": "d", "expr": "isValid(segFiltro) ? segFiltro + datum.k * 86400000 : 0"},
            {"type": "formula", "as": "dk", "expr": "round(datum.d / 86400000)"},
            {"type": "lookup", "from": "totDia", "key": "dk", "fields": ["dk"], "values": ["dem"]},
            {"type": "formula", "as": "dem", "expr": "datum.dem || 0"},
            {"type": "formula", "as": "dentro", "expr": "datum.d >= max(refMs, iniMs) - 3600000 && datum.d <= fimMs + 3600000"},
            {"type": "formula", "as": "cap", "expr": "datum.dentro ? tec * (day(datum.d) == 6 ? hs : day(datum.d) == 0 ? 0 : hu) : 0"},
            {"type": "formula", "as": "fora", "expr": "max(0, datum.dem - datum.cap)"},
            {"type": "formula", "as": "folgaD", "expr": "max(0, datum.cap - datum.dem)"},
            {"type": "formula", "as": "acimaD", "expr": "datum.fora > 0.000001 ? 1 : 0"},
            {"type": "formula", "as": "diaSem", "expr": "(day(datum.d) + 6) % 7"}]},
        {"name": "capSemana", "source": "dias", "transform": [
            {"type": "aggregate", "ops": ["sum", "sum", "sum"], "fields": ["cap", "folgaD", "acimaD"], "as": ["cap", "folga", "acima"]}]},
        {"name": "maxDiaD", "source": "dias", "transform": [
            {"type": "formula", "as": "mm", "expr": "max(datum.dem, datum.cap)"},
            {"type": "aggregate", "ops": ["max"], "fields": ["mm"], "as": ["m"]}]},
        {"name": "diasVis", "source": "dias", "transform": [
            {"type": "filter", "expr": "datum.diaSem < 5 || datum.dem > 0 || datum.cap > 0"},
            {"type": "window", "ops": ["row_number"], "as": ["n"]},
            {"type": "formula", "as": "i", "expr": "datum.n - 1"}]},
        {"name": "segDia", "source": "demDia", "transform": [
            {"type": "lookup", "from": "diasVis", "key": "dk", "fields": ["dk"], "values": ["i", "dentro"]},
            {"type": "filter", "expr": "isValid(datum.i)"}]},
    ]

    marcas = []
    marcas.append(retangulo(0, 0, "=width", "=height", "#FFFFFF"))
    marcas.append(texto(16, 30, "Ocorrências", 20, TITULO, True, op=pe))
    marcas.append(texto(16, 54, "=soAtr ? 'Atrasadas · clique de novo para limpar' : filtrada && isValid(segFiltro) ? 'Semana S' + timeFormat(segFiltro + 3 * 86400000, '%V') + ' ('"
                        " + timeFormat(segFiltro, '%d/%m') + ' a ' + timeFormat(segFiltro + 6 * 86400000, '%d/%m') + ') · clique de novo para limpar' : "
                        "totalSlots == 0 ? '' : (nH + nA) + ' ocorrências' + (nA > 0 ? ' · ' + nA + ' atrasadas' : '')",
                        14, "=filtrada ? '%s' : '%s'" % (AZUL, SEC), op=pe, limit="width - 32"))
    marcas.append(regua(0, "=width", "=topoBase - 0.5", None, BORDA, op=pe))
    marcas.append(texto("=width / 2", "=topoBase + 60", "=totalSlots == 0 ? 'Nenhuma ocorrência com estes filtros' : ''", 16, SEC, align="center", op=pe))

    # ----- resumo da semana (opção A) -----
    marcas.append(retangulo(0, "=topoBase", "=width", "=resumoA", PAGINA, op="opR"))
    marcas.append(circulo(26, "=topoBase + 28", 10, "=cabeSem ? '%s' : '%s'" % (EM_DIA, VENCIDA), "opR"))
    marcas.append(texto(26, "=topoBase + 29", "=cabeSem ? '✓' : '!'", 14, "#FFFFFF", True, "center", "middle", "opR"))
    marcas.append(texto(44, "=topoBase + 34", "=" + F("totalSem") + " + ' de ' + " + F("capSem") + " + ' HH · ' + (cabeSem ? 'folga de ' + " + F("capSem - totalSem") + " : 'passa ' + " + F("totalSem - capSem") + ")",
                        16, TITULO, True, op="opR", limit="width - 60"))
    marcas.append(texto(16, "=topoBase + 58", "='HH por dia · tracejado = capacidade do dia (' + " + F("tec * hu") + " + ' HH)'", 14, SEC, op="opR", limit="width - 32"))
    marcas.append(retangulo("=16 + datum.i * bandaD + (bandaD - bw) / 2", "=baseG - ((datum.y1 * pEntrada) / (maxDia * 1.12)) * altG", "=bw", 0,
                            "=" + cor_per("datum.per", 0), "=datum.aL ? (%s) : (datum.per == 7 ? '%s' : '#FFFFFF')" % (cor_per("datum.per", 1), PER[7][1]),
                            1.5, 0, y2="=baseG - ((datum.y0 * pEntrada) / (maxDia * 1.12)) * altG", op="opR", de="segDia", fill_op="datum.aL ? %s : 1" % OPAC_SIM))
    marcas[-1]["encode"]["update"]["strokeDash"] = s("datum.aL ? [3, 2] : [1, 0]")
    marcas.append(regua("=16 + datum.i * bandaD + 6", "=16 + datum.i * bandaD + bandaD - 6", "=baseG - (datum.cap / (maxDia * 1.12)) * altG", None, TITULO, 2, [4, 3],
                        op="datum.cap > 0 ? opR : 0", de="diasVis"))
    marcas.append(texto("=16 + datum.i * bandaD + bandaD / 2", "=baseG - ((max(datum.dem, datum.cap) * pEntrada) / (maxDia * 1.12)) * altG - 6",
                        "=datum.dem > 0 ? (datum.fora > 0.000001 ? '▲ ' : '') + " + F("datum.dem") + " : ''", 14,
                        "=datum.fora > 0.000001 ? '%s' : '%s'" % (VENCIDA_TXT, TEXTO), True, "center", op="opR", de="diasVis"))
    marcas.append(texto("=16 + datum.i * bandaD + bandaD / 2", "=baseG + 20", "=" + NOMES_DIA + "[datum.diaSem]", 14,
                        "=datum.fora > 0.000001 ? '%s' : '%s'" % (VENCIDA_TXT, TEXTO), True, "center", op="opR", de="diasVis"))
    marcas.append(texto("=16 + datum.i * bandaD + bandaD / 2", "=baseG + 38", "=timeFormat(datum.d, '%d')", 14, SEC, align="center", op="opR", de="diasVis"))
    marcas.append(regua(16, "=width - 16", "=baseG", None, BORDA_AZUL, op="opR"))
    marcas.append(texto(16, "=topoBase + resumoA - 14",
                        "=!cabeSem ? " + F("totalSem - capSem") + " + ' HH acima da capacidade da semana' : nAcima > 0 ? 'Há ' + (nAcima == 1 ? 'um dia' : nAcima + ' dias') + ' acima do dia; folga de ' + " + F("folga") + " + ' HH nos outros' : "
                        "'Todos os dias dentro da capacidade · folga de ' + " + F("folga") + " + ' HH'",
                        14, "=!cabeSem ? '%s' : nAcima > 0 ? '%s' : '%s'" % (VENCIDA_TXT, ATENCAO_TXT, EM_DIA_TXT), True, op="opR", limit="width - 32"))
    marcas.append(regua(0, "=width", "=topoBase + resumoA - 0.5", None, BORDA, op="opR"))

    # ----- linhas (grupo com corte) -----
    linha_y = "datum.slot * alturaLinha - rolagem"
    dy_entrada = "(1 - (1 - pow(1 - clamp((entrada - min(datum.slot, 12) * passoEntrada) / duracaoLinha, 0, 1), 3))) * 8"
    p_lin = "(1 - pow(1 - clamp((entrada - min(datum.slot, 12) * passoEntrada) / duracaoLinha, 0, 1), 3))"
    grade_txt, eh_reag = GRADE_TXT, EH_REAG
    atraso_dias = "(isValid(datum.Dias) ? -datum.Dias : 0)"
    sub_normal = ("%s[(day(datum.data) + 6) %% 7] + ' ' + timeFormat(datum.data, '%%d/%%m') + ' · ' + (datum.per == 7 ? '7 d' : datum.per ? datum.per + ' d' : 'sem periodicidade') + ' · ' + (datum.Diretoria || 'sem diretoria')" % NOMES_DIA)
    sub_atr = ("timeFormat(datum.data, '%d/%m') + ' · há ' + " + atraso_dias + " + (" + atraso_dias + " == 1 ? ' dia' : ' dias') + ' · ' + (datum.Diretoria || 'sem diretoria')")
    sub_reag = ("%s[(day(datum.data) + 6) %% 7] + ' ' + timeFormat(datum.data, '%%d/%%m') + ' · reagendada de ' + %s" % (NOMES_DIA, grade_txt))
    sub = "datum.grupo == 0 ? %s : %s ? %s : %s" % (sub_atr, eh_reag, sub_reag, sub_normal)
    badge_txt = ("planejado ? (datum.Origem == 'WO' ? datum.WorkOrder : datum.grupo == 0 ? 'sem WO' : 'a lançar') : ''")
    tip_linha = "datum.dica"
    larg_badge = "(length((%s)) * 7.6 + 14)" % badge_txt
    # departamento dono da WO: ~8,9 px por caractere em Arial 14 (o maior, 134G-MANUT, mede 90 px), até 100 px
    larg_dep = "min(100, length(datum.dep) * 8.9)"
    cor_barra = "=" + cor_per("datum.per", 0)
    filhos = []
    # cabeçalhos das seções
    filhos.append(texto(16, "=datum.slotH * alturaLinha - rolagem + 32", "=datum.titulo", 14, "=datum.cor", True, op=pe, limit=270, de="secoes"))
    filhos.append(texto("=width - 16", "=datum.slotH * alturaLinha - rolagem + 32", "=datum.direita", 14, "=datum.cor", True, align="right", op=pe, de="secoes"))
    filhos.append(regua(16, "=width - 16", "=datum.slotH * alturaLinha - rolagem + 42", None, "=datum.cor", 1.5, op=pe, de="secoes"))
    # linha
    filhos.append(retangulo(0, "=%s + %s" % (linha_y, dy_entrada), "=width", "=alturaLinha", "#FFFFFF", de="linhas", interativo=True, tip=tip_linha, op=p_lin))
    filhos.append(retangulo(0, "=%s + 8 + %s" % (linha_y, dy_entrada), 3, "=alturaLinha - 16", cor_barra, "=datum.per == 7 ? '%s' : 'transparent'" % PER[7][1], 1,
                            de="linhas", op=p_lin))
    filhos.append(texto(16, "=%s + 22 + %s" % (linha_y, dy_entrada), "=datum.TagAtivo", 16, TEXTO, True, op=p_lin, limit="width - 130", de="linhas"))
    filhos.append(texto(16, "=%s + 42 + %s" % (linha_y, dy_entrada), "=" + sub, 14,
                        "=datum.grupo == 0 ? '%s' : %s ? '%s' : '%s'" % (VENCIDA_TXT, eh_reag, ATENCAO_TXT, SEC), False,
                        op=p_lin, limit="planejado ? (datum.dep != '' ? width - 32 - %s - 6 - %s - 10 : 200) : 300" % (larg_badge, larg_dep), de="linhas"))
    filhos[-1]["encode"]["update"]["fontWeight"] = s("datum.grupo != 0 && %s ? 'bold' : 'normal'" % eh_reag)
    filhos.append(texto("=width - 16", "=%s + 22 + %s" % (linha_y, dy_entrada), "=" + F("datum.hh") + " + ' HH'", 16, TEXTO, True, align="right", op=p_lin, de="linhas"))
    # selo de origem (só Planejado): WO sólida, a lançar / sem WO tracejado
    filhos.append(retangulo("=width - 16 - " + larg_badge, "=%s + 29 + %s" % (linha_y, dy_entrada), "=" + larg_badge, 20,
                            "=datum.Origem == 'WO' ? '%s' : '%s'" % (AZUL, BLOCO), "=datum.Origem == 'WO' ? 'transparent' : '%s'" % AZUL, 1.5, 2,
                            op="planejado ? %s : 0" % p_lin, de="linhas"))
    filhos[-1]["encode"]["update"]["strokeDash"] = s("datum.Origem == 'WO' ? [1, 0] : [3, 2]")
    filhos.append(texto("=width - 16 - " + larg_badge + " / 2", "=%s + 44 + %s" % (linha_y, dy_entrada), "=" + badge_txt, 14,
                        "=datum.Origem == 'WO' ? '#FFFFFF' : '%s'" % TITULO, True, align="center", op=p_lin, de="linhas"))
    filhos.append(texto("=width - 16 - " + larg_badge + " - 6", "=%s + 44 + %s" % (linha_y, dy_entrada), "=planejado ? datum.dep : ''", 14, SEC,
                        align="right", op=p_lin, limit=100, de="linhas"))
    filhos.append(regua(16, "=width - 16", "=%s + alturaLinha - 0.5 + %s" % (linha_y, dy_entrada), None, GRADE, op=p_lin, de="linhas"))
    marcas.append({"type": "group", "encode": {"update": {"x": v(0), "y": s("topo"), "width": s("width"), "height": s("height - topo"), "clip": v(True)}},
                   "marks": filhos})
    marcas.append(retangulo("=width - 6", "=topo + 4", 3, "=height - topo - 8", BORDA, raio=2, op="rolagemMax > 0 ? 1 : 0"))
    marcas.append(retangulo("=width - 6", "=topo + 4 + (rolagemMax > 0 ? rolagem / rolagemMax * (height - topo - 8 - alturaBarraRolagem) : 0)", 3,
                            "=alturaBarraRolagem", AZUL, raio=2, op="rolagemMax > 0 ? 1 : 0"))
    return {"$schema": "https://vega.github.io/schema/vega/v5.json", "description": descricao,
            "width": s("pbiContainerWidth"), "height": s("pbiContainerHeight"), "autosize": {"type": "none"}, "padding": 0,
            "signals": sinais, "data": dados, "marks": marcas}


if __name__ == "__main__":
    grava("simulacao.json", spec_grafico())
    grava("simulacao-lista.json", spec_lista())
