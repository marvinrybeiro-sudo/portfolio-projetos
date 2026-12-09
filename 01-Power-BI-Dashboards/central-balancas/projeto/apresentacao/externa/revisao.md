# Revisão — `calibracao-gerencia-v4.pptx` (30/11/2026)

## Veredito v4: AJUSTES (nenhum P0 aberto)

Conferência independente (Python `-I`) contra `basesorbit/WOs_contratada_c_cs_calib.xlsx` (relatório "XXEAM Work Order Operation Resources - New", 30/11/2026) e o controle do OneDrive salvo em 30/11 11:43. PNGs de `conferencia-v4/`. Slides 1 a 5 idênticos (XML e notas) ao v2. pptx não alterado; STATUS não alterado.

### Números
| Item | No deck | No arquivo | Resultado |
|---|---|---|---|
| WOs | 138 válidas, 1 cancelada | 139: 138 Released, 1 Cancelled (Z34-BL-002, 14/12) | OK |
| 12 departamentos (slide 10) | 28, 21, 14, 12, 11, 11, 10, 7, 6, 6, 4; T801 8 | `Owning Department`, idem | OK |
| Asset numbers | 95 (59 + 35 + 1) | idem | OK |
| Slides 11-15 | linhas, datas, quantidades, subtotais | 96 de 96 linhas, 0 divergência (Z21-BL-013 em dois departamentos) | OK |
| Departamento a partir de 21/12 | do equipamento | `Owning Department` = departamento do ativo em 134 de 134 | OK, confirmado |
| Pesos | 57 balanças; 287 + 26 + 13 = 326 | 57 balanças, 326 pesos, 326 com asset number, 287 com Parent de balança | OK |

Atenção: `Assigned Department` e `Department` (da operação) continuam T801-CIVIL em 139 de 139. A associação confirmada está só em `Owning Department`.

### P0 e P1 da v3
| Item | Situação |
|---|---|
| P0 departamento nas WOs | Resolvido (`Owning Department`) |
| P0 WOs de balanças fora de uso | Encerrado por decisão do usuário: manter e cancelar depois. A de 14/12 já está cancelada; seguem válidas 3 (Z34-BL-002 em 31/05/27; Z06-BL-008 em 25/01/27 e 12/07/27) |
| Tabelas sobre o rodapé | Resolvido nos PNGs |
| Aviso interno na tela; `*` | Resolvido |
| Total 300 | Resolvido (287 / 26 / 13, 326) |
| TAG do B-17 | Resolvido |
| Divisória "Anexo" e notas | Resolvido |
| Datas em feriado | Aberto: 24/12 (4), 25/12 (2), 31/12 (1), 01/01 (1) |
| Quais são as WOs de 14 a 20/12 | Parcial (ver P1 1) |
| Títulos sem ação; de-para área x departamento | Aberto, agora como P2 (é anexo) |

### Lista priorizada
| P | Slide | Problema | Correção sugerida | Responsável |
|---|---|---|---|---|
| P1 | 4, 5, 10, 15 | As WOs de 15, 17 e 18/12 estão em T801-CIVIL. Quem filtrar pelo próprio departamento (254-MANUT, 148A-RETRO, 134G-MANUT) não as vê, justo as que o slide 4 pede para confirmar. A correspondência está só nas notas | No 15 (e no rodapé do 10), escrever o dono ao lado: AR-LC16-INST-Z06-005 (254-MANUT), AR-LC09-INST-Z03-003 (148A-RETRO), Z21-BL-013 (134G-MANUT) | slides |
| P1 | 5, 10 | No eAM há dois campos de departamento; o atribuído da operação é T801-CIVIL em todas | Dizer na fala, ou no 5, qual campo filtrar (departamento proprietário da WO). Confirmar o nome na tela do eAM | usuário, orador |
| P1 | 3 | "139 WOs já lançadas" (nota: referência 23/11) x "138 WOs programadas" no 10 | No slide do usuário: "138 WOs programadas (30/11)". Decisão dele | usuário |
| P1 | 11, 13, 14 | WOs em 24/12, 25/12, 31/12 e 01/01 | Confirmar as datas ou preparar a resposta | usuário, orador |
| P2 | 15 | "95 asset numbers", mas os subtotais somam 96; a explicação está só no 10 | Repetir a frase no rodapé do 15 | slides |
| P2 | 7 x 10 | 57 balanças (pesos) x 59 (WOs) sem explicação na tela | "59 inclui 2 balanças fora de uso, com WOs a cancelar", ou responder na fala | slides, orador |
| P2 | notas 10-15 | Informação interna ("fora de uso", "serão canceladas") repetida em 6 slides de um arquivo que circula | Deixar uma vez, ou tirar antes de enviar | slides |
| P2 | nota do 4 | Ainda diz "não conferida em arquivo" (está conferida) | Atualizar, se o usuário quiser | usuário |
| P2 | 6-15 | Corpo de 11 a 14 pt; TAGs numa peça que sai do departamento | Aceitável como anexo de consulta; confirmar que fica interno à empresa | usuário |

### Contradições com os slides 1 a 5 (não editados)
1. 3: 139 x 138 (P1).
2. 1 e 3: plano "a partir de 14/12"; a primeira WO válida é 15/12 (a de 14/12 foi cancelada). O início do plano continua correto; ter a resposta pronta.
3. 4 e 5: "seu departamento" vale a partir de 21/12; o 5 não faz a ressalva das WOs de 15 a 18/12.
4. 4: "14 a 20/12, confirme já": há 4 WOs válidas (15 a 18/12), uma delas o atendimento semanal.
5. 1: escopo "recurso da CONTRATADAC": as WOs são todas CS-CALIB; os pesos do anexo vêm do controle. Confirmar que o escopo é o mesmo.
6. Continuam os pontos da v2 sobre os slides 1 a 5 (régua 28 x 35, aviso de 3 semanas já no limite).

**Para liberar:** ajustar os P1, ensaiar e confirmar quem recebe o arquivo.

---

# Histórico: revisão da v3

# Revisão — `calibracao-gerencia-v3.pptx` (30/11/2026)

## Veredito v3: BLOQUEADO

Audiência: gerências de outros departamentos. Tempo assumido: 5 a 7 min para os slides 1 a 5; slides 6 a 13 só como anexo. Slides 1 a 5 idênticos (XML e notas) ao `calibracao-gerencia-v2.pptx` em disco. pptx não alterado; STATUS não alterado. Conferência em Python (`-I`), independente do `tabelas_v3.py`.

**Leitura do cético:** a calibração passa a ser programada, e preciso avisar com 3 semanas e liberar o equipamento. As tabelas mostram quando é a minha. Dúvida: o slide 4 diz que a WO já tem o meu departamento e o slide 9 diz que não.
**Bom:** os totais e as linhas dos slides 6 a 13 conferem com as fontes.

### Campo de departamento (todas as 60 colunas de `ReportOutput`; extração de 25/11)
| Coluna | Nas 139 WOs | Nas 134 a partir de 21/12 |
|---|---|---|
| `Owning Department` (departamento da WO) | T801-CIVIL 136; 010A-MANUT 3 | T801-CIVIL 131; 010A-MANUT 3 |
| `Asset Owning Department` (dono do ativo) | 12 departamentos | 12 departamentos |

Não há coluna de departamento atribuído ou de operação. `Area` é código de local (134F, LING, Z26...), não departamento. `Deliver To Location` e as demais não trazem departamento. A afirmação "a partir de 21/12 as WOs já estão associadas a cada departamento" **não aparece em nenhum campo**. O autor está correto. Uma mudança feita no eAM depois de 25/11 não pode ser descartada: só nova extração confirma.

### Lista priorizada
| P | Slide | Problema | Por quê | Correção sugerida | Responsável |
|---|---|---|---|---|---|
| P0 | 4, 5, 9 | "WOs já com seu departamento" (4) e "WOs do seu departamento" (5, título e eAM) contra "ainda é T801-CIVIL em 136/139" (9) | Contradição na mesma peça; quem filtrar pelo próprio departamento não achará as WOs | (a) Extrair de novo e confirmar o campo; ou (b) trocar por "Procure pelo asset number (anexo)". Não basta apagar o aviso do 9 | usuário, depois slides |
| P0 | 9, 11 | A primeira WO de todo o plano (14/12, SCAL-LC21-Z34-BL-002) é de balança marcada hoje como não manutenível; também SCAL-LC06-Z06-BL-008 (25/01/27). São 4 WOs, 2 em cada | Pede-se à área liberar um equipamento que o controle diz estar fora. O "14/12" de 254-MANUT depende dele | Confirmar: cancelar a WO no eAM ou corrigir o `Manutenível`. Depois regerar. Não levar o `*` ao público | usuário |
| P1 | 10, 12 | Tabelas passam sobre o rodapé (10, coluna esquerda, última linha; 12, coluna direita, subtotal de 232-MANUT) | Texto sobreposto no PNG | Menos linhas por coluna; conferir no PowerPoint | slides |
| P1 | 9 | Aviso "Atenção: ... campo departamento da própria WO..." na tela | Nota interna de qualidade de dado; o público externo lê como erro | Resolver o P0 e levar a ressalva para as notas | slides |
| P1 | 6, 8 | Linha "Total geral": "Pesos" 300 e "Compart." 26, com "57 balanças · 326 pesos" | 300 = 287 + 13 sem vínculo; no 6 "Pesos vinculados" é 287. Parece erro | Mostrar 326 na coluna Pesos com Compart. explicado, ou três parcelas (287 / 26 / 13) como no 6 | slides |
| P1 | 7 | Coluna "TAG da balança" traz o asset number em B-17 (`SCAL-LC01-WT-Z01-017 (B-17)`) | O controle tem TAG `WT-15C-017 (B-17)` | Usar a TAG do controle | slides |
| P1 | 10-13 | WOs em 24/12, 25/12, 31/12 e 01/01 (ex.: 134-013 em 25/12; Z17-BL-012 em 01/01) | Primeira pergunta da sala; a nota do 4 diz que feriados não estão no plano | Confirmar as datas ou dizer "datas em feriado serão reprogramadas", se for verdade | usuário |
| P1 | 4, 9-13 | O 4 pede confirmar 14 a 20/12, mas não diz quais são | São 5 WOs: 14/12 Z34-BL-002 e 15/12 AR-LC16-INST-Z06-005 (254-MANUT); 16/12 semanal (T801-CIVIL); 17/12 AR-LC09-INST-Z03-003 (148A-RETRO); 18/12 Z21-BL-013 (134G-MANUT). Em 30/11, 3 semanas já alcançam 21/12 | Destacar essas linhas ou listar nas notas | slides, orador |
| P1 | 6-13 | 8 slides de tabela depois do fecho, sem divisória "Anexo", com corpo de 11 a 14 pt e sem notas | Não são projetáveis e o fecho deixa de ser o fim; 13 slides em cerca de 5 min | Divisória "Anexo: consulte a sua área", ou enviar como arquivo separado | slides, usuário |
| P1 | 6, 7, 9 | Títulos sem a mensagem ou com jargão ("326 pesos já têm TAG cadastrada"; "Pesos com TAG por balança") | O gerente não sabe o que fazer com o dado; pesos não ligam com "Rotas de pesos" nem com as WOs | Ex.: "Localize a sua balança e os pesos dela"; "Localize a sua primeira data" | narrativa |
| P1 | 7, 8 vs 10-13 | Pesos organizados por área e TAG; WOs por departamento e asset number | A área não consegue cruzar; não há de-para área x departamento nem TAG x asset number | Acrescentar asset number (ou área) numa das tabelas | slides, usuário |
| P2 | 8 | `Z11-BL-002` aparece em AMBULATÓRIO e em PORTARIA | São dois ativos (SCAL-MED e SCAL-ADM) com a mesma TAG; parece duplicata | Mostrar o asset number ou o local | slides |
| P2 | 6-13 | "Manuteníveis", "Compart.", "Orbit", "Quasar", "duplicatas da atividade antiga", nome do arquivo .xlsx | Jargão interno | "Fonte: eAM, 25/11/2026"; detalhe nas notas | slides |
| P2 | 8, 9, 13 | 57 balanças (pesos) x 59 (WOs); 95 asset numbers misturam balança, rota e prédio | Exige a nota para entender | Resolve com o P0; dizer "59 balanças + 35 rotas + 1 atendimento" | slides |
| P2 | eAM | Há 9 WOs "Unreleased" da atividade antiga de inspeção (148-OFCEL) nos mesmos ativos, a partir de 14/12; outras equipes têm WOs de calibração/inspeção nesses ativos | Quem olhar o eAM verá mais WOs que a tabela | Confirmar se as 9 serão canceladas; preparar resposta | usuário, orador |
| P2 | 6-13 | TAGs e asset numbers numa peça que sai do departamento (o briefing pedia sem TAGs) | Pedido posterior do usuário | Confirmar que o arquivo fica interno à empresa | usuário |

### Contradições entre os slides 1-5 (não editados) e os novos
1. 4 e 5 x 9 e rodapés 10-13: departamento na WO (P0).
2. 1: "calibração com uso do recurso da CONTRATADAC". Os slides 6-8 contam todos os pesos e balanças manuteníveis, e 2, 3 e 5 não citam o recurso. Confirmar se o escopo é o mesmo.
3. 4 ("libere o equipamento") x 11: duas balanças com WO estão marcadas como fora (P0).
4. 4 e 5 ("seu departamento") x 6-8 (organizados por área).
5. 4 ("14 a 20/12, confirme já") x 5 e 1 ("avise 3 semanas antes"): em 30/11 o prazo das primeiras datas já venceu; ponto já aberto na v2.
Continuam abertos os itens da v2 sobre os slides 1-5 (régua 28 x 35, canal de aviso).

### Conferência de números
Controle: cópia OneDrive salva em 30/11/2026 09:03. WOs: `basesorbit/WOs_contratada_c_cs_calib.xlsx`, Report Run Date 25/11/2026. Atividades: Quasar, recurso CS-CALIB.

| Slide | No deck | No arquivo | Resultado |
|---|---|---|---|
| 6, 8 | 57 balanças | 63 com TAG, 6 não manuteníveis, 57 | OK (a referência de 29/10 no `CLAUDE.md` traz 60; a cópia local de 19/11, 59) |
| 6 | 23 balanças com pesos | próprios ou compartilhados | OK |
| 6 | 287 / 26 / 13 / 326 | 287 / 16 + 10 / 13 / 326 | OK |
| 6-8 | linhas e subtotais por área e balança | recontagem por Parent Asset | OK (compartilhados pela regra das observações) |
| 6-8 | 326 com TAG | 326 de 326 com Asset Number | OK |
| 9 | 139 WOs; 59 / 35 / 1; 95 assets | idem; todas "Released" | OK |
| 9 | WOs e 1ª data por departamento (12) | idem | OK |
| 9 | 136, 131 de 134, 3 | idem | OK |
| 9 | 2 balanças não manuteníveis com WO | Z34-BL-002, Z06-BL-008 | OK |
| 10-13 | 95 linhas (departamento, asset, 1ª WO, quantidade, `*`) | 95 de 95, 0 divergência | OK |
| 4, 5 | WOs com departamento a partir de 21/12 | nenhum campo | **Divergente** |
| 3 | 139 WOs | 139 | OK |

### Perguntas sem resposta (para o orador)
1. Como acho as minhas WOs no eAM se o departamento é T801-CIVIL?
2. Por que há calibração em 25/12 e 01/01?
3. A balança de 14/12 está em uso?
4. Quanto tempo o equipamento fica parado?
5. Qual é o meu departamento para a minha área e TAG?

**Para liberar:** o usuário resolve o departamento (nova extração ou novo texto) e o status das duas balanças; depois ajustar os P1, ensaiar e confirmar a distribuição do arquivo.

---

# Histórico: revisão da v2

# Revisão — `calibracao-gerencia-v2.pptx` (passada curta, 30/11/2026)

## Veredito v2: AJUSTES (nenhum P0 aberto)

Conferidos os PNGs de `conferencia-v2/`, texto, notas, séries dos 3 gráficos (iguais ao CSV) e `dados/carga_semanal.csv`. Deck não editado; STATUS não alterado. Audiência: outras gerências.

### Situação dos P0 e P1 da v1

| Item da v1 | Situação | O que falta |
|---|---|---|
| P0 "Programado no eAM" | Resolvido: "139 WOs já lançadas no eAM" (referência 23/11); ressalva nas notas | Ver P1 novo 2 |
| P0 326 pesos | Resolvido (retirado) | - |
| P1 canal de aviso | Resolvido na tela (slides 4 e 5) | As notas dizem "padrão adotado, a confirmar": o usuário confirma os dois nomes e que podem circular |
| P1 primeiras semanas | Parcial: "14 a 20/12, confirme já" | Dizer a quem confirmar e como achar essas WOs (sem departamento). Em 30/11 o prazo de 3 semanas alcança até 21/12, e avança conforme a data da apresentação |
| P1 três ações no slide 4 | Resolvido | - |
| P1 pedido no início e consequência | Parcial: pedido na capa | Falta o efeito de não liberar |
| P1 régua 35 x 28 | Resolvido no cálculo | Clareza: P1 novo 1 |
| P1 coberturas diferentes | Parcial: "compare o formato, não o total" | "Semana vazia = sem registro" só está nas notas |
| P1 "Sob demanda... em ondas" | Aberto: título igual | "Pelas datas registradas, o trabalho se concentrava em algumas semanas", ou o usuário confirma "sob demanda" na janela toda |

### Linha de 28 HH
| No deck | CSV | Resultado |
|---|---|---|
| 5 semanas acima de 28 | 23/03/26 35; 06/04 45,5; 08/06 70; 05/10 56; 19/10 49 (3 semanas iguais a 28 não contam) | OK |
| 70 HH, 2,5 vezes a linha | 70 / 28 = 2,5 | OK |
| Plano: pico 28, nenhuma acima | pico 28 (2 semanas), 0 acima | OK |
| 35 com o semanal | 28 + 7 | OK |
| 139 WOs (slide 3) | `prototipos/simulacao-dual/referencia-numeros.md`, 23/11 | OK na referência; não reconferido no eAM hoje |

Está correto, mas **confunde quem é de fora**. O slide 2 mostra 28 antes de apresentar o 35 ou o "atendimento semanal", explicados só por "35 - 7" no rodapé pequeno. O slide 3 diz 35 no título e no número grande, e os dois gráficos mostram 28. Ninguém diz o que é o 35. A ressalva de que a linha não era limite antes está só nas notas.

### P1 a ajustar
1. Slides 2 e 3 (slides/narrativa): falar em uma só régua na tela. Sugestão: título "No plano, nenhuma semana passa de 28 HH de calibrações"; número grande 28; linha rotulada "limite do plano: 28 HH"; rodapé único "Fora das barras: 7 HH fixas de atendimento semanal (total 35 HH)". Confirmar com o usuário, pois muda o título.
2. Slide 3 (slides): "139 WOs já lançadas" ao lado de "Plano de 52 semanas" pode soar como plano todo lançado, e "ainda não executado" saiu da tela. Sugestão: "Plano de 52 semanas, ainda não executado; 139 WOs lançadas até 23/11, o restante a lançar".
3. Itens parciais ou abertos da tabela acima.

### P2
Rodapés e eixos abaixo de 24 pt; "linha: 28 HH" solta no canto; `esqueleto.md` e `briefing.md` ainda com 35, "4 semanas", "o dobro" e 326; descrição do arquivo ainda é a do modelo.

Confidencialidade: busca sem TAGs, e-mails ou links; há dois nomes de pessoas nos slides 4 e 5.

**Para liberar:** o usuário confirma o canal e os nomes, decide a régua e o título do slide 2 e ensaia.

---

# Histórico: revisão da v1

# Revisão — `calibracao-gerencia-v1.pptx`

30/11/2026. Audiência assumida: gerências de outros departamentos; 5 slides, cerca de 5 min. Revisados PNGs, texto, notas, dados embutidos, `dados/`, `briefing.md` e o encarte. Deck não editado.

## Veredito: BLOQUEADO

Há dois pontos de veracidade e status (P0). O restante são ajustes.

## Leitura do cético (títulos, capa e fecho)
Entendi: a calibração passa a ser programada e, se eu precisar mudar, aviso 3 semanas antes.
Convence: o contraste visual entre ondas e plano nivelado; a ressalva de estimativa está na tela.
Dúvidas: avisar a quem? O que acontece se eu não liberar? O que faço sobre as primeiras semanas, cujo prazo de aviso já passou?
O pedido não aparece na capa. O porquê para a minha área (ganho ou risco) não é dito.

## Lista priorizada

| P | Slide | Problema | Por quê | Correção sugerida | Responsável |
|---|---|---|---|---|---|
| P0 | 3 | "Programado no eAM. Plano de 52 semanas" (a nota diz "já está no eAM") | A referência de 23/11 mostra 139 WOs e 106 ocorrências ainda "a lançar" em 52 semanas (cobertura de 53,3% do HH); o 1º "a lançar" é em 01/2027. A regra "a lançar" está por confirmar | "Plano de 52 semanas, ainda não executado. Atividades carregadas no eAM; parte das ordens ainda será gerada." Conferir num relatório atual | usuário, slides, orador |
| P0 | 5 | "326 pesos com TAG (29/10)" como número-âncora | O briefing manda reconferir. A planilha local atual dá 328 (contagem simples: TAG preenchida e Manutenível diferente de 0, sem replicar todo o modelo). Também não serve à decisão e não se liga ao título | Retirar. Usar como âncora "3 semanas" ou "21/12" | slides, usuário |
| P1 | 4-5 | Não há canal para avisar; os nomes são só para "casos particulares" | O pedido principal não é executável | "Avise: [canal ou contato]", no 4 e no fecho | usuário |
| P1 | 4 | Para WOs até cerca de 21/12, o aviso de 3 semanas já venceu ou está vencendo (14/12 menos 3 semanas = 23/11); as de 14 a 20/12 também não vêm associadas ao departamento | A primeira pergunta da sala | Dizer como tratar as primeiras semanas e como a área acha essas WOs | usuário |
| P1 | 4 | "Liberar o equipamento" só está no título; a linha do tempo diz "você avisa" sempre; "2 semanas" e "1 semana" não informam | Parece que toda calibração exige aviso | Três ações: conferir WOs; pedir ajuste 3 semanas antes; liberar no dia. Linha: "Precisa mudar? avise até aqui" | slides |
| P1 | 1, 4 | O pedido não está no início; falta a consequência | Quem é de fora precisa saber o que se pede e o que acontece se não fizer | Subtítulo: "Precisamos que a sua área confira as datas e libere o equipamento". Dizer o efeito de não liberar, sem prometer o que não foi medido | narrativa |
| P1 | 2-3 | Régua: barras sem os 7 HH semanais contra uma linha de 35 que os inclui | Sem o semanal, o limite equivalente é 28. O erro favorece o "antes" (com 28 seriam 5 semanas, não 4), mas "pico 28, linha 35" confunde | Preferível: somar 7 HH ao plano e manter só o histórico com a mesma soma, se o usuário confirmar que o semanal existia; senão, linha em 28 nos dois, explicando "35 menos 7". Não somar sem essa confirmação | usuário, slides |
| P1 | 2-3 | Coberturas diferentes: antes = 554 HH, 59/59 balanças e 23/35 conjuntos; plano = 1.188,5 HH. A tela diz só "parcial" | O gráfico induz a comparar volume; as semanas vazias parecem ociosidade | Na tela: "Mostra só parte (cerca de metade). Compare o formato, não o total; vazio = sem registro." | slides |
| P1 | 2 | "Sob demanda, o trabalho vinha em ondas" é afirmado como fato | São datas, não atendimentos; o começo vazio vem da sobrescrita; "sob demanda" na janela toda não foi confirmado (pergunta 6 do briefing) | "Pelas datas registradas, o trabalho se concentrava em algumas semanas" | narrativa, usuário |
| P2 | 3 | "Nenhuma semana passa de 35" soa como resultado; o número grande 35 difere do pico 28 do gráfico | É plano | "No plano, nenhuma semana passa de 35 HH" | slides |
| P2 | 2-5 | Jargão: HH, eAM, WO, TAG; "régua do plano novo" na nota; HH só aparece definido depois do título e do número | Público externo | "horas de trabalho"; "eAM (sistema de manutenção)"; WO definido no 1º uso; retirar TAG | slides, orador |
| P2 | 2-3 | Barras escuras sem legenda; "linha: 35 HH" solta; eixos e notas em 14 a 20 pt | Regra dos 5 segundos e corpo de 24 pt ou mais | Rótulo "35 HH" junto à linha; "escuro = acima do limite"; aumentar fontes | slides |
| P2 | 4-5 | O interesse da área (qual equipamento, quando) não tem um "como achar" | É o que importa a quem é de fora | Uma linha ou print sem TAG de como filtrar as WOs por departamento | usuário, slides |
| P2 | arquivo | Propriedades: título "EMPRESAX — modelo de apresentação", autor "Design system EMPRESAX" | Fica visível a quem receber | Ajustar o título | slides |

## Confidencialidade e rodapé
- "Uso interno" está nos 5 slides (na capa, sem número). Adequado enquanto não sair da empresa.
- A busca no XML não achou e-mails, links do SharePoint nem TAGs de balança. As 3 planilhas embutidas nos gráficos têm só semana, HH e limite.
- Há dois nomes de pessoas no slide 5 (os mesmos do encarte). O usuário deve confirmar que podem circular.

## Tempo
Esqueleto: 0,5 + 1 + 1,25 + 1,5 + 0,75 = 5 min. As notas são mais curtas que isso. Cabe se houver 7 min ou mais de espaço (folga de 25% ou mais com as perguntas à parte). Não cronometrado.

## Conferência de números
O script foi reexecutado com a saída fora do projeto; os dois CSV saem idênticos aos de `dados/`, e as séries embutidas no pptx são iguais.

| Slide | No deck | No arquivo | Fonte | Resultado |
|---|---|---|---|---|
| 1, 3 | 14/12/2026 | 14/12/2026 | CLAUDE.md, encarte | OK |
| 2 | 70 HH, "dobro de 35" | 70 (semana de 08/06/26) | carga_semanal.csv | OK como estimativa |
| 2 | 4 semanas acima de 35 | 4 (45,5; 56; 49; 70) | script | OK; régua ver P1 |
| 2 | janela 12 meses | 01/12/25 a 29/11/26 | script | OK; a data final não está legível no gráfico |
| 3 | pico 28; com semanal, 35 | 28; 35 | script, v6_solution | OK |
| 3 | nenhuma semana acima de 35 | 0 | script; referência de 23/11 | OK como plano |
| 3 | 52 semanas, programado no eAM | 139 WOs + 106 a lançar | simulacao-dual/referencia-numeros.md | **Divergente (P0)** |
| 4 | 3 semanas | 3 semanas | encarte/email.md | OK |
| 4 | WOs com departamento a partir de 21/12 | informado em 30/11 | briefing | **Não verificado em arquivo**; conferir antes |
| 5 | 326 pesos (29/10) | 326 em 29/10; 328 na contagem simples atual | CLAUDE.md; planilha local | **Reconferir (P0)** |
| 5 | em publicação | publicação não registrada | CLAUDE.md etapa 7 | OK |
| fala | HH padrão de hoje, histórico parcial | 554 de cerca de 1.186 (47%) | script | OK |

## Perguntas sem resposta no deck (para o orador)
1. Aviso o ajuste a quem e por qual meio?
2. E as calibrações das primeiras três semanas?
3. Quanto tempo o equipamento fica parado, e quantas vezes por ano na minha área?
4. O que acontece se eu não liberar no dia (reprogramação, vencimento do certificado)?
5. Como vejo a lista da minha área enquanto o painel não é publicado?

## Para liberar
Corrigir os dois P0, informar o canal de aviso e o tratamento das primeiras semanas, e pedir nova revisão. O STATUS não foi alterado.
