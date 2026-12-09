"""Regras do domínio Central Contratada-A (planilha de coleta × modelo PBIP). Rodar:
    python -I qualidade/regras/test_regras_coleta.py

Cada teste corresponde a uma regra R07–R15 de regras.md, implementada no M/DAX de pbi/CentralContratada-A.pbip
e replicada em qualidade/scripts/reconcilia_coleta.py. Regra mudou: catálogo, teste, réplica e modelo no mesmo passo.
O último teste é de regressão: a réplica sobre a planilha de coleta tem que bater com a referência vigente.
"""
import datetime as dt
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import reconcilia_coleta as r  # noqa: E402


class R07_Periodo(unittest.TestCase):
    """R07 — Fechamento vira AAAA-MM; texto, data ou número de série; inválido = vazio."""

    def test_texto(self):
        self.assertEqual(r.periodo("2026-11"), "2026-11")
        self.assertEqual(r.periodo(" 2026/3 "), "2026-03")
        self.assertEqual(r.periodo("11/2026"), "2026-11")

    def test_data_convertida_pelo_excel(self):
        serie = (dt.datetime(2026, 11, 1) - r.EPOCA).days
        self.assertEqual(r.periodo(float(serie)), "2026-11")
        self.assertEqual(r.periodo("15/11/2026"), "2026-11")

    def test_invalido(self):
        for v in (None, "", "nov", "2026-13", "2026-11-15", True):
            self.assertIsNone(r.periodo(v), v)


class R08_UltimaLinha(unittest.TestCase):
    """R08 — Hist_X depois X; por Fechamento + chave vale a última; linha sem chave descartada."""

    def tabelas(self):
        cols = ["Fechamento", "ID_Contrato", "Valor medido (R$)", "Origem"]
        return {
            "Hist_Medicao": {"colunas": cols, "linhas": [
                {"Fechamento": "2026-09", "ID_Contrato": "tv-mon ", "Valor medido (R$)": 10.0},
                {"Fechamento": "2026-10", "ID_Contrato": "TV-MON", "Valor medido (R$)": 20.0}]},
            "Medicao": {"colunas": cols, "linhas": [
                {"Fechamento": "2026-09", "ID_Contrato": "TV-MON", "Valor medido (R$)": 11.0},  # correção
                {"Fechamento": "2026-11", "ID_Contrato": None, "Valor medido (R$)": 99.0}]},  # sem chave
        }

    def test_correcao_vale(self):
        out = r.lancamentos(self.tabelas(), "Medicao", ["Fechamento", "ID_Contrato"])
        self.assertEqual([(x["_per"], x["Valor medido (R$)"]) for x in out], [("2026-10", 20.0), ("2026-09", 11.0)])

    def test_trava_de_cabecalho(self):
        t = self.tabelas()
        t["Medicao"]["colunas"] = ["Fechamento", "ID_Contrato", "Valor medido", "Origem"]
        with self.assertRaises(SystemExit):
            r.lancamentos(t, "Medicao", ["Fechamento", "ID_Contrato"])


class R09_Custos(unittest.TestCase):
    """R09 — adicional = MAX(0, real − previsto); previsto só conta com custo real (P3)."""

    def test_acima(self):
        self.assertEqual(r.custos(150.0, 100.0), (100.0, 50.0))

    def test_abaixo_nao_negativo(self):
        self.assertEqual(r.custos(80.0, 100.0), (100.0, 0.0))

    def test_sem_real(self):
        self.assertEqual(r.custos(None, 100.0), (None, None))

    def test_sem_previsto(self):
        self.assertEqual(r.custos(100.0, None), (None, None))


class R10_SituacaoPrazo(unittest.TestCase):
    """R10 — > 0 atrasado (mesmo horas); = 0 no prazo; < 0 adiantado; sem término = em aberto (P2)."""

    def test_fronteiras(self):
        self.assertEqual(r.situacao(0.0007), "Atrasado")   # 1 minuto
        self.assertEqual(r.situacao(0.0), "No prazo")
        self.assertEqual(r.situacao(-2.5), "Adiantado")

    def test_sem_datas(self):
        self.assertEqual(r.situacao(None, tem_termino_real=False), "Em aberto")
        self.assertEqual(r.situacao(None, tem_previsto=False), "Sem previsto")


class R11_Chave(unittest.TestCase):
    """R11 — chave aparada, NBSP trocado, caracteres de controle fora, maiúsculas."""

    def test_limpeza(self):
        self.assertEqual(r.chave("  tv-mon\t"), "TV-MON")
        self.assertEqual(r.chave("Z37-RE-021 ao 25"), "Z37-RE-021 AO 25")
        self.assertIsNone(r.chave("  "))
        self.assertEqual(r.chave(123.0), "123")


class R12_Numero(unittest.TestCase):
    """R12 — número em texto: com vírgula = pt-BR; sem vírgula = ponto decimal; inválido = vazio."""

    def test_formatos(self):
        self.assertEqual(r.num("530,86"), 1234.56)
        self.assertEqual(r.num("1.5"), 1.5)
        self.assertEqual(r.num(7), 7.0)
        self.assertIsNone(r.num("abc"))
        self.assertIsNone(r.num(True))


class R14_Fechamento2120(unittest.TestCase):
    """R14 — fechamento de 21 a 20; rótulo = mês do dia 20."""

    def test_bordas(self):
        self.assertEqual(r.periodo_do_dia(dt.date(2026, 11, 20)), "2026-11")
        self.assertEqual(r.periodo_do_dia(dt.date(2026, 10, 21)), "2026-11")
        self.assertEqual(r.periodo_do_dia(dt.date(2026, 11, 29)), "2026-12")
        self.assertEqual(r.periodo_do_dia(dt.date(2026, 12, 21)), "2027-01")


class R15_FrentesFora(unittest.TestCase):
    """R15 — frentes fora do painel (v2, 30/11/2026: SOI): contrato e tag da frente saem; lançamentos do contrato saem;
    ID sem cadastro NÃO sai (continua visível como problema de dados)."""

    def test_contratos_fora(self):
        cad = [{"ID_Contrato": "tv-mon", "Frente": "Tanques e Vasos"}, {"ID_Contrato": " SOI-MON", "Frente": "soi "}]
        self.assertEqual(r.contratos_fora(cad, ("SOI",)), {"SOI-MON"})
        self.assertEqual(r.contratos_fora(cad, ()), set())

    def test_lancamento_descartado(self):
        cols = ["Fechamento", "ID_Contrato", "Valor medido (R$)", "Origem"]
        t = {"Hist_Medicao": {"colunas": cols, "linhas": [
                {"Fechamento": "2026-09", "ID_Contrato": "soi-mon", "Valor medido (R$)": 5.0},
                {"Fechamento": "2026-09", "ID_Contrato": "XX-SEM", "Valor medido (R$)": 7.0}]},
             "Medicao": {"colunas": cols, "linhas": [
                {"Fechamento": "2026-09", "ID_Contrato": "TV-MON", "Valor medido (R$)": 1.0}]}}
        out = r.lancamentos(t, "Medicao", ["Fechamento", "ID_Contrato"], {"SOI-MON"})
        self.assertEqual(sorted(r.chave(x["ID_Contrato"]) for x in out), ["TV-MON", "XX-SEM"])


class Regressao_ReferenciaVigente(unittest.TestCase):
    """R13 + R15 + regressão — a réplica sobre a planilha de coleta bate com qualidade/referencia-validacao.md (30/11/2026, v2 sem SOI)."""

    @classmethod
    def setUpClass(cls):
        if not r.PADRAO.exists():
            raise unittest.SkipTest("planilha de coleta ausente")
        cls.d = r.carregar(r.PADRAO)

    def test_saldo_total(self):
        oc = sum(r.num(c["Valor_OC_R$"]) for c in self.d["contratos"])
        med = sum(m["valor"] for m in self.d["med"] if m["valor"] is not None)
        self.assertAlmostEqual(oc, 255575021.97, places=2)
        self.assertAlmostEqual(oc - med, 201745748.67, places=2)
        self.assertEqual(len(self.d["contratos"]), 6)
        self.assertNotIn("SOI-MON", {m["contrato"] for m in self.d["med"]})

    def test_custos_tv(self):
        e = self.d["exe"]
        self.assertAlmostEqual(r.soma(x["custo_prev"] for x in e), 12103528.25, places=2)
        self.assertAlmostEqual(r.soma(x["custo_real"] for x in e), 15129484.24, places=2)
        self.assertAlmostEqual(r.soma(x["custo_adic"] for x in e), 3526426.09, places=2)

    def test_prazo_tv(self):
        sit = [x["situacao"] for x in self.d["exe"]]
        self.assertEqual((sit.count("Atrasado"), sit.count("No prazo"), sit.count("Adiantado")), (28, 8, 6))

    def test_por_tag(self):
        t = {x["tag"]: x for x in r.por_tag(self.d)}
        self.assertEqual(len(t), 34)
        self.assertAlmostEqual(t["Z31-EP-012"]["adic"], 2199497.12, places=2)
        self.assertEqual((t["Z07-PI-001"]["serv"], t["Z07-PI-001"]["prazo"]), (8, 8))
        self.assertEqual(t["Z37-VA-022"]["ult_fech"], "out/2026")
        self.assertAlmostEqual(sum(x["adic"] or 0 for x in t.values()), 3526426.09, places=2)


if __name__ == "__main__":
    unittest.main(verbosity=1)
