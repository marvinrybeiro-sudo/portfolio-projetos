# Report Spec — Retirada de Óleo e Graxa

> Preenchido na Fase 4. Ver `agents/report-design-agent.md`. Nova aba a ser adicionada ao relatório existente, junto de "MATERIAIS".

## Pergunta de Negócio que Esta Página Responde

Quanto óleo e graxa estão sendo retirados, onde (área/equipamento), e existe algum ponto fora do padrão que sinalize desperdício ou vazamento? (ver `dashboard-brief-oleo-graxa.md`)

## Público desta Página

Ambos — cards e tendência servem à leitura executiva; ranking por área/TAG serve à leitura operacional.

## Visuais

| Visual | Tipo de gráfico | Medida(s) usada(s) | Posição/destaque |
|---|---|---|---|
| Óleo Retirado (L) | Card | `Óleo Retirado (L)` | topo, KPI |
| Graxa Retirada (kg) | Card | `Graxa Retirada (kg)` | topo, KPI |
| Qtd Retiradas | Card | `Qtd Retiradas` | topo, KPI |
| Média por Retirada — Óleo (L) | Card | `Média por Retirada — Óleo (L)` | topo, KPI |
| Média por Retirada — Graxa (kg) | Card | `Média por Retirada — Graxa (kg)` | topo, KPI |
| Consumo semanal — óleo (L) | Gráfico de linhas | `Óleo Retirado (L)` por `dCalendario[Semana]` | destaque principal, topo-esquerda |
| Consumo semanal — graxa (kg) | Gráfico de linhas | `Graxa Retirada (kg)` por `dCalendario[Semana]` | ao lado do gráfico de óleo |
| Retiradas por tipo | Rosca (donut) | `Qtd Retiradas Óleo`, `Qtd Retiradas Graxa` | ao lado dos gráficos de linha |
| Top TAG — óleo (L) | Barras horizontais | `Óleo Retirado (L)` por `fRetiradaLubrificante[TAGBruta]`, top N | meio, esquerda |
| Top TAG — graxa (kg) | Barras horizontais | `Graxa Retirada (kg)` por `TAGBruta`, top N | meio, centro |
| Retiradas por área | Barras horizontais | `Qtd Retiradas` por `dAreas[NomeArea]` | meio, direita |
| Detalhe das retiradas | Tabela | Lubrificante, Quantidade, TAGBruta, Área | base da página |

> Nota: dois gráficos de linha e dois de barra (óleo/graxa separados) em vez de um só, porque litros e quilos não podem ser somados/comparados no mesmo eixo (unidades diferentes) — ver Artigo IV.

## Layout (canvas 1280 × 900)

No Power BI Desktop: **guia Exibir → Formato da Página (ícone de pincel) → Tamanho da Página → Personalizado** → 1280 x 900. Depois, pra cada visual, use o painel **Formatar visual → Geral → Propriedades → Posição/Tamanho** e digite os valores exatos abaixo em vez de arrastar no olho — fica pixel-perfect e alinhado:

| Visual | X | Y | Largura | Altura |
|---|---|---|---|---|
| Cabeçalho (título + slicer de período) | 0 | 0 | 1280 | 64 |
| Filtros — Área | 16 | 64 | 1248 | 44 |
| Filtros — Lubrificante (com busca) | 16 | 108 | 1248 | 44 |
| Card: Óleo Retirado (L) | 16 | 152 | 237 | 84 |
| Card: Graxa Retirada (kg) | 269 | 152 | 237 | 84 |
| Card: Qtd Retiradas | 522 | 152 | 237 | 84 |
| Card: Média por Retirada — Óleo (L) | 774 | 152 | 237 | 84 |
| Card: Média por Retirada — Graxa (kg) | 1027 | 152 | 237 | 84 |
| Linha: Consumo semanal — óleo (L) | 16 | 248 | 405 | 210 |
| Linha: Consumo semanal — graxa (kg) | 437 | 248 | 405 | 210 |
| Rosca: Retiradas por tipo | 859 | 248 | 405 | 210 |
| Barras: Top TAG — óleo (L) | 16 | 470 | 405 | 210 |
| Barras: Top TAG — graxa (kg) | 437 | 470 | 405 | 210 |
| Barras: Retiradas por área | 859 | 470 | 405 | 210 |
| Tabela: Detalhe das retiradas | 16 | 692 | 1248 | 170 |

Sobra 38px embaixo (862 de 900 usados) — folga pra rodapé/fonte de dados se quiser adicionar depois, sem precisar recalcular tudo.

## Filtros / Slicers

| Filtro | Campo | Padrão (default) |
|---|---|---|
| Área | `dAreas[NomeArea]` | Todas |
| Lubrificante | `dLubrificantes[NomeLubrificante]` | Todos — slicer com busca habilitada (~19 valores distintos, chips sozinhos não escalam; no Power BI é a opção "Pesquisar" do próprio slicer de lista) |
| Período (slicer de data, no cabeçalho) | `dCalendario[Data]` | 01/01/2026 até a data mais recente carregada |

## Navegação

- Drill-through para: nenhum definido ainda — candidato natural seria uma página de detalhe por equipamento, dado o sinal de outlier (`EQ-201-LUB-01`)
- Bookmarks: nenhum definido

## Cores

Reaproveita a paleta já em uso na aba "Materiais" (EmpresaX Blue como cor principal). Nesta página, o significado de cor muda: **EmpresaX Blue = Óleo**, **Teal = Graxa** (categoria, não sequência) — consistente em todos os gráficos da página. Vermelho é reservado exclusivamente para sinalizar outliers/registros suspeitos (ex: `EQ-201-LUB-01`, registro "TESTE"), nunca usado para categoria comum.

## Versão Mobile

Necessária? Não — acesso confirmado apenas via desktop. Layout de 3 colunas mantido sem necessidade de versão single-column.

---
**Status:** Aprovado (spec) — Não implementado no .pbix ainda
**Aprovado por:** Marvin Teixeira, 2026-07-22
