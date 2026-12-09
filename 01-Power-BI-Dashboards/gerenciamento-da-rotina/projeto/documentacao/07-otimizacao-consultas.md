# 07 — Otimização das consultas M (Power Query)

**Data das alterações:** 02/12/2026 · **Registro gravado:** 06/12/2026
**Escopo:** `ProjetoPbipGR/Gerenciamento da Rotina.SemanticModel/definition` (`expressions.tmdl`, `model.tmdl`, `tables/*.tmdl`, só o bloco `source` das partições M).
**Backup:** `_backup/SemanticModel-2026-12-02/` (cópia integral da pasta do modelo, com `LEIA-ME.txt`).
**Situação:** gravado por arquivo, com o Desktop fechado. **Ainda não foi validado no Desktop** (ver seção 4).

Regras seguidas: só desempenho e robustez; nenhuma regra de negócio alterada (metas, DAX, exclusões por nome, CCFV, ATP/AST/RC, filtro de gestores, de-para de aprovador, merges com `dResponsavel`); nada no relatório; nenhum `lineageTag`, coluna, medida ou relacionamento alterado (conferido por diff contra o backup: as únicas linhas diferentes estão dentro dos `source` M, de `expressions.tmdl` e da anotação `PBI_QueryOrder` de `model.tmdl`). Não havia `unappliedChanges.json` em `SemanticModel/.pbi/`.

Validação feita sem o Desktop: verificador de sintaxe M (balanceamento de `()[]{}`, aspas, vírgula entre passos, todo `#"passo"` referenciado definido antes, passo final existente) rodado nas 15 consultas M — 0 erros nas consultas alteradas (os únicos alertas são falsos positivos em `Feriados`, `_Medidas` e `dResponsavel`, que não foram tocadas, e aparecem igual no backup). `referencia-gerador/validar_pbir.py` valida só o relatório (PBIR) e não se aplica.

---

## 1. Resumo

| # | consulta | o que mudou | muda número de 2026? |
|---|---|---|---|
| E1 | `AnoAnalise` (nova, parâmetro) | `2026 meta [IsParameterQuery=true, Type="Number", …]` em `_Auxiliar` | Não (vale 2026) |
| E2 | `Arquivos_TIMEPLAN` (nova, sem carga) | `SharePoint.Files` do TIMEPLAN lida em um lugar, só 6 colunas | Não |
| E3 | `Arquivos_PCI` (nova, sem carga) | idem para o site PCI | Não |
| E4 | `CheckAtpNome`, `_Medidas_` | **removidas** (nenhuma referência no modelo nem no relatório) | Não |
| T1 | `ATP` | sem `Table.Sort`; filtro `Ano = AnoAnalise` | Não |
| T2 | `DDS` | `SelectColumns` antes de expandir `Created By`; `Ano = AnoAnalise` | Não |
| T3 | `InspeçãodeAtividades` | `Ano = AnoAnalise` | Não |
| T4 | `TMProdutividade` | lista pelo Id (sem filtro por `Title`); sem os 2 `Table.Sort`; sem `DateTime.Date` repetido; `Ano = AnoAnalise` | Não |
| T5 | `CCFV` | base do site; **arquivo mais recente por `Date modified`**; aba `Sheet1` por nome; colunas por nome; filtro de tipo antes de tipar; `Ano = AnoAnalise` | **Só se** o `{0}` de hoje não for o export mais recente (ver T5) |
| T6 | `JustificativaGerenciamento` | base do site; **arquivo mais recente**; tipos sem a lista fixa de 368 colunas/365 datas | Não (só se houver 2 arquivos com o mesmo nome) |
| T7 | `Treinamento` | só a fonte passa a ser `Arquivos_TIMEPLAN` | Não |
| T8 | `InovEmpresaX/Atitude` | só a fonte passa a ser `Arquivos_PCI` | Não |
| T9 | `Ferias` | `SharePoint.Contents` direto na pasta `CONTROLE DE FERIAS`; nome do arquivo com `AnoAnalise`; ordena por `Date modified` | Não (a consulta já falha hoje — ver T9) |
| T10 | `notificacao/pare` | expande só 6 das 33 colunas; filtro de ano logo após a data; sem a coluna `Ano` criada e descartada | Não |

**Não aplicado (e por quê):** seção 3.

---

## 2. Mudanças por consulta

Convenção: "antes" e "depois" mostram só os passos que mudaram. Reverter = copiar o arquivo correspondente de `_backup/SemanticModel-2026-12-02/definition/` por cima do atual, com o Desktop fechado (ou colar o trecho "antes" no Editor Avançado). Se reverter `CCFV`, `JustificativaGerenciamento`, `Treinamento` ou `InovEmpresaX/Atitude`, as bases `Arquivos_*` ficam sem uso (podem ficar; não carregam). Se reverter **tudo**, copiar a pasta inteira (inclui `expressions.tmdl` e `model.tmdl`).

Contagens de referência: script `qualidade/scripts/contar_bases_otimizacao.py` (só biblioteca padrão; lê `contextocorporativo/Bases`, inclusive o `.xls` BIFF do CCFV, e reproduz os filtros do M). As bases locais são exports com data de corte própria — servem de ordem de grandeza. **A conferência que vale é "mesma contagem antes × depois" no Desktop (seção 4).**

| tabela | base local | linhas brutas | esperado após filtros do M (2026) |
|---|---|---|---|
| `DDS` | Controle de DDS.xlsx / BD | 736 | 352 |
| `InspeçãodeAtividades` | Inspeção de Atividades.xlsx | 452 | 147 |
| `Treinamento` | Tabela de Treinamentos….xlsx / Export (**1 cópia**) | 75 453 | 359 por cópia (o modelo soma as cópias que casarem — ver 3.1) |
| `InovEmpresaX/Atitude` | REPORT_INOVEMPRESAX…30-11-2026.xlsx / Sheet1 | 4 024 | 89 |
| `CCFV` | safetyincidentselfreport (51).xls / Sheet1 | 55 415 | 1 674 |
| `notificacao/pare` | PARE e NOTIFICAÇÃO .xlsx / Export (*proxy*: não é a tabela do Forms) | 24 665 | 18 |
| `dResponsavel` | dados embutidos | 29 brutas | 27 (e-mails sem duplicata; 1 ID vazio) |

### E1 — Parâmetro `AnoAnalise`

- **Depois** (`expressions.tmdl`):

```m
expression AnoAnalise = 2026 meta [IsParameterQuery=true, Type="Number", IsParameterQueryRequired=true]
```

- **Motivo:** o ano estava escrito em 6 filtros e no nome do arquivo de férias (R7/M23). Hoje dá o mesmo resultado; em 2027 basta trocar o valor (Página Inicial › Transformar dados › Editar parâmetros) — os demais pontos de 2027 (feriados, colunas da planilha de justificativa, arquivo de férias novo) continuam pendentes de decisão.
- **Risco:** baixo. `[Ano]` é `Int64.Type` e o parâmetro é número; `2026 = 2026` é verdadeiro. Parâmetro não dispara `Formula.Firewall`.
- **Conferir:** o parâmetro aparece no grupo `_Auxiliar` com valor 2026.

### E2/E3 — Consultas-base por site (`Arquivos_TIMEPLAN`, `Arquivos_PCI`)

- **Depois** (igual para PCI, com a URL do PCI; sem carga):

```m
Fonte = SharePoint.Files("https://contoso.sharepoint.com/teams/TIMEPLAN/", [ApiVersion = 15]),
#"Colunas Selecionadas" = Table.SelectColumns(Fonte, {"Content", "Name", "Extension", "Date created", "Date modified", "Folder Path"})
```

- **Motivo:** a URL e a credencial ficam em um lugar só; `Justificativa` e `Treinamento` (TIMEPLAN) e `CCFV` e `Inova` (PCI) passam a referenciá-las. URL **idêntica** à anterior (com a barra final no TIMEPLAN), para usar a mesma credencial já gravada.
- **Ganho esperado:** *a medir*. Cada tabela carregada avalia a sua cópia da consulta-base; `Table.Buffer` não atravessa consultas. O ganho vem do cache de respostas do Power Query na mesma atualização (quando reaproveita a listagem) e da manutenção. O ganho certo está em T9 (uma varredura do site a menos) e nos passos removidos.
- **Risco:** baixo. As consultas que referenciam a base e também `dResponsavel` (`CCFV`, `Inova`) não acessam fonte diretamente (o `Excel.Workbook` lê o binário vindo da base), e `dResponsavel` não tem fonte externa — não há combinação entre fontes, logo não deve haver `Formula.Firewall`. Se aparecer, reverter a tabela afetada para o trecho "antes" (fonte direta) e registrar.
- **Reverter:** trocar `Fonte = Arquivos_PCI` / `Arquivos_TIMEPLAN` pela linha `SharePoint.Files(…)` original.

### E4 — Remoção de `CheckAtpNome` e `_Medidas_`

- **Antes:** `CheckAtpNome` (mesmo conteúdo de `'CheckAtpNome (2)'`, 18 linhas) e `_Medidas_` (tabela vazia) em `expressions.tmdl`.
- **Conferência de uso:** busca em todo `ProjetoPbipGR` (modelo e relatório): nenhuma referência. `ATP` usa só `#"CheckAtpNome (2)"` (o texto `"CheckAtpNome"` que aparece em `ATP` é o **nome da coluna** criada pelo `NestedJoin`, não a consulta). `'CheckAtpNome (2)'` foi mantida sem alteração. `PBI_QueryOrder` em `model.tmdl` atualizado (sem as duas; com `AnoAnalise` e as bases no início).
- **Reverter:** recolocar os dois blocos a partir de `_backup/…/definition/expressions.tmdl`.

### T1 — `ATP`

- **Antes:**

```m
#"Linhas Classificadas" = Table.Sort(#"Colunas Renomeadas",{{"Modified", Order.Descending}}),
#"Tipo Alterado" = Table.TransformColumnTypes(#"Linhas Classificadas",{{"Modified", type date}}),
...
#"Linhas Filtradas" = Table.SelectRows(#"Ano Inserido", each ([Ano] = 2026))
```

- **Depois:**

```m
#"Tipo Alterado" = Table.TransformColumnTypes(#"Colunas Renomeadas",{{"Modified", type date}}),
...
#"Linhas Filtradas" = Table.SelectRows(#"Ano Inserido", each ([Ano] = AnoAnalise))
```

- **Motivo:** ordenar antes de carregar não tem efeito no modelo (VertiPaq não guarda ordem) e obriga a materializar a lista inteira (R16).
- **Não mudado:** conector `SharePoint.Tables` 1.0 (`Implementation=null`) — trocar para 2.0 muda o formato de `Author` e exige teste lado a lado (R2); merge com `'CheckAtpNome (2)'` (de-para é regra de negócio; chaves sem duplicata, então não multiplica linhas).
- **Conferir:** `COUNTROWS(ATP)` igual antes × depois; `Dcalendario` continua 01/01/2026–31/12/2026.

### T2 — `DDS`

- **Antes:** `ExpandListColumn` e `ExpandRecordColumn` sobre a lista com todas as colunas, depois `SelectColumns({"email", …})`.
- **Depois:**

```m
#"Outras Colunas Removidas" = Table.SelectColumns(#"346e3ec5-202f-5ba6-a5c2-d4bffe3f6517",{"Created By", "DATA DO DDS", "CONTRATADA", "CONTRATO", "DIRETORIA", "TAREFA", "TEMA DO DDS COM FOCO NA TARD DO DIA", "OBSERVAÇÃO"}),
#"Created By Expandido" = Table.ExpandListColumn(#"Outras Colunas Removidas", "Created By"),
#"Created By Expandido1" = Table.ExpandRecordColumn(#"Created By Expandido", "Created By", {"email"}, {"email"}),
```

- **Motivo:** selecionar colunas cedo. Mesmo número de linhas (a expansão da lista depende só de `Created By`) e mesma ordem de colunas (`email` fica na posição de `Created By`, a 1ª).
- **Conferir:** `COUNTROWS(DDS)` igual; referência local ≈ 352.

### T3 — `InspeçãodeAtividades`

- Só `each ([Ano] = AnoAnalise)`. Já selecionava colunas cedo. Referência local ≈ 147.

### T4 — `TMProdutividade`

- **Antes:** `Table.SelectRows(Fonte, each Text.Contains([Title], "Produtividade"))` → item pelo Id → `Table.Sort(… "Created")` → … → `Table.Sort(… "Data de Inicio")` → renomeia → `DateTime.Date` de novo em `Data`.
- **Depois:**

```m
#"4c2ae453-a896-5f31-a02d-92a5547dd096" = Fonte{[Id="4c2ae453-a896-5f31-a02d-92a5547dd096"]}[Items],
#"Outras Colunas Removidas1" = Table.SelectColumns(#"4c2ae453-a896-5f31-a02d-92a5547dd096",{"Descrição da Atividade", "Data de Inicio", "Created By"}),
... expansões, DateTime.Date (uma vez), renomeia, Ano ...
#"Linhas Filtradas" = Table.SelectRows(#"Ano Inserido", each ([Ano] = AnoAnalise))
```

- **Motivo:** o Id já identifica a lista (o filtro por título só criava um ponto de quebra se a lista fosse renomeada); 2 ordenações sem efeito; segundo `DateTime.Date` sobre uma data é idempotente.
- **Conferir:** `COUNTROWS(TMProdutividade)` igual e `[TemposeMovimentos]` igual.

### T5 — `CCFV`

- **Antes:**

```m
Fonte = SharePoint.Files("https://contoso.sharepoint.com/teams/SITEPLANEJAMENTO", [ApiVersion = 15]),
#"Linhas Filtradas" = Table.SelectRows(Fonte, each Text.Contains([Name], "safetyincidentselfreport")),
...
Data = #"Conteudo Expandido"{0}[Data],
#"Colunas Removidas" = Table.RemoveColumns(Data,{"Column1", "Column5", "Column8", "Column9"}),
#"Cabeçalhos Promovidos" = Table.PromoteHeaders(#"Colunas Removidas", [PromoteAllScalars=true]),
#"Tipo Alterado" = ...,
#"Linhas Filtradas1" = Table.SelectRows(#"Tipo Alterado", each ([Event Report Type] = "CCFV - Critical Control Field Verification")),
```

- **Depois:**

```m
Fonte = Arquivos_PCI,
#"Linhas Filtradas" = Table.SelectRows(Fonte, each Text.Contains([Name], "safetyincidentselfreport") and not Text.StartsWith([Name], "~$")),
#"Arquivo Mais Recente" = Table.FirstN(Table.Sort(#"Linhas Filtradas", {{"Date modified", Order.Descending}}), 1),
Livro = Excel.Workbook(#"Arquivo Mais Recente"{0}[Content]),
Data = Livro{[Item = "Sheet1", Kind = "Sheet"]}[Data],
#"Cabeçalhos Promovidos" = Table.PromoteHeaders(Data, [PromoteAllScalars=true]),
#"Colunas Selecionadas" = Table.SelectColumns(#"Cabeçalhos Promovidos", {"Entity", "Description of Activity", "CreatedBy", "DateOccurred", "Event Report Type"}),
#"Linhas Filtradas1" = Table.SelectRows(#"Colunas Selecionadas", each ([Event Report Type] = "CCFV - Critical Control Field Verification")),
#"Tipo Alterado" = Table.TransformColumnTypes(#"Linhas Filtradas1", {...mesmos 5 tipos...}),
... minúsculas, merge com dResponsavel, Email <> null (inalterados) ...
#"Linhas Filtradas3" = Table.SelectRows(#"Ano Inserido", each ([Ano] = AnoAnalise))
```

- **Motivo:** os exports se acumulam no site (`(50)` de 01/12 e `(51)` de 02/12) e o `{0}` pegava o primeiro da listagem, não o mais recente (R3). O `.xls` local `(51)` foi lido (cabeçalho: `SelfReportingNumber, Entity, Description of Activity, CreatedBy, Person Reporting, DateOccurred, Event Report Type, Contractor Location, Contractor Company`; uma aba, `Sheet1`): as colunas removidas por posição (1, 5, 8, 9) são exatamente `SelfReportingNumber`, `Person Reporting`, `Contractor Location`, `Contractor Company`, então selecionar as 5 por nome dá a mesma tabela. Filtrar o tipo antes de tipar evita converter datas de linhas descartadas. `~$` exclui arquivo de bloqueio do Excel.
- **Risco / pode mudar número:** se hoje o `{0}` cai no `(50)` (ou em outra cópia antiga), o CCFV de 2026 passa a refletir o `(51)` — o export **correto**. Não é mudança de regra (filtro, merge e ano iguais), mas pode mudar o valor exibido. Se a aba deixar de se chamar `Sheet1` ou uma das 5 colunas sumir, a atualização falha com mensagem clara (antes trocava a fonte em silêncio). A última avaliação salva já era `Exception` (R8) — conferir se o erro some.
- **Conferir:** no Editor, passo `#"Arquivo Mais Recente"`: deve ser `safetyincidentselfreport (51).xls` (ou o mais novo). Linhas: referência local com o `(51)` ≈ **1 674**. Anotar também qual arquivo o "antes" usava (no backup, passo `Conteudo Expandido`, coluna `Name` da 1ª linha) — se for o mesmo, a contagem tem de ser idêntica.
- **Reverter:** colar o trecho "antes" (ou copiar `CCFV.tmdl` do backup).

### T6 — `JustificativaGerenciamento`

- **Antes:** `SharePoint.Files` do site → `StartsWith` + igual ao nome → `{0}[Data]` → `TransformColumnTypes` com `Column2…Column369` → `PromoteHeaders` → `TransformColumnTypes` com `Área`, `Função`, `Email` e as 365 datas `"01/01/2026"…"31/12/2026"` → `UnpivotOtherColumns` → `Data` = date.
- **Depois:**

```m
Fonte = Arquivos_TIMEPLAN,
#"Linhas Filtradas2" = Table.SelectRows(Fonte, each ([Name] = "Gerenciamento da Rotina.xlsx")),
#"Arquivo Mais Recente" = Table.FirstN(Table.Sort(#"Linhas Filtradas2", {{"Date modified", Order.Descending}}), 1),
Livro = Excel.Workbook(#"Arquivo Mais Recente"{0}[Content]),
Data = Livro{0}[Data],
#"Colunas Removidas" = Table.RemoveColumns(Data,{"Column1"}),
#"Tipo Alterado" = Table.TransformColumnTypes(#"Colunas Removidas", List.Transform(Table.ColumnNames(#"Colunas Removidas"), each {_, type text})),
#"Cabeçalhos Promovidos" = Table.PromoteHeaders(#"Tipo Alterado", [PromoteAllScalars=true]),
#"Outras Colunas Não Dinâmicas" = Table.UnpivotOtherColumns(#"Cabeçalhos Promovidos", {"Área", "Função", "Email"}, "Data", "Valor"),
#"Tipo Alterado2" = Table.TransformColumnTypes(#"Outras Colunas Não Dinâmicas",{{"Área", type text}, {"Função", type text}, {"Email", type text}, {"Data", type date}, {"Valor", type text}})
```

- **Motivo:** (a) a tipagem por lista fixa quebra em 2027 e se a planilha ganhar/perder uma coluna (R6/M24); a versão dinâmica tipa **as mesmas colunas como texto antes de promover** — por isso os cabeçalhos continuam virando `"01/01/2026"` como antes; o segundo `TransformColumnTypes` (texto → texto) era redundante e saiu; tipos finais explícitos. (b) arquivo mais recente em vez de `{0}`. O objeto do livro continua `{0}` (o nome da aba não aparece no código e não há cópia local para confirmar — ver 3.4).
- **Risco:** baixo. Muda número só se existir mais de um "Gerenciamento da Rotina.xlsx" no site (aí passa a valer o mais recente). O `UnpivotOtherColumns` continua descartando células vazias, como antes.
- **Conferir:** `COUNTROWS(JustificativaGerenciamento)` igual antes × depois; `[Data Inicio]` = 01/01/2026 e `[Data Fim]` ≤ 31/12/2026; passo `#"Arquivo Mais Recente"` mostra 1 linha. Sem base local para contagem absoluta.

### T7 — `Treinamento`

- **Antes:** `Fonte = SharePoint.Files("https://contoso.sharepoint.com/teams/TIMEPLAN/", [ApiVersion = 15]),`
- **Depois:** `Fonte = Arquivos_TIMEPLAN,` — **todo o resto igual** (inclusive combinar todas as cópias e promover cabeçalho uma vez).
- **Conferir:** `COUNTROWS(Treinamento)` idêntico (mesma listagem, mesma ordem de arquivos). Referência: 359 linhas por cópia no arquivo local; com 3 cópias o total tende a ~3×.

### T8 — `InovEmpresaX/Atitude`

- **Antes:** `Fonte = SharePoint.Files("https://contoso.sharepoint.com/teams/SITEPLANEJAMENTO", [ApiVersion = 15]),`
- **Depois:** `Fonte = Arquivos_PCI,` — resto igual (já escolhia o mais recente por `Date created`).
- **Conferir:** `COUNTROWS('InovEmpresaX/Atitude')` igual; referência local (export até 30/11) ≈ 89.

### T9 — `Ferias`

- **Antes:** `SharePoint.Files` do site inteiro → nome contém `"Controle de férias PC&S 2026"` → `[Folder Path] = "https://…/Shared Documents/PC&S REF/02. Planejamento/DMS/Construção - Painel de Gestão/1º Fase/Base de Dados/CONTROLE DE FERIAS/"` → …
- **Depois:**

```m
Fonte = SharePoint.Contents("https://contoso.sharepoint.com/teams/TIMEPLAN/", [ApiVersion = 15]),
Pasta = List.Accumulate({"Shared Documents", "PC&S REF", "02. Planejamento", "DMS", "Construção - Painel de Gestão", "1º Fase", "Base de Dados", "CONTROLE DE FERIAS"}, Fonte, (t, s) => t{[Name = s]}[Content]),
#"Linhas Filtradas" = Table.SelectRows(Pasta, each Text.Contains([Name], "Controle de férias PC&S " & Text.From(AnoAnalise)) and Value.Is([Content], type binary)),
#"Arquivos Ordenados" = Table.Sort(#"Linhas Filtradas", {{"Date modified", Order.Descending}}),
#"Personalização Adicionada" = Table.AddColumn(#"Arquivos Ordenados", "Conteudo", each Excel.Workbook([Content])),
... aba "Férias", {0}, cabeçalho, tipos, erros → null, Text.Proper (inalterados)
```

- **Motivo:** é a única consulta com a pasta exata no código; navegar direto evita listar o site TIMEPLAN inteiro (R1/M31) — uma das 3 varreduras do site some. `Value.Is(…, type binary)` reproduz o "só arquivos desta pasta" (subpastas ficam de fora, como no filtro de `Folder Path` exato). Se houver 2 cópias **na mesma pasta**, fica a mais recente que tenha a aba `Férias` (antes: a primeira da listagem).
- **Achado importante (não corrigido):** a base local `Controle de férias PC&S 2026.xlsx`, aba `Férias`, tem 1ª linha de título (`Controle de Férias PC&S - 2026`) e colunas `Célula, ID, Nome, Cargo, Saída, Dias, Retorno, Janeiro…` — **não** `Nome, Cargo, Centro operacional, Status, Cenário, Início, Dias, Fim`, que o M tipa. Isso explica `PBI_ResultType = Exception` (R8): a consulta provavelmente falha hoje (`Tipo Alterado` não acha `Centro operacional`). Ajustar a leitura ao novo layout muda o conteúdo da tabela e o `%Ferias` → decisão do dono do processo (qual cópia é a oficial e o que medir).
- **Risco:** médio-baixo. (a) Nome da biblioteca: `SharePoint.Contents` mostra a biblioteca pelo nome de URL `Shared Documents` (o mesmo que aparece no `Folder Path` antigo); se o Desktop acusar "chave não encontrada" num segmento, conferir o nome exato no navegador do passo `Fonte`. (b) Mesma URL e credencial do site.
- **Conferir:** passo `Pasta` lista o conteúdo de `CONTROLE DE FERIAS`; `#"Arquivos Ordenados"` mostra o(s) arquivo(s) e a data; o erro final deve ser **o mesmo de antes**. Se a consulta antiga **não** falhar no Desktop, comparar `COUNTROWS(Ferias)` (referência local: ~80 linhas brutas na aba).
- **Reverter:** copiar `Ferias.tmdl` do backup.

### T10 — `notificacao/pare`

- **Antes:** expandia as 33 colunas do `OfficeForms.Table` (renomeando a coluna `Data` do formulário para `Data.1`), criava `Ano` (descartado pelo `SelectColumns` seguinte), fazia 5 `ReplaceValue` + `Trim` + `Clean` em todas as linhas e só então filtrava `Ano = 2026`.
- **Depois:**

```m
#"Data Expandido" = Table.ExpandTableColumn(#"Outras Colunas Removidas1", "Data", {"Start time", "ID1", "Nome", "Contratada - Observador", "Perigo de Fatalidade", "Ferramenta"}, {"Start time", "ID1", "Nome", "Contratada - Observador", "Perigo de Fatalidade", "Ferramenta"}),
... renomeia Start time → Data; datetime en-US; DateTime.Date ...
#"Outras Colunas Removidas" = Table.SelectColumns(#"Data Extraída",{"ID1", "Nome", "Contratada - Observador", "Data", "Perigo de Fatalidade", "Ferramenta"}),
#"Linhas Filtradas" = Table.SelectRows(#"Outras Colunas Removidas", each Date.Year([Data]) = AnoAnalise),
... 5 ReplaceValue, Trim, Clean, ID1 texto, Ano (inalterados) ...
#"Consultas Mescladas" = Table.NestedJoin(#"Ano Inserido1", {"ID1"}, dResponsavel, {"ID"}, "dResponsavel", JoinKind.LeftOuter),
```

- **Motivo:** expandir e limpar só o que é usado; filtrar o ano antes das substituições de texto (as substituições só mexem em `Contratada`, então a ordem não altera o resultado; `Date.Year(null) = 2026` é falso como antes).
- **Não mudado:** de-para de contratadas, merge por `ID1` (inclusive o risco M22 de ID vazio) e `SharePoint.Files` do site EHS (pasta do arquivo não está no código; só uma consulta usa esse site).
- **Conferir:** `COUNTROWS('notificacao/pare')`, `[InspecaoPARE]` e `[InspecaoNOTIFICACAO]` iguais.

---

## 3. O que não foi aplicado (documentado para decisão)

### 3.1 `Treinamento` — ler só o arquivo mais recente ou deduplicar

Hoje o M combina **todas** as cópias de "…Perto do Vencimento…" em pastas com `TREINAMENTOS` (há 3: 02/07, "(3)" de 30/09 e 03/11). Cada cópia local tem ~359 linhas dos 3 gestores; ler só a mais recente (ou `Table.Distinct`) **muda a contagem** (cai para ~1/3) e todas as medidas de treinamento (`Vencidos`, `OK`, `%Treinamento`…). Pela regra, **não aplicado**. M pronto para quando o dono decidir (entrada de `#"Personalização Adicionada"`):

```m
#"Arquivo Mais Recente" = Table.FirstN(Table.Sort(#"Linhas Filtradas1", {{"Date modified", Order.Descending}}), 1),
```

### 3.2 `Treinamento` — promover cabeçalho por arquivo antes de combinar (R5)

Com cabeçalho único, as linhas de cabeçalho das cópias 2 e 3 viram dado, mas são descartadas pelo filtro de `Gestor` (valor "Gestor") — por isso não aparecem hoje. Porém o alinhamento é **por posição**: no export local, `Metodologia` está na 8ª coluna, antes de `Realização`; se as 3 cópias não tiverem a mesma ordem de colunas, hoje há colunas trocadas e promover por arquivo **corrigiria valores** — logo pode mudar números. Não aplicado. Teste sugerido: no Editor, ver o cabeçalho de cada cópia (`#"Linhas Filtradas2"`, clicar em cada `Data`). Se forem idênticos, a troca é segura:

```m
#"Promovidos" = Table.TransformColumns(#"Linhas Filtradas2", {{"Data", each Table.PromoteHeaders(_, [PromoteAllScalars=true])}}),
#"Combinado" = Table.Combine(#"Promovidos"[Data]),
#"Colunas" = Table.SelectColumns(#"Combinado", {"ID", "Colaborador", "Centro de Custo", "Escala", "Cargo", "Gestor", "Treinamentos", "Realização", "Dia, Mês e Ano", "Situação", "Diretoria", "Gerência", "Departamento", "Metodologia", "Classificação", "Elegível"}, MissingField.UseNull),
```

### 3.3 Navegação direta (`SharePoint.Contents`) para Justificativa, Treinamento, CCFV, Inova e PARE

O código não traz a pasta desses arquivos (só nome ou "contém"). Sem a pasta, `SharePoint.Contents` não é possível sem adivinhar. **Próximo passo de maior ganho:** no Desktop, abrir `Arquivos_TIMEPLAN`/`Arquivos_PCI`, filtrar pelo nome e copiar o `Folder Path` de cada arquivo; com isso, cada consulta passa ao padrão de T9 e as bases `Arquivos_*` podem sair (o site deixa de ser listado inteiro).

### 3.4 Aba por nome em `JustificativaGerenciamento`

O `{0}` foi mantido porque o nome da aba/tabela de "Gerenciamento da Rotina.xlsx" não aparece no código e não há cópia local. Ao abrir no Desktop, ver no passo `Livro` a coluna `Item`/`Kind` da linha 0 e trocar por `Livro{[Item = "<nome>", Kind = "Sheet"]}[Data]`.

### 3.5 `ATP` com `SharePoint.Tables` 2.0

Não alterado (orientação: na dúvida, não mudar ATP). O 1.0 devolve `Author` como registro; o 2.0 devolveria `Created By` como lista — exige reescrever a expansão e comparar linhas lado a lado.

### 3.6 Itens de regra/negócio (fora do escopo)

Layout novo da planilha de férias (T9), M22 (ID vazio em `dResponsavel`), colunas sem uso (M32 — exige confirmação de uso), `Table.NestedJoin` com `dResponsavel`/`CheckAtpNome (2)` (tabelas de 18–27 linhas: custo desprezível; trocar por `List.Contains` mudaria a semântica se houvesse chave duplicada), data/hora automática (R11), feriados 2027.

---

## 4. Roteiro de validação e de medição (antes × depois)

Pré-requisito: Desktop fechado ao copiar pastas; caminhos curtos (limite de 260 caracteres).

### A. Preparar o "antes"

1. Copiar `ProjetoPbipGR` inteiro para `C:\pbi\gr-antes\` (caminho curto).
2. Em `C:\pbi\gr-antes\`, substituir o conteúdo de `Gerenciamento da Rotina.SemanticModel\` pelo de `_backup\SemanticModel-2026-12-02\` (sem o `LEIA-ME.txt`).

### B. Medir (igual no "antes" e no "depois" = projeto atual)

1. Abrir o `.pbip`. Fechar outros programas pesados; mesma rede nas duas medições.
2. Página Inicial › Transformar dados › Ferramentas › **Iniciar diagnóstico**; voltar e clicar **Atualizar**; ao terminar, **Parar diagnóstico**. Anotar também o tempo de relógio do "Atualizar" (do clique até sumir a janela de carga).
3. Repetir a atualização mais 2 vezes (3 no total) e usar a **mediana**. Anotar quais tabelas falharam (esperado nos dois: `Ferias`, se o layout novo da planilha estiver em uso).
4. Guardar os CSV do diagnóstico em `performance/dados/2026-12-DD-atualizacao-antes/` e `…-depois/` (pasta a criar). Leitura: somar a duração por consulta, contar quantas vezes aparece a listagem de cada site e o download de cada arquivo.
5. Na **Exibição de consulta DAX**, rodar e salvar o resultado:

```dax
EVALUATE
UNION (
    ROW ( "Tabela", "ATP", "Linhas", COUNTROWS ( ATP ) ),
    ROW ( "Tabela", "DDS", "Linhas", COUNTROWS ( DDS ) ),
    ROW ( "Tabela", "InspeçãodeAtividades", "Linhas", COUNTROWS ( 'InspeçãodeAtividades' ) ),
    ROW ( "Tabela", "TMProdutividade", "Linhas", COUNTROWS ( TMProdutividade ) ),
    ROW ( "Tabela", "CCFV", "Linhas", COUNTROWS ( CCFV ) ),
    ROW ( "Tabela", "JustificativaGerenciamento", "Linhas", COUNTROWS ( JustificativaGerenciamento ) ),
    ROW ( "Tabela", "Treinamento", "Linhas", COUNTROWS ( Treinamento ) ),
    ROW ( "Tabela", "InovEmpresaX/Atitude", "Linhas", COUNTROWS ( 'InovEmpresaX/Atitude' ) ),
    ROW ( "Tabela", "notificacao/pare", "Linhas", COUNTROWS ( 'notificacao/pare' ) ),
    ROW ( "Tabela", "Ferias", "Linhas", COUNTROWS ( Ferias ) ),
    ROW ( "Tabela", "dResponsavel", "Linhas", COUNTROWS ( dResponsavel ) ),
    ROW ( "Tabela", "Dcalendario", "Linhas", COUNTROWS ( Dcalendario ) )
)
```

e os números de referência das medidas:

```dax
EVALUATE
ROW (
    "ATP", [ATP], "TotalDDS", [TotalDDS], "InspecaoAST", [InspecaoAST],
    "InspecaoAtividade", [InspecaoAtividade], "InspecaoRiscosCriticos", [InspecaoRiscosCriticos],
    "TemposeMovimentos", [TemposeMovimentos], "InoEmpresaX", [InoEmpresaX], "ccfv", [ccfv],
    "InspecaoPARE", [InspecaoPARE], "InspecaoNOTIFICACAO", [InspecaoNOTIFICACAO],
    "Vencidos", [Vencidos], "OK", [OK], "HSRealizado", [HSRealizado]
)
```

### C. Critério de aceite

- Contagens e medidas **idênticas** antes × depois em todas as tabelas, exceto:
  - `CCFV`: pode diferir **somente** se o arquivo usado no "antes" não for o mesmo do passo `#"Arquivo Mais Recente"` no "depois" — anotar os dois nomes; a referência local com o `(51)` é ~1 674 linhas;
  - `JustificativaGerenciamento`: idem, se houver mais de um arquivo com o mesmo nome no site;
  - `Ferias`: mesmo erro nos dois, ou mesma contagem se nenhum falhar.
- Nenhum `Formula.Firewall` (se aparecer, ver E2/E3).
- Tempo de atualização (mediana) do "depois" ≤ "antes". Ganho < 10 % não justifica manter as bases `Arquivos_*` por desempenho (mantêm-se por manutenção) — registrar o número.
- No Desktop, sempre **Fechar e aplicar** (nunca fechar com alterações pendentes, para não gerar `unappliedChanges.json`). Salvar e conferir que o Desktop não reescreveu os `source` alterados.

### D. Reverter

- Uma tabela: copiar `_backup/SemanticModel-2026-12-02/definition/tables/<Tabela>.tmdl` por cima (Desktop fechado). Se a tabela revertida era a última a usar `AnoAnalise` ou `Arquivos_*`, essas consultas ficam sem uso e podem permanecer.
- Tudo: copiar o conteúdo de `_backup/SemanticModel-2026-12-02/` por cima de `ProjetoPbipGR/Gerenciamento da Rotina.SemanticModel/`.

### E. Serviço (para `especialista-governanca`, não configurado aqui)

- As fontes continuam estáticas (URLs literais; o nome do arquivo de férias usa o parâmetro só na navegação, não na URL) — a atualização agendada não deve ganhar "fonte dinâmica".
- Mesmas 3 credenciais de Conta organizacional (TIMEPLAN com a barra final, PCI, SITESEGURANCA). `SharePoint.Contents` usa a mesma URL do site que `SharePoint.Files`/`SharePoint.Tables` já usam; confirmar na tela de credenciais do modelo publicado.
- Níveis de privacidade: "Organizacional" para os 3 sites (R13).

---

## 5. Arquivos tocados

- `ProjetoPbipGR/Gerenciamento da Rotina.SemanticModel/definition/expressions.tmdl` (E1–E4)
- `…/definition/model.tmdl` (só `PBI_QueryOrder`)
- `…/definition/tables/`: `ATP`, `DDS`, `InspeçãodeAtividades`, `TMProdutividade`, `CCFV`, `JustificativaGerenciamento`, `Treinamento`, `InovEmpresaX%2FAtitude`, `Ferias`, `notificacao%2Fpare` (só o bloco `source`)
- Novo: `qualidade/scripts/contar_bases_otimizacao.py` (contagens de referência a partir das bases locais; não imprime nomes nem e-mails)
- Backup: `_backup/SemanticModel-2026-12-02/` (+ `LEIA-ME.txt`)
- Pendente: o projeto não tem `CLAUDE.md` (só `CLAUDE.md.tmpl`) nem `templates/data-model-tmpl.md` preenchido para este modelo — registrar lá "consultas otimizadas em 02/12/2026; pendente validar no Desktop" quando existirem.
