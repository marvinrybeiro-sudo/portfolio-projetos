"""Suíte de regras de negócio (stdlib). Rodar:  python -I qualidade/regras/test_regras.py

Cada regra do catálogo (regras.md) tem testes sintéticos com bordas. Quando a regra mudar no projeto,
mude aqui e em qualidade/scripts/nucleo.py no mesmo passo. Teste que falha não se ajusta para passar: investigue.
Os testes abaixo cobrem as regras genéricas de um projeto de controle com prazos; acrescente as do seu domínio.
"""
import datetime as dt
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import nucleo as n  # noqa: E402

REF = dt.date(2026, 10, 14)  # quarta-feira


class R01_SituacaoDoPrazo(unittest.TestCase):
    """R01 — vencida (< ref), até N dias (ref..ref+N), em dia (> ref+N), sem data."""

    def test_sem_data(self):
        self.assertEqual(n.classificar_prazo(None, REF), "sem_data")

    def test_vencida_ontem(self):
        self.assertEqual(n.classificar_prazo(REF - dt.timedelta(days=1), REF), "vencida")

    def test_hoje_nao_e_vencida(self):
        self.assertEqual(n.classificar_prazo(REF, REF), "ate_n")

    def test_borda_dia_30_ainda_atencao(self):
        self.assertEqual(n.classificar_prazo(REF + dt.timedelta(days=30), REF, 30), "ate_n")

    def test_dia_31_em_dia(self):
        self.assertEqual(n.classificar_prazo(REF + dt.timedelta(days=31), REF, 30), "em_dia")


class R02_EstaSemana(unittest.TestCase):
    """R02 — 'esta semana' = de hoje até o domingo da semana ISO; é subconjunto de 'até N dias'."""

    def test_domingo_da_semana(self):
        self.assertEqual(n.domingo_da_semana(REF), dt.date(2026, 10, 18))

    def test_borda_domingo_inclui(self):
        self.assertTrue(n.esta_semana(dt.date(2026, 10, 18), REF))

    def test_segunda_seguinte_fora(self):
        self.assertFalse(n.esta_semana(dt.date(2026, 10, 19), REF))

    def test_ontem_fora(self):
        self.assertFalse(n.esta_semana(dt.date(2026, 10, 13), REF))

    def test_subconjunto_de_ate_n(self):
        for k in range(0, 7):
            d = REF + dt.timedelta(days=k)
            if n.esta_semana(d, REF):
                self.assertEqual(n.classificar_prazo(d, REF, 30), "ate_n")

    def test_domingo_como_referencia(self):
        dom = dt.date(2026, 10, 18)
        self.assertEqual(n.domingo_da_semana(dom), dom)


class R03_FlagDeExclusao(unittest.TestCase):
    """R03 — 0/'0'/'0,0'/'Não'/'N'/'FALSE'/False = fora; vazio, espaço, NBSP, 1, 'Sim' = dentro."""

    def test_fora(self):
        for v in (0, 0.0, "0", "0,0", "Não", "nao", "N", "FALSE", False, " 0 ", " 0"):
            self.assertFalse(n.eh_incluido(v), repr(v))

    def test_dentro(self):
        for v in (None, "", " ", " ", 1, 1.0, "1", "Sim", True):
            self.assertTrue(n.eh_incluido(v), repr(v))


class R04_ChaveELimpeza(unittest.TestCase):
    """R04 — a chave é aparada (espaço e NBSP nas bordas); 12.0 do Excel vira '12'."""

    def test_apara(self):
        self.assertEqual(n.limpar("  AB-01 "), "AB-01")

    def test_numero_inteiro(self):
        self.assertEqual(n.limpar(12.0), "12")

    def test_none(self):
        self.assertEqual(n.limpar(None), "")


class R05_Datas(unittest.TestCase):
    """R05 — número de série do Excel e textos dd/mm/aaaa e aaaa-mm-dd viram data; lixo vira None."""

    def test_serial(self):
        self.assertEqual(n.parse_data(46309.0), dt.date(2026, 10, 14))

    def test_texto_br(self):
        self.assertEqual(n.parse_data("14/10/2026"), dt.date(2026, 10, 14))

    def test_texto_iso(self):
        self.assertEqual(n.parse_data("2026-10-14"), dt.date(2026, 10, 14))

    def test_lixo(self):
        self.assertIsNone(n.parse_data("em manutenção"))
        self.assertIsNone(n.parse_data(""))


class R06_Sinonimos(unittest.TestCase):
    """R06 — cabeçalho com sinônimos ('ÁREA|AREA'), sem diferenciar caixa nem espaços nas bordas."""

    def test_sinonimo(self):
        self.assertEqual(n.indice_coluna(["Codigo", " area "], "ÁREA|AREA"), 1)

    def test_ausente(self):
        self.assertIsNone(n.indice_coluna(["Codigo"], "Area"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
