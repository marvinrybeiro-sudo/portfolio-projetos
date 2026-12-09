# Manual Técnico e Operacional — Balanceamento de Calibração v6 (Base v3 NOVAFOLHA DE DADOS ATV)

## 1. Visão Geral e Estrutura do Pacote (`PROJETO_BALANCEAMENTO_CALIBRACAO-v6.zip`)

Este pacote reúne todos os entregáveis atualizados da rodada **v6**, recalculados integralmente a partir da base **`v3 NOVAFOLHA DE DADOS ATV.xlsx`** (94 rotas cadastradas + 1 atividade semanal obrigatória de 7,0 HH = **95 linhas**), cobrindo o horizonte de **52 semanas (366 dias)** entre **14/12/2026 (Segunda-feira)** e **12/12/2027 (Domingo)**.

| Pasta / Arquivo | Público / Momento de Uso | Papel e Conteúdo Detalhado |
| :--- | :--- | :--- |
| `01_Planilhas_Finais/CONTROLE_DINAMICO_CALIBRACAO-v6.xlsx` | **Engenharia / Planejamento (Pré-Carga até o Go-Live em 14/12/2026)** | **Ferramenta Principal Pré-Carga:** Simulador dinâmico onde se lançam calibrações reais ocorridas antes da subida oficial no sistema (colunas azuis `J` e `K`) para obter automaticamente as datas recalculadas (`L` e `M`), o Gantt dinâmico de 366 dias, o painel consolidado de 52 semanas e o **Radar Automático de Pontos de Atenção** (`R` a `W`). Inclui a aba `Carga_Direta_Sistema`. |
| `01_Planilhas_Finais/CARGA_SISTEMA_LAST_SERVICE-v6.xlsx` | **Cadastro / DataLoad eAM / SAP (Carga Oficial no Sistema)** | **Planilha Enxuta de Carga:** Apresenta lado a lado as datas originais da Base v3 (`Último Serv. Base v3` e `Próx. Serv. Base v3`) e as novas datas balanceadas sugeridas para subida no sistema (`Data Último Serv. Sugerida (Last Service)` e `Próx. Serviço Sugerido (1º Ciclo)`), com dia da semana e gap em dias. |
| `01_Planilhas_Finais/PLANILHAGANT_ATUALIZADA-v6.xlsx` | **Programação / Gestão à Vista (Baseline Oficial v6)** | **Gantt Mestre Balanceado (52 Semanas):** Grade diária completa das 94 rotas da Base v3 + atividade semanal fixa de 7,0 HH (`ROTA-CALIB-SEM-001`), gráfico de horizonte semanal (`Grafico_Horizonte`) e tabela de análise de gap das 59 balanças (`Gap_59_Balancas`). |
| `01_Planilhas_Finais/COMPARATIVO_3_MARCOS_BALANCAS-v6.xlsx` | **Auditoria / Governança / Apresentação Gerencial** | **Rastreabilidade Histórica das 59 Balanças:** Comparação cronológica completa entre `1ª Base (TESTEATV)` → `Base v2 (NOVAFOLHA)` → `Base v3 (NOVAFOLHA)` → `1º Ciclo Balanceado (v6)`, com cálculo automático dos deltas em dias e semanas. |
| `02_Bases_Dados/v3 NOVAFOLHA DE DADOS ATV.xlsx` | **Referência / Dados de Entrada** | Base de dados atualizada utilizada no recálculo v6 (94 rotas: 59 balanças e 35 rotas de pesos). |
| `03_Visualizacao_e_Manual/Grafico_Balanceamento_e_Gap_52W_v6.png` | **Relatórios / Apresentação Executiva** | Painel gráfico em alta resolução com o perfil de carga semanal (28,0 a 35,0 HH/sem) e a distribuição dos gaps das 59 balanças. |
| `03_Visualizacao_e_Manual/MANUAL_PROJETO_CALIBRACAO_v6.md` | **Documentação Técnica e Guia de Uso** | Este manual operacional completo. |

---

## 2. O que Mudou na Base `v3` e Resultados Auditados do Balanceamento `v6`

### 2.1 Atualização de Escopo (`v2` → `v3`)
* Exclusão da balança **`SCAL-LC21-Z34-BL-001`** (`3,5 HH`, periodicidade `168 dias`), reduzindo o cadastro de **60 para 59 balanças** e mantendo as **35 rotas de pesos** (**94 rotas** no arquivo `v3 NOVAFOLHA DE DADOS ATV.xlsx`).
* Somada à atividade semanal obrigatória **`ROTA-CALIB-SEM-001`** (`7,0 HH/semana`, quartas-feiras), o plano consolida **95 atividades** e **1.552,5 HH** ao longo das 52 semanas.

### 2.2 Indicadores de Desempenho (`v6` — 100% Auditados)
1. **Início do Horizonte:** Segunda-feira, **14/12/2026**, cobrindo **52 semanas (366 dias)** até **12/12/2027**.
2. **Capacidade Semanal Máxima (`≤ 35,0 HH/semana`):**
   * **0 semanas acima de 35,0 HH** em todo o horizonte de 52 semanas.
   * **Nivelamento de alta estabilidade:** **50 das 52 semanas** operam entre **28,0 HH e 31,5 HH**, com apenas **2 semanas atingindo o teto de 35,0 HH** (`S12` e `S18`).
   * **Média semanal:** **29,86 HH/semana** (**85,3% de ocupação** e **5,14 HH/semana** de saldo livre médio), com desvio-padrão de apenas **1,79 HH**.
3. **Atividade Semanal Obrigatória de 7,0 HH (`ROTA-CALIB-SEM-001`):**
   * Periodicidade fixa de **7 dias** (`Último Serv. = 09/12/2026` → `1º Ciclo = 16/12/2026`), totalizando **364,0 HH** no ano já absorvidos dentro do limite de `35,0 HH/semana`.
   * Nos **15 dias** ao longo do ano em que uma balança com dia ideal de quarta-feira coincide com a atividade semanal (somando `14,0 HH` no dia), a carga da semana inteira permanece `≤ 35,0 HH` — basta deslocar a atividade semanal de `7,0 HH` para outro dia livre da mesma semana diretamente na **WO**, sem alterar o plano mestre.
4. **Dia da Semana Ideal, Dias Úteis e Paridade de Semana ISO:**
   * **0 violações** nas 94 rotas (execução exclusiva em dias úteis Segunda a Sexta, respeito integral a `SEG`, `TER`, `QUA`, `QUI`, `SEX`, semanas ISO `PAR` ou `ÍMPAR` e janelas operacionais).
5. **Precedência Metrológica (`Rota de Pesos → Balanças`):**
   * **0 violações**: todas as **35 rotas de pesos** ocorrem **antes** das respectivas balanças vinculadas e dentro da janela máxima de **336 dias**.
6. **Impacto nas 59 Balanças (`1º Ciclo Balanceado v6` vs. `Próx. Serv. Base v3`):**
   * **42 balanças antecipadas (71,2%):** gap médio de **-99,8 dias** (`-14,3 semanas`).
   * **17 balanças postergadas (28,8%):** gap médio de **+45,6 dias** (`+6,5 semanas`), máximo de **+108 dias** (`SCAL-LC06-Z06-BL-008`).
   * **Média geral das 59 balanças:** **-57,9 dias** (`-8,3 semanas`).

---

## 3. Guia Rápido de Operação

### Passo 1 — Simulação Pré-Carga (`CONTROLE_DINAMICO_CALIBRACAO-v6.xlsx`)
1. Abra a aba **`Simulador_Atualizacao`** e filtre a coluna **`B` (`Tag Atividade`)** pelo ativo calibrado antes de `14/12/2026`.
2. Informe a data real executada na coluna azul **`J` (`Data Real Exec.`)**.
3. Selecione o modo na coluna azul **`K` (`Modo Atualização`)**:
   * **`Manter Balanceado`**: mantém a data otimizada do plano `v6`.
   * **`Seguir Data Real (+Period.)`**: projeta o próximo ciclo somando exatamente a periodicidade (`84`, `168` ou `336` dias) à data real.
   * **`Seguir Data Real (Alinhar Dia Ideal)`**: ajusta `±1 a 3 dias` na data base para manter o próximo vencimento exatamente no dia da semana ideal da balança.
4. Verifique o **Radar Automático** (colunas **`R` a `W`**) e confirme que **`Semanas > 35h` (`F4`) = 0**.

### Passo 2 — Carga Oficial no Sistema (`CARGA_SISTEMA_LAST_SERVICE-v6.xlsx`)
1. Utilize os valores das colunas verdes **`Data Último Serv. Sugerida (Last Service)`** e **`Próx. Serviço Sugerido (1º Ciclo)`** (ou a aba **`Carga_Direta_Sistema`** do simulador) para atualizar o campo *Last Service* no cadastro de preventivas/rotas do sistema.
