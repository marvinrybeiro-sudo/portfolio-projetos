# Narrativa — Central de Balanças (25/11/2026, v3 enxuta)

**Formato:** reunião de ciência para a gerência, ~5,5 min, sem pedido e sem A/B. **Arco:** COMO ERA → PROBLEMAS → SOLUÇÕES → COMO FICOU. Um número-âncora por slide; sem fontes nem rodapés de base nos slides (só no slide 7).

## Fio condutor (3 frases)
Para saber o que vencia era preciso abrir arquivos soltos, e mesmo com o prazo à vista o BI antigo mostrava semanas além da capacidade. Construímos uma Central única, com ativos e atividades no mesmo modelo, e a carga ideal de 52 semanas cabe nos 35 HH por semana. Fica uma visão só e uma carga nivelada.

**Herói:** a gerência, que precisa garantir que nada vença e que a equipe dê conta. **Conflito:** ver o prazo não bastava, a carga estourava. **Terra prometida:** uma visão só, uma carga nivelada.

## Abertura (por cena, sem número)
"Se alguém perguntasse 'o que vence esta semana, e a equipe dá conta?', a resposta começava abrindo arquivos que não conversam entre si. Hoje vou mostrar como isso mudou. Não há nada a decidir: é uma reunião de ciência."
(Fonte da cena: CLAUDE.md e prints 01/02; "sem tempo gasto" porque não há medição.)

## Arco e fala-ponte (1–2 frases por slide)
| # | Batida | Fala-ponte | Âncora |
|---|---|---|---|
| 1 | Abertura | "É uma reunião de ciência, sem pedido. Vou mostrar o antes, o problema e como ficou." | 60 balanças · 326 pesos · 95 atividades |
| 2 | COMO ERA | "Prazo em planilha, base própria e vínculo entre peso e balança feito à mão. Ninguém via o esforço da semana." | 3 fontes soltas |
| 3 | PROBLEMAS (tensão) | "Este é o BI antigo: ele mostrava o prazo, mas também mostrava o estouro. Nove semanas acima da capacidade, com pico de 77 HH. Pausa." Ressalva (uma vez): "A régua daquele BI era 40 HH; a do modelo novo é 35." | 9 semanas acima · pico 77 HH |
| 4 | SOLUÇÕES | "Montamos uma Central única: 60 balanças, 326 pesos (313 vinculados e 13 independentes, compartilhados por várias balanças) e 95 atividades vindas do eAM." | 95 atividades |
| 5 | COMO FICOU (virada) | "Em 52 semanas, a carga ideal cabe: nenhuma semana acima de 35 HH, 1.463 de 1.820 HH de capacidade." Ressalva (uma vez): "Esses números de atividades vêm de uma réplica em Python, ainda a conferir no Desktop." | 0 semanas acima · 1.463 de 1.820 HH |
| 6 | COMO FICOU | "Prazos e carga agora estão numa visão só." Fecho: "Uma visão só, uma carga nivelada." Próximo passo: "Publicar no workspace; a atualização fica com o autor." | 1 visão no lugar de 3 fontes |
| 7 | Consulta | Não falado. Fontes, datas e réguas. | — |

## Momentos memoráveis
1. **Print do antigo BI (slide 3):** 9 semanas acima, pico 77 HH. O print real carrega a tensão; sem dramatizar.
2. **Gráfico Ideal (slide 5):** a linha de 35 HH sem nenhuma barra por cima. O contraste visual com o slide 3 faz o trabalho; não afirmar "de 9 para 0" (réguas e janelas diferentes).
3. **Três fontes viram uma visão (slide 6).**

## Pares "é × poderia ser" (usar no máx. 3)
- Arquivos soltos × uma visão única.
- Vínculo peso-balança à mão × peso e balança na mesma árvore.
- Semanas acima da capacidade × carga dentro de 35 HH em 52 semanas.

## Frase repetível e fecho
**"Uma visão só, uma carga nivelada."** Fecho (20 s): volta à pergunta da abertura; "agora a resposta está numa tela só". Próximo passo simples: publicar no workspace e manter a atualização com o autor. Sem promessa de ganho em horas ou R$ (não há medição).

## Decisões fixas respeitadas
313 vinculados + 13 independentes compartilhados (nada a corrigir); calibrações reais lançadas manualmente por necessidade (rotina, não pendência); nenhuma fonte ou base nos slides do corpo.

## Lacunas (perguntas ao usuário)
1. O deck circula depois? Se sim, anonimizar o print do antigo BI e passar pela Comunicação.
2. Slide 6: print de render (16) ou captura real do Desktop?
3. O print do antigo BI tem data de captura? Útil para o slide 7.

## Fatos usados
| Fato | Valor | Arquivo | Status |
|---|---|---|---|
| Balanças / pesos | 60 / 326 (313 + 13) | CLAUDE.md; decisão do usuário 25/11 | pendente no Desktop |
| Atividades | 95 | `prototipos/simulacao-dual/referencia-numeros.md` | réplica Python |
| Ideal 52 sem. | 1.463 HH de 1.820, 0 semanas acima, pico 35 | idem e `dados-semanais.json` | réplica Python |
| BI antigo | 9 semanas acima de 40 HH, pico 77 HH | print do antigo BI (esqueleto v3) | real; régua 40, não comparável a 35 |
| Fontes soltas | 3 | CLAUDE.md, prints 01/02 | validado |
| Ganho em horas/R$ | nenhum afirmado | — | não medido |

## Mudanças sugeridas ao esqueleto
Nenhuma de ordem. Slide 3: manter o título sem comparar 77 com 35. Slide 5: título só "cabe".
