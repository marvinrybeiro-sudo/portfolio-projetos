---
name: pa-padroes
description: Padrões de fluxo confiável no Power Automate — Try/Catch, consulta vazia, reexecução segura, retry, agrupamento, fluxos filhos e paralelismo. Usar ao desenhar ou construir um fluxo, ou ao corrigir PA101, PA103, PA105, PA106 ou PA115.
---

# Padrões

Fragmentos em `padroes/`. Cada um tem `_leia`, e nenhum foi executado no serviço: confira em teste na primeira vez.

## Escolha pelo problema

| Problema | Padrão | Detalhe |
|---|---|---|
| Falha sem ninguém saber | `try-catch.json` | Catch com `Failed` e `TimedOut`, aviso, `Terminate` como Failed |
| Instabilidade passageira | `retry-exponencial.json` | Só em ação segura de repetir |
| Sem resultado, nada acontece | `consulta-vazia.json` | Condição com `length` + alerta |
| Apóstrofo no filtro | `filtro-odata-seguro.json` | `replace` |
| Célula vazia derruba | `conversao-segura.json` | `if(empty(...))` |
| Reenvio duplica | `idempotencia-log.json` | Registra e confere antes |
| Uma mensagem por grupo | `agrupar-por-chave.json` | `Select` + `union` + `Query` |

## Tratamento de erro

- Coloque o processo em um escopo Try; o Catch roda em `Failed` e `TimedOut`. *(Microsoft: https://learn.microsoft.com/power-automate/guidance/coding-guidelines/error-handling)*
- O canal do aviso deve ser independente do que pode ter falhado.
- Termine com `Terminate`/Failed: sem isso, a execução pode aparecer como sucesso.
- Log customizado demais consome ações e piora o desempenho. Registre o essencial.

## Retry

Política exponencial é a preferida da Microsoft. Limites: até 90 tentativas, atraso de 5 s a 1 dia. Padrão: 2 tentativas no perfil Low e 12 nos demais. `none` desliga tudo: use só com motivo.

## Reexecução

Pergunte: "se esta execução rodar duas vezes, o que acontece?". Opções, da mais simples à mais forte:
1. Runbook explica como reexecutar só o que faltou.
2. Log de envios, com chave processo + período + grupo.
3. Fonte marca o item como processado (o fluxo passa a escrever na fonte: decisão do dono).

Atenção: o conector do Outlook pode repetir em caso de 504, e a documentação admite e-mail duplicado.

## Laços

- `Select` e `Query` em vez de `Foreach` quando não há efeito por item: usam menos ações.
- Limites: 1.850 itens no perfil Low e 37.000 nos demais; paralelismo de 1 a 50.
- Variável alterada em laço paralelo é condição de corrida.
- Até 8 níveis de aninhamento.

## Fluxos filhos

Considere se passar de centenas de ações, ou se parte for reaproveitada. Limite: 500 ações por fluxo. Exige fluxo em solução *(confirme no seu ambiente)*.

## Gatilhos

- Evento: use condição e filtro, para não rodar à toa.
- Polling, ao religar, processa o que acumulou; webhook só processa o que vier depois. Considere isso antes de desligar para corrigir.
- Controle de concorrência no gatilho **não se desfaz** sem recriar o gatilho: decida antes.
- Agendado: `startTime` sem `Z` quando houver `timeZone`.
