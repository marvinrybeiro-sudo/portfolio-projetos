---
name: usar-agentes
description: O usuário quer que as tarefas sejam executadas por agentes especializados, escolhidos pelo tipo de tarefa
metadata:
  type: feedback
---

Delegar a execução a agentes (Agent tool), escolhendo o especialista pelo tipo de tarefa (`.claude/agents/`):

- escopo incerto → `especialista-discovery`
- conectores, licença, desenho → `especialista-arquiteto`
- planilha, contrato, regras → `especialista-dados`
- definição do fluxo, expressões → `especialista-fluxo`
- e-mail, cartão → `especialista-mensagens`
- testes → `especialista-qa` e squad `qualidade-*`
- execução com falha → `especialista-diagnostico`
- publicação → `especialista-governanca`
- versionamento → `especialista-github`

Tarefa mista: dados primeiro, depois fluxo.

**Why:** preferência do usuário herdada do kit de projeto de controle ("sempre use agents").

**How to apply:** no prompt do agente, passar decisões tomadas, arquivos e restrições do `CLAUDE.md`, mais [[nada-muda-sem-confirmacao]], [[sem-inventar-regras]], [[previa-antes-do-fluxo]] e [[falha-visivel]]. Agentes novos só aparecem depois de reiniciar a sessão.
