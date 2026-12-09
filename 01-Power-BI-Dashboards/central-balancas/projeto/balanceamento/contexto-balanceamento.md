# Contexto do cenário de balanceamento

## Visão geral

Este documento consolida o contexto do cenário de balanceamento da manutenção de balanças e pesos dentro do projeto Central de Balanças. O objetivo principal é organizar a programação de calibrações e serviços para que a demanda de horas-homem (HH) fique compatível com a capacidade operacional, sem comprometer a continuidade dos ativos nem a previsibilidade do calendário.

## Atualização — 12/11/2026: proposta para semanas de 35 HH

Após identificar uma falha no C3 (as balanças vinculadas eram posicionadas usando a periodicidade da rota, em vez da periodicidade própria), foi construído um modelo MILP e uma verificação independente. O modelo inclui **95 atividades: 60 balanças e 35 rotas de pesos**.

A solução auditada alcança **37 de 52 semanas em exatamente 35 HH**, sem semana acima de 35 HH e sem dia acima de 7 HH; o solver provou que 37 é o máximo dentro do modelo para o primeiro horizonte anual. Na projeção de 154 semanas, essa mesma agenda resulta em 102 semanas cheias e nenhuma acima do limite, mas a projeção longa não foi otimizada nem teve ótimo provado. A auditoria independente do CSV não encontrou erros, incluindo parada, paridade ISO, relatório no próximo dia útil e cobertura do certificado.

O volume no primeiro horizonte é de **1.669,5 HH**, enquanto preencher as 52 semanas exigiria 1.820 HH; faltam 150,5 HH para atingir 35 em todas. Portanto, 52/52 é impossível com a demanda atual; as 37 semanas são o máximo viável demonstrado pelo MILP sob as demais restrições.

O primeiro estágio do solver terminou com status ótimo e provou 37 semanas cheias no horizonte de 52 semanas. O segundo estágio, que tentava maximizar semanas cheias na projeção longa, atingiu o limite de tempo sem encontrar solução; o CSV mantém a agenda ótima do primeiro estágio. A etapa seguinte, que reduziria os deslocamentos em relação às datas atuais, não foi executada; não se afirma que a proposta minimize mudanças. O cenário depende de uma lista fixa de feriados ainda não confirmada como calendário oficial. Não é plano aprovado nem ordem de serviço.

Como referência, C3 sob as regras uniformes do novo verificador tem 4 semanas de 35 HH, 8 semanas acima de 35, pico semanal de 63 HH e 21 dias acima de 7 HH. Onze atividades têm âncora fora do primeiro período próprio, em razão do erro na lógica anterior. A proposta v5 não atende em todos os casos à regra estrita do relatório no próximo dia útil; comparações históricas devem explicitar essas diferenças.

Os arquivos atualizados do kit estão em [kit-brainstorm-2026-11-11](./kit-brainstorm-2026-11-11/): [00-leia-me.md](./kit-brainstorm-2026-11-11/00-leia-me.md), [01-briefing-para-ia.md](./kit-brainstorm-2026-11-11/01-briefing-para-ia.md), o Excel e o CSV da proposta.

> **Leitura histórica:** o restante deste documento registra premissas e recomendações dos cenários anteriores à auditoria. As recomendações antigas de v5/C3 não são a conclusão vigente para a meta de 35 HH e devem ser lidas com as ressalvas desta atualização e do kit.

O problema central não é apenas "agendar tarefas"; é equilibrar três variáveis ao mesmo tempo:

- demanda técnica real (HH por atividade e pela periodicidade de cada ativo);
- capacidade disponível do time (técnicos, dias úteis, horas por dia e feriados/pausas);
- regras de negócio do processo de manutenção e das calibrações.

Em termos práticos, o trabalho combina dados da planilha de controle, da base de ativos e do calendário de serviços para construir um plano de execução que seja sustentável e realista.

---

## Contexto do projeto

O projeto Central de Balanças integra:

- uma base de ativos (balanças e pesos);
- a regra do período de calibração e da cadência de manutenção;
- a relação entre ativos, áreas e diretorias;
- a simulação da demanda futura por semana;
- a comparação entre a situação atual e as alternativas de balanceamento.

O cenário de balanceamento foi tratado como um problema de planejamento operacional, não apenas de visualização. A lógica foi desenhada para responder perguntas como:

- quantas HH a manutenção exige por semana?
- a demanda cabe na capacidade atual?
- quais atividades estão atrasadas ou próximas do limite?
- o calendário atual já está bem distribuído ou precisa ser reorganizado?
- qual cenário preserva mais o histórico e qual prioriza a capacidade futura?

---

## Premissas e regras do cenário

As premissas usadas no balanceamento são as seguintes:

- 1 técnico por turno de execução;
- capacidade de 35 HH por semana;
- 7 HH por dia;
- execução em dias úteis da semana (seg–sex);
- início da simulação em 07/12/2026;
- dia de parada obrigatório;
- validade dos pesos de 730 dias;
- cadência definida a partir da data de próxima calibração / próximo serviço;
- atividades atrasadas contam em função da data base e da ordem de execução.

Além disso, o cenário de negócio incorpora regras específicas importantes:

1. A demanda é anual e periódica, mas a execução real pode recalcular a partir do serviço executado.
2. A projeção rígida (`data + k × período`) é útil para comparar cenários, mas não substitui a realidade do eAM.
3. A base de dados e a planilha de controle costumam ter diferenças de histórico, ativos fora do BI, ativos desativados e pesos sem vínculo.
4. O balanceamento precisa distinguir:
   - atividades que podem seguir no calendário atual;
   - atividades que devem ser reprogramadas;
   - atividades que devem sair do BI por regra de manutenibilidade;
   - pendências no mapeamento de área/diretoria.

---

## Estrutura do problema

O cenário reúne três camadas diferentes:

### 1) Dados do ativo

Incluem:

- balanças;
- pesos;
- vínculo entre peso e balança;
- área e diretoria;
- data de última calibração;
- próxima calibração;
- flag de manutenível / ativo.

### 2) Dados de execução

Incluem:

- atividade por rota;
- ordem da atividade;
- duração em HH;
- data prevista / próxima execução;
- conceito de atividade atrasada;
- periodicidade de serviço.

### 3) Capacidade operacional

Inclui:

- número de técnicos;
- capacidade por semana;
- perdas por feriado ou parada;
- distribuição da carga por diretoria e área;
- limites de pico semanal.

Tudo isso precisa ser reconciliado em um único plano, mantendo consistência entre a simulação e a realidade operacional.

---

## O que foi simulado

Os cenários comparados avaliaram o impacto da programação em múltiplos critérios:

- HH total por ciclo;
- número de semanas acima da capacidade;
- pico semanal de demanda;
- atraso acumulado;
- quantidade de pares rota→balança com intervalo grande;
- duração do 1º ciclo;
- preservação das datas atuais;
- uso da estratégia do eAM em relação à projeção rígida.

Os principais indicadores observados foram:

- HH por semana;
- semanas acima de 35 HH;
- pico máximo semanal;
- número de atividades atrasadas;
- percentual de manutenção que passa da próxima data programada;
- capacidade total no horizonte de 52 semanas.

---

## Cenários avaliados

Os cenários foram comparados em uma planilha de simulação/benchmark e a tabela a seguir resumo a base do entendimento:

| Métrica | v5 | v5b | A0 | C | C2 | C3 |
|---|---|---|---|---|---|---|
| Base | Datas existentes | Idem (alternativa) | Idem (sem preferências) | Do zero, rápido | Do zero, espalhado | Do zero, 3 ciclos |
| Atividades | 95 | 95 | 95 | 95 | 95 | 95 |
| HH (1º ciclo) | 644 | 644 | 644 | 644 | 644 | 644 |
| Span do 1º ciclo | 39 sem | 39 sem | 39 sem | 19 sem | 47 sem | 29 sem |
| Última data (1º ciclo) | 08/09/2027 | 08/09/2027 | 08/09/2027 | 22/04/2027 | 01/11/2027 | 29/06/2027 |
| Sem. > 35 HH (52 sem) | 18 | 13 | 11 | 19 | 11 | 10 |
| Pico (52 sem) | 42 | 42 | 42 | 59,5 | 52,5 | 63 |
| Média semanal (52 sem) | 32,6 | 32,6 | 32,6 | 33,5 | 30,4 | 30,0 |
| Dia de parada | 33/33 ✓ | 33/33 ✓ | 33/33 ✓ | 33/33 ✓ | 33/33 ✓ | 33/33 ✓ |
| Pares rota→balança ≥ 10 dias | 10/23 | 9/23 | 6/23 | 23/23 | 23/23 | 23/23 |
| Passa da Próx. Serviço | 48 | 48 | 48 | 74 | 80 | 0 |
| Atrasadas (Próx. Serv. < 07/12) | 47 | 47 | 47 | 47 | 47 | 0 |

### Cenário v5 — recomendado

Esse cenário parte das datas existentes e ajusta a programação para respeitar restrições de capacidade e operacionalidade. Ele preserva o calendário atual e minimiza ruptura.

Pontos fortes:

- mantém a distribuição natural da demanda;
- menor disrupção operacional;
- melhor aderência ao histórico da manutenção;
- menor impacto em áreas já com rotina estabelecida.

Pontos fracos:

- depende de ajustes e exceções autorizadas;
- tem alguns pares rota→balança com intervalo distante;
- em projeção rígida, ainda pode haver semanas acima da capacidade.

Conclusão: é o cenário mais seguro quando a prioridade é preservar o calendário atual e reduzir a resistência à mudança.

### Cenário v5b

É uma variação do v5, com outra lógica de priorização. Ele produz uma distribuição parecida, mas com performance ligeiramente diferente em algumas semanas.

### Cenário A0

É o v5 sem preferências, ou seja, otimização mais pura e menos contextualizada. Ele produz melhor resultado de projeção do que o v5 em alguns indicadores, mas sacrifica o alinhamento com o calendário já existente.

### Cenário C

Ignora as datas existentes e agenda tudo do zero, o mais cedo possível. É o cenário de velocidade máxima.

Pontos fortes:

- otimizou o primeiro ciclo em pouco tempo;
- útil para entender a capacidade máxima de execução.

Pontos fracos:

- ignora o histórico e os ciclos existentes;
- piora muito os picos de demanda;
- gera sobreposição de semanas e carga insustentável no longo prazo.

### Cenário C2

Distribui o ciclo a partir do zero, mas mais espaçado no período. É uma espécie de linha do meio: mais equilibrado que C, mas ainda menos fiel ao calendário real.

### Cenário C3

É o cenário mais otimizado em termos de capacidade no ciclo longo, especialmente se o objetivo for evitar picos e respeitar o envelope de trabalho.

Pontos fortes:

- melhor equilíbrio geral;
- reduz a sobreposição de demanda;
- mostra boa aderência ao limite operacional quando o otimizador atua sobre vários ciclos.

Pontos fracos:

- o primeiro ciclo demora mais;
- ainda há diferença entre a projeção rígida e a execução real do eAM;
- exige mais planejamento e aceitação de atraso no início do horizonte.

---

## O que define o melhor cenário

A escolha não é apenas técnica: ela depende da estratégia de negócio.

### Se a prioridade for estabilidade operacional

- cenário recomendado: v5
- motivo: preserva a distribuição natural da base existente e reduz o impacto na rotina

### Se a prioridade for começar do zero

- cenário recomendado: C3
- motivo: melhor equilíbrio de longo prazo e menos risco de sobrecarga semanal

### Se a prioridade for velocidade máxima

- cenário recomendado: C
- motivo: as atividades são executadas mais cedo, mas com pior sintonia de capacidade a longo prazo

### Se a prioridade for equilíbrio de curto prazo e preservação de histórico

- cenário recomendado: v5 ou v5b
- motivo: menor disrupção e menor necessidade de reestruturação profunda

---

## Observações sobre a projeção rígida e a realidade

Uma observação crítica do cenário é a diferença entre projeção rígida e execução real no eAM.

- A projeção rígida usa a regra `data + k × período`.
- O eAM, em operação real, recalcula a partir da execução do serviço.
- Isso faz com que alguns picos de demanda na simulação apareçam mais agudos do que na operação real, porque o eAM recalcula a partir do serviço executado e suaviza a curva ao longo do tempo.
- Em outras palavras, a projeção serve para comparar cenários, mas não substitui a execução real do sistema e das rotinas de campo.

---

## Recomendação final

| Objetivo | Cenário recomendado |
|---|---|
| Menor impacto operacional | v5 |
| Preservar calendário atual | v5 |
| Iniciar do zero com maior equilíbrio | C3 |
| Fazer tudo rapidamente | C |
| Melhor comparação inicial | A0 |

A recomendação principal do projeto é que, para o contexto real da operação, o cenário v5 é o mais robusto, porque usa a base existente e reduz a disrupção do processo. Se o objetivo for uma reorganização mais agressiva, o C3 é uma alternativa bastante interessante, desde que a equipe aceite que o primeiro ciclo tende a ser mais longo.

---

## Conclusão

O cenário de balanceamento não é um exercício teórico isolado; ele é um instrumento de decisão para a manutenção planejada de ativos críticos. A pergunta central é: como distribuir a demanda para que a operação continue segura, previsível e sustentável?

A resposta não é única. Ela muda conforme a estratégia de negócio:

- preservar o calendário atual;
- remover disrupções;
- começar do zero;
- reduzir picos de necessidade de HH;
- aumentar o nível de serviço sem quebrar a capacidade.

No projeto, o entendimento consolidado é que a melhor decisão operacional, na maioria dos casos, continua sendo o cenário v5, com o C3 como alternativa estratégica quando o objetivo é equilíbrio de longo prazo e readequação mais intensa do calendário.

---

## Referências internas do projeto

- [CLAUDE.md](../CLAUDE.md)
- [00-constitution.md](../00-constitution.md)
- [01-guia-mestre.md](../01-guia-mestre.md)
- [comparativo_cenarios.md](./comparativo_cenarios.md)
