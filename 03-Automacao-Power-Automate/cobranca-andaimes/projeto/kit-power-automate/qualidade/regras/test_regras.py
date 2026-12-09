"""Suíte de regras de negócio (stdlib). Rodar:  python -I qualidade/regras/test_regras.py

Implemente aqui, em Python, a mesma regra do fluxo, e teste as bordas. Serve para: fixar o entendimento com o dono do
processo e calcular o esperado na reconciliação. Regra mudou? Catálogo e teste mudam juntos. Teste que falha não se
ajusta para passar: investigue. R01 e R02 são EXEMPLOS: troque pelas regras do projeto.
"""
import datetime as dt
import unittest


def entra_no_aviso(inicio, referencia, dias=20):
    """R01 (exemplo): entra se passaram `dias` ou mais desde o início. Sem data = não decide; devolve None."""
    if inicio is None:
        return None
    return (referencia - inicio).days >= dias


def normalizar_chave(valor):
    """R02 (exemplo): sem espaços nas bordas, inclusive NBSP, e em maiúsculas."""
    if valor is None:
        return ""
    return str(valor).replace(" ", " ").strip().upper()


REF = dt.date(2030, 3, 10)


class R01_EntraNoAviso(unittest.TestCase):
    def test_vespera_nao_entra(self):
        self.assertFalse(entra_no_aviso(REF - dt.timedelta(days=19), REF))

    def test_dia_exato_entra(self):
        self.assertTrue(entra_no_aviso(REF - dt.timedelta(days=20), REF))

    def test_dia_seguinte_entra(self):
        self.assertTrue(entra_no_aviso(REF - dt.timedelta(days=21), REF))

    def test_data_futura_nao_entra(self):
        self.assertFalse(entra_no_aviso(REF + dt.timedelta(days=1), REF))

    def test_sem_data_nao_decide(self):
        self.assertIsNone(entra_no_aviso(None, REF))


class R02_NormalizarChave(unittest.TestCase):
    def test_espacos_e_nbsp(self):
        self.assertEqual(normalizar_chave(" Área A "), "ÁREA A")

    def test_vazio(self):
        self.assertEqual(normalizar_chave(None), "")

    def test_apostrofo_preservado(self):
        self.assertEqual(normalizar_chave("d'água"), "D'ÁGUA")


if __name__ == "__main__":
    unittest.main()
