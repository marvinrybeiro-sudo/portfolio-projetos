# Plano — cabeçalho novo (assinatura EMPRESAX) e azul #0057A5

**Executado em 27/10/2026** (aprovação do usuário: variação A). Backup em `_backup/2026-10-23-cabecalho/`. Diferenças em relação ao texto abaixo:
- `ALT_CONTROLES_SIM` = **76**: o usuário tinha aumentado os campos no Desktop porque com 64 px voltava o funil. O gráfico da Simulação foi para y = 208 com 668 px (−32).
- Raio dos botões gravado em `shape`, com `tileShape` `rectangleRoundedByPixel` e `roundEdge` inteiro (4; 6 nos transparentes), conforme o reportThemeSchema 2.159. A confirmar no Desktop.
- O azul também foi trocado na skill `design-powerbi-empresax` e em `decisoes/plano-publicacao.md`. O wireframe antigo e os registros datados (QA de 26/10 e histórico do CLAUDE.md) ficaram como estavam.

Para executar **só depois de o usuário aprovar** `prototipos/cabecalho/index.html` (e escolher a variação A ou B). Contagens feitas em 27/10/2026 sobre a cópia de trabalho.

## 0. Decisões de 23/10/2026 que isto aplica

| # | Decisão | Efeito no dashboard |
|---|---|---|
| 1 | Texto C | Nenhum (continua `#163247` / `#566978`) |
| 2 | Fundo B | Nenhum (página `#F3F7F9`, cartões brancos) |
| 3 | Azul A | `#0058A6` → **`#0057A5`** no tema, nas specs, no gerador e nos protótipos ativos |
| 5 | Arquivo da assinatura | PNG da extração vetorial no lugar do recorte raster |
| 6 | Tamanho A | Assinatura **≥ 113 px** de largura → caixa **114 × 77** |
| 7 | Nome da área A | "Central de / Balanças" `#135B93` negrito, 2 linhas; nome da página fora da composição |
| 8 | Traço B | `#C5D8EA`, 1 px, menor que a assinatura (1 × 66) |
| 15 | Raio base 6 | Selo 2 · botão/campo 4 · cartão 6 · painel 10 |

**Antes de publicar:** decisões 6, 7 e 8 dependem do aval da Comunicação (p. 16: "qualquer logotipagem com nome de área deve ser solicitada à Comunicação"; divergência 7 do design system: nada é publicado antes da resposta). Dá para gerar e validar no Desktop, mas não publicar o App.

## 1. Pré-requisitos

1. Protótipo aprovado e variação escolhida (recomendada: **A**).
2. O agente do design system terminou a edição em `design-system-empresax/` (o PNG da assinatura pode ser regravado). Conferir a data de `design-system-empresax/img/empresax-assinatura-cor.png`. Se mudou, refazer o PNG de 456 × 308 (item 4).
3. **Power BI Desktop fechado:** `tasklist | findstr /i PBIDesktop` sem resultado. O gerador regrava as 4 páginas inteiras.
4. **Backup** em `_backup/2026-10-23-cabecalho/` (nome pedido; se executar em outra data, usar a data do dia):
   - `deneb/` inteiro (specs + `gerar_pagina.py`);
   - `templates/central-balancas-empresax-theme.json`, `templates/design-system-empresax.md`, `templates/assets/`;
   - `testepbip/Central de Balanças.Report/definition/` e `testepbip/Central de Balanças.Report/StaticResources/`;
   - `prototipos/simulacao/` (só se for trocar o azul nele).

## 2. O Desktop gravou por cima: decidir antes de regerar

Comparação do gerador (em memória, sem gravar) com o PBIR atual. Script: `scratchpad/cabecalho/compara.py` e `detalhe.py` (sessão 48e2df65). **As 7 specs Deneb são idênticas** ao `jsonSpec` gravado; o resto é metadado do Deneb (`developer`, `stateManagement`) e caixa das cores (`#0058a6`). Diferenças que contam:

| Visual | No PBIR (salvo pelo Desktop) | O gerador grava | Ação proposta |
|---|---|---|---|
| Simulação 4021 Horizonte, 4025/4026/4027 Técnicos/Horas | **altura 76,3 px**, x/y com casas decimais (alguém redimensionou no Desktop em 22/10 12:05) | 64 px | **Perguntar ao usuário.** Se 76 px foi para o campo aparecer, gravar `ALT_CONTROLES_SIM = 76` (com o cabeçalho novo, o gráfico iria para y = 208 e perderia 32 px em vez de 20) |
| 4025 Técnicos | **filtro salvo apagado** (`properties: {}`) | filtro = 1 | Regerar devolve o valor 1 |
| 4028 Período | início salvo em 26/10/2026 | vazio | Regerar limpa (o período abre vazio, como aprovado) |
| 0107 Buscar TAG | pesquisa salva "254" | vazio | Regerar limpa |
| Botões 0108, 1011–1014, 2011–2014, 4011–4014, 1030–1033 | `roundEdge` **removido** de `outline` | `outline.roundEdge` 6/8 | O Desktop descarta o raio nesse lugar. Testar o raio do botão em `shape` › `roundEdge` (formatação "Forma › Cantos arredondados") e conferir no schema 2.x antes de gravar |

## 3. Troca do azul `#0058A6` → `#0057A5` (ocorrências, sem diferenciar maiúsculas)

| Arquivo | Ocorrências | Observação |
|---|---:|---|
| `deneb/agenda-semanal.json` | 7 | |
| `deneb/arvore-ativos.json` | 6 | |
| `deneb/home.json` | 8 | |
| `deneb/proximas-calibracoes.json` | 8 | |
| `deneb/simulacao-lista.json` | 4 | |
| `deneb/simulacao.json` | 4 | |
| `deneb/cartoes-situacao.json` | 0 | (só cores de status) |
| **Subtotal specs** | **37** | |
| `deneb/gerar_pagina.py` | 1 | constante `AZUL` (linha 25), usada em textos, botões, menu e botões transparentes |
| `templates/central-balancas-empresax-theme.json` | 4 | `dataColors[0]`, `tableAccent`, `maximum`, cor do título |
| `testepbip/.../StaticResources/RegisteredResources/CentralBalancasEmpresaX.json` | 4 | **não editar à mão**: o gerador copia do template |
| `testepbip/.../StaticResources/SharedResources/BaseThemes/*` | 0 | tema base da Microsoft, não mexer |
| `testepbip/.../definition/pages/**/visual.json` | 120 | **não editar à mão**: saem ao regerar (conferir 0 depois) |
| `templates/design-system-empresax.md` | 1 | token `brand-primary` (linha 28). O outro agente pode estar editando: coordenar |
| `templates/central-balancas-wireframe.css` | 2 | protótipo antigo (19/10); opcional |
| `prototipos/simulacao/estilo.css` | 1 | protótipo ativo |
| `prototipos/simulacao/app.js` | 1 | protótipo ativo |
| `prototipos/simulacao/deneb/simulacao.json` | 2 | cópia de rascunho das specs |
| `prototipos/simulacao/deneb/simulacao-lista.json` | 3 | idem |

Comando de conferência: `grep -roi "0058a6" deneb templates testepbip/*/definition prototipos | wc -l`. Depois da troca e da regeração, o esperado é 0, salvo o wireframe antigo se ficar de fora.

Não muda: hover `#004A8C` e pressionado `#003F7A` do menu. **A assinatura não é recolorida:** o SVG/PNG extraído tem `#0058a6` dentro da marca. ΔE < 1, invisível; mexer na arte é proibido (manual p. 7) e cabe ao design system/Comunicação.

Contraste medido com `paleta.py`: `#0057A5` sobre branco 7,22:1, sobre `#F3F7F9` 6,70:1, sobre `#E6EFF8` 6,22:1, branco sobre `#0057A5` 7,22:1. `#135B93` sobre `#F3F7F9` 6,61:1. Traço `#C5D8EA` 1,35:1 (decorativo, aceito na decisão 8).

## 4. Arquivo da assinatura

1. Gerar o PNG de 4× (456 × 308, LANCZOS, fundo transparente, ~38 KB) a partir de `design-system-empresax/img/empresax-assinatura-cor.png` (2224 × 1500). O protótipo já tem um: `prototipos/cabecalho/img/empresax-assinatura-cor-456.png`. Gravar em `templates/assets/empresax-assinatura-cor-456.png`.
2. `gerar_pagina.py`, `main()`: trocar a origem do `shutil.copyfile` (hoje `templates/assets/empresax-consortium-logo.png`) pelo arquivo novo. **Manter o nome registrado `EmpresaXLogo.png`** (`LOGO`): `report.json` e os visuais não mudam.
3. `templates/design-system-empresax.md`, seção "Aplicação": "Marca oficial" passa a ser o PNG da extração vetorial (até chegar o master da Comunicação). Coordenar com o agente do design system.
4. O recorte antigo fica em `templates/assets/` só como histórico.

## 5. Gerador (`deneb/gerar_pagina.py`): constantes e funções

Valores para a **variação A** (recomendada). A variação B está no item 6.

| O quê | Hoje | Novo |
|---|---|---|
| `AZUL` | `#0058A6` | `#0057A5` |
| `ALT_TOPO` | 64 | **77** |
| novo `RESPIRO_MARCA` | — | **19** (X = altura do A do wordmark = 0,2393 × 77 = 18,4 px; medido no PNG: 359 de 1500 px) |
| `Y_CARTOES` | `Y0 + ALT_TOPO + ESPACO` = 100 | `Y0 + ALT_TOPO + RESPIRO_MARCA` = **120** |
| `Y_CORPO_HOME` | 100 | **120** (mesma fórmula) |
| `POS_LOGO` | (24, 28, 82, 56) | **(24, 24, 114, 77)**: a caixa tem a proporção do PNG (1,4805), então "Ajustar" desenha 114 px de largura |
| `logo()` | sem padding | `visualContainerObjects.padding` = 0 nos 4 lados (sem isso a assinatura pode ficar < 113 px) |
| `POS_TRACO` | (118, 32, 1, 48) | **(148, 30, 1, 66)**: 10 px depois da assinatura (0,083 × 114, proporção da p. 16), centrado |
| `X_TITULO` | 131 | **159** |
| `cabecalho()` | "CENTRAL DE BALANÇAS" 12 pt `AZUL` + subtítulo 15 pt `#123E60` | 2 parágrafos "Central de" / "Balanças", **15 pt negrito `#135B93`**; caixa (159, 24, 124, 77) com padding superior para centrar as 2 linhas (48 px) na altura da assinatura. Sem subtítulo |
| Nome da página | — | só na Visão Operacional (não tem menu): caixa de texto nova, nome fixo (ex. `a1c0b2a1ad0e5e1a0112`), "Visão Operacional" 15 pt negrito `#123E60`, em (300, 24, 196, 77), centrada |
| Segmentadores do topo (VO) | y = 24, altura 64 | y = **30** (`Y0 + (ALT_TOPO − 64) // 2`); mesmas x e larguras (510/722/934/1166) |
| Botão Limpar filtros | y = 34 | y = **38** (`Y0 + (ALT_TOPO − 48) // 2`) |
| Menu (`topo()`) | y = 34, altura 44 | y = **40** (`Y0 + (ALT_TOPO − 44) // 2`); mesmas x e larguras |
| `topo()` título | caixa 520 × 64 com subtítulo | `cabecalho()` novo (124 × 77), sem nome de página (o botão atual já diz a página) |
| Simulação | controles em y = 100, gráfico em 176 (700 px) | controles em **120**, gráfico em **196** (680 px), lista 756 px (fórmulas já derivam de `Y_CORPO_HOME`) |
| Como usar | colunas 776 px | 756 px (automático) |
| Comentários desatualizados | `# 92`, `# 224`, `# 652` (já não batiam: o real era 100/244/632) | corrigir para 120 / 264 / 612 |

**Raio (decisão 15) no gerador:** `conteiner()` 8 → **6**; `texto_ajuda()` 8 → **6**; `botao_limpar()` e `botao_menu()` 6 → **4** (no lugar que o Desktop aceitar, ver item 2); `botao_transparente()` 8 → **6** (o mesmo raio dos cartões da Início); `bloco_periodo()` e `bloco_capacidade()` ficam em **10** (painel).

**Raio nas specs:** `cartoes-situacao.json` 8 → 6 (cartão + cantos da faixa, 3 ocorrências); `home.json` 8 → 6 (4: botão do herói, caixa da leitura, painéis, cartões do menu) e herói 12 → 10; `simulacao.json` 8 → 6 (2: resumo e painel). Ficam como estão: 2 e 4 (já na escala), 0, os 3 px das barras da agenda e da Início e o 1 px da ilustração (marcas de dado ou desenho). **Fora deste plano:** as pílulas de status (raio de meia altura: `arvore-ativos.json` 12; `proximas-calibracoes.json` 16, 14 e 11). Passar para o selo de 2 px muda a leitura da lista e da árvore e pede protótipo próprio.

## 6. Início: `GEO_HOME` e botões transparentes

- **Variação A:** `GEO_HOME` não muda na mão. `cartoesA = ALT_HOME − 572` cai de 204 para **184** sozinho (`ALT_HOME` = 756). Os botões transparentes já são calculados a partir de `Y_CORPO_HOME + g[...]`: botão do herói em y = 356 (era 336); cartões do menu em y = 692, altura 184 (eram 672 / 204). Conferir que "Abrir →" (em `cartoesA − 40`) continua dentro do cartão.
- **Variação B:** `heroAltura` 320 → **300**, `botaoY` 236 → **216**, `paineisY` 336 → **316**, `cartoesY` 572 → **552**, `cartoesA` = 204 (igual). Na Visão Operacional, `ALT_CARTOES` 132 → **112**, e `cartoes-situacao.json` precisa de posições novas: título e ícone em y ≈ 22; intervalo de datas à direita na linha do título (no lugar de "FILTRANDO ×"; selecionado: "FILTRANDO · clique para limpar"); números em y ≈ 70; rótulos "de N" em y ≈ 92; divisória de 38 a 98. Também refazer os quadros intermediários da animação (deslocamento de 8 px).

## 7. Validação sem o Desktop

1. `python -I deneb/gerar_pagina.py` (Desktop fechado) e depois o `compara.py` adaptado: posições batem com o item 5.
2. `grep -roi 0058a6` = 0 no escopo do item 3.
3. `vl-convert` (venv do scratchpad antigo) das specs alteradas: estado final (`duracaoEntrada` = 0) e um quadro intermediário. Olhar os PNGs: cartões e painéis com 6 px e azul novo; Início com `cartoesA` = 184 (A).
4. Validar o PBIR contra o schema (2.13.0, como antes), sobretudo o raio do botão no lugar novo.
5. Diff contra `_backup/2026-10-23-cabecalho/`: só mudam cores, raios, posições do topo, a caixa nova do nome da página e o `EmpresaXLogo.png`.
6. Abrir `EmpresaXLogo.png` gerado: 456 × 308, fundo transparente.

## 8. Validação no Desktop

1. Abrir o `testepbip`: as 4 páginas abrem sem aviso; o tema mostra `#0057A5`.
2. **Assinatura:** com a página a 100% (Exibir › Tamanho real), medir 114 px de largura (Formatar › Geral › Propriedades: 114 × 77; sem padding). Nítida a 200–400% de zoom.
3. Traço de 1 px visível entre a assinatura e "Central de / Balanças" (se o Desktop arredondar para 0, usar 2 px).
4. "Central de / Balanças" em 2 linhas, centrado na altura da assinatura; nada cortado pela caixa de texto.
5. Visão Operacional: "Visão Operacional" ao lado, sem encostar no segmentador Diretoria; segmentadores e Limpar filtros centrados no topo de 77 px; a assinatura volta para a Início.
6. Menu nas outras 3 páginas: botão da página atual em azul cheio, cantos de 4 px (ou o raio que o Desktop aceitar), hover azul-claro.
7. Início: botões transparentes alinhados ao botão do herói e aos 3 cartões (passar o mouse); navegação funciona.
8. Simulação: segmentadores do topo mostram título + caixa (sem funil) em y = 120; valores 12/1/7/5; período vazio. Resolver o item 2 (64 × 76 px).
9. Cartões e contêineres com cantos de 6 px; blocos azul-claro com 10 px.
10. Números conferem com a referência do `CLAUDE.md` depois de Atualizar.
11. Registrar no `CLAUDE.md` (nova etapa 6f) e no `templates/design-system-empresax.md` (token, marca, raios) só depois da validação.
