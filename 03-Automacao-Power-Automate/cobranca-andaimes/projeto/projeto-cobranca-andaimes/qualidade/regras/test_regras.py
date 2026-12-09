"""Suíte de regras de negócio (stdlib). Rodar:  python -I qualidade/regras/test_regras.py

Implementa em Python a mesma regra que o fluxo v2 deve aplicar, e testa as bordas. Serve para: fixar o entendimento com
o dono do processo e calcular o esperado na reconciliação. Regra mudou? Catálogo (regras.md) e teste mudam juntos.
Teste que falha não se ajusta para passar: investigue.
"""
import datetime as dt
import re
import unittest


def normalizar(valor):
    """R02: NBSP e tab viram espaço, espaços repetidos viram um, sem espaços nas bordas, em maiúsculas. Vazio = "".
    Igual ao fluxo: quebra de linha NÃO é tratada (o valor fica diferente e cai em 'desconhecido', visível no resumo)."""
    if valor is None:
        return ""
    texto = str(valor).replace("\u00a0", " ").replace("\t", " ")
    return re.sub(r" {2,}", " ", texto).strip(" ").upper()


def status_coordenacao(valor):
    """R01: 'enviar', 'nao enviar', 'sem analise' ou 'desconhecido'. Só 'enviar' é enviado."""
    v = normalizar(valor)
    if not v:
        return "sem analise"
    if v == "ENVIAR":
        return "enviar"
    if v == "NAO ENVIAR":
        return "nao enviar"
    return "desconhecido"


CLASSIF_OFICIAL_ENTRA = {"HR NORMAL", "HR EXTRA", "PER.NOTURNO EX", "RECOBRANÇA"}
# Grafias fora da lista suspensa -> opção oficial. A do noturno é inferência da regra "noturno" do dono.
CLASSIF_EQUIVALENTE = {"HORA NORMAL": "HR NORMAL", "HORA EXTRA": "HR EXTRA",
                       "NOTURNO": "PER.NOTURNO EX", "NOTURNO EX": "PER.NOTURNO EX"}
CLASSIF_FORA = {"FIXO", "HH"}


def classificacao_oficial(valor):
    """Opção oficial equivalente (normalizada), ou o próprio valor normalizado se não houver equivalência."""
    v = normalizar(valor)
    return CLASSIF_EQUIVALENTE.get(v, v)


def classificacao(valor):
    """R03: 'entra', 'fora' ou 'desconhecido' (não envia; aparece no resumo)."""
    v = classificacao_oficial(valor)
    if not v or v in CLASSIF_FORA:
        return "fora"
    if v in CLASSIF_OFICIAL_ENTRA:
        return "entra"
    return "desconhecido"


RE_EMAIL = re.compile(r"[^@\s;,]+@[^@\s;,]+\.[^@\s;,]+")


def emails_do_envio(valor):
    """R04: lista de e-mails válidos (minúsculos, sem repetição, na ordem) ou None se a célula não serve para envio."""
    if valor is None:
        return None
    partes = [p.strip().lower() for p in str(valor).replace("\u00a0", " ").split(";") if p.strip()]
    if not partes or not all(RE_EMAIL.fullmatch(p) for p in partes):
        return None
    return list(dict.fromkeys(partes))


EPOCA_EXCEL = dt.date(1899, 12, 30)


def fechamento_alvo(data_execucao):
    """R05: dia 1 do mês anterior ao da execução (data no fuso de Brasília). Janeiro -> dezembro do ano anterior."""
    primeiro = data_execucao.replace(day=1)
    return (primeiro - dt.timedelta(days=1)).replace(day=1)


RE_SERIE = re.compile(r"\d+(\.\d+)?")
RE_ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})(T\d{2}:\d{2}(:\d{2}(\.\d+)?)?Z?)?")


def data_do_fechamento(valor):
    """R05: FECHAMENTO como número de série do Excel (número ou texto, com ou sem fração) ou texto ISO 8601
    (com ou sem hora, fração de segundo e Z), como o conector do Excel devolve. Texto dd/mm/aaaa e outros = None
    (a coluna deve ser data real; a linha vai para o resumo)."""
    if isinstance(valor, bool) or valor is None:
        return None
    if isinstance(valor, (int, float)):
        numero = float(valor)
    else:
        texto = str(valor).strip()
        if RE_SERIE.fullmatch(texto):
            numero = float(texto)
        else:
            m = RE_ISO.fullmatch(texto)
            if not m:
                return None
            try:
                return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            except ValueError:
                return None
    return EPOCA_EXCEL + dt.timedelta(days=int(numero)) if 1 <= numero < 80000 else None


def entra_no_fechamento(valor, data_execucao):
    """R05: compara ano e mês do FECHAMENTO com o mês anterior ao da execução."""
    d = data_do_fechamento(valor)
    alvo = fechamento_alvo(data_execucao)
    return d is not None and (d.year, d.month) == (alvo.year, alvo.month)


def separar_por_fechamento(valores, data_execucao):
    """R05: índices das linhas do mês anterior e índices das sobras (outro fechamento, vazio ou inválido)."""
    do_mes, sobras = [], []
    for i, v in enumerate(valores):
        (do_mes if entra_no_fechamento(v, data_execucao) else sobras).append(i)
    return do_mes, sobras


def decisao_do_fechamento(valores, data_execucao):
    """R05 (trava): 'enviar' se há ao menos uma linha do mês anterior; senão a cópia não foi feita: 'nao envia e avisa o dono'."""
    do_mes, _ = separar_por_fechamento(valores, data_execucao)
    return "enviar" if do_mes else "nao envia e avisa o dono"


class R01_StatusCoordenacao(unittest.TestCase):
    def test_enviar(self):
        self.assertEqual(status_coordenacao("ENVIAR"), "enviar")

    def test_enviar_minusculo_com_espacos(self):
        self.assertEqual(status_coordenacao("  enviar\u00a0"), "enviar")

    def test_nao_enviar(self):
        self.assertEqual(status_coordenacao("NAO ENVIAR"), "nao enviar")

    def test_nao_enviar_com_espaco_repetido(self):
        self.assertEqual(status_coordenacao("NAO  ENVIAR"), "nao enviar")

    def test_vazio_e_sem_analise(self):
        self.assertEqual(status_coordenacao(None), "sem analise")
        self.assertEqual(status_coordenacao("   "), "sem analise")

    def test_nao_com_til_nao_envia(self):
        # fora da lista suspensa prevista: não é enviado e aparece no resumo
        self.assertEqual(status_coordenacao("NÃO ENVIAR"), "desconhecido")

    def test_texto_parecido_nao_envia(self):
        self.assertEqual(status_coordenacao("ENVIAR?"), "desconhecido")


class R02_Normalizar(unittest.TestCase):
    def test_espacos_e_nbsp(self):
        self.assertEqual(normalizar(" Área A\u00a0"), "ÁREA A")

    def test_vazio(self):
        self.assertEqual(normalizar(None), "")

    def test_numero(self):
        self.assertEqual(normalizar(12.0), "12.0")

    def test_tab_vira_espaco(self):
        self.assertEqual(normalizar("NAO\tENVIAR"), "NAO ENVIAR")
        self.assertEqual(status_coordenacao("NAO\tENVIAR"), "nao enviar")

    def test_muitos_espacos_viram_um(self):
        self.assertEqual(normalizar("NAO" + " " * 10 + "ENVIAR"), "NAO ENVIAR")
        self.assertEqual(status_coordenacao("NAO" + " " * 10 + "ENVIAR"), "nao enviar")

    def test_tab_nbsp_e_espacos_misturados(self):
        self.assertEqual(normalizar("\t hr\u00a0 \t normal \t"), "HR NORMAL")

    def test_quebra_de_linha_nao_e_tratada(self):
        # igual ao fluxo: não normaliza; o valor cai em "desconhecido" e aparece no resumo
        self.assertEqual(status_coordenacao("NAO\nENVIAR"), "desconhecido")


class R03_Classificacao(unittest.TestCase):
    def test_opcoes_oficiais_entram(self):
        for v in ("HR NORMAL", "HR EXTRA", "PER.NOTURNO EX", "RECOBRANÇA"):
            self.assertEqual(classificacao(v), "entra", v)

    def test_fixo_fora(self):
        self.assertEqual(classificacao("FIXO"), "fora")
        self.assertEqual(classificacao(" fixo "), "fora")

    def test_grafias_fora_da_lista_entram(self):
        for v in ("HORA NORMAL", "HORA EXTRA", "NOTURNO", "NOTURNO EX"):
            self.assertEqual(classificacao(v), "entra", v)

    def test_equivalencias(self):
        self.assertEqual(classificacao_oficial("HORA NORMAL"), "HR NORMAL")
        self.assertEqual(classificacao_oficial("HORA EXTRA"), "HR EXTRA")
        self.assertEqual(classificacao_oficial("NOTURNO"), "PER.NOTURNO EX")
        self.assertEqual(classificacao_oficial(" noturno  ex "), "PER.NOTURNO EX")
        self.assertEqual(classificacao_oficial("HR NORMAL"), "HR NORMAL")

    def test_maiusculas_e_espacos(self):
        self.assertEqual(classificacao(" hora  normal "), "entra")
        self.assertEqual(classificacao("Recobrança"), "entra")
        self.assertEqual(classificacao("per.noturno ex"), "entra")

    def test_per_noturno_sem_ponto_e_desconhecido(self):
        # não adivinha: grafia não registrada vai para o resumo
        self.assertEqual(classificacao("PER NOTURNO EX"), "desconhecido")

    def test_hh_fora(self):
        self.assertEqual(classificacao("HH"), "fora")

    def test_vazio_fora(self):
        self.assertEqual(classificacao(None), "fora")
        self.assertEqual(classificacao(""), "fora")

    def test_sem_acento_e_desconhecido(self):
        # não adivinha: valor fora da lista vai para o resumo
        self.assertEqual(classificacao("RECOBRANCA"), "desconhecido")

    def test_noturno_nao_casa_por_prefixo(self):
        self.assertEqual(classificacao("NOTURNO EXTRA"), "desconhecido")


class R04_EmailDoEnvio(unittest.TestCase):
    def test_um_email(self):
        self.assertEqual(emails_do_envio("Fulano.X@exemplo.com"), ["fulano.x@exemplo.com"])

    def test_varios_emails_textjoin(self):
        self.assertEqual(emails_do_envio("gerente.a@exemplo.com; gerente.b@exemplo.com"), ["gerente.a@exemplo.com", "gerente.b@exemplo.com"])

    def test_repetido_e_ponto_e_virgula_no_fim(self):
        self.assertEqual(emails_do_envio("a@exemplo.com;A@exemplo.com;"), ["a@exemplo.com"])

    def test_textos_de_aviso_da_formula(self):
        for v in ("Área/diretoria não cadastrada", "Informe a diretoria", "GR JR sem e-mail cadastrado"):
            self.assertIsNone(emails_do_envio(v), v)

    def test_erro_e_vazio(self):
        self.assertIsNone(emails_do_envio("#N/D"))
        self.assertIsNone(emails_do_envio(None))
        self.assertIsNone(emails_do_envio("  "))

    def test_um_invalido_invalida_a_celula(self):
        self.assertIsNone(emails_do_envio("a@exemplo.com; sem-arroba"))


class R05_Fechamento(unittest.TestCase):
    def test_mes_anterior(self):
        self.assertEqual(fechamento_alvo(dt.date(2026, 12, 10)), dt.date(2026, 11, 1))

    def test_virada_do_ano(self):
        self.assertEqual(fechamento_alvo(dt.date(2027, 1, 10)), dt.date(2026, 12, 1))
        self.assertTrue(entra_no_fechamento(46357.0, dt.date(2027, 1, 10)))  # 46357 = 01/12/2026

    def test_numero_de_serie(self):
        self.assertEqual(data_do_fechamento(46266.0), dt.date(2026, 9, 1))
        self.assertTrue(entra_no_fechamento(46266.0, dt.date(2026, 10, 10)))
        self.assertTrue(entra_no_fechamento(46266.5, dt.date(2026, 10, 10)))  # fração de hora não muda o dia

    def test_data_iso_do_conector(self):
        execucao = dt.date(2026, 10, 10)
        for v in ("2026-09-01T00:00:00.000Z", "2026-09-01T00:00:00Z", "2026-09-01T00:00:00", "2026-09-01T00:00:00.000",
                  "2026-09-01T00:00Z", "2026-09-01"):
            self.assertTrue(entra_no_fechamento(v, execucao), v)

    def test_numero_de_serie_em_texto(self):
        # sem dateTimeFormat, o conector devolve o número de série como texto
        self.assertTrue(entra_no_fechamento("46266", dt.date(2026, 10, 10)))
        self.assertTrue(entra_no_fechamento("46266.0", dt.date(2026, 10, 10)))

    def test_texto_dd_mm_aaaa_fica_fora(self):
        # a coluna deve ser data real: texto dd/mm/aaaa vai para o resumo, não para o envio
        self.assertIsNone(data_do_fechamento("01/09/2026"))
        self.assertFalse(entra_no_fechamento("01/09/2026", dt.date(2026, 10, 10)))
        self.assertEqual(decisao_do_fechamento(["01/09/2026"], dt.date(2026, 10, 10)), "nao envia e avisa o dono")

    def test_iso_invalido_fica_fora(self):
        for v in ("2026-13-01", "2026-09-01T", "2026-09", "2026/09/01"):
            self.assertIsNone(data_do_fechamento(v), v)

    def test_outro_mes_nao_entra(self):
        self.assertFalse(entra_no_fechamento(46235.0, dt.date(2026, 10, 10)))  # 08/2026
        self.assertFalse(entra_no_fechamento(46296.0, dt.date(2026, 10, 10)))  # 10/2026, o próprio mês

    def test_mesmo_mes_de_outro_ano_nao_entra(self):
        self.assertFalse(entra_no_fechamento(45901.0, dt.date(2026, 10, 10)))  # 01/09/2025

    def test_vazio_ou_invalido_nao_entra(self):
        for v in (None, "", "set/26", True):
            self.assertFalse(entra_no_fechamento(v, dt.date(2026, 10, 10)), repr(v))

    def test_copia_nao_feita_nao_reenvia_mes_passado(self):
        # cópia de 09/11/2026: a REPORT_EMAIL só tem 08/2026; em 10/11/2026 o alvo é 10/2026
        self.assertEqual(decisao_do_fechamento([46235.0] * 618, dt.date(2026, 11, 10)), "nao envia e avisa o dono")

    def test_tabela_vazia_nao_envia_e_avisa(self):
        self.assertEqual(decisao_do_fechamento([], dt.date(2026, 11, 10)), "nao envia e avisa o dono")

    def test_so_sobras_vazias_ou_invalidas_nao_envia(self):
        self.assertEqual(decisao_do_fechamento([None, "", "x"], dt.date(2026, 9, 10)), "nao envia e avisa o dono")

    def test_copia_feita_envia(self):
        self.assertEqual(decisao_do_fechamento([46235.0, 46235.0], dt.date(2026, 9, 10)), "enviar")

    def test_sobras_de_copia_anterior_sao_separadas(self):
        # 2 linhas de 08/2026 (alvo em 10/09/2026), 1 sobra de 07/2026, 1 de 09/2026 e 1 sem fechamento
        do_mes, sobras = separar_por_fechamento([46235.0, 46204.0, 46235.0, 46266.0, None], dt.date(2026, 9, 10))
        self.assertEqual(do_mes, [0, 2])
        self.assertEqual(sobras, [1, 3, 4])
        self.assertEqual(decisao_do_fechamento([46235.0, 46204.0, 46235.0, 46266.0, None], dt.date(2026, 9, 10)), "enviar")

if __name__ == "__main__":
    unittest.main()
