# Protótipo B — Visão mensal (mais conteúdo, ainda limpo) — v3, 05/12/2026

Abrir `index.html` (file://). Dados: `python -I gera_dados.py` lê `../visao-mensal/dados.json` (v2.3, gerado 05/12/2026 08:32, 2,76 MB) e grava `dados.js` sem alterar nada (JSON compacto, não minificado de outro modo).
Query string: `?pag=mensal|classif|perm|areas|tag|doc&mes=2026-11&dir=PORTO&area=PORTO|CC: 0101 - MANUTENÇÃO PORTO&cls=SPOT&tag=EQ-EQ-696-TQ-16&q=eq-100 tq&notas=1`. `?autotest=1` percorre 42 telas (6 páginas x 7 filtros), a busca por teclado e dois cliques, e escreve o resultado na tela.

## Feedback atendido ("resumiu demais")
- Nova página **Classificação** e nova página **TAG**; filtro de **Classificação** e **busca por TAG** sempre visíveis na barra.
- Visão mensal ganhou o 4º número (ml montado) e 2 gráficos pequenos (valor por Diretoria; 5 maiores Áreas). Permanência ganhou recobrança x fixo por mês e 8 cartões. Áreas ganhou o mapa de calor Área x mês.
- Continua sem tabelas pesadas: só a lista curta de linhas da TAG (rolável) e a documentação em cartões.

## Estrutura
Barra: Mês (11 pílulas) · Diretoria (Refinaria, Porto, Redução, PAE) · Área (lista) · Classificação (lista) · busca TAG (autocompletar, setas/Enter/Esc) · Limpar.
1. Visão mensal · 2. Classificação · 3. Permanência · 4. Áreas · 5. TAG · 6. Documentação.
Cliques que filtram tudo: mês (colunas), Diretoria (barras), Área (barras/mapa), Classificação (barras). Cartão de asset e atalho de TAG abrem a página TAG.

## Cores (medidas com `paleta.py`, fundo #F3F7F9)
Azul #0057A5 = novo/seleção (6,7:1) · marrom #9A7B5C = recobrança/permanência (3,63:1; subiu de #A98C70, que dava 2,92) · marrom escuro #4A3219 = fixo (11:1; ΔE 26 contra o marrom, ok nas 3 simulações) · cinza #858F97 = HH, ajuste e SPOT (3,06:1) · vermelho #8A2B2B só no selo "SPOT" (8,5:1; sempre com o texto/forma ◆). Texto secundário #566978 5,3:1. Mapa de calor: 5 faixas de azul; texto escuro nas 3 claras (>= 6,1:1) e branco nas 2 escuras (>= 5,4:1). Cinza (3,06:1) está no limite do 3:1 para marcas.

## Premissas
- Novo = HORA NORMAL+HORA EXTRA+NOTURNO (grupo); Permanência = RECOBRANÇA+FIXO; cinza = AJUSTE, DESMONTAGEM, HH, SPOT. Na página Classificação a cor segue a mesma lógica pela classificação (azul novo, marrom recobrança, marrom escuro fixo, cinza SPOT/HH). Ajuste e HH podem vir com classificação HORA NORMAL, então "hora normal" na página 2 não é igual a "novo" da página 1.
- Valores: com filtro só de Mês/Diretoria vêm de `kpis_mes` (exato ao centavo); com Área ou Classificação vêm da soma de `mensal_classificacao` (linhas arredondadas, diferença de centavos). ml montado = ml físico de HORA NORMAL, HORA EXTRA, NOTURNO e AJUSTE; bate com `ml_montado` (12.411,96 em nov/26).
- Preços por classificação são os da regra (10,00 / 14,50 / 11,20 / 16,80 / 8,00 / 4,60; SPOT e HH NORMAL AUT = valor fechado); não vêm do dados.json, mas `linhas_tag.preco` confere.
- TAG: "10 mais caras" usa o valor TOTAL da TAG no ano (ou na classificação filtrada); Diretoria/Área só selecionam as TAGs que passaram por elas (`tags` não traz valor por diretoria/área). "(SEM TAG)" (17 linhas, R$ 38.271,88) fica fora dos atalhos, mas é buscável. Em SPOT o campo TAG traz nomes de projeto ("SPOT 01", "FORNECEDOR NAVAL S.A.").
- Top assets: acumulado até o mês (30 no Total, 15 por diretoria); recorte por Área sai dessa lista e pode ficar vazio; não segue Classificação (aviso na tela).
- PAE fica no filtro com zero; ao selecioná-lo as páginas dizem "sem lançamentos em 2026".
- Nomes de Área exatamente como na fonte, cortados com dica (homônimas ganham a diretoria entre parênteses).

## Conferência (nov/26 e ano) — dados.json x tela
Total nov/26 R$ 154.353,43 (kpis_mes; tela R$ 0,42 mi) · Refinaria nov/26 R$ 112.825,62 (tela R$ 113 mil, 73%) · HORA NORMAL nov/26 R$ 68.327,51 (tela R$ 68 mil, 44%) · TAG EQ-EQ-696-TQ-16 R$ 75.313,26 (= soma dos 11 meses 203.549,36 = soma das classificações = soma de linhas_tag) · soma das classificações do ano: `kpis_mes` 5.492.668,34 (mostrado); a soma de `classificacoes.valor_2026` dá 5.492.668,33 (arredondamento de 1 centavo).

## Pendências (a confirmar com o usuário)
- FIXO dentro da permanência (assumido sim, separado da recobrança); HH fora do ml (assumido sim); 3 nomes ambíguos (Geraldo Amorim, Denis Lobo, José x José Sales); CAPEX só no histórico 2023–2025; linha 5830 (ago/26, RECOBRANÇA, metragem 1.347,82 ml x peças 448 ml, R$ 3.989,54) aberta, sem correção; áreas genéricas x detalhadas não unificadas.
## Medida a gerar (modelo, `especialista-dados`)
Textos dinâmicos da manchete; Top N de assets por Área/Classificação; valor da TAG por Diretoria/Área; recobrança/fixo por Área no mês (hoje só em `mensal_classificacao`).
