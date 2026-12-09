# Guia de Implementação — Aba "Retirada de Óleo e Graxa" no Power BI Desktop

> Use isso junto dos 4 documentos de spec (`01` a `04`). A ordem abaixo é a ordem real de construção, não a ordem dos documentos.

## Antes de começar

**Atualização:** a base corrigida (`CONTROLE_DE_RETIRADA_DE_OLEO_NA_CENTRAL_DE_LUBRIFICAÇÃO_2.xlsx`) resolveu quase todos os problemas de qualidade da versão anterior — 901 de 901 linhas válidas (nenhuma sem lubrificante, quantidade ou data), e Área virou um campo controlado. Os scripts abaixo já refletem essa base nova; **use o arquivo `_2`, não o original**.

Restam só 11 linhas com quantidade em formato de texto, todas decimais simples com vírgula (ex: `"11,5"`) — a função abaixo já trata isso automaticamente, não precisa de revisão manual. O arquivo `06-quantidade-para-revisao.csv` desta vez vem vazio.

**Também confirmado pelo arquivo `.pbix` real:** `dAreas` tem só 7 valores (`PRECIPITAÇÃO, MOAGEM, DIGESTÃO, CALCINAÇÃO, UTILIDADES, CLARIFICAÇÃO, NÃO INFORMADA`) — "Porto" não existe nesse domínio, então essas 2 linhas caem em "Não classificado" até você decidir se cria a área nova.

## Passo 0 — Corrigir bug pré-existente: `dCalendario` órfã

Antes de mexer em qualquer coisa nova, vale corrigir isso — o modelo atual tem uma tabela `dCalendario` (calculada via `CALENDAR(2026-01-01, 2027-12-31)`) que **não está relacionada a nada** e não está marcada como Date Table. Isso já deixa a medida `Itens Retirados YTD` (da aba Materiais) quebrada hoje, antes mesmo do nosso trabalho.

1. **Modo Modelo** → arraste `dCalendario[Date]` até `fItensRetirados[DataRetirada]` pra criar a relação que falta (corrige a aba Materiais existente).
2. Clique com o botão direito em `dCalendario` → **Marcar como tabela de datas** → selecione a coluna `Date`.
3. Confirme que `Itens Retirados YTD` passa a calcular certo depois disso (compare o cartão antes/depois).

Isso deixa `dCalendario` pronta pra ser reaproveitada normalmente no Passo 4 abaixo — sem isso, o relacionamento novo com `fRetiradaLubrificante` herdaria o mesmo problema.

---

## Passo 1 — Função auxiliar de limpeza (Power Query)

Boa notícia: na base corrigida, a coluna de quantidade já vem numérica na quase totalidade das linhas. Só sobraram casos simples de decimal com vírgula (ex: `"11,5"`), então a função ficou bem mais simples do que a primeira versão (que precisava extrair números de frases inteiras tipo "Foi utilizado 60 no torpedo" — isso não existe mais nesta base).

No Power BI Desktop: **Página Inicial → Transformar Dados → Nova Consulta → Consulta em Branco**. Cole isto no Editor Avançado e nomeie a consulta como `fnExtrairQuantidade`:

```powerquery-m
// fnExtrairQuantidade: já numérico? retorna direto. Texto com vírgula decimal?
// troca por ponto e converte. Qualquer outra coisa (não deveria mais acontecer
// nesta base) retorna null e a linha cai fora do fato.
(Bruto as any) as nullable number =>
    if Bruto = null then null
    else if Value.Is(Bruto, type number) then Bruto
    else try Number.FromText(Text.Replace(Text.Trim(Text.From(Bruto)), ",", ".")) otherwise null
```

## Passo 2 — Consulta `fRetiradaLubrificante`

Nova Consulta em Branco, Editor Avançado. A fonte agora é o SharePoint, no mesmo padrão de `SharePoint.Files` que as outras consultas do modelo já usam (só que num site diferente — confirmado por você: `SITE-LUBRIFICACAO`, pasta `LUBRIFICAÇÃO`):

```powerquery-m
let
    Fonte = SharePoint.Files("https://contoso.sharepoint.com/teams/SITE-LUBRIFICACAO/", [ApiVersion = 15]),
    #"Linhas Classificadas" = Table.Sort(Fonte,{{"Date modified", Order.Descending}}),
    Arquivo = #"Linhas Classificadas"{[Name="CONTROLE DE RETIRADA DE OLEO NA CENTRAL DE LUBRIFICAÇÃO 2.xlsx",
        #"Folder Path"="https://contoso.sharepoint.com/teams/SITE-LUBRIFICACAO/Shared Documents/LUBRIFICAÇÃO/"]}[Content],
    Origem = Excel.Workbook(Arquivo, null, true),
    Sheet1 = Origem{[Item="Sheet1",Kind="Sheet"]}[Data],
    CabecalhoPromovido = Table.PromoteHeaders(Sheet1, [PromoteAllScalars=true]),

    // seleciona e renomeia só o que interessa — repare que "ÁREA" não tem mais
    // espaço no fim (mudou desde a base original) e temos 2 colunas novas
    ColunasSelecionadas = Table.SelectColumns(CabecalhoPromovido,
        {"Nome ", "TAG DO EQUIPAMENTO", "ÁREA", "LUBRIFICANTE", "QUANTIDADE DE LUBRIFICANTE RETIRADO",
         "DATA DA RETIRADA", "MOTIVO DA RETIRADA", "OBSERVAÇÃO:"}),
    Renomeado = Table.RenameColumns(ColunasSelecionadas, {
        {"Nome ", "NomeRetirante"},
        {"TAG DO EQUIPAMENTO", "TAGBruta"},
        {"ÁREA", "AreaBruta"},
        {"LUBRIFICANTE", "NomeLubrificante"},
        {"QUANTIDADE DE LUBRIFICANTE RETIRADO", "QuantidadeBruta"},
        {"DATA DA RETIRADA", "DataRetirada"},
        {"MOTIVO DA RETIRADA", "MotivoRetirada"},
        {"OBSERVAÇÃO:", "Observacao"}
    }),

    // limpeza
    ComQuantidade = Table.AddColumn(Renomeado, "Quantidade", each fnExtrairQuantidade([QuantidadeBruta]), type nullable number),
    TAGLimpo = Table.TransformColumns(ComQuantidade, {{"TAGBruta", each if _ = null then null else Text.Trim(_), type text}}),
    NomeLimpo = Table.TransformColumns(TAGLimpo, {{"NomeRetirante", Text.Trim, type text}}),

    // Área agora é campo controlado no formulário — confirmado contra o .pbix real,
    // dAreas[NomeArea] só tem estes 7 valores. "PORTO" apareceu na base de óleo mas
    // NÃO existe em dAreas ainda — fica em "Não classificado" até vocês decidirem
    // se criam a área nova ou mapeiam para outra existente.
    ComArea = Table.AddColumn(NomeLimpo, "CodigoArea", each
        let A = Text.Upper(Text.Trim(Text.From([AreaBruta] ?? ""))) in
        if List.Contains({"PRECIPITAÇÃO","CALCINAÇÃO","CLARIFICAÇÃO","UTILIDADES","DIGESTÃO","MOAGEM"}, A)
        then Text.Proper(A)
        else "Não classificado",
        type text),

    // sinaliza registros suspeitos de teste (recomendo excluir antes de publicar)
    ComFlag = Table.AddColumn(ComArea, "RegistroSuspeito", each
        [TAGBruta] <> null and Text.Contains(Text.Upper([TAGBruta]), "TESTE"), type logical),

    // remove linhas sem lubrificante, sem quantidade recuperável, ou sem data
    // (na base corrigida isso não deve remover nada — é um filtro de segurança)
    Filtrado = Table.SelectRows(ComFlag, each
        [NomeLubrificante] <> null and
        [Quantidade] <> null and
        [DataRetirada] <> null),

    TiposFinais = Table.TransformColumnTypes(Filtrado, {
        {"DataRetirada", type date},
        {"Quantidade", type number}
    }),

    ColunasFinais = Table.SelectColumns(TiposFinais,
        {"DataRetirada", "CodigoArea", "NomeRetirante", "TAGBruta", "NomeLubrificante",
         "Quantidade", "MotivoRetirada", "Observacao", "RegistroSuspeito"})
in
    ColunasFinais
```

`MotivoRetirada` e `Observacao` entram como atributos de texto livre no próprio fato (dimensão degenerada) — não viram tabela dimensão à parte porque hoje têm preenchimento baixíssimo (2 de 901 linhas). Se o preenchimento crescer no futuro, `MotivoRetirada` é candidato natural a virar filtro/segmentador — é literalmente o campo que teria o valor **"Vazamento"**, direto relevante pro caso de uso de sinalizar consumo anômalo que já discutimos.

Como a fonte agora é SharePoint, o refresh diário (decidido lá no `dashboard-brief`) funciona de verdade quando publicado no serviço Power BI — sem depender de ninguém reexportar e salvar um arquivo local manualmente. Só falta configurar as credenciais de acesso ao SharePoint uma vez no Gateway/serviço, depois de publicar.

**Erros mais prováveis nesta versão com SharePoint:**

| Erro | Causa provável | Correção |
|---|---|---|
| Pede login/credenciais do SharePoint | Primeira vez acessando essa fonte | Faz login com a conta corporativa quando o Power BI pedir; se não pedir automaticamente, **Início da Consulta → Editar Credenciais** na fonte `SharePoint.Files` |
| `Acesso Negado` / `Forbidden` | Sua conta não tem permissão nessa pasta específica do SharePoint | Confirma com quem administra o site `SITE-LUBRIFICACAO` se você tem acesso de leitura à pasta `LUBRIFICAÇÃO` |
| `A chave não corresponde a nenhuma linha` no passo `Arquivo` | Nome do arquivo ou da pasta não bateu exatamente (acento, maiúscula/minúscula, espaço) | Confere no SharePoint mesmo (não pela URL) o nome exato do arquivo e da pasta, copiando direto da coluna "Nome" |
| Foi rápido demais / trouxe uma pasta em vez do arquivo | `SharePoint.Files` lista tudo do site — se tiver mais de um arquivo com nome parecido, pode pegar o errado | Adicione um filtro por `#"Date modified"` ou confirme o resultado do passo `Arquivo` antes de seguir |

## Passo 3 — Consulta `dLubrificantes`

```powerquery-m
let
    Base = Table.Distinct(Table.SelectColumns(fRetiradaLubrificante, {"NomeLubrificante"})),
    ComTipo = Table.AddColumn(Base, "TipoLubrificante", each
        if Text.Contains(Text.Upper([NomeLubrificante]), "GRAXA") then "Graxa" else "Óleo", type text),
    ComUnidade = Table.AddColumn(ComTipo, "Unidade", each
        if [TipoLubrificante] = "Graxa" then "kg" else "L", type text),
    ComID = Table.AddIndexColumn(ComUnidade, "IDLubrificante", 1, 1, Int64.Type),
    Reordenado = Table.ReorderColumns(ComID, {"IDLubrificante", "NomeLubrificante", "TipoLubrificante", "Unidade"})
in
    Reordenado
```

Depois de carregar as duas consultas, troque `fRetiradaLubrificante[NomeLubrificante]` (texto) pela FK `IDLubrificante` via merge, ou simplesmente relacione as duas tabelas por `NomeLubrificante` diretamente (mais simples, funciona igual desde que os nomes batam exatamente — o que já é garantido, porque `dLubrificantes` foi gerado a partir dos valores distintos do próprio fato).

## Passo 4 — Relacionamentos (Modelagem)

No modo Modelo, arraste para criar:

- `dCalendario[Date]` → `fRetiradaLubrificante[DataRetirada]` (1:N) — **repare: a coluna se chama `Date`, não `Data`**
- `dAreas[NomeArea]` → `fRetiradaLubrificante[CodigoArea]` (1:N) — deve casar limpo agora, já que Área virou campo controlado na base e nossa consulta já filtra pros 7 valores reais de `dAreas`
- `dRetirantes[Nome]` → `fRetiradaLubrificante[NomeRetirante]` (1:N) — **confira se os nomes batem exatamente**; se não, vai sobrar gente em branco na segmentação, um sinal de que precisa de um de-para
- `dLubrificantes[NomeLubrificante]` → `fRetiradaLubrificante[NomeLubrificante]` (1:N)

Não relacione `TAGBruta` a `dAtivos` (decisão já registrada no `data-model`).

## Passo 5 — Medidas DAX

Cole as 5 medidas de `03-measures-catalog-oleo-graxa.md` numa pasta de medidas nova chamada **Lubrificação** (botão direito na tabela `fRetiradaLubrificante` → Nova Medida, ou crie uma tabela só de medidas se o modelo já seguir esse padrão).

## Passo 6 — Visuais da página

Siga a tabela de visuais do `04-report-spec-oleo-graxa.md` na ordem: cards no topo, dois slicers (Área e Lubrificante — habilite "Pesquisar" nas opções do slicer de Lubrificante), slicer de data no cabeçalho, dois gráficos de linha lado a lado (óleo/graxa, nunca no mesmo eixo), rosca de tipo, dois gráficos de barra por TAG (óleo/graxa), barra por área, tabela de detalhe. Cor: EmpresaX Blue (`#165788`) para Óleo, um teal/verde para Graxa, vermelho reservado só para destacar outliers.

## Passo 7 — Antes de publicar

- [ ] Confirmar se "Porto" já existe como valor em `dAreas` (área nova, apareceu só na base corrigida)
- [ ] Excluir (ou pelo menos ocultar por padrão) as linhas com `RegistroSuspeito = TRUE` — o "TESTE" de 250 kg
- [ ] Rodar o de-para de `NomeRetirante` contra `dRetirantes` pra achar variações de grafia
- [ ] Configurar o refresh diário (Passo 2, nota sobre SharePoint/OneDrive)
- [ ] Ir para a Fase 5 (QA) antes de distribuir amplamente

---
**Status:** Guia de implementação — Draft
