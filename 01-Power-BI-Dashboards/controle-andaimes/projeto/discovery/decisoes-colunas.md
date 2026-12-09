# Decisões do usuário — coluna a coluna

| Data | Coluna / tema | Decisão |
|---|---|---|
| 2026-12-03 | Escopo | Só as tabelas `Financeira_Refinaria` (REF. 2026) e `Financeira_Redução` (REDUÇÃO). Exportadas cruas todo mês; são a fonte. |
| 2026-12-03 | Referência | `db_box/Base geral de andaime 1.xlsx` (aba BD) é a base consolidada atual feita a partir das duas tabelas; o novo modelo deve reproduzi-la e melhorá-la. Print do BI atual: `discovery/referencias/bi-atual-2026-10-refinaria.png`. |
| 2026-12-03 | FECHAMENTO | É o mês medido/faturado. Ciclo de medição: dia 21 do mês anterior ao dia 20. Mês fechado NÃO é editado depois. |
| 2026-12-03 | Origem | Refinaria e Redução se SOMAM no faturamento do mês. |
| 2026-12-03 | SPOT | ENTRA no valor (grupo próprio), FICA FORA da contagem de andaimes e do ml físico. Regra registrada na página/aba de DOCUMENTAÇÃO do relatório. |
| 2026-12-03 | Linha 6037 (set/26, 6.482 ml digitados) | CORRIGIR: METRAGEM pela soma das peças (22,63 ml → ~R$ 138,13). Como o arquivo cru é substituído todo mês, a correção é feita por tabela de correções no modelo (chave + valor corrigido + motivo), visível na Documentação; corrigir também na origem. |
| 2026-12-03 | Redução | Entra inteira, DIRETORIA = REDUÇÃO, C.C = ÁREA crua. |
| 2026-12-03 | C.C / Diretoria (Refinaria) | De/para SOLICITANTE → C.C → DIRETORIA vem da aba de correção da Base geral (Planilha2), lida como tabela de referência; fallback = ÁREA crua. |
| 2026-12-03 | Fonte da verdade | Vale a planilha CRUA. A Base geral é só para comparação/aprendizagem (histórico 2023–2025 congelado + de/para). |
| 2026-12-03 | Andaime | Cada linha = um andaime cobrado de um asset (TAG). "Total de Andaimes" = linhas, exceto SPOT. Dimensão Asset = TAG. |
| 2026-12-03 | Fontes mensais | Os dois arquivos (REF e RED) são substituídos todo mês por versão mais completa, acumulada no ano. O modelo lê o arquivo atual de cada um (caminho fixo), sem empilhar meses. |
