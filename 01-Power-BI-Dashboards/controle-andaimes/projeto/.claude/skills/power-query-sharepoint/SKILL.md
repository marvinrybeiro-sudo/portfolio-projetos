---
name: power-query-sharepoint
description: Power Query (M) para planilhas e relatórios no SharePoint/OneDrive com atualização no Serviço — SharePoint.Contents × Web.Contents, URL estática, credenciais por site, trava de colunas obrigatórias, normalização de texto/número, List.Buffer em vez de NestedJoin por linha, consulta-base lida uma vez e privacidade. Usar ao criar, corrigir ou acelerar consultas.
---

# Power Query sobre SharePoint

## 1. Escolha do conector
| Situação | Use | Evite |
|---|---|---|
| Planilha numa biblioteca do Teams/SharePoint | `SharePoint.Contents ( "https://contoso.sharepoint.com/teams/SITE", [ApiVersion = 15] )` navegando pelos segmentos da pasta | `SharePoint.Files` (lista o site inteiro → lento) |
| Arquivo em outro site (relatórios exportados) | `Web.Contents` com a **URL completa e literal** do arquivo | base = raiz do tenant + `RelativePath` (falhou com "credencial inválida") |
| Serviço exige fonte estática | URL literal ou base fixa + `RelativePath` | URL montada com parâmetros/concatenação (fonte dinâmica → não atualiza no Serviço) |

Cada **site** diferente = uma credencial (Conta organizacional) no Desktop e no Serviço. Documentar no plano de publicação.

## 2. Navegação por pasta (padrão)
```m
let
    Site   = SharePoint.Contents ( SiteUrl, [ApiVersion = 15] ),
    Segmentos = Text.Split ( Pasta, "/" ),
    ConteudoPasta = List.Accumulate ( Segmentos, Site, (t, s) => t{[Name = s]}[Content] ),
    Arquivo = ConteudoPasta{[Name = NomeArquivo]}[Content],
    Livro  = Excel.Workbook ( Arquivo, true, true )
in  Livro
```

## 3. Trava de colunas obrigatórias
Falhar cedo e com mensagem clara se a planilha mudou:
```m
Faltando = List.Difference ( ColunasObrigatorias, Table.ColumnNames ( Aba ) ),
Checado = if List.IsEmpty ( Faltando ) then Aba
          else error Error.Record ( "ColunasObrigatorias", "Faltam: " & Text.Combine ( Faltando, ", " ) )
```
Coluna **opcional** (ex.: Manutenível): se ausente, criar com valor padrão e uma coluna-sinal ("ColunaX ausente") que alimenta a medida `[Aviso]`.

## 4. Limpeza que sempre precisa
- Texto: `Text.Trim ( Text.Clean ( Text.Replace ( x, "#(00A0)", " " ) ) )` — NBSP vem do Excel.
- Chaves: `Text.Upper` + trim antes de comparar.
- Booleanos vindos de planilha: tratar `0`, `"0"`, `"0,0"`, `"Não"`, `"N"`, `"FALSE"`, `false`, vazio.
- Datas: `Date.From` com `try … otherwise null`; cultura `"pt-BR"` em `Table.TransformColumnTypes`.
- `Table.ReplaceValue` **não** aceita função como valor novo — para preencher a partir de outras colunas use `Table.AddColumn` + remover/renomear.

## 5. Desempenho
- Nada de `Table.NestedJoin` + `Table.RowCount` por linha para validar vínculo: monte `ChavesValidas = List.Buffer ( … )` e use `List.Contains`.
- Arquivo grande lido por várias consultas → **uma consulta-base** sem carga (`WOs_Base`) e as demais referenciam.
- Filtrar linhas e remover colunas **logo depois** de abrir a aba.
- `Table.Buffer` só antes de uso repetido na mesma consulta.
- Calendário dinâmico: da menor data relevante até a maior (+ hoje), não 2020–2030 fixo.

## 6. Privacidade e firewall
Combinar fontes diferentes numa mesma consulta pode gerar `Formula.Firewall`. Separar em consultas de staging e referenciar; níveis de privacidade "Organizacional" para todas as fontes internas.

## 7. Checklist
- [ ] Fonte estática (Serviço atualiza)?  - [ ] Trava de colunas?  - [ ] Arquivo grande lido 1×?
- [ ] Sem `unappliedChanges.json` pendente?  - [ ] Tempo de atualização medido antes/depois?
