# Sugestões visuais, animações e desenhos — Visão geral — 30/10/2026

Base: protótipo `prototipos/visao-geral/` (lido, não editado). Hoje ele tem **zero animação** (só `:hover` com `brightness`) e **nenhum `prefers-reduced-motion`**. Cores medidas com `paleta.py`: `#0057A5` 7,22:1, `#6791C0` 3,29:1, `#566978` 5,69:1 sobre branco (ok). Atenção: coluna selecionada x média (`#0057A5` x `#566978`) tem ΔE 8,5 em tritanopia; a média é tracejada e rotulada, então a forma cobre.

Premissa: painel de **monitoramento** no fechamento do mês (Tufte/Few prevalecem). Decoração só entra se não gastar espaço nem atenção; Borkin 2013 e Bateman 2010 mostram ganho de memorização com imagens, mas isso vale para comunicação pontual, não para uso mensal repetido.

## O que o Power BI realmente suporta (honestidade)

| Recurso | Dá? |
|---|---|
| Animação de entrada de colunas, contagem dos KPIs, transição suave de valores | **Não.** Visual nativo anima pouco e sem controle; o Deneb redesenha o gráfico, sem interpolação de dados |
| Hover/realce, tooltip de página, seleção cruzada | **Sim** (nativo e Deneb: opacidade por seleção, `cursor: pointer`) |
| Bookmarks e botões (estado "limpar") | **Sim** |
| Transição entre páginas | Não existe nativamente |
| SVG/imagem em cartão ou caixa de texto | **Sim**, estático (imagem ou SVG por medida DAX em cartão de imagem) |
| Formatação condicional (cor, ícone) | **Sim**, em cartões, tabelas e KPI |
| Ícones de seta ▲▼ | **Sim**, como caractere no texto da medida (já no protótipo) |

Consequência: **animações do protótipo não existem no Power BI.** Se entrarem no protótipo, o rodapé precisa dizer "só no protótipo", ou o usuário aprova algo que não receberá.

## As 3 recomendadas primeiro (impacto alto, risco baixo)

| # | Ideia | Por quê |
|---|---|---|
| 1 | **Marca do mês selecionado + feedback de filtro** (item 9) | Já existe no protótipo; é o que mais ajuda a decidir e funciona igual no Power BI |
| 2 | **Faixa de contexto da média: preencher o espaço acima/abaixo da linha com tom suave** (item 8) | Mostra "acima/abaixo" de relance sem texto; 1 camada Deneb |
| 3 | **Seta ▲▼ + texto "abaixo/acima" com ícone de forma no KPI 1** (item 5) | Status redundante (WCAG 1.4.1), já nativo, custo zero |

## Catálogo (12 ideias)

### (a) Microinterações e animações

| # | O que é | Ajuda a decidir? | Protótipo | Power BI | Esforço | Risco | Recomendação |
|---|---|---|---|---|---|---|---|
| 1 | Realce suave ao passar o mouse/selecionar (colunas e barras de área escurecem, as outras esmaecem a ~45%) | Sim: mostra qual recorte está ativo (Nielsen 1, Norman: feedback) | `transition: opacity .15s` nas `.col`/`.linha`; hoje só `brightness` | Nativo: realce padrão (ok). Deneb: condição de opacidade por seleção | P | Baixo | **Fazer** |
| 2 | Entrada das colunas crescendo de baixo (0,4 s, escalonada) | Não, é estética | `@keyframes` com `transform: scaleY` | **Inviável** (Power BI não anima; Deneb sem transição de dado) | P (só protótipo) | Cinético atrai o olho para todas as colunas ao mesmo tempo; custo de atenção a cada filtro | **Não fazer** (promete algo que não chega ao produto) |
| 3 | Contagem dos KPIs (número sobe de 0 ao valor) | Não; atrasa a leitura do valor exato e o gestor lê no fechamento, várias vezes | `requestAnimationFrame` | **Inviável** | P | Valor intermediário pode ser lido como real (risco de dado errado) | **Não fazer** |
| 4 | Transição ao trocar mês/área: manter a posição e escala dos eixos e esmaecer só o que muda (0,15 s) | Sim, pela estabilidade espacial (layout não pula) | `transition` de `width` nas barras da área e `fill` nas colunas | Nativo: barras sem animação, mas escala estável se o eixo for fixo; ajustar eixo máximo fixo nas barras por área | P | Baixo | **Opcional** (só o ganho de escala fixa vale no Power BI) |

### (b) Desenhos e ícones

| # | O que é | Ajuda a decidir? | Protótipo | Power BI | Esforço | Risco | Recomendação |
|---|---|---|---|---|---|---|---|
| 5 | Seta ▲/▼ e rótulo "acima/abaixo" nos KPIs (já existe), reforçar no KPI 1 com ícone de forma maior | Sim: cor não é o único meio | Texto já presente; aumentar a seta do KPI 1 | **Nativo**: caractere na medida DAX; ou formatação condicional com ícone | P | Baixo; manter cor neutra (sem meta, não pintar verde/vermelho, Artigo VIII) | **Fazer** |
| 6 | Selo "mês em andamento? a confirmar" no mês de outubro (contorno tracejado já existe) | Sim: evita ler out como mês cheio (achado 14 da auditoria) | Contorno tracejado + texto "a confirmar" (já feito) | Deneb: camada `rect` tracejada; nativo: texto na medida | P | Baixo; remover quando Q5/Q9 for respondida | **Fazer** (já no protótipo) |
| 7 | Ícone por KPI (cifrão, régua m², etiqueta de custo) | Não: o título já diz o que é; 4 ícones tiram atenção e espaço (Few, erro 11) | Pictogramas SVG de 1 traço em `#566978` | Nativo possível (imagem), mas aumenta manutenção e o alt text | P | Poluição; compete com o número de 40 px | **Não fazer** |
| 8b | Ilustração leve de pintura (pincel, rolo, peça com respingo) em traço da marca | Só estética; valor de memorização (Borkin) se o painel fosse apresentado, não monitorado | SVG de traço fino no canto vazio do topo | Imagem estática em caixa de texto; sem animar | M | A marca EMPRESAX tem vedações (sem recompor; nada junto à assinatura) e o espaço é do dado; risco de parecer infantil num contrato de R$ 24 mi | **Não fazer** no painel; **opcional** na capa se existir uma página de abertura |

### (c) Detalhes de gráfico

| # | O que é | Ajuda a decidir? | Protótipo | Power BI | Esforço | Risco | Recomendação |
|---|---|---|---|---|---|---|---|
| 8 | **Faixa da média:** tom azul-claro muito suave acima da linha da média (excedente) e só a linha tracejada abaixo; rótulo "Média R$ 0,40 mi" já direto | Sim: separa "acima" de "dentro" sem ler números; só jan passa de 100% (119,9%) | Um `rect` atrás das colunas, `#EEF4F9` | **Deneb**: camada `rect` com `y2` fixo na média. Nativo: inviável | M | Baixo; manter ≤ 1 tom e não pintar de vermelho (sem meta) | **Fazer** (a 2ª das 3 recomendadas) |
| 9 | **Marca do mês selecionado:** coluna em `#0057A5`, rótulo em negrito e mês no eixo em negrito (já feito), mais o texto do filtro ativo no título | Sim: mostra o que está filtrado (Nielsen 1) | Já no protótipo | Deneb: condição de cor por seleção/parâmetro; nativo: realce | P | Baixo | **Fazer** (a 1ª das 3) |
| 10 | Anotação direta no gráfico mensal: uma frase curta ao lado do pico ("jan: 120% da média") | Sim, conta a história (Knaflic), mas o texto precisa ser dinâmico | Texto SVG com seta fina | Deneb: camada `text` alimentada por dado; verificar para não cobrir o rótulo do valor | M | Anotação fixa fica errada no mês seguinte; só se for calculada | **Opcional** |
| 11 | Estado vazio ilustrado ("Nenhum fechamento de X em Mês") | Sim: não deixar visual em branco (Nielsen 9); traço simples, sem desenho decorativo | Já há texto na tabela; adicionar o mesmo nas barras de área | Nativo: não há estado vazio personalizado em tabela; usar título/medida de texto condicional | P | Baixo; ilustração aumentaria o ruído | **Fazer** só o texto, **sem ilustração** |

### (d) Acessibilidade e movimento

| # | O que é | Ajuda? | Protótipo | Power BI | Esforço | Risco | Recomendação |
|---|---|---|---|---|---|---|---|
| 12 | **`prefers-reduced-motion` e daltonismo:** desligar toda transição se o sistema pedir; status por forma e texto, não só cor | Sim (WCAG 2.3.3 e 1.4.1) | `@media (prefers-reduced-motion: reduce) { *{transition:none!important;animation:none!important} }` e checagem das cores | No Power BI não há animação a desligar; o requisito se cumpre por não animar. Daltonismo: azul `#0057A5` x `#6791C0` ΔE ≥ 19 em todas as simulações | P | Nenhum | **Fazer** (obrigatório se qualquer animação do protótipo ficar) |

## O que fica de fora e por quê

| Ideia | Motivo |
|---|---|
| Entrada animada das colunas e contagem dos KPIs | Não existe no Power BI; no protótipo só enganaria a aprovação; atrasa a leitura |
| Ícone por KPI | Título já identifica; ocupa espaço do número |
| Ilustração de pintura/tinta/peça | Decoração sem função; vedações da marca; espaço é do dado |
| Gauge ou velocímetro para "consumo vs média" | Pior leitura que o número com Δ; o bullet do KPI 1 já cobre |
| Verde/vermelho no Δ do consumo | Sem meta por área, "acima da média" não é "ruim"; manter cor neutra (Artigo VIII) |

## Perguntas ao usuário

| # | Pergunta | Recomendação |
|---|---|---|
| S1 | O painel será usado também em apresentação (reunião de contrato) além do monitoramento mensal? | Se sim, vale uma capa ou página de abertura com um elemento visual leve (item 8b opcional); a Visão geral continua limpa |
| S2 | Faixa suave acima da média (item 8) pode ser lida como "alerta"? | Usar tom neutro azul-claro, sem vermelho, até existir regra do gestor (P3 da auditoria) |

## Ordem sugerida de implementação

1. Itens 1, 9, 5 e 6 (já no protótipo ou triviais).
2. Item 8 (faixa da média) no spec Deneb de colunas mensais.
3. Item 11 (texto de estado vazio) e 12 (`prefers-reduced-motion` no protótipo, mesmo sem animação, por segurança).
4. Item 10 só depois de a medida dinâmica de destaque existir.
