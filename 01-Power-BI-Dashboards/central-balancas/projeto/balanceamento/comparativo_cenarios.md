# Comparativo de Cenários de Balanceamento

**Data:** 11/11/2026 · **Premissas comuns:** 1 técnico, 35 HH/semana, 7 HH/dia, seg–sex, início ≥ 07/12/2026, dia de parada obrigatório, certificado dos pesos 730 dias.

## Tabela resumo

| Métrica | v5 | v5b | A0 | C | C2 | C3 |
|---|---|---|---|---|---|---|
| **Base** | Datas existentes | Idem (alternativa) | Idem (sem preferências) | Do zero, rápido | Do zero, espalhado | Do zero, 3 ciclos |
| Atividades | 95 | 95 | 95 | 95 | 95 | 95 |
| HH (1º ciclo) | 644 | 644 | 644 | 644 | 644 | 644 |
| Span do 1º ciclo | 39 sem | 39 sem | 39 sem | 19 sem | 47 sem | 29 sem |
| Primeira data | 07/12/2026 | 07/12/2026 | 07/12/2026 | 07/12/2026 | 07/12/2026 | 07/12/2026 |
| Última data (1º ciclo) | 08/09/2027 | 08/09/2027 | 08/09/2027 | 22/04/2027 | 01/11/2027 | 29/06/2027 |
| **Sem. > 35 HH (52 sem)** ¹ | 18 | 13 | 11 | 19 | 11 | 10 |
| **Pico (52 sem)** | 42 | 42 | 42 | 59,5 | 52,5 | 63 |
| Média semanal (52 sem) | 32,6 | 32,6 | 32,6 | 33,5 | 30,4 | 30,0 |
| Sem. > 35 HH (3 ciclos) | 52 | 37 | 30 | 66 | 41 | 42 |
| Pico (3 ciclos) | 42 | 42 | 42 | 63 | 56 | 63 |
| Dia de parada | 33/33 ✓ | 33/33 ✓ | 33/33 ✓ | 33/33 ✓ | 33/33 ✓ | 33/33 ✓ |
| Pares rota→balança ≥ 10 dias | 10/23 | 9/23 | 6/23 | 23/23 | 23/23 | 23/23 |
| Passa da Próx. Serviço ² | 48 | 48 | 48 | 74 | 80 | 0 ³ |
| Atrasadas (Próx. Serv. < 07/12) | 47 | 47 | 47 | 47 | 47 | 0 ³ |

¹ Projeção rígida (d₀ + k × Período). Na prática o eAM recalcula a partir de cada serviço executado, o que suaviza os picos. O verificador do v5 (que usa as datas do modelo, não projeção rígida) registrou 0 semanas acima.

² "Passa da Próx. Serviço" = a data proposta é posterior à Próx. Serviço original da atividade. Nos cenários C/C2/C3, isso é esperado porque as datas existentes são ignoradas.

³ O C3 não tem as colunas de Próx. Serviço e Último serviço originais, por isso aparece 0 — não significa que não haja atividades atrasadas na realidade.

---

## Descrição de cada cenário

### v5 — Recomendado (datas existentes)

**O que faz:** parte das datas originais de Próx. Serviço e ajusta para respeitar as restrições. Cada atividade fica o mais perto possível de onde já estaria.

**Pontos fortes:**
- Distribuição natural ao longo do ano (as datas já estão espalhadas)
- 0 semanas acima de 35 HH pelo verificador completo (com modelo)
- 6 exceções autorizadas (rotas 134-009 a -013 e Z05-BL-003, 91 dias no total)
- Atrasadas zeram em 2027-S15 (26/04)
- Menor disrupção: a maioria das atividades fica perto da data original

**Pontos fracos:**
- 10 de 23 pares rota→balança com ≥ 10 dias (limitação da capacidade nos dias de parada)
- Depende das 6 exceções autorizadas
- Na projeção rígida, os ciclos futuros acumulam (18 semanas acima), mas o eAM recalcula

**Quando usar:** quando se quer preservar o calendário existente e minimizar mudanças.

### v5b — Alternativa ao v5

**O que faz:** variação do v5 com prioridades de alocação diferentes. Mesma base, resultados parecidos.

**Pontos fortes:** 13 semanas acima (vs 18 do v5) na projeção rígida.

**Pontos fracos:** 9/23 pares com ≥ 10 dias (pior que v5).

**Quando usar:** se o v5 não atender em alguma semana específica.

### A0 — v5 sem preferências

**O que faz:** mesma base do v5 mas sem as preferências de espalhamento. Otimização pura de custo.

**Pontos fortes:** 11 semanas acima na projeção (melhor que v5/v5b).

**Pontos fracos:** só 6/23 pares com ≥ 10 dias.

**Quando usar:** estudo comparativo (não recomendado para uso).

### C — Do zero, compactado

**O que faz:** ignora todas as datas existentes. Agenda as 95 atividades o mais cedo possível a partir de 07/12.

**Pontos fortes:**
- 1º ciclo em apenas 20 semanas (todas feitas até 22/04/2027)
- 23/23 pares com ≥ 10 dias

**Pontos fracos:**
- 19 semanas acima (52 sem), pico de 59,5 — os ciclos se sobrepõem
- 66 semanas acima em 3 ciclos — pior cenário para sustentabilidade
- Ignora todo o histórico

**Quando usar:** se o objetivo for fazer tudo o mais rápido possível, sem preocupação com o longo prazo.

### C2 — Do zero, espalhado pelo período

**O que faz:** distribui o 1º ciclo proporcionalmente ao período de cada atividade (336 dias → ao longo de 48 semanas).

**Pontos fortes:**
- 11 semanas acima (52 sem) — melhor que C e que v5 na projeção rígida
- 23/23 pares com ≥ 10 dias

**Pontos fracos:**
- 1º ciclo leva 47 semanas — algumas atividades só em nov/2027
- Ainda tem 41 semanas acima em 3 ciclos (não considerou as repetições ao posicionar)
- Pico de 52,5

**Quando usar:** se quiser começar do zero com distribuição razoável e puder esperar quase 1 ano para o 1º ciclo completo.

### C3 — Do zero, otimizado para 3 ciclos

**O que faz:** ao posicionar cada atividade, simula todas as repetições por 3 ciclos e garante que caibam na capacidade.

**Pontos fortes:**
- O otimizador reportou 0 semanas acima (com tratamento de feriados e ajustes)
- 23/23 pares com ≥ 10 dias
- Pico de 28 HH pelo otimizador (folga de 7)

**Pontos fracos:**
- A projeção rígida ainda mostra 10 semanas acima (o otimizador fez ajustes que a cadência `d₀+k×P` não replica)
- 1º ciclo em 29 semanas — atividades de 336 dias só em jun/2027
- Na prática o eAM recalcula e pode divergir do otimizador

**Quando usar:** se a prioridade absoluta for não estourar a capacidade em nenhuma semana, e se aceitar que o 1º ciclo demore ~7 meses.

---

## Observações importantes

1. **v5 usa datas existentes** — os outros cenários (C, C2, C3) ignoram o histórico e começam do zero. A vantagem natural do v5 é que as datas já estão espalhadas pelo ano.

2. **Projeção rígida vs. realidade:** a projeção usa `data + k × período`, mas na prática o eAM recalcula a próxima WO a partir da data do serviço executado. Semanas de pico na projeção tendem a se suavizar.

3. **"Último Serviço sugerido"** = Data proposta − Período. É o valor para informar no eAM como data do último serviço, fazendo o sistema gerar a 1ª WO na data proposta.

4. **14 HH = 2 operações:** operação de campo no dia de parada (7 HH) + relatório no próximo dia útil, até a 1ª segunda seguinte (7 HH).

5. **Certificado dos pesos:** validade de 730 dias. Todos os cenários respeitam (rota antes da balança).

6. **Feriados, férias e paradas:** tratados fora do plano, com justificativa de impacto nos indicadores (decisão do usuário).

7. **Nenhum cenário consegue 0 semanas acima na projeção rígida de 3 ciclos.** Isso acontece porque o HH anual total (~1.600–1.700) é próximo da capacidade anual (1.820 = 52 × 35), e os dias de parada fixos (terça, quinta) concentram a demanda. Na prática, o eAM redistribui ao recalcular, e o técnico ajusta semanas pesadas.

---

## Recomendação

| Objetivo | Cenário |
|---|---|
| Menor disrupção, preservar calendário | **v5** |
| Começar do zero, rápido | **C** (aceitar picos futuros) |
| Começar do zero, equilibrado | **C2** ou **C3** |
| Nenhuma semana acima (otimizador) | **C3** (mas projeção rígida ainda mostra picos) |
| Melhor para o eAM a longo prazo | **v5** (distribuição natural) ou **C3** (distribuição calculada) |

**Se o objetivo principal é cadastrar no eAM e ter um plano sustentável:** o **v5** é o mais seguro porque aproveita a distribuição existente. Se precisa ignorar o histórico (cadastro novo no eAM sem importar datas), o **C3** é a melhor alternativa, aceitando que o 1º ciclo demora 7 meses.
