"""Revisão estática de fluxos do Power Automate. Offline, sem login, só biblioteca padrão. Não altera nada.

Uso:
    python -I ferramentas/flowlint.py <pacote.zip | pasta | definition.json> [opções]
    python -I ferramentas/flowlint.py --regras

Opções:
    --config ARQ    JSON com {"desligar": ["PA301"], "niveis": {"PA111": "AVISO"}, "dominios_internos": ["empresa.com"]}
    --md ARQ        grava o relatório em Markdown
    --json ARQ      grava os achados em JSON
    --estrito       AVISO também reprova
Saída: 0 = sem bloqueio · 1 = AVISO com --estrito · 2 = ERRO ou entrada inválida.

Os relatórios não mostram endereços de e-mail nem IDs: só contagens e domínios.
A revisão vê a definição, não o serviço: passar aqui não prova que o fluxo roda (licença, conexão, DLP, dados reais).
"""
import argparse
import collections
import dataclasses
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow_core as fc  # noqa: E402

FONTE = {
    "limites": "https://learn.microsoft.com/power-automate/limits-and-config",
    "erros": "https://learn.microsoft.com/power-automate/guidance/coding-guidelines/error-handling",
    "gatilhos": "https://learn.microsoft.com/power-automate/guidance/coding-guidelines/optimize-power-automate-triggers",
    "escopos": "https://learn.microsoft.com/power-automate/guidance/coding-guidelines/create-scopes",
    "excel": "https://learn.microsoft.com/connectors/excelonlinebusiness/",
    "outlook": "https://learn.microsoft.com/connectors/office365/",
    "recorrencia": "https://learn.microsoft.com/azure/connectors/connectors-native-recurrence",
    "funcoes": "https://learn.microsoft.com/azure/logic-apps/expression-functions-reference",
    "plugin": "https://github.com/microsoft/power-platform-skills/tree/main/plugins/power-automate",
    "kit": "heurística do kit (metodologia/licoes-tecnicas.md)",
}

# id: (nível, título, como corrigir, fonte)
REGRAS = {
    "PA001": ("ERRO", "Definição sem gatilho ou sem ações", "Exporte o fluxo de novo ou complete a definição.", "plugin"),
    "PA002": ("ERRO", "runAfter aponta para ação inexistente no mesmo nível", "Corrija o nome ou mova a ação.", "kit"),
    "PA003": ("ERRO", "Expressão cita ação inexistente, ou items() fora do laço", "Corrija a referência; nomes usam _ no lugar de espaço.", "kit"),
    "PA004": ("ERRO", "Ação usa conexão não declarada em connectionReferences", "Declare a referência ou corrija connectionName.", "plugin"),
    "PA005": ("ERRO", "Ciclo em runAfter", "Remova a dependência circular.", "kit"),
    "PA006": ("ERRO", "Limite do serviço excedido", "Divida em fluxos filhos ou simplifique.", "limites"),
    "PA007": ("AVISO", "Ação usa a saída de outra sem depender dela em runAfter", "Inclua a dependência em runAfter para garantir a ordem.", "kit"),
    "PA008": ("ERRO", "Definição sem os parâmetros $authentication e $connections", "Declare os dois em definition.parameters.", "plugin"),
    "PA009": ("ERRO", "Expressão cita parâmetro não declarado", "Declare em definition.parameters ou corrija o nome.", "funcoes"),
    "PA101": ("AVISO", "Sem tratamento de erro (nenhuma ação roda após Failed/TimedOut)", "Padrão Try/Catch: padroes/try-catch.json.", "erros"),
    "PA102": ("INFO", "Alerta de falha do fluxo desligado na exportação", "Confirme quem recebe o aviso; não dependa só dele.", "erros"),
    "PA103": ("AVISO", "Ação com retryPolicy 'none': falha temporária derruba a execução", "Use a política padrão ou exponencial (padroes/retry-exponencial.json).", "erros"),
    "PA104": ("AVISO", "Conversão de valor dinâmico sem proteção contra vazio", "Proteja com if(empty(...)) ou coalesce (padroes/conversao-segura.json).", "funcoes"),
    "PA105": ("AVISO", "Envio dentro de laço sem verificação: reexecutar repete o envio", "Registre o que foi enviado e confira antes (padroes/idempotencia-log.json).", "kit"),
    "PA106": ("AVISO", "Laço com efeito sobre uma consulta: resultado vazio não avisa ninguém", "Trate o vazio com condição e alerta (padroes/consulta-vazia.json).", "kit"),
    "PA107": ("AVISO", "Filtro OData montado com valor dinâmico sem tratar apóstrofo", "Duplique apóstrofos com replace (padroes/filtro-odata-seguro.json).", "kit"),
    "PA108": ("AVISO", "Listar linhas do Excel sem paginação suficiente", "Ligue a paginação; o padrão devolve até 256 linhas.", "excel"),
    "PA109": ("AVISO", "Excel sem dateTimeFormat e o fluxo usa coluna de data", "Defina o formato (ISO 8601) e confira a saída de uma execução real.", "excel"),
    "PA110": ("AVISO", "Recorrência com 'Z' em startTime e timeZone: o fuso pode ser ignorado", "Tire o Z ou confirme o horário na execução real.", "recorrencia"),
    "PA111": ("INFO", "Recorrência mensal pode cair em fim de semana ou feriado", "Decida com o dono do processo; trate com condição, se importar.", "kit"),
    "PA112": ("AVISO", "Variável alterada em laço paralelo: condição de corrida", "Use concorrência 1 ou Compose + union em vez de variável.", "limites"),
    "PA113": ("INFO", "Laços aninhados multiplicam as ações consumidas", "Confira o volume contra os limites; prefira Filter array/Select.", "limites"),
    "PA114": ("INFO", "Until sem limite explícito", "Defina limit.count e limit.timeout.", "limites"),
    "PA115": ("AVISO", "Catch sem Terminate: a falha pode aparecer como execução com sucesso", "Termine com Terminate/Failed depois de notificar.", "erros"),
    "PA116": ("INFO", "Gatilho de evento sem condição de gatilho", "Adicione trigger conditions ou filtro para evitar execuções inúteis.", "gatilhos"),
    "PA117": ("AVISO", "Destinatário dinâmico sem proteção contra vazio", "Valide o endereço antes e trate o caso sem destinatário.", "kit"),
    "PA201": ("AVISO", "Endereços de e-mail fixos na definição", "Mova para uma lista de configuração ou variável de ambiente.", "kit"),
    "PA202": ("AVISO", "Identificadores de site, arquivo ou lista fixos", "Em solução, use variável de ambiente; fora dela, documente no runbook.", "kit"),
    "PA203": ("ERRO", "Possível segredo em texto na definição", "Remova, troque a credencial e use Key Vault ou referência segura.", "kit"),
    "PA204": ("AVISO", "HTTP com autenticação sem secureData", "Ative entradas e saídas seguras na ação.", "kit"),
    "PA205": ("AVISO", "Todas as conexões pertencem a uma única conta", "Adicione coproprietário e planeje conta de serviço.", "limites"),
    "PA206": ("AVISO", "Envio por 'caixa compartilhada' usando a própria conta da conexão", "Confirme a caixa; a operação é destinada a caixas compartilhadas do Microsoft 365.", "outlook"),
    "PA207": ("AVISO", "Conexão em modo Invoker", "Use a conexão do proprietário (Embedded), salvo decisão registrada em ADR.", "plugin"),
    "PA208": ("AVISO", "Ação ou gatilho ApiConnection legado", "Em trabalho novo, use OpenApiConnection.", "plugin"),
    "PA209": ("AVISO", "Destinatários fora dos domínios internos configurados", "Confirme se os dados podem sair da empresa.", "kit"),
    "PA210": ("INFO", "Bloco authentication em ação de conector", "Exportações trazem esse bloco; em definição nova, não o inclua.", "plugin"),
    "PA301": ("INFO", "Ações com o nome padrão do designer", "Dê nomes que digam o que a ação faz; ajuda a diagnosticar.", "kit"),
    "PA302": ("INFO", "Muitas ações no nível principal e nenhum escopo", "Agrupe em escopos quando ajudar a leitura.", "escopos"),
    "PA303": ("INFO", "CSS em bloco <style> no e-mail", "Prefira estilo inline; confira nos clientes usados.", "kit"),
    "PA304": ("INFO", "O texto da mensagem cita prazos ou números", "Confirme que a regra existe no fluxo ou na fonte (qualidade/regras/regras.md).", "kit"),
}

NOMES_PADRAO = re.compile(
    r"(?i)^(for_each|apply_to_each|aplicar_a_cada|compose|compor|condition|condi[cç][aã]o|switch|comutador|scope|escopo|"
    r"filter_array|filtrar_matriz|matriz_do_filtro|select|selecionar|create_html_table|criar_tabela_html|get_items?|obter_itens?|"
    r"list_rows_present_in_a_table|listar_linhas_presentes_em_uma_tabela|send_an_email.*|enviar_um?_e_?mail.*|http|"
    r"initialize_variable|inicializar_vari[aá]vel|set_variable|definir_vari[aá]vel|terminate|encerrar|delay|atraso|until|at[eé]|do_until)(_\d+)?$"
)
CONVERSAO = re.compile(
    r"\b(float|int|decimal|formatNumber|formatDateTime|addDays|addHours|convertTimeZone|convertFromUtc|ticks|div|mod)\(\s*"
    r"(?=(item\(\)|items\(|body\(|outputs\(|triggerBody\(|triggerOutputs\(|variables\())"
)
PROTECAO = re.compile(r"\b(coalesce|if|empty)\(")
DADO_DINAMICO = re.compile(r"\b(item|items|outputs|body|triggerBody|triggerOutputs)\(")
RE_PARAMETRO = re.compile(r"\bparameters\(\s*'((?:[^']|'')+)'\s*\)")
SEGREDO = re.compile(
    r"(?i)(bearer\s+[a-z0-9._~+/-]{16,}|client_secret|\bpassword\s*[:=]|\bsenha\s*[:=]|\bapi[_-]?key\s*[:=]|[?&]sig=[a-z0-9%]{10,})"
)
CHAVES_RECURSO = {"dataset", "table", "drive", "file", "source", "site", "siteurl", "list", "library", "folder", "folderpath", "team", "channel"}
NOME_DATA = re.compile(r"(?i)\b(data|date|dt)\b|_data|data_")
PRAZO_TEXTO = re.compile(r"(?i)\b(dia\s+\d{1,2}|\d+\s+dias?|\d+\s+horas?|\d+\s*%)")
ZONAS = {"E. South America Standard Time": ("Brasília", -3)}


@dataclasses.dataclass
class Achado:
    id: str
    nivel: str
    local: str
    mensagem: str

    @property
    def correcao(self):
        return REGRAS[self.id][2]

    @property
    def fonte(self):
        return FONTE[REGRAS[self.id][3]]


class Revisao:
    def __init__(self, fluxo, config=None):
        self.f = fluxo
        self.cfg = config or {}
        self.achados = []
        self.nos = list(fc.percorrer(fluxo.acoes))

    def add(self, regra, local, mensagem=""):
        if regra in self.cfg.get("desligar", []):
            return
        nivel = self.cfg.get("niveis", {}).get(regra, REGRAS[regra][0])
        self.achados.append(Achado(regra, nivel, local, mensagem or REGRAS[regra][1]))

    def rodar(self):
        self.estrutura()
        self.limites()
        self.referencias()
        self.tratamento_de_erro()
        self.conversoes()
        self.lacos()
        self.dados_de_entrada()
        self.gatilho()
        self.seguranca()
        self.manutencao()
        ordem = {"ERRO": 0, "AVISO": 1, "INFO": 2}
        self.achados.sort(key=lambda a: (ordem.get(a.nivel, 3), a.id, a.local))
        return self.achados

    # ---------- estrutura
    def estrutura(self):
        if not self.f.gatilhos or not self.f.acoes:
            self.add("PA001", "definição", "Faltam " + " e ".join(
                n for n, v in (("gatilhos", self.f.gatilhos), ("ações", self.f.acoes)) if not v) + ".")
        params = self.f.definicao.get("parameters") or {}
        faltam = [p for p in ("$authentication", "$connections") if p not in params]
        if faltam:
            self.add("PA008", "definição", "Faltam: " + ", ".join(faltam) + ".")
        vistos = set()
        for no in self.nos:
            if id(no.nivel) in vistos:
                continue
            vistos.add(id(no.nivel))
            self._nivel(no.nivel, no.pais[-1].caminho if no.pais else "raiz")
        for no in self.nos:
            nome = fc.host(no.acao).get("connectionName")
            if nome and self.f.conexoes and nome not in self.f.conexoes:
                self.add("PA004", no.caminho, f"connectionName '{nome}' não está em connectionReferences.")

    def _nivel(self, nivel, local):
        grafo = {}
        for nome, acao in nivel.items():
            dep = acao.get("runAfter") if isinstance(acao, dict) else None
            grafo[nome] = list(dep) if isinstance(dep, dict) else []
            for d in grafo[nome]:
                if d not in nivel:
                    self.add("PA002", f"{local} > {nome}", f"runAfter cita '{d}', que não existe neste nível.")
        estado = {}

        def visita(n):
            estado[n] = 1
            for d in grafo.get(n, []):
                if d not in grafo:
                    continue
                if estado.get(d) == 1:
                    return True
                if d not in estado and visita(d):
                    return True
            estado[n] = 2
            return False

        for n in grafo:
            if n not in estado and visita(n):
                self.add("PA005", local, f"Ciclo em runAfter envolvendo '{n}'.")
                break

    def limites(self):
        total = len(self.nos)
        if total > 500:
            self.add("PA006", "definição", f"{total} ações; o limite é 500 por fluxo.")
        profundidade = max((len(n.pais) + 1 for n in self.nos), default=0)
        if profundidade > 8:
            self.add("PA006", "definição", f"Aninhamento de {profundidade} níveis; o limite é 8.")
        for no in self.nos:
            if len(no.nome) > 80:
                self.add("PA006", no.caminho, f"Nome com {len(no.nome)} caracteres; o limite é 80.")
            casos = no.acao.get("cases")
            if isinstance(casos, dict) and len(casos) > 25:
                self.add("PA006", no.caminho, f"Switch com {len(casos)} casos; o limite é 25.")
            for _, s in fc.textos_da_acao(no.acao):
                if s.startswith("@") and len(s) > 8192:
                    self.add("PA006", no.caminho, f"Expressão com {len(s)} caracteres; o limite é 8.192.")

    def _ancestrais(self, nome, nivel):
        vistos, pilha = set(), [nome]
        while pilha:
            atual = pilha.pop()
            acao = nivel.get(atual)
            dep = acao.get("runAfter") if isinstance(acao, dict) else None
            for d in dep or {}:
                if d not in vistos:
                    vistos.add(d)
                    pilha.append(d)
        return vistos

    def referencias(self):
        todos = {n.nome for n in self.nos} | set(self.f.gatilhos)
        declarados = self.f.definicao.get("parameters") or {}
        for no in self.nos:
            cadeia = list(no.pais) + [no]
            for _, s in fc.textos_da_acao(no.acao):
                if not fc.eh_expressao(s):
                    continue
                for parametro in RE_PARAMETRO.findall(s):
                    if parametro not in declarados:
                        self.add("PA009", no.caminho, f"parameters('{parametro}') não está declarado na definição.")
                for alvo in fc.refs_da_expressao(s):
                    if alvo not in todos:
                        self.add("PA003", no.caminho, f"A expressão cita '{alvo}', que não existe.")
                    else:
                        self._ordem(no, cadeia, alvo)
                for m in fc.RE_ITEMS.finditer(s):
                    alvo = m.group(2)
                    if not any(p.nome == alvo and p.tipo == "Foreach" for p in no.pais) and not (
                            no.nome == alvo and no.tipo == "Foreach"):
                        self.add("PA003", no.caminho, f"{m.group(1)}('{alvo}') fora do laço '{alvo}'.")

    def _ordem(self, no, cadeia, alvo):
        for passo in reversed(cadeia):
            if alvo == passo.nome:
                return
            if alvo in passo.nivel:
                if alvo not in self._ancestrais(passo.nome, passo.nivel):
                    self.add("PA007", no.caminho, f"Usa a saída de '{alvo}', mas '{passo.nome}' não depende dela em runAfter.")
                return

    # ---------- robustez
    def tratamento_de_erro(self):
        estados = {"Failed", "TimedOut"}
        catches = [n for n in self.nos if any(
            estados & set(v or []) for v in (n.acao.get("runAfter") or {}).values())]
        if not catches and self.nos:
            self.add("PA101", "fluxo")
        if self.f.propriedades.get("flowFailureAlertSubscribed") is False:
            self.add("PA102", "fluxo", "flowFailureAlertSubscribed=false"
                     + (" e sem tratamento de erro: uma falha pode passar sem ninguém notar." if not catches else "."))
        if catches and not any(n.tipo == "Terminate" for n in self.nos):
            self.add("PA115", catches[0].caminho)
        for no in self.nos:
            inputs = no.acao.get("inputs")
            if isinstance(inputs, dict) and isinstance(inputs.get("retryPolicy"), dict) \
                    and str(inputs["retryPolicy"].get("type", "")).lower() == "none":
                self.add("PA103", no.caminho)

    def conversoes(self):
        for no in self.nos:
            por_campo = collections.Counter()
            for caminho, s in fc.textos_da_acao(no.acao):
                if fc.eh_expressao(s) and CONVERSAO.search(s) and not PROTECAO.search(s):
                    cols = fc.RE_COLUNA_ITEM.findall(s) + [c for _, c in fc.RE_COLUNA_ITEMS.findall(s)]
                    por_campo.update(cols or [caminho.rsplit("/", 1)[-1]])
            if por_campo:
                campos = ", ".join(f"'{fc.decodificar_nome_sp(c)}'" for c in sorted(por_campo))
                self.add("PA104", no.caminho, f"Valor vazio ou não numérico em {campos} faz a ação falhar, e com ela toda a execução.")

    def lacos(self):
        envios_sem_guarda = set()
        for no in self.nos:
            if no.tipo == "Until" and not (no.acao.get("limit") or {}):
                self.add("PA114", no.caminho)
            if no.tipo != "Foreach":
                continue
            if any(p.tipo == "Foreach" for p in no.pais):
                self.add("PA113", no.caminho)
            dentro = [n for n in self.nos if no in n.pais]
            paralelo = ((no.acao.get("runtimeConfiguration") or {}).get("concurrency") or {}).get("repetitions", 1)
            if paralelo and paralelo > 1:
                muda = [n.nome for n in dentro if n.tipo in ("SetVariable", "IncrementVariable", "DecrementVariable", "AppendToArrayVariable", "AppendToStringVariable")]
                if muda:
                    self.add("PA112", no.caminho, f"Concorrência {paralelo} com variável alterada em: {', '.join(muda)}.")
            for n in dentro:
                if fc.eh_envio(n.acao) and n.caminho not in envios_sem_guarda \
                        and not any(p.tipo == "If" and no in p.pais for p in n.pais):
                    envios_sem_guarda.add(n.caminho)
                    self.add("PA105", n.caminho)
            if any(fc.eh_efeito_colateral(n.acao) for n in dentro):
                self._consulta_vazia(no)

    def _consulta_vazia(self, no):
        expr = no.acao.get("foreach")
        if not isinstance(expr, str):
            return
        por_nome = {n.nome: n for n in self.nos}
        for alvo in fc.refs_da_expressao(expr):
            origem = por_nome.get(alvo)
            if origem is None or not (fc.eh_leitura(origem.acao) or origem.tipo == "Query"):
                continue
            tratado = any(
                n.tipo == "If" and alvo in json.dumps(n.acao.get("expression", ""), ensure_ascii=False)
                and re.search(r"\b(length|empty)\b", json.dumps(n.acao.get("expression", "")))
                for n in self.nos)
            if not tratado:
                self.add("PA106", no.caminho, f"Se '{alvo}' voltar vazia, o laço não roda, o fluxo termina com sucesso e nada é enviado.")

    def dados_de_entrada(self):
        colunas = set()
        for no in self.nos:
            for _, s in fc.textos_da_acao(no.acao):
                colunas.update(fc.RE_COLUNA_ITEM.findall(s))
                colunas.update(c for _, c in fc.RE_COLUNA_ITEMS.findall(s))
        for no in self.nos:
            params = fc.parametros(no.acao)
            for chave in ("$filter", "filter"):
                valor = params.get(chave)
                if isinstance(valor, str) and fc.eh_expressao(valor) and "replace(" not in valor:
                    self.add("PA107", no.caminho, "Um valor com apóstrofo (ex.: D'ÁGUA) quebra o filtro.")
            if fc.conector(no.acao) == "excelonlinebusiness" and fc.host(no.acao).get("operationId") == "GetItems":
                pag = ((no.acao.get("runtimeConfiguration") or {}).get("paginationPolicy") or {}).get("minimumItemCount")
                if not pag:
                    self.add("PA108", no.caminho, "Sem paginação, a ação devolve até 256 linhas e o restante é ignorado em silêncio.")
                datas = sorted(c for c in colunas if NOME_DATA.search(c))
                if "dateTimeFormat" not in params and datas:
                    self.add("PA109", no.caminho, f"Coluna(s) {', '.join(repr(d) for d in datas)}: confira se chegam como data ou número de série.")

    def gatilho(self):
        for nome, g in self.f.gatilhos.items():
            tipo = g.get("type", "")
            if tipo == "Recurrence":
                rec = g.get("recurrence") or {}
                inicio, zona = str(rec.get("startTime", "")), rec.get("timeZone")
                if inicio.upper().endswith("Z") and zona:
                    extra = ""
                    m = re.search(r"T(\d{2}):(\d{2})", inicio)
                    if m and zona in ZONAS:
                        cidade, desloc = ZONAS[zona]
                        extra = f" Se o Z prevalecer, dispara às {(int(m.group(1)) + desloc) % 24:02d}:{m.group(2)} em {cidade}; se o fuso prevalecer, às {m.group(1)}:{m.group(2)}."
                    self.add("PA110", nome, f"startTime '{inicio}' com timeZone '{zona}'.{extra} Doc. do Logic Apps; confirme na execução real.")
                if rec.get("frequency") == "Month":
                    self.add("PA111", nome)
            elif tipo in ("OpenApiConnectionWebhook", "OpenApiConnection", "ApiConnection", "ApiConnectionWebhook") and not g.get("conditions"):
                self.add("PA116", nome)
            if tipo.startswith("ApiConnection"):
                self.add("PA208", nome)

    # ---------- segurança e governança
    def seguranca(self):
        dominios = collections.Counter()
        internos = {d.lower() for d in self.cfg.get("dominios_internos", [])}
        externos = set()
        com_auth = 0
        for no in self.nos:
            for _, s in fc.textos_da_acao(no.acao):
                m = SEGREDO.search(s)
                if m:
                    self.add("PA203", no.caminho, f"Padrão suspeito: {m.group(1)[:12]}…")
            params = fc.parametros(no.acao)
            for chave, valor in params.items():
                if isinstance(valor, str):
                    for email in fc.RE_EMAIL.findall(valor):
                        dom = email.rsplit("@", 1)[1].lower()
                        dominios[dom] += 1
                        if internos and not any(dom == d or dom.endswith("." + d) for d in internos):
                            externos.add(email.lower())
            fixos = sorted(k for k, v in params.items() if k.lower() in CHAVES_RECURSO and isinstance(v, str) and v and not fc.eh_expressao(v))
            if fixos:
                self.add("PA202", no.caminho, "Fixos: " + ", ".join(fixos) + ".")
            for chave in ("emailMessage/To", "body/To", "To"):
                valor = params.get(chave)
                if isinstance(valor, str) and fc.eh_expressao(valor) and DADO_DINAMICO.search(valor) and not PROTECAO.search(valor):
                    self.add("PA117", no.caminho, "Campo Para vem da fonte, sem proteção: um valor vazio ou inválido pode fazer o envio falhar ou reduzir os destinatários.")
            inputs = no.acao.get("inputs") if isinstance(no.acao.get("inputs"), dict) else {}
            if no.tipo == "Http":
                cabecalhos = {str(k).lower() for k in (inputs.get("headers") or {})}
                if (inputs.get("authentication") or "authorization" in cabecalhos) and not (no.acao.get("runtimeConfiguration") or {}).get("secureData"):
                    self.add("PA204", no.caminho)
            if no.tipo in ("ApiConnection", "ApiConnectionWebhook"):
                self.add("PA208", no.caminho)
            if no.tipo.startswith("OpenApiConnection") and "authentication" in inputs:
                com_auth += 1
        if com_auth:
            self.add("PA210", "fluxo", f"{com_auth} ação(ões) com authentication (normal em exportação).")
        if dominios:
            total = sum(dominios.values())
            resumo = ", ".join(f"{d} ({n})" for d, n in sorted(dominios.items()))
            self.add("PA201", "fluxo", f"{total} endereço(s) fixo(s). Domínios: {resumo}.")
        if externos:
            self.add("PA209", "fluxo", f"{len(externos)} endereço(s) fora de {', '.join(sorted(internos))}.")
        for nome, ref in self.f.conexoes.items():
            if isinstance(ref, dict) and str(ref.get("source", "")).lower() == "invoker":
                self.add("PA207", nome)
        self._contas()

    def _contas(self):
        contas = set()
        for r in (self.f.manifesto.get("resources") or {}).values():
            if isinstance(r, dict) and r.get("type") == "Microsoft.PowerApps/apis/connections":
                nome = (r.get("details") or {}).get("displayName")
                if nome:
                    contas.add(nome.lower())
        if len(contas) == 1:
            self.add("PA205", "pacote", "Se o proprietário sair da empresa, o fluxo cai para o perfil Low, e as conexões dessa conta precisarão ser refeitas.")
        for no in self.nos:
            caixa = fc.parametros(no.acao).get("emailMessage/MailboxAddress")
            if isinstance(caixa, str) and caixa.lower() in contas:
                self.add("PA206", no.caminho)

    # ---------- manutenção
    def manutencao(self):
        padrao = [n.nome for n in self.nos if NOMES_PADRAO.match(n.nome)]
        if padrao:
            self.add("PA301", "fluxo", f"{len(padrao)} de {len(self.nos)}: " + ", ".join(padrao) + ".")
        raiz = list(self.f.acoes)
        if len(raiz) > 20 and not any(n.tipo == "Scope" for n in self.nos):
            self.add("PA302", "raiz", f"{len(raiz)} ações no nível principal.")
        estilo = False
        for no in self.nos:
            for _, s in fc.textos_da_acao(no.acao):
                estilo = estilo or "<style" in s.lower()
            if fc.eh_envio(no.acao):
                params = fc.parametros(no.acao)
                corpo = " ".join(str(v) for k, v in params.items() if k.lower().endswith(("body", "subject", "message")))
                texto = re.sub(r"<[^>]+>", " ", corpo)
                achados = sorted({re.sub(r"\s+", " ", m.group(1)).lower() for m in PRAZO_TEXTO.finditer(texto)})
                if achados:
                    self.add("PA304", no.caminho, "Citados: " + ", ".join(achados) + ". O fluxo aplica essas regras, ou a fonte já vem filtrada?")
        if estilo:
            self.add("PA303", "fluxo")


def revisar(fluxo, config=None):
    return Revisao(fluxo, config).rodar()


def contar(achados):
    c = collections.Counter(a.nivel for a in achados)
    return c["ERRO"], c["AVISO"], c["INFO"]


def relatorio_md(fluxo, achados):
    e, a, i = contar(achados)
    linhas = [f"# Revisão estática — {fluxo.nome}", "",
              f"**Resultado:** {e} ERRO · {a} AVISO · {i} INFO", "",
              "> Revisão da definição, sem acesso ao serviço. Não prova que o fluxo roda: execução, licença, conexões e DLP são validados nas fases de teste e publicação.", ""]
    for nivel in ("ERRO", "AVISO", "INFO"):
        grupo = [x for x in achados if x.nivel == nivel]
        if not grupo:
            continue
        linhas += [f"## {nivel} ({len(grupo)})", "", "| Regra | Onde | O que acontece | Como corrigir |", "|---|---|---|---|"]
        for x in grupo:
            cel = lambda t: t.replace("|", "\\|").replace("\n", " ")
            linhas.append(f"| {x.id} | {cel(x.local)} | {cel(x.mensagem)} | {cel(x.correcao)} |")
        linhas.append("")
    fontes = sorted({x.fonte for x in achados if x.fonte.startswith("http")})
    if fontes:
        linhas += ["## Fontes", ""] + [f"- {u}" for u in fontes] + [""]
    return "\n".join(linhas)


def imprimir_regras():
    for rid, (nivel, titulo, correcao, fonte) in sorted(REGRAS.items()):
        print(f"{rid} [{nivel:5}] {titulo}\n       corrigir: {correcao}\n       fonte: {FONTE[fonte]}")


def main():
    fc.preparar_console()
    ap = argparse.ArgumentParser(description="Revisão estática de fluxos do Power Automate.")
    ap.add_argument("entrada", nargs="?")
    ap.add_argument("--config")
    ap.add_argument("--md")
    ap.add_argument("--json", dest="saida_json")
    ap.add_argument("--estrito", action="store_true")
    ap.add_argument("--regras", action="store_true")
    a = ap.parse_args()
    if a.regras:
        imprimir_regras()
        return 0
    if not a.entrada:
        ap.error("informe o pacote, a pasta ou a definition.json")
    try:
        config = json.loads(pathlib.Path(a.config).read_text(encoding="utf-8-sig")) if a.config else {}
        fluxos = fc.carregar_todos(a.entrada)
    except (fc.ErroFluxo, OSError, ValueError) as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2
    codigo, md, dados = 0, [], []
    for fluxo in fluxos:
        achados = revisar(fluxo, config)
        e, av, i = contar(achados)
        print(f"\n{fluxo.nome}: {e} ERRO · {av} AVISO · {i} INFO")
        for x in achados:
            print(f"  [{x.nivel:5}] {x.id} {x.local}\n          {x.mensagem}")
        if e:
            codigo = 2
        elif av and a.estrito:
            codigo = max(codigo, 1)
        md.append(relatorio_md(fluxo, achados))
        dados.append({"fluxo": fluxo.nome, "achados": [dataclasses.asdict(x) for x in achados]})
    if a.md:
        pathlib.Path(a.md).write_text("\n".join(md), encoding="utf-8", newline="\n")
    if a.saida_json:
        pathlib.Path(a.saida_json).write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    return codigo


if __name__ == "__main__":
    sys.exit(main())
