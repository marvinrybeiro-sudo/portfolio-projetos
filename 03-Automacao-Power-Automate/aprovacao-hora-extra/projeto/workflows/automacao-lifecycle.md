# Ciclo de vida de uma automação

```
(0 Importar) → 1 Discovery → 2 Arquitetura → 3 Dados e regras → 4 Prévia e spec → 5 Construção → 6 Testes → 7 Publicação → 8 Operação
                                                                                                                    ↑                 │
                                                                                                                    └── incidente ────┘
```

Cada seta só é percorrida se o checklist passar. Voltar é normal quando algo muda.

## Fase 0 — Importar e diagnosticar

- **Entrada:** pacote exportado (My flows > Export > Package (.zip)) ou solução.
- **Passos:**
  ```powershell
  python -I ferramentas/pacote.py extrair exports/original.zip fluxos/<nome>/pacote
  python -I ferramentas/flowlint.py fluxos/<nome>/pacote --md qualidade/relatorios/<data>-lint.md
  python -I ferramentas/flowdoc.py fluxos/<nome>/pacote --saida fluxos/<nome>/DOC.md
  python -I ferramentas/contrato.py esqueleto fluxos/<nome>/pacote --saida qualidade/contrato-dados.json
  ```
- **Saída:** o que o fluxo faz hoje, com evidência; achados por severidade; perguntas ao dono do processo.
- **Regra:** não corrigir nada ainda. Sem pedido, o achado é só achado.

## Fase 1 — Discovery

- **Entrada:** pedido informal.
- **Saída:** `automacao-brief`: problema, dono, gatilho, regras, exceções, volume, sucesso, falha.
- **Pergunta-chave:** "o que acontece quando dá errado, e quem precisa saber?"

## Fase 2 — Arquitetura

- **Entrada:** brief aprovado.
- **Saída:** `solution-design`: nível de acesso, solução ou não, conectores (Standard/Premium), licença, DLP, identidade, limites conferidos, desenho do erro, reexecução. ADR para cada decisão com alternativa real.
- **Spike:** se depender de algo incerto (conector, tamanho, permissão, caixa compartilhada), prove num fluxo descartável de teste antes de prometer.

## Fase 3 — Dados e regras

- **Entrada:** fontes do brief.
- **Saída:** `qualidade/contrato-dados.json` e `qualidade/regras/regras.md` com testes.
- **Passos:** copie a amostra para `dados-locais/` e rode `contrato.py verificar`. Trate duplicidade, vazio e cobertura (todo grupo tem responsável?) com o dono dos dados.

## Fase 4 — Prévia e especificação

- **Entrada:** contrato e regras aprovados.
- **Saída:** `previas/<nome>/` aprovada (Artigo V) e `flow-spec`: passos, nomes, expressões críticas, tratamento de erro e padrões de `padroes/`.
- **Regra:** o agente entrega a prévia e **para** até o usuário aprovar.

## Fase 5 — Construção

- **Entrada:** spec e prévia aprovadas.
- **Caminho A — Nível 0:**
  1. Crie o esqueleto no designer, com as conexões, e exporte: conexão nova não entra só pelo JSON.
  2. Edite `fluxos/<nome>/definition.json`. O gancho roda o `flowlint` a cada gravação.
  3. `python -I ferramentas/pacote.py empacotar fluxos/<nome>/pacote saida/<nome>-vN.zip --definicao fluxos/<nome>/definition.json`
  4. O usuário importa em teste, de preferência com **Create as New**.
- **Caminho B — Nível 1:** `validate_flow` e `preflight_flow` antes de `create_flow`/`update_flow`, com confirmação do usuário.
- **Caminho C — Nível 2:** `pac solution export` → `unpack` → editar → `pack` → `check` → `import`.
- **Gate:** zero ERRO; cada AVISO corrigido ou aceito pelo usuário, com motivo.

## Fase 6 — Testes

- **Entrada:** fluxo importado em teste, com destinatários de teste.
- **Saída:** `plano-testes` executado, com evidência (ID da execução, saída, print).
- **Cobertura mínima:** caminho feliz; consulta vazia; valor vazio ou inválido; coluna renomeada; grupo sem responsável; falha forçada (Catch avisa e termina como Failed); reexecução; volume real.
- **Vereditos:** PASS / CONCERNS (ressalva aceita pelo usuário) / FAIL (volta).
- **Limite conhecido:** as saídas simuladas (static results) são documentadas para Logic Apps; não achei documentação equivalente para Power Automate. Por padrão, teste com execução real em ambiente de teste.

## Fase 7 — Publicação

- **Entrada:** PASS ou CONCERNS aceito.
- **Saída:** `plano-publicacao` e `runbook`; coproprietário; conexões conferidas; dono e substituto; plano de volta (pacote anterior guardado).
- **Sequência:** desligar o antigo (se houver) → importar → conferir conexões → primeira execução observada → aviso aos envolvidos. **Cada passo em produção é confirmado pelo usuário.**

## Fase 8 — Operação

- **Saúde:** por decisão do brief, alguém olha o histórico ou recebe resumo; o histórico guarda só 30 dias.
- **Incidente:** `especialista-diagnostico`: evidência → causa → correção mínima → volta à fase certa. Não reexecutar sem ler o Artigo III.
- **Mudou a planilha?** `contrato.py verificar` antes da próxima execução.
- **Risco de desligamento automático:** 14 dias falhando continuamente; 90 dias sem acionamento, salvo licença Premium/capacidade (avisos 30 dias antes). Fluxos de baixa frequência precisam disso no runbook.
