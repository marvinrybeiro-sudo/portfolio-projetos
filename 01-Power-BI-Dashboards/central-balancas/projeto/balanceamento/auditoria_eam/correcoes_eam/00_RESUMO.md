# Correções para o eAM — resumo (19/11/2026)

Itens de prioridade ALTA e MÉDIA da auditoria. Nenhum arquivo existente foi alterado. Cada planilha tem aba LEIA-ME, datas reais (dd/mm/aaaa), só valores (sem fórmulas) e as colunas "Valor atual no eAM" ao lado de "Valor correto".

| Arquivo | Prior. | Linhas | Depende de decisão? |
|---|---|---:|---|
| 01_intervalo_rotas_232.xlsx | ALTA | 2 | Sim: confirmar 168 (decisão 4) |
| 02_ultimo_servico_95_activities.xlsx | MÉDIA | 95 | Sim: Last v6 × real (3); ativo da semanal (1) |
| 03_descricao_pesos_31P.xlsx | MÉDIA | 16 (+16 de 21P p/ comparar) | Sim: lado certo da descrição (2) |
| 04_parent_asset_39_pesos.xlsx | MÉDIA | 39 | Sim: peso em 2 balanças (5); 13 sem indicação (6) |
| 05_decisoes_pendentes.xlsx | — | 6 decisões | É a lista das decisões |

## Fato × sugestão
- FATO (medido nas bases): intervalo eAM 336 × plano 168; Dt Último Serviço vazia em 95/95; próxima eAM = Last v6 + Period. em 93/95 (+168 nas duas 232); descrições 31P = 21P no eAM; Parent Asset (plano) vazio em 13 e em prédio em 26; OBSERVAÇÕES "A1 e A2" (16) e "C13 e C14" (10).
- SUGESTÃO (células amarelas): 168; Last Service v6; descrição do plano; Parent = 1ª balança citada. Todas a confirmar.
- INFERÊNCIA: balanças candidatas do Parent (regra do código entre parênteses do TAG da balança); verdade física das descrições 31P.
- Limitação: o valor atual do Parent Asset no eAM não está nas bases do projeto; a coluna avisa para conferir na tela.

## Conferência
- Contagens: 2, 95, 16, 39 (13 + 16 + 10) — OK. Sem linhas duplicadas (chaves únicas em todas as planilhas).
- 02: Δ próxima = 0 em 93 e +168 em 2; semanal com Last 09/12/2026 e próxima 16/12/2026.
- 04: 26 com confiança alta e 2 balanças (Z16-BL-011/-021 e Z17-BL-011/-012); 13 "sem indicação" (LINGOTAMENTO, sem OBSERVAÇÕES), deixados vazios.
- Nenhum valor inventado: tudo vem das auditorias, da CARGA v6, do plano e das bases eAM.

## Decisões pendentes
1 atividade semanal (prédio × ativo dedicado) · 2 lado certo 31P · 3 Last v6 × real · 4 intervalo 168 · 5 pesos em duas balanças · 6 13 pesos do Lingotamento.
