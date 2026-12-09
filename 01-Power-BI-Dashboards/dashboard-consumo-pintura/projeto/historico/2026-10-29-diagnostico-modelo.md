# Diagnóstico do modelo — 29/10/2026 (pendência 11, etapa 2)

Escopo: somente leitura. Nada foi alterado em `db_local`. Power BI Desktop fechado (nenhum processo `PBIDesktop`). Backup preventivo da pasta `definition` do modelo em `_backup/2026-10-29-modelo/definition/`. Cálculos com `python -I` e `qualidade/scripts/xlsx_lite.py` sobre `db_local/Consumo Pintura.xlsx`. Números de referência em `qualidade/referencia-validacao.md` (proposta).

Limite: não há como rodar o Power Query fora do Desktop, e o `cache.abf` é comprimido. O que depende de comportamento do motor M (ex.: converter "Outubro/2026" em data) está marcado como "a confirmar no Desktop".

## Como a planilha está montada (fato, fundamental para tudo abaixo)

- Cada **bloco** = 1 linha de cabeçalho (`VALOR TOTAL`, `STATUS FINANCEIRO`, `VALOR EXECUTADO`, `m² TOTAL`, WO, TAG...) **que também é o 1º item** (tem `COMPR.`, `M° ² TOTAL`, `TOTAL GERAL`) + zero ou mais linhas de item logo abaixo. 646 blocos, 2.037 linhas de item.
- `VALOR TOTAL (R$)` do cabeçalho = soma de `TOTAL GERAL` do bloco (em 282 dos 302 blocos com itens).
- Itens só existem para jan (392 linhas), ago (627), set (516) e out (492), mais 10 sem fechamento. **Fev a jul não têm nenhuma linha de item**: 344 dos 646 blocos são só cabeçalho.
- Nas linhas de item: `STATUS FINANCEIRO`, `VALOR TOTAL`, `m² TOTAL` e `EXEC. (%)` vêm vazios (texto ""), `FECHAMENTO` e `N° OS` vêm preenchidos, com 28 exceções (abaixo). `ÁREA` vem vazia em 1.018 itens (todos de set e out/2026); `ÁREA BASE` sempre preenchida.

## Achado 1 - Regra de negócio: só entram no consumo as linhas com STATUS FINANCEIRO preenchido (CONFIRMADA pelo usuário, 29/10/2026)

O filtro de `stg_pintura` (`definition/expressions.tmdl`) é **correto e intencional**. A hipótese anterior ("filtro descarta itens") foi retirada. A pendência 11(a) vira "documentar a regra", registrada aqui e em `qualidade/referencia-validacao.md`.

**(a) O modelo bate com a planilha sob a regra: sim.** Linhas com `STATUS FINANCEIRO` preenchido = 646 (= 646 cabeçalhos = 646 chaves `ChaveOSMes` únicas). `f_os_fechamento` = 646 linhas e `f_itens_pintura` = 646 linhas (1 por cabeçalho, que também é o 1º item do bloco). Somas de referência (só essas 646 linhas): ver `qualidade/referencia-validacao.md`.

**(c) O que fica de fora (informativo):** 2.037 linhas de item (76% das 2.683), todas com `STATUS FINANCEIRO` vazio (texto "" de fórmula): jan 392, ago 627, set 516, out 492, sem fechamento 10; 301 OS distintas; `TOTAL GERAL` R$ 1.202.609,15 e 35.931,01 m² (`M° ² TOTAL`) nessas linhas; R$ 1.256,03 de `VALOR EXECUTADO` em 1 delas (OS 1701, jan/2026). Pelo Q11 e pela regra, nada disso entra no consumo.

**(b) Coerência das páginas Conferência e Itens por OS com a regra: parcial; há incoerência semântica a decidir.**
- Visão geral (consumo): coerente, não é afetada.
- Itens por OS: mostra 1 linha por OS (o 1º item de cada cabeçalho), nunca os itens seguintes. Coerente com a regra, mas o nome promete mais do que entrega (D2).
- Conferência: `Conciliado` compara `VALOR TOTAL` do cabeçalho com `TOTAL GERAL` **da própria linha de cabeçalho** (itens não entram). Resultado atual: 13 conciliados e 633 "com diferença". Isso não mede "cabeçalho × itens"; mede cabeçalho × 1º item e quase sempre dá diferença, então o cartão "com diferença" engana. `Execucao Fora do Cabecalho` = R$ 0 sempre (a linha com R$ 1.256,03 está fora do filtro): coerente com Q11, mas sem utilidade enquanto o filtro existir. `QuantidadeItens` = 1 sempre.
- Opções (D1/D2): (i) **recomendada**: manter o filtro e aposentar/renomear a Conferência de itens, ou trocá-la por conferências que fazem sentido sob a regra (OS sem número, DATA INÍCIO 1900, WO vazio, FECHAMENTO fora do padrão); (ii) manter cabeçalho × itens, o que exige ler as linhas de item **só para conferência**, sem somá-las ao consumo (consulta separada; as 28 linhas sem OS/FECHAMENTO e a ÁREA vazia dos itens de set/out pediriam `FillDown` do cabeçalho). Dados prontos para (ii): 282 conciliados, 20 com diferença real, 344 blocos sem itens (fev a jul inteiros, mais 12). Nada implementado sem decisão.

Riscos que **continuam** sob o filtro: cabeçalho da linha Excel 2126 (OS em branco, out/2026) derruba a chave (Achado 5); FECHAMENTO em texto (Achado 2). Os erros de chave dos 28 itens e o conflito de ÁREA dos itens deixam de existir (itens ficam fora).

## Achado 2 (ALTO) — FECHAMENTO de out/2026 é texto

**Confirmado nos dados:** 570 linhas com o texto exato "Outubro/2026" (78 cabeçalhos + 492 itens), 10 itens com "" (vazio), restante é data serial (1º dia do mês). O M faz `{"FECHAMENTO", type date}` com cultura "pt-BR" sobre uma coluna mista.

**O que o modelo faz: a confirmar no Desktop**, porque depende de o conversor aceitar "Outubro/2026" como mês/ano em pt-BR. Dois cenários:
- Converte (1º de outubro): tudo certo, sem ação.
- Não converte: `FECHAMENTO` vira erro nas 570 linhas; a coluna `Chave` (`[FECHAMENTO]=null` sobre erro) propaga erro; o `Table.Group` de `f_os_fechamento` por chave com erro **derruba a atualização** (nenhum "nulo silencioso"; `returnErrorValuesAsNull` só vale para DAX). Na prática o mês corrente some ou a carga falha.

Hoje os dados em jan–set convertem (data serial). Como não dá para confirmar sem o Desktop, a correção robusta não depende da cultura:

```
ParseFechamento = (v) =>
  if v is date or v is datetime then Date.From(v)
  else if v is number then Date.From(v)   // serial
  else if v is text and Text.Trim(v) <> "" then
     let p = Text.Split(Text.Trim(v), "/"), m = List.PositionOf(Meses, Text.Lower(p{0})) + 1 // Meses = {"janeiro",...,"dezembro"}
     in if m < 1 or List.Count(p) <> 2 then error "FECHAMENTO fora do padrão: " & v else #date(Number.From(p{1}), m, 1)
  else null
```
Com erro explícito se o texto não for "Mês/AAAA". Pergunta D3: o texto "Outubro/2026" seguirá assim nos meses futuros (a fonte mistura data e texto), e o 1º dia do mês é o valor correto? Recomendação: sim, e pedir a quem alimenta a planilha que padronize como data (Q5/Q9).

## Achado 3 (MÉDIO) — Texto acentuado corrompido (mojibake)

Arquivos e linhas (`db_local/BI arquivos/Dashboard Consumo Pintura.SemanticModel/definition/`):

| Onde | Linha | O que está corrompido | Efeito |
|---|---|---|---|
| `tables/f_os_fechamento.tmdl` medida `Periodo Comparacao Mensal` | 87 | O separador entre os dois meses está codificado ~5 vezes (≈2.570 caracteres de lixo). O texto original provavelmente era um símbolo curto (" × " ou " vs "; não dá para saber qual) | Rótulo do período no visual aparece com centenas de caracteres estranhos. **Visível ao usuário.** |
| `tables/f_os_fechamento.tmdl` descrição de `Media Mensal Contrato` | 280 | "MÃ©dia teÃ³rica ... milhÃµes ... nÃ£o" (codificação dupla; decodifica para "Média teórica do contrato de R$ 24 milhões ao longo de 60 meses; não varia com filtros.") | Só descrição, não aparece no visual. |

Os demais acentos do TMDL (HTML das medidas, nomes `ÁREA`, `DESCRIÇÃO...`, `N° OS`, `m² TOTAL`, `M° ² TOTAL` em `expressions.tmdl`, `f_itens_pintura`, `f_os_fechamento` linha 488, `d_area`, `d_calendario`) estão corretos em UTF-8. As páginas/visuais (`.Report`) não têm mojibake. Arquivo `f_os_fechamento.tmdl`: UTF-8 sem BOM, CRLF.

Correção proposta (TMDL, com Desktop fechado e backup): na linha 87 trocar o trecho corrompido por um separador a definir (D4; sugestão " vs ", ASCII, sem risco de nova corrupção); na linha 280 gravar o texto decodificado acima. Preservar IDs, CRLF e a ordem. Salvar sem regravar o resto do arquivo.

## Achado 4 (MÉDIO) — Erro de referência no modelo

`Valor Médio por WO` (linha 299 de `f_os_fechamento.tmdl`) usa `[WOs Distintas]`, medida que **não existe** (existem `OS Distintas` e a medida `Custo Médio Executado por WO` na tabela `d_area`). A medida fica com erro. Está entre as "medidas sem uso" que o usuário disse para não mexer (Q15); apenas registrar. Obs.: `Custo Médio Executado por WO` mora em `d_area`, fora da tabela de medidas; tratar junto com a limpeza futura.

## Achado 5 — Outras checagens do item 11 (quantificação)

| Checagem | Fato | Impacto no modelo |
|---|---|---|
| **ÁREA × ÁREA BASE** | Divergem em 1.504 de 2.683 linhas; em 333 dos 646 cabeçalhos. ÁREA tem 16 valores (17 contando vazio dos itens), ÁREA BASE 29. Executado dos cabeçalhos onde divergem: R$ 1.666.197,51 = 49,6% do total. | Q10 já decidiu: vale ÁREA. Mudar para ÁREA BASE alteraria metade do valor por área (ex.: ASSET INTEGRITY cairia de R$ 2,06 mi para R$ 1,50 mi, e ÁREA BASE traria "ASSET INTEGRITY PORTO" etc.). Manter ÁREA; ÁREA BASE só no detalhe, como já está. |
| **DATA INÍCIO 1900** | 1 cabeçalho (linha Excel 1730, OS 489, set/2026): 08/01/1900. As outras 645 estão em 2025–2026. | Só afeta a coluna `DataInicio` na tabela por OS (não entra em medida nem em relacionamento). Sinalizar na Conferência ou tratar como nulo (D5). `DATA FIM` sem problema. |
| **WO vazio** | 13 cabeçalhos (set 5, ago 3, out 3, jul 2). 387 WOs distintos entre os preenchidos; 7 estão numéricos (não texto). | A coluna WO é lida como texto: aceitável, mas valores numéricos viram "123456" sem zeros à esquerda (checar). `Custo Médio Executado por WO` ignora esses 13. Sem impacto em Valor/m². |
| **Cabeçalho sem OS** | 1 (linha Excel 2126, out/2026, WO90004366, R$ 616,67, 36 m²): `N° OS` = " " (esta linha PASSA no filtro) | A chave `ChaveOSMes` dá erro por regra explícita ("OS ou fechamento ausente"), o que **interrompe a atualização** do modelo atual. Decisão D6. |
| **EXEC. (%)** | 18 cabeçalhos sem valor; nenhum com executado > total | Sem impacto nas medidas atuais. |
| **Itens sem chave** | 18 itens sem OS e 10 sem FECHAMENTO | Sem impacto: ficam fora pelo filtro (informativo). |

Observação sobre a Conferência: os 20 blocos com diferença real são casos de OS-pai com sub-OS (ex.: 609-2 e 609-3 têm o mesmo `VALOR TOTAL` de R$ 31.054,34 e itens somando menos; idem 784/784-1, 747/747-1, 669-1/669-2, 369-1/369-3). O total do cabeçalho parece repetido entre sub-OS. Não assumi regra: pergunta D7.

## Números de referência (resumo; detalhe em `qualidade/referencia-validacao.md`)

- Valor Total R$ 3.808.493,47; Valor Executado R$ 3.358.918,81; 93.342,92 m²; R$ 35,98/m²; 646 fechamentos; 620 OS distintas.
- Por mês: jan 0,480 mi (119,9% da média), fev 0,350, mar 0,242, abr 0,253, mai 0,293, jun 0,315, jul 0,374, ago 0,365, set 0,318, out 0,370 mi (média R$ 400.000,00/mês). 10 meses de média = R$ 4,00 mi contra R$ 3,36 mi executados.
- Maior área: ASSET INTEGRITY, 289 fechamentos, R$ 2,06 mi (61,2%).

## Decisões que dependem do usuário (Artigo VIII)

| # | Pergunta | Recomendação |
|---|---|---|
| D1 | A Conferência "cabeçalho × itens" faz sentido sob a regra? Hoje compara o cabeçalho com o próprio 1º item (13 conciliados / 633 com diferença). | Aposentar ou trocar por conferências de qualidade de dados; só manter cabeçalho × itens se os itens forem lidos apenas para conferência (opção ii). |
| D2 | A página "Itens por OS" (1 linha por OS) deve ser renomeada/ajustada ou removida? | Renomear para refletir "1º item do cabeçalho" ou fundir com a tabela de OS; visual fica com o `especialista-relatorio`. |
| D3 | FECHAMENTO "Outubro/2026" em texto: aceitar como 01/10/2026 e manter parser por nome de mês? Quem alimenta pode padronizar como data? | Sim aos dois (liga a Q5/Q9). Out/2026 é parcial? Muda a leitura contra a média. |
| D4 | Separador do `Periodo Comparacao Mensal` (original perdido) | " vs " |
| D5 | DATA INÍCIO 1900 (OS 489): tratar como nulo ou apenas sinalizar? | Nulo no M, com linha listada na Conferência. |
| D6 | Cabeçalho sem OS (linha 2126, R$ 616,67): informar o número da OS na planilha, ou usar chave provisória (ex.: "SEM-OS-linha 2126")? | Corrigir na fonte; enquanto isso chave provisória e sinal na Conferência, para a carga não parar. |
| D7 | OS-pai × sub-OS com `VALOR TOTAL` repetido: o total do cabeçalho vale por sub-OS ou é do pai? Isso afeta se as 16+4 diferenças são erro real. | Só o dono da planilha responde; manter "Com diferença" até lá. |

## Ordem de execução sugerida (depois das decisões)

1. Corrigir `stg_pintura` (manter o filtro de STATUS FINANCEIRO; parser FECHAMENTO, chave provisória D6, trava `ColunasObrigatorias` com os 33 cabeçalhos essenciais, `SharePoint.Files` -> `SharePoint.Contents` pelos segmentos da pasta, otimização que a regra do projeto pede).
2. Conforme D1/D2: ajustar ou aposentar as medidas de conciliação; não mexer no filtro.
3. Corrigir mojibake (linhas 87 e 280).
4. Conferir no Desktop e comparar com a referência; atualizar `templates/data-model-tmpl.md` e `templates/measures-catalog-tmpl.md`.

Observação adicional (otimização, ainda não aplicada): `stg_pintura` usa `SharePoint.Files(SiteSharePointPintura)` (lista o site todo) e filtra por nome/pasta; a regra do projeto e `metodologia/licoes-tecnicas.md` pedem `SharePoint.Contents` navegando pela pasta. O `Table.Group` com `each _` mantém tabelas aninhadas; com os itens passa de 646 para 2.683 linhas, volume pequeno, mas dá para trocar por `List.Buffer` e agregações separadas. Não alterei nada.

## Passo a passo de validação no Desktop (depois da correção)

1. Fechar o Desktop, backup, aplicar as alterações, abrir o PBIP e atualizar. Esperado: sem erro de carga.
2. Cartões da Visão geral: 646 fechamentos, R$ 3.358.918,81, 93.343 m², R$ 35,98/m².
3. Por mês (out/2026 deve aparecer): ver tabela de referência. Se out sumir, o parser de FECHAMENTO falhou.
4. Itens por OS: 646 linhas (1 por cabeçalho), conforme a regra.
5. Conferência: depende de D1; sem mudança, mostra 13 / 633 e Execução Fora do Cabeçalho = R$ 0.
6. Rótulo `Periodo Comparacao Mensal` legível.
