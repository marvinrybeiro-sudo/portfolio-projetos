# Plano de testes — {nome}

> Fase 6. Executado em teste, com destinatários de teste. Sem evidência = não testado.

**Ambiente:** {…} · **Versão:** `{commit ou pacote}` · **Cópia dos dados:** {data/hora} · **Destinatários de teste:** {…}

| # | Cenário | Como provocar | Esperado | Resultado | Evidência (execução) |
|---|---|---|---|---|---|
| T01 | Caminho feliz | Dados da cópia | Saída = cálculo independente | {✅/❌} | {…} |
| T02 | Consulta vazia | Grupo sem linhas | Responsável avisado | | |
| T03 | Valor vazio | Limpar célula convertida | Conforme spec | | |
| T04 | Valor inválido | Texto em coluna numérica | Conforme spec | | |
| T05 | Coluna renomeada | Renomear em cópia | Detectado | | |
| T06 | Grupo sem responsável | Área sem linha na lista | Aviso; nada perdido | | |
| T07 | Dois responsáveis | Área duplicada na lista | Conforme spec | | |
| T08 | Apóstrofo na chave | Área com `'` | Funciona | | |
| T09 | Falha forçada | Referência inválida em cópia do fluxo | Catch avisa; termina Failed | | |
| T10 | Reexecução | Reenviar execução | Não duplica ou conforme runbook | | |
| T11 | Volume | Maior volume esperado | Sem corte nem throttling | | |
| T12 | Horário | Agendar disparo | Hora local certa | | |

## Conferência independente

Como o resultado esperado foi calculado, sem usar o fluxo: {script, consulta}. `qualidade/referencia-validacao.md`.

## Veredito

**{PASS / CONCERNS / FAIL}** — {motivo}. Ressalvas aceitas por {nome} em {data}: {…}
