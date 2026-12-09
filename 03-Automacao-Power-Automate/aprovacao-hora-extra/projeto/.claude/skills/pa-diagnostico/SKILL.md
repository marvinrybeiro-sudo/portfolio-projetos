---
name: pa-diagnostico
description: Diagnóstico de execuções do Power Automate — como investigar falha, sucesso sem efeito, e-mail duplicado ou ausente, throttling, conexão quebrada, e o que cada erro comum significa. Usar quando um fluxo falhar, parar ou se comportar diferente do esperado.
---

# Diagnóstico

## Ordem

1. Qual execução? Evidência primeiro: sem execução, diga "sem evidência".
2. Primeira ação que falhou, e **suas entradas**: a causa costuma estar na ação anterior.
3. Falhas recentes têm padrão? (toda execução, só alguns itens, mesmo horário)
4. O que mudou? (`flowdiff`, `contrato.py verificar`, conexão, senha, permissão, licença)

## Por sintoma

| Sintoma | Olhe primeiro | Causas prováveis |
|---|---|---|
| Sucesso, mas ninguém recebeu | Laço com 0 repetições; `Obter itens` vazio | Filtro sem resultado; espaço na chave; responsável não cadastrado |
| Alguns grupos não receberam | Cobertura (`contrato.py`) | Grupo sem linha na lista; nome diferente |
| Pessoa recebeu duas vezes | Execuções e repetições | Reenvio; duas linhas para o grupo; 504 com repetição |
| Linhas faltando | Paginação | Sem paginação (256), ou limite do perfil |
| Falhou de repente em `Select` | Linha com valor novo | Vazio ou texto em conversão (PA104) |
| Data como número | Saída do Excel | Série; defina `dateTimeFormat` |
| Horário errado | `startTime`, `timeZone`, execução real | `Z` no início (PA110) |
| Fluxo desligou sozinho | Notificações | 14 dias falhando; 90 dias sem acionamento; throttling |

## Por erro

| Erro | Significado | Correção |
|---|---|---|
| `ExpressionEvaluationFailed`, `InvalidTemplate` | Expressão com nulo ou tipo errado | Veja a entrada; proteja |
| 401/403, `ConnectionNotFound`, `AuthorizationFailed` | Conexão expirada ou sem permissão | Refazer conexão; conferir acesso |
| 429 | Limite do conector | Reduzir paralelismo, retry, menos chamadas |
| 502 no Excel | Arquivo somente leitura ou indisponível | Conferir arquivo; retry |
| Arquivo bloqueado | Até 6 min após o uso pelo conector, ou aberto em edição | Agendar longe de uso; retry |
| 504 | Tempo esgotado | Em envio, verifique duplicidade antes de reenviar |
| `ActionTimedOut` | Ação passou do limite | Retry; dividir |
| `WorkflowRunActionInputsInvalidProperty` | `authentication` em ação | Remover na criação por API |
| `InvokerConnectionOverrideFailed` | Conexão em `Invoker` | Usar `Embedded` |
| `500 NullReferenceException` ao salvar | Faltam `$authentication`/`$connections` | Declarar |

Fonte: `references/error-troubleshooting.md` do plugin oficial e páginas dos conectores.

## Antes de reenviar

1. A execução fez algum efeito antes de falhar?
2. Reenviar repete esse efeito?
3. A causa foi corrigida? Se não, vai falhar de novo.

Só reenvie com pedido explícito. Reenvio em lote exige ainda mais cuidado.

## Nível 1

Com o plugin oficial instalado, leia execuções com as ferramentas de leitura. Ações como `resubmit_run` e `cancel_all_runs` passam pelo gancho de confirmação.

## Documentação

- https://learn.microsoft.com/power-automate/fix-flow-failures
- https://learn.microsoft.com/power-automate/limits-and-config
