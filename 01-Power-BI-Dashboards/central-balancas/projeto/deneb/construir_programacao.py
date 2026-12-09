"""Constrói a spec Vega da grade da página "Programação semanal": programacao-semanal.json (deneb/).

Protótipos aprovados em 25/11/2026: prototipos/v3-programacao/ e v3-programacao-semana/ (semana por segmentador nativo). O JSON é a fonte da verdade; os helpers de marcas vêm de
construir_simulacao_dual.py.
Uso:  python -I deneb/construir_programacao.py        (depois: python -I deneb/gerar_pagina.py, com o Desktop fechado)

Campos (projeções em gerar_pagina.py, visuais_programacao):
  grade      Atividade, Asset, Tag, Recurso, Per, Origem, WO, Status, Data, Visao, Pessoas, DescricaoLegivel, Localizacao, DepartamentoWO,
             HorarioWO (Atividade_Ocorrencia) + HH, Situacao, Atras, Area, Dir,
             Desc, IniL, Total, Cap, CapU, CapS, AtrFora, HHFora, AtrSem, Prox
             (semana vazia: linha reserva com HH nulo; filtros sem nenhuma ocorrência: dataset vazio)
"""
import importlib.util
import pathlib

DENEB = pathlib.Path(__file__).resolve().parent
_sp = importlib.util.spec_from_file_location("sim_dual", DENEB / "construir_simulacao_dual.py")
S = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(S)

texto, retangulo, regua, F, sig, s, v = S.texto, S.retangulo, S.regua, S.F, S.sig, S.s, S.v
AZUL, TITULO, TEXTO, SEC, BORDA_AZUL, BLOCO, PAGINA, GRADE = S.AZUL, S.TITULO, S.TEXTO, S.SEC, S.BORDA_AZUL, S.BLOCO, S.PAGINA, S.GRADE
ATRASADA, ATENCAO = S.VENCIDA_TXT, S.ATENCAO_TXT
DIA = S.DIA


def ms(campo):
    """Data do Power BI (meia-noite) → milissegundos ao meio-dia; nulo continua nulo."""
    return "isValid(%s) ? time(toDate(%s)) + 43200000 : null" % (campo, campo)


def dm(x):
    return "timeFormat(%s, '%%d/%%m')" % x


def dmy(x):
    return "timeFormat(%s, '%%d/%%m/%%Y')" % x


def iso(x):
    return "timeFormat(%s, '%%G-S%%V')" % x


def spec(descricao, sinais, dados, marcas):
    return {"$schema": "https://vega.github.io/schema/vega/v5.json", "description": descricao,
            "width": s("pbiContainerWidth"), "height": s("pbiContainerHeight"), "autosize": {"type": "none"}, "padding": 0,
            "signals": sinais, "data": dados, "marks": marcas}


# =====================================================================================================================
# GRADE (programação da semana)
# =====================================================================================================================
def spec_grade():
    desc = ("Programação semanal (protótipo prototipos/v3-programacao-semana aprovado em 25/11/2026): uma linha por ocorrência da semana ativa "
            "(título com a semana e as datas; WO com o departamento dono da WO na 2ª linha, número do ativo, área, recurso, descrição, data crescente) e, nos dias seg–sáb, a barra do dia com o HH dentro; rodapé com "
            "total da semana, folga e total × capacidade por dia. WO sólida, 'a lançar' esmaecida com contorno tracejado, atrasada em vermelho "
            "escuro; no Ideal a WO é '—'. Linha com HH nulo (reserva) só informa a semana vazia; dataset vazio = nenhum dado com os filtros. "
            "Dica da linha = a mesma da lista do Horizonte (protótipo dicas-wo, 02/12/2026). Só leitura (sem clique). Nunca projetar aqui medidas sem guarda nem colunas de outras tabelas. Roda do mouse rola as linhas. "
            "Campos: ver deneb/construir_programacao.py. Entrada: duracaoEntrada (0 = estado final).")
    sinais = S.animacao() + [
        sig("cab", value=100), sig("dy", "cab - 56"), sig("lin", value=40), sig("roda", value=112),
        sig("corpo", "max(lin, height - cab - roda)"),
        sig("ctx", "length(data('ctxs')) ? data('ctxs')[0] : {}"),
        sig("temCtx", "isValid(ctx.iniMs)"),
        sig("ini", "temCtx ? ctx.iniMs : 0"),
        sig("n", "length(data('L'))"),
        sig("hojeMs", "now()"),
        sig("hojeIdx", "temCtx ? floor((hojeMs - ini + 43200000) / %d) : -1" % DIA),
        sig("ideal", "length(data('ideais')) > 0"),
        sig("tot", "temCtx ? (ctx.Total || 0) : 0"), sig("capSem", "temCtx ? (ctx.Cap || 0) : 0"),
        sig("folga", "capSem - tot"),
        # colunas: fixas + descrição elástica + 6 dias iguais
        # WO 110 px (2ª linha com o departamento, até 90 px em Arial 14), ativo 204, área 108, recurso 84: descrição e dias como antes
        sig("xAtivo", value=110), sig("xArea", value=314), sig("xRec", value=422), sig("xDesc", value=506),
        sig("ld", "floor((width - 570 - 280) / 6)"), sig("xd0", "width - 6 * ld"), sig("xData", "xd0 - 66"),
        sig("rolMax", "max(0, n * lin - corpo)"),
        {"name": "rolBruta", "value": 0, "on": [{"events": "wheel!", "update": "clamp(min(rolBruta, rolMax) + event.deltaY, 0, rolMax)"}]},
        sig("rol", "clamp(rolBruta, 0, rolMax)"),
        sig("temWO", "length(data('tiposWO')) > 0"), sig("temSim", "length(data('tiposSim')) > 0"), sig("temAtr", "length(data('tiposAtr')) > 0"),
    ]
    dados = [
        {"name": "dataset"},
        {"name": "ctxs", "source": "dataset", "transform": [
            {"type": "filter", "expr": "isValid(datum.IniL)"},
            {"type": "formula", "as": "iniMs", "expr": ms("datum.IniL")},
            {"type": "formula", "as": "proxMs", "expr": ms("datum.Prox")},
            {"type": "formula", "as": "atrMs", "expr": ms("datum.AtrSem")}]},
        {"name": "L0", "source": "dataset", "transform": [
            {"type": "filter", "expr": "isValid(datum.HH) && isValid(datum.Data)"},
            {"type": "formula", "as": "dMs", "expr": ms("datum.Data")},
            {"type": "window", "sort": {"field": ["dMs", "Asset", "Atividade", "WO"], "order": ["ascending", "ascending", "ascending", "ascending"]},
             "ops": ["row_number"], "as": ["pos"]},
            {"type": "formula", "as": "i", "expr": "datum.pos - 1"},
            {"type": "formula", "as": "dia", "expr": "round((datum.dMs - ini) / %d)" % DIA},
            {"type": "formula", "as": "atr", "expr": "(datum.Atras || 0) == 1"},
            {"type": "formula", "as": "wo", "expr": "datum.Origem == 'WO' && isValid(datum.WO) ? '' + datum.WO : ''"},
            {"type": "formula", "as": "grade", "expr": "datum.Situacao == 'Grade (Ideal)'"},
            {"type": "formula", "as": "sim", "expr": "datum.Situacao == 'A lançar'"},
            # descrição: sem o número do ativo no fim, em minúsculas (códigos com número ficam como estão)
            {"type": "formula", "as": "d0", "expr": "trim(replace(datum.Desc || '', datum.Asset || '', ''))"},
            {"type": "formula", "as": "d1", "expr": "trim(replace(datum.d0, regexp('^[0-9]+D +'), ''))"}]},
        {"name": "palavras", "source": "L0", "transform": [
            {"type": "formula", "as": "ps", "expr": "split(datum.d1, ' ')"},
            {"type": "flatten", "fields": ["ps"], "index": "k", "as": ["p0"]},
            {"type": "formula", "as": "p", "expr": "test(regexp('[0-9]'), datum.p0) ? datum.p0 : lower(datum.p0)"},
            {"type": "aggregate", "groupby": ["pos"], "ops": ["values"], "fields": ["p"], "as": ["vs"]},
            {"type": "formula", "as": "t", "expr": "join(pluck(datum.vs, 'p'), ' ')"}]},
        {"name": "ideais", "source": "L0", "transform": [{"type": "filter", "expr": "datum.grade"}]},
        {"name": "tiposWO", "source": "L0", "transform": [{"type": "filter", "expr": "!datum.atr && !datum.sim && !datum.grade"}]},
        {"name": "tiposSim", "source": "L0", "transform": [{"type": "filter", "expr": "datum.sim"}]},
        {"name": "tiposAtr", "source": "L0", "transform": [{"type": "filter", "expr": "datum.atr"}]},
        {"name": "L", "source": "L0", "transform": [
            {"type": "lookup", "from": "palavras", "key": "pos", "fields": ["pos"], "values": ["t"], "as": ["dt"], "default": ""},
            {"type": "formula", "as": "desc", "expr": "(isValid(datum.Per) ? datum.Per + ' d · ' : '') + datum.dt"},
            {"type": "formula", "as": "areaF", "expr": "isValid(datum.Area) && datum.Area != '' ? upper(slice(datum.Area, 0, 1)) + lower(slice(datum.Area, 1)) : '—'"},
            {"type": "formula", "as": "woTxt", "expr": "datum.wo != '' ? datum.wo : ideal ? '—' : datum.atr ? 'sem WO' : 'a lançar'"},
            {"type": "formula", "as": "cor", "expr": "datum.atr ? '%s' : '%s'" % (ATRASADA, TEXTO)},
            {"type": "formula", "as": "corWO", "expr": "datum.wo == '' && !datum.atr ? '%s' : datum.cor" % SEC},
            # departamento dono da WO: 2ª linha da célula da WO (cinza, 14 px)
            {"type": "formula", "as": "dep", "expr": "datum.wo != '' && isValid(datum.DepartamentoWO) ? trim('' + datum.DepartamentoWO) : ''"},
            # dica: a mesma da lista do Horizonte (protótipo dicas-wo, 02/12/2026); sem "title" (o Deneb a mostrava como linha "title")
            {"type": "formula", "as": "dica", "expr": S.dica_wo(
                "datum.wo", "datum.Status", "(datum.atr ? max(0, floor((hojeMs - datum.dMs + 43200000) / %d)) : 0)" % DIA, "''",
                "datum.Visao == 'Ideal'", "datum.DescricaoLegivel", "datum.Per", "datum.dMs", "datum.HH", "datum.Pessoas",
                "datum.Asset", "datum.Localizacao", "datum.Area", "datum.Dir", "datum.dep", "datum.HorarioWO")}]},
        {"name": "Lv", "source": "L", "transform": [
            {"type": "formula", "as": "y", "expr": "datum.i * lin - rol"},
            {"type": "filter", "expr": "datum.y + lin > 0 && datum.y < corpo"}]},
        {"name": "barras", "source": "Lv", "transform": [{"type": "filter", "expr": "datum.dia >= 0 && datum.dia <= 5"}]},
        {"name": "totDia", "source": "L0", "transform": [
            {"type": "aggregate", "groupby": ["dia"], "ops": ["sum"], "fields": ["HH"], "as": ["soma"]}]},
        {"name": "dias", "values": [{"j": j, "nome": nm} for j, nm in enumerate(["seg", "ter", "qua", "qui", "sex", "sáb"])], "transform": [
            {"type": "lookup", "from": "totDia", "key": "dia", "fields": ["j"], "values": ["soma"], "as": ["soma"], "default": 0},
            {"type": "formula", "as": "x", "expr": "xd0 + datum.j * ld"},
            {"type": "formula", "as": "dMs", "expr": "ini + datum.j * %d" % DIA},
            {"type": "formula", "as": "cap", "expr": "temCtx ? ((datum.j == 5 ? ctx.CapS : ctx.CapU) || 0) : 0"},
            {"type": "formula", "as": "hoje", "expr": "temCtx && datum.j == hojeIdx"},
            {"type": "formula", "as": "acima", "expr": "datum.soma > datum.cap + 0.0001"},
            {"type": "formula", "as": "dica", "expr":
                "temCtx ? datum.nome + ' ' + " + dmy("datum.dMs") + " + ': ' + " + F("datum.soma") + " + ' HH de ' + " + F("datum.cap")
                + " + ' HH de capacidade' + (datum.acima ? ' (' + " + F("datum.soma - datum.cap") + " + ' HH acima)' : datum.cap > 0 ? ' (folga ' + "
                + F("datum.cap - datum.soma") + " + ' HH)' : ' (sem expediente)') : ''"}]},
        {"name": "cabs", "values": [{"t": "WO", "c": 0}, {"t": "Número do ativo", "c": 1}, {"t": "Área", "c": 2}, {"t": "Recurso", "c": 3},
                                    {"t": "Descrição da atividade", "c": 4}, {"t": "Data ▲", "c": 5}], "transform": [
            {"type": "formula", "as": "x", "expr": "[14, xAtivo, xArea, xRec, xDesc, xData][datum.c]"}]},
        {"name": "legendas", "values": [{"k": "grade", "t": "Prevista pela grade da Quasar", "w": 248}, {"k": "wo", "t": "WO lançada", "w": 136},
                                        {"k": "sim", "t": "A lançar (sem WO ainda)", "w": 218}, {"k": "atr", "t": "Atrasada", "w": 118}], "transform": [
            {"type": "filter", "expr": "datum.k == 'grade' ? ideal : datum.k == 'wo' ? !ideal && temWO : datum.k == 'sim' ? temSim : temAtr"},
            {"type": "window", "ops": ["sum"], "fields": ["w"], "as": ["acum"]},
            {"type": "formula", "as": "x", "expr": "14 + datum.acum - datum.w"}]},
        {"name": "legFim", "source": "legendas", "transform": [{"type": "aggregate", "ops": ["max"], "fields": ["acum"], "as": ["m"]}]},
    ]
    p = "(1 - pow(1 - clamp((entrada - min(datum.i, 12) * 25) / max(1, duracaoEntrada - 200), 0, 1), 3))"
    y0 = "(cab + corpo)"
    meio = "=datum.y + lin / 2"
    linha_rolagem = "max(30, corpo * corpo / max(1, n * lin))"
    tracejado = [4, 3]

    def celula(x, conteudo, limite=None, cor="=datum.cor"):
        return texto(x, meio, conteudo, 16, cor, base="middle", op=p, de="Lv", limit=limite)

    woc = celula(14, "=datum.woTxt", "xAtivo - 20", "=datum.corWO")
    woc["encode"]["update"]["y"] = s("datum.y + (datum.dep != '' ? 14 : lin / 2)")
    depc = texto(14, "=datum.y + 30", "=datum.dep", 14, SEC, base="middle", op=p, de="Lv", limit="xAtivo - 18")
    datac = celula("=xData", "=" + dm("datum.dMs"))
    for m in (woc, datac):
        m["encode"]["update"]["fontWeight"] = s("datum.atr ? 'bold' : 'normal'")
    dentro = {"type": "group",
              "encode": {"update": {"x": v(0), "y": s("cab"), "width": s("width"), "height": s("corpo"), "clip": v(True)}},
              "marks": [
                  retangulo(0, "=datum.y", "=width", "=lin", "transparent", de="Lv", interativo=True, tip="datum.dica",
                            hover={"fill": v(PAGINA)}),
                  regua(0, "=width", "=datum.y + lin", cor=GRADE, de="Lv"),
                  woc,
                  depc,
                  celula("=xAtivo", "=datum.Asset || '—'", "xArea - xAtivo - 10"),
                  celula("=xArea", "=datum.areaF", "xRec - xArea - 10"),
                  celula("=xRec", "=datum.Recurso || '—'", "xDesc - xRec - 6"),
                  celula("=xDesc", "=datum.desc", "xData - xDesc - 14"),
                  datac,
                  retangulo("=xd0 + datum.dia * ld + 8", "=datum.y + 7", "=(ld - 16) * " + p, "=lin - 14",
                            "=datum.atr ? '%s' : '%s'" % (ATRASADA, AZUL), "=datum.sim ? '%s' : 'transparent'" % AZUL, 1.5, 4, de="barras",
                            dash=tracejado, fill_op="datum.sim ? %s : 1" % S.OPAC_SIM),
                  texto("=xd0 + datum.dia * ld + ld / 2", meio, "=" + F("datum.HH"), 16,
                        "=datum.sim ? '%s' : '#FFFFFF'" % TITULO, True, "center", "middle", op=p, de="barras"),
                  retangulo("=width - 6", "=(corpo - %s) * (rolMax > 0 ? rol / rolMax : 0)" % linha_rolagem, 4,
                            "=rolMax > 0 ? %s : 0" % linha_rolagem, BORDA_AZUL, raio=2),
              ]}
    frase = ("!temCtx ? 'Nenhuma atividade com os filtros atuais' : 'Nenhuma atividade programada na semana ' + " + iso("ini") + " + ' (' + "
             + dm("ini") + " + ' a ' + " + dm("ini + %d" % (5 * DIA)) + " + ').'")
    frase2 = ("!temCtx ? 'Mude ou limpe Diretoria e Área.' : isValid(ctx.proxMs) ? 'Próxima semana com atividades, com a visão e os filtros atuais: ' + "
              + iso("ctx.proxMs") + " + '. Escolha-a em Semana ISO.' : 'Nada programado depois desta semana com a visão e os filtros atuais.'")
    marcas = [
        # título: a semana mostrada (o segmentador sem escolha mostra "Todos"); a semana que contém a data do computador é a de hoje
        texto(14, 25, "=temCtx ? 'Semana ' + " + iso("ini") + " + ' · ' + " + dmy("ini") + " + ' a ' + " + dmy("ini + %d" % (5 * DIA))
              + " : 'Programação da semana'", 20, TITULO, True, base="middle", op="pEntrada"),
        texto(440, 26, "=hojeIdx >= 0 && hojeIdx <= 6 ? 'semana de hoje' : ''", 16, SEC, base="middle", op="pEntrada"),
        regua(0, "=width", "=dy", cor=GRADE),
        retangulo("=datum.x", "=cab", "=ld", "=temCtx && datum.cap == 0 ? corpo : 0", PAGINA, de="dias"),
        retangulo("=datum.x", "=dy", "=datum.hoje ? ld : 0", "=height - 32 - dy", BLOCO, de="dias", op=0.7),
        retangulo("=datum.x", "=dy", "=datum.hoje ? ld : 0", 4, AZUL, de="dias"),
        regua("=datum.x", "=datum.x", "=cab - 8", "=cab + corpo + 40", GRADE, de="dias"),
        texto("=datum.x", "=dy + (datum.c == 0 && !ideal ? 20 : 32)", "=datum.t", 16, TITULO, True, base="middle", de="cabs"),
        texto(14, "=dy + 42", "=ideal ? '' : 'depto.'", 14, SEC, base="middle"),
        texto("=datum.x + ld / 2", "=dy + 20", "=datum.hoje ? datum.nome + ' · hoje' : datum.nome", 14, SEC, align="center", base="middle", de="dias"),
        texto("=datum.x + ld / 2", "=dy + 42", "=temCtx ? " + dm("datum.dMs") + " : ''", 16, TITULO, True, "center", "middle", de="dias"),
        regua(0, "=width", "=cab", cor=BORDA_AZUL, largura=1.5),
        dentro,
        texto("=xd0 / 2", "=cab + 130", "=n > 0 ? '' : " + frase, 20, TITULO, True, "center", "middle", op="pEntrada", limit="xd0 - 32"),
        texto("=xd0 / 2", "=cab + 166", "=n > 0 ? '' : " + frase2, 16, SEC, False, "center", "middle", op="pEntrada", limit="xd0 - 32"),
        # rodapé
        regua(0, "=width", "=" + y0, cor=AZUL, largura=2),
        texto(14, "=%s + 20" % y0, "=temCtx ? 'Total de HH · semana ' + " + F("tot") + " + ' de ' + " + F("capSem") + " : 'Total de HH'", 16, TITULO,
              True, base="middle"),
        texto("=xArea", "=%s + 20" % y0, "=!temCtx ? '' : folga >= 0 ? 'folga ' + " + F("folga") + " + ' HH' : '▲ ' + " + F("-folga")
              + " + ' HH acima da capacidade'", 16, "=folga >= 0 ? '%s' : '%s'" % (SEC, ATENCAO), base="middle"),
        texto("=xData - 10", "=%s + 20" % y0, "=rolMax > 0 && rol < rolMax - 1 ? '▼ mais ' + ceil((rolMax - rol) / lin) + (ceil((rolMax - rol) / lin) == 1 ? "
              "' linha (role)' : ' linhas (role)') : ''", 14, SEC, True, "right", "middle"),
        retangulo("=datum.x", "=%s + 2" % y0, "=ld", 36, "transparent", de="dias", interativo=True, tip="datum.dica"),
        texto("=datum.x + ld / 2", "=%s + 20" % y0, "=datum.soma > 0 ? " + F("datum.soma") + " + (datum.acima ? ' ▲' : '') : '—'", 16,
              "=datum.soma > 0 && datum.acima ? '%s' : '%s'" % (ATENCAO, TITULO), True, "center", "middle", de="dias"),
        regua(0, "=width", "=%s + 40" % y0, cor=GRADE),
        texto(14, "=%s + 60" % y0, "=temCtx ? 'Capacidade do dia · semana ' + " + F("capSem") + " + ' HH' : ''", 14, SEC, base="middle"),
        texto("=datum.x + ld / 2", "=%s + 60" % y0, "=temCtx ? " + F("datum.cap") + " : ''", 14, SEC, align="center", base="middle", de="dias"),
        # legenda
        retangulo("=datum.x", "=%s + 85" % y0, 26, 18, "=datum.k == 'atr' ? '%s' : '%s'" % (ATRASADA, AZUL),
                  "=datum.k == 'sim' ? '%s' : 'transparent'" % AZUL, 1.5, 3, de="legendas", dash=tracejado,
                  fill_op="datum.k == 'sim' ? %s : 1" % S.OPAC_SIM),
        texto("=datum.x + 34", "=%s + 94" % y0, "=datum.t", 14, SEC, base="middle", de="legendas"),
        texto("=14 + (length(data('legFim')) ? data('legFim')[0].m || 0 : 0)", "=%s + 94" % y0,
              "=n > 0 ? 'Número na barra = HH do serviço · ▲ = dia acima da capacidade' : ''", 14, SEC, base="middle"),
        texto("=width - 14", "=%s + 94" % y0, "=temCtx && (ctx.AtrFora || 0) > 0 ? ctx.AtrFora + (ctx.AtrFora == 1 ? ' atrasada' : ' atrasadas') + "
              "' em outras semanas (' + " + F("ctx.HHFora || 0") + " + ' HH)' + (isValid(ctx.atrMs) ? ' · mais antiga: ' + " + iso("ctx.atrMs") + " : '') : ''", 14, ATRASADA, True, "right", "middle"),
    ]
    return spec(desc, sinais, dados, marcas)


if __name__ == "__main__":
    S.grava("programacao-semanal.json", spec_grade())
