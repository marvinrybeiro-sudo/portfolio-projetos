# Esqueleto — VERSÃO 3 (enxuta; diretrizes do usuário de 25/11/2026)

**Audiência:** gerência (conhece o problema da calibração; não conhece Power BI nem eAM por dentro). **Formato:** reunião curta com deck, 6 slides de corpo + 1 slide "Fontes e bases" + apêndice mínimo. **Duração:** ~5–6 min de fala, sem ensaio; ~1 min por slide; 1 número-âncora por slide.
**Mensagem central:** Saímos de planilhas e de um BI antigo que mostrava o estouro, mas não o evitava, para uma Central única que mostra o que vence e uma carga de 52 semanas dentro da capacidade.
**Pedido:** nenhum de decisão. Reunião de **ciência**: dizer isso no slide 1. (A Central será publicada no workspace pelo próprio usuário; licença, TI e donos estão liberados; a atualização fica com o usuário.)
**Arco:** COMO ERA → PROBLEMAS → SOLUÇÕES → COMO FICOU.
**VERSÃO:** rascunho 3 (sem `narrativa.md` novo; `VERSÃO: final` só após o gate do usuário).

## Decisões do usuário refletidas
(a) Calibrações reais são lançadas manualmente por necessidade: é a rotina, não pendência; não aparece como "a decidir". (b) O print do slide 3 vem do **antigo BI**. (c) **Nenhuma fonte ou base nos rodapés**: só no slide final "Fontes e bases". (d) Onde havia gráfico de plano/semanas no teto, entra o gráfico **IDEAL** (eAM/Orbit, 52 semanas, 35 HH/semana). (e) Os 13 pesos sem Parent estão **corretos**: são independentes e compartilhados por várias balanças; 326 pesos = 313 vinculados + 13 independentes; nada a corrigir. (f) Fala curta, sem ensaio.

## Pirâmide (3 blocos, regra de 3)
- **Topo:** a Central trocou controle solto por uma visão única, e a carga das 95 atividades cabe na capacidade.
- **1. Como era e o problema** (slides 2–3): controle espalhado; BI antigo mostrando semanas acima da capacidade.
- **2. O que construímos** (slide 4): 60 balanças, 326 pesos, 95 atividades num só modelo.
- **3. Como ficou** (slides 5–6): Ideal 52 semanas dentro de 35 HH; visão única de prazo.

## Tabela
| # | Título-conclusão | Mensagem única | Número-âncora | Tempo |
|---|---|---|---|---|
| 1 | Hoje mostro como a Central de Balanças resolveu o controle das calibrações (reunião de ciência) | Resposta primeiro + "sem pedido de decisão" | 60 balanças · 326 pesos · 95 atividades | 0,5 |
| 2 | Antes, prazos e vínculos viviam em planilhas e arquivos soltos | Controle em planilha e base própria; vínculo peso-balança feito à mão; ninguém via o esforço da semana | 3 fontes soltas (sem tempo gasto: não há medição) | 0,75 |
| 3 | No BI antigo, 9 semanas passavam da capacidade, com pico de 77 HH | Ver o prazo não bastava: a carga estourava | **9 semanas acima · pico 77 HH** (print real do antigo BI; régua daquele BI = 40 HH; rotular na tela) | 1 |
| 4 | Construímos uma Central única: 60 balanças, 326 pesos e 95 atividades | O que foi feito, em 3 números | **95 atividades** (60 balanças + 326 pesos = 313 vinculados + 13 independentes compartilhados) | 1 |
| 5 | Em 52 semanas, a carga ideal cabe nos 35 HH por semana | Gráfico IDEAL: nenhuma semana acima | **0 semanas acima · 1.463 HH de 1.820 de capacidade** (pico 35) | 1,25 |
| 6 | Agora os prazos e a carga estão numa visão só | Print da visão Central (Início/Visão Operacional) | **1 visão** no lugar de 3 fontes (usar só o que o print mostra) | 0,75 |
| 7 | Fontes e bases | Lista única de fontes, datas e régua (slide de consulta, não falado) | — | 0 |

Fala ~5,25 min (+ fecho de 20 s, ~5,5 min). Teste dos títulos em sequência: era solto → estourava → construímos → cabe → uma visão só.

## Slide 7 — Fontes e bases (único lugar das fontes)
Planilha de controle e Orbit/eAM (Quasar, WOs; extração 23/11/2026); réplica em Python, ainda sem conferência no Desktop (`prototipos/simulacao-dual/referencia-numeros.md`); pesos e vínculo de 28–29/10 (CLAUDE.md); print do antigo BI (régua 40 HH, janela 14/12/2026–29/11/2027, demanda 1.117, capacidade 2.007); gráfico Ideal: capacidade 35 HH/semana (1 técnico, 7 h, seg–sex, sem feriados), 23/11/2026–21/11/2027; prints do render (35/36), não do Desktop. **Ressalva a manter aqui:** nenhum ganho em horas ou R$ é afirmado.

## Cortado (e para onde foi)
- Pedido A/B e prazo da decisão; consequência de não decidir (não há decisão).
- SCQA formal e fio de tensão com 18 semanas/pico 42 (projeção v5): substituído pelo print real do antigo BI.
- Slide do balanceamento v6 (50 de 52 semanas, 42 antecipadas/17 postergadas, 1.552,5 HH): fora do corpo; apêndice só se perguntarem.
- Slide de pesos com "13 pedem correção": removido (os 13 estão corretos); vira nota no apêndice.
- Explicações de "206 HH atrasadas × 0" e "35 rotas sem balança" (dispensadas).
- Rodapés de fonte, régua e janela em todos os slides (movidos ao slide 7).
- Planejado × Ideal, "a lançar", 139 WOs, 106 a lançar, 12 semanas, cobertura de WO; 500,5 HH/ciclo; 644 HH; divergência 60 × 59 (agora só 60 no corpo).
- Situação de prazo do render (3 vencidas, 24 até 30 d): não conferida no Desktop.
- Pendências do Desktop e do App no corpo; licença/TI (liberados).
- Perguntas ao líder sobre prazo, v6 no eAM, "a lançar", tempo gasto.

## Apêndice mínimo
A1 Como o Ideal é calculado e por que é "ideal" (grade da Quasar; ignora WOs). A2 Planejado × Ideal em 1 tabela (139 WOs + 106 a lançar; "a lançar" a confirmar), só se perguntarem. A3 Balanceamento v6 (50/52 entre 28 e 31,5 HH; resultado do algoritmo). A4 Perguntas prováveis: quem mantém? (a atualização é do usuário; calibrações reais lançadas manualmente por necessidade); feriados; ganho em horas (não medido).

## Pendências e premissas
- **Premissa:** o print do slide 3 é o do antigo BI (9 semanas acima de 40, pico 77), com a régua daquele BI dita na tela; o título evita comparar 77 com 35. **Não** dizer "9 semanas acima de 35".
- **Cuidado de rigor:** slide 3 (régua 40, janela 14/12/26–29/11/27) e slide 5 (régua 35, 23/11/26–21/11/27) são bases diferentes; não os apresentar como "antes e depois" do mesmo cálculo. Slide 5 afirma só "cabe", não "melhorou de 9 para 0".
- **Perguntas ao `apresentacao-lider`:** (1) confirmar que o deck circula ou não (se circular, anonimizar o print e passar pela Comunicação); (2) o slide 6 usa qual print (16-inicio-render ou captura real do Desktop)?; (3) se o usuário quer manter "sem pedido" ou fechar com uma frase de próximo passo.
- **Números só de réplica:** slides 4 (95 atividades) e 5 (1.463/1.820) vêm de `referencia-numeros.md` e do `dados-semanais.json`; ainda sem conferência no Desktop.
