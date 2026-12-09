# Design System — Dashboard Consumo Pintura (marca EMPRESAX)

Sistema visual do relatório interno, derivado do *Manual de Identidade Visual EMPRESAX* fornecido pelo usuário. O manual tem 17 páginas; como os textos estão convertidos em vetores no PDF, foi revisado visualmente página a página.

> **Nota do kit:** versão do design system EMPRESAX usada no projeto de origem (tokens de 23/10/2026). Os textos de aplicação (topo, status, escala) foram escritos para um relatório de **prazos de calibração**: mantenha marca, tipografia, cor de marca, neutros, raios e escala; **redefina a semântica das cores de status** para o seu domínio e meça os contrastes. Referências ao site `index.html`, ao arquivo `empresax-assinatura-cor.png` de 2224 × 1500, ao protótipo do cabeçalho e ao wireframe do projeto de origem apontam para a pasta de origem (`...\CentralBalancas\design-system-empresax\`), que não vem no kit; os tokens de máquina estão em `design-system-empresax/tokens.json` (e `tokens.css`). Nome de área/traço divergentes do manual dependem de aval da Comunicação antes de publicar.

## Marca e aplicação

Alinhado às decisões do usuário de 23/10/2026, aplicadas no design system corporativo v0.3 (site `index.html` do design system, seções 04 e 11, na pasta de origem). Nada disso substitui a aprovação da Comunicação EMPRESAX.

- Usar a marca institucional completa EMPRESAX (retângulo arredondado, wordmark EMPRESAX, linha horizontal e marcas EmpresaX, Parceira-A e Parceira-B), sem redesenhar, decompor, substituir ou recompor as marcas.
- **Arquivo da marca (decisão 5):** PNG da extração vetorial do manual (`empresax-assinatura-cor.png` da pasta de origem do design system, 2224 × 1500, sem margem), até chegar o master vetorial oficial da Comunicação. No Power BI vai reamostrado a 4× do tamanho de uso: `assets/empresax-assinatura-cor-456.png` (456 × 308, fundo transparente), registrado como `EmpresaXLogo.png`. O recorte raster antigo `assets/empresax-consortium-logo.png` (825 × 564, com margem) fica só como histórico.
- **Tamanho mínimo em tela (decisão 6):** assinatura com **≥ 113 px de largura** na página de 1600 × 900 (30 mm a 96 ppi, p. 10). No dashboard: caixa de 114 × 77 sem preenchimento interno, com a mesma proporção do PNG.
- **Nome da área (decisão 7, modelo da p. 16):** "Dashboard / Consumo Pintura" ao lado da assinatura, **#135B93, negrito, caixa alta e baixa, em 2 linhas**, centrado na altura dela. O **nome da página fica fora da composição**: nas páginas com menu, o botão da página atual já mostra o nome; na Visão Operacional, que não tem menu, aparece um título à parte, a 40 px do descritor. Sem logotipo próprio para área, diretoria ou equipe; logotipagem com nome de área é pedida à Comunicação (p. 16).
- **Traço vertical (decisão 8):** `#C5D8EA`, 1 px, mais baixo que a assinatura (1 × 66 para 77 px de assinatura), a 10 px dela. **Diverge da p. 16** (cinza K30, ~1,5 pt, ~1,3 × a altura da assinatura): foi escolha do usuário e vai junto no pedido de aprovação à Comunicação.
- Usar a versão colorida sobre fundo claro. Para fundos escuros, usar a versão negativa oficial sem mudar as proporções. A aplicação em preto e branco é permitida conforme a página de exemplos (pp. 4–6 e 11).
- **Vedações da p. 7** (valem para comunicação externa e interna): distorcer na vertical ou na horizontal; retirar o retângulo ou a linha horizontal entre EMPRESAX e as marcas do consórcio; excluir ou separar EmpresaX, Parceira-A e Parceira-B e usar só EMPRESAX (exceto sinalização e peças internas, pp. 11–14).
- **Outras regras do manual:** não alterar a tonalidade das cores da marca, inclusive sobre fundos coloridos (p. 6); não alterar proporções nas versões P&B e negativa (p. 5); não alterar tamanho, cores ou proporções nas aplicações de parceria (p. 15).
- **Boas práticas (não estão no manual):** não inclinar nem girar; sem sombra, contorno extra, brilho, transparência ou efeito 3D; sem foto ou textura atrás da assinatura; sem recorte de print ou JPEG de baixa resolução; não usar as cores das marcas parceiras fora da assinatura.
- Preservar a área de respiro X ao redor da assinatura, onde X corresponde à altura da letra A do wordmark (p. 8): 0,239 × a altura da assinatura (18,4 px com 77 px; no dashboard o conteúdo começa 19 px abaixo dela).

## Tipografia

- **Família institucional:** Helvetica (p. 3).
- **Substituta prática para o Power BI/web:** Arial, por disponibilidade e desenho próximo. A substituta não é uma declaração de que Arial seja a fonte oficial.
- Títulos em negrito; textos e rótulos em regular. Usar caixa alta e espaçamento de letras somente em rótulos curtos, não em frases ou conteúdos extensos.
- **Escala (página 1600 × 900, revisada em 20/10/2026):** **14 px** (10,5 pt nativo) é o mínimo, para metadados — legendas, detalhes, eixos, contagens, selos e frases de apoio; **16 px** (12 pt) para o conteúdo principal — nomes de ativos, títulos dos cartões e itens dos segmentadores; **20 px** (15 pt) para títulos de visual; **40 px** para números de destaque. A diferença de tamanho é o que separa principal de secundário.
- Evitar fontes decorativas, condensadas ou serifadas para conteúdo do relatório.

## Cor

O manual fornece especificações de impressão CMYK. Os valores hexadecimais abaixo são aproximações para tela, amostradas da renderização do PDF, e não especificações RGB oficiais.

| Token | Uso no dashboard | Especificação do manual / origem | Valor para tela |
|---|---|---|---|
| `brand-primary` | Marca, títulos, navegação e controles selecionados | Azul EMPRESAX e EmpresaX: C100 M70 Y0 K3 (p. 9), conversão ICC; decisão 3 de 23/10/2026 (antes `#0058A6`, diferença 1,01:1). Hover `#004A8C` · pressionado `#003F7A` | `#0057A5` |
| `brand-area-name` | Nome da área ao lado da assinatura ("Dashboard / Consumo Pintura") | Modelo da p. 16 (medido); decisão 7 | `#135B93` |
| `brand-divider` | Traço vertical entre a assinatura e o nome da área | Escolha do usuário, decisão 8 (diverge da p. 16: K30) | `#C5D8EA` |
| `brand-white` | Fundo da marca e texto sobre azul | Versão colorida/negativa (pp. 2, 5–6, 11) | `#FFFFFF` |
| `brand-black` | Aplicação monocromática quando necessária | Aplicação P&B e uso interno com limitação de cores (pp. 4, 11) | `#231F20` |
| `brand-parceira-a` | Apenas dentro do lockup oficial | C0 M91 Y90 K22 (p. 9) | `#D23839` aproximado |
| `brand-parceira-b-gray` | Apenas dentro do lockup oficial | C66 M55 Y53 K28 (p. 9) | `#595B5B` aproximado |
| `brand-parceira-b-yellow` | Apenas dentro do lockup oficial | C5 M0 Y94 K0 (p. 9) | `#F8ED1E` aproximado |
| `surface-page` | Fundo neutro do relatório | Recomendação de interface, não cor institucional | `#F3F7F9` |
| `surface-card` | Cartões e painéis | Recomendação de interface | `#FFFFFF` |
| `text-primary` | Texto principal | Recomendação de interface | `#163247` |
| `text-secondary` | Rótulos e metadados | Recomendação de interface; escurecido em 20/10/2026 (era `#6F8290`, 3,98:1) para ≥ 4,5:1 em branco, `#F3F7F9`, `#EEF4F9` e `#DCEAF6` | `#566978` |
| `border-subtle` | Separadores e limites | Recomendação de interface | `#E3EBF0` |
| `status-overdue` | Situação operacional vencida | Semântica de dados, não cor de marca | `#D84A52` |
| `status-due-soon` | Situação operacional até 30 dias | Semântica de dados, não cor de marca; escurecido em 20/10/2026 (era `#E6A52C`, 2,15:1) | `#C2820F` |
| `status-this-week` | Esta semana (subconjunto de até 30 dias) | Semântica de dados | `#8A5A00` |
| `status-on-time` | Situação operacional em dia | Semântica de dados, não cor de marca | `#239874` |
| `status-no-date` | Data ausente ou vínculo ausente | Semântica de dados, não cor de marca; escurecido em 20/10/2026 (era `#8898A4`, 2,97:1) | `#7D8D99` |
| `status-*-text` | Texto de status (selos, rótulos) | Tons escuros com ≥ 4,5:1 sobre o selo a 16% | vencida `#B83740` · até 30 / esta semana `#8A5A00` · em dia `#17694F` · sem data `#56697A` |
| `series-weight` | Série "Pesos" na agenda (balanças = `brand-primary`) | Distinto do azul também em daltonismo (ΔE ≥ 17) | `#9A7CC9` |

Status e séries como marcas gráficas têm ≥ 3:1 sobre branco (WCAG 1.4.11); conferir cores novas com `.claude/skills/design-auditoria/scripts/paleta.py`. As cores de status são uma codificação funcional do relatório. Não devem ser apresentadas como cores institucionais EMPRESAX nem substituídas pelas cores das marcas parceiras. Combinar cor com texto/ícone para manter a interpretação acessível.

## Layout e componentes

- Usar base clara, hierarquia limpa, áreas de respiro e alinhamento consistente; o azul institucional estrutura cabeçalho, títulos e ações primárias.
- Usar a assinatura EMPRESAX sem competir com os indicadores. O conteúdo da página começa com a marca/descritor, filtros e, em seguida, KPIs e visualizações operacionais.
- Cartões: superfície branca, borda discreta, cantos moderados; indicador de situação usa faixa/ícone sem depender só da cor.
- **Raio dos cantos (decisão 15, base 6 px):** selo 2 · botão e campo 4 · cartão e contêiner de visual 6 · painel/bloco 10. A caixa do segmentador nativo do Power BI não aceita raio e fica reta. As pílulas de status da árvore e da lista (raio de meia altura) seguem como estão até um protótipo próprio.
- **Topo das páginas (27/10/2026):** assinatura 114 × 77 · traço · "Dashboard / Consumo Pintura" à esquerda; menu ou segmentadores à direita, centrados na altura da assinatura; conteúdo a partir de y = 120 (topo de 77 px + respiro X de 19 px).
- Árvore: hierarquia textual expansível Diretoria → Área → Balança → Pesos; cores do estado são acompanhadas por rótulos.
- Gráficos: azul EMPRESAX para séries neutras; reservar cores semânticas às categorias de prazo.
- Filtros selecionados e ações principais usam azul EMPRESAX e alto contraste.
- Visuais nativos do Power BI são a primeira opção. Um visual customizado só deve ser considerado se a Matriz não atender a árvore, e após aprovação de segurança/licenciamento.

## Aplicação no Power BI e no protótipo

- Marca: `templates/assets/empresax-assinatura-cor-456.png` (PNG da extração vetorial a 4×), copiado pelo gerador como `EmpresaXLogo.png`. Cabeçalho aprovado no projeto de origem (assinatura 114 × 77, traço, nome da área em 2 linhas); no projeto novo, prototipe o topo a partir de `prototipos/_modelo/`.
- Protótipos HTML/CSS partem de `prototipos/_modelo/` (variáveis CSS com estes tokens).
- Fontes e cores CSS: tokens `--brand-primary`, `--brand-white`, `--brand-black`, cores semânticas e neutros.
- Valores de demonstração no protótipo não são KPIs oficiais e devem ser substituídos por medidas validadas antes da publicação.

## Referências no manual

- p. 2: marca colorida e composição do consórcio;
- p. 3: tipografia Helvetica;
- pp. 4–6: aplicações P&B, negativa e em fundos claros/escuros;
- p. 7: usos incorretos — só três vedações: distorção, retirada do retângulo/linha e exclusão das marcas do consórcio (cores: pp. 6 e 15; inclinar, sombra e contorno são boa prática, não manual);
- p. 8: área de arejamento;
- p. 9: CMYK das marcas do consórcio;
- p. 10: redução máxima permitida de 30 mm;
- p. 11: aplicação para uso interno;
- p. 16: identidade institucional sem identidade própria para setores; nome de área em `#135B93`, negrito, 2 linhas, separado por traço (o dashboard usa traço `#C5D8EA` de 1 px, decisão 8).

---
**Status:** Draft derivado do manual recebido; validar a aplicação final com Comunicação EMPRESAX, especialmente assinatura digital, master vetorial, tamanho em telas e regras de uso corporativo.
