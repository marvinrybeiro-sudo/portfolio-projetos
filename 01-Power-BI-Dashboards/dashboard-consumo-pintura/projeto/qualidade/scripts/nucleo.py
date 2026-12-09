"""Funções comuns do squad de qualidade (stdlib): configuração, tabelas por aba, regras de chave, flag e prazo.

As mesmas regras viram testes em qualidade/regras/test_regras.py. Se a regra mudar no modelo, mude aqui e lá.
"""
import datetime as dt
import json
import pathlib
import re
import sys

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ_QUALIDADE = AQUI.parent
sys.path.insert(0, str(AQUI))  # `python -I` não põe a pasta do script no sys.path

from xlsx_lite import ler_xlsx  # noqa: E402

NBSP = " "
ZERO = {"0", "0,0", "0.0", "nao", "não", "n", "false", "f", "no"}  # textos que significam "excluir"


def carregar_config(caminho=None):
    caminho = pathlib.Path(caminho) if caminho else RAIZ_QUALIDADE / "config.json"
    return json.loads(caminho.read_text(encoding="utf-8"))


IMPORTANCIAS = ("critica", "normal", "ignorar")
A_CLASSIFICAR = "a classificar"


def importancia(config, coluna):
    """'critica' | 'normal' | 'ignorar' | 'a classificar' (coluna ausente do bloco `colunas` ou sem valor válido).
    `coluna` aceita sinônimos 'A|B': vale a primeira que estiver classificada."""
    mapa = {limpar(k).casefold(): v for k, v in config.get("colunas", {}).items() if not k.startswith("_")}
    for nome in (coluna or "").split("|"):
        v = mapa.get(limpar(nome).casefold())
        if isinstance(v, dict) and v.get("importancia") in IMPORTANCIAS:
            return v["importancia"]
    return A_CLASSIFICAR


def ajustar(gravidade, config, coluna):
    """Aplica a importância da coluna à gravidade (nomes: INFO / ATENÇÃO / BLOQUEIA).
    critica: INFO->ATENÇÃO, ATENÇÃO->BLOQUEIA · ignorar: sempre INFO · normal/a classificar: inalterada."""
    imp = importancia(config, coluna) if coluna else A_CLASSIFICAR
    if imp == "ignorar":
        return "INFO"
    if imp == "critica":
        return {"INFO": "ATENÇÃO", "ATENÇÃO": "BLOQUEIA"}.get(gravidade, gravidade)
    return gravidade


def rotulo(config, coluna):
    """Sufixo para o texto do achado quando a importância alterou o tratamento."""
    imp = importancia(config, coluna) if coluna else A_CLASSIFICAR
    return {"critica": " [coluna crítica]", "ignorar": " [coluna marcada como ignorar]"}.get(imp, "")


def colunas_a_classificar(cabecalho, config):
    """Colunas do cabeçalho ainda sem importância definida (na ordem da planilha)."""
    return [c for c in cabecalho if c and importancia(config, c) == A_CLASSIFICAR]


def conflitos_de_importancia(config):
    """Colunas usadas como chave/data/flag/obrigatória no config mas marcadas 'ignorar' (a confirmar com o usuário)."""
    saida = []
    for aba, cfg in config.get("abas", {}).items():
        usos = {"chave": [cfg.get("chave")], "obrigatória": cfg.get("obrigatorias", []),
                "data": [cfg.get("coluna_ultima"), cfg.get("coluna_proxima")], "flag de exclusão": [cfg.get("flag_exclusao")]}
        for papel, cols in usos.items():
            for c in cols:
                if c and importancia(config, c) == "ignorar":
                    saida.append(f"'{c}' é {papel} da aba '{aba}' no config, mas está marcada como ignorar")
    return saida


def secao_classificacao(cabecalhos, config):
    """Linhas de markdown: colunas a classificar + conflitos. `cabecalhos` = lista de cabeçalhos (uma por aba)."""
    vistos, pend = set(), []
    for cab in cabecalhos:
        for c in colunas_a_classificar(cab, config):
            if c not in vistos:
                vistos.add(c)
                pend.append(c)
    out = ["", "## Importância das colunas", ""]
    if pend:
        out.append(f"**A classificar ({len(pend)}):** " + "; ".join(pend) + ". Sem classificação, achados nessas colunas mantêm a gravidade padrão. "
                   "Perguntar ao usuário antes de auditar (ver `qualidade-perfilador`).")
    else:
        out.append("Todas as colunas estão classificadas.")
    for c in conflitos_de_importancia(config):
        out.append(f"- CONFLITO A CONFIRMAR: {c}.")
    return out


def limpar(valor):
    """Texto aparado (inclui NBSP); None/vazio -> ''."""
    if valor is None:
        return ""
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    return str(valor).replace(NBSP, " ").strip()


def indice_coluna(cabecalho, nome):
    """Índice da coluna; `nome` aceita sinônimos separados por '|' (ex.: 'ÁREA|AREA'); None se não houver."""
    alvos = [limpar(n).casefold() for n in nome.split("|")]
    for i, c in enumerate(cabecalho):
        if limpar(c).casefold() in alvos:
            return i
    return None


def tabela(linhas, linha_cabecalho=1):
    """(cabecalho, registros) onde registro = dict {coluna: valor}; linha_cabecalho começa em 1."""
    if len(linhas) < linha_cabecalho:
        return [], []
    cab = [limpar(c) for c in linhas[linha_cabecalho - 1]]
    regs = []
    for n, lin in enumerate(linhas[linha_cabecalho:], start=linha_cabecalho + 1):
        if not any(limpar(x) for x in lin):
            continue
        reg = {c: (lin[i] if i < len(lin) else None) for i, c in enumerate(cab) if c}
        reg["_linha"] = n
        regs.append(reg)
    return cab, regs


def valor(reg, nome):
    """Valor do registro por nome com sinônimos 'A|B'."""
    for n in nome.split("|"):
        for k in reg:
            if k != "_linha" and limpar(k).casefold() == limpar(n).casefold():
                return reg[k]
    return None


def eh_incluido(v):
    """Flag de exclusão: 0/'0'/'Não'/'N'/'FALSE'/False = fora; vazio, espaço, NBSP, 1, 'Sim' = dentro."""
    if v is None or v is True:
        return True
    if v is False:
        return False
    if isinstance(v, (int, float)):
        return v != 0
    t = limpar(v).casefold()
    return t not in ZERO


def parse_data(v):
    """float (número de série do Excel), dd/mm/aaaa, aaaa-mm-dd ou date -> date; senão None."""
    if v is None or v == "":
        return None
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if 1 < v < 2958466:
            return dt.date(1899, 12, 30) + dt.timedelta(days=int(v))
        return None
    t = limpar(v)
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%y"):
        try:
            return dt.datetime.strptime(t, fmt).date()
        except ValueError:
            pass
    return None


def domingo_da_semana(ref):
    """Domingo da semana ISO (seg–dom) que contém `ref`."""
    return ref + dt.timedelta(days=6 - ref.weekday())


def classificar_prazo(data, ref, dias=30):
    """'sem_data' | 'vencida' (< ref) | 'ate_N' (ref..ref+dias) | 'em_dia' (> ref+dias)."""
    if data is None:
        return "sem_data"
    if data < ref:
        return "vencida"
    if data <= ref + dt.timedelta(days=dias):
        return "ate_n"
    return "em_dia"


def esta_semana(data, ref):
    """Subconjunto de 'ate_n': de `ref` até o domingo da semana de `ref`."""
    return data is not None and ref <= data <= domingo_da_semana(ref)


def carregar_abas(arquivo, config):
    """{nome_aba: (cabecalho, registros)} só das abas configuradas que existem no arquivo."""
    brutas = ler_xlsx(arquivo)
    saida = {}
    for nome, cfg in config["abas"].items():
        if nome in brutas:
            saida[nome] = tabela(brutas[nome], cfg.get("linha_cabecalho", 1))
    return brutas, saida


def hoje():
    return dt.date.today()


def gravar_relatorio(nome, texto):
    pasta = RAIZ_QUALIDADE / "relatorios"
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / f"{hoje().isoformat()}-{nome}.md"
    destino.write_text(texto, encoding="utf-8", newline="\n")
    return destino
