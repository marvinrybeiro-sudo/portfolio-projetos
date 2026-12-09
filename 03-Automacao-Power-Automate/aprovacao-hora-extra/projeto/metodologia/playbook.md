# Playbook — como conduzir um projeto de automação

Método adaptado do kit de projeto de controle. Itens *(sugestão)* são recomendações, não decisões do usuário.

## 1. Quem faz o quê

| Tarefa | Agente |
|---|---|
| Pedido novo, escopo incerto | `especialista-discovery` |
| Conector, licença, solução, limites | `especialista-arquiteto` |
| Planilha, lista, contrato, regras | `especialista-dados` |
| Definição, expressões, pacote | `especialista-fluxo` |
| E-mail, cartão, prévia | `especialista-mensagens` |
| Plano e gate de testes | `especialista-qa` |
| Falha em execução | `especialista-diagnostico` |
| Publicação, runbook, coproprietário | `especialista-governanca` |
| Rodada completa de qualidade, diagnóstico de fluxo existente | `qualidade-lider` e squad |
| Git | `especialista-github` |

No prompt: **decisões já tomadas**, arquivos, restrições do `CLAUDE.md`. Tarefa mista: dados primeiro, fluxo depois, um agente de cada. Agente que não pode alterar algo reporta e encaminha.

## 2. Prévia antes do fluxo *(decisão do usuário, adaptada)*

Mesma lógica do "protótipo antes do visual": ver antes de construir. O agente entrega a prévia em `previas/<nome>/` e **para**. Lógica sem saída visível pode avançar. Mudou depois de aprovada? Volta à prévia.

## 3. Definição como fonte da verdade

- `fluxos/<nome>/definition.json` versionado; `fluxos/<nome>/pacote/` guarda o pacote extraído, com manifesto e conexões.
- Fluxo de trabalho: **editar → flowlint → flowdiff → empacotar → usuário importa em teste → testar → exportar de novo → flowdiff**.
- Edição feita no designer é legítima, mas precisa voltar ao repositório: exporte e compare antes de seguir.

## 4. Revisão offline

`flowlint` roda a cada gravação pelo gancho. **ERRO** bloqueia. **AVISO** se corrige ou se aceita com motivo. **INFO** é para ler. Nunca desligue uma regra só para passar: registre o motivo em ADR.

Passar na revisão não prova que o fluxo roda. O que só o serviço prova vai para "Validar no serviço" em `pendencias.md`.

## 5. Referência independente

O resultado do fluxo é comparado com um cálculo feito direto na fonte (`qualidade-reconciliador`). Quando a planilha mudar, recalcule e marque a referência anterior como **superada**.

## 6. Backup por etapa

Antes de mexer: `_backup/AAAA-MM-DD-assunto/` com a definição e o pacote. Registre o nome na linha da fase. Antes de importar em produção, guarde o pacote atual: é o caminho de volta.

## 7. Decisões em ADR

Mudou arquitetura, fonte, regra, conta, destinatário externo, ou aceitou um AVISO relevante? `decisoes/ADR-00N-assunto.md`, com plano B. Quem decide é o usuário.

## 8. Pendências com dono e data

`pendencias.md`: uma linha por pendência. Dependência externa tem dono nomeado e data de cobrança.

## 9. Mantendo o `CLAUDE.md` enxuto *(sugestão)*

Alvo < 15 KB: contexto, regras, uma linha por fase. Histórico, listas e tabelas ficam em arquivos próprios. Pode a cada fim de fase. Quando um arquivo lido a cada sessão incha, vira ruído e custa contexto.

## 10. Aprendizado

Todo incidente ou surpresa vira linha em `licoes-tecnicas.md`, com a confiança marcada. Regra que dá para automatizar vira regra do `flowlint`, com teste. Assim o kit melhora a cada projeto; leve as melhorias de volta à cópia mestra do kit.
