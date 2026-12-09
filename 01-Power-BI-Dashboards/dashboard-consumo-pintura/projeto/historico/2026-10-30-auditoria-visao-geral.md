# Auditoria de design — página "Visão geral" (overview) — 30/10/2026

Método: leitura do `page.json`, dos 15 `visual.json` e dos DAX (`f_os_fechamento.tmdl`); sem captura de tela, então o layout foi reconstruído pelas posições. Contraste medido com `paleta.py`. Cores de tema (`ThemeDataColor`) não foram resolvidas ao hexadecimal exato; onde isso importa está marcado "verificar no Desktop". Números de referência: `qualidade/referencia-validacao.md` (29/10/2026, proposta aguardando aprovação).

Suposições: leitor = gestor do contrato (+ planejamento e controle), monitor, uso no fechamento de mês. Decisão = segurar ou liberar novas OS de pintura por área, olhando o consumo mensal contra a média contratual.

## Veredito

**Nota 4,5 / 10.** A página tem a matéria-prima certa (consumo por mês com linha de média, consumo por área, filtros de período e área), mas não responde à decisão: não diz se o consumo está acima ou abaixo da média nem em qual área agir. Os cartões misturam totais de 10 meses com a média de 1 mês, o KPI Custo por m² não aparece, há 6 visuais que repetem a mesma informação, e a marca EMPRESAX não está na página (o cabeçalho é um retângulo azul com texto "Consumo Pinturas - 2026 / PC&S - EMPRESAX", e o nome da página é "Consumo Pintura EmpresaX").

## Inventário (1600 × 900)

| Visual | Posição (x, y, l × a) | Tipo | Campo | Pergunta que responde |
|---|---|---|---|---|
| Faixa de cabeçalho | 24, 0, 815 × 81 | forma `#15538C` + caixa de texto branca | texto fixo | identidade (sem logo) |
| Filtro Período | 858, 1, 250 × 80 | segmentador dropdown, MesRotulo; exclui nov/dez de 2026 | d_calendario | recorte de meses |
| Filtro Área | 1124, 1, 224 × 80 | dropdown | Area | recorte de área |
| Filtro Tag | 1359, 4, 233 × 78 | dropdown | Tag | busca de item |
| Resumo | 24, 106, 623 × 128 | tabela de 1 célula, 12 pt | `Resumo Executivo Pintura` | frase-resumo |
| Valor consumido | 660, 106, 236 × 128 | cartão | Valor Executado Informado | total do período |
| Área pintada | 908, 106, 230 × 128 | cartão | Metragem Informada | m² |
| Média mensal contratual | 1150, 106, 223 × 128 | cartão | Media Mensal Contrato | referência |
| Fechamentos de OS | 1388, 106, 201 × 128 | cartão | Fechamentos de OS | contagem |
| Consumo por mês e média | 24, 258, 1113 × 330 | combinado coluna + linha | Executado, Média | tendência × média |
| Consumo por área | 1154, 257, 437 × 330 | barras horizontais | Executado por Area | ranking |
| Fechamentos de OS | 24, 606, 1113 × 294 | tabela detalhada (WO, data, área, descrição, solicitante, tag, executado, m²) | f_os_fechamento | lista |
| OS por área | 1154, 606, 437 × 294 | barras horizontais | Fechamentos por Area | ranking |

Total: 12 visuais de conteúdo (4 cartões, 1 resumo, 2 gráficos de valor, 1 de contagem, 1 tabela, 3 filtros), acima do teto de 4 a 8 do checklist.

## Contas (dados primeiro)

| Conta | Resultado | Leitura |
|---|---|---|
| Cartão "Valor consumido" (total jan–out) | R$ 3.358.919 | período de 10 meses |
| Cartão "Média mensal contratual" | R$ 6.206.897 / 60 = R$ 400.000,00 | referência de 1 mês |
| Dois cartões lado a lado | 3,36 mi × 0,40 mi | comparação de unidades diferentes; só com filtro de 1 mês fazem sentido |
| Ritmo acumulado | 10 × 400.000,00 = 4.000.000; 3.358.919 / 4.000.000 = 84,0% (R$ 0,64 mi abaixo) | a página não mostra isso; premissa: contrato contado desde jan/2026, **a confirmar (Q7)** |
| Mês acima da média | só jan: 479.760 / 400.000 = 119,9%; os demais ficam entre 60,4% (mar) e 93,4% (jul) | a linha da média mostra "abaixo" quase o ano todo |
| Custo por m² | 33,96 a 37,98 em todos os meses (média 35,98) | o custo é estável; o valor gasto varia com o m² |
| Concentração por área | ASSET INTEGRITY 2.055.504 / 3.358.919 = 61,2%; com DIGESTÃO e CLARIFICAÇÃO: 2.624.006 = 78,1%; 16 áreas | o ranking tem cauda longa de 13 áreas pequenas |
| Total x executado, set/2026 | 673.710 x 317.528: R$ 0,36 mi de diferença no mês | o gráfico usa Executado; é preciso dizer isso. Fora do consumo pela regra |
| out/2026 | 369.451 (92,4%) pode ser mês parcial (Q5/Q9) | a página não avisa; risco de ler out como "mês cheio" |

## O que manter

| Princípio | Onde |
|---|---|
| Executado como medida de consumo, regra do cabeçalho preservada | todos os visuais usam `Valor Executado Informado` |
| Coluna do mês + linha da média contratual no mesmo eixo | combo "Consumo por mês e média" |
| Barras horizontais ordenadas por valor para área (rótulos longos) | "Consumo por área" (ordem decrescente) |
| Eixo de valor oculto com rótulos diretos | combo e barras |
| Segmentador de Período que já esconde nov/dez (meses futuros) | slicer `MesRotulo` com filtro invertido |
| Resumo textual em DAX (`Resumo Executivo Pintura`), com tratamento de vazio | tabela de 1 célula (conceito, não o texto atual) |
| Formato pt-BR, Arial no tema, tabela de fechamentos como detalhe | tema `EmpresaXTheme`, tabela inferior |

## Achados por severidade

### Severidade 3 (grave)

1. **Total de 10 meses ao lado da média de 1 mês (camada C).** Cartões "Valor consumido" (3,36 mi) e "Média mensal contratual" (0,40 mi) sugerem uma comparação que não existe. KPI "Consumo vs média" (confirmado no brief) não está em nenhum cartão. Correção: um cartão único "Consumo do mês vs média": mês de referência, R$ executado, média, Δ em R$ e em %, com texto de status ("abaixo", "acima") e forma, não só cor; mais o acumulado no ano contra a média acumulada (pergunta ao usuário se o início do contrato é jan/2026).
2. **Custo por m² ausente (camada A).** É KPI confirmado, e a medida `Custo Executado por m²` existe, mas sem formato (aparece com casas soltas) e sem cartão. Há "Fechamentos de OS" (646), que não é KPI confirmado e confunde: 646 fechamentos x 620 OS distintas. Correção: trocar o cartão de fechamentos por Custo por m² (R$ 35,98, com sparkline mensal 34 a 38) e levar a contagem para a tabela ou dica.
3. **A decisão por área não está resolvida (camadas A e J).** "Por área" mostra o executado do período inteiro, sem a média nem a participação, e o ranking tem 16 barras num visual de 437 × 330. Não diz onde segurar/liberar. Correção: barras ordenadas das áreas com valor e % do total (61% em ASSET INTEGRITY), com o top 5 e "demais áreas"; qualquer coisa de "segurar/liberar" depende de regra do usuário (pergunta abaixo).
4. **Redundância pesada (camada F).** "OS por área" (contagem) repete a estrutura de "Consumo por área"; a tabela de 8 colunas repete o resumo; "Área pintada" e "Fechamentos" são cartões grandes (cerca de 28.000 px² cada) para um número. Seis dos 12 visuais mostram o mesmo recorte. "OS por área" ainda herda formatação copiada (selector para a medida `Media Mensal Contrato`, que não existe naquele visual). Correção em "Layout recomendado".
5. **Marca e topo fora do design system (camada B).** Sem assinatura EMPRESAX (obrigatória, 114 × 77); cabeçalho em `#15538C` (token é `#0057A5`; 1,10:1 entre eles, ou seja, uma terceira azul quase igual); título "Consumo Pinturas - 2026 / PC&S - EMPRESAX" fixo em 20 pt (o ano fica errado em 2027); nome da página "Consumo Pintura EmpresaX" (marca errada); a faixa ocupa só 815 px do topo e os filtros ficam sobre o fundo cinza. Correção: topo padrão do design system (assinatura, traço `#C5D8EA`, "Dashboard / Consumo Pintura" em `#135B93`), conteúdo a partir de y = 120.

### Severidade 2 (moderado)

6. **Linha de média quase invisível (camada D/E).** No combo, `strokeTransparency = 74` (a linha fica a 26% de opacidade); o rótulo da média é desligado e a série da média usa a cor de tema 9 clareada em 20%. Sem rótulo direto, o leitor depende da legenda. Se a cor for o amarelo/dourado do tema (`#EAAB00` a 2,03:1 sobre branco, **verificar no Desktop**), falha o 3:1 de elementos gráficos. Correção: linha tracejada sólida, na cor neutra escura (`#566978`, 5,69:1), rótulo direto "Média R$ 0,40 mi" na ponta, sem legenda.
7. **Rótulos das colunas em caixa de cor (camada G).** Os rótulos têm fundo (ColorId 2, -25%) e texto branco, com unidade em milhões e 2 casas; poluem as colunas. Correção: rótulo sobre a coluna em `text-primary`, formato "R$ 0,48 mi" (ou apenas o número com o título dizendo "R$ mi"), 14 px (10,5 pt).
8. **Número do cartão com cor de tema 0 (camada I).** O valor do cartão "Valor consumido" usa `ThemeDataColor 0` (branco no tema padrão) com fundo de cartão sem cor própria; se o fundo for claro, o valor some. **Verificar no Desktop**; independente disso, definir a cor de forma explícita (`text-primary` `#163247`).
9. **Títulos descritivos, não conclusivos (camada G).** "Valor consumido", "Consumo por área", "OS por área", "Fechamentos de OS" não dizem nada além do tema. Título dinâmico em DAX (exemplo: "Out/2026: R$ 0,37 mi, 92% da média") ou linha de resumo. O `Resumo Executivo Pintura` atual usa "fechamentos com diferença de conciliação" (633 de 646 na referência): ruído de qualidade de dados, sem relação com a decisão, e leva o leitor a desconfiar do todo. Remover da frase e deixar para a página "audit".
10. **Fundo e superfícies (camadas B e E).** Fundo da página `#DEDFE3` com 73% de transparência (resultado depende do tema, token é `#F3F7F9`); borda de cartão por tema (branco -10%); raio 5 (token: 6). Texto secundário `#65727A` sobre `#F2F3F4` dá 4,46:1 (abaixo de 4,5:1); sobre branco 4,95:1. Usar `#566978` (5,69:1 sobre branco).
11. **Filtros (camada H).** Três dropdowns sem filtro ativo visível além do dropdown fechado; "Tag" no topo é filtro de detalhe (busca de item), não de visão geral; título do filtro de Período está escondido (`header.show = false`) e o título do container é "Período" em 5 px de padding. Sem botão "Limpar filtros". Correção: Período e Área no topo; Tag vai para a página de detalhe ou só para a tabela; mostrar "Filtros ativos: ..." no resumo.
12. **Tabela de 1 célula com o resumo (camada G/I).** Usa um visual `tableEx` com cabeçalho e rolagem para uma frase de 12 pt; abaixo de 14 px (mínimo do design system) e sem alt text. Usar cartão de texto nativo (ou multi-row card) com a medida, 16 px.

### Severidade 1 (cosmético)

13. Sem *alt text* em nenhum visual; ordem de tabulação: filtros com `tabOrder` 0 e 9000, tabela sem ordem lógica.
14. Eixo do mês com rótulo `mmm/yy` do calendário (OK), mas sem aviso de mês parcial (out) nem de fechamentos futuros ocultos.
15. A tabela inferior tem 8 colunas, com colunas de largura fixa (236, 128, 123, 143 px); o Descricao é cortado e há ordenação por executado (bom, mas sem título dizendo "10 maiores").

## Histórias escondidas

| História | Evidência | Valor |
|---|---|---|
| O consumo fica abaixo da média quase o ano todo | só jan (119,9%) passa de 100%; acumulado 84,0% do ritmo contratual (premissa de início em jan/2026) | o gestor pode "liberar" sem saber que há folga; a pergunta de decisão é essa |
| Custo por m² é estável; o que muda é o volume | R$/m² 33,96 a 37,98 (±6%), m² de 26 mil (mar) a 51 mil (jan) | para segurar gasto, o controle é sobre volume de OS, não preço |
| Concentração | ASSET INTEGRITY 61,2%; 3 áreas 78,1%; 13 áreas somam 21,9% | o "onde segurar" se resolve olhando 3 áreas |
| Valor total x executado em set/2026 | R$ 0,68 mi x R$ 0,32 mi (R$ 0,36 mi de diferença) | execução pendente que pode cair em meses seguintes; o gráfico atual não revela (precisa de decisão do usuário se isso entra) |
| Mar a mai/2026 muito abaixo | 60,4%, 63,3%, 73,3% da média | possível represamento seguido de alta (jul 93,4%); sem causa nos dados |

## Layout recomendado (1600 × 900, tema claro)

```
y=0-100   [Assinatura EMPRESAX | traço | Dashboard / Consumo Pintura]        [Mês ▾] [Área ▾] [Limpar]
y=120     [ Frase-resumo dinâmica (1 linha, 16 px): "Out/2026: R$ 0,37 mi, 92% da média; acumulado 84%..." ]
y=170-290 [KPI 1: Consumo do mês vs média  ][KPI 2: Valor executado  ][KPI 3: m² executados ][KPI 4: Custo por m² ]
y=310-640 [ Colunas mensais + linha tracejada da média (10 meses)          ][ Barras: Consumo por área, top 8 + demais ]
y=660-880 [ Tabela: 10 maiores fechamentos do mês/filtro (detalhe sob demanda) ][ Observação de dados: corte, mês parcial ]
```

Ordem de leitura: resumo → 4 KPIs → mensal vs média → onde (área) → detalhe.

| Bloco | Conteúdo | Tipo | Observação |
|---|---|---|---|
| Topo | assinatura, traço, nome da área; Período (mês de referência, padrão = último mês fechado), Área; botão limpar filtros | nativo (imagem, caixa de texto, segmentadores, botão) | Tag sai da página |
| Resumo | frase dinâmica | nativo (cartão com `Resumo Executivo Pintura` reescrita sem "conciliação") | corte e mês parcial no texto |
| KPI 1 Consumo vs média | mês, R$ executado, média, Δ R$/%, texto "abaixo/acima" + seta | Deneb (bullet: barra do executado + marcador da média) ou nativo com cartão + KPI | status por texto e forma, não só cor |
| KPI 2 e 3 | Valor Executado (R$), m² executados, cada um com sparkline mensal | nativo (cartão/KPI com tendência) ou Deneb | mesmo anatomia dos 4 cartões |
| KPI 4 Custo por m² | R$ 35,98 com faixa 34 a 38 | nativo | formato `R$ #,##0,00` |
| Mensal x média | colunas azul de marca (`#0057A5`), mês selecionado em destaque, linha tracejada `#566978` com rótulo direto, eixo Y a partir de zero | Deneb (destaque do mês + rótulo direto + lacuna de mês sem dado) | fallback nativo: combo com linha opaca |
| Por área | barras horizontais ordenadas, valor e % do total no rótulo, top 8 + "demais áreas", mesma escala | nativo (barras) | clicar filtra a página |
| Detalhe | 10 maiores fechamentos com WO, área, descrição, executado, m² | nativo (tabela) | detalhe sob demanda; resto em drill-through/página `detail` |
| Rodapé | "Dados até <data de corte> · fonte: Consumo Pintura.xlsx (SharePoint)" | nativo (caixa de texto + medida) | depende de Q5 |

Removidos: cartão "Fechamentos de OS" (vira coluna da tabela), "OS por área" (contagem; se o gestor precisar, vai à dica do gráfico de área), tabela de resumo de 1 célula, faixa azul `#15538C`, filtro Tag, rótulos em caixa de cor. Visuais principais: 4 KPI + 2 gráficos + 1 tabela = 7.

## Proposta priorizada

1. Dados e KPI: criar o cartão "Consumo do mês vs média" (usar `Variacao Mensal Execucao` como base é diferente; a comparação com a média é nova, mas é KPI confirmado) e o formato de Custo por m²; tirar "conciliação" do resumo.
2. Mensagem e cor: título/resumo dinâmico; linha da média visível e rotulada; destaque só no mês selecionado.
3. Layout: grade acima, topo padrão do design system, 7 visuais.
4. Limpeza: remover os 5 itens listados.
5. Acessibilidade: texto secundário `#566978`, alt text, ordem de tabulação, fontes mínimo 14 px.

## Perguntas ao usuário (não inventar)

| # | Pergunta | Recomendação |
|---|---|---|
| P1 | Início do contrato (data) e dono do valor R$ 24 mi / 60 meses? | Sem a data, "acumulado vs média" fica como suposição (jan/2026). Mostrar só o mês até responder. |
| P2 | Out/2026 é parcial? Qual o dia de corte? (Q5/Q9) | Se for, marcar o mês com "parcial" e não comparar com a média. |
| P3 | Existe regra para "segurar" ou "liberar" (percentual da média por área, limite, orçamento por área)? | Não há meta por área nos dados; mostrar participação e deixar a regra com o gestor. |
| P4 | O valor total informado (R$ 3,81 mi) e o executado (R$ 3,36 mi) importam para a decisão (compromisso futuro)? | Se sim, uma segunda série "total informado" opcional, por pedido do usuário; hoje fica fora. |
| P5 | O mês de referência deve ser o último fechado por padrão? | Sim, com Período ainda livre. |
| P6 | A frase-resumo pode citar a área líder e sua participação? | Sim (já existe no DAX atual). |
