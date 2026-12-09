---
name: design-dashboards
description: Projeto e crítica de dashboards e relatórios executivos — hierarquia, contexto (meta, tendência, comparação), proporção dados-tinta, pequenos múltiplos, títulos com conclusão e narrativa. Baseada em Few, Tufte, Shneiderman, Knaflic, Cairo, Munzner, Kong et al. e Borkin et al. Usar ao montar, revisar ou reorganizar uma página de Power BI, um painel ou um slide com KPIs.
---

# Dashboards — do número à decisão

## 1. Antes do layout: a pergunta (Munzner, modelo aninhado, 2014)

Validar em camadas, de fora para dentro:
1. **Domínio:** quem usa, que decisão toma, com que frequência? (No framework deste projeto: `dashboard-brief` — Artigo I da constituição.)
2. **Abstração:** quais dados e tarefas (comparar, achar exceção, acompanhar tendência, localizar um item)?
3. **Codificação:** que gráfico e interação respondem a essa tarefa?
4. **Implementação:** desempenho, ferramenta.

Um erro numa camada de fora não se corrige com acabamento numa de dentro. Gráfico bonito para a pergunta errada continua errado.

## 2. Stephen Few — *Information Dashboard Design* (2006/2013)

**Definição:** exibição visual da informação mais importante para atingir um ou mais objetivos, **numa única tela**, para ser **monitorada de relance**.

**Os 13 erros comuns (Few):**
1. Passar de uma tela (rolagem esconde informação).
2. **Contexto insuficiente** — número sem meta, sem tendência, sem comparação.
3. Detalhe ou precisão em excesso (R$ 56.517,41 onde "R$ 0,15 Mi" basta).
4. Medida ruim (valor absoluto quando o que importa é % ou desvio da meta).
5. Mídia de exibição inadequada (gauge, pizza, 3D).
6. **Variedade sem propósito** (um tipo de gráfico diferente em cada cartão).
7. Mídia mal desenhada (rótulos ilegíveis, eixos confusos).
8. Codificação quantitativa imprecisa (área, eixo cortado em barra).
9. Arranjo ruim (o mais importante fora da área nobre; o que se compara fica longe).
10. **Destaque ineficaz ou ausente** — tudo com o mesmo peso.
11. Decoração inútil (ícones, fundos, molduras pesadas, sombras).
12. Uso excessivo ou errado de cor.
13. Visual pouco atraente (o que também reduz a confiança).

**Ferramentas de Few:**
- **Bullet graph:** barra do valor + marcador da meta + faixas qualitativas em tons de cinza. Substitui o gauge em bem menos espaço.
- **Sparkline** (Tufte, *Beautiful Evidence*, 2006): linha do tamanho de uma palavra ao lado do número — tendência sem eixo.
- **KPI completo** = valor + período + meta/referência + variação (Δ) + status codificado (cor **e** forma/texto).

## 3. Edward Tufte

- **Proporção dados-tinta** (*The Visual Display of Quantitative Information*, 1983): maximizar a tinta que mostra dado; apagar o que é redundante (grade pesada, eixo + rótulo em todos os pontos, bordas duplas, "R$" em cada marca do eixo).
- **Chartjunk:** decoração que não informa (3D, texturas, ícones gratuitos).
- **Pequenos múltiplos** (*Envisioning Information*, 1990): a mesma estrutura de gráfico repetida, com **mesmos eixos**, para comparar de relance.
- **1 + 1 = 3:** duas linhas pesadas próximas criam um terceiro elemento visual (o vão entre elas). Separadores grossos fazem ruído.
- **Lie factor:** tamanho do efeito no gráfico ÷ tamanho do efeito nos dados ≈ 1.
- **Integridade:** mostrar o contexto (o período anterior, a meta); rotular direto em vez de legenda.

**Nuance com evidência (não ser dogmático):**
- Borkin et al. (IEEE VIS 2013, *What makes a visualization memorable?*) e Bateman et al. (CHI 2010, *Useful junk?*): imagens e elementos humanos aumentam a **memorização**, sem prejudicar muito a leitura. Para painel de **monitoramento**, prevalece Tufte/Few; para **comunicação** (apresentação única), um elemento visual de destaque pode valer a pena.
- Remover redundância não é remover **toda** redundância: cor + texto no status é redundância **boa** (acessibilidade).

## 4. Ben Shneiderman — mantra da busca visual (1996)

**"Visão geral primeiro, zoom e filtro, depois detalhes sob demanda."**
- Página inicial = visão geral (KPIs, exceções).
- Segmentadores e clique nos visuais = zoom/filtro.
- Dica de contexto, drill-through e páginas de detalhe = detalhes sob demanda — e o que vai para a dica **sai** da tela principal.

## 5. Cole Nussbaumer Knaflic — *Storytelling with Data* (2015)

1. **Entender o contexto:** quem, o quê, como. Ter a "ideia principal" em uma frase.
2. **Escolher o visual certo** (texto simples para 1–2 números; barras e linhas para o resto).
3. **Tirar o excesso** (Gestalt, alinhamento, espaço em branco, contraste).
4. **Focar a atenção** (pré-atentivos: cor, tamanho, posição — cinza no resto).
5. **Pensar como designer** (affordances, acessibilidade, estética).
6. **Contar a história** (início–meio–fim; o título diz a conclusão).

**Títulos com conclusão:** "Aderência subiu de 38% para 61%, mas segue 19 p.p. abaixo da meta" em vez de "PLANEJAMENTO". Kong, Liu & Karahalios (CHI 2018) mostraram que o título muda **o que o leitor lembra** do gráfico — então o título precisa ser fiel ao dado (sem viés) e verificável na própria tela.

Em painel que se atualiza sozinho (Power BI), o título com conclusão precisa ser **dinâmico** (medida DAX de texto ou título condicional) ou ficar numa linha de resumo; título fixo com conclusão fica errado no mês seguinte.

## 6. Alberto Cairo — *The Truthful Art* (2016)

Cinco qualidades: **verdadeiro** (dados corretos e honestos), **funcional** (forma serve à tarefa), **belo**, **revelador** (mostra o que não se veria numa tabela) e **esclarecedor** (muda o entendimento para melhor). Usar como último filtro da revisão: se não for verdadeiro, nada mais importa.

## 7. Layout e hierarquia

- **Área nobre:** canto superior esquerdo e primeira faixa (leitura em F/Z — estudos de rastreamento ocular do Nielsen Norman Group). Ali vai o que define a decisão.
- **Tamanho = importância** (Few). Um cartão grande para 2 números de baixa relevância desperdiça a tela.
- **Grade:** mesmas larguras e alinhamentos; o que se compara fica **lado a lado e alinhado** (meses um sob o outro).
- **Consistência:** o mesmo componente (cartão de KPI) tem sempre a mesma anatomia — título, valor, unidade, período, referência, Δ, status.
- **Data de corte e fonte** visíveis ("Dados até 30/09/2026 · atualizado em 20/10").
- **4–8 visuais principais por página** (checklist do projeto). Além disso, dividir em páginas ou levar para drill-through.
- **Densidade:** espaço em branco é estrutura, mas uma área vazia grande dentro de um cartão é espaço desperdiçado.

## 8. Narrativa do painel

Procurar ativamente as **ligações entre cartões** — normalmente é aí que está a mensagem que o executivo precisa:
- causa × efeito (causas de um desvio × indicador que mede a responsabilidade);
- mesma queda em vários indicadores no mesmo mês;
- recurso × resultado (efetivo abaixo do plano × produtividade).

Uma linha de resumo no topo (o pior, o melhor, a ação) costuma valer mais que mais um gráfico.

## 9. Checklist de página

- [ ] A página responde a perguntas listadas no brief? Cada visual tem uma pergunta?
- [ ] Cabe numa tela, sem rolagem?
- [ ] Todo KPI tem período, referência (meta/ano anterior), Δ e status redundante?
- [ ] O que mais importa está na área nobre e com o maior tamanho?
- [ ] Gráficos comparáveis estão alinhados e com mesmos eixos?
- [ ] Dados-tinta: nada que mostre a mesma coisa duas vezes sem motivo?
- [ ] Títulos dizem a conclusão (ou há uma linha de resumo)? São dinâmicos se o dado muda?
- [ ] Data de corte e fonte visíveis?
- [ ] Visão geral → filtro → detalhe sob demanda?
