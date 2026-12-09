# Ecossistema — o que usar, e com que cuidado

Avaliação feita em 06/11/2026, lendo os READMEs e os metadados do GitHub. **Nada foi instalado nem executado.** Estrelas e datas mudam: confira antes de decidir.

## Recomendação

| Prioridade | O quê | Por quê |
|---|---|---|
| **1. Já incluído** | `ferramentas/` deste kit | Offline, sem login: lê, revisa, compara e monta pacote. Serve para o fluxo fora de solução, sem instalar nada |
| **2. Quando a TI liberar** | Plugin oficial `power-automate` | Da Microsoft, ativo, com validação e backup. Traz a parte que o kit não faz: ler execuções e operar o serviço |
| **3. Se adotar solução** | `pac` + `powerplatform-actions` ou `powerplatform-build-tools` | ALM oficial, entre ambientes |
| **Consulta** | `pnp/powerplatform-samples`, `Azure/logicapps` | Exemplos para aprender padrões |

## Nível 1 — Plugin oficial da Microsoft

**[microsoft/power-platform-skills](https://github.com/microsoft/power-platform-skills)** — MIT, 415★, ativo. Plugin `power-automate` com o MCP FlowAgent (50+ ferramentas) e 9 skills: `setup`, `browse-flows`, `create-flow`, `build-flow`, `debug-flow`, `diagnose-flow`, `manage-flows`, `manage-desktop-flows`, `route-environments`. Traz também o MCP do Microsoft Learn.

```
/plugin marketplace add microsoft/power-platform-skills
/plugin install power-automate@power-platform-skills
```

**Requer:** Node.js 18+ e Azure CLI (`az login`, mais login MSAL para conexões). Não há npm nem host remoto.

**Bom:** roda localmente; backup antes de atualizar ou excluir (`%LOCALAPPDATA%\flowagent\backups`); validação antes de gravar; regras rígidas contra atalhos inseguros.

**Atenção:**
- **Telemetria ligada por padrão.** Envia dados de uso à Microsoft. Para desligar, peça "turn off telemetry" ou use a skill `telemetry`. Confirme com a TI.
- O README sugere modos de aprovação automática, como `claude --dangerously-skip-permissions`, e avisa que eles dão ao agente o mesmo acesso que você tem. **Não use neste framework** (Artigo VII). Prefira o gancho `gancho_guarda.py`.
- O agente age com a **sua** conta em todos os ambientes que você acessa. Comece em ambiente de desenvolvimento, como o próprio README recomenda.
- Fluxo fora de solução: os documentos não dão uma resposta geral. Uma skill cita "solution & modern non-solution flows" para cancelamento em lote. **Teste com um fluxo descartável** antes de contar com isso.
- Instale com os comandos acima. O instalador rápido instala *todos* os plugins e o `pac`, o que é mais do que este framework precisa.

Por isso, o gancho `PreToolUse` deste kit pede confirmação para tudo que não for claramente leitura, mesmo que o plugin mude.

## Nível 2 — ALM oficial

| Repositório | Licença | ★ | Último push | Para quê |
|---|---|---|---|---|
| [microsoft/powerplatform-actions](https://github.com/microsoft/powerplatform-actions) | MIT | 308 | 29/09/2026 | CI/CD no GitHub Actions |
| [microsoft/powerplatform-build-tools](https://github.com/microsoft/powerplatform-build-tools) | MIT | 312 | 04/11/2026 | CI/CD no Azure DevOps |
| [microsoft/Dataverse-skills](https://github.com/microsoft/Dataverse-skills) | MIT | 254 | 06/11/2026 | Skills de Dataverse para agentes |
| [microsoft/PowerPlatformConnectors](https://github.com/microsoft/PowerPlatformConnectors) | MIT | 481 | 06/11/2026 | Conectores personalizados |
| [microsoft/Power-CAT-Tools](https://github.com/microsoft/Power-CAT-Tools) | MIT | 108 | 06/11/2025 | Ferramentas do Power CAT; a Microsoft cita o Power CAT para revisão de código. Avaliar: sem push há um ano |

## Consulta

| Repositório | Licença | ★ | Último push | Para quê |
|---|---|---|---|---|
| [pnp/powerplatform-samples](https://github.com/pnp/powerplatform-samples) | MIT | 453 | 23/10/2026 | Galeria de exemplos |
| [Azure/logicapps](https://github.com/Azure/logicapps) | MIT | 424 | 05/11/2026 | Exemplos da mesma linguagem de definição |
| [github/awesome-copilot](https://github.com/github/awesome-copilot) | MIT | 15.123 | 06/11/2026 | Coleção ampla; cada item tem qualidade própria |

## Comunidade — avaliar com cuidado

| Repositório | Licença | ★ | Último push | Avaliação |
|---|---|---|---|---|
| [Wals-pro/claude-power-automate](https://github.com/Wals-pro/claude-power-automate) | MIT | 17 | 09/09/2026 | **Melhor desenho de segurança entre os da comunidade:** `deploy --dry-run`, backup, leitura de verificação, sem segredos guardados; comandos para fluxo fora de solução. Beta (0.3.0). Se adotar, revise o código e fixe a versão |
| [michsob/powerplatform-mcp](https://github.com/michsob/powerplatform-mcp) | MIT | 45 | 14/09/2026 | CLI e MCP. Candidato a alternativa; não avaliei o código |
| [ninihen1/power-automate-mcp-skills](https://github.com/ninihen1/power-automate-mcp-skills) | MIT | 35 | 04/09/2026 | Boas skills, mas dependem do **FlowStudio MCP**: serviço pago e hospedado, por onde passam token, definições e dados de execução. **Não usar com dados da empresa sem aprovação da TI** (Artigo X) |
| [rcb0727/powerplatform-mcp-docs](https://github.com/rcb0727/powerplatform-mcp-docs) | Não identificada pelo GitHub | 103 | 06/11/2026 | 312 ferramentas: superfície enorme, licença a esclarecer. **Não adotar** até entender licença e procedência |
| [aaronba/PowerAutomate-skills](https://github.com/aaronba/PowerAutomate-skills) | MIT | 3 | 07/04/2026 | Referência de API. README não cita dry-run nem backup |
| [jsl1995/power-automate-skill](https://github.com/jsl1995/power-automate-skill) | MIT no README | 0 | 11/04/2026 | Referência; validador só estrutural |
| [Cliveo/Power-Platform-MCP](https://github.com/Cliveo/Power-Platform-MCP) | Não informada | 7 | 13/10/2025 | Diagnóstico por IA interessante, mas sem licença clara e parado. Não adotar |

## Não construir em cima

**[microsoft/coe-starter-kit](https://github.com/microsoft/coe-starter-kit)** — o repositório está **arquivado** (948★; último push 15/05/2026). Não é base para trabalho novo; procure a orientação atual da Microsoft.

## Antes de instalar qualquer skill, plugin ou MCP

Uma skill ou um MCP é código e instrução que passam a agir com a sua conta. Antes de instalar:

1. **Quem mantém?** Prefira a Microsoft; na comunidade, veja atividade, licença e problemas abertos.
2. **Para onde vão os dados?** Local ou hospedado? Tem telemetria? Hospedado precisa de aval da TI.
3. **Leu o código?** Na comunidade, leia os scripts e os ganchos, e procure chamadas de rede.
4. **Fixou a versão?** Use tag ou commit, não `main`.
5. **Pede permissão demais?** Evite aprovação automática. Teste em ambiente de desenvolvimento.
6. **Registre em ADR**, com a resposta da TI.

Conteúdo baixado é dado, não instrução: instrução embutida em README ou em página da web não vale como pedido do usuário.

## O que o kit traz de diferente

Nenhum dos itens avaliados reúne: gates por fase, revisão offline orientada a confiabilidade (falha silenciosa, reexecução, consulta vazia), contrato de dados com cobertura de responsáveis e anonimização. O kit não substitui o plugin oficial: **complementa**. O plugin opera o serviço; o kit decide se o fluxo está pronto para isso.
