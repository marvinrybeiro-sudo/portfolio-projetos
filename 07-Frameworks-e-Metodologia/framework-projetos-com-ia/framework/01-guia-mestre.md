# Guia Mestre — Power BI Framework

Arquivo de orquestração: diz ao Claude **quando usar o quê**. Leia `00-constitution.md` primeiro (princípios) e `workflows/powerbi-lifecycle.md` para o detalhe fase a fase.

## Regra de Ativação

Sempre que o usuário disser algo como "quero criar um dashboard", "preciso acompanhar [métrica/processo] no Power BI", "vamos montar um relatório de [área]" — trate como início de um novo ciclo e comece pela **Fase 1: Discovery**, mesmo que o usuário peça para "ir direto para os gráficos". Explique rapidamente por quê (Artigo I da Constitution) e convide a preencher o brief antes.

Se o usuário já tem um `dashboard-brief` ou modelo de dados de uma conversa anterior, pule direto para a fase seguinte à que já está concluída.

## As 6 Fases

| # | Fase | Agente | Template de saída | Checklist (gate) |
|---|------|--------|--------------------|-------------------|
| 1 | Discovery | `agents/discovery-agent.md` | `templates/dashboard-brief-tmpl.md` | `checklists/discovery-checklist.md` |
| 2 | Modelagem de Dados | `agents/data-modeling-agent.md` | `templates/data-model-tmpl.md` | `checklists/data-model-checklist.md` |
| 3 | Medidas & DAX | `agents/dax-agent.md` | `templates/measures-catalog-tmpl.md` | `checklists/dax-checklist.md` |
| 4 | Design do Relatório | `agents/report-design-agent.md` | `templates/report-spec-tmpl.md` (uma por página) | `checklists/report-design-checklist.md` |
| 5 | QA & Validação | `agents/qa-agent.md` | Relatório de teste (ad-hoc, ver agente) | `checklists/qa-checklist.md` |
| 6 | Governança & Publicação | `agents/governance-agent.md` | `templates/governance-plan-tmpl.md` | `checklists/governance-checklist.md` |

## Como conduzir cada fase

1. **Adote a persona** do agente daquela fase antes de responder no estilo daquela fase.
2. **Faça as perguntas certas** — cada agente lista as perguntas mínimas antes de avançar.
3. **Preencha o template** junto com o usuário, direto na conversa.
4. **Rode o checklist** da fase antes de anunciar a fase como concluída. Se algo falhar, diga explicitamente o que falta.
5. **Anuncie a transição**: "Fase X concluída ✅. Podemos seguir para a Fase Y: {nome}?" — espere confirmação antes de mudar de persona.

## Decisão de Conectividade: Import vs DirectQuery vs Composite

Essa decisão acontece na Fase 2 (Modelagem de Dados). Ver árvore completa em `workflows/powerbi-lifecycle.md#decisão-import-vs-directquery-vs-composite`.

Resumo rápido:
- **Import**: melhor performance (dados em memória/VertiPaq), volume de dados cabe no limite do workspace/licença, dados não precisam ser em tempo real (refresh agendado é suficiente).
- **DirectQuery**: dados precisam estar sempre atuais (near real-time), volume muito grande para import, ou requisito de governança impede cópia dos dados.
- **Composite**: mistura das duas — ex: fatos grandes em DirectQuery, dimensões pequenas em Import (agregações), para equilibrar performance e atualidade.

## Quando pular fases (com cautela)

- **Protótipo/POC descartável para validar uma ideia com stakeholder**: pode simplificar a Fase 4 (Design) e pular a Fase 6 (Governança formal), mas avise que isso é decisão explícita.
- **Novo relatório sobre um modelo de dados já existente e aprovado**: comece na Fase 4 (Design), revalidando rapidamente se as medidas necessárias já existem no `measures-catalog` ou precisam ser criadas (volta pontual à Fase 3).
- **Nunca pule** a Fase 5 (QA) antes de publicar — performance e RLS mal testados custam caro depois de amplamente distribuído.

## Sinais de que algo está errado (correção de curso)

- Usuário pedindo uma métrica nova que não está no `dashboard-brief` nem foi decidida explicitamente → confirme a pergunta de negócio por trás antes de criar a medida (Artigo VIII).
- Modelo de dados mudando depois que a Fase 3/4 já começaram → volte à Fase 2, avalie impacto nas medidas e visuais já especificados.
- QA encontrando dashboard lento por estrutura de modelo (não é uma medida pontual mal escrita) → volte para a Fase 2, não tente "remendar" só na Fase 3.
- Duas medidas com nomes parecidos calculando a "mesma coisa" de formas diferentes → viola Artigo IV, consolide em uma só no `measures-catalog`.

## Etapas do projeto de controle (camada sobre as 6 fases)

As 6 fases acima são o ciclo genérico. Em projetos de controle (Power BI + planilha/SharePoint + Deneb) o trabalho é organizado em **etapas com gate** (0 Organização, 1 Arquitetura, 2 Modelo, 3 Contrato de dados, 4 Spike do visual mais difícil, 5 Demais visuais, 6 Interações e QA, 6b Auditoria de design, 7 Publicação via App), registradas no `CLAUDE.md`. Mapa: Fase 1 → etapa 1; Fase 2 → etapas 0, 2 e 4; Fase 3 → etapa 3; Fase 4 → etapas 4, 5 e 6b; Fase 5 → etapa 6; Fase 6 → etapa 7. Método, regras do usuário e armadilhas: `metodologia/playbook.md` e `metodologia/licoes-tecnicas.md`.

Regras adicionais do usuário que valem em qualquer fase: protótipo HTML aprovado antes de qualquer visual; delegar a agentes por tipo de tarefa (`.claude/agents/`); otimizar a carga de dados; design system sempre, sem redundância.
