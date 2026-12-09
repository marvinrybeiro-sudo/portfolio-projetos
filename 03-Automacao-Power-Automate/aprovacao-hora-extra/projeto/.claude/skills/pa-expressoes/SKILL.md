---
name: pa-expressoes
description: Expressões do Power Automate — proteção contra vazio, conversões, datas e fuso, formatos pt-BR, união, filtros OData e erros comuns. Usar ao escrever ou corrigir qualquer expressão, ou quando houver erro ExpressionEvaluationFailed ou InvalidTemplate.
---

# Expressões

Referência oficial (vale para Logic Apps e Power Automate): https://learn.microsoft.com/azure/logic-apps/expression-functions-reference

## Forma

- Expressão inteira: `@concat('a', 'b')`. Dentro de texto: `Olá @{item()?['Nome']}`.
- Use `?[...]` para não falhar em campo ausente.
- Apóstrofo em texto literal é dobrado: `'D''ÁGUA'`.
- Máximo de 3.031 caracteres por expressão.

## Vazio

`coalesce` devolve o primeiro valor **não nulo**. Texto vazio, lista vazia e objeto vazio **não são nulos**: `coalesce('', 'x')` devolve `''`. Em célula do Excel, que pode chegar vazia como texto, prefira `empty`:

```
@if(empty(item()?['VALOR']), '—', formatNumber(float(item()?['VALOR']), 'N2', 'pt-BR'))
```

`float('')` falha. Dentro de `Select`, uma falha derruba a ação e tudo que vem depois.

## Datas e fuso

- `utcNow()` é UTC. Local: `convertFromUtc(utcNow(), 'E. South America Standard Time', 'dd/MM/yyyy')`.
- Excel: confira se a coluna chega como número de série ou como data. Com número de série: `addDays('1899-12-30', int(item()?['DATA']), 'dd/MM/yyyy')`. *(padrão conhecido; confira o resultado em uma execução)*
- Formato ISO 8601 no parâmetro `dateTimeFormat` da ação evita a conversão. *(a documentação do conector cita o parâmetro, sem listar valores; confira na exportação)*

## Números pt-BR

```
@concat('R$ ', formatNumber(float(item()?['VALOR']), 'N2', 'pt-BR'))
```

## Listas

| Objetivo | Expressão |
|---|---|
| Valores únicos | `@union(body('Select'), body('Select'))` |
| Quantidade | `@length(body('Filtrar'))` |
| Primeiro | `@first(outputs('Buscar')?['body/value'])` |
| Juntar textos | `@join(body('Select_emails'), ';')` |

`union` compara o valor exato: `'Área A'` e `'Área A '` viram dois. Limpe com `trim` antes.

## Filtro OData

```
@concat('COLUNA eq ''', replace(string(variables('valor')), '''', ''''''), '''')
```

Sem o `replace`, um valor com apóstrofo quebra o filtro. No SharePoint, nomes de coluna no filtro são os internos (`E_x002d_MAIL...`): confira numa execução.

## Condição

- `greater`, `equals`, `and`, `or`, `not`, `empty`.
- Não assuma se `equals` diferencia maiúsculas: a referência lida não afirma. Normalize com `toLower` quando importar, e teste.

## Falhas típicas

| Sintoma | Causa | Correção |
|---|---|---|
| `InvalidTemplate`, `ExpressionEvaluationFailed` | Nulo ou tipo errado | Veja a entrada da ação; proteja com `empty`/`coalesce` |
| Funciona até um mês falhar | Dado novo vazio | Contrato de dados + proteção |
| `items('X')` inválido | Fora do laço X | PA003 |
| Data como `46000` | Número de série | Ver acima |
