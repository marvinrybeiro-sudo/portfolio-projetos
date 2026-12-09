# Guia mestre — quando usar o quê

Leia `00-constitution.md` primeiro. Detalhe de cada fase em `workflows/automacao-lifecycle.md`.

## Regra de ativação

"Quero automatizar X", "preciso de um fluxo que…", "dá para mandar um e-mail quando…" → novo ciclo, começando na **Fase 1**, mesmo se o pedido for "ir direto ao fluxo". Explique em uma frase por quê (Artigo I).

Fluxo já existente: comece pela **Fase 0 — Importar e diagnosticar**. Fase já concluída em conversa anterior: siga para a próxima.

## As 8 fases

| # | Fase | Agente | Saída | Gate |
|---|---|---|---|---|
| 0 | Importar e diagnosticar *(fluxo existente)* | `qualidade-lider` | `fluxos/<nome>/definition.json`, `fluxos/<nome>/DOC.md`, relatório do lint | Achados revisados com o usuário |
| 1 | Discovery | `especialista-discovery` | `templates/automacao-brief-tmpl.md` | `checklists/1-discovery.md` |
| 2 | Arquitetura | `especialista-arquiteto` | `templates/solution-design-tmpl.md` + ADR | `checklists/2-arquitetura.md` |
| 3 | Dados e regras | `especialista-dados` | `qualidade/contrato-dados.json`, `qualidade/regras/` | `checklists/3-dados.md` |
| 4 | Prévia e especificação | `especialista-mensagens`, `especialista-fluxo` | `previas/<nome>/`, `templates/flow-spec-tmpl.md` | `checklists/4-especificacao.md` |
| 5 | Construção | `especialista-fluxo` | `fluxos/<nome>/definition.json` | `checklists/5-construcao.md` |
| 6 | Testes | `especialista-qa`, squad `qualidade-*` | `templates/plano-testes-tmpl.md` executado | `checklists/6-testes.md` |
| 7 | Publicação | `especialista-governanca` | `templates/plano-publicacao-tmpl.md`, `templates/runbook-tmpl.md` | `checklists/7-publicacao.md` |
| 8 | Operação | `especialista-diagnostico` | `qualidade/relatorios/<data>-incidente.md` | Causa com evidência; ação registrada |

## Como conduzir cada fase

1. Delegue ao agente da fase, passando decisões já tomadas, arquivos e restrições.
2. O agente faz as perguntas mínimas e preenche o template.
3. Rode o checklist. Faltou 🔴: diga o que falta.
4. Atualize **uma linha** da tabela de fases no `CLAUDE.md`.
5. Anuncie a transição e espere a confirmação do usuário.

## Três níveis de acesso

Escolha o menor nível que resolve. Registre a decisão no `solution-design`.

| Nível | O que usa | O que o agente faz | Precisa de |
|---|---|---|---|
| **0 — Offline** *(padrão)* | Pacote `.zip` exportado + `ferramentas/` | Analisa, edita a definição e monta o pacote; **o usuário importa** | Python |
| **1 — Conectado** | Plugin oficial `power-automate` (FlowAgent) | Lê execuções e valida; gravação só com confirmação | Node 18+, Azure CLI, aval da TI |
| **2 — ALM** | Solução + `pac` + Pipelines | Pacote, verificação e implantação por ambiente | Dataverse, ambientes, Managed Environment nos destinos |

Avaliação e instalação: `metodologia/ecossistema.md`.

## Decisões da Fase 2

| Pergunta | Se sim | Se não |
|---|---|---|
| Vai para mais de um ambiente, ou precisa de variáveis e conexões trocáveis? | Solução | Fora de solução pode bastar |
| A organização cria em solução por padrão? | Solução: o admin pode bloquear a importação de pacotes fora de solução | — |
| Mais de 500 ações, ou partes reaproveitadas? | Fluxos filhos | Fluxo único |
| Lista grande ou escrita concorrente? | Dataverse ou SharePoint | Excel pode servir (até 25 MB; 100 chamadas/min por conexão) |
| Gatilho por evento? | Condição de gatilho e filtro | Agendado: decida fuso, fim de semana e feriado |
| Dados saem da empresa? | Confirme DLP e autorização | Registre mesmo assim |

## Quando pular fases

- **Prova de conceito descartável:** pode reduzir as Fases 3 e 7, com decisão explícita e sem dados ou destinatários reais.
- **Ajuste pequeno em fluxo aprovado:** comece na Fase 4 ou 5, mas rode `flowlint`, `flowdiff` e a regressão da Fase 6.
- **Nunca pule** a Fase 6 antes de produção nem a confirmação do Artigo VII.

## Sinais de correção de curso

- Regra nova que não está no brief → confirme com o dono (Artigo VIII).
- E-mail diz uma regra que o fluxo não aplica → reporte; não "conserte" o texto nem a lógica por conta própria.
- `flowdiff` mostra mudança inesperada → alguém editou no designer. Pare e entenda antes de sobrescrever.
- Falha recorrente corrigida só com "Reenviar" → volte à Fase 2 ou 3; a causa é estrutural.
- Fluxo chegando a 300+ ações ou 5+ níveis → volte à Fase 2 e considere fluxos filhos *(sugestão)*.
