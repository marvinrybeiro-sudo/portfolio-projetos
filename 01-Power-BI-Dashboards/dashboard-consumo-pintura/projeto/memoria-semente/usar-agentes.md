---
name: usar-agentes
description: O usuário quer que toda tarefa pedida seja executada por agentes especializados (Agent tool), escolhendo o agente certo por tipo de tarefa
metadata:
  node_type: memory
  type: feedback
---

Sempre delegar a execução do que o usuário pede a agentes (Agent tool), **escolhendo o especialista pelo tipo de tarefa** (definidos em `.claude/agents/`):

- modelagem de dados, Power Query, TMDL, DAX, parâmetros, regras sobre as planilhas → `especialista-dados`
- páginas, visuais, protótipos HTML, Deneb, gerador, menu, animação → `especialista-relatorio`
- crítica/auditoria de design → `especialista-design`
- validação de números/QA → `especialista-qa` e squad `qualidade-*`
- publicação, App, licença, tenant, atualização agendada → `especialista-governanca`
- pedido novo de escopo incerto → `especialista-discovery`
- versionamento → `especialista-github`; portfólio → squad `portfolio-*`

Tarefa que mistura modelo e visual: um agente de cada (dados primeiro, relatório depois), cada um no seu escopo.

**Why:** pedido explícito do usuário no projeto de origem ("sempre use agents"; "toda vez que for modelagem de dados, chamar o agent de dados, faça isso para todos os agentes").

**How to apply:** no prompt do agente, passar as decisões já tomadas, os arquivos, as restrições do `CLAUDE.md` e as regras [[prototipo-antes-do-visual]], [[design-system-sempre]], [[otimizar-carga-dados]], [[sem-inventar-numeros]]. Agentes novos só aparecem como `subagent_type` depois de reiniciar a sessão; até lá usar `fork` ou o agente em andamento, dizendo qual especialista ele representa.
