# 04 · Inventário e melhorias do relatório "Gerenciamento da Rotina"

Data: 02/12/2026 · Escopo: `ProjetoPbipGR/Gerenciamento da Rotina.Report/definition` (PBIR), leitura apenas, sem alterar o PBIP.
Método: script de inventário somente leitura sobre `pages/*/page.json`, `visuals/*/visual.json`, `report.json` e `StaticResources`. Ainda não houve medição no Performance Analyzer. As consultas por página são **estimativas**: 1 consulta para cada visual com campos que não esteja oculto. Tempos: **a medir**.

---

## 1. Visão geral

| Item | Valor |
|---|---|
| Páginas | 17: 4 visíveis (Mês, HS, PESSOAS, PRODUTIVDADE), 12 ocultas na exibição e 1 página de dica (Tooltip 320×240) |
| Página ativa ao abrir | Mês (`a1f699184a34bb64a3b4`) |
| Contêineres de visual | **422**: 156 botões, 78 segmentadores, 68 cartões, 34 gráficos (21 velocímetros), 13 matrizes, 12 tabelas, 19 formas, 15 caixas de texto, 26 grupos e 1 visual personalizado (Gantt) |
| Visuais com consulta (estimativa) | **200** no relatório; 10 a 14 por página de tema |
| Visuais ocultos | 8 (5 em Mês, 1 em ATP, 1 em DDS e 1 em RISCO CRÍTICO) |
| Texto alternativo (`altText`) | **0 de 422** |
| Bookmarks | nenhum (não existe a pasta `bookmarks/`) |
| Drill-through | nenhum |
| Dica de página | página "Tooltip" (matriz de Justificativa: Data Início, Data Fim, Valor), usada por 11 matrizes |
| Tema | só o tema base `CY25SU10`. O `tema-powerbi.json` EMPRESAX **não está aplicado** |
| Imagens de fundo | 16 SVG em `RegisteredResources`, 5,4 MB no total, mas só **4 arquivos distintos** (MD5): 1 para cada um dos 4 leiautes, repetidos de 2 a 8 vezes |
| Filtros do relatório | `Dcalendario[DiaUtil]` (sem valor) e `dResponsavel[Nome]` excluindo nulo e **1 nome fixo** |
| Visual personalizado | `Gantt1448688115699` (Férias) |

Medidas `_Medidas` usadas no relatório: %Aderencia Indicador, %Aderencia Indicador 2, %AderenciaNOTIFICAO, %AderenciaPARE, %HSDiário, %HSSemanal, %HSMês, %Ferias, %Treinamento, HSRealizado, HSMensal, HSMetaMensal, HSMetaSemanal, HSMetaDiária, Meta Dinâmica, Variação Dinâmica, VariaçãoDiario, VariaçãoSemanal, VariaçãoMensal, MetaNotificao/Pare, InspecaoNOTIFICACAO, InspecaoPARE, Qtde Pessoas Treinadas, OK, Vencidos, A Vencer 7/30/60/90 dias, Min, Max.
Tabelas consumidas: `_Medidas`, `Dcalendario`, `dResponsavel`, `dIndicador`, `JustificativaGerenciamento`, `LastUpdate`, `Treinamento` e `Ferias`. As tabelas de fatos (ATP, DDS, CCFV, InspeçãodeAtividades, notificacao/pare, InovEmpresaX/Atitude, TMProdutividade) entram **só por medidas**.

## 2. Inventário por página

### 2.1 Quantidades

| Página | Visib. | Tamanho | Total | Cartão | Tabela | Matriz | Gráfico | Segm. | Botão | Forma/Texto | Custom | Grupo | Ocultos | Consultas est. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mês | visível | 1280×720 | 26 | 5 | 1 | 1 | 2 (combo, velocímetro) | 4 | 11 | 1 | 0 | 1 | 5 | 11 |
| Semanal | oculta | 1280×720 | 26 | 5 | 1 | 1 | 2 (combo, velocímetro **sem campo**) | 4 | 11 | 1 | 0 | 1 | 0 | 12 |
| Diário | oculta | 1280×720 | 27 | 5 | 1 | 1 | 2 | 5 | 11 | 1 | 0 | 1 | 0 | 14 |
| HS (hub) | visível | 1280×720 | 32 | 3 | 0 | 0 | 6 velocímetros | 5 | 14 | 2 | 0 | 2 | 0 | 14 |
| HS (cópia) | oculta | 1280×720 | 24 | 3 | 0 | 0 | 0 | 5 | 12 | 2 | 0 | 2 | 0 | 8 |
| AST | oculta | 1280×720 | 27 | 5 | 1 | 1 | 2 | 5 | 8 | 3 | 0 | 2 | 0 | 14 |
| ATP | oculta | 1280×720 | 30 | 5 | 1 | 1 | 2 | 6 | 10 | 3 | 0 | 2 | 1 | 14 |
| DDS | oculta | 1280×720 | 28 | 5 | 1 | 1 | 2 | 6 | 8 | 3 | 0 | 2 | 1 | 14 |
| RISCO CRÍTICO | oculta | 1280×720 | 28 | 5 | 1 | 1 | 2 | 6 | 8 | 3 | 0 | 2 | 1 | 14 |
| NOTIFCAÇÃO | oculta | 1280×720 | 27 | 5 | 1 | 1 | 2 | 5 | 8 | 3 | 0 | 2 | 0 | 14 |
| PARE | oculta | 1280×720 | 27 | 5 | 1 | 1 | 2 | 5 | 8 | 3 | 0 | 2 | 0 | 14 |
| PESSOAS (hub) | visível | 1280×720 | 25 | 3 | 0 | 0 | 3 velocímetros | 4 | 13 | 1 | 0 | 1 | 0 | 10 |
| INOVA/ATITUDE | oculta | 1280×720 | 27 | 5 | 1 | 1 | 2 | 5 | 8 | 3 | 0 | 2 | 0 | 14 |
| Gestão de Treinamento | oculta | 1280×720 | 24 | 3 | 1 | 1 | 3 (velocímetro, rosca, pizza) | 6 | 8 | 1 | 0 | 1 | 0 | 14 |
| Férias | oculta | 1280×720 | 16 | 1 | 0 | 0 | 0 | 2 | 10 | 1 | 1 (Gantt) | 1 | 0 | 4 |
| PRODUTIVDADE | visível | 1280×720 | 27 | 5 | 1 | 1 | 2 | 5 | 8 | 3 | 0 | 2 | 0 | 14 |
| Tooltip | dica | 320×240 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |

"Gráfico" nas páginas de tema = 1 velocímetro de % aderência + 1 gráfico combinado Realizado × Meta por pessoa ou indicador.

### 2.2 Modelo comum das páginas de tema (AST, ATP, DDS, RISCO CRÍTICO, NOTIFCAÇÃO, PARE, INOVA/ATITUDE, PRODUTIVDADE)

O leiaute é o mesmo nas 8 páginas:
- **Cabeçalho:** imagem SVG de fundo com o menu desenhado, mais 4 botões transparentes por cima (Mês, HS, PESSOAS, PRODUTIVIDADE) e 1 grupo de abas. Um texto "Selecione a Unidade de Negócio:" e um segmentador `dResponsavel[Área]` (lista suspensa, grupo de sincronização `Área`).
- **Coluna esquerda:** segmentadores Ano, Nome do Mês, Semana do Mês e Dia, mais 3 botões de link externo (`WebUrl`, ver V07) e o cartão `LastUpdate[Data de Atualização]`.
- **Corpo:** velocímetro (% aderência, alvo fixo 1, máximo 1,2), cartões Realizado e Previsto, gráfico combinado por `dResponsavel[Nome]`, matriz Pessoa × Dia/Semana com dica de página, e tabela `JustificativaGerenciamento[Comments]`.
- **Cartões Min/Max** (`MIN/MAX(Dcalendario[Date])`) em (0,0) e (104,0), **cobertos** pela caixa de texto (z 26001). Fazem 2 consultas por página que ninguém vê.
- **Filtros de página:** `dIndicador[Indicador]` com o valor do tema, `dResponsavel[Função]` = Coordenador, `dResponsavel[EMPRESA]` = EMPRESAX e exclusões fixas de nomes (`Nome ≠` 2 a 11 pessoas, conforme a página).
- **Interações:** padrão (todos filtram todos). Nenhuma `visualInteractions`.

### 2.3 Particularidades por página

| Página | Filtros de página (resumo) | Interações / dica / navegação | Observação |
|---|---|---|---|
| **Mês** (inicial) | Função ∈ {Coordenador, Planejador}; Nome ≠ 2; 3 filtros vazios (Dia da Semana, Função, Indicador) | 1 `DataFilter` (matriz → combo); matriz com dica de página; botões Diário/Semanal/Mês **ocultos**; botão "Mês" aponta para página inexistente `f245a4c7…` | Segmentadores Mês e Área **sem sincronização** (só Ano está no grupo `Ano1`); 2 cartões ocultos (Realizado/Previsto) |
| **Semanal** | Indicador ≠ {Inova/Atitude, NOTIFCAÇÃO, PARE}; `Visão Semanal` vazio | 1 `DataFilter` | Velocímetro "%Aderência Semanal" **sem campo** (mostra vazio); segmentador Semana no grupo `Semana do Mês4`, isolado das outras páginas |
| **Diário** | Função = Coordenador; Nome ≠ 10; Indicador ≠ Inova/Atitude; Categoria = Diário | padrão | O velocímetro "% Aderência Diária" usa `%HSMês` (conferir com `performance-modelo`/DAX) |
| **HS** (hub visível) | Função e DiaUtil vazios | 6 botões grandes para RISCO CRÍTICO, AST, ATP, DDS, NOTIFCAÇÃO, PARE | **Os 3 velocímetros superiores (RISCO CRÍTICO, AST e ATP) têm o mesmo filtro de visual: Indicador = RISCO CRÍTICO.** AST e ATP mostram o número de Risco Crítico (V01) |
| **HS** (cópia oculta) | Nome ≠ 7 | botões para páginas inexistentes (`8f1ba023…`, `cc0ac641…` 2×) e 1 sem destino | Sem nenhum visual de dados: é resto de versão anterior |
| **PESSOAS** (hub visível) | nenhum | botões para INOVA/ATITUDE, Férias e Treinamento; 2 botões para páginas inexistentes (`6204cb15…`, `2aeaeb92…`) | Velocímetro "% INOVEMPRESAX" com 5 filtros de visual; "% FÉRIAS" e "CONTROLE DE TREINAMENTO" com cores diferentes das do HS |
| **Gestão de Treinamento** | Gestor (vazio) | 6 `DataFilter` (matriz/tabela/rosca/pizza) | Usa `Treinamento` e sincronização própria (`Ano2`, `Gestor`, `Situação`, `Diretoria`, `Classificação`). Gerência **sem sincronização**. Rosca e pizza juntas na mesma página |
| **Férias** | nenhum | 2 botões para páginas inexistentes (`6204cb15…`, `0158c173…`) | Gantt personalizado com 1033×559; segmentador Status como lista longa |
| **ATP / DDS / RISCO CRÍTICO** | ver §2.2 | padrão | 1 segmentador **oculto** de Semana em cada uma. Em RISCO CRÍTICO, Ano e Mês **sem sincronização** e Semana no grupo `Semana do Mês2` |
| **INOVA/ATITUDE** | Indicador = Inova / Atitude; 3 filtros vazios | padrão | Segmentador Área em outra posição (935,88) e **sem sincronização** |
| **Tooltip** | — | dica de página | Só uma matriz. Título "Justificativa" |

### 2.4 Alcance da navegação (simulado a partir dos botões visíveis, começando pelas páginas visíveis)

- Alcançáveis: Mês, HS, PESSOAS, PRODUTIVDADE, mais as páginas de tema a partir dos hubs.
- **Inalcançáveis no modo de exibição:** **Diário**, **Semanal** (os botões para elas estão ocultos na página Mês) e **HS (cópia)**.
- Destinos de navegação inexistentes: **11 botões** (Mês 2, Semanal 1, HS-cópia 4, PESSOAS 2, Férias 2).

## 3. Pontos de melhoria priorizados

Escala: impacto D = desempenho, C = clareza, K = consistência, A = acessibilidade. Esforço P/M/G = pequeno, médio, grande. Severidade de Nielsen de 0 a 4.

| Id | Ponto | Evidência | Impacto | Sev. | Esforço | Recomendação |
|---|---|---|---|---|---|---|
| **V01** | Velocímetros AST e ATP do hub HS mostram o indicador RISCO CRÍTICO | HS `3f9a2c70…`: visuais `db48ec…` (x 576, AST) e `c59f87…` (x 912, ATP) com filtro de visual `Indicador = 'RISCO CRÍTICO'`, igual ao `07850e…`. Os 3 têm o título interno "INSPEÇÃO DE RISCOS CRÍTICOS" | C (número errado na tela inicial do tema) | **4** | P | Trocar o filtro para AST e ATP e conferir o valor com as páginas AST e ATP. Corrigir antes de qualquer melhoria estética |
| **V02** | Páginas Diário e Semanal inalcançáveis | Os botões Diário/Semanal/Mês da página Mês têm `isHidden: true`, e as duas páginas estão `HiddenInViewMode` | C | 3 | P | Decidir com o usuário: reexibir as abas Diário · Semanal · Mês (ver §4) ou remover as páginas |
| **V03** | 11 botões apontam para páginas que não existem | Ids `f245a4c7…`, `8f1ba023…`, `cc0ac641…`, `6204cb15…`, `2aeaeb92…`, `0158c173…` e 2 destinos vazios (ver §2.4) | C, K | 3 | P | Remover os botões ou redirecioná-los. Incluir a checagem "destino existe" num validador |
| **V04** | Página HS duplicada | `e8a29647…` (oculta) não tem nenhum visual de dados e só tem botões quebrados. O hub real é `3f9a2c70…` | K, D (manutenção) | 2 | P | Excluir a cópia, com backup. Antes, confirmar que nenhum botão leva até ela: hoje nenhum leva |
| **V05** | Erros de digitação nos nomes das páginas | "PRODUTIVDADE" → **Produtividade**; "NOTIFCAÇÃO" → **Notificação**. O mesmo erro existe no **dado** (`dIndicador[Indicador] = 'NOTIFCAÇÃO'`), usado nos filtros de NOTIFCAÇÃO e Semanal | C, K | 2 | P (página) / M (dado) | Renomear a `displayName` agora (o id não muda e os botões continuam válidos). A correção do valor no dado vai para `performance-modelo`/fonte e exige atualizar os 2 filtros no mesmo passo |
| **V06** | Tema EMPRESAX não aplicado; cores soltas sem semântica | `report.json` só tem `CY25SU10`. Cores literais: fundo `#0C294A`; velocímetros `#1E930C`/`#D64550`; combo `#18B40D`; Treinamento `#1E9137`, `#C22525`, `#E77A0D` e `#063E6E`. Os tokens do DS são `good #239874`, `bad #D84A52`, `neutral #C2820F` e `brand-primary #0057A5` | K, A | 2 | M | Aplicar `marca-empresax/templates/tema-powerbi.json` e trocar as cores literais por cores do tema. Verde/vermelho só para status, sempre com texto (V12). O fundo escuro `#0C294A` diverge do `surface-page #F3F7F9`: precisa de protótipo e aval do usuário |
| **V07** | Links externos para "Meu workspace" | 48 botões `WebUrl` (3 por página × 16) com `app.powerbi.com/groups/me/reports/…`. Só 1 dos 3 aponta para um App. Links `groups/me` só abrem para o dono | C | 3 | P | Trocar pelos links do App ou do workspace compartilhado. Mostrar o destino num rótulo ou dica |
| **V08** | Excesso de visuais por página | 24 a 32 contêineres por página (meta do checklist: 4 a 8 visuais principais). 156 botões só para navegar, porque o menu é desenhado no SVG e há botões transparentes por cima | D, C | 2 | M | Usar o navegador de páginas nativo (1 visual) ou 1 grupo de botões reaproveitado. Retirar Min/Max escondidos (V09) e juntar Realizado/Previsto/% num único cartão KPI (Few: valor + meta + Δ + status) |
| **V09** | Consultas desperdiçadas | 2 cartões Min/Max **cobertos** pela caixa de texto em 13 páginas (26 consultas). 5 visuais ocultos em Mês. 3 segmentadores de Semana ocultos (ATP, DDS e RISCO CRÍTICO). Velocímetro vazio em Semanal | D | 2 | P | Remover. Se o período for necessário, mostrar uma linha "Período: dd/mm a dd/mm" com 1 medida de texto. Medir antes e depois (Performance Analyzer, `performance/linha-de-base.md`) |
| **V10** | Segmentadores repetidos e com sincronização incoerente | 78 segmentadores (5 a 6 por página). Grupos: `Ano1` e `Ano2`; `Semana do Mês`, `Semana do Mês2` e `Semana do Mês4`; `Nome do Mês1`; `Dia`; `Área`. **Sem grupo:** Mês (página Mês), Ano e Mês (RISCO CRÍTICO), Área (INOVA/ATITUDE), Gerência (Treinamento) e Status/Centro (Férias). Ao trocar de página, o filtro "some" ou "aparece" | K, C | 3 | P/M | Um grupo por campo (`Ano`, `Mês`, `Semana`, `Dia`, `Área`) em todas as páginas de rotina. Avaliar 1 painel de período (Ano + Mês + Semana) e o botão **Aplicar** só se a versão do Desktop em uso tiver o recurso: confirmar antes de propor. Avaliar também o painel de filtros no lugar dos 4 segmentadores laterais |
| **V11** | Títulos sem conclusão e rótulos copiados | Títulos de visual desligados (o rótulo vem do SVG). Os títulos que existem são descritivos ("Realizado vs Previsto Por Indicador", "AST - Meta: 1 por dia"). O título interno dos **78** segmentadores é "Selecione o Ano", inclusive nos de Mês, Semana, Dia e Área | C, A | 2 | M | Linha de resumo dinâmica por página (medida de texto: "AST: 82% da meta no mês; 3 de 12 coordenadores abaixo de 50%"). Títulos internos corretos, que também servem de rótulo para leitor de tela |
| **V12** | Velocímetro como mídia principal e status só por cor | 21 velocímetros (alvo 1, máximo 1,2). Verde/vermelho `#1E930C`/`#D64550` sem ícone ou texto. Rosca e pizza juntas em Treinamento | C, A | 2 | M | Trocar por bullet graph ou cartão KPI com meta, Δ e selo de status com texto (WCAG 1.4.1). Em Treinamento, 1 barra ordenada no lugar de rosca + pizza. Precisa de protótipo antes |
| **V13** | Fontes abaixo do mínimo | 139 propriedades `fontSize` = 8 pt e 103 = 10 pt. O DS pede 14 px (10,5 pt) como mínimo | A | 2 | P | Subir para ≥ 10,5 pt pelo tema (V06), conferindo no tamanho real da tela |
| **V14** | Sem texto alternativo e ordem de tabulação herdada do z | 0/422 com `altText`. `tabOrder` = z | A | 2 | M | `altText` único por visual de dados (cerca de 200) e ordem: cabeçalho → filtros → KPI → gráfico → tabela |
| **V15** | Imagens de fundo duplicadas e pesadas | 16 SVG (5,4 MB) para 4 leiautes distintos (MD5). Cada página carrega 273 a 409 KB de SVG | D (abertura, tamanho do .pbix publicado) | 1 | P | Reaproveitar 1 recurso por leiaute ou otimizar o SVG (svgo). Medir a abertura antes e depois |
| **V16** | Filtros fixos por nome de pessoa | Nível de relatório: exclui 1 nome. Página: `Nome ≠` 2 a 11 nomes. Visual: 3 nomes nos velocímetros do HS | K, C (o mesmo indicador dá número diferente por página; manutenção a cada troca de pessoa) | 3 | M | Levar a regra para o modelo: coluna `dResponsavel[Considerar no indicador]` mantida na fonte. Isso é com `performance-modelo` / dono dos dados. Documentar o critério |
| **V17** | Filtros vazios e redundantes | Filtros de página sem valor (Dia da Semana, Função, Indicador, Visão Semanal, Gestor, DiaUtil) em 8 páginas. Indicador repetido 2× em PRODUTIVDADE e INOVA/ATITUDE | C | 1 | P | Remover os vazios ou deixá-los visíveis de propósito no painel de filtros. Um filtro por campo |
| **V18** | Interações sem desenho | Só Mês, Semanal e Treinamento têm `visualInteractions`. Nas páginas de tema, um clique na matriz refaz cerca de 12 visuais, inclusive o velocímetro do mês, que deveria ser retrato fixo | D, C | 2 | P | `NoFilter` da matriz e do combo para velocímetro e cartões KPI. Clique na pessoa (combo) → filtra só matriz e justificativas. Medir o clique antes e depois |
| **V19** | Data de atualização e período pouco visíveis | Cartão `LastUpdate` com 104×48 no rodapé esquerdo; o período (Min/Max) está escondido | C | 1 | P | Linha "Dados até dd/mm · atualizado em dd/mm hh:mm" no cabeçalho |
| **V20** | Medidas com nome técnico e possível desalinhamento | `%Aderencia Indicador 2`, `%HSMês` usado como "% Aderência Diária" (Diário) e "% INOVEMPRESAX"/"% TEMPOS E MOVIMENTOS", `HSMensal` usado como "Previsto" semanal/diário | C, K | 2 | M | Revisar com `performance-modelo` (DAX) e o catálogo de medidas. Nome de medida = o que mede |

Ordem sugerida: V01 → V03/V02/V04 → V07 → V10 → V05 → V09/V18 (com medição) → V06/V13/V14 → V11/V12 (com protótipo) → V08/V15 → V16/V20 (modelo).

## 4. Sugestão de navegação e arquitetura

Hoje existem dois eixos misturados: a **cadência** (Mês/Semanal/Diário, só visível na página Mês, com abas ocultas) e o **tema** (HS, PESSOAS, PRODUTIVDADE), e cada tema abre páginas por indicador. Proposta (Shneiderman: visão geral → filtro → detalhe):

```
Início · Rotina (visão geral)
 ├─ Aderência por cadência  [abas: Diário | Semanal | Mensal]   ← hoje Diário / Semanal / Mês
 │     mesma página-modelo; a cadência troca as medidas (parâmetro de campo ou 3 páginas idênticas)
 ├─ HS (hub: 6 KPIs com bullet/selo)
 │     └─ Indicador HS (1 página-modelo filtrada por drill-through: Risco Crítico, AST, ATP, DDS, Notificação, PARE)
 ├─ Pessoas (hub: Inova/Atitude, Férias, Treinamento)
 │     ├─ Inova/Atitude  (mesma página-modelo do indicador)
 │     ├─ Treinamento    (página própria)
 │     └─ Férias         (Gantt, página própria)
 ├─ Produtividade (Tempos e Movimentos — mesma página-modelo do indicador)
 └─ Como usar / Sobre os dados (definições, metas, fontes, atualização)
Ocultas: Tooltip (Justificativa)
```

- **Uma página-modelo de indicador com drill-through** (`dIndicador[Indicador]`) substitui 8 páginas quase idênticas (AST, ATP, DDS, RISCO CRÍTICO, NOTIFICAÇÃO, PARE, INOVA/ATITUDE, PRODUTIVIDADE): menos manutenção e as mesmas regras de filtro. Ressalva: as metas diferem por indicador (1/dia útil, 3/semana, 1/mês, 2/mês) e o eixo da matriz muda (dia × semana). Isso fica resolvido com medidas de meta por indicador e um parâmetro de campo, a validar com `performance-modelo`. Se não for viável, manter as páginas e só padronizar.
- **Matriz cadência × tema:** a página "Rotina" mostra uma grade de cartões (linhas: HS, Pessoas, Produtividade; colunas: Diário, Semanal, Mensal) com % de aderência e selo. O clique leva à página certa, e essa grade é a resposta de relance para "a rotina está em dia?".
- **Menu nativo:** navegador de páginas ou 1 grupo de botões com estado "selecionado", em vez de SVG + botões transparentes. Reduz 156 botões para cerca de 6 por página e corrige V03.
- **Segmentadores:** um painel de período sincronizado (Ano, Mês, Semana, Dia, Área) com os mesmos grupos em todas as páginas de rotina, mais o botão "Limpar filtros" (bookmark de estado inicial).
- **Hubs** (HS, Pessoas): KPI + selo + Δ, clicáveis, com dica "Clique para detalhar".
- Página de entrada: a futura "Rotina" (visão geral). Até lá, manter Mês.

Toda mudança visual passa por protótipo e aval do usuário (`especialista-design`). A gravação é feita pelo `especialista-relatorio`, com o Desktop fechado e backup em `_backup/AAAA-MM-DD-<assunto>/`. Ganhos de desempenho (V08, V09, V15, V18) exigem medição no Performance Analyzer antes e depois.
