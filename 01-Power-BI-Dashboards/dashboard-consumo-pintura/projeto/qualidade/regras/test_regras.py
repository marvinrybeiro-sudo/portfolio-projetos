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
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))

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


class R07_EscopoVazios(unittest.TestCase):
    """R07 — com `escopo_vazios`, vazios só contam nos cabeçalhos; duplicidade por N° OS+FECHAMENTO só nos cabeçalhos."""

    CAB = ["N° OS", "FECHAMENTO", "STATUS FINANCEIRO", "ÁREA"]
    LINHAS = [CAB,
              ["1", "jan", "Fechado", "A1"],   # cabeçalho ok
              ["1", "fev", "Fechado", ""],     # cabeçalho com ÁREA vazia (achado real)
              ["1", "jan", "", ""],            # item da OS 1 (não é duplicata)
              ["2", "jan", "Fechado", "A2"],
              ["2", "jan", "Fechado", "A2"]]   # cabeçalho duplicado (achado real)

    def _rodar(self, escopo):
        import perfil
        cfg = {"abas": {"S": {"chave": "N° OS", "obrigatorias": ["STATUS FINANCEIRO", "ÁREA"]}}, "colunas": {}}
        if escopo:
            cfg["abas"]["S"]["escopo_vazios"] = escopo
        return perfil.perfilar({"S": n.tabela(self.LINHAS)}, cfg)

    ESC = {"coluna_cabecalho": "STATUS FINANCEIRO", "colunas": ["STATUS FINANCEIRO", "ÁREA"],
           "chave_duplicidade": ["N° OS", "FECHAMENTO"]}

    def test_padrao_sem_campo_conta_tudo(self):
        t = " ".join(a[2] for a in self._rodar(None))
        self.assertIn("2 linha(s) com 'ÁREA' vazio", t)
        self.assertIn("1 linha(s) com 'STATUS FINANCEIRO' vazio", t)

    def test_escopo_so_cabecalho(self):
        ach = self._rodar(self.ESC)
        t = [a for a in ach if "'ÁREA'" in a[2]]
        t.sort(key=lambda a: a[0] == "INFO")
        self.assertEqual([a[0] for a in t], ["ATENÇÃO", "INFO"])
        self.assertIn("1 linha(s) com 'ÁREA' vazio (linhas 3)", t[0][2])
        self.assertIn("esperado: linha de item", t[1][2])
        self.assertFalse([a for a in ach if "'STATUS FINANCEIRO' vazio" in a[2] and a[0] != "INFO"])

    def test_duplicidade_so_em_cabecalhos(self):
        dup = [a for a in self._rodar(self.ESC) if "duplicada" in a[2]]
        self.assertEqual(len(dup), 1)
        self.assertIn("1 chave(s) duplicada(s) por N° OS+FECHAMENTO", dup[0][2])
        self.assertIn("2|jan", dup[0][2])


if __name__ == "__main__":
    unittest.main(verbosity=2)
