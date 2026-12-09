# Briefing — Calibração de balanças e pesos, para gerências de outros departamentos

**Data:** 30/11/2026. **Status:** rascunho; Gate 1 e Gate 2 pendentes. Peça nova; `../historia/` e `../deck/` não foram alterados.
**Pendente do squad:** narrativa, slides, notas do orador e revisão (nenhum especialista foi acionado nesta etapa).

## 1. Padrões adotados (reverter à vontade)

| Item | Padrão |
|---|---|
| Audiência | Gerências de outros departamentos, donas dos equipamentos. Não conhecem Power BI nem eAM por dentro |
| Duração | 5 slides com a capa, cerca de 5 min de fala; sobram 2 a 5 min de perguntas |
| Pedido | Sem decisão. Pedido de colaboração: avisar ajustes com 3 semanas de antecedência e conferir as WOs contra o calendário de paradas |
| Mensagem central | "A partir de 14/12/2026 a calibração deixa de ser sob demanda: está programada no eAM, em semanas niveladas, e precisamos das paradas de vocês." |
| Posicionamento | Quem entregou e pede a parceria das áreas |
| Confidencialidade | Sai do departamento: sem TAGs, sem nomes de ativos, sem links. Se o arquivo circular fora da empresa, revisar antes |
| Sem jargão | Fora: versões do plano, verificadores, rotas, Power Query, nomes de arquivo. Explicar "HH" (hora de trabalho de uma pessoa) e "WO" (ordem de serviço no eAM) |

## 2. A carga histórica: o que dá para afirmar

Janela de 52 semanas, 01/12/2025 a 29/11/2026. Script e tabelas em `dados/`.

| Indicador (sem o atendimento semanal dos dois lados) | Antes (estimativa) | Plano (14/12/26 a 12/12/27) |
|---|---:|---:|
| HH no período | 554 (parcial) | 1.188,5 |
| Pico semanal | 70 HH | 28 HH |
| Semanas acima de 35 HH | 4 (45,5; 49; 56; 70) | 0 |
| HH concentradas nas 8 maiores semanas | 61% | 17% |
| Semanas sem registro | 26 (não afirmar como ociosas) | 0 |

Por mês (HH identificadas): dez/25 0; jan/26 14; fev 38,5; mar 84; abr 122,5; mai 14; jun 84; jul 10,5; ago 7; set 21; out 137,5; nov 21.

**Frase segura:** "Pelas datas registradas, o trabalho veio em ondas: houve semana com o dobro das 35 horas. No plano, nenhuma semana passa do limite."

### Como foi calculado
- Cada data de "última calibração" de balança ou peso, em cinco leituras de cópias da planilha de controle (levantamento antigo, 22/10, cópia do balanceamento e atual).
- Balança: 1 visita por data. Pesos: agrupados pelo conjunto a que pertencem, uma visita por conjunto. Datas do mesmo item a até 30 dias contam como uma só (vale a cópia mais nova).
- HH: o padrão **atual** de cada atividade, não o tempo gasto na época.
- Resultado: 102 visitas (78 de balanças, 421 HH; 24 de pesos, 133 HH), cobrindo 59 de 59 balanças e 23 de 35 conjuntos de pesos.
- Só com a planilha atual, sem as cópias antigas: 427 HH, pico 70, 3 semanas acima de 35. O pico não depende das cópias.

### Limites (dizer em uma linha no slide)
1. **Não é registro de atendimentos.** É a data guardada no controle (pode ser a do certificado, não a do serviço).
2. **Subestima o total:** a planilha sobrescreve a data. Pelo ciclo cadastrado hoje seriam cerca de 1.186 HH por ano; só aparecem 554 (47%). A comparação não é exato "mesmo ciclo": o ciclo antigo dos pesos na planilha é de 730 dias.
3. Por isso **não comparar totais** (554 × 1.188,5) nem dizer que o trabalho aumentou, nem contar semanas vazias como ociosidade. O começo da janela é o trecho mais apagado.
4. Datas podem ter sido corrigidas entre cópias. Há datas em sábado (31,5 HH no total).
5. Foram descartadas 7 linhas de balança sem atividade correspondente e 6 de peso sem conjunto identificado (contagem por cópia, não por ativo).
6. Uma semana de 70 HH quer dizer 70 HH de itens **datados** naquela semana; pode ter havido mais de uma pessoa ou lançamento em lote.
7. O limite de 35 HH é a régua do plano novo; não há registro de que valesse antes.

**Não usar como histórico:** o "9 semanas acima, pico 77" de `../prints/comparativo/` é projeção para a frente com a planilha antiga, não o que aconteceu.

## 3. Fontes melhores: procurei e não há aqui
- `basesorbit/WOs_contratada_c_cs_calib.xlsx` (81 mil linhas) só traz WOs com data programada a partir de 01/11/2026; concluídas antes disso são sobras (menos de 30 por mês até agosto). As calibrações que aparecem são de equipes internas, quase todas de novembro. Não serve como 12 meses.
- Relatório Quasar: as datas de último serviço das atividades de calibração foram ajustadas para o plano novo; não são histórico.

**Pedir a você (em ordem de valor):**
1. Relatório do eAM "Work Order Details" com **Completion Date de 01/12/2025 a 30/11/2026** (não pela data programada), com horas reais, das calibrações de balanças e pesos.
2. Se o atendimento sob demanda não gerava WO: relatórios de visita ou certificados do prestador, ou a medição/fatura mensal de horas.
3. O registro de solicitações de calibração (quem pediu, quando, quando foi atendido): mostraria a urgência, que hoje não tem número.

Com o item 1 ou 2, o script é adaptado e o gráfico "Como era" passa de estimativa a registro.

## 4. Estado real
| Tema | Como dizer | Fonte |
|---|---|---|
| Plano | Começa em 14/12/2026; carregado no eAM, não executado | decisão de 25/11 |
| Limite | Até 35 HH por semana, incluindo 7 HH do atendimento semanal | manual do plano final |
| WOs por departamento | A partir de 21/12/2026, já associadas a cada departamento. Mudanças de departamento são rotina | informado por você em 30/11; não conferido em arquivo |
| Pesos | 326 pesos ativos com TAG em 29/10 | `CLAUDE.md`; reconferir antes de apresentar |
| Antecedência e dia de parada | 3 semanas; agendamento pelo dia de parada de cada equipamento | `../encarte/email.md` |
| Central de Balanças (painel) | Publicação não registrada como feita: não prometer link | `CLAUDE.md` etapa 7 |
| Ganhos | Não medidos | nenhum arquivo |

## 5. Perguntas (com o padrão que adoto)
1. Consegue o relatório da seção 3? Se não: mantém a estimativa, rotulada.
2. "Contatos pelo setor": quais nomes ou canal, por departamento? Se não: Sérgio Vieira e Rafaela Campos, como no encarte, só para casos particulares.
3. E as WOs de 14 a 20/12? Se não: falar só da associação a partir de 21/12.
4. O painel estará publicado para as áreas na data? Se não: acompanhar pelas WOs no eAM e o painel aparece como "em publicação".
5. 59 balanças no plano e 60 no painel (29/10): o slide não cita o total de balanças.
6. Confirma que o slide pode dizer "sob demanda" para todo o período da janela?
