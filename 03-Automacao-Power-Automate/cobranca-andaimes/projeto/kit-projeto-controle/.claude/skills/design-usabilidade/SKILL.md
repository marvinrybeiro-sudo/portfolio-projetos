---
name: design-usabilidade
description: Usabilidade, interação, carga cognitiva, tipografia e acessibilidade (WCAG 2.2) para relatórios e telas interativas. Baseada em Nielsen, Norman, Fitts, Hick-Hyman, Miller, Cowan, Sweller, Tinker & Paterson e W3C. Usar ao avaliar filtros, botões, cartões clicáveis, dicas de contexto, legibilidade, contraste e uso por pessoas com daltonismo ou baixa visão.
---

# Usabilidade e acessibilidade

## 1. As 10 heurísticas de Nielsen (1994, revisadas pelo NN/g) — aplicadas a dashboards

| # | Heurística | Em um relatório Power BI |
|---|---|---|
| 1 | Visibilidade do estado do sistema | Mostrar filtros ativos, data de referência, data da última atualização; cartão selecionado deve parecer selecionado |
| 2 | Correspondência com o mundo real | Termos do usuário ("vencida", "esta semana"), não do banco de dados (`Tag_eAM`, nome técnico de coluna); unidades por extenso na primeira vez |
| 3 | Controle e liberdade | Botão "Limpar filtros"; voltar do drill-through; desfazer seleção com novo clique |
| 4 | Consistência e padrões | Mesma cor = mesma categoria em todas as páginas; mesma anatomia de cartão; mesmos períodos |
| 5 | Prevenção de erros | Data de referência com padrão "hoje"; segmentadores sem combinações vazias |
| 6 | Reconhecer em vez de lembrar | Legenda direta, siglas explicadas na dica, meta visível ao lado do valor |
| 7 | Flexibilidade e eficiência | Busca por TAG; Ctrl+clique para seleção múltipla; atalhos para o caso frequente |
| 8 | Estética e design minimalista | Cada elemento compete pela atenção: retirar o que não ajuda a decidir |
| 9 | Ajudar a reconhecer e corrigir erros | Estado vazio explicado ("Nenhum item vencido com estes filtros"), não um visual em branco |
| 10 | Ajuda e documentação | Dica de contexto com definição da medida; página "Sobre os dados" |

**Escala de severidade (Nielsen):** 0 não é problema · 1 cosmético · 2 menor · 3 grave · 4 catastrófico (impede a decisão ou leva a decisão errada). Considerar frequência, impacto e persistência.

## 2. Don Norman — *The Design of Everyday Things* (1988/2013)

- **Affordance e significante:** o que é clicável precisa **parecer** clicável (cursor, destaque ao passar o mouse, texto "clique para filtrar"). Cartões clicáveis sem sinal não são descobertos.
- **Feedback:** toda ação tem resposta imediata e visível (o cartão clicado fica destacado e os demais esmaecem).
- **Mapeamento:** o controle fica perto do que controla; filtros que valem para a página ficam no topo/lateral, não dentro de um visual.
- **Restrições:** limitar opções que levam a estado inválido.
- **Modelo mental:** a hierarquia exibida tem de bater com a forma como o usuário pensa o negócio.
- **Golfo de execução e de avaliação:** quão difícil é descobrir **como** filtrar, e quão difícil é ver **se** o filtro funcionou.

## 3. Leis quantitativas de interação

- **Fitts (1954):** o tempo para atingir um alvo cresce com a distância e diminui com o tamanho. Alvos clicáveis grandes e perto de onde o olho está.
- **Hick-Hyman (1952/1953):** o tempo de decisão cresce com o log do número de opções. Segmentador com 60 itens → busca ou hierarquia; menus curtos.
- **Memória de trabalho:** Miller (1956) falou em 7 ± 2; Cowan (2001) mostrou que o limite real é **~4 blocos**. Não exigir que o usuário guarde o número de um cartão para comparar com outro distante — colocar lado a lado.
- **Carga cognitiva (Sweller, 1988):** reduzir a carga **estranha** (decifrar siglas, buscar legenda, conferir períodos diferentes) para sobrar capacidade para a carga **relevante** (entender a situação).

## 4. Tipografia e leitura

- **Caixa alta** reduz a velocidade de leitura de texto corrido (Tinker & Paterson): a palavra perde o contorno. Usar só em rótulos curtos (o design system do projeto diz o mesmo).
- **Tamanho mínimo:** rótulos de dados e eixos ≥ ~9–10 pt no Power BI na resolução de uso; texto de corpo ≥ 12 px na web. Conferir no tamanho real (tela do usuário, projetor).
- **Números:** alinhar à direita em tabelas; mesma quantidade de casas decimais na mesma coluna; padrão pt-BR (456,8); unidade no cabeçalho, não repetida em cada célula.
- **Hierarquia tipográfica:** no máximo 3–4 tamanhos por página; peso (negrito) para títulos e números-chave.
- **Arredondar** para o nível que serve à decisão (Few: precisão excessiva).

## 5. Acessibilidade — WCAG 2.2 (W3C, 2023)

| Critério | Exigência | Como verificar |
|---|---|---|
| **1.4.1 Uso da cor** | A cor não pode ser o único meio de transmitir informação | Status com ícone/forma/texto além da cor; linhas com rótulo direto ou tracejado diferente |
| **1.4.3 Contraste (mínimo)** | Texto ≥ **4,5:1**; texto grande (≥ 18,66 px negrito ou ≥ 24 px) ≥ **3:1** | `python -I .claude/skills/design-auditoria/scripts/paleta.py contraste <texto> <fundo>` |
| **1.4.11 Contraste não textual** | Elementos gráficos necessários para entender o dado (barras, linhas, marcadores) e controles ≥ **3:1** com o fundo | `paleta.py paleta <cores> --fundo <fundo>` |
| **2.5.8 Tamanho do alvo (mínimo)** | Alvos ≥ **24 × 24 px** (CSS) | Cartões, botões, ícones de expandir +/− |
| **1.1.1 Conteúdo não textual** | Alternativa em texto | *Alt text* nos visuais do Power BI |
| **2.4.3 Ordem do foco** | Ordem de navegação por teclado lógica | Ordem de tabulação no painel Seleção do Power BI |

**Daltonismo:** ~8% dos homens. Simular protanopia, deuteranopia e tritanopia (o script faz isso) e checar se as cores de status ainda se distinguem. Pares de risco: vermelho × verde, verde × marrom, azul × roxo, cinza × verde-claro.

**Tema escuro:** mais difícil atingir 4,5:1 com textos cinza pequenos; cores saturadas "vibram" sobre fundo escuro; projetores e impressão perdem contraste. Para relatório que vai para reunião, ter um tema claro.

## 6. Interação em dashboards

- **Filtros visíveis:** quando um clique filtra a página, alguma coisa precisa dizer "filtrado por: Vencidas".
- **Estado vazio** útil (mensagem, não visual em branco).
- **Dica de contexto** = detalhe sob demanda (Shneiderman). O que vai para a dica pode sair da tela principal.
- **Estabilidade espacial:** filtros não devem fazer o layout pular; fixar a escala quando a comparação entre filtros importa.
- **Tempo de resposta (Nielsen, 1993):** ~0,1 s parece instantâneo; ~1 s mantém o fluxo; > 10 s perde a atenção. Visual pesado é problema de usabilidade, não só de desempenho.

## 7. Checklist

- [ ] Clicáveis parecem clicáveis e dão retorno visível?
- [ ] Filtros ativos, data de referência e atualização estão visíveis?
- [ ] Há como voltar ao estado inicial em 1 clique?
- [ ] Siglas e unidades explicadas (dica ou rótulo)?
- [ ] Contraste de texto ≥ 4,5:1 e de marcas gráficas ≥ 3:1 (medido, não estimado)?
- [ ] Nada depende só da cor; cores de status passam na simulação de daltonismo?
- [ ] Alvos ≥ 24 px; caixa alta só em rótulos curtos; fontes legíveis no meio real?
- [ ] Estados vazios explicados?
