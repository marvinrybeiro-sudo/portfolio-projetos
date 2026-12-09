"""Núcleo das ferramentas do kit: lê fluxos do Power Automate e percorre a definição. Só biblioteca padrão.

Aceita: pasta ou .zip de pacote (Microsoft.Flow/flows/<id>/definition.json), arquivo definition.json,
JSON de fluxo de solução (Workflows/*.json) ou uma definição pura ({"triggers":…, "actions":…}).
"""
import dataclasses
import json
import pathlib
import re
import sys
import zipfile


class ErroFluxo(Exception):
    """Entrada que não é um fluxo legível."""


@dataclasses.dataclass
class Fluxo:
    nome: str
    definicao: dict
    propriedades: dict
    conexoes: dict  # connectionReferences
    manifesto: dict  # manifest.json do pacote ({} se não houver)
    origem: str

    @property
    def acoes(self):
        return self.definicao.get("actions") or {}

    @property
    def gatilhos(self):
        return self.definicao.get("triggers") or {}


@dataclasses.dataclass
class No:
    """Uma ação da árvore. `nivel` é o dicionário de irmãos; `pais` vai do mais externo ao mais interno."""
    nome: str
    acao: dict
    nivel: dict
    pais: tuple = ()
    ramo: str = ""

    @property
    def tipo(self):
        return self.acao.get("type", "")

    @property
    def caminho(self):
        return " > ".join([p.nome for p in self.pais] + [self.nome])


def preparar_console():
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")


def _json_de_bytes(dados, origem):
    try:
        return json.loads(dados.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError) as e:
        raise ErroFluxo(f"{origem}: JSON inválido ({e})")


def _montar(bruto, manifesto, origem):
    if not isinstance(bruto, dict):
        raise ErroFluxo(f"{origem}: o conteúdo não é um objeto JSON")
    props = bruto.get("properties") if isinstance(bruto.get("properties"), dict) else {}
    if isinstance(props.get("definition"), dict):
        definicao = props["definition"]
    elif "triggers" in bruto or "actions" in bruto:
        definicao, props = bruto, {}
    else:
        raise ErroFluxo(f"{origem}: não encontrei a definição do fluxo (properties.definition ou triggers/actions)")
    nome = props.get("displayName") or bruto.get("name") or pathlib.Path(str(origem)).stem
    return Fluxo(nome, definicao, props, props.get("connectionReferences") or {}, manifesto or {}, str(origem))


def carregar_todos(caminho):
    """Devolve a lista de fluxos encontrados em `caminho`."""
    p = pathlib.Path(caminho)
    if not p.exists():
        raise ErroFluxo(f"não encontrei: {caminho}")
    if p.is_file() and p.suffix.lower() == ".zip":
        with zipfile.ZipFile(p) as z:
            nomes = z.namelist()
            manifesto = _json_de_bytes(z.read("manifest.json"), "manifest.json") if "manifest.json" in nomes else {}
            defs = [n for n in nomes if re.search(r"(^|/)Microsoft\.Flow/flows/[^/]+/definition\.json$", n)]
            if not defs:
                raise ErroFluxo(f"{caminho}: o .zip não tem Microsoft.Flow/flows/<id>/definition.json")
            return [_montar(_json_de_bytes(z.read(n), n), manifesto, f"{p.name}:{n}") for n in sorted(defs)]
    if p.is_dir() and (p / "definition.json").is_file():
        # Pasta de projeto (fluxos/<nome>/): a definition.json da raiz é a de trabalho; pacote/ é só contexto.
        p = p / "definition.json"
    if p.is_file():
        return [_com_contexto_do_pacote(_montar(_json_de_bytes(p.read_bytes(), p), _manifesto_proximo(p), p), p)]
    defs = sorted(p.rglob("definition.json"))
    if not defs:
        defs = sorted(x for x in (p / "Workflows").glob("*.json")) if (p / "Workflows").is_dir() else []
    if not defs:
        raise ErroFluxo(f"{caminho}: nenhuma definition.json na pasta")
    return [_montar(_json_de_bytes(d.read_bytes(), d), _manifesto_proximo(d), d) for d in defs]


def _com_contexto_do_pacote(fluxo, arquivo):
    """fluxos/<nome>/definition.json é só a definição: nome, conexões e manifesto vêm de fluxos/<nome>/pacote/."""
    pasta = pathlib.Path(arquivo).resolve().parent / "pacote"
    if fluxo.propriedades or not pasta.is_dir():
        return fluxo
    try:
        base = carregar_todos(pasta)
    except ErroFluxo:
        return fluxo
    if len(base) != 1:
        return fluxo
    return dataclasses.replace(fluxo, nome=base[0].nome, propriedades=base[0].propriedades,
                               conexoes=base[0].conexoes, manifesto=base[0].manifesto)


def carregar(caminho):
    fluxos = carregar_todos(caminho)
    if len(fluxos) > 1:
        raise ErroFluxo(f"{caminho}: {len(fluxos)} fluxos no pacote; aponte para a definition.json de um deles")
    return fluxos[0]


def _manifesto_proximo(arquivo):
    """Sobe até achar o manifest.json do pacote (o que tem 'resources'), no máximo 4 níveis."""
    atual = pathlib.Path(arquivo).resolve().parent
    for _ in range(4):
        m = atual / "manifest.json"
        if m.is_file():
            try:
                dados = _json_de_bytes(m.read_bytes(), m)
            except ErroFluxo:
                return {}
            if isinstance(dados, dict) and "resources" in dados:
                return dados
        atual = atual.parent
    return {}


def filhos_de(acao):
    """Pares (ramo, dicionário de ações) de uma ação contêiner."""
    saida = []
    if isinstance(acao.get("actions"), dict):
        saida.append(("" if acao.get("type") != "If" else "sim", acao["actions"]))
    senao = acao.get("else")
    if isinstance(senao, dict) and isinstance(senao.get("actions"), dict):
        saida.append(("não", senao["actions"]))
    casos = acao.get("cases")
    if isinstance(casos, dict):
        for nome, caso in casos.items():
            if isinstance(caso, dict) and isinstance(caso.get("actions"), dict):
                saida.append((f"caso {nome}", caso["actions"]))
    padrao = acao.get("default")
    if isinstance(padrao, dict) and isinstance(padrao.get("actions"), dict):
        saida.append(("padrão", padrao["actions"]))
    return saida


def percorrer(acoes, pais=(), ramo=""):
    for nome, acao in (acoes or {}).items():
        if not isinstance(acao, dict):
            continue
        no = No(nome, acao, acoes, pais, ramo)
        yield no
        for r, filhos in filhos_de(acao):
            yield from percorrer(filhos, pais + (no,), r)


def textos(valor, caminho=""):
    """Todas as strings de um valor JSON, com o caminho. Ignora `metadata` e as ações filhas."""
    if isinstance(valor, str):
        yield caminho, valor
    elif isinstance(valor, dict):
        for k, v in valor.items():
            if k == "metadata":
                continue
            yield from textos(v, f"{caminho}/{k}" if caminho else str(k))
    elif isinstance(valor, list):
        for i, v in enumerate(valor):
            yield from textos(v, f"{caminho}/{i}")


def textos_da_acao(acao):
    """Strings da própria ação, sem descer para as ações filhas."""
    excluir = {"actions", "else", "cases", "default", "metadata", "runAfter"}
    return list(textos({k: v for k, v in acao.items() if k not in excluir}))


def eh_expressao(s):
    return s.startswith("@") or "@{" in s


RE_REF = re.compile(r"\b(outputs|body|actions|result)\(\s*'((?:[^']|'')+)'\s*\)")
RE_ITEMS = re.compile(r"\b(items|iterationIndexes)\(\s*'((?:[^']|'')+)'\s*\)")
RE_COLUNA_ITEM = re.compile(r"\bitem\(\)\s*\?\[\s*'((?:[^']|'')+)'\s*\]")
RE_COLUNA_ITEMS = re.compile(r"\bitems\(\s*'((?:[^']|'')+)'\s*\)\s*\?\[\s*'((?:[^']|'')+)'\s*\]")
RE_EMAIL = re.compile(r"(?<![\w@{'])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]*[A-Za-z]")


def refs_da_expressao(s):
    return [m.group(2).replace("''", "'") for m in RE_REF.finditer(s)]


def decodificar_nome_sp(nome):
    """E_x002d__x0020_MAIL → E- MAIL (nomes internos do SharePoint)."""
    return re.sub(r"_x([0-9a-fA-F]{4})_", lambda m: chr(int(m.group(1), 16)), nome)


def host(acao):
    inputs = acao.get("inputs")
    return inputs.get("host") if isinstance(inputs, dict) and isinstance(inputs.get("host"), dict) else {}


def parametros(acao):
    inputs = acao.get("inputs")
    return inputs.get("parameters") if isinstance(inputs, dict) and isinstance(inputs.get("parameters"), dict) else {}


def conector(acao):
    """'excelonlinebusiness', 'office365'… a partir do host.apiId."""
    api = host(acao).get("apiId") or ""
    return api.rsplit("/shared_", 1)[-1] if "/shared_" in api else api


RE_LEITURA = re.compile(r"(?i)^(get|list|search|query|find|check|export|download|on)")
RE_ENVIO = re.compile(r"(?i)^(send|sharedmailboxsend|forward|reply|post.*(message|card|channel|chat)|startandwait|createapproval)")
RE_EFEITO = re.compile(r"(?i)^(send|sharedmailboxsend|forward|reply|post|create|add|update|patch|delete|insert|invite|start|run|move|copy|set)")


def eh_envio(acao):
    return acao.get("type") in ("OpenApiConnection", "ApiConnection") and bool(RE_ENVIO.match(host(acao).get("operationId") or ""))


def eh_efeito_colateral(acao):
    tipo = acao.get("type")
    if tipo in ("OpenApiConnection", "ApiConnection"):
        return bool(RE_EFEITO.match(host(acao).get("operationId") or ""))
    if tipo == "Http":
        inputs = acao.get("inputs") if isinstance(acao.get("inputs"), dict) else {}
        return str(inputs.get("method", "")).upper() not in ("GET", "HEAD", "OPTIONS", "")
    return False


def eh_leitura(acao):
    return acao.get("type") in ("OpenApiConnection", "ApiConnection") and bool(RE_LEITURA.match(host(acao).get("operationId") or ""))
