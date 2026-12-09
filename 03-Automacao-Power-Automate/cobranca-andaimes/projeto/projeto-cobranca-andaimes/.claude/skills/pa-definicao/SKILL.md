---
name: pa-definicao
description: Estrutura da definição de um fluxo do Power Automate (definition.json, Workflow Definition Language) e dos pacotes de exportação. Usar ao ler, escrever ou alterar gatilhos, ações, runAfter, escopos, laços, conexões, ou ao montar ou desmontar um pacote .zip ou solução.
---

# Definição de fluxo

## Onde fica

| Origem | Arquivo |
|---|---|
| Pacote fora de solução | `Microsoft.Flow/flows/<id>/definition.json` → `properties.definition` (com `manifest.json`, `apisMap.json`, `connectionsMap.json`) |
| Solução | Pasta de workflows do `pac solution unpack`: confira no seu pacote; a documentação do `pac` não detalha o arquivo |

## Esqueleto

```json
{
  "$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
  "contentVersion": "1.0.0.0",
  "parameters": {
    "$authentication": {"defaultValue": {}, "type": "SecureObject"},
    "$connections": {"defaultValue": {}, "type": "Object"}
  },
  "triggers": {},
  "actions": {}
}
```

Sem esses dois parâmetros, o serviço pode responder `500 NullReferenceException`.

## Ação de conector

```json
{
  "type": "OpenApiConnection",
  "runAfter": {},
  "inputs": {
    "host": {
      "apiId": "/providers/Microsoft.PowerApps/apis/shared_office365",
      "connectionName": "shared_office365",
      "operationId": "SendEmailV2"
    },
    "parameters": {"emailMessage/To": "..."}
  }
}
```

- Parâmetros aninhados usam chave com barra: `emailMessage/To`, não objeto aninhado.
- `connectionName` precisa existir em `properties.connectionReferences`, e no `connectionsMap.json` do pacote.
- O serviço injeta `authentication` ao salvar: exportações trazem esse bloco, mas definição nova enviada por API não deve trazer (`WorkflowRunActionInputsInvalidProperty`).
- Conexão nova não nasce do JSON: crie a ação no designer, exporte e copie.
- Não use `Invoker` para contornar problema de conexão.

## Controle

| Tipo | Campos | Filhos |
|---|---|---|
| `Scope` | — | `actions` |
| `If` | `expression` | `actions`; `else.actions` |
| `Switch` | `expression` | `cases.<nome>.actions`; `default.actions` |
| `Foreach` | `foreach` | `actions`; paralelismo em `runtimeConfiguration.concurrency.repetitions` |
| `Until` | `expression`, `limit` | `actions` |
| `Terminate` | `inputs.runStatus` (`Failed`, `Cancelled`, `Succeeded`), `inputs.runError` | — |

Ações nativas de dados: `Compose`, `Select`, `Query` (Filter array), `Table`.

## runAfter

- `{}` ou ausente: primeira do nível. Cada nível tem seu próprio grafo; só cita irmãos.
- Estados: `Succeeded`, `Failed`, `Skipped`, `TimedOut`.
- Referenciar a saída de uma ação sem depender dela em `runAfter` não garante a ordem (PA007).

## Nomes

Nomes de ação usam `_` no lugar de espaço e aparecem nas expressões: `outputs('Ler_tabela')`. Renomear exige atualizar todas as referências e os `runAfter`. Máximo: 80 caracteres.

## Ferramentas

`flowlint` (regras), `flowdoc` (documento e diagrama), `flowdiff` (mudanças), `pacote` (zip). Todas em `ferramentas/`.

## Fontes

- Plugin oficial: https://github.com/microsoft/power-platform-skills/tree/main/plugins/power-automate (`references/definition-reference.md`)
- Limites: https://learn.microsoft.com/power-automate/limits-and-config
