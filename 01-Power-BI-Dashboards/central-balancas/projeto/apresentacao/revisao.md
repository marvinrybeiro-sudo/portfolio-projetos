# Revisão (gate) — deck v12, para CIRCULAÇÃO (25/11/2026)

**Revisados:** `deck/central-balancas-apresentacao-v12.pptx` (texto, notas, metadados, `ppt/webextensions/webextension1.xml`), PNGs `deck/conferencia-v12/` (slides 3 a 6 vistos), `prototipos/simulacao-dual/referencia-numeros.md`, `CLAUDE.md`. **Audiência:** o arquivo circula depois da reunião (leitor sem a fala). **Limite:** o render em PNG não mostra o suplemento do slide 6; li só o XML dele.

## Veredito v12: BLOQUEADO para circulação (AJUSTES se for só apresentado na sala)

Motivos: embed do Power BI gravado no arquivo (P0-1) e KPIs na captura do slide 5 que contradizem o número do slide (P0-2). Os números do slide 4 conferem; o problema é de rótulo (pesos).

## Lista priorizada
| Pri | Slide | Problema | Por quê | Correção sugerida | Resp. |
|---|---|---|---|---|---|
| P0 | 6 | Suplemento "Power BI ao vivo" (`webextension1.xml`, id `wa200003233`) com `reportId=790bf728-9dcd-4f56-9724-6e4a28f4c61b`, `clusterUrl` (Base64 de `WABI-US-EAST2-G-PRIMARY-redirect.analysis.windows.net`) e `bookmark` com o estado do relatório. | Identifica relatório e tenant no arquivo que circula; fora do tenant dá erro ou login; o bookmark pode levar filtros/dados. O PNG do slide 6 mostra só um ícone azul, e a legenda "O valor do herói (ex.: 12.480,0 t)" fica sem herói à vista. | Para circular: remover o suplemento e usar captura PNG da Início (sem URL, sem dados reais), ou mandar PDF. Para a sala: manter o embed numa cópia só de apresentação. | usuário + slides |
| P0 | 5 | A captura mostra Demanda 1.474, Capacidade 1.820, Folga +346, Cobertura 53 % (780,5 de 1.473,5), período 25/11/2026 a 23/11/2027; o slide diz 1.463 HH. | Dois números na mesma tela. Vigente (23/11, `referencia-numeros.md`): 1.463 / 1.820 / +357 / 53,3 %. A captura é de referência 25/11, sem data no rodapé; o 1.474 não tem arquivo-fonte (não verificado). | Regenerar a captura com `Param_Data_Referencia` = 23/11, ou trocar o texto pelos valores da captura com a data; ou cortar a faixa de KPIs e deixar só o gráfico. | usuário + slides |
| P0 | 7 | Linha "Slide 6 — captura do Desktop" contradiz o slide 6 (embed ao vivo) e não há linha para o slide 5. | Fonte errada no slide de consulta. | "Slide 5: captura do Desktop (referência dd/mm/aaaa, visão Ideal)"; "Slide 6: tela de entrada do relatório (herói ilustrativo)", conforme sair P0-1. | slides |
| P1 | 4 | "326 pesos: 313 vinculados + 13 independentes, compartilhados" está errado: CLAUDE.md (29/10) = 287 vinculados + 26 "indicado nas observações" (compartilhados) = 313, e 13 não vinculados (LINGOTAMENTO). | "Independentes, compartilhados" mistura grupos; a nota diz "não há nada a corrigir", mas 13 pesos sem balança é pendência. | "313 com balança (26 compartilhados) + 13 sem vínculo". Revalidar na carga atual (última referência é 29/10). | slides + usuário |
| P1 | 4 | 4 colunas poluem: "326" quase toca "vindas"; coluna dos pesos quebra em 3 linhas; título deixa "atividades" órfão; 4 números num slide (Âncora fala só de 95). | Quebra 1 número por slide e a regra de 5 segundos; "139 WOs" soma pouco ao título. | 3 colunas (60 · 326 · 95), apoio do 95: "vindas do eAM, todas com WO (139)". Título: "Uma Central única reúne 60 balanças, 326 pesos e 95 atividades". | slides |
| P1 | 3 | Título truncado: "…pico de 77 HH com ciclos sobre demanda:" (termina em dois-pontos). | Frase sem sentido para o leitor. | "No BI anterior, 9 semanas passavam da capacidade de 40 HH, com pico de 77 HH". Legenda: "Captura do BI antigo (régua de 40 HH; não comparável aos 35 HH do modelo atual)". | usuário + slides |
| P1 | 3 | Print sem TAGs/KPIs de ativos (só gráfico, semanas, HH): ok para circular. Falta data da captura; semanas 14/12 a 15/11. | Leitor sem a fala não sabe quando. | Acrescentar "captura de dd/mm/aaaa". | usuário |
| P1 | 5 | A ressalva "0 vem da grade do plano v6, ainda não executada" está no slide (bom), mas "números de atividades vêm de réplica em Python, ainda a conferir no Desktop" só está na nota e no slide 7. | Quem lê sem fala não vê que 1.463 não foi conferido no Desktop. | Rodapé do slide 5: "réplica a conferir no Desktop; referência 23/11/2026". | slides |
| P1 | arquivo | Metadados: `lastModifiedBy` = "Campos, Rafaela"; autor "Design system EMPRESAX"; título "EMPRESAX — modelo de apresentação". | Nome pessoal viaja no arquivo. O nome no slide 1 ("Rafaela Campos – Planejamento PC&S") é escolha do autor e aceitável. | Arquivo › Informações › Inspecionar documento e limpar; ou circular em PDF. Título: "Central de Balanças — apresentação". | usuário |
| P2 | 5/6/7 | Janelas diferentes: slide 5 (captura) 25/11/2026–23/11/2027; slide 7 "23/11/2026 a 21/11/2027". | Confunde. | Resolvido junto com P0-2. | slides |
| P2 | 10 | Título do A3 ainda diz "carregada no eAM"; o corpo diz "Início no eAM em 14/12/2026 (ainda não executado)". | Título contradiz o corpo (já era P1 do v11). | "Plano v6: carga nivelada, com início no eAM em 14/12/2026 (ainda não executado)". | slides |

## O que está bom
Slide 4 bate com a referência (95 = 59 + 35 + 1; 139 WOs; 95 de 95 com WO); slides 7 e 9 (1.463 / 1.820, 245, 780,5 + 682,5, 106 a lançar) batem; "0 semanas acima de 35 HH" e pico 35 batem; "a lançar a confirmar" está dito; sem TAGs, e-mails, links do SharePoint, R$ ou ganho afirmado no texto.

## Tabela de conferência
| Slide | Valor no deck | Valor no arquivo | Arquivo | Resultado |
|---|---|---|---|---|
| 1, 4 | 60 balanças; 326 pesos | 60; 326 | CLAUDE.md (29/10) | ok (sem data no slide) |
| 4 | 313 + 13 | 287 + 26 compartilhados + 13 não vinculados | CLAUDE.md | AJUSTAR (rótulo) |
| 1, 4 | 95 atividades | 95 | referencia-numeros.md | ok |
| 4, 7 | 139 WOs; 95 de 95 | 139; 0 sem WO | referencia-numeros.md | ok |
| 5 | 1.463 de 1.820 HH; 0 semanas | 1.463; 1.820; 0 | referencia-numeros.md | ok |
| 5 (imagem) | 1.474 / +346 / 1.473,5 | sem fonte (ref. 25/11) | n/a | DIVERGE do texto |
| 3, 7 | 9 sem., 77 HH; 1.117 e 2.007 HH | só na captura | n/a | não verificado |
| 9 | 245; 780,5; 682,5; 106 | idem | referencia-numeros.md | ok |

## Perguntas que o deck ainda não responde
"Por que a captura mostra 1.474?" (P0-2). "O que acontece com os 13 pesos sem balança?" "O 0 veio da Central ou do plano v6?" (uma linha no slide 5 já cobre).

## O que só o usuário decide
1. Circular com embed (quem tem acesso ao relatório) ou trocar por captura/PDF.
2. Referência da captura do slide 5 (23/11 ou 25/11) e data da captura do slide 3.
3. Texto final do título do slide 3 e se mantém o nome nos metadados.
4. Divisão atual dos pesos (313/13) na carga mais recente.
5. Quem recebe o arquivo (fora da diretoria: anonimizar conforme `portfolio/briefing.md`).

STATUS: não liberado (esqueleto e deck-notas não alterados).

---

# Revisão (gate) — deck v11 (25/11/2026) — red team final

**Revisados:** `deck/central-balancas-apresentacao-v11.pptx` (texto e notas dos 11 slides), PNGs `deck/conferencia-v10/` (slides 2 a 6 vistos; idênticos ao v11 segundo o roteiro), `deck/roteiro-orador.md`, `prototipos/simulacao-dual/referencia-numeros.md`, `CLAUDE.md`, esqueleto e narrativa. **Audiência:** gerência, interna. **Tempo:** ~5,5 min de fala, sem ensaio, sem pedido (decisão do usuário; a regra "pedido explícito" fica dispensada por ele e registrada aqui).

## Veredito v11: AJUSTES (nenhum P0 aberto)

Sem número divergente, sem dado sensível no deck, sem rodapé de fonte nos slides 1–6, sem "resultado" para o v6, ressalvas faladas uma vez cada. O deck é bem mais simples que o v8 (7 + 4 slides, ~5,5 min, uma mensagem por slide, títulos de ação). Não libero ainda: 1 problema de status/tempo verbal (slide 10) e riscos de leitura que dependem do usuário.

## Leitura do cético
Entendi: antes havia planilhas soltas e um BI que mostrava 9 semanas estouradas (régua 40 HH); agora há uma Central única com 60 balanças, 326 pesos e 95 atividades, e em 52 semanas a carga cabe em 35 HH. Convenceu: história curta, ressalvas honestas, nada de ganho inventado. Dúvida: "por que passou de 9 para 0?" O deck sugere que foi a Central, mas o que nivelou a carga foi o plano v6 (ainda não executado), citado só no apêndice. "Quanto custa, qual o risco, o que precisa de mim?" ficam sem resposta no corpo, por escolha do usuário. Em uma frase: a Central unificou prazo e carga, e a carga do próximo ano cabe na equipe, sem pedido.

## Lista priorizada
| Pri | Slide | Problema | Por quê | Correção sugerida | Resp. |
|---|---|---|---|---|---|
| P1 | 5 (e 3) | O salto 9 → 0 sugere que a Central resolveu o estouro, mas o 0 vem da grade com o plano v6, que começa em 14/12/2026 e não foi executado; o slide diz "a carga ideal cabe" sem origem. As 3 semanas S48–S50 vazias também alargam a folga (1.463 de 1.820). | Causalidade implícita sem prova; o gerente leva "o BI resolveu". | Legenda de 1 linha: "grade do eAM com o plano v6 (início em 14/12/2026, ainda não executado)", sem virar "resultado"; ou dizer na transição do 5. | usuário + orador |
| P1 | 10 (A3) | "Carregado no eAM em 14/12/2026" lê-se como fato passado de data futura (hoje 25/11); "carregado" não tem fonte nos arquivos (decisão: "a partir de 14/12"). Vale também para o título. | Pendência com cara de concluída; o v8 já havia corrigido "desde". | "Plano v6: carga nivelada, com início no eAM em 14/12/2026 (ainda não executado)". Usuário confirma se já está carregado. | slides + usuário |
| P1 | 3 | Print "BI antigo" traz "Referência 23/11/2026" e janela 14/12/2026–29/11/2027: capturado há 2 dias, com datas já do v6; a data de captura não está registrada (roteiro, lacuna). Mostra Demanda/Capacidade/Saldo. | Se alguém lembrar do BI como era, a data não bate. | Usuário confirma o que é o print; legenda "versão anterior da página, referência 23/11/2026". Se o arquivo circular: anonimizar ou cortar os KPIs. | usuário |
| P1 | 6 | Ilustração do herói mostra "TOTAL ACUMULADO 12.480,0 t": contador animado do protótipo (`prototipos/home/app.js`, linha 98), sem fonte. | Número em tela sem origem; "que tonelagem é essa?". | Cortar a captura acima do totalizador, cobrir a caixa ou legendar "ilustração". | slides |
| P1 | 4 | Dois conceitos (inventário + vínculo 313 + 13). A decisão "13 independentes compartilhados, nada a corrigir" não está em arquivo: `CLAUDE.md` diz "13 não vinculados (LINGOTAMENTO)" e a Visão Operacional os mostra em "Pesos não vinculados". | Fonte × deck divergem (vale a decisão do usuário, sem rastro). | Tirar a linha 313 + 13 do slide (deixar nas notas/A4) ou registrar a decisão em `decisoes/` e `CLAUDE.md`. | usuário |
| P2 | 6 | "Agora estão numa visão só" no presente, mas o relatório não está publicado nem validado no Desktop; imagem é render; o fecho diz "publicar" sem dizer que depende de TI/licença. | Status honesto. | Nas notas: "em validação; publicação depende da TI". | orador |
| P2 | 10 | "50 de 52 semanas" é da janela 14/12/2026–12/12/2027; o slide 5 usa 23/11/2026–21/11/2027; janela sem rótulo no A3. | Comparação confusa com "0 acima". | Rotular a janela no A3. | slides |
| P2 | Q&A 4 | "Não é falha de dado" (S48–S50 sem barra) sem prova; o arquivo só diz "S48–S50: 0" (`referencia-numeros.md`, linha 60). | Causa inferida. | "A grade da Quasar só tem atividade a partir de 14/12/2026." | orador |
| P2 | 2 | "Vínculo à mão" e "ninguém via o esforço da semana" só aparecem em `narrativa.md`/`plano.md`; contar o vínculo como fonte é forçado. `CLAUDE.md` indica a base própria abandonada em 20/10. | Passado não rastreável a arquivo. | Usuário confirma que é fato. | usuário |
| P2 | 5 | Texto girado "S48 a S50: sem atividade na grade" pequeno na projeção. | Legibilidade. | Maior, ou horizontal. | slides |
| P2 | Tempo | Fala dos slides 1–6 ≈ 330 palavras (≈ 2,2 min a 150 pal./min); 5,5 min é teto folgado. Slot não declarado: com slot de 7 min a folga seria 21 % (< 25 %). | Gate pede ≥ 25 %. | Usuário confirma o slot (≥ 7,5 min cumpre). Sem ensaio, usar o corte do roteiro. | usuário |
| P2 | Notas 5 | Transição difere do roteiro. | Trivial. | Alinhar. | orador |

## Tabela de conferência de números (v11)
| Slide | Valor no deck | Valor no arquivo | Arquivo | Resultado |
|---|---|---|---|---|
| 1, 4 | 60 balanças; 326 pesos | 60; 326 | `CLAUDE.md` (29/10) | OK (cópia de 28–29/10; dito no 7) |
| 4 | 313 + 13 | 287 + 26 = 313; 13 "não vinculados" | `CLAUDE.md` | Soma OK; rótulo "independentes, compartilhados" só na decisão de 25/11 |
| 1, 4, 7 | 95 atividades | 95 (59 + 35 + 1) | `referencia-numeros.md` linha 64 | OK (réplica; Desktop pendente, dito) |
| 5, 7 | 1.463 de 1.820 HH; 0 acima de 35; 23/11/2026–21/11/2027 | idem | `referencia-numeros.md` linha 25 | OK |
| 5 | barras S51 31,5; 29; 29; 31,5; 30,5…; 2 em 35; S48–S50 sem barra | idem; pico 35 em 2027-S09 e S15 | `referencia-numeros.md` linhas 25 e 60 | OK |
| 9 (A2) | 245 ocorr.; 139 WOs 780,5 HH + 106 a lançar 682,5 HH | idem | `referencia-numeros.md` linhas 25–26 | OK ("a lançar" a confirmar, dito) |
| 3, 7 | 9 semanas acima de 40; pico 77; demanda 1.117; capacidade 2.007; 14/12/2026–29/11/2027 | idem no print | PNG slide 3 | OK como captura; origem/data a confirmar |
| 10 (A3) | 50 de 52 entre 28 e 31,5 HH | 50 de 52 | revisão v8 (MANUAL v6) | OK (não reaberto nesta passada; janela difere do 5) |
| 10 | "Carregado no eAM em 14/12/2026" | plano "a partir de 14/12/2026" | decisão de 25/11 | AJUSTAR |
| 6 | "12.480,0 t" | sem fonte | `prototipos/home/app.js` | AJUSTAR |
| 7 | 35 HH/sem (1 técnico, 7 h, seg–sex, sem feriados) | 35 | `CLAUDE.md` (6g) | OK |
| 1–6 | rodapés de fonte | nenhum | texto extraído | OK |

## Confidencialidade e tom
Grep no texto de slides e notas: nenhum TAG, e-mail, link, SharePoint, caminho interno ou nome de pessoa. Print do slide 3 sem TAGs, mas com Demanda/Capacidade/Saldo e datas; adequado para a gerência. Se o arquivo sair da sala: anonimizar ou cortar os KPIs, aval da Comunicação (marca) e conferência do `portfolio-revisor`. Tom: sem culpar áreas, sem promessa; "plano, não resultado" respeitado, exceto a redação do slide 10.

## Perguntas do gerente que o deck não responde
1. "Por que de 9 para 0 semanas?" Resposta honesta: o plano v6 (início 14/12/2026, não executado) reorganizou a grade; ainda sem medição na prática.
2. "E se a execução real fugir do plano?" Hoje as reais são lançadas à mão; não há medição de aderência.
3. "Quando e onde isso é publicado?" Depende de TI/licença; sem data.
4. "E se o Orbit/eAM mudar ou o acesso falhar?" Não coberto no A4.
5. "Quantas semanas têm folga zero?" 2 (2027-S09 e S15, em 35 HH, no teto); só no A3/notas.

## O que só o usuário resolve
Origem e data do print do slide 3; se o v6 já está carregado no eAM; registrar a decisão dos 13 independentes; se a causa v6 aparece no slide 5; slot real (folga de tempo); quem recebe o arquivo (anonimização); aval da Comunicação; validação no Desktop dos números de atividades.

`STATUS:` mantido (não marco `revisado`).

---

# Revisão (gate) — deck v8 (25/11/2026)

**Arquivos revisados:** `deck/central-balancas-apresentacao-v8.pptx` (texto de todos os shapes e notas dos 15 slides extraídos; slides = v7, conferidos nos PNGs de `deck/conferencia-v7/`: 1, 3, 7, 8), `deck/roteiro-orador.md`, `deck/deck-notas.md`, `prototipos/simulacao-dual/referencia-numeros.md`, MANUAL v6 (`final_balance/.../MANUAL_PROJETO_CALIBRACAO_v6.md`). Slides 2, 4, 5, 6 e apêndice: só texto. **Audiência:** gerente/diretor, interno. **Tempo:** 15 min (fala de 9).

## Veredito v8: AJUSTES (nenhum P0 aberto)

Os 2 P0 do v6 estão resolvidos. O que resta é de status/prazo e depende do usuário; nada bloqueia por veracidade. Não libero (`STATUS:` mantido) enquanto o prazo da decisão e a origem do print não forem fechados.

### Os P0 do v6
| P0 | Situação | Evidência |
|---|---|---|
| Slide 7 apresentado como resultado | **Resolvido** | Selo "PLANO v6 · AINDA NÃO EXECUTADO"; título "planeja a carga nivelada"; rodapé "Calibrações reais ainda não lançadas"; notas: "plano, ainda não executado". |
| "desde 14/12/2026" (data futura) | **Resolvido** | Slide 1 "a partir de 14/12/2026"; slide 8 "já carregado no eAM, a partir de 14/12/2026"; slide 7 (rodapé e notas) idem. Grep `\bdesde\b` em deck e notas: 0 ocorrências. |

### Os P1 do v6
| P1 | Situação |
|---|---|
| Print sem TAGs, com legenda | **Aplicado** (PNG do slide 3: gráfico + 4 KPIs, sem lista; legenda "versão anterior da página"; rodapé "Lista de ocorrências omitida"; selo "CAPTURA REAL DO DESKTOP"; barras e "+37" legíveis). Grep `\d{3}[A-Z]?-BL-\d+`, `sharepoint`, `@`, `http` no deck e nas notas: 0. |
| Barra 9 × 0 rotulada e argumento do 35 | **Aplicado** (eixo "réguas diferentes", "Planilha, 40 HH" × "eAM com v6, 35 HH"; rodapé e fala: "com 35, o antes teria ao menos 9 semanas acima"). Barras com eixo no zero, uma cor. |
| 6 e 7 = mesmo plano em janelas diferentes | **Aplicado** (rodapés de 6 e 7: 1.463 × 1.552,5 HH). |
| Q&A: 206 × 0, 35 rotas, 2 semanas, quem lança, A/B | **Aplicado** (Q17 a Q22; respostas sem causa inventada). |
| Prazo da decisão | **Aberto** (selo "A CONFIRMAR" nos slides 1/8 e nas notas). Só o usuário. |

### Consistência 3 × 6 × 7
Coerente. Slide 3: 40 HH, 9 semanas, pico 77, demanda 1.117, capacidade 2.007, janela 14/12/26–29/11/27 (conferem com a imagem). Slide 6: 35 HH, 0 acima, 1.463 de 1.820, +357, janela 23/11/26–21/11/27 (= `referencia-numeros.md`). Slide 7: 35 HH, 0 acima, 1.552,5 HH, 14/12/26–12/12/27 (MANUAL v6). Rodapés de 3, 6 e 7 declaram régua e janela. A fala também. Nenhuma mistura sem rótulo. O argumento "com 35 o antes teria ao menos 9" é logicamente válido (excedente de 40 é excedente de 35) para as mesmas datas; as janelas diferem em poucas semanas, o que a fala já ressalva.

### L14 (as 2 semanas fora de 28–31,5): divergência resolvida por rotulagem
Não há divergência real; são duas numerações da mesma semana. O MANUAL v6 (linha 29) diz "2 semanas atingindo o teto de 35,0 HH (`S12` e `S18`)": são semanas **do plano** contadas a partir do início (S51/2026 = semana 1; 2026 tem 53 semanas ISO). Semana 12 = 2027-S09 e semana 18 = 2027-S15, exatamente as de `referencia-numeros.md` (linha 60: "a folga mínima é 0 (2027-S09 e S15)"; linhas 23–26: pico 35 em 2027-S09 e S15). Conclusão: as 2 semanas ficam **exatamente em 35,0 HH (no teto, não acima)** nas duas fontes. A equivalência S12/S18 = S09/S15 é minha inferência de calendário (consistente, mas não escrita em nenhum arquivo): pedir ao usuário que olhe o gráfico do v6 (`Grafico_Balanceamento_e_Gap_52W_v6.png`) para confirmar. Enquanto isso, as notas estão corretas e conservadoras ("a confirmar").

## Leitura do cético (5 linhas)
Entendi: já existe uma visão única; o v6 está carregado no eAM e começa em 14/12/2026; pedem (A) apoio para publicar via App e (B) acompanhar a execução e lançar as calibrações reais. Convenceu: "plano, não execução" dito na tela, réguas rotuladas, print recortado e real, "não medimos" em vez de percentual, Q&A que admite o que não sabe. Dúvidas: (1) até quando devo decidir (selo "a confirmar"); (2) a tela do slide 8 lista "206 HH atrasadas × 0 no eAM" e "35 rotas sem balança" como faltas sem explicação; (3) quem lança as reais até 14/12 (20 dias). Em uma frase: pedem apoio para publicar e acompanhar um plano já carregado, sem custo nem prazo definidos.

## Lista priorizada
| Pri | Slide | Problema | Por quê | Correção sugerida | Resp. |
|---|---|---|---|---|---|
| P1 | 1, 8 | Prazo da decisão "a confirmar". | Pedido sem prazo e sem consequência datada; o fecho diz "a gente fecha agora" e o selo diz o contrário. | Usuário define a data (sugestão: antes de 14/12/2026) e o selo vira "DECISÃO ATÉ dd/mm". Sem data, tirar "a gente fecha agora" do fecho. | usuário |
| P1 | 3 e 8 | Origem do print e "206 HH atrasadas × 0 no eAM" sem explicação; 8 coloca na tela dois itens de "Falta" que o público não consegue ler sem contexto. | Gera pergunta no fim e dá a impressão de erro do deck. | Usuário confirma de qual base veio o print (aba ATIVIDADES, datas pré-v6, referência 23/11). Se confirmar: uma linha no rodapé do 3 ("atrasadas vêm da planilha; no eAM = 0"); senão manter "a confirmar". | usuário + orador |
| P1 | 11 (A2) | Rótulo "Resultado (52 sem., …)" e rodapé "Resultado do algoritmo". | A regra pede nenhum "resultado" restante; o apêndice é lido em Q&A e o gerente pode ler como execução. O rodapé já diz "não execução", então é de baixo risco. | Trocar por "Plano (52 sem., …)" e "Saída do algoritmo". | slides |
| P1 | notas 3 | Fala "Resultado: 9 semanas acima de 40" (roteiro, slide 3). | Refere-se ao print, mas é o mesmo termo proibido no slide 7. | "O que o print mostra: 9 semanas…". | orador |
| P1 | notas 7 e Q19 | Notas dizem "a confirmar se passam de 35" e a Q19 "não vou afirmar que ficam no teto", mas há duas fontes concordando (35,0 exato; ver L14). | Resposta mais fraca do que a evidência; o gerente pergunta "e as outras 2?". | Depois de o usuário conferir o gráfico do v6: "ficam no teto, em 35,0 HH, nenhuma passa". Antes disso, manter. Atualizar L14. | orador + usuário |
| P1 | Tempo | O cronograma soma 9,0 min (60 % de 15; folga 40 %), mas as falas dos slides 1–8 têm só ~570 palavras (~3,8 min a 150 pal./min); com abertura, fecho e pausas fica entre 5 e 9 min. | O tempo é estimado, não medido; o cético não vê risco de estourar, mas o ensaio definirá o real. | Ensaio cronometrado (alvo 9, teto 10). Se ficar abaixo, usar a sobra para o slide 3 e o 7. | usuário |
| P2 | 3 | O print traz, no próprio gráfico, "35 atividades sem balança correspondente (Asset Number)"; o texto do slide diz "a confirmar". Letras do print pequenas na projeção (só o gráfico, o 9 e os KPIs funcionam). | Coerente, mas o aviso aparece na tela sem explicação. | Manter; a fala já deixa "para a conversa". | — |
| P2 | 11 | "início a partir de 07/12/2026" (restrição do método) e "a partir de 14/12/2026" (início no eAM) no mesmo deck. | Pergunta provável: "qual é a data?". | Frase no A2: 07/12 = limite mínimo do método; 14/12 = início do plano no eAM. | orador |
| P2 | 2, 4, 5, 6, A | Visual não reconferido (só texto). Slide 5: dados de 28–29/10 rotulados. | — | Conferir os PNGs de 2, 4, 5, 6 no ensaio. | slides |

## Tabela de conferência de números (v8)
| Slide | Valor no deck | Valor no arquivo | Arquivo | Resultado |
|---|---|---|---|---|
| 3 | 9 semanas acima de 40; pico 77 (+37 em S36); demanda 1.117; capacidade 2.007; atrasadas 206; ref. 23/11/2026; 14/12/2026–29/11/2027 | idem no print | PNG slide 3 (print D01) | OK (captura; origem a confirmar) |
| 4 | 60 / 326 / 95 / 139; 59 de 60 | idem | CLAUDE.md; `referencia-numeros.md` | OK (réplica; Desktop pendente, dito) |
| 5 | 287 + 26 = 313; 13; 326 nas 35 rotas | idem | CLAUDE.md (28–29/10); verificação de 23/11 | OK; data rotulada |
| 6 | 1.463 de 1.820; +357; 0 acima de 35; 106 a lançar | idem (139 WO 780,5 + 106 a lançar 682,5) | `referencia-numeros.md` linhas 25–26 | OK (réplica; "a lançar" a confirmar, dito) |
| 7 | 50 de 52 entre 28 e 31,5; média 29,86; 42 antecipadas; 17 postergadas; 1.552,5 HH | idem | MANUAL v6 (linhas 23, 27–29) | OK (42 + 17 = 59 balanças) |
| 7 | 0 acima de 35 | 0 | MANUAL v6 linha 28; `referencia-numeros.md` | OK |
| 7, 11 | "2 semanas fora da faixa" (notas) | 2 semanas em 35,0 = S12/S18 (plano) = 2027-S09/S15 (ISO) | MANUAL v6 linha 29; `referencia-numeros.md` linhas 23–26 e 60 | OK; equivalência de numeração é inferência |
| 1, 7, 8 | "a partir de 14/12/2026" | início do plano no eAM | decisão de 25/11; MANUAL v6 | OK (futuro, tempo verbal correto) |
| 10 | cobertura 52 sem. 53,3 % | 53,3 % | `referencia-numeros.md` | OK |
| 13 | 59 balanças 3/1/55; 326 pesos 0/24/302 | idem | prints/LEIA-ME.md (render 19/11) | OK como render; não verificado no Desktop (rotulado) |

## Confidencialidade e tom
Deck e notas sem TAGs, e-mails, links ou nomes (grep: 0). O print do slide 3 não traz mais lista de TAGs; mantém só áreas agregadas e totais. O apêndice A6 já prevê anonimização se o arquivo sair da sala. Tom humilde e sem culpar áreas. Q21 está marcada como sugestão em três lugares (Q21, L18, ficha do slide 8 "(sugestão)") e não aparece como regra na tela.

## O que SÓ o usuário pode resolver (consolidado)
1. **Prazo da decisão A e B** (data; hoje "a confirmar" nos slides 1 e 8) e as datas das respostas "levantamos até [DATA]" (Q1, 4, 17 a 20).
2. **Quem lança as calibrações reais até 14/12 e em que rotina** (condição do pedido B).
3. **Origem do print do slide 3** (base ATIVIDADES, datas pré-v6) e a explicação de **206 HH atrasadas × 0 no eAM**.
4. **Causa das 35 rotas sem balança** (hipótese: rotas de pesos, sem balança por desenho; confirmar com o dono do cadastro).
5. **Conferir no gráfico do v6 que as 2 semanas no teto são 2027-S09 e S15** (= S12/S18 do manual).
6. **Validar no Desktop** os números de atividades (slides 4, 6, A4) e a regra de "a lançar".
7. **Licença do App e posição da TI**; dono da atualização e da correção dos 13 pesos.
8. **Quem recebe o arquivo** (se sair da sala: anonimizar e passar por Comunicação e `portfolio-revisor`).
9. **Registrar ou descartar a Q21** (decidir só A ou só B) em `plano.md`.
10. **Ensaio cronometrado** (alvo 9 min, teto 10) com 2 perguntas difíceis.

## Status
Não liberado: `STATUS:` mantido (não editei deck nem notas). Para liberar: itens 1, 2 e 3 acima, as 3 trocas de texto P1 (slide 11, nota do slide 3, Q19) e o ensaio.

---

# (Histórico) Revisão (gate) — deck v6 (25/11/2026)

**Arquivos revisados:** `deck/central-balancas-apresentacao-v6.pptx` (texto e notas extraídos; slides = v5, conferidos nos PNGs de `deck/conferencia-v5/`: 1, 3, 7, 8), `deck/roteiro-orador.md`, `deck/deck-notas.md`, print `prints/desktop/D01-simulacao-antes-planilha-controle.png`, `prototipos/simulacao-dual/referencia-numeros.md`. Slides 2, 4, 5, 6 e apêndice: só texto (visual não reconferido). **Audiência:** gerente/diretor, interno. **Tempo:** 15 min (fala de 9).

## Veredito geral: BLOQUEADO (leve: 2 trocas de texto liberam; o resto é AJUSTES)

Dos 4 P0 anteriores: 3 resolvidos (v6 já no eAM, data de 14/12, "antes" = print real) e 1 rebaixado a P1 (prazo da decisão ainda "a confirmar"). Dois bloqueios novos, de status e tempo verbal: (N1) o selo "RESULTADO · v6 NO eAM" e o título do slide 7 apresentam como resultado algo ainda não executado; (N2) o slide 8 diz "desde 14/12/2026", data futura.

## Leitura do cético (5 linhas)
Entendi: já existe uma visão única; o v6 está no eAM e começa em 14/12; querem (A) apoio para publicar via App e (B) acompanhar a execução e lançar as calibrações reais. Convenceu: o "antes" agora é captura real, as réguas (40 × 35 HH) estão rotuladas, a honestidade ("é plano", "não medimos") e a folga de tempo. Dúvidas: (1) o slide 7 diz "resultado", mas não há execução; (2) 9 × 0 compara fontes, réguas e janelas diferentes (rotulado, mas aparece como barra "antes × depois"); (3) o print mostra 206 HH atrasadas e o resto do deck fala em 0 atrasadas no eAM; (4) prazo da decisão em branco. Em uma frase: pedem apoio para publicar e acompanhar a execução de um plano já carregado, sem prazo e sem custo.

## Reavaliação dos P0 anteriores
| P0 anterior | Situação | Observação |
|---|---|---|
| Slides 6 × 7 × 8 (por que B se já há 0 acima?) | **Resolvido** | v6 já no eAM (decisão 25/11); B virou "acompanhar a execução e lançar as calibrações reais". Coerente com `referencia-numeros.md` (grade começa em S51, nenhuma semana acima de 35, folga 0 em S09 e S15). Restam N1 e o P1 do slide 6/7. |
| "14/12" sem origem | **Resolvido** | Data de início no sistema (decisão 25/11; origem MANUAL v6). Erro de tempo verbal: N2. |
| "Antes" = projeção v5 de 18 semanas | **Resolvido** | Substituído pelo print real do Desktop (9 semanas, pico 77). Novo cuidado: P1 sobre a origem do print. |
| Prazo da decisão em aberto | **Rebaixado a P1** | Pedido, consequência ("fica no Desktop") e âncora 14/12 existem; falta a data. |

## Lista priorizada
| Pri | Slide | Problema | Por quê | Correção sugerida | Resp. |
|---|---|---|---|---|---|
| P0 | 7 (e notas, deck-notas) | Selo "RESULTADO · v6 NO eAM" e título "a carga fica nivelada" tratam o plano como resultado; as calibrações reais não foram lançadas e a execução só começa em 14/12. As notas dizem "é o plano, não execução", mas a tela diz o contrário. | Status honesto (bloqueia): pendência apresentada como concluída; o cético lê o selo, não a nota. | Selo: "PLANO v6 · AINDA NÃO EXECUTADO". Título: "O v6, carregado no eAM, planeja a carga nivelada: 50 de 52 semanas entre 28 e 31,5 HH". Trocar "resultado" por "plano" na fala e em `deck-notas.md`. | slides + orador |
| P0 | 8 | "v6 já no eAM, **desde** 14/12/2026": 14/12 é futura (hoje 25/11). | Afirmação errada na tela do pedido. | "v6 já carregado no eAM; **a partir de** 14/12/2026". Idem nas notas (slide 8, abertura, fecho; lacuna L12). | slides |
| P1 | 1 | "que começa no eAM em 14/12": correto, mas sem ano. Nenhum slide traz data de decisão. | Pedido sem prazo = incompleto. | "…a partir de 14/12/2026". Usuário define a data de decisão (sugestão: antes de 14/12) para o selo do slide 8 e o fecho. | usuário + slides |
| P1 | 7 | Barra 9 × 0 junta fonte (planilha × plano v6), régua (40 × 35 HH) e janela (14/12/26–29/11/27 × 14/12/26–12/12/27) diferentes. Rotulado, mas visualmente é "antes × depois". Argumento a favor que a fala não usa: com régua mais rígida (35) o "antes" teria pelo menos 9 semanas acima; a comparação não infla o ganho. Ainda não é ganho medido. | Causalidade implícita. | Rotular o eixo "Planilha (simulação) × plano v6 (eAM)" e usar na fala o argumento do 35; ou trocar a barra por dois números em texto. | slides + orador |
| P1 | 3 | O print é da versão anterior da página (menu "Simulação" com 4 botões; 36 atrasadas, 206 HH; rotas "sem diretoria"; ATIVIDADES descontinuada em 23/11). O deck diz "simulação com a planilha de controle" sem avisar que o modelo mudou; o slide 4 fala em "Horizonte". E 206 HH atrasadas × "0 atrasadas" no eAM (A1/A4) gera pergunta. | Coerência e veracidade. | Usuário confirma a origem do print (aba ATIVIDADES, datas pré-v6). Rodapé: "versão anterior da página, antes do eAM". Incluir no Q&A: "as 206 HH atrasadas vêm da planilha; a grade do eAM de 23/11 não tem atrasada". | usuário + orador |
| P1 | 3 | Texto do print ilegível em projeção (≈ 5 pt); só o gráfico e o "9" funcionam; pico sem anotação. O print traz TAGs reais, áreas e "há 367 dias" (lista de vencidos). | Regra de 5 s e confidencialidade (aceitável só se o arquivo ficar na sala). | Recortar para gráfico + 4 KPIs (cortar a lista de TAGs) e circular o pico 77. | slides |
| P1 | 3 (notas) | "35 rotas sem balança": a nota responde "o vínculo está nos slides 4 e 5", que não explica. Provável causa: rotas de pesos têm 1 atividade por rota e não têm Asset Number de balança; no modelo antigo isso gerava o aviso. | Resposta evasiva a pergunta provável. | Fala: "são as 35 rotas de pesos; não têm balança por desenho". Usuário confirma antes (não verificado nesta passada). | orador + usuário |
| P1 | 8 | Prazo "a confirmar" (ver slide 1); "Falta:" ainda em corpo pequeno. | Pedido com prazo e consequência. | Ver slide 1; subir o corpo de "Falta…". | slides + usuário |
| P1 | 6 e 7 | Não se diz que são o mesmo plano em janelas diferentes (23/11/26–21/11/27: 1.463 HH; 14/12/26–12/12/27: 1.552,5 HH). As 2 semanas fora de 28–31,5 parecem ser as de 35 HH (folga 0 em 2027-S09 e S15, `referencia-numeros.md`); a tela diz "nenhuma acima" sem dizer que há 2 no teto. A identidade das 2 semanas é inferência. | O gerente pergunta "e as outras 2?". | Uma linha na fala do slide 7 e no A3: "as 2 restantes ficam no teto de 35". Confirmar no manual do v6. | orador |
| P2 | 4, 5, 6, A4 | Visual não reconferido (só texto): títulos de ação OK; slide 6 tem 3 números e rodapé denso; A4 59 × 60 coberto na pergunta 14. | — | Aceitar. | — |
| P2 | Q&A | Falta "por que o print mostra atrasadas e o eAM não". Pergunta 16 só nas notas (L9). | Cobertura. | Adicionar ao roteiro; decidir L9. | orador |

Os P1 anteriores: tempo (resolvido, 9 min, folga 40 %), título do slide 5 (resolvido, 313 + 13), capa sem "prazo a confirmar" e sem órfã (resolvido), título do slide 8 (resolvido, agora é o pedido), slide 2 "origem a confirmar" (resolvido no texto; diagrama não reconferido), Q&A com a pergunta do v6 (resolvido, perguntas 12 e 16).

## Pontos pedidos
- **Coerência 3 × 6 × 7:** coerente, com as réguas rotuladas (40 HH planilha; 35 HH eAM) e janelas declaradas. Falta dizer que 6 e 7 são o mesmo plano e a ressalva do modelo anterior no print.
- **"Resultado" no slide 7:** não pode; nada foi executado. P0.
- **"desde" × "a partir de":** slide 8 errado (P0); slide 1 correto, sem ano; slide 7 certo.
- **Print:** todos os números batem (tabela abaixo).
- **Confidencialidade:** texto e notas sem TAGs, e-mails, links ou nomes (grep `BL-`, `sharepoint`, `@`: só "SharePoint" como nome de fonte no apêndice, sem URL). O print do slide 3 traz TAGs, áreas e idade de atraso: ok em sala interna; se o arquivo circular, recortar e anonimizar. Perguntar ao usuário quem recebe o arquivo.
- **Tempo:** fichas somam 9,0 min = 60 % de 15; folga de 40 % (≥ 25 %). Notas dos slides 1–8 ≈ 1.290 palavras ≈ 8,6 min a 150 palavras/min: confere. Slides 3 (202 palavras) e 1 (186) são os mais carregados.

## Tabela de conferência de números
| Slide | Valor no deck | Valor no arquivo | Arquivo | Resultado |
|---|---|---|---|---|
| 3 | 9 semanas acima de 40 HH | "9 semanas acima da capacidade" | print D01 | OK (contei 9 barras vermelhas) |
| 3 | pico 77 HH | S36: +37 sobre 40 = 77 | print D01 | OK |
| 3 (notas) | demanda 1.117 | 1.117 | print D01 | OK |
| 3 (notas) | capacidade 2.007, 40 HH/sem | 2.007; 40 por semana | print D01 | OK |
| 3 (notas) | 206 HH atrasadas | 206 (36 atrasadas) | print D01 | OK |
| 3 | ref. 23/11/2026; 14/12/2026 a 29/11/2027 | idêntico | print D01 | OK |
| 3 | 35 rotas sem balança | "35 atividades sem balança correspondente" | print D01 | OK |
| 4 | 60 / 326 / 95 / 139; 59 de 60 | idem | CLAUDE.md; `referencia-numeros.md` | OK (réplica; Desktop pendente, dito) |
| 5 | 287 + 26 = 313; 13; 326 nas 35 rotas | 287 / 26 / 13; 326 = 326 | CLAUDE.md (28–29/10); verificacao-2026-11-23 | OK; dado de 28–29/10 rotulado |
| 6 | 1.463 de 1.820; +357; 0 acima de 35; 106 a lançar | idem; 139 WO (780,5) + 106 (682,5) | `referencia-numeros.md` | OK (réplica; "a lançar" a confirmar, dito) |
| 7 | 50 de 52 entre 28 e 31,5; 29,86; 42 antecipadas; 17 postergadas; 1.552,5 HH | idem | MANUAL v6 (conferido em 24/11) | OK pela revisão anterior; **não reverificado nesta passada** |
| 7 | 0 (eAM, 35 HH) | 0 semanas acima de 35 | `referencia-numeros.md` | OK (janela 23/11/26–21/11/27, não a do v6) |
| 1, 7, 8 | 14/12/2026 | início do v6 no sistema | decisão de 25/11; MANUAL v6 | OK como data futura; "desde" errado (P0) |

## Perguntas que o gerente vai fazer e o deck não responde (devolver ao orador)
1. "Por que o print tem 206 HH atrasadas e o eAM tem 0?"
2. "O que são as 35 rotas sem balança? É erro?"
3. "As 2 semanas fora de 28–31,5 passam de 35?" (resposta provável: ficam no teto; confirmar.)
4. "Quem lança as calibrações reais, e em que rotina, até 14/12?"
5. "Até quando decido A e B, e posso decidir só um?" (A e B são independentes; falta a data.)

## O que está bom
Pedido no início e no fim com consequência; réguas 40 × 35 rotuladas em tela, fonte e fala; print real no lugar da projeção; 1.117, 2.007, 206, 9 e 77 conferem com o print; "313 + 13" nos pesos; folga de tempo de 40 %; plano B de 10 e 5 min; sem ganho inventado ("não medimos"); sem nomes, links ou e-mails.

## Status e próximo passo
Não liberado: `STATUS:` mantido (não editei deck nem notas). Para liberar: fazer as 2 trocas do P0 (slides 7 e 8), preencher o prazo da decisão, recortar o print do slide 3, confirmar origem do print e explicação das 35 rotas, ensaiar cronometrado (alvo 9 min) e dizer quem recebe o arquivo.

---

# (Histórico) Revisão do deck v2, 24/11/2026

**Arquivos revisados:** `deck/central-balancas-apresentacao-v2.pptx` (15 slides: 8 + apêndice; texto extraído do .pptx e PNGs de `deck/conferencia/`; o PowerPoint/LibreOffice não está disponível aqui, então não renderizei o v2 do zero: usei os PNGs do designer, que conferi em tamanho cheio: slides 1, 2, 3, 5, 7, 8 e 13), `deck/roteiro-orador.md`, `esqueleto.md`, `narrativa.md`, `plano.md`.
**Data:** 24/11/2026. **Audiência assumida:** gerente/diretor, interno. **Tempo:** 15 min.

## Veredito geral: BLOQUEADO

Motivos (P0): (1) os slides 6 e 7 se contradizem na lógica do pedido B e o deck não resolve; (2) o pedido B tem data (14/12/2026) que é a data de início do horizonte do v6, não uma data decidida; (3) o "antes" (18 semanas) é uma projeção que o próprio arquivo-fonte relativiza; (4) prazo da decisão em aberto no slide do pedido. Não há nenhum número inventado nem dado sensível indevido; a honestidade de status é boa. Os bloqueios são de lógica do pedido, não de veracidade grosseira.

## Leitura do cético (5 linhas)
Entendi que querem (A) publicar um relatório e (B) aplicar um balanceamento no eAM a partir de 14/12, sem prazo de decisão e sem custo. Convenceu: honestidade (réplica, render, "não medimos"), os pesos (326 = 326 nas rotas) e o visual limpo. Dúvida 1: o slide 6 diz que hoje já há 0 semanas acima de 35 HH com os dados do eAM; então por que preciso do v6 (slide 7)? Dúvida 2: o "18 semanas" é de uma projeção de 11/11 que o arquivo diz que o eAM suaviza (e o verificador do v5 registrou 0). Dúvida 3: o que A custa, quem mantém, até quando decido? Em uma frase, o pedido é entendido, mas o "por que B" não fecha.

## Lista priorizada

| Pri | Slide | Problema | Por quê | Correção sugerida | Resp. |
|---|---|---|---|---|---|
| P0 | 6 × 7 × 8 | O slide 6 mostra 52 sem. com 0 semanas acima de 35 (pico 35 em 2027-S09/S15) **com os dados atuais do eAM**. A própria referência diz "o plano v6 foi balanceado com esse teto" e a grade começa carga em 2026-S51 (S48–S50 = 0), ou seja, parece que o v6 **já está no eAM**. Então o slide 7 ("v6 reduz de 18 para 0") e o pedido B ("aplicar a partir de 14/12") ficam sem sentido, ou o slide 6 já é o resultado do v6. Fonte: `prototipos/simulacao-dual/referencia-numeros.md` (linhas "Primeiras semanas"). | O gerente vai ver 0 em dois slides e perguntar o que B muda. É a pergunta mais fatal do deck. | Perguntar ao usuário **se o v6 já está carregado no eAM** (lacuna L2). Se sim: B vira "confirmar/manter" e o slide 7 vira "resultado"; se não: explicar por que a grade do eAM de 23/11 já mostra 0 acima (ex.: o eAM suaviza) e o que B acrescenta. Mudar a pergunta ao usuário de "a confirmar" para decisão antes de apresentar. | estrategista + usuário |
| P0 | 1, 8 (notas, narrativa, esqueleto) | "A partir de 14/12/2026" aparece como data do pedido. **Origem encontrada:** é o início do horizonte do v6 ("Go-Live", segunda-feira, S51) em `final_balance/.../MANUAL_PROJETO_CALIBRACAO_v6.md` e `CONTEXTO_TECNICO_IA_BALANCEAMENTO_v6.md`. É data de planejamento do algoritmo, não decisão aprovada. O manual ainda exige lançar calibrações reais antes do Go-Live (simulador), o que não é citado. Faltam 20 dias da apresentação. | Data apresentada como compromisso sem aprovação; risco de a gerência perceber como prazo imposto ou inexequível. | Rotular: "data prevista no plano v6 (a confirmar)" ou transformar em pergunta ao usuário. Dizer o que precisa acontecer até lá (carga das calibrações reais). | usuário + narrativa |
| P0 | 3 e 7 | O "antes" (18 semanas, pico 42) vem do cenário v5, **projeção rígida**; `balanceamento/comparativo_cenarios.md` (nota ¹ e item 2) diz que o eAM recalcula e suaviza, e que o verificador do v5 com as datas do modelo registrou **0** semanas acima. O slide 3 usa o rótulo "Pico no cenário atual" e título "estouravam", e o slide 7 compara 18 (v5, projeção) com 0 (v6, algoritmo): métodos diferentes na mesma barra. | Causalidade/magnitude sem prova; é o argumento central do "e daí?". Ressalva existe, mas só em rodapé e em etiqueta. | Trocar "cenário atual" por "cenário v5 (projeção)"; no slide 7 não apresentar 18 → 0 como ganho comprovado; dizer na fala que o verificador do v5 deu 0. Ou rebaixar o slide 3 para risco potencial. | narrativa + slides |
| P0 | 8 e 1 | Prazo da decisão "a confirmar", sem data de retorno da pendência. O pedido existe e está no início e no fim (bom), mas sem prazo/consequência com data. | Critério do gate: pedido sem prazo = incompleto. | Usuário define prazo (sugestão: antes de 14/12, p.ex. data da reunião de decisão). Se não souber, o slide diz "decisão necessária até [dd/mm]" só depois de preenchido. Consequência: hoje "a carga segue sem nivelamento" é vaga e contradiz o slide 6. | usuário |
| P1 | Tempo | Fala de 11,5 min = 77 % de 15 min; folga de 23 % (< 25 % exigido; regra de 60–65 % recomenda ≤ 9,75). Soma das notas confere (11,5). Sem margem para pergunta, e o próprio roteiro prevê interrupções. | Estouro provável. | Cortar para ≤ 9–10 min: fundir slides 2 e 3 em um, ou cortar slide 4 para 45 s e slide 5 para 60 s; slide 1 para 1 min. | orador |
| P1 | 5 | Título "326 ativos **ligados** a balanças e rotas; 13 pedem correção" contradiz o corpo (13 sem vínculo; 26 só por observação). Em tamanho cheio o slide está legível, barras cinza com destaque azul em "13", eixo no zero. Dados 287/26/13 são de 28–29/10 (CLAUDE.md), 26 dias de idade; não reconfirmados em `qualidade/verificacao-2026-11-23.md` (que só confirma 326 nas rotas). | Título imprecisa; dado com 26 dias. | Título: "Dos 326 pesos, 313 têm vínculo com balança; 13 pedem correção de cadastro" (287+26=313). Rodapé com data 29/10 explícita (já há "28–29/10"). | slides |
| P1 | 1 (capa) | Em tamanho cheio: composição correta (faixa azul, assinatura colorida no branco). Título quebra com "uso" sozinho na última linha; a data "24/11/2026 · prazo da decisão: a confirmar" na capa expõe a pendência logo de início. | Órfã e pendência na capa. | Reduzir o título ou largura da caixa; tirar o "prazo a confirmar" da capa até haver prazo. | slides |
| P1 | 8 | Título "Peço A e B; o que falta está listado e nada foi prometido sem medir" é defensivo e não diz a decisão; "Sem decisão... sem nivelamento" não quantifica. Corpo ≥ 24 pt ok. "Falta:" em cinza claro e pequeno é o que o cético quer ler. | Pedido deve ser o título. | Título: "Peço duas decisões até [dd/mm]: publicar via App e aplicar o v6". Subir "Falta…" de contraste e peso. | slides |
| P1 | 2 | Diagrama do print 01 ilegível em projeção (texto ~5 pt no slide); título diz "planilhas e arquivos soltos". "Vínculo peso–balança feito à mão" não tem fonte explícita (CLAUDE.md fala em datas mantidas à mão; o vínculo vem do Parent Asset da planilha). "Base do PBIX" e "cadastro do eAM": o diagrama diz que `db_Balancas_Pesos` e `Assets` deixaram de ser usados em 20/10. | Slide ilegível; afirmação sem fonte. | Substituir por 3 caixas grandes; trocar "feito à mão" por "mantido na planilha" ou pedir confirmação ao usuário. | slides + usuário |
| P1 | 6 | Rodapé muito denso e "Base diferente do slide 3" sem explicar. Slide mistura 500,5 HH/ciclo, +357 folga e 0 semanas: 3 números (regra de 3 no limite). 52 sem. Planejado = 106 ocorrências "a lançar" (a confirmar) ainda parte do argumento de "cabe". Nota: no Ideal e no Planejado os totais são iguais (1.463), então "a lançar" não altera o "cabe". | Clareza. | Deixar 1 número âncora (folga +357 em 52 sem.), passar 500,5 e "a lançar" à fala/apêndice. | slides |
| P1 | A4 (13) × 4 | A4 usa "59 balanças" (render do print 16, 19/11) e o resto do deck "60"; "3 balanças vencidas" ao lado de "0 atrasadas" nas atividades eAM (slide 10/A1) vai gerar pergunta. | Divergência 59/60 aparece sem nota no A4; 3 vencidas (calibração da planilha) × 0 atrasadas (WO/grade) são bases diferentes. | Nota no A4: "59 = com atividade no eAM; 'vencida' = data de calibração na planilha, 'atrasada' = ordem/grade no eAM". Data de referência 23/11 com cópia de 19/11 já mostrada (bom). | slides |
| P1 | Q&A | As 5 perguntas prováveis do gerente (custo, quem mantém, e se não decidir, v6 já está no eAM, por que 0 aqui e 18 antes) estão cobertas no roteiro, mas as respostas de custo/mantenedor são "a definir". Nenhuma resposta cobre "e se o eAM já estiver balanceado" (P0 acima). | Cobertura incompleta. | Adicionar a pergunta ao A5 e ao roteiro assim que L2 for respondida. | orador |
| P2 | 4, 12 | Slide 4 é resumo de arquitetura (5 páginas) sem 'e daí'; título é descritivo. Apêndice 12 (A3) tem janelas de HH (1.463 × 1.552,5 × 500,5 × 644): confirmei que 1.463 e 1.552,5 vêm de fontes e janelas distintas (referencia-numeros.md; MANUAL v6, linha 23). | Não bloqueia. | Título de ação: "Os cadastros e as atividades do eAM agora respondem na mesma tela". | narrativa |
| P2 | 15 (A6) | Confidencialidade: o deck não tem TAGs, nomes ou links (conferi texto do .pptx; sem `SCAL-`, `BL-`, `sharepoint`, `@`). As notas citam caminhos de arquivos internos (`CLAUDE.md`, `qualidade/…`, `balanceamento/…`) nos rodapés dos slides, que revelam estrutura interna; aceitável se interno. Prints com dados reais citados em A6. | Se circular, rodapés com caminhos de repositório saem da sala. | Perguntar ao usuário quem receberá o arquivo; se sair da sala, trocar rodapé por "Fonte: documentação do projeto, 23/11/2026" e passar por `portfolio-revisor`. | usuário |
| P2 | Roteiro | "Fala de 11,5 min = 77%" já reconhecido na lacuna; falta ensaio cronometrado e plano B no slide. Notas com muitos "a confirmar" (L1–L8) ao vivo podem soar inseguras; agrupar em um quadro único no slide 8. | Tom. | Aceitar e consolidar. | orador |

## O que está bom
Títulos de ação em frase completa; sequência dos títulos conta a história; pedido no slide 1 e 8; honestidade de status (réplica, render, "não medimos", "a lançar a confirmar", v6 "não é execução"); sem percentual de ganho inventado; contraste e eixo no zero corretos nos gráficos; azul `#0057A5` e uma cor de destaque; unidades pt-BR (vírgula decimal, ponto de milhar) corretas; ortografia e acentuação sem erro encontrado; sem TAGs/nomes/links no deck.

## Tabela de conferência de números

| Slide | Valor no deck | Valor no arquivo | Arquivo | Resultado |
|---|---|---|---|---|
| 1, 4 | 60 balanças | 60 (BI, manuteníveis) | CLAUDE.md (29/10) | OK; 59 com atividade (referencia-numeros.md) explicado em rodapé do slide 4 |
| 4, 5 | 326 pesos ativos | 326 | CLAUDE.md; verificacao-2026-11-23.md | OK (pendente Desktop) |
| 4 | 95 atividades | 95 (59 balanças, 35 rotas, 1 semanal) | referencia-numeros.md | OK (réplica) |
| 4 | 139 WOs | 139 | referencia-numeros.md; verificacao | OK (réplica) |
| 5 | 287 / 26 / 13 | 287 / 26 / 13 (=326) | CLAUDE.md (28–29/10) | OK, mas idade de 26 dias e não reconferido em 23/11: sinalizado "pendente" |
| 5 | 326 nas 35 rotas | 326 = 326 | verificacao-2026-11-23.md | OK |
| 3 | 18 semanas acima, pico 42 | 18 / 42 (v5, 52 sem.) | balanceamento/comparativo_cenarios.md | Valor OK; **ressalva P0** (projeção rígida; verificador do v5 = 0) |
| 6 | 500,5 HH/ciclo | 500,5 | verificacao-2026-11-23.md | OK |
| 6 | 1.463 de 1.820; +357; 0 acima | 1.463,0 / 1.820 / +357,0 / 0 | referencia-numeros.md | OK (réplica, 23/11/2026 a 21/11/2027) |
| 6 | 139 WO (780,5) + 106 a lançar (682,5) | idem | referencia-numeros.md | OK ("a lançar" a confirmar, mostrado) |
| 6 (A1) | cobertura 53,3 % | 53,3 % | referencia-numeros.md | OK |
| 7 | 50 de 52 entre 28 e 31,5; média 29,86 | idem | MANUAL v6 (linhas 29–30) | OK |
| 7 | 42 antecipadas, 17 postergadas | 42 (−99,8 d) / 17 (+45,6 d) | MANUAL v6 (linhas 39–40) | OK |
| 7 | 1.552,5 HH, 14/12/2026–12/12/2027 | idem | MANUAL v6 (linhas 5, 23) | OK, janela rotulada |
| 8, 1 | "a partir de 14/12/2026" | Início do horizonte (Go-Live) do v6 | MANUAL v6 e CONTEXTO_TECNICO v6 | **Origem achada; não é decisão aprovada (P0)** |
| 11 (A2) | início ≥ 07/12/2026; certificado 730 d; 35 HH/sem | idem | comparativo_cenarios.md (linha 3) | OK |
| 13 (A4) | 59 balanças 3/1/55; 326 pesos 0/24/302 | idem | apresentacao/prints/LEIA-ME.md (linha 72) | OK como render; **não verificado no Desktop** |
| 2 | "3 fontes soltas" | controle, db_Balancas_Pesos, Assets | CLAUDE.md; print 01 | OK; "vínculo à mão": **sem fonte explícita** |

## Perguntas do gerente que o deck ainda não responde (devolver ao orador)
1. "Se o eAM já mostra 0 semanas acima (slide 6), o que o v6 muda? Ele já está carregado?"
2. "De onde vem 14/12 e é viável até lá? Quem lança as calibrações reais antes?"
3. "Quanto custa a licença do App e quem opera a atualização?" (hoje: "a definir").
4. "Se 3 balanças estão vencidas hoje (A4), por que o eAM diz 0 atrasadas?"
5. "Por que o v5 mostra 18 semanas se o verificador diz 0?"

## Status e próximo passo
Não liberado: manter `STATUS:` como está (não mudei nenhum arquivo). Ao usuário: responder L2 (v6 já no eAM?), confirmar/rotular a data de 14/12 e definir o prazo da decisão; depois ajustar P0/P1 e pedir nova revisão. Ainda precisa: ensaio cronometrado (alvo ≤ 10 min), conferência dos números no Desktop, captura real de tela se quiser dispensar a ressalva de "render", e definir se o arquivo circula (anonimizar rodapés).
