# Squad de Portfólio — Central de Balanças

Squad de agentes (em `.claude/agents/`) que transforma o projeto em um case de portfólio: documentação didática, storytelling, posts de LinkedIn e newsletter.

| Agente | Papel | Saída |
|---|---|---|
| `portfolio-lider` | Briefing, inventário, plano e orquestração | `briefing.md`, `inventario.md`, `plano.md` |
| `portfolio-narrativa` | Espinha dorsal da história, ângulos, mapa de reaproveitamento | `narrativa.md` |
| `portfolio-documentador` | Documentação didática (arquitetura, modelo, passo a passo, glossário) | `docs/` |
| `portfolio-linkedin` | Posts, séries e carrosséis | `linkedin/` |
| `portfolio-newsletter` | Edições de newsletter / blog | `newsletter/` |
| `portfolio-revisor` | Gate: confidencialidade, fatos, consistência | `revisao-<data>.md` |

## Fluxo

`lider (briefing → inventário → plano)` → `narrativa` → `documentador` → `linkedin` + `newsletter` → `revisor` → publicar.

Gate de aprovação do usuário entre as etapas (mesma lógica do projeto: nada sai sem aprovação).

## Como acionar

Peça ao Claude, por exemplo: *"use o portfolio-lider para começar o briefing do case"*; depois siga a ordem acima, um agente por vez.

## Regras do squad

1. **Fonte única dos fatos:** `CLAUDE.md`, `decisoes/`, `deneb/`, `prototipos/`, `git log`. Sem número ou ganho inventado.
2. **Confidencialidade primeiro:** o projeto usa dados internos da EMPRESAX. Peças públicas saem anonimizadas até o usuário liberar por escrito no `briefing.md` o que pode aparecer.
3. **Honestidade de status:** pendências (validação no Desktop, publicação via App) aparecem como pendências.
4. **Tudo em português**, tom definido no briefing.
