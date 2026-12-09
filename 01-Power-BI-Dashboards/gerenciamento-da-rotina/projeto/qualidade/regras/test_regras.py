"""Suíte de regras de negócio — Gerenciamento da Rotina (stdlib).

Rodar:  python -I qualidade/regras/test_regras.py

Catálogo: qualidade/regras/regras.md (R01…R29, coluna Estado = OFICIAL / MODELO / DIVERGENTE).
Réplica:  qualidade/scripts/regras_rotina.py (o que o modelo faz hoje e, nas DIVERGENTES, a norma).

Convenção para regras DIVERGENTES (modelo ≠ R005 ou ≠ leitura usual pendente de decisão):
  - test_atual_*  documenta o comportamento do modelo hoje   (passa);
  - test_norma_*  documenta o comportamento da norma         (passa);
  - test_convergencia_* ficava SKIP "AGUARDANDO DECISÃO"; desde 06/12/2026 (decisões D-1…D-7 do brief)
    compara o MODELO NOVO (réplica qualidade/scripts/regras_v2.py = RotinaV2) com a regra decidida e passa.
  - test_atual_* continua documentando o modelo ANTIGO (ProjetoPbipGR), que não muda.
Regras do modelo novo: classes R30…R46 (catálogo em regras.md, seção "Modelo v2").
Teste que falha não se ajusta para passar: investigue e reporte.
Última revisão: 06/12/2026.
"""
import datetime as dt
import math
from collections import Counter
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import regras_rotina as rr  # noqa: E402
import regras_v2 as v2  # noqa: E402
import gerar_config_semente as semente  # noqa: E402  (só funções puras: metas(), feriados(), MOTIVOS)

D = dt.date
AGUARDANDO = "AGUARDANDO DECISÃO do dono do processo — ver regras.md"
DECIDIDO = "decidido em 06/12/2026 (brief §13) — compara o modelo v2"


def _metas_semente():
    """Metas da planilha semente config/Metas.xlsx (D-1), no formato da réplica v2."""
    _, met = semente.metas()
    cab = met[0]
    out = []
    for l in met[1:]:
        r = dict(zip(cab, l))
        tipo = "Percentual" if r["Indicador"] in ("TREIN", "FERIAS") else "Contagem"
        out.append({"ind": r["Indicador"], "qtd": r["Quantidade"], "cadencia": r["Cadencia"], "publico": r["Publico"],
                    "inicio": r["VigenciaInicio"], "fim": r["VigenciaFim"], "tipo": tipo})
    return out


def _feriados_semente():
    return v2.feriados_confirmados([(l[0], l[3]) for l in semente.feriados()[1:]])


def _cal(ano=2026):
    return v2.calendario(D(ano, 1, 1), D(ano, 12, 31), _feriados_semente())


def _pessoa(chave, funcao, participa=True, entrada=None, saida=None):
    return {"chave": chave, "funcao": funcao, "participa": participa, "entrada": entrada, "saida": saida}


def mes(ano, m):
    ini = D(ano, m, 1)
    fim = (D(ano, m + 1, 1) if m < 12 else D(ano + 1, 1, 1)) - dt.timedelta(days=1)
    return rr.datas(ini, fim)


COORD = {"funcao": "Coordenador", "just": []}
PLAN = {"funcao": "Planejador", "just": []}


# =============================================================== metas por indicador/cadência
class R01_MetaDDS(unittest.TestCase):
    """R01 OFICIAL — DDS: 3 por semana, Coordenador (R005 = painel)."""

    def test_tabela_e_norma(self):
        self.assertEqual(rr.INDICADORES["DDS"]["semanal"], 3)
        self.assertEqual(rr.NORMA_R005["DDS"], (3, "semanal", "Coordenador"))

    def test_semana_inteira_coordenador(self):
        semana = rr.datas(D(2026, 2, 2), D(2026, 2, 8))  # S2 de fevereiro (seg–dom)
        self.assertEqual(rr.meta_semanal([COORD], semana, "DDS"), 3)

    def test_planejador_sem_meta(self):
        semana = rr.datas(D(2026, 2, 2), D(2026, 2, 8))
        self.assertEqual(rr.meta_semanal([PLAN], semana, "DDS"), 0)


class R02_MetaInspecoesDiarias(unittest.TestCase):
    """R02 OFICIAL — ATP, AST e Risco Crítico: 1 por dia, Coordenador (valor da meta)."""

    def test_valor_igual_norma(self):
        for ind in ("ATP", "AST", "RISCO CRÍTICO"):
            self.assertEqual(rr.INDICADORES[ind]["diario"], 1, ind)
            self.assertEqual(rr.NORMA_R005[ind], (1, "diario", "Coordenador"), ind)

    def test_um_dia_um_coordenador(self):
        self.assertEqual(rr.meta_diaria([COORD], [D(2026, 3, 10)], ["ATP"]), 1)


class R03_FormulaATP_AST_RC(unittest.TestCase):
    """R03 DIVERGENTE (D02) — painel: ATP = AST = RC = Inspeções + CCFV; R005: três entregas distintas."""
    c = {"insp": 10, "ccfv": 4, "atp_lista": 7, "insp_rc_sim": 3}

    def test_atual_tres_iguais(self):
        v = {i: rr.realizado_por_indicador(i, self.c) for i in ("ATP", "AST", "RISCO CRÍTICO")}
        self.assertEqual(set(v.values()), {14})

    def test_atual_lista_atp_ignorada(self):
        self.assertEqual(rr.realizado_por_indicador("ATP", dict(self.c, atp_lista=999)), 14)

    def test_atual_borda_sem_inspecao_so_ccfv(self):
        self.assertEqual(rr.realizado_por_indicador("RISCO CRÍTICO", {"insp": 0, "ccfv": 2}), 2)

    def test_norma_tres_distintos_hipotese(self):
        v = [rr.realizado_por_indicador_norma(i, self.c) for i in ("ATP", "AST", "RISCO CRÍTICO")]
        self.assertEqual(v, [7, 10, 3])

    def test_convergencia(self):
        """v2 (D-2, transição): ATP = lista ATP; AST = toda inspeção; RC = inspeção com RISCO CRÍTICO = SIM."""
        inspecoes = ["SIM", "SIM", "Sim ", "NÃO", "NA", None, "NÃO", None, "NA", "NÃO"]  # 10 inspeções, 3 com SIM
        cont = Counter(i for rc in inspecoes for i in v2.indicadores_da_inspecao(rc))
        v = {"ATP": 7, "AST": cont["AST"], "RISCO CRÍTICO": cont["RC"]}  # ATP: 7 itens da lista ATP
        for ind in ("ATP", "AST", "RISCO CRÍTICO"):
            self.assertEqual(v[ind], rr.realizado_por_indicador_norma(ind, self.c), ind)


class R04_MetaCCFV(unittest.TestCase):
    """R04 DIVERGENTE (D04) — painel 1/dia, 5/semana, 20/mês; R005: 2 por semana."""

    def test_atual(self):
        i = rr.INDICADORES["CCFV"]
        self.assertEqual((i["diario"], i["semanal"], i["mensal"]), (1, 5, 20))
        semana = rr.datas(D(2026, 2, 2), D(2026, 2, 8))
        self.assertEqual(rr.meta_semanal([COORD], semana, "CCFV"), 5)

    def test_norma(self):
        self.assertEqual(rr.NORMA_R005["CCFV"], (2, "semanal", "Coordenador"))

    def test_convergencia(self):
        """v2 (D-1): CCFV 2/semana na tabela de metas; uma semana ISO cheia de um Coordenador = 2."""
        ccfv = [m for m in _metas_semente() if m["ind"] == "CCFV"]
        self.assertEqual([(m["qtd"], m["cadencia"], m["publico"]) for m in ccfv], [(2, "Semanal", "Coordenador")])
        cot = v2.cotas([_pessoa("c", "Coordenador")], ccfv, _cal(), set())
        semana = [c for c in cot if D(2026, 2, 2) <= c["data"] <= D(2026, 2, 8)]
        self.assertAlmostEqual(sum(c["cota"] for c in semana), rr.NORMA_R005["CCFV"][0])


class R05_MetaTemposMovimentos(unittest.TestCase):
    """R05 DIVERGENTE — valor 1/semana = R005, mas o painel cobra de TODAS as funções (R005: Coordenador);
    e a meta mensal do painel = nº de semanas do mês (5–6), não os 4/mês da tabela (D04)."""

    def test_atual_planejador_tem_meta(self):
        semana = rr.datas(D(2026, 2, 2), D(2026, 2, 8))
        self.assertEqual(rr.meta_semanal([PLAN], semana, "TEMPOS E MOV."), 1)

    def test_atual_mensal_igual_semanas_do_mes(self):
        self.assertEqual(rr.meta_mensal([COORD], mes(2026, 3), "TEMPOS E MOV."), 6)  # março: S1..S6
        self.assertEqual(rr.meta_mensal([COORD], mes(2026, 1), "TEMPOS E MOV."), 5)
        self.assertEqual(rr.INDICADORES["TEMPOS E MOV."]["mensal"], 4)  # tabela diz 4, não usada

    def test_norma(self):
        self.assertEqual(rr.NORMA_R005["TEMPOS E MOV."], (1, "semanal", "Coordenador"))

    def test_convergencia(self):
        """v2 (D-6): T&M só Coordenador — Planejador não tem cota."""
        tm = [m for m in _metas_semente() if m["ind"] == "TM"]
        self.assertEqual(v2.cotas([_pessoa("p", "Planejador")], tm, _cal(), set()), [])
        cot = v2.cotas([_pessoa("c", "Coordenador")], tm, _cal(), set())
        self.assertAlmostEqual(sum(c["cota"] for c in cot if D(2026, 2, 2) <= c["data"] <= D(2026, 2, 8)), 1)


class R06_MetaInova(unittest.TestCase):
    """R06 DIVERGENTE — valor 2/mês = R005, mas o painel só cobra Coordenador; R005: 'Todos'."""

    def test_atual(self):
        self.assertEqual(rr.meta_mensal([COORD], mes(2026, 7), "Inova / Atitude"), 2)
        self.assertEqual(rr.meta_mensal([PLAN], mes(2026, 7), "Inova / Atitude"), 0)

    def test_norma(self):
        self.assertEqual(rr.NORMA_R005["Inova / Atitude"], (2, "mensal", "Todos"))

    def test_convergencia(self):
        """v2 (D-1/D-6): Inova 2/mês para Todos — Planejador e Analista também."""
        ino = [m for m in _metas_semente() if m["ind"] == "INOVA"]
        for f in ("Planejador", "Analista", "Coordenador"):
            cot = v2.cotas([_pessoa("x", f)], ino, _cal(), set())
            self.assertAlmostEqual(sum(c["cota"] for c in cot if c["data"].month == 7), 2, msg=f)


class R07_MetaNotificacaoPARE(unittest.TestCase):
    """R07 MODELO — Notificação e PARE: 1 por pessoa/mês, qualquer função; sem meta na R005.
    HSMetaMensal NÃO multiplica pelos meses; MetaNotificao/Pare multiplica."""

    def test_sem_norma(self):
        self.assertIsNone(rr.NORMA_R005["NOTIFCAÇÃO"])
        self.assertIsNone(rr.NORMA_R005["PARE"])

    def test_hsmetamensal_ignora_meses(self):
        tri = mes(2026, 1) + mes(2026, 2) + mes(2026, 3)
        self.assertEqual(rr.meta_mensal([COORD, PLAN, COORD], tri, "PARE"), 3)

    def test_metanotificao_multiplica_meses(self):
        tri = mes(2026, 1) + mes(2026, 2) + mes(2026, 3)
        self.assertEqual(rr.meta_notif_pare(3, tri), 9)

    def test_semanal_tambem_1_por_pessoa(self):
        self.assertEqual(rr.meta_semanal([PLAN, COORD], mes(2026, 5), "NOTIFCAÇÃO"), 2)


# =============================================================== calendário
class R08_DiaUtil(unittest.TestCase):
    """R08 DIVERGENTE (D01) — modelo: seg–sex OU feriado; leitura usual: seg–sex E não feriado.
    A R005 não define dia útil: a 'norma' aqui é a recomendação D01, pendente de decisão."""
    ano = rr.calendario_do_ano(2026)

    def test_atual_feriado_em_dia_de_semana_e_util(self):
        self.assertEqual(rr.dia_util_modelo(D(2026, 4, 21)), 1)  # Tiradentes, terça

    def test_atual_feriado_no_domingo_vira_util(self):
        self.assertEqual(rr.dia_util_modelo(D(2026, 11, 15)), 1)  # domingo + feriado

    def test_atual_sabado_comum(self):
        self.assertEqual(rr.dia_util_modelo(D(2026, 11, 14)), 0)

    def test_atual_total_2026(self):
        self.assertEqual(sum(rr.dia_util_modelo(d) for d in self.ano), 262)

    def test_norma_total_2026(self):
        self.assertEqual(sum(rr.dia_util_proposta(d) for d in self.ano), 249)
        self.assertEqual(rr.dia_util_proposta(D(2026, 4, 21)), 0)
        self.assertEqual(rr.dia_util_proposta(D(2026, 11, 15)), 0)

    def test_por_mes_atual_e_norma(self):
        atual = [sum(rr.dia_util_modelo(d) for d in mes(2026, m)) for m in range(1, 13)]
        norma = [sum(rr.dia_util_proposta(d) for d in mes(2026, m)) for m in range(1, 13)]
        self.assertEqual(atual, [22, 20, 22, 22, 21, 22, 23, 21, 22, 22, 22, 23])
        self.assertEqual(norma, [21, 18, 22, 20, 20, 21, 23, 21, 21, 21, 19, 22])

    def test_convergencia(self):
        """v2 (D-4): seg–sex exceto feriados confirmados da tabela → 249 em 2026."""
        cal = _cal()
        self.assertEqual(sum(r["util"] for r in cal.values()), 249)


class R09_SemanaDoMes(unittest.TestCase):
    """R09 MODELO (D07) — semana começa na segunda; S1 = dia 1 até o 1º domingo; rótulo sem mês."""

    def test_mes_comecando_no_domingo_s1_de_um_dia(self):
        self.assertEqual(rr.semana_do_mes(D(2026, 2, 1)), "S1")  # domingo
        self.assertEqual(rr.semana_do_mes(D(2026, 2, 2)), "S2")  # segunda

    def test_mes_comecando_na_segunda(self):
        self.assertEqual(rr.semana_do_mes(D(2026, 6, 7)), "S1")  # domingo
        self.assertEqual(rr.semana_do_mes(D(2026, 6, 8)), "S2")

    def test_seis_semanas(self):
        self.assertEqual(rr.semana_do_mes(D(2026, 3, 31)), "S6")
        n = {m: len({rr.semana_do_mes(d) for d in mes(2026, m)}) for m in range(1, 13)}
        self.assertEqual(sorted(m for m, k in n.items() if k == 6), [3, 8, 11])
        self.assertEqual(sum(n.values()), 63)

    def test_rotulo_sem_mes_funde_meses(self):
        rot = {rr.semana_do_mes(d) for d in mes(2026, 1) + mes(2026, 2)}
        self.assertEqual(len(rot), 5)  # S1..S5 de jan e fev viram 5 itens, não 10


class R10_MetaDiaria(unittest.TestCase):
    """R10 MODELO (D04) — HSMetaDiária: (dias do filtro − datas justificadas) × Σ Diário, só Coordenador;
    conta TODOS os dias (fim de semana e feriado)."""

    def test_mes_inteiro_conta_fim_de_semana(self):
        self.assertEqual(rr.meta_diaria([COORD], mes(2026, 1), ["ATP"]), 31)

    def test_justificativa_por_data_distinta(self):
        p = {"funcao": "Coordenador", "just": [D(2026, 1, 5), D(2026, 1, 5), D(2026, 1, 10)]}
        self.assertEqual(rr.meta_diaria([p], mes(2026, 1), ["ATP"]), 29)

    def test_sem_indicador_soma_quatro(self):
        self.assertEqual(rr.meta_diaria([COORD], [D(2026, 1, 5)], ["ATP", "AST", "RISCO CRÍTICO", "CCFV"]), 4)
        self.assertEqual(rr.meta_mensal([COORD], [D(2026, 1, 5)], None), 4)

    def test_planejador_zero(self):
        self.assertEqual(rr.meta_diaria([PLAN], mes(2026, 1), ["ATP"]), 0)

    def test_periodo_vazio(self):
        self.assertEqual(rr.meta_diaria([COORD], [], ["ATP"]), 0)


# =============================================================== justificativa
class R11_MetaSemanalJustificativa(unittest.TestCase):
    """R11 MODELO (D05/D07) — HSMetaSemanal: Semanal × Σ semanas (dias − LINHAS justificadas)/dias;
    semana partida vale 1 semana inteira; dias de calendário."""

    def test_fevereiro_cinco_semanas(self):
        self.assertEqual(rr.meta_semanal([COORD], mes(2026, 2), "DDS"), 15)

    def test_semana_partida_de_um_dia_justificada_zera(self):
        p = {"funcao": "Coordenador", "just": [D(2026, 2, 1)]}  # S1 = só o dia 1
        self.assertEqual(rr.meta_semanal([p], mes(2026, 2), "DDS"), 12)

    def test_linhas_duplicadas_contam_duas_vezes(self):
        p = {"funcao": "Coordenador", "just": [D(2026, 2, 3), D(2026, 2, 3)]}
        semana = rr.datas(D(2026, 2, 2), D(2026, 2, 8))
        self.assertAlmostEqual(rr.meta_semanal([p], semana, "DDS"), 3 * 5 / 7)

    def test_dois_meses_fundem_semanas(self):
        self.assertEqual(rr.meta_semanal([COORD], mes(2026, 1) + mes(2026, 2), "DDS"), 15)  # não 30


class R12_MetaMensalJustificativa(unittest.TestCase):
    """R12 MODELO (D05) — HSMetaMensal: Mensal × Σ Coordenador Σ mês (dias úteis − linhas justificadas)/dias úteis.
    Justificativa em sábado/domingo também desconta; pode ficar negativa."""

    def test_sem_justificativa_meta_cheia(self):
        self.assertAlmostEqual(rr.meta_mensal([COORD], mes(2026, 11), "ATP"), 20)

    def test_justificativa_no_sabado_desconta(self):
        p = {"funcao": "Coordenador", "just": [D(2026, 11, 7)]}  # sábado
        self.assertAlmostEqual(rr.meta_mensal([p], mes(2026, 11), "ATP"), 20 * 21 / 22)

    def test_mais_justificativas_que_dias_uteis_fica_negativa(self):
        p = {"funcao": "Coordenador", "just": mes(2026, 11)[:30]}
        self.assertLess(rr.meta_mensal([p], mes(2026, 11), "ATP"), 0)

    def test_dois_meses(self):
        self.assertAlmostEqual(rr.meta_mensal([COORD], mes(2026, 1) + mes(2026, 2), "DDS"), 24)

    def test_planejador_zero(self):
        self.assertEqual(rr.meta_mensal([PLAN], mes(2026, 11), "DDS"), 0)


class R13_MetaMensalAlternativa(unittest.TestCase):
    """R13 MODELO (D03) — HSMensal: todas as funções × (dias corridos − datas justificadas distintas)/dias × Mensal."""

    def test_dias_corridos_e_distintas(self):
        p = {"funcao": "Planejador", "just": [D(2026, 11, 7), D(2026, 11, 7)]}
        self.assertAlmostEqual(rr.meta_mensal_alternativa([p], mes(2026, 11), "ATP"), 20 * 29 / 30)

    def test_difere_da_hsmetamensal(self):
        p = {"funcao": "Coordenador", "just": [D(2026, 11, 7)]}
        self.assertNotAlmostEqual(rr.meta_mensal_alternativa([p], mes(2026, 11), "ATP"),
                                  rr.meta_mensal([p], mes(2026, 11), "ATP"))


class R14_JustificativaValida(unittest.TestCase):
    """R14 MODELO (D05) — qualquer célula não vazia da grade é justificativa (sem lista de motivos)."""

    def test_celulas(self):
        grade = {D(2026, 3, 2): "Férias", D(2026, 3, 3): None, D(2026, 3, 4): " ", D(2026, 3, 7): "x"}
        self.assertEqual([d for d, _ in rr.justificativas_unpivot(grade)],
                         [D(2026, 3, 2), D(2026, 3, 4), D(2026, 3, 7)])  # espaço e sábado contam


# =============================================================== status, variação, percentuais
class R15_IconesPrecedencia(unittest.TestCase):
    """R15 MODELO (D06) — Mensal: OK > JUSTIFICADO > DESCONSIDERAR > PENDENTE;
    Dia/Semana: JUSTIFICADO > OK > DESCONSIDERAR > PENDENTE."""

    def test_bateu_meta_e_tem_justificativa(self):
        self.assertEqual(rr.icone_mensal(20, 20, 1, "Coordenador"), "OK")
        self.assertEqual(rr.icone_dia_semana(20, 20, 1, "Coordenador"), "JUSTIFICADO")

    def test_borda_igual_a_meta_e_ok(self):
        self.assertEqual(rr.icone_mensal(5, 5, 0, "Coordenador"), "OK")
        self.assertEqual(rr.icone_dia_semana(5, 5, 0, "Coordenador"), "OK")

    def test_planejador_abaixo_sem_justificativa(self):
        self.assertEqual(rr.icone_mensal(0, 2, 0, "Planejador"), "DESCONSIDERAR")
        self.assertEqual(rr.icone_dia_semana(0, 2, 0, "Planejador"), "DESCONSIDERAR")

    def test_planejador_com_justificativa(self):
        self.assertEqual(rr.icone_mensal(0, 2, 1, "Planejador"), "JUSTIFICADO")

    def test_mais_de_uma_funcao_no_contexto_vira_pendente(self):
        self.assertEqual(rr.icone_mensal(0, 2, 0, None), "PENDENTE")

    def test_um_dia_justificado_marca_o_mes(self):
        self.assertEqual(rr.icone_mensal(3, 19, 1, "Coordenador"), "JUSTIFICADO")

    def test_cor(self):
        self.assertEqual(rr.cor(5, 5), "#1E9137")
        self.assertEqual(rr.cor(4.99, 5), "#C22525")


class R16_MetaDinamica(unittest.TestCase):
    """R16 MODELO — semanas selecionadas < semanas do mês → meta semanal; senão mensal."""

    def test_parcial_semanal(self):
        self.assertEqual(rr.meta_dinamica(2, 5, "sem", "mes"), "sem")

    def test_mes_inteiro_mensal(self):
        self.assertEqual(rr.meta_dinamica(5, 5, "sem", "mes"), "mes")

    def test_mes_de_seis_semanas_com_cinco(self):
        self.assertEqual(rr.meta_dinamica(5, 6, "sem", "mes"), "sem")


class R17_SinalVariacao(unittest.TestCase):
    """R17 MODELO (D08) — Mensal = realizado − meta; Diário/Semanal = meta − realizado (sinal oposto)."""

    def test_falta(self):
        self.assertEqual(rr.variacao_mensal(3, 5), -2)
        self.assertEqual(rr.variacao_diaria(3, 5), 2)
        self.assertEqual(rr.variacao_semanal(3, 5), 2)

    def test_sobra(self):
        self.assertEqual(rr.variacao_mensal(7, 5), 2)
        self.assertEqual(rr.variacao_semanal(7, 5), -2)

    def test_zero(self):
        self.assertEqual(rr.variacao_mensal(5, 5), rr.variacao_diaria(5, 5))


class R18_PercentuaisHS(unittest.TestCase):
    """R18 MODELO — %HSDiário/%HSSemanal = DIVIDE(real, meta, 0); %HSMês = divisão simples; nenhum tem teto."""

    def test_passa_de_100(self):
        self.assertEqual(rr.pct_mes(30, 20), 1.5)
        self.assertEqual(rr.pct_diario(6, 4), 1.5)

    def test_meta_zero(self):
        self.assertEqual(rr.pct_diario(3, 0), 0)
        self.assertEqual(rr.pct_mes(3, 0), math.inf)
        self.assertTrue(math.isnan(rr.pct_mes(0, 0)))


class R19_Teto(unittest.TestCase):
    """R19 MODELO (D24) — teto 100% por indicador em %Aderencia Indicador; Notificação sem teto;
    PARE com teto só na média."""

    def test_aderencia_indicador(self):
        self.assertEqual(rr.aderencia_indicador(30, 20), 1)
        self.assertEqual(rr.aderencia_indicador(10, 20), 0.5)
        self.assertEqual(rr.aderencia_indicador(20, 20), 1)

    def test_meta_zero_vira_zero(self):  # DIVIDE→BLANK; MIN(BLANK,1)=0 (semântica DAX documentada)
        self.assertEqual(rr.aderencia_indicador(5, 0), 0)

    def test_notificacao_sem_teto(self):
        self.assertEqual(rr.aderencia_notificacao([5, 0, 0, 0], 1), 1.25)

    def test_pare_teto_na_media_compensa(self):
        self.assertEqual(rr.aderencia_pare([5, 0, 0, 0], 1), 1)
        self.assertEqual(rr.aderencia_pare_teto_por_pessoa([5, 0, 0, 0], 1), 0.25)  # alternativa D24

    def test_pare_dois_meses(self):
        self.assertEqual(rr.aderencia_pare([1, 1], 2), 0.5)


class R20_AderenciaPonderada(unittest.TestCase):
    """R20 MODELO (D21) — Σ peso × MIN(real/meta,1) ÷ Σ peso; pesos todos 10% → média simples."""

    def test_pesos_iguais(self):
        self.assertEqual({v["peso"] for v in rr.INDICADORES.values()}, {0.10})
        self.assertAlmostEqual(sum(v["peso"] for v in rr.INDICADORES.values()), 0.90)

    def test_media_simples(self):
        self.assertAlmostEqual(rr.aderencia_ponderada([("DDS", 12, 12), ("CCFV", 10, 20)]), 0.75)

    def test_teto_antes_de_ponderar(self):
        self.assertAlmostEqual(rr.aderencia_ponderada([("DDS", 24, 12), ("CCFV", 0, 20)]), 0.5)

    def test_indicador_sem_meta_puxa_para_baixo(self):
        self.assertAlmostEqual(rr.aderencia_ponderada([("DDS", 12, 12), ("NOTIFCAÇÃO", 0, 0)]), 0.5)


class R21_RealizadoSemIndicador(unittest.TestCase):
    """R21 MODELO (D02/D22) — sem indicador único, HSRealizado = 4×Inspeções + 3×CCFV + DDS + T&M
    (o mesmo registro é contado várias vezes)."""

    def test_dupla_contagem(self):
        c = {"insp": 10, "ccfv": 4, "dds": 3, "tm": 2}
        self.assertEqual(rr.realizado_por_indicador(None, c), 4 * 10 + 3 * 4 + 3 + 2)
        self.assertNotEqual(rr.realizado_por_indicador(None, c), 10 + 4 + 3 + 2)

    def test_tudo_zero(self):
        self.assertEqual(rr.realizado_por_indicador(None, {}), 0)


# =============================================================== pessoas
class R22_PctTreinamento(unittest.TestCase):
    """R22 DIVERGENTE (D09) — painel: COALESCE(OK ÷ Vencidos, 1); R005: 100% mensal, fórmula não definida.
    Leitura candidata (doc 06): OK ÷ total considerado."""
    base = ["OK", "OK", "OK", "Vencido"]

    def test_atual_passa_de_100(self):
        self.assertEqual(rr.pct_treinamento(self.base), 3)

    def test_atual_sem_vencido_100(self):
        self.assertEqual(rr.pct_treinamento(["OK", "A Vencer 30 dias"]), 1)
        self.assertEqual(rr.pct_treinamento([]), 1)

    def test_atual_so_vencidos_zero(self):
        self.assertEqual(rr.pct_treinamento(["Vencido"]), 0)

    def test_norma_candidata(self):
        self.assertEqual(rr.pct_treinamento_norma(self.base), 0.75)
        self.assertAlmostEqual(rr.pct_treinamento_norma(["OK", "OK", "A Vencer 30 dias"]), 2 / 3)

    def test_convergencia(self):
        """v2 (D-7): pessoas sem vencido ÷ pessoas do cadastro. 4 pessoas, 1 com vencido → 75%
        (a candidata 'OK ÷ linhas' do doc 06 foi substituída pela fórmula decidida, que conta pessoas)."""
        ps = [_pessoa(k, "Coordenador") for k in "abcd"]
        self.assertEqual(v2.pct_treinamento(ps, D(2026, 11, 3), {"d"}), 0.75)


class R23_Ferias(unittest.TestCase):
    """R23 MODELO — Status 2 = 'Concluido' se hoje > Fim e Status ≠ 'Marcar'; %Ferias = concluídas ÷ linhas.
    R005: 100% anual, fórmula não definida."""
    hoje = D(2026, 12, 2)

    def test_terminou_ontem(self):
        self.assertEqual(rr.status_ferias(self.hoje, D(2026, 12, 1), "Gozada"), "Concluido")

    def test_termina_hoje_pendente(self):
        self.assertEqual(rr.status_ferias(self.hoje, self.hoje, "Gozada"), "Pendente")

    def test_marcar_pendente_sem_caixa(self):
        self.assertEqual(rr.status_ferias(self.hoje, D(2026, 1, 1), "Marcar"), "Pendente")
        self.assertEqual(rr.status_ferias(self.hoje, D(2026, 1, 1), "marcar"), "Pendente")

    def test_sem_data_de_fim(self):
        # Semântica DAX: TODAY() > BLANK é verdadeiro → 'Concluido'. O doc 01 (RN49) diz 'Pendente':
        # divergência documento × modelo, conferir no Desktop.
        self.assertEqual(rr.status_ferias(self.hoje, None, None), "Concluido")

    def test_pct(self):
        linhas = [("A", D(2026, 3, 1), "Gozada"), ("B", D(2026, 12, 20), "Gozada"), ("", D(2026, 1, 1), "")]
        self.assertAlmostEqual(rr.pct_ferias(linhas, self.hoje), 1 / 3)  # nome vazio não conta no COUNTAX


class R24_ExclusoesDePessoas(unittest.TestCase):
    """R24 MODELO (D12/D13) — M remove 'Cardim, Mauro (Contratada-C)' e 'Falcão, Iara S' (exato);
    relatório remove vazio e 'Camargo, Igor B'. Exclusões por página (RN09) não estão na réplica."""

    def test_m(self):
        self.assertFalse(rr.no_cadastro_m("Falcão, Iara S"))
        self.assertFalse(rr.no_cadastro_m("Nome"))
        self.assertTrue(rr.no_cadastro_m("falcao, iara s"))  # M é sensível a caixa
        self.assertTrue(rr.no_cadastro_m("Camargo, Igor B"))

    def test_relatorio(self):
        self.assertFalse(rr.visivel_no_relatorio("Camargo, Igor B"))
        self.assertFalse(rr.visivel_no_relatorio(""))
        self.assertFalse(rr.visivel_no_relatorio(None))
        self.assertTrue(rr.visivel_no_relatorio("Fulano, X"))


class R25_VinculoRegistroPessoa(unittest.TestCase):
    """R25 MODELO (RN02/RN03/D19) — registro → pessoa por e-mail do autor (ou matrícula);
    sem par = órfão, fora do painel."""
    cad = {"usuario@exemplo.com", "usuario@exemplo.com"}

    def test_ccfv_minuscula_antes(self):
        self.assertEqual(rr.vincula_ccfv("usuario@exemplo.com", self.cad), "usuario@exemplo.com")
        self.assertIsNone(rr.vincula_ccfv(" usuario@exemplo.com", self.cad))  # sem Trim
        self.assertIsNone(rr.vincula_ccfv("usuario@exemplo.com", self.cad))
        self.assertIsNone(rr.vincula_ccfv(None, self.cad))

    def test_inova_maiuscula_descartada(self):
        self.assertEqual(rr.vincula_inova("usuario@exemplo.com", self.cad), "usuario@exemplo.com")
        self.assertIsNone(rr.vincula_inova("usuario@exemplo.com", self.cad))  # D19

    def test_relacionamento_sem_caixa(self):
        self.assertEqual(rr.vincula_relacionamento("BETO@X.COM", self.cad), "usuario@exemplo.com")
        self.assertIsNone(rr.vincula_relacionamento("usuario@exemplo.com", self.cad))

    def test_matricula(self):
        self.assertEqual(rr.vincula_matricula(123, {123, 456}), 123)
        self.assertIsNone(rr.vincula_matricula(999, {123, 456}))


class R26_FiltrosDeAno(unittest.TestCase):
    """R26 MODELO (D16/D17) — [Ano] = 2026 cravado em 6 tabelas; Inova e Treinamento sem filtro;
    calendário = anos de ATP[Created]."""

    def test_bordas(self):
        for t in rr.TABELAS_COM_FILTRO_2026:
            self.assertFalse(rr.mantem_por_ano(t, D(2025, 12, 31)), t)
            self.assertTrue(rr.mantem_por_ano(t, D(2026, 1, 1)), t)
            self.assertTrue(rr.mantem_por_ano(t, D(2026, 12, 31)), t)
            self.assertFalse(rr.mantem_por_ano(t, D(2027, 1, 1)), t)
            self.assertFalse(rr.mantem_por_ano(t, None), t)

    def test_sem_filtro(self):
        self.assertTrue(rr.mantem_por_ano("InovEmpresaX/Atitude", D(2025, 6, 1)))
        self.assertTrue(rr.mantem_por_ano("Treinamento", D(2024, 6, 1)))

    def test_calendario(self):
        self.assertEqual(len(rr.calendario_por_atp([D(2026, 3, 1), D(2026, 9, 1)])), 365)
        self.assertEqual(len(rr.calendario_por_atp([D(2025, 12, 31), D(2026, 1, 1)])), 730)
        with self.assertRaises(ValueError):
            rr.calendario_por_atp([])


class R27_FerramentaNotificacaoPARE(unittest.TestCase):
    """R27 MODELO — Notificação = Ferramenta 'Notificação de Perigo'; PARE = 'Pare' (DAX sem caixa)."""
    f = ["Pare", "PARE", "Notificação de Perigo", "notificação de perigo", "Outro", None]

    def test_contagens(self):
        self.assertEqual(rr.conta_ferramenta(self.f, "Pare"), 2)
        self.assertEqual(rr.conta_ferramenta(self.f, "Notificação de Perigo"), 2)


class R28_StatusInova(unittest.TestCase):
    """R28 MODELO — Inova exclui Status 'Cancelado' e 'Rascunho' (M, sensível a caixa); elegível não definido."""

    def test_status(self):
        self.assertFalse(rr.inova_mantem_status("Cancelado"))
        self.assertFalse(rr.inova_mantem_status("Rascunho"))
        self.assertTrue(rr.inova_mantem_status("cancelado"))
        self.assertTrue(rr.inova_mantem_status(None))
        self.assertTrue(rr.inova_mantem_status("Em análise"))


class R29_ContratadaDePara(unittest.TestCase):
    """R29 MODELO — de-para de contratada (troca de trecho, sensível a caixa) e aparo."""

    def test_de_para(self):
        self.assertEqual(rr.padroniza_contratada(" CONTRATADA-I "), "CONTRATADA-I")
        self.assertEqual(rr.padroniza_contratada("CONTRATADA-D"), "CONTRATADA-D")
        self.assertEqual(rr.padroniza_contratada("CONTRATADA-G LTDA"), "CONTRATADA-G LTDA")
        self.assertEqual(rr.padroniza_contratada("pro service"), "pro service")
        self.assertIsNone(rr.padroniza_contratada(None))


# =============================================================== MODELO v2 (RotinaV2) — decisões D-1…D-7
class R30_DiaUtilV2(unittest.TestCase):
    """R30 (D-4) — dia útil = seg–sex E não feriado CONFIRMADO; 'A confirmar' não entra."""

    def test_bordas(self):
        f = _feriados_semente()
        self.assertEqual(v2.dia_util(D(2026, 4, 21), f), 0)   # Tiradentes, terça
        self.assertEqual(v2.dia_util(D(2026, 11, 15), f), 0)  # feriado no domingo continua 0
        self.assertEqual(v2.dia_util(D(2026, 11, 14), f), 0)  # sábado
        self.assertEqual(v2.dia_util(D(2026, 7, 28), f), 1)   # candidato estadual 'A confirmar' não conta
        self.assertEqual(v2.dia_util(D(2026, 11, 16), f), 1)

    def test_2027_e_por_mes(self):
        cal27 = _cal(2027)
        self.assertEqual(cal27[D(2027, 3, 26)]["util"], 0)   # Sexta-feira Santa 2027 (Páscoa 28/03)
        self.assertEqual(cal27[D(2027, 2, 8)]["util"], 0)    # Carnaval 2027
        self.assertEqual(cal27[D(2027, 5, 27)]["util"], 0)   # Corpus Christi 2027
        cal = _cal()
        por_mes = [sum(r["util"] for d, r in cal.items() if d.month == m) for m in range(1, 13)]
        self.assertEqual(por_mes, [21, 18, 22, 20, 20, 21, 23, 21, 21, 21, 19, 22])

    def test_situacao_texto(self):
        self.assertEqual(v2.feriados_confirmados([(D(2026, 1, 1), " confirmado "), (D(2026, 7, 28), "A confirmar"), (None, "Confirmado")]),
                         {D(2026, 1, 1)})


class R31_SemanaISO(unittest.TestCase):
    """R31 (D-4) — semana ISO seg–dom; a semana pertence ao ano da sua quinta-feira (inclui semana 53)."""

    def test_viradas(self):
        self.assertEqual(v2.semana_iso(D(2026, 1, 1)), (2026, 1, 202601))   # quinta
        self.assertEqual(v2.semana_iso(D(2027, 1, 1)), (2026, 53, 202653))  # sexta → semana 53 de 2026
        self.assertEqual(v2.semana_iso(D(2027, 1, 4)), (2027, 1, 202701))
        self.assertEqual(v2.semana_iso(D(2026, 12, 28)), (2026, 53, 202653))
        self.assertEqual(v2.semana_iso(D(2026, 11, 23)), (2026, 48, 202648))
        self.assertEqual(v2.semana_iso(D(2026, 11, 29)), (2026, 48, 202648))  # domingo fecha a semana

    def test_bate_com_isocalendar(self):
        d = D(2025, 12, 1)
        while d <= D(2028, 1, 31):
            a, s, _ = v2.semana_iso(d)
            self.assertEqual((a, s), tuple(d.isocalendar())[:2], d)
            d += dt.timedelta(days=1)


class R32_MetasComVigencia(unittest.TestCase):
    """R32 (D-1) — metas da R005 numa tabela com vigência; desde 01/01/2026 (meta anterior a 30/03 não documentada)."""

    def test_tabela_semente_igual_r005(self):
        m = {x["ind"]: (x["qtd"], x["cadencia"], x["publico"]) for x in _metas_semente()}
        self.assertEqual(m["ATP"], (1, "Diária", "Coordenador"))
        self.assertEqual(m["AST"], (1, "Diária", "Coordenador"))
        self.assertEqual(m["RC"], (1, "Diária", "Coordenador"))
        self.assertEqual(m["CCFV"], (2, "Semanal", "Coordenador"))
        self.assertEqual(m["DDS"], (3, "Semanal", "Coordenador"))
        self.assertEqual(m["TM"], (1, "Semanal", "Coordenador"))
        self.assertEqual(m["INOVA"], (2, "Mensal", "Todos"))
        self.assertNotIn("NOTIF", m)
        self.assertNotIn("PARE", m)
        self.assertTrue(all(x["inicio"] == D(2026, 1, 1) and x["fim"] is None for x in _metas_semente()))

    def test_troca_de_vigencia_nao_reescreve_passado(self):
        m1 = {"ind": "CCFV", "qtd": 5, "cadencia": "Semanal", "publico": "Coordenador", "inicio": D(2026, 1, 1), "fim": D(2026, 3, 29)}
        m2 = {"ind": "CCFV", "qtd": 2, "cadencia": "Semanal", "publico": "Coordenador", "inicio": D(2026, 3, 30), "fim": None}
        cot = v2.cotas([_pessoa("c", "Coordenador")], [m1, m2], _cal(), set())
        s = lambda a, b: round(sum(c["cota"] for c in cot if a <= c["data"] <= b), 6)
        self.assertEqual(s(D(2026, 3, 23), D(2026, 3, 29)), 5)
        self.assertEqual(s(D(2026, 3, 30), D(2026, 4, 5)), 2)


class R33_PublicoPorFuncao(unittest.TestCase):
    """R33 (D-6) — público por função: 'Coordenador' ou 'Todos'; lista com ';' aceita; caixa/espaço ignorados."""

    def test_publico(self):
        self.assertTrue(v2.publico_inclui("Todos", "Analista"))
        self.assertTrue(v2.publico_inclui("Coordenador", " coordenador "))
        self.assertFalse(v2.publico_inclui("Coordenador", "Planejador"))
        self.assertTrue(v2.publico_inclui("Coordenador; Planejador", "Planejador"))
        self.assertFalse(v2.publico_inclui(None, "Coordenador"))


class R34_CotaDiariaEMetaDoPeriodo(unittest.TestCase):
    """R34 (D-1/D-4 + PREMISSA P1/P2) — cota por dia útil: Diária = Q; Semanal = Q ÷ dias úteis da semana ISO;
    Mensal = Q ÷ dias úteis do mês. Meta do período = Σ cotas dos dias úteis do período até a data de referência."""
    cal = _cal()
    metas = _metas_semente()

    def _meta(self, ind, a, b, ref=D(2026, 12, 31), pessoas=None, just=frozenset()):
        ps = pessoas or [_pessoa("c", "Coordenador")]
        cot = v2.cotas(ps, [m for m in self.metas if m["ind"] == ind], self.cal, set(just), _feriados_semente())
        return v2.meta(cot, lambda c: a <= c["data"] <= b, ref, descontada=True)

    def test_diaria_conta_so_dia_util(self):
        self.assertEqual(self._meta("ATP", D(2026, 11, 1), D(2026, 11, 30)), 19)   # nov/26: 19 dias úteis
        self.assertIsNone(self._meta("ATP", D(2026, 11, 14), D(2026, 11, 15)))      # fim de semana: sem meta

    def test_semanal_semana_com_feriado(self):
        self.assertEqual(self._meta("DDS", D(2026, 11, 16), D(2026, 11, 22)), 3)    # semana com 20/11: 4 dias úteis, ainda 3
        self.assertEqual(self._meta("DDS", D(2026, 11, 16), D(2026, 11, 16)), 0.75)

    def test_semana_partida_entre_meses(self):
        # semana 30/11–06/12/2026: 1 dia útil em nov e 4 em dez → CCFV 2/sem fica 0,4 em nov e 1,6 em dez
        self.assertEqual(self._meta("CCFV", D(2026, 11, 30), D(2026, 11, 30)), 0.4)
        self.assertEqual(self._meta("CCFV", D(2026, 12, 1), D(2026, 12, 6)), 1.6)
        self.assertEqual(self._meta("CCFV", D(2026, 11, 1), D(2026, 11, 30)), 8.4)

    def test_semana_na_virada_do_ano(self):
        # 2026-S01 = 29/12/2025–04/01/2026: dias úteis 29, 30, 31/12 e 02/01 (01/01 é feriado) → 02/01 vale 3/4 de DDS
        self.assertEqual(self._meta("DDS", D(2026, 1, 1), D(2026, 1, 4)), 0.75)
        cot = v2.cotas([_pessoa("c", "Coordenador")], [m for m in self.metas if m["ind"] == "DDS"],
                       v2.calendario(D(2026, 1, 1), D(2026, 12, 31), _feriados_semente()), set(), _feriados_semente())
        self.assertEqual(v2.meta(cot, lambda c: c["data"] >= D(2026, 12, 28), D(2027, 1, 31), True), 3)  # 2026-S53: 28–31/12 + 01/01/2027 feriado

    def test_mensal_e_corte_na_referencia(self):
        self.assertEqual(self._meta("INOVA", D(2026, 11, 1), D(2026, 11, 30)), 2)
        meio = self._meta("INOVA", D(2026, 11, 1), D(2026, 11, 30), ref=D(2026, 11, 13))  # 9 de 19 dias úteis
        self.assertEqual(meio, round(2 * 9 / 19, 4))
        self.assertIsNone(self._meta("ATP", D(2026, 11, 1), D(2026, 11, 30), ref=D(2026, 10, 31)))

    def test_vigencia_da_pessoa(self):
        p = [_pessoa("c", "Coordenador", entrada=D(2026, 11, 16))]
        self.assertEqual(self._meta("ATP", D(2026, 11, 1), D(2026, 11, 30), pessoas=p), 10)
        p = [_pessoa("c", "Coordenador", saida=D(2026, 11, 13))]
        self.assertEqual(self._meta("ATP", D(2026, 11, 1), D(2026, 11, 30), pessoas=p), 9)
        p = [_pessoa("c", "Coordenador", participa=False)]
        self.assertIsNone(self._meta("ATP", D(2026, 11, 1), D(2026, 11, 30), pessoas=p))


class R35_JustificativaDescontaMeta(unittest.TestCase):
    """R35 (D-5) — dia útil justificado (motivo com DescontaMeta = SIM) sai da meta; fim de semana/feriado sem efeito."""
    cal = _cal()
    de_para = {"ferias": "FERIAS", "sabado": "FIM_SEMANA"}

    def test_desconto(self):
        cel = [("c", D(2026, 11, 3), "Férias"), ("c", D(2026, 11, 14), "Sábado"), ("c", D(2026, 11, 20), "ferias")]
        just = v2.justificados(cel, self.de_para, {"FERIAS": True, "FIM_SEMANA": True}, self.cal)
        self.assertEqual(just, {("c", D(2026, 11, 3))})  # sábado e feriado de 20/11 não são dia útil
        cot = v2.cotas([_pessoa("c", "Coordenador")], [m for m in _metas_semente() if m["ind"] == "ATP"], self.cal, just)
        f = lambda c: c["data"].month == 11
        self.assertEqual(v2.meta(cot, f, D(2026, 12, 31), descontada=False), 19)
        self.assertEqual(v2.meta(cot, f, D(2026, 12, 31), descontada=True), 18)

    def test_motivo_que_nao_desconta_e_duplicata(self):
        cel = [("c", D(2026, 11, 3), "sábado"), ("c", D(2026, 11, 4), "Férias"), ("c", D(2026, 11, 4), "ferias")]
        just = v2.justificados(cel, self.de_para, {"FERIAS": True, "FIM_SEMANA": False}, self.cal)
        self.assertEqual(just, {("c", D(2026, 11, 4))})

    def test_tudo_justificado_vira_zero(self):
        semana = [D(2026, 11, 23) + dt.timedelta(days=i) for i in range(5)]
        just = {("c", d) for d in semana}
        cot = v2.cotas([_pessoa("c", "Coordenador")], [m for m in _metas_semente() if m["ind"] == "DDS"], self.cal, just)
        f = lambda c: D(2026, 11, 23) <= c["data"] <= D(2026, 11, 29)
        self.assertEqual(v2.meta(cot, f, D(2026, 12, 31), descontada=True), 0)
        self.assertEqual(v2.meta(cot, f, D(2026, 12, 31), descontada=False), 3)


class R36_MotivoTextoLivre(unittest.TestCase):
    """R36 (D-5) — texto livre → categoria: aparar, NBSP, minúsculas, sem acento, espaços e ponto final; texto novo = NAO_MAPEADO."""

    def test_dobra(self):
        self.assertEqual(v2.dobra("  Restrição médica - area\u00a0"), "restricao medica - area")
        self.assertEqual(v2.dobra("Sábado "), "sabado")
        self.assertEqual(v2.dobra("Férias."), "ferias")
        self.assertEqual(v2.dobra("ausência devido  a exame externo "), "ausencia devido a exame externo")
        self.assertEqual(v2.dobra(7.0), "7")
        self.assertIsNone(v2.dobra(" \u00a0"))

    def test_de_para_semente(self):
        _, dp, celulas, distintos = semente.motivos()
        m = {l[0]: l[1] for l in dp[1:]}
        self.assertEqual(v2.motivo("Atestado Médico", m), "SAUDE")
        self.assertEqual(v2.motivo("restrição medica", m), "SAUDE")
        self.assertEqual(v2.motivo("Férias de Celina", m), "APOIO")
        self.assertEqual(v2.motivo("Férias de Programada", m), "FERIAS")
        self.assertEqual(v2.motivo("Avaliação PAS Contratada-D", m), "PAS")
        self.assertEqual(v2.motivo("Texto que ninguém escreveu", m), "NAO_MAPEADO")
        self.assertIsNone(v2.motivo("   ", m))
        cods = {c for c, *_ in semente.MOTIVOS}
        self.assertTrue(set(m.values()) <= cods)
        self.assertLessEqual(len(cods), 13)
        self.assertEqual(celulas, 1306)


class R37_RealizadoPorFonte(unittest.TestCase):
    """R37 (D-2/D-3/D-6) — o que conta como 1 em cada indicador."""

    def test_inspecao(self):
        self.assertEqual(v2.indicadores_da_inspecao("SIM"), ["AST", "RC"])
        self.assertEqual(v2.indicadores_da_inspecao(" sim "), ["AST", "RC"])
        self.assertEqual(v2.indicadores_da_inspecao("NÃO"), ["AST"])
        self.assertEqual(v2.indicadores_da_inspecao(None), ["AST"])

    def test_ferramenta(self):
        self.assertEqual(v2.ferramenta("Notificação de Perigo"), "NOTIF")
        self.assertEqual(v2.ferramenta("NOTIFICACAO DE PERIGO "), "NOTIF")
        self.assertEqual(v2.ferramenta("Pare"), "PARE")
        self.assertEqual(v2.ferramenta("PARE"), "PARE")
        self.assertIsNone(v2.ferramenta("Ver e Agir"))
        self.assertIsNone(v2.ferramenta(None))

    def test_atp_pelo_aprovador(self):
        apelidos = {"sergio a.b. valadares": "sergio@x", "valadares, sergio a.b.": "sergio@x", "murilo c. f. fontes": "edi@x"}
        self.assertEqual(v2.pessoa_atp("Sérgio A.B. Valadares ", apelidos), "sergio@x")
        self.assertEqual(v2.pessoa_atp("Murilo C. F. Fontes", apelidos), "edi@x")  # o modelo antigo apagava este nome
        self.assertIsNone(v2.pessoa_atp("Rui Marçal", apelidos))


class R38_Status(unittest.TestCase):
    """R38 (D-5) — OK > Justificado > Pendente, por pessoa × indicador; sem meta = vazio."""

    def test_precedencia(self):
        self.assertEqual(v2.status(2, 2, 2), "OK")              # real = meta
        self.assertEqual(v2.status(3, 3, 1), "OK")              # bateu mesmo com justificativa
        self.assertEqual(v2.status(0, 3, 1), "Justificado")
        self.assertEqual(v2.status(None, 3, 0), "Justificado")  # tudo justificado e nada feito
        self.assertEqual(v2.status(1, 3, 0), "OK")              # tudo justificado mas fez
        self.assertEqual(v2.status(1, 2, 2), "Pendente")
        self.assertEqual(v2.status(1.99, 2, 2), "Pendente")
        self.assertIsNone(v2.status(5, None, None))             # Notificação/PARE ou fora do público


class R39_Variacao(unittest.TestCase):
    """R39 (D-5/K3) — Variação = Realizado − Meta descontada (negativo = falta), igual em todas as cadências."""

    def test_sinal(self):
        self.assertEqual(v2.variacao(3, 5), -2)
        self.assertEqual(v2.variacao(None, 2), -2)
        self.assertEqual(v2.variacao(7, 5), 2)
        self.assertIsNone(v2.variacao(4, None))


class R40_AderenciaTetoPorPessoa(unittest.TestCase):
    """R40 (D-5) — Aderência de um indicador = Σ MIN(real, meta) ÷ Σ meta, teto por pessoa; sem índice consolidado."""

    def test_teto(self):
        self.assertEqual(v2.aderencia([(30, 20)]), 1)
        self.assertEqual(v2.aderencia([(24, 12), (0, 20)]), 12 / 32)   # sobra de um não cobre a falta do outro
        self.assertEqual(v2.aderencia([(5, None), (1, 2)]), 0.5)       # quem não tem meta não entra
        self.assertIsNone(v2.aderencia([(3, 0), (2, None)]))           # meta 0 → vazio


class R41_NotificacaoPARESemMeta(unittest.TestCase):
    """R41 (D-3) — Notificação e PARE: só contagem; não há linha de meta, logo não há status."""

    def test_sem_meta(self):
        cot = v2.cotas([_pessoa("c", "Coordenador")], _metas_semente(), _cal(), set())
        self.assertFalse({c["ind"] for c in cot} & {"NOTIF", "PARE", "TREIN", "FERIAS"})
        self.assertIsNone(v2.status(4, None, None))


class R42_PctTreinamento(unittest.TestCase):
    """R42 (D-7) — pessoas sem vencido ÷ participantes ativos na data da foto; foto = a mais recente ≤ fim do período."""

    def test_formula(self):
        ps = [_pessoa("a", "Coordenador"), _pessoa("b", "Planejador"), _pessoa("c", "Coordenador", participa=False),
              _pessoa("d", "Coordenador", saida=D(2026, 10, 31))]
        self.assertEqual(v2.pct_treinamento(ps, D(2026, 11, 3), {"b", "c"}), 0.5)    # c não participa; d saiu
        self.assertEqual(v2.pct_treinamento(ps, D(2026, 10, 1), set()), 1)
        self.assertIsNone(v2.pct_treinamento(ps, None, set()))
        self.assertIsNone(v2.pct_treinamento([], D(2026, 11, 3), set()))

    def test_ultima_foto(self):
        fotos = [D(2026, 7, 2), D(2026, 9, 30), D(2026, 11, 3)]
        self.assertEqual(v2.ultima_foto(fotos, D(2026, 10, 31)), D(2026, 9, 30))
        self.assertEqual(v2.ultima_foto(fotos, D(2026, 11, 3)), D(2026, 11, 3))
        self.assertIsNone(v2.ultima_foto(fotos, D(2026, 6, 30)))

    def test_data_pt(self):
        self.assertEqual(v2.data_pt("12/nov/26"), D(2026, 11, 12))
        self.assertEqual(v2.data_pt("01/Fev/2027"), D(2027, 2, 1))
        self.assertEqual(v2.data_pt(46023.0), D(2026, 1, 1))
        self.assertIsNone(v2.data_pt("12/xyz/26"))


class R43_ParticipaEVigencia(unittest.TestCase):
    """R43 (D-6) — registros e metas só de quem participa da rotina, dentro de [entrada, saída]; sem exclusão por nome."""

    def test_vigencia(self):
        p = {"x": _pessoa("x", "Coordenador", entrada=D(2026, 3, 1), saida=D(2026, 6, 30))}
        ini, fim = D(2026, 1, 1), D(2026, 12, 31)
        self.assertFalse(v2.registro_valido("x", D(2026, 2, 28), p, ini, fim))
        self.assertTrue(v2.registro_valido("x", D(2026, 3, 1), p, ini, fim))
        self.assertTrue(v2.registro_valido("x", D(2026, 6, 30), p, ini, fim))
        self.assertFalse(v2.registro_valido("x", D(2026, 7, 1), p, ini, fim))
        self.assertFalse(v2.registro_valido("y", D(2026, 5, 1), p, ini, fim))
        p["z"] = _pessoa("z", "Coordenador", participa=False)
        self.assertFalse(v2.registro_valido("z", D(2026, 5, 1), p, ini, fim))

    def test_eh_sim(self):
        for v in ("SIM", "sim", " S ", "TRUE", True, 1.0, "x"):
            self.assertTrue(v2.eh_sim(v), v)
        for v in ("NÃO", "nao", "N", "", None, 0.0, False):
            self.assertFalse(v2.eh_sim(v), v)


class R44_InovaStatus(unittest.TestCase):
    """R44 (D-6) — Inova: conta o remetente; exclui Cancelado e Rascunho sem diferenciar caixa (status elegível a confirmar)."""

    def test_status(self):
        self.assertFalse(v2.inova_conta("Cancelado"))
        self.assertFalse(v2.inova_conta(" cancelado "))
        self.assertFalse(v2.inova_conta("RASCUNHO"))
        self.assertTrue(v2.inova_conta("Pendente"))
        self.assertTrue(v2.inova_conta("Devolvido"))
        self.assertTrue(v2.inova_conta(None))


class R45_VinculoChave(unittest.TestCase):
    """R45 (D-6) — chave da pessoa = e-mail aparado em minúsculas; matrícula como texto sem '.0'."""

    def test_chave(self):
        self.assertEqual(v2.chave(" usuario@exemplo.com\u00a0"), "usuario@exemplo.com")
        self.assertIsNone(v2.chave("   "))
        self.assertEqual(v2.texto(9000001.0), "9000001")
        self.assertEqual(v2.texto(" F0001 "), "F0001")


class R46_FonteEPeriodo(unittest.TestCase):
    """R46 (D-7) — 1 arquivo (o mais recente) por fonte; trava de colunas; período = AnoInicio..AnoFim (0 = ano atual)."""

    def test_arquivo_mais_recente(self):
        arqs = [("safetyincidentselfreport (50).xls", D(2026, 12, 1)), ("safetyincidentselfreport (51).xls", D(2026, 12, 2)),
                ("~$safetyincidentselfreport (52).xls", D(2026, 12, 3)), ("outro.xlsx", D(2026, 12, 4))]
        self.assertEqual(v2.arquivo_mais_recente(arqs, "safetyincidentselfreport")[0], "safetyincidentselfreport (51).xls")
        self.assertIsNone(v2.arquivo_mais_recente(arqs, "inovempresax"))

    def test_trava(self):
        self.assertEqual(v2.faltando(["CreatedBy", "DateOccurred"], ["CreatedBy", "Entity"]), ["DateOccurred"])
        self.assertEqual(v2.faltando(["A"], ["A", "B"]), [])

    def test_periodo(self):
        self.assertEqual(v2.periodo_carga(2026, 0, D(2027, 1, 5)), (D(2026, 1, 1), D(2027, 12, 31)))
        self.assertEqual(v2.periodo_carga(2026, 2026, D(2027, 1, 5)), (D(2026, 1, 1), D(2026, 12, 31)))
        self.assertTrue(v2.no_periodo(D(2027, 1, 1), D(2026, 1, 1), D(2027, 12, 31)))
        self.assertFalse(v2.no_periodo(D(2025, 12, 31), D(2026, 1, 1), D(2027, 12, 31)))
        self.assertFalse(v2.no_periodo(None, D(2026, 1, 1), D(2027, 12, 31)))


# =============================================================== execução + resumo R## × resultado
if __name__ == "__main__":
    import re
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    por_regra = {}

    def marca(t, st):
        m = re.match(r"(R\d+)_", type(t).__name__)
        if not m:
            return
        rid = m.group(1)
        atual = por_regra.get(rid, "passou")
        ordem = {"passou": 0, "divergente": 1, "falhou": 2}
        if ordem[st] > ordem[atual]:
            atual = st
        por_regra[rid] = atual

    def ids(s):
        for t in s:
            if isinstance(t, unittest.TestSuite):
                yield from ids(t)
            else:
                yield t

    for t in list(ids(suite)):  # antes de rodar: o runner esvazia a suíte
        marca(t, "passou")
    res = unittest.TextTestRunner(verbosity=2).run(suite)
    for t, _ in res.skipped:
        marca(t, "divergente")
    for t, _ in res.failures + res.errors:
        marca(t, "falhou")
    print("\nRESUMO R## x resultado")
    for rid in sorted(por_regra, key=lambda r: int(r[1:])):
        print(f"{rid}: {por_regra[rid]}")
    sys.exit(0 if res.wasSuccessful() else 1)
