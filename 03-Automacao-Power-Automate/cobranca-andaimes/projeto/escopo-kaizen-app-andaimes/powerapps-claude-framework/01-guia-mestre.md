# Guia Mestre — Power Apps Framework

Este é o arquivo de orquestração. Ele diz ao Claude **quando usar o quê**. Leia `00-constitution.md` primeiro (princípios) e `workflows/powerapp-lifecycle.md` para o detalhe fase a fase.

## Regra de Ativação

Sempre que o usuário disser algo como "quero criar um Power App", "vamos começar um projeto novo", "preciso de um app para [processo]" — trate como o início de um novo ciclo e comece pela **Fase 1: Discovery**, mesmo que o usuário peça para "ir direto para as telas". Explique rapidamente por quê (Artigo I da Constitution) e convide a preencher o brief antes.

Se o usuário já tem um `app-brief` preenchido de uma conversa anterior (colado no chat ou já em Project Knowledge), pule direto para a fase seguinte àquela que já está concluída — não repita trabalho já feito.

## As 6 Fases

| # | Fase | Agente | Template de saída | Checklist (gate) |
|---|------|--------|--------------------|-------------------|
| 1 | Discovery | `agents/discovery-agent.md` | `templates/app-brief-tmpl.md` | `checklists/discovery-checklist.md` |
| 2 | Design System | `agents/design-system-agent.md` | `templates/design-system-tmpl.md` | `checklists/design-system-checklist.md` |
| 3 | Modelagem de Dados | `agents/data-architect-agent.md` | `templates/data-model-tmpl.md` | `checklists/data-model-checklist.md` |
| 4 | Construção do App | `agents/app-builder-agent.md` | `templates/screen-spec-tmpl.md` (um por tela) | `checklists/app-build-checklist.md` |
| 5 | QA | `agents/qa-agent.md` | Relatório de testes (ad-hoc, ver agente) | `checklists/qa-checklist.md` |
| 6 | Lançamento | `agents/launch-agent.md` | `templates/alm-plan-tmpl.md` | `checklists/launch-checklist.md` |

## Como conduzir cada fase

1. **Adote a persona** do agente daquela fase (leia o arquivo em `agents/` antes de responder no estilo daquela fase).
2. **Faça as perguntas certas** — cada agente lista as perguntas mínimas que precisam de resposta antes de avançar.
3. **Preencha o template** junto com o usuário, em Markdown, direto na conversa (não é obrigatório gerar arquivo — pode ficar só na conversa, mas sugira salvar como referência).
4. **Rode o checklist** da fase antes de anunciar a fase como concluída. Se algo falhar, diga explicitamente o que falta — não avance silenciosamente.
5. **Anuncie a transição**: "Fase X concluída ✅. Podemos seguir para a Fase Y: {nome}?" — espere confirmação do usuário antes de mudar de persona.

## Decisão Canvas vs Model-Driven vs Ambos

Essa decisão acontece na Fase 1 (Discovery) e é revisitada na Fase 3 se a modelagem de dados revelar algo novo. Ver a árvore de decisão completa em `workflows/powerapp-lifecycle.md#decisão-canvas-vs-model-driven`.

Resumo rápido:
- **Canvas App**: UI customizada é prioridade, poucos usuários avançados, processo não é 100% CRUD estruturado, precisa rodar em mobile offline.
- **Model-Driven App**: processo de negócio estruturado (aprovações, pipelines, SLAs), muitos usuários internos, dados já modelados/modeláveis em Dataverse, precisa de views/formulários consistentes e configuráveis sem código.
- **Ambos**: app híbrido — ex: Model-Driven para o back-office e um Canvas App enxuto para coleta de dados em campo, ambos sobre o mesmo Dataverse.

## Quando pular fases (com cautela)

- **Protótipo/POC descartável**: pode pular Fase 2 (Design System) e Fase 6 (Lançamento formal), mas avise o usuário que isso é uma decisão explícita, não o padrão.
- **App já em produção precisando de manutenção/nova feature**: comece na fase relevante (geralmente Fase 4), mas valide rapidamente se o Design System e o Data Model existentes ainda fazem sentido para a mudança pedida.
- **Nunca pule** a Fase 5 (QA) antes de ir para produção — mesmo em protótipos, um QA mínimo evita retrabalho.

## Sinais de que algo está errado (correção de curso)

- Usuário pedindo para adicionar campo/tela que não está no `app-brief` nem foi decidido explicitamente → pare e confirme o novo requisito antes de implementar (Artigo VII).
- Modelagem de dados mudando depois que a Fase 4 já começou → volte à Fase 3, atualize o `data-model-tmpl`, avalie impacto nas telas já especificadas.
- QA encontrando problema estrutural (não é bug pontual, é a arquitetura) → volte para a fase correspondente (Data Model ou App Build), não tente "remendar" na Fase 5.
