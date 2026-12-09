"""Testes das regras do Controle de Andaimes (stdlib). Rodar:  python -I qualidade/regras/test_regras_andaimes.py
Regras em qualidade/scripts/regras_andaimes.py; decisões em discovery/decisoes-colunas.md (03/12/2026).
Teste que falha não se ajusta para passar: investigue (regra mudou -> catálogo, teste, réplica e M/DAX no mesmo passo)."""
import datetime as dt
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import regras_andaimes as r  # noqa: E402


class A01_GrupoDeCobranca(unittest.TestCase):
    def test_spot_vence_tudo(self):
        self.assertEqual(r.grupo_cobranca("MONTAGEM", "SPOT"), "SPOT")

    def test_hh_pelo_tipo_ou_classificacao(self):
        self.assertEqual(r.grupo_cobranca("HH EMERGÊNCIA", "HORA NORMAL"), "HH")
        self.assertEqual(r.grupo_cobranca(None, "HH NORMAL AUT"), "HH")
        self.assertEqual(r.grupo_cobranca("HH", "HH NORMAL AUT"), "HH")

    def test_ajuste_e_desmontagem_pelo_tipo(self):
        self.assertEqual(r.grupo_cobranca("AJUSTE", "HORA EXTRA"), "AJUSTE")
        self.assertEqual(r.grupo_cobranca("DESMONTAGEM", "HR NORMAL"), "DESMONTAGEM")

    def test_permanencia_pela_classificacao(self):
        self.assertEqual(r.grupo_cobranca("RECOBRANÇA", "RECOBRANÇA"), "RECOBRANÇA")
        self.assertEqual(r.grupo_cobranca("MONTAGEM", "RECOBRANÇA"), "RECOBRANÇA")   # preço cobrado manda
        self.assertEqual(r.grupo_cobranca("ANDAIME FIXO", "FIXO"), "FIXO")
        self.assertEqual(r.grupo_cobranca("MONTAGEM", "FIXO"), "FIXO")

    def test_montagem_por_turno_e_normalizacao(self):
        self.assertEqual(r.grupo_cobranca("MONTAGEM ", "HR NORMAL"), "HORA NORMAL")
        self.assertEqual(r.grupo_cobranca("MONTAGEM", "hr extra"), "HORA EXTRA")
        self.assertEqual(r.grupo_cobranca("MONTAGEM", "NOTURNO EX"), "NOTURNO")
        self.assertEqual(r.grupo_cobranca("MONTAGEM", "NOTURNO"), "NOTURNO")

    def test_desconhecido_vira_outro(self):
        self.assertEqual(r.grupo_cobranca("MONTAGEM", None), "OUTRO")


class A02_IdadeEmMeses(unittest.TestCase):
    """Meses completos de DATA INICIO até o dia 20 do mês de FECHAMENTO (fim do ciclo 21–20)."""
    F = dt.date(2026, 11, 1)  # fim do ciclo = 20/11/2026

    def test_sem_data(self):
        self.assertIsNone(r.idade_meses(None, self.F))
        self.assertEqual(r.faixa(None), "Sem data")

    def test_fronteira_dia_20(self):
        self.assertEqual(r.idade_meses(dt.date(2026, 10, 20), self.F), 1)
        self.assertEqual(r.idade_meses(dt.date(2026, 10, 21), self.F), 0)   # 21/10 a 20/11 = 30 dias, ainda não 1 mês completo

    def test_inicio_depois_do_ciclo_vira_zero(self):
        self.assertEqual(r.idade_meses(dt.date(2026, 11, 25), self.F), 0)

    def test_faixas(self):
        self.assertEqual(r.faixa(0), "< 1 mês")
        self.assertEqual(r.faixa(2), "1 a 2 meses")
        self.assertEqual(r.faixa(3), "3 a 5 meses")
        self.assertEqual(r.faixa(11), "6 a 11 meses")
        self.assertEqual(r.faixa(12), "12 a 23 meses")
        self.assertEqual(r.faixa(24), "24 meses ou mais")


class A03_NormalizacaoDeNomes(unittest.TestCase):
    def test_trim_nbsp_maiuscula_acento(self):
        self.assertEqual(r.chave_nome(" José\xa0 Sales "), "JOSE SALES")
        self.assertEqual(r.chave_nome("GERALDO AMORIM "), r.chave_nome("geraldo amorim"))
        self.assertEqual(r.chave_nome(None), "")


class A04_DiretoriaFallback(unittest.TestCase):
    CC = {"PORTO": "PORTO", "ALMOXARIFADO": "PAE"}

    def test_area_que_e_cc(self):
        self.assertEqual(r.diretoria_area("ALMOXARIFADO", self.CC), "PAE")

    def test_porto_no_nome(self):
        self.assertEqual(r.diretoria_area("ASSET INTEGRITY PORTO", self.CC), "PORTO")

    def test_resto_refinaria(self):
        self.assertEqual(r.diretoria_area("CLARIFICAÇÃO", self.CC), "REFINARIA")


class A05_NumerosEDatas(unittest.TestCase):
    def test_numero_texto_ptbr(self):
        self.assertAlmostEqual(r.num("R$ 1.234,56"), 1234.56)
        self.assertAlmostEqual(r.num("10,5"), 10.5)
        self.assertEqual(r.num(None), 0.0)

    def test_datas(self):
        self.assertEqual(r.data(46266.125), dt.date(2026, 9, 1))      # serial com hora 03:00
        self.assertEqual(r.data("05/03/2023"), dt.date(2023, 3, 5))   # texto dd/mm/aaaa
        self.assertIsNone(r.data("N/A"))


class A06_AreaEDiretoria(unittest.TestCase):
    """Decisão 05/12/2026: a Área é o texto da fonte; só bordas invisíveis saem."""

    def test_area_mantem_texto_da_fonte(self):
        self.assertEqual(r.borda("CC: 0101 - MANUTENÇÃO"), "CC: 0101 - MANUTENÇÃO")
        self.assertEqual(r.borda("ELETRODOS MPR/ MANUTENÇÃO"), "ELETRODOS MPR/ MANUTENÇÃO")
        self.assertEqual(r.borda("ELETRODOS CHUMBAMENTOS DE ANODOS"), "ELETRODOS CHUMBAMENTOS DE ANODOS")
        self.assertEqual(r.borda("porto"), "porto")              # não muda maiúsculas

    def test_so_bordas_invisiveis(self):
        self.assertEqual(r.borda("TIME DE CORREIAS "), "TIME DE CORREIAS")
        self.assertEqual(r.borda("\xa0ABC\u200b "), "ABC")
        self.assertEqual(r.borda("A  B"), "A  B")                 # espaço interno fica
        self.assertEqual(r.borda(None), "")

    def test_parecidas_so_informacao(self):
        self.assertEqual(r.chave_parecida("ELETRODOS MPR/ MANUTENÇÃO"), r.chave_parecida("ELETRODOS MPR/MANUTENÇÃO"))
        self.assertEqual(r.chave_parecida("ELETRODOS CHUMBAMENTOS DE ANODOS"), r.chave_parecida("ELETRODOS CHUMBAMENTO DE ANODOS"))

    def test_diretoria_exibida(self):
        for d in ("REFINARIA", "PORTO", "REDUÇÃO", "PAE"):
            self.assertEqual(r.diretoria_exibida(d), d)           # sem "OUTRAS" (decisão 05/12/2026)
        self.assertEqual(r.DIRETORIAS, ("REFINARIA", "PORTO", "REDUÇÃO", "PAE"))

    def test_almoxarifado_e_oficina_central_sao_refinaria(self):
        self.assertEqual(r.diretoria_da_area("Planilha2", "ALMOXARIFADO", "PAE"), "REFINARIA")
        self.assertEqual(r.diretoria_da_area("Planilha2", "OFICINA CENTRAL ", "PAE"), "REFINARIA")
        self.assertEqual(r.diretoria_da_area("Refinaria (ÁREA crua)", "Oficina Central", "PAE"), "REFINARIA")
        self.assertEqual(r.diretoria_da_area("Redução", "OFICINA CENTRAL", "REDUÇÃO"), "REDUÇÃO")   # Redução continua
        self.assertEqual(r.diretoria_da_area("Histórico", "PARQUE AMBIENTAL", "PAE"), "PAE")


if __name__ == "__main__":
    unittest.main(verbosity=1)
