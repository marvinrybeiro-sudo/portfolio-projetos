# Comparativo para a apresentação: estado atual (planilha) × eAM balanceado, a partir de 14/12/2026

**Confidencialidade:** dados reais da EMPRESAX (ativos, datas e HH de calibração). Uso interno; não publicar fora da empresa sem aval. Material de simulação: não é ordem de serviço nem aprovação operacional ou metrológica.

Gerado em 23/11/2026. Nada foi alterado no PBIP, nas specs, nos protótipos nem no modelo. Sem commit.

## Imagem de abertura: print real do Desktop

`..\desktop\D01-simulacao-antes-planilha-controle.png` é **print real do Power BI Desktop** (página Simulação, versão antiga só com a planilha de controle/aba ATIVIDADES), com referência **23/11/2026**. Aparece no slide `05-print-real-antes-x-eam.png`, ao lado dos números do eAM. Lido no print: período 14/12/2026 a 29/11/2027; 1 técnico, 7 h seg–sex, sábado 0; **capacidade 40 HH/semana (2.007 HH)**; demanda 1.117 HH (média 22,3/sem.); saldo +890 (+684 com atrasadas); atrasadas 36 atividades, 206 HH (≈ 5,1 sem. do técnico); **9 semanas acima de 40 HH**, maior excesso +37 HH na S36 (06/09); aviso de 35 atividades sem balança correspondente.

## Premissas

- Horizonte: 14/12/2026 (segunda) a 29/11/2027, o mesmo período do print (52 semanas ISO, a última com 1 dia).
- **Antes = o print.** Reproduzi a série semanal com a aba `ATIVIDADES` local (`Próx. Serviço + k × Period.`, atrasada = Próx. Serviço antes de 23/11): **bateu com o print** (1.116,5 HH contra 1.117; 36 atrasadas e 205,5 HH contra 206; 9 semanas acima de 40 com excessos +26,5, +1, +23, +9, +30, +33,5, +37, +16 e +30). Os gráficos usam essa série; os números do print prevalecem.
- **Descompasso de capacidade:** o print usa 40 HH/semana; o plano do eAM, 35 HH/semana (1 técnico, 7 HH/dia, seg–sex). Mostro os dois: o "antes" tem **9 semanas acima de 40 e também 9 acima de 35** (nenhuma semana fica entre 35 e 40), e o eAM nunca passa de 35 (logo, 0 contra 35 e contra 40). Os gráficos têm as linhas de 35 e de 40 HH.
- **Semanal:** o eAM inclui o atendimento semanal (7 HH, quarta-feira); a planilha/print não tem. Isso piora o eAM, não o favorece. Sem o semanal: eAM 1.149 HH, pico 28 HH.
- HH por atividade iguais nas duas fontes. Sem feriados, férias ou paradas.

## Origem de cada série

| Série | Fonte | Regra |
|---|---|---|
| **Antes** | print real (totais) e aba `ATIVIDADES` de `CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx` (94 atividades; série semanal reproduzida e conferida com o print) | `Próx. Serviço + k × Period.`; atrasadas (Próx. antes de 23/11) como estoque à parte |
| **eAM balanceado** | `basesorbit\quasar_atividades_contratada_c_cs_calib.xlsx` e `WOs_contratada_c_cs_calib.xlsx` (23/11/2026) | `Próxima Execução + k × Intervalo` (95 activities CS-CALIB); onde há WO Released casada (±3 dias), vale a data da WO (as 139 casam todas) |

## Números (com o semanal no eAM)

| Indicador | Antes | eAM balanceado |
|---|---:|---:|
| Semanas acima de 40 HH / acima de 35 HH | 9 / 9 | 0 / 0 |
| Pico semanal | 77 HH (S39 de 14/12 = 06/09) | 35 HH (semanas de 01/03 e 12/04/2027) |
| HH acima da capacidade (soma; 35 / 40) | 251 / 206 | 0 |
| Atrasadas em 23/11 | 36 atividades, 205,5 HH | 0 (toda Próxima Execução é posterior a 14/12) |
| HH no horizonte | 1.116,5 | 1.499 (1.149 sem o semanal) |
| Dias úteis acima de 7 HH | 40 (25 de 7 a 14; 15 acima de 14) | 15 (5 sem o semanal); pico diário 14 HH |
| HH em sábado/domingo | 52 (7 dias) | 0 |
| WOs lançadas no horizonte | não se aplica | 139 de 257 ocorrências (54%); 780,5 HH (52%) |

Detalhe semana a semana em `dados-comparativo.csv`; indicadores em `dados-resumo.csv`.

## Gráficos (1600 × 900)

1. `01-hh-por-semana-antes-x-eam.png`: HH por semana, linhas de 35 e 40 HH, coluna "Atr." (cortada, 205,5 HH).
2. `02-semanas-acima-e-pico.png`: semanas acima, pico e HH acima da capacidade.
3. `03-carga-por-dia.png`: dias acima de 7 HH e HH em fim de semana.
4. `04-resumo-antes-x-depois.png`: 5 números.
5. `05-print-real-antes-x-eam.png`: print real do Desktop ao lado dos números do eAM.

## O que NÃO foi possível reconstruir / confirmar

1. **Não é a agenda executada**: a planilha não guarda histórico; o "antes" é a projeção do print/planilha.
2. **Pico de 70 HH do relatório anterior foi substituído**: a primeira versão usava a aba `ATIVIDADESBASELINE`, que não é a do print; descartada.
3. **Ocorrências sem WO (118 no horizonte)** seguem a série do Quasar (simuladas, não lançadas); o eAM só gera WO até o Cut Off. As 139 WOs incluem ciclos extras além do Cut Off; 10 duplicatas do Z26 e activities antigas abertas ficam fora deste escopo.
4. **Dias acima de 7 HH no eAM (15)**: vêm do semanal somado a outra atividade no mesmo dia; confirmar antes de dizer "nenhum dia acima de 7 HH no eAM".
5. Os 35 ativos "sem balança correspondente" do aviso do print não afetam a série semanal reproduzida (as 94 atividades entram).
6. Feriados, férias e paradas não entram.
