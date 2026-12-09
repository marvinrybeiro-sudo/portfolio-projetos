# 02 — Mapa de fontes de dados e linhagem

Projeto: Gerenciamento da Rotina (PBIP). Levantamento **somente leitura** em 2026-12-02 a partir de
`ProjetoPbipGR/Gerenciamento da Rotina.SemanticModel/definition` (`model.tmdl`, `expressions.tmdl`,
`relationships.tmdl`, `tables/*.tmdl`). Nada foi executado contra o SharePoint: volumes, donos e tempos
estão marcados como "a confirmar".

Contexto do modelo (de `model.tmdl` e `.pbi/`):
- `culture` e `sourceQueryCulture` = pt-BR; `dataAccessOptions`: `legacyRedirects`, `returnErrorValuesAsNull`.
- `__PBI_TimeIntelligenceEnabled = 1` (data/hora automática **ligada**): 7 `LocalDateTable_*` + 1 `DateTableTemplate_*`.
- `editorSettings.json`: `parallelQueryLoading: true`, `autodetectRelationships: true`, `typeDetectionEnabled: true`.
- Não há `unappliedChanges.json` em `SemanticModel/.pbi/`.
- `localSettings.json` aponta para um modelo publicado (`datasetId` d4923145-1166-548c-a85e-96aa9fea0f28) — workspace não identificado no código.
- Grupos de consulta: `GerenciamentoRotina [Pessoas]` (0), `GerenciamentoRotina [HS]` (1), `GerenciamentoRotina [Produtividade]` (2), `_Auxiliar` (3), `Dashboard Executivo/MainsKpis` (5) e `notificacaopare` (5 — mesma ordem que o anterior).

---

## 1. Inventário de fontes

Sites (3): **S1** `https://contoso.sharepoint.com/teams/TIMEPLAN/` · **S2** `https://contoso.sharepoint.com/teams/SITEPLANEJAMENTO` · **S3** `https://contoso.sharepoint.com/teams/SITESEGURANCA`.

| id | tipo | site / biblioteca / lista | arquivo / aba / tabela / lista (GUID) | tabelas do modelo | conector e opções | grupo |
|---|---|---|---|---|---|---|
| F01 | Lista SharePoint | S1 | lista Id `1500653d-58b9-5895-8519-25f8ef9923d2` (nome da lista não aparece no código) | `ATP` (→ `Dcalendario`, `LocalDateTable_24c9…`) | `SharePoint.Tables(S1, [Implementation=null, ApiVersion="Auto"])` — conector **1.0** | HS |
| F02 | Lista SharePoint | S1 | lista Id `346e3ec5-202f-5ba6-a5c2-d4bffe3f6517` | `DDS` | `SharePoint.Tables(S1, [Implementation="2.0", ViewMode="All"])` | HS |
| F03 | Lista SharePoint | S1 | lista Id `56d0a625-97ab-5df5-b770-4eef5ca5e617` | `InspeçãodeAtividades` | `SharePoint.Tables(S1, [Implementation="2.0", ViewMode="All"])` | HS |
| F04 | Lista SharePoint | S1 | listas com `Title` contendo "Produtividade" → Id `4c2ae453-a896-5f31-a02d-92a5547dd096` (o nome do passo cita outro GUID, `4f3d2edc-…`) | `TMProdutividade` | `SharePoint.Tables(S1, [Implementation="2.0", ViewMode="All"])` | Produtividade |
| F05 | Excel em biblioteca | S1, `Shared Documents/PC&S REF/02. Planejamento/DMS/Construção - Painel de Gestão/1º Fase/Base de Dados/CONTROLE DE FERIAS/` | nome contém "Controle de férias PC&S 2026"; item `Férias` | `Ferias` (→ 2 `LocalDateTable_*`) | `SharePoint.Files(S1, [ApiVersion = 15])` + `Excel.Workbook([Content])` | Pessoas |
| F06 | Excel em biblioteca | S1 (qualquer pasta) | `Gerenciamento da Rotina.xlsx`; **primeiro** objeto do livro (`{0}`, sem nome de aba) | `JustificativaGerenciamento` | `SharePoint.Files(S1, [ApiVersion = 15])` + `Excel.Workbook` | Pessoas |
| F07 | Excel em biblioteca | S1, pasta cujo caminho contém "TREINAMENTOS" | nome contém "Perto"; aba `Export` (todos os arquivos que casarem) | `Treinamento` (→ `LocalDateTable_aabb…`) | `SharePoint.Files(S1, [ApiVersion = 15])` + `Excel.Workbook` | Dashboard Executivo/MainsKpis |
| F08 | Excel em biblioteca | S2 (qualquer pasta) | nome contém "safetyincidentselfreport"; **primeiro** arquivo e **primeiro** objeto (`{0}`) | `CCFV` | `SharePoint.Files(S2, [ApiVersion = 15])` + `Excel.Workbook` | HS |
| F09 | Excel em biblioteca | S2 (qualquer pasta) | nome começa com "REPORT_INOVEMPRESAX_-_CADASTRO_DE_INICIATIVAS_-_"; arquivo mais recente por `Date created`; aba `Sheet1` | `InovEmpresaX/Atitude` | `SharePoint.Files(S2, [ApiVersion = 15])` + `Excel.Workbook` | Pessoas |
| F10 | Excel em biblioteca | S3 (qualquer pasta) | `Notificação de Perigo e PARE 3.xlsx`; tabela `OfficeForms.Table` (resposta de Microsoft Forms) | `notificacao/pare` | `SharePoint.Files(S3, [ApiVersion = 15])` + `Excel.Workbook` | notificacaopare |
| F11 | Tabela digitada no modelo | — | `dResponsavel` (Json.Document + Binary.Decompress; 29 linhas brutas × 8 colunas: Nome, Área, Função, Email, login, Visão Semanal, ID, EMPRESA) | `dResponsavel`; usada em merge por `CCFV`, `InovEmpresaX/Atitude`, `notificacao/pare` | `Table.FromRows(Json.Document(Binary.Decompress(…)))` | _Auxiliar |
| F12 | Tabela digitada no modelo | — | `dIndicador` (9 linhas × 7 colunas: Grupo, Indicador, Categoria, Diário, Semanal, Mensal, Peso) — metas e pesos | `dIndicador` | idem | (sem grupo) |
| F13 | Tabela digitada no modelo (consulta sem carga) | — | `CheckAtpNome (2)` (18 linhas: Aprovador → check) — de-para de nomes de aprovador | merge em `ATP` | idem; em `expressions.tmdl` | HS |
| F14 | Tabela digitada no modelo (consulta sem carga) | — | `CheckAtpNome` — **conteúdo idêntico** a F13 (mesmo base64); não é referenciada por nenhuma consulta | nenhuma | idem | HS |
| F15 | Tabela digitada no modelo | — | `_Medidas` (0 linhas, 0 colunas — tabela-contêiner de 68 medidas) e `_Medidas_` (cópia vazia em `expressions.tmdl`, não usada) | `_Medidas` | idem | _Auxiliar |
| F16 | Tabela literal em M | — | `Feriados` — `#table` com 13 feriados nacionais de **2026** | `Feriados` (→ `Dcalendario[Feriado]`) | `#table` | Pessoas |
| F17 | Função de sistema em M | — | `DateTimeZone.SwitchZone(DateTimeZone.LocalNow(), -3)` | `LastUpdate` (→ `LocalDateTable_5daa…`) | — | _Auxiliar |
| F18 | DAX calculada | — | `Dcalendario` = `CALENDAR` de 1/jan a 31/dez do ano de `MIN/MAX(ATP[Created])` | `Dcalendario` | tabela calculada | — |
| F19 | DAX calculada (seletores/parâmetros de campo) | — | `_IndicadoresHS` (7 linhas), `_IndicadoresProdutividade` (1), `ParametrosPessoas` (2) — `NAMEOF('_Medidas'[…])` | idem | tabela calculada | — |
| F20 | Data automática | — | 7 `LocalDateTable_*` (de `LastUpdate[Data de Atualização]`, `ATP[Created]`, `Ferias[Início]`, `Ferias[Fim]`, `Treinamento[Realização]`, `Dcalendario[Date]`, `Dcalendario[Feriado]`) + `DateTableTemplate_2d2c51fa-…` | idem | tabela calculada automática | — |

Contagem: 4 listas (todas em S1), 6 arquivos Excel (3 em S1, 2 em S2, 1 em S3), 5 tabelas digitadas (2 carregadas com dado: `dResponsavel`, `dIndicador`; 1 usada em merge: `CheckAtpNome (2)`; 2 sem uso/vazias), 1 tabela literal M, 1 função de sistema, 4 tabelas DAX de negócio/seletor, 8 tabelas automáticas de data.

---

## 2. Linhagem por tabela do modelo

### 2.1 Fatos vindas de listas (S1, `SharePoint.Tables`)
| tabela | fonte | passos M principais |
|---|---|---|
| `ATP` | F01 | SelectColumns (TAG, Observação, Contrato, DIRETORIA, CENTROOPERACIONAL, Contratada, Created, Modified, ID, Aprovador, Author) → expande `Author.EMail` → renomeia `email`, `CENTRO OPERACIONAL` → `Created` para data → **NestedJoin LeftOuter com `CheckAtpNome (2)`** por `Aprovador` → `Aprovador` = `check` se houver de-para → Sort `Modified` desc → `Modified` tipo date → coluna `Ano` → **filtro `Ano = 2026`** |
| `DDS` | F02 | expande `Created By` (lista → registro `email`) → SelectColumns (email, DATA DO DDS, CONTRATADA, CONTRATO, DIRETORIA, TAREFA, TEMA DO DDS…, OBSERVAÇÃO) → data → `Ano` → **`Ano = 2026`** |
| `InspeçãodeAtividades` | F03 | SelectColumns (Created By, CONTRATADA, DATA DA INSPECAO, OPORTUNIDADE CPT, OPORTUNIDADE ATP, RISCO CRÍTICO IDENTIFICADO) → expande `Created By.email` → renomeia `DATA DA INSPECAO` → `Created` → data → `Ano` → **`Ano = 2026`** |
| `TMProdutividade` | F04 | filtra listas por `Title` contém "Produtividade" → item pelo Id → Sort `Created` desc → SelectColumns (Descrição da Atividade, Data de Inicio, Created By) → expande `Created By.email` → data → Sort → renomeia `Data` → `Ano` → **`Ano = 2026`** |

### 2.2 Fatos vindas de arquivos Excel (`SharePoint.Files` + `Excel.Workbook`)
| tabela | fonte | passos M principais |
|---|---|---|
| `Ferias` | F05 | lista **todo o site S1** → filtra nome contém "Controle de férias PC&S 2026" → filtra `Folder Path` exato → `Excel.Workbook` → item `Férias` → `{0}` → PromoteHeaders → tipos (Nome, Cargo, Centro operacional, Status, Cenário, Início date, Dias Int64, Fim date) → **ReplaceErrorValues → null** em Início/Dias/Fim → `Text.Proper(Nome)` |
| `JustificativaGerenciamento` | F06 | lista **todo o site S1** → nome começa com / igual a "Gerenciamento da Rotina.xlsx" → `Excel.Workbook` → **`{0}[Data]`** (primeiro objeto do livro, sem nome) → remove `Column1` → tipo texto em **Column2…Column369** → PromoteHeaders → tipo texto em Área, Função, Email e **365 colunas nomeadas "01/01/2026"…"31/12/2026"** → **UnpivotOtherColumns** (Área, Função, Email) → `Data`, `Valor` → `Data` tipo date |
| `Treinamento` | F07 | lista **todo o site S1** → `Folder Path` contém "TREINAMENTOS" → nome contém "Perto" → `Excel.Workbook` → item `Export` → expande Column1…Column16 de **todos** os arquivos que casarem → PromoteHeaders → 16 tipos (Realização e "Dia, Mês e Ano" date) → **filtro fixo por 3 nomes de `Gestor`** escritos no código. Sem filtro de ano. |
| `CCFV` | F08 | lista **todo o site S2** → nome contém "safetyincidentselfreport" → `Excel.Workbook` → `{0}[Data]` (primeiro arquivo, primeiro objeto) → **remove Column1, Column5, Column8, Column9 por posição** → PromoteHeaders → tipos → filtro `Event Report Type = "CCFV - Critical Control Field Verification"` → `Text.Lower(CreatedBy)` → **NestedJoin LeftOuter com `dResponsavel`** (CreatedBy = Email) → mantém só quem está em `dResponsavel` → `Ano` → **`Ano = 2026`** |
| `InovEmpresaX/Atitude` | F09 | lista **todo o site S2** → nome começa com "REPORT_INOVEMPRESAX_-_CADASTRO_DE_INICIATIVAS_-_" → Sort `Date created` desc → FirstN 1 → aba `Sheet1` → expande Column1…Column29 → remove linhas `Column1 = "Formulário"` → PromoteHeaders → SelectColumns (Código, Remetente, Data Envio, Status, Iniciativa já implementada?) → exclui Status Cancelado/Rascunho → **NestedJoin LeftOuter com `dResponsavel`** (Remetente = Email) → expande `Nome` → mantém `Nome <> null` → `Text.Lower(Remetente)`. Sem filtro de ano. |
| `notificacao/pare` | F10 | lista **todo o site S3** → nome = "Notificação de Perigo e PARE 3.xlsx" → tabela `OfficeForms.Table` → expande 33 colunas → `Start time` vira `Data` (tipo datetime com cultura **en-US**) → data → SelectColumns (ID1, Nome, Contratada - Observador, Data, Perigo de Fatalidade, Ferramenta) → 5 `ReplaceValue` de nomes de contratada (CONTRATADA-I, CONTRATADA-J, CONTRATADA-D→CONTRATADA-D, CONTRATADA-G, CONTRATADA-H) → Trim/Clean → **`Ano = 2026`** → **NestedJoin LeftOuter com `dResponsavel`** (ID1 = ID) → mantém só IDs encontrados. Coluna `Ano` é criada duas vezes (a primeira é descartada pelo SelectColumns). |

### 2.3 Dimensões, auxiliares e DAX
| tabela | fonte | observação |
|---|---|---|
| `dResponsavel` | F11 | remove linha de cabeçalho repetida (`Nome <> "Nome"`) → `""` → `"-"` em Email/login → **exclui 2 pessoas por nome** → `Text.Lower(Email)` |
| `dIndicador` | F12 | tipos; `Peso / 100` → Percentage |
| `Feriados` | F16 | 13 datas de 2026 |
| `LastUpdate` | F17 | 1 linha com a hora da atualização em UTC−3 |
| `_Medidas` | F15 | vazia; contém as 68 medidas |
| `Dcalendario` | F18 | depende de `ATP[Created]`; colunas DAX: `Feriado = RELATED(Feriados[Data])`, `DiaUtil`, `Até a Data de Hoje` (`TODAY()`), semanas do mês etc. |
| `_IndicadoresHS`, `_IndicadoresProdutividade`, `ParametrosPessoas` | F19 | dependem das medidas de `_Medidas` |

### 2.4 Leituras repetidas, merges e dependências
- **Mesmo conector/site lido várias vezes** (cada consulta avalia a sua própria chamada; não há consulta-base compartilhada):
  - `SharePoint.Files(S1)` — 3× (`Ferias`, `JustificativaGerenciamento`, `Treinamento`), cada uma listando o site inteiro.
  - `SharePoint.Files(S2)` — 2× (`CCFV`, `InovEmpresaX/Atitude`).
  - `SharePoint.Tables(S1)` — 4× (`ATP` com Implementation 1.0; `DDS`, `InspeçãodeAtividades`, `TMProdutividade` com 2.0).
- **Merges entre consultas** (todos `Table.NestedJoin` LeftOuter):
  - `ATP` ← `CheckAtpNome (2)` (de-para de aprovador).
  - `CCFV` ← `dResponsavel` (Email).
  - `InovEmpresaX/Atitude` ← `dResponsavel` (Email).
  - `notificacao/pare` ← `dResponsavel` (ID).
  Com `dResponsavel` carregada e também referenciada, ela é avaliada de novo dentro de cada consulta que a usa (é pequena e digitada, custo desprezível).
- **Dependências DAX**: `Dcalendario` ← `ATP`; `Dcalendario[Feriado]` ← `Feriados` (relação bidirecional 1:1); `LocalDateTable_*` ← colunas de data de `LastUpdate`, `ATP`, `Ferias`, `Treinamento`, `Dcalendario`; tabelas seletoras ← `_Medidas`.
- **Relações para `dResponsavel`**: `TMProdutividade.email`, `DDS.email`, `InspeçãodeAtividades.email`, `InovEmpresaX/Atitude.Remetente`, `JustificativaGerenciamento.Email`, `CCFV.Email` (todas por Email) e `notificacao/pare.ID` (por ID). `ATP`, `Ferias` e `Treinamento` **não** se relacionam com `dResponsavel`.
- **Relações para `Dcalendario`**: `DDS`, `TMProdutividade`, `InovEmpresaX/Atitude`, `InspeçãodeAtividades`, `ATP` (por `Modified`, não `Created`), `JustificativaGerenciamento`, `notificacao/pare`, `Treinamento` (`Dia, Mês e Ano`), `CCFV`. `Ferias` só se liga a `LocalDateTable_*`.

---

## 3. Diagrama

```mermaid
flowchart LR
  subgraph S1["teams/TIMEPLAN"]
    L1["Lista 1500653d…"]
    L2["Lista 346e3ec5…"]
    L3["Lista 56d0a625…"]
    L4["Lista 4c2ae453… (Title ~ Produtividade)"]
    X5["Controle de férias PC&S 2026 / aba Férias"]
    X6["Gerenciamento da Rotina.xlsx / 1º objeto"]
    X7["TREINAMENTOS / *Perto* / aba Export"]
  end
  subgraph S2["teams/SITEPLANEJAMENTO"]
    X8["*safetyincidentselfreport* / 1º objeto"]
    X9["REPORT_INOVEMPRESAX_…(mais recente) / Sheet1"]
  end
  subgraph S3["teams/SITESEGURANCA"]
    X10["Notificação de Perigo e PARE 3.xlsx / OfficeForms.Table"]
  end
  subgraph EMB["Dados digitados no modelo"]
    E11["dResponsavel (29 linhas)"]
    E12["dIndicador (9 linhas)"]
    E13["CheckAtpNome (2)"]
    E14["CheckAtpNome (sem uso)"]
    E16["Feriados 2026 (#table)"]
  end

  L1 -->|"SharePoint.Tables 1.0"| ATP
  L2 -->|"SharePoint.Tables 2.0"| DDS
  L3 -->|"SharePoint.Tables 2.0"| INS["InspeçãodeAtividades"]
  L4 -->|"SharePoint.Tables 2.0"| TMP["TMProdutividade"]
  X5 -->|"SharePoint.Files"| FER["Ferias"]
  X6 -->|"SharePoint.Files + unpivot"| JUS["JustificativaGerenciamento"]
  X7 -->|"SharePoint.Files"| TRE["Treinamento"]
  X8 -->|"SharePoint.Files"| CCFV
  X9 -->|"SharePoint.Files"| INO["InovEmpresaX/Atitude"]
  X10 -->|"SharePoint.Files"| NP["notificacao/pare"]

  E13 -.->|merge| ATP
  E11 --> DR["dResponsavel"]
  E11 -.->|merge| CCFV
  E11 -.->|merge| INO
  E11 -.->|merge| NP
  E12 --> DI["dIndicador"]
  E16 --> FERI["Feriados"]

  ATP -->|DAX MIN/MAX Created| DC["Dcalendario (DAX)"]
  FERI -->|RELATED| DC
  LU["LastUpdate (LocalNow -3)"]
  MED["_Medidas"] --> SEL["_IndicadoresHS / _IndicadoresProdutividade / ParametrosPessoas (DAX)"]
```

---

## 4. Riscos de carga e de atualização no Serviço

| # | risco | onde | efeito provável | sugestão (para decisão do dono do modelo) |
|---|---|---|---|---|
| R1 | `SharePoint.Files` no site inteiro | `Ferias`, `JustificativaGerenciamento`, `Treinamento` (S1); `CCFV`, `InovEmpresaX/Atitude` (S2); `notificacao/pare` (S3) | 6 varreduras completas de bibliotecas; tempo cresce com o número de arquivos do site; S1 é varrido 3× | `SharePoint.Contents(site, [ApiVersion = 15])` navegando até a pasta (padrão da skill `power-query-sharepoint`), ou uma consulta-base por site sem carga |
| R2 | `SharePoint.Tables` com `Implementation` diferente | `ATP` (null / ApiVersion Auto = conector 1.0) × `DDS`, `InspeçãodeAtividades`, `TMProdutividade` (2.0, ViewMode All) | formatos de coluna diferentes (ex.: `Author` registro em 1.0 × `Created By` lista em 2.0); trocar a implementação em `ATP` quebra os passos de expansão | padronizar com teste lado a lado; não mudar sem comparar linhas |
| R3 | Dependência de posição/primeiro item | `JustificativaGerenciamento` e `CCFV` usam `{0}[Data]` sem nome de aba; `CCFV` remove Column1/5/8/9 por posição antes de promover cabeçalho; `CCFV` pega o 1º arquivo cujo nome contém "safetyincidentselfreport" sem ordenar | aba nova ou reordenada, ou um segundo export no site, troca a fonte silenciosamente | filtrar por `Item`/`Kind`, ordenar por data e escolher explicitamente; trava `ColunasObrigatorias` |
| R4 | Dependência de nome de arquivo/pasta | `Ferias` ("…2026" + `Folder Path` exato), `notificacao/pare` ("PARE 3.xlsx"), `Treinamento` ("Perto" + "TREINAMENTOS"), `InovEmpresaX/Atitude` (prefixo) | renomear/mover = falha ou tabela vazia | registrar no plano de publicação; trava de colunas |
| R5 | Combinação de vários arquivos sem tratar cabeçalho | `Treinamento` expande todos os arquivos que casarem e promove cabeçalho uma vez só | com 2+ arquivos, a linha de cabeçalho do 2º vira dado (erros de tipo em datas) | garantir 1 arquivo ou promover cabeçalho por arquivo antes de combinar |
| R6 | Colunas fixas do ano | `JustificativaGerenciamento` tipa Column2…Column369 e 365 colunas "dd/mm/2026" | em 2027 (ou se a planilha ganhar/perder colunas) a etapa de tipos falha | unpivot antes de tipar (sem listar colunas) |
| R7 | Ano fixo 2026 | filtros `Ano = 2026` em `ATP`, `DDS`, `InspeçãodeAtividades`, `TMProdutividade`, `CCFV`, `notificacao/pare`; `Feriados` só 2026; nome do arquivo de férias com 2026; `Dcalendario` derivado de `ATP` (logo só 2026) | virada do ano zera indicadores | parâmetro de ano ou filtro relativo — decisão de negócio |
| R8 | Consultas com erro na última avaliação | `CCFV` e `Ferias` têm `annotation PBI_ResultType = Exception` | a última pré-visualização no Desktop terminou em erro; pode falhar no Serviço | abrir no Desktop e verificar o erro antes de publicar |
| R9 | Tabelas digitadas (dado manual escondido) | `dResponsavel` (pessoas, e-mails, IDs), `dIndicador` (metas e pesos), `CheckAtpNome (2)` (de-para) | só quem edita o PBIP consegue manter; sem histórico; exclusões por nome no M (2 pessoas em `dResponsavel`, 3 gestores em `Treinamento`) | mover para lista/planilha no SharePoint com dono definido |
| R10 | Consultas duplicadas ou mortas | `CheckAtpNome` = `CheckAtpNome (2)` (mesmo conteúdo; só a "(2)" é usada); `_Medidas_` vazia e sem uso | confusão na manutenção | remover as não usadas (após confirmar com o dono) |
| R11 | Data/hora automática ligada | 7 `LocalDateTable_*` + `DateTableTemplate_*`; relações ocultas para `LastUpdate`, `ATP.Created`, `Ferias`, `Treinamento.Realização`, `Dcalendario` | tabelas e relações extras; `Dcalendario[Date]` e `[Feriado]` com calendário automático sobre o próprio calendário | desligar (`__PBI_TimeIntelligenceEnabled = 0`) e marcar `Dcalendario` como tabela de datas, após checar visuais que usam hierarquia automática |
| R12 | Credenciais por site | 3 sites (S1 com barra final na URL, S2 e S3 sem) | 3 credenciais de Conta organizacional no Serviço; diferença de barra pode gerar entradas separadas | documentar no plano de publicação (`especialista-governanca`) |
| R13 | Privacidade / `Formula.Firewall` | merges de fontes SharePoint com consultas digitadas (`ATP`, `CCFV`, `InovEmpresaX/Atitude`, `notificacao/pare`) | risco baixo (dados digitados não são fonte externa), mas não há cruzamento entre sites hoje; se surgir, pode disparar firewall | níveis "Organizacional" para os 3 sites; confirmar na publicação |
| R14 | Fuso | `LastUpdate` usa `SwitchZone(LocalNow(), -3)` (correto no Serviço em UTC); `notificacao/pare` converte `Start time` com cultura en-US; `Dcalendario[Até a Data de Hoje]` usa `TODAY()` (UTC no Serviço) | `TODAY()` pode adiantar o dia entre 21h e 24h de Brasília | avaliar com o dono |
| R15 | Erros silenciados | `returnErrorValuesAsNull` no modelo; `Ferias` troca erro por null em datas e dias | linhas com data inválida somem dos cálculos sem aviso | medir quantas linhas viram null (qualidade) |
| R16 | Sort sem efeito na carga | `ATP`, `TMProdutividade` ordenam antes de carregar | custo extra sem ganho no modelo | remover após medir |

---

## 5. Dono provável, atualização e lacunas

| fonte | dono provável (inferido) | atualização provável |
|---|---|---|
| F01–F04 (listas S1) | equipe PC&S (site TIMEPLAN) — formulários de ATP, DDS, Inspeção e Tempos e Movimentos | contínua (itens criados pelos usuários) |
| F05 Férias | PC&S, pasta "PC&S REF/02. Planejamento/DMS/Construção - Painel de Gestão" | manual |
| F06 Gerenciamento da Rotina.xlsx | PC&S (justificativas diárias por pessoa) | manual, diária |
| F07 Treinamento | a confirmar (export de sistema de treinamentos, aba "Export") | export periódico |
| F08 CCFV | site PCI — export de relatório de incidentes ("safetyincidentselfreport") | export periódico |
| F09 InovEmpresaX | site PCI — export "REPORT_INOVEMPRESAX…" (o M pega o mais recente) | export periódico |
| F10 Notificação/PARE | site SITESEGURANCA — resposta de Microsoft Forms ("OfficeForms.Table") | contínua |
| F11–F14 digitadas | autor do PBIP | manual, só pelo Desktop |

Lacunas a confirmar:
1. Nomes das listas por trás dos GUIDs `1500653d…`, `346e3ec5…`, `56d0a625…`, `4c2ae453…` (e por que o passo de `TMProdutividade` se chama `4f3d2edc…`).
2. Pasta real de F06, F08, F09 e F10 (o M não filtra pasta) e se há mais de um arquivo que casa com cada filtro.
3. Qual objeto é o `{0}` em F06 e F08 (aba ou tabela) e se a ordem é estável.
4. Erro atual de `CCFV` e `Ferias` (`PBI_ResultType = Exception`).
5. Workspace e agenda de atualização do modelo publicado (`datasetId` d4923145-…), credenciais e níveis de privacidade configurados.
6. Volume de arquivos em cada site (custo de R1) e tempo atual de atualização por tabela (linha de base ainda não medida).
7. Quem mantém `dResponsavel`, `dIndicador` e o de-para `CheckAtpNome (2)`; motivo das exclusões por nome.
8. Plano para 2027 (filtros `Ano = 2026`, feriados, colunas de data em F06, nome do arquivo de férias).
9. Regra de `Dcalendario[DiaUtil]`: hoje vale 1 para dia de semana **ou** feriado (`|| NOT(ISBLANK(Feriado))`) — confirmar se a intenção era excluir feriados.
10. Se algum visual usa as hierarquias automáticas antes de desligar a data/hora automática.
