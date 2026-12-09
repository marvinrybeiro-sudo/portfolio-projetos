# Contexto Técnico e Arquitetural — Sistema de Balanceamento de Rotas de Calibração (52 Semanas)

## 1. Visão Geral do Problema e Domínio de Negócio
O projeto resolve o problema de **nivelamento de carga (*level-loading*) e escalonamento cíclico multi-periodicidade** da equipe de calibração industrial (`Recurso: CS-CALIB`) em um horizonte de **52 semanas (364 a 366 dias)**.

* **Início do Horizonte (Go-Live):** Segunda-feira, **14/12/2026** (Semana ISO 51) até **12/12/2027** (Semana 52).
* **Capacidade Operacional:** 1 técnico trabalhando **7,0 HH/dia** de segunda a sexta-feira, totalizando um **teto rígido de 35,0 HH/semana** (sábados e domingos = `0,0 HH`).
* **Escopo Ativo Consolidado (`v6` — Base `v3 NOVAFOLHA DE DADOS ATV.xlsx`):** **95 atividades** somando **1.552,5 HH/ano**:
  * **35 rotas de calibração de pesos padrão** (`tipo = peso`, periodicidades de `168` ou `336` dias).
  * **59 rotas de calibração de balanças** (`tipo = balança`, periodicidades de `84`, `168` ou `336` dias).
  * **1 atividade semanal obrigatória** (`ROTA-CALIB-SEM-001`, periodicidade fixa de `7 dias`, `7,0 HH/semana` às quartas-feiras, totalizando `364,0 HH/ano` já absorvidos dentro do teto de `35,0 HH/semana`).
* **Integração com ERP / CMMS (Oracle eAM / SAP PM):** Como sistemas de manutenção calculam automaticamente `Próx. Serviço = Data Último Serviço + Periodicidade`, o modelo **não altera a lógica nativa do ERP**; em vez disso, calcula de forma reversa a **`Data Último Serviço` ajustada** ($t_{0,i} = t_{i,1} - P_i$) que força o ERP a disparar a 1ª ordem de serviço exatamente na data balanceada $t_{i,1}$.

---

## 2. Base Científica e Fundamentos Matemáticos

O problema enquadra-se na literatura de **Pesquisa Operacional** e **Engenharia de Confiabilidade** como uma variante do:
1. ***Cyclic Preventive Maintenance Scheduling Problem with Precedence Constraints* (CPMSP-PC):** Problema combinatório **NP-Difícil** (*NP-Hard*) de escalonamento periódico onde cada tarefa $i$ possui período fixo $P_i$ e sua variável de decisão é o deslocamento de fase (*phase-shift / offset*) $\phi_i \in \{0, 1, \dots, P_i - 1\}$.
2. ***Resource-Constrained Project Scheduling Problem* (RCPSP) com Nivelamento de Carga (*Level-Loading / Heijunka*):** Minimização da variância da demanda semanal ($\sigma^2$) e eliminação de picos acima da capacidade nominal ($35,0	ext{ HH/semana}$).
3. **Alinhamento Harmônico por Mínimo Múltiplo Comum (MMC):**
   * As periodicidades cadastradas pertencem ao conjunto $P_i \in \{7, 84, 168, 336\}$ dias (equivalentes a $1, 12, 24$ e $48$ semanas).
   * Como $	ext{MMC}(7, 84, 168, 336) = 336	ext{ dias} = 48	ext{ semanas}$, o padrão de colisões entre rotas se repete ciclicamente a cada 48 semanas, permitindo prever deterministicamente todo o horizonte de 52 semanas.
4. **Invariância de Paridade ISO 8601:**
   * Todas as periodicidades de balanças e pesos ($84$, $168$ e $336$ dias) são **múltiplos exatos de $14	ext{ dias}$ ($2	ext{ semanas ISO}$)**.
   * Portanto, se a primeira ocorrência $t_{i,1}$ for alocada em uma semana ISO **PAR** ($	ext{ISOWEEKNUM}(t_{i,1}) \equiv 0 \pmod 2$) ou **ÍMPAR** ($\equiv 1 \pmod 2$), **todas as repetições futuras** $t_{i,k} = t_{i,1} + k \cdot P_i$ preservarão matematicamente a mesma paridade ISO e o mesmo dia da semana.

---

## 3. Modelagem Matemática (Variáveis, Restrições e Função Objetivo)

### 3.1 Conjuntos e Parâmetros
* $I = I_{	ext{pesos}} \cup I_{	ext{balanças}} \cup \{i_{	ext{semanal}}\}$: conjunto das 95 atividades ($|I| = 95$).
* $P_i \in \{7, 84, 168, 336\}$: periodicidade em dias do ativo $i$.
* $h_i \in \{1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 7.0\}$: carga em Homem-Hora ($	ext{HH}$) da atividade $i$.
* $D = \{0, 1, \dots, 365\}$: dias do horizonte a partir de $T_{	ext{início}} = 	ext{14/12/2026}$.
* $W = \{1, 2, \dots, 52\}$: semanas do horizonte, onde cada semana $w$ agrupa 7 dias consecutivos (segunda a domingo).

### 3.2 Variáveis de Decisão
* $t_{i,1} \in [T_{	ext{início}},\; T_{	ext{início}} + P_i - 1]$: data da primeira execução planejada do ativo $i$ dentro do horizonte.
* $t_{0,i} = t_{i,1} - P_i$: **Data Último Serviço Sugerida** para carga no ERP.
* Matriz de incidência diária $x_{i,d} \in \{0, 1\}$:
  $$x_{i,d} = egin{cases} 1, & 	ext{se } d \ge t_{i,1} \;\land\; (d - t_{i,1}) mod P_i = 0 \ 0, & 	ext{caso contrário} \end{cases}$$

### 3.3 Restrições Rígidas (*Hard Constraints*)
1. **Teto Semanal de Capacidade ($\le 35,0	ext{ HH}$):**
   $$L_w = \sum_{i \in I} \sum_{d \in S_w} h_i \cdot x_{i,d} \le 35,0 \quad orall w \in \{1, \dots, 52\}$$
2. **Dias Úteis e Dia da Semana Ideal:**
   * $	ext{weekday}(t_{i,1}) \in \{0, 1, 2, 3, 4\}$ (segunda a sexta-feira; finais de semana proibidos).
   * Para ativos com restrição fixa (`Segunda`, `Terça`, `Quarta`, `Quinta`, `Sexta`), $	ext{weekday}(t_{i,1}) = d_{	ext{ideal}, i}$.
3. **Paridade de Semana ISO:**
   * Para balanças com regra de semana ISO (`PAR` ou `ÍMPAR`), $	ext{ISOWEEKNUM}(t_{i,1}) mod 2 = p_{	ext{ISO}, i}$.
4. **Precedência Metrológica (`Rota de Pesos → Balança`):**
   * Toda balança $b$ vinculada a uma rota de pesos $p(b)$ deve ser calibrada **estritamente após** a calibração mais recente de seus pesos padrão e dentro da janela de validade metrológica de **336 dias**:
     $$0 < t_{b,k} - t_{p(b),k'} \le 336	ext{ dias}$$

### 3.4 Função Objetivo (Multi-Critério Ponderada)
Minimizar o custo total $Z$ composto por penalidades hierárquicas:
$$\min Z = W_{	ext{cap}} \sum_{w=1}^{52} \max(0, L_w - 35,0) + W_{	ext{var}} \sum_{w=1}^{52} (L_w - ar{L})^2 + W_{	ext{pico}} \sum_{w=1}^{52} \mathbb{I}(L_w = 35,0) + W_{	ext{vale}} \sum_{w=1}^{52} \max(0, 28,0 - L_w) + W_{	ext{dia}} \sum_{d=0}^{365} \max(0, C_d - 7,0) + W_{	ext{gap}} \sum_{b \in I_{	ext{balanças}}} |t_{b,1} - V_{	ext{orig}, b}|$$

---

## 4. Pipeline de Algoritmos Utilizados
1. **Geração de Domínios Viáveis (*Constraint Filtering*):** Filtra datas candidatas $t_{i,1} \in [T_{	ext{início}}, T_{	ext{início}} + P_i - 1]$ que respeitam dia útil, dia ideal e paridade ISO.
2. **Construção Inicial Hierárquica (*Greedy Phase-Shift*):** Fixa `ROTA-CALIB-SEM-001` (`7,0 HH` às quartas), aloca as 35 rotas de pesos e encaixa as 59 balanças por ordem de criticidade de restrição.
3. **Refinamento Metaheurístico (*Simulated Annealing / Stochastic Coordinate Descent*):** 12.000 iterações de busca em vizinhança validando precedência em tempo $O(1)$ e minimizando variância semanal, picos no teto e choques diários.
4. **Regra Operacional de Ajuste Fino na WO:** Nos 15 dias em que uma balança de quarta-feira coincide com a atividade semanal (`14,0 HH` no dia, semana $\le 35,0	ext{ HH}$), desloca-se apenas a WO semanal para outro dia livre da mesma semana.
