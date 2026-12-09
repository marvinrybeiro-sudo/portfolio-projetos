# Revisão estática — [REFINARIA 02] COBRANÇA DE ANDAIME Contratada-C

**Resultado:** 0 ERRO · 14 AVISO · 7 INFO

> Revisão da definição, sem acesso ao serviço. Não prova que o fluxo roda: execução, licença, conexões e DLP são validados nas fases de teste e publicação.

## AVISO (14)

| Regra | Onde | O que acontece | Como corrigir |
|---|---|---|---|
| PA101 | fluxo | Sem tratamento de erro (nenhuma ação roda após Failed/TimedOut) | Padrão Try/Catch: padroes/try-catch.json. |
| PA103 | Listar_linhas_presentes_em_uma_tabela | Ação com retryPolicy 'none': falha temporária derruba a execução | Use a política padrão ou exponencial (padroes/retry-exponencial.json). |
| PA104 | Selecionar_(dados_completos) | Valor vazio ou não numérico em 'RECORRÊNCIA', 'VALOR (R$)' faz a ação falhar, e com ela toda a execução. | Proteja com if(empty(...)) ou coalesce (padroes/conversao-segura.json). |
| PA105 | For_each_2 > For_each > Enviar_um_email_de_uma_caixa_de_correio_compartilhada_(V2) | Envio dentro de laço sem verificação: reexecutar repete o envio | Registre o que foi enviado e confira antes (padroes/idempotencia-log.json). |
| PA106 | For_each_2 > For_each | Se 'Obter_itens' voltar vazia, o laço não roda, o fluxo termina com sucesso e nada é enviado. | Trate o vazio com condição e alerta (padroes/consulta-vazia.json). |
| PA107 | For_each_2 > Obter_itens | Um valor com apóstrofo (ex.: D'ÁGUA) quebra o filtro. | Duplique apóstrofos com replace (padroes/filtro-odata-seguro.json). |
| PA109 | Listar_linhas_presentes_em_uma_tabela | Coluna(s) 'DATA DE MONTAGEM 2': confira se chegam como data ou número de série. | Defina o formato (ISO 8601) e confira a saída de uma execução real. |
| PA110 | Recurrence | startTime '2026-07-10T11:30:00.000Z' com timeZone 'E. South America Standard Time'. Se o Z prevalecer, dispara às 08:30 em Brasília; se o fuso prevalecer, às 11:30. Doc. do Logic Apps; confirme na execução real. | Tire o Z ou confirme o horário na execução real. |
| PA117 | For_each_2 > For_each > Enviar_um_email_de_uma_caixa_de_correio_compartilhada_(V2) | Campo Para vem da fonte, sem proteção: um valor vazio ou inválido pode fazer o envio falhar ou reduzir os destinatários. | Valide o endereço antes e trate o caso sem destinatário. |
| PA201 | fluxo | 9 endereço(s) fixo(s). Domínios: empresax.com (7), contratada-c.exemplo.com (2). | Mova para uma lista de configuração ou variável de ambiente. |
| PA202 | For_each_2 > Obter_itens | Fixos: dataset, table. | Em solução, use variável de ambiente; fora dela, documente no runbook. |
| PA202 | Listar_linhas_presentes_em_uma_tabela | Fixos: drive, file, source, table. | Em solução, use variável de ambiente; fora dela, documente no runbook. |
| PA205 | pacote | Se o proprietário sair da empresa, o fluxo cai para o perfil Low, e as conexões dessa conta precisarão ser refeitas. | Adicione coproprietário e planeje conta de serviço. |
| PA206 | For_each_2 > For_each > Enviar_um_email_de_uma_caixa_de_correio_compartilhada_(V2) | Envio por 'caixa compartilhada' usando a própria conta da conexão | Confirme a caixa; a operação é destinada a caixas compartilhadas do Microsoft 365. |

## INFO (7)

| Regra | Onde | O que acontece | Como corrigir |
|---|---|---|---|
| PA102 | fluxo | flowFailureAlertSubscribed=false e sem tratamento de erro: uma falha pode passar sem ninguém notar. | Confirme quem recebe o aviso; não dependa só dele. |
| PA111 | Recurrence | Recorrência mensal pode cair em fim de semana ou feriado | Decida com o dono do processo; trate com condição, se importar. |
| PA113 | For_each_2 > For_each | Laços aninhados multiplicam as ações consumidas | Confira o volume contra os limites; prefira Filter array/Select. |
| PA210 | fluxo | 3 ação(ões) com authentication (normal em exportação). | Exportações trazem esse bloco; em definição nova, não o inclua. |
| PA301 | fluxo | 8 de 11: Listar_linhas_presentes_em_uma_tabela, For_each_2, Matriz_do_filtro, Criar_Tabela_HTML, Compor, Obter_itens, For_each, Enviar_um_email_de_uma_caixa_de_correio_compartilhada_(V2). | Dê nomes que digam o que a ação faz; ajuda a diagnosticar. |
| PA303 | fluxo | CSS em bloco <style> no e-mail | Prefira estilo inline; confira nos clientes usados. |
| PA304 | For_each_2 > For_each > Enviar_um_email_de_uma_caixa_de_correio_compartilhada_(V2) | Citados: 20 dias, 30 dias, dia 16. O fluxo aplica essas regras, ou a fonte já vem filtrada? | Confirme que a regra existe no fluxo ou na fonte (qualidade/regras/regras.md). |

## Fontes

- https://github.com/microsoft/power-platform-skills/tree/main/plugins/power-automate
- https://learn.microsoft.com/azure/connectors/connectors-native-recurrence
- https://learn.microsoft.com/azure/logic-apps/expression-functions-reference
- https://learn.microsoft.com/connectors/excelonlinebusiness/
- https://learn.microsoft.com/connectors/office365/
- https://learn.microsoft.com/power-automate/guidance/coding-guidelines/error-handling
- https://learn.microsoft.com/power-automate/limits-and-config
