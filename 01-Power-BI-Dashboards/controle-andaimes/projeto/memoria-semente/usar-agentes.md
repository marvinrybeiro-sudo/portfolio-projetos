---
name: usar-agentes
description: "O usuário quer que toda tarefa pedida seja executada por agentes especializados (Agent tool), escolhendo o agente certo por tipo de tarefa"
metadata:
  node_type: memory
  type: feedback
  originSessionId: <removido>
  modified: 2026-10-22T12:48:19.172Z
---

Sempre delegar a execução do que o usuário pede a agentes (Agent tool), **escolhendo o especialista pelo tipo de tarefa** (definidos em `.claude/agents/`):

- modelagem de dados, Power Query, TMDL, DAX, parâmetros, regras sobre as planilhas → `especialista-dados`
- páginas, visuais, protótipos HTML, Deneb, gerador, menu, animação → `especialista-relatorio`
- crítica/auditoria de design → `especialista-design`
- validação de números/QA → `especialista-qa`
- publicação, App, licença, tenant, atualização agendada → `especialista-governanca`
- pedido novo de escopo incerto → `especialista-discovery`

Tarefa que mistura modelo e visual: um agente de cada (dados primeiro, relatório depois), cada um no seu escopo.

**Why:** pedidos do usuário em 21/10/2026 ("sempre use agents") e 22/10/2026 ("toda vez que for modelagem de dados, chamar o agent de dados, faça isso para todos os agentes").

**How to apply:** no prompt do agente, passar as decisões já tomadas, arquivos, restrições do CLAUDE.md e as regras [[prototipo-antes-do-visual]], [[design-system-empresax-sempre]], [[otimizar-carga-dados]]. Os agentes novos só aparecem como `subagent_type` depois de reiniciar a sessão; até lá usar `fork` ou o agente em andamento, dizendo qual especialista ele representa.
