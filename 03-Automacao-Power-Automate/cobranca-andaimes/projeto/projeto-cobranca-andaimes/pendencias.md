# Pendências — Cobranca Andaimes Contratada-C

> Uma linha por pendência, **com dono e data**. Concluída: mova para "Concluídas" com a data; não apague. O `CLAUDE.md` só aponta para este arquivo.

## Abertas

| # | Pendência | Dono | Desde | Bloqueia | Estado |
|---|---|---|---|---|---|
| 2 | Cadastrar as 8 áreas que faltam na lista do SharePoint, atualizar a consulta RED e unificar as grafias de ELETRODOS (sem isso, 122 linhas de 09/2026 ficariam sem destinatário) | Marvin | 09/11/2026 | Fase 6 | aberta |
| 3 | Criar a lista suspensa ENVIAR / NAO ENVIAR em STATUS COORDENAÇÃO e estender as validações de CLASSIFICAÇÃO (F) e STATUS (N) até o fim da tabela | Marvin | 09/11/2026 | Fase 7 | aberta |
| 5 | Criar a lista "Registro de envios" no SharePoint e informar o site (ADR-002) | Marvin | 09/11/2026 | Fase 6 | aberta |
| 6 | Preparar a instrução à Contratada-C: escolher a classificação na lista, lançar uma linha nova a cada fechamento, não alterar STATUS COORDENAÇÃO nem renomear cabeçalhos | Marvin | 09/11/2026 | Fase 7 | aberta |
| 7 | Avisar aos GR SR que deixam de receber o e-mail (ADR-001) | Marvin | 09/11/2026 | Fase 7 | aberta |
| 8 | Confirmar com a TI licença, DLP e conectores | Marvin → TI | 09/11/2026 | Fase 7 | aberta |
| 9 | Confirmar se a caixa usada no envio é uma caixa compartilhada do M365 (a ação atual exige isso) | Marvin | 09/11/2026 | Fase 6 | aberta |
| 11 | Aceitar (ou recusar) os AVISOs da v2: PA117 ×4 (Para = `email_dono` da configuração, falso positivo), PA202 (Excel fixo, fora de solução), PA205 (conexões numa conta só). Os motivos estão nas `flow-spec.md` | Marvin | 09/11/2026 | Fase 5 | aberta |
| 12 | Confirmar os textos da v2 que não estão na prévia (lista nas `flow-spec.md`) e aceitar as 2 cópias externas (domínio da contratada), iguais às de hoje | Marvin | 09/11/2026 | Fase 6 | aberta |
| 13 | Ao criar as colunas na REPORT_EMAIL, usar os nomes exatos `EMAIL DO ENVIO ` (com espaço no fim) e `STATUS COORDENAÇÃO`: com outro nome, os dois fluxos param com FALHA (C2) | Marvin | 09/11/2026 | Fase 6 | aberta |

## Validar no serviço

| # | O que conferir | Fase | Evidência |
|---|---|---|---|
| 1 | O conector do Excel devolve os valores calculados de `EMAIL DO ENVIO ` (LET/FILTER) e de VIGÊNCIA (TODAY), e não a fórmula ou um valor antigo | 6 | {ID da execução} |
| 2 | FECHAMENTO chega como número de série ou data ISO (definir `dateTimeFormat`) e o filtro do mês anterior funciona | 6 | {ID da execução} |
| 3 | A leitura da tabela principal (cerca de 851 linhas, crescendo) traz todas as linhas com paginação | 6 | {ID da execução} |
| 4 | Uma reexecução no mesmo mês não reenvia nada | 6 | {ID da execução} |
| 5 | O pacote montado é importado como fluxo novo, sem afetar o atual | 6 | {print da importação} |
| 6 | v2: `dateTimeFormat` "ISO 8601" é aceito; a DATA DE MONTAGEM 2 continua dd/mm/aaaa na tabela | 6 | {ID da execução} |
| 7 | v2: SharePoint aceita `site_registro`/`lista_registro` por expressão (nome da lista no `table`), o filtro `Title eq` e o PostItem com `item/Mes`, `item/Area`, `item/Email`, `item/Linhas`, `item/EnviadoEm`, `item/Execucao` (nomes internos) | 6 | {ID da execução} |
| 8 | v2: Cc vazio ('') no modo de teste é aceito pela ação de caixa compartilhada | 6 | {ID da execução} |
| 9 | v2: `workflow()?['tags']?['environmentName']` monta um link de execução que abre | 6 | {ID da execução} |
| 10 | v2: falha forçada (Excel, lista inexistente, Outlook, registro) gera o e-mail certo e a execução termina como Failed; o laço segue depois de uma falha de envio tratada | 6 | {ID da execução} |
| 11 | v2: as funções usadas (`addProperty`, `startOfMonth`, `decodeUriComponent`, `max`, `createArray`) funcionam como na simulação offline | 6 | {ID da execução} |
| 12 | v2: importação sem o bloco `authentication` nas ações (definição nova) | 6 | {print da importação} |
| 13 | v2 (N1): a 1ª linha devolvida pelo Excel traz **todas** as colunas, também as vazias (como `""`), inclusive STATUS COORDENAÇÃO em branco. A conferência de colunas (C2/C4) depende disso; se a chave vier omitida, os dois fluxos dão FALHA falsa de "faltam colunas" (segura: nada sai) | 6 | {ID da execução} |

## Concluídas

| # | Pendência | Concluída em | Resultado |
|---|---|---|---|
| — | Decisões da versão 2 | 09/11/2026 | ADR-001 (revisada) e ADR-002 |
| — | Como o status vale só no mês | 09/11/2026 | Resolvido pelo FECHAMENTO: cada mês é uma linha nova. DATA ANÁLISE descartada |
| — | Cópia da planilha e da base de e-mails | 09/11/2026 | Em `dados-locais/`. A base do PROCV é a tabela RED (Power Query da lista do SharePoint) |
| — | Contrato de dados com a planilha real | 09/11/2026 | `qualidade/contrato-dados.json`. A verificação bloqueia por causa da pendência 2 |
| — | Regra de classificação | 09/11/2026 | R03 com a lista oficial e as equivalências |
| 1 | Aprovar a prévia | 09/11/2026 | Aprovada pelo dono |
| 4 | Calendário | 09/11/2026 | Cópia no dia 09; lembrete dia 09 às 16:00; envio dia 10 às 09:00 (ADR-002) |
| 10 | Fechamento enviado | 09/11/2026 | Mês anterior confirmado: setembro foi enviado à mão, outubro ainda vai ser lançado (R05) |
