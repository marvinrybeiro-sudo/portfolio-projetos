# Incidente — contratada não recebe e-mail após as 3 aprovações

**Data:** 2026-11-23 · **Agente:** `especialista-diagnostico` (com `qualidade-estatica`)
**Fluxo:** `FLUXO_DE_APROVAÇÃO_HE ROTA GR SR Rev1` — `solucao_atual/Microsoft.Flow/flows/caba8fb3-.../definition.json`

## Sintoma
Solicitação de hora extra (Forms) passa pelas 3 aprovações (Gerente Jr → Gerente Sr → PC&S) e a contratada não recebe o e-mail de confirmação.

## Escopo da evidência (offline)

| Fonte | Conteúdo |
|---|---|
| `db_lists/Controle de Hora Extra de Contratadas.csv` | 1.475 solicitações, 39 colunas |
| `db_lists/Planilha1.csv` | 50 contratadas → e-mail de contato |
| `db_lists/RED.csv` | 91 diretoria/área → e-mails de gerentes |
| `definition.json` | 1 gatilho SharePoint (5 min), 16 ações, 4 e-mails |
| `flowlint` | 0 ERRO · 7 AVISO · 5 INFO |

**Limite:** não há histórico de execução (ID de run, entradas/saídas, códigos de erro) na pasta. Hipóteses marcadas como *a confirmar* dependem de uma execução real.

## Causas confirmadas nos dados

### C1 — Destinatário inválido no campo `EMAIL DA CONTRATADA` (causa direta)
- 76 linhas com valor `0` (75) ou `-` (1) no lugar do e-mail; **60 estão com as 3 aprovações = `Approve`**.
- Contratadas afetadas: CONTRATADA-D (48), Contratada-C DO BRASIL (9), CONTRATADA-A PPU (8), CONTRATADA-E (6), CONTRATADA-A TERMICA (3), CONTRATADA-H (1), CONTRATADA-I (1).
- Exemplos de ID da solicitação: 3835, 4636, 4667, 5172, 5535, 6944.
- A ação final monta `Para` = `field_1;EMAILDACONTRATADA;` — valor cru da lista, sem validação. Resultado: a contratada não entra como destinatária; se o conector rejeitar o token, a ação falha e nem o solicitante recebe (*a confirmar no log da execução*).

### C2 — Tag HTML `<br>` colada ao último endereço
- 81 linhas, todas de Contratada-C DO BRASIL (76 com 3 aprovações): último token termina em `@exemplo.com<br>`.
- Gera destinatário inválido na mesma concatenação de `Para`.

### C3 — Nenhum fallback para a `Planilha1`
- 16 variações de nome da lista principal não existem na `Planilha1` (Contratada-C DO BRASIL 187, CONTRATADA-E CIVIL 68, CONTRATADA-A 115, CONTRATADA-E 35, CONTRATADA-K 26…).
- Por outro lado, CONTRATADA-D, CONTRATADA-A PPU e CONTRATADA-I **têm** e-mail válido na `Planilha1` — um fallback resolveria pelo menos essas 3 contratadas.
- O fluxo não consulta `Planilha1` nem `RED`: usa só campos da lista principal e e-mails fixos.

### C4 — Aprovações "forçadas" não geram passagem pelo fluxo
- 95 linhas `APROVACAOFORCADA`, 406 com `IDDOCOLABORADOR = 0`, 14 `COD202`, 10 `REJEITADOFORCADA` — todas com status aprovado, mas sem os estados normais `ETAPA-GER SR` → `ETAPA-COOR CONTRATOS`.
- Se o status foi alterado manualmente, não houve ação de aprovação nem resposta associada → o laço de e-mail não tem nada para iterar.

## Causas confirmadas na definição do fluxo

### C5 — E-mail dentro de `Aplicar_a_cada` sobre `body/responses`
`Condição_3 > Condição > Condição_2 > Aplicar_a_cada > Enviar_uma_notificação_por_email_(V3)_2`
- `foreach = @outputs('APROVAÇÃO_COORDENAÇÃO_PCS')?['body/responses']`
- `responses` vazio → **zero e-mails com fluxo bem-sucedido** ("sucesso sem efeito"); N respostas → N e-mails idênticos.
- `flowlint PA105` confirma risco de duplicidade em reexecução nos 3 e-mails.

### C6 — Divergência `Approve` × `Finalizado`
- `Atualizar_item_2` marca `IDDOCOLABORADOR = 'Approve'` somente se `outcome == 'Finalizado'`; caso contrário grava `REPROVADO ETAPA-COORD CONTRATOS`.
- `Condição_2` envia e-mail somente se `outcome == 'Approve'`.
- Se o aprovador responder `Finalizado`, o item fica como aprovado e **nenhum e-mail é enviado**. Nos dados o valor gravado é `Approve` na maioria — risco latente: confirmar o `outcome` real no tenant.

### C7 — E-mails de rejeição nunca incluem a contratada
- Nos dois ramos de rejeição, `Para` = apenas `field_1` (solicitante).

### C8 — Falha silenciosa
- `flowlint PA101`: nenhuma ação roda após `Failed`/`TimedOut`.
- `flowlint PA102`: `flowFailureAlertSubscribed = false` — falha pode passar despercebida.
- `flowlint PA116`: gatilho sem condição (qualquer alteração no item dispara o fluxo).

## Veredito
**BLOQUEIA** para publicação. Causa provável mais direta do sintoma: **C1 + C2** (157 linhas, concentradas em 7 contratadas), agravada por **C4 + C5**, que permitem "aprovou sem e-mail" sem nenhuma falha visível.

## Confirmar no serviço (sem evidência offline)
1. ID de execução de uma solicitação afetada — sugestões: 4636 (CONTRATADA-D), 5565 (Contratada-C DO BRASIL), 5621 (CONTRATADA-A PPU), 3890 (CONTRATADA-E).
2. Na execução: saída de `APROVAÇÃO_COORDENAÇÃO_PCS` → `outcome` e nº de itens em `responses`.
3. Na ação de e-mail: falhou com destinatário inválido, ou rodou 0 vezes?

## Correção sugerida — NÃO executada
1. Corrigir na origem os 76 valores `0`/`-` e as 81 ocorrências de `<br>` no campo `EMAIL DA CONTRATADA`.
2. Montar `Para` com expressão segura: remover vazios/tokens sem `@`, deduplicar e usar a `Planilha1` como fallback.
3. Enviar **um** e-mail por solicitação, fora do laço sobre `responses`.
4. Alinhar `Approve`/`Finalizado` entre `Atualizar_item_2` e `Condição_2`.
5. Ativar alerta de falha e tratar `Failed`/`TimedOut`.

---

## Adendo — lote CONTRATADA-F, IDs 7032–7066 (verificação de 2026-11-23)

O usuário marcou "NÃO RECEBI E-MAIL" nos IDs **7034, 7037, 7051, 7052, 7053, 7054, 7055, 7056, 7058, 7059**.

### O que a comparação mostrou
- São **todos CONTRATADA-F**, 10 marcados vs. 22 do mesmo lote que receberam e-mail.
- **Dados idênticos** nos campos relevantes: mesmo solicitante (`usuario@exemplo.com`), mesmo `EMAIL DA CONTRATADA` (4 endereços válidos), mesma `DIRETORIA = PORTO`, mesmos e-mails de gerente, mesmo `IDDOCOLABORADOR = REPROVADO ETAPA-COORD CONTRATOS`, mesmas 3 aprovações `Approve`, mesmos criador/modificador.
- **C1 e C2 ficam descartadas para este lote.** A diferença não está na linha — está na execução.

### Padrão temporal (o achado principal)
| Janela | Resultado |
|---|---|
| 12:09 – 12:18 | 7032, 7033 ok; **7034 falha**; 7035, 7036 ok |
| 12:22 – 13:20 | **7037 falha**; 7038–7050 ok (com 3 `EM ROTA` = 7040, 7045, 7046) |
| **13:24 – 13:53** | **7051–7056 falham**, 7057 ok, **7058–7059 falham** |
| 13:55 – 14:07 | 7060–7066 todos ok |

As falhas se concentram numa janela de ~30 min (13:24–13:53), com algumas isoladas antes. Isso aponta para **falha transitória de serviço / limitação de vazão (throttling)**, não para regra de negócio ou dado.

### Por que a falha foi invisível
- Cada e-mail sai de dentro do laço sobre `responses` da aprovação PC&S, que tem **6 aprovadores** (3 do `Compor` + 3 fixos). Isso pode gerar até **6 envios por solicitação**: 35 solicitações em 2 h ⇒ centenas de mensagens em pouco tempo — cenário clássico de `429` no conector do Outlook.
- Com `PA101` (sem tratamento de erro) e `PA102` (`flowFailureAlertSubscribed=false`), um `429` ou `ActionTimedOut` não gera aviso nem ação corretiva.
- Alternativa complementar: se `body/responses` vier vazio em alguma execução, o laço roda 0 vezes e o fluxo termina como **sucesso sem efeito**.

### Confirmação necessária no serviço
Comparar uma execução falha (form **7034** / item 4231) com uma OK (form **7033** / item 4230):
1. Nº de itens em `APROVAÇÃO_COORDENAÇÃO_PCS > body/responses` em cada uma.
2. Status da ação `Enviar_uma_notificação_por_email_(V3)_2`: falhou (`429`, `ActionTimedOut`, destinatário inválido) ou nem chegou a rodar?
3. Horário real da execução, para confirmar a janela 13:24–13:53.

### Correção sugerida para este lote (não executada)
1. Enviar **um único e-mail por solicitação**, fora do laço sobre `responses`.
2. Adicionar tratamento de erro (`Configure run after: has failed`) e alerta de falha ligado; aplicar retry com espera para `429`.
3. Limitar a concorrência do gatilho para reduzir picos de envio.
4. Reenviar os 10 e-mails apenas com autorização explícita — verificar antes se algum e-mail duplicado já foi entregue (Artigo III).

---

## Adendo 2 — confirmação com as runs exportadas (2026-11-23)

Fonte: `flow-74485afa-...-20261123t175126z.csv` (100 runs, 11/17 a 11/23/2026).
O CSV tem uma linha `sep=` no início; o cabeçalho real é a segunda linha.

### Resultado
| ID form | Ação de e-mail final | Resultado |
|---|---|---|
| 7037 | `Enviar..._2` | **Failed** |
| 7051 | `Enviar..._2` | **Failed** |
| 7052 | `Enviar..._2` | **Failed** |
| 7053 | `Enviar..._2` | **Failed** |
| 7035, 7036, 7038, 7039, 7041–7044, 7047–7050 | `Enviar..._2` | Succeeded |

Nas 4 runs falhas, **todas as ações anteriores sucederam**: `APROVAÇÃO_GR_SR`, `Atualizar_item`, `Compor`, `Atualizar_item_2` e `APROVAÇÃO_COORDENAÇÃO_PCS`. O fluxo falhou **somente no envio do e-mail** — não é aprovação pendente, nem dado inválido, nem laço vazio (`responses` = 1 em todas as runs analisadas).

### Padrão temporal (decisivo)
Todas as 4 falhas ocorreram entre **19:04:34 e 19:07:20 de 17/11/2026**, intercaladas com sucessos no **mesmo segundo** (19:04:34: 7053 falhou / 7035 sucedeu; 19:07:20: 7051 falhou / 7050 sucedeu). Após 19:08, todos os envios sucederam.

→ **Causa raiz: falha transitória do conector de e-mail (throttling/erro intermitente) numa janela de ~3 minutos**, com envios concorrentes. Não há regra de negócio envolvida. A ausência de tratamento de erro e de alerta (PA101/PA102) transformou isso em falha silenciosa.

### Runs para abrir no portal (buscar o erro da ação)
- 7051 → `08580000000000099987709355150CU00` (19:07:20)
- 7052 → `08580000000000190230402406661CU00` (19:05:13)
- 7037 → `08580000000000051605595431910CU00` (19:05:13)
- 7053 → `08580000000000115497184869979CU00` (19:04:34)

O export não inclui `input`/`output` das ações de e-mail (campos vazios). Abra uma dessas runs e confira o código HTTP da ação `Enviar_uma_notificação_por_email_(V3)_2` (429, 5xx ou destinatário inválido).

### Limitação do export
Os outros 6 IDs marcados (7034, 7054, 7055, 7056, 7058, 7059) aparecem em runs, mas sem envio de e-mail no recorte exportado — as runs falhas deles provavelmente ficaram fora das 100 linhas / da janela 11/17–11/23. Confirmar no portal.

### Correção (atualizada)
1. Manter o diagnóstico de dados (C1/C2/C3/C4) para o histórico geral, mas **para este lote a causa é a falha de envio**.
2. Tratar `Failed`/`TimedOut` na ação de e-mail + ativar `flowFailureAlertSubscribed`.
3. Retry com backoff e limitar concorrência do gatilho para reduzir picos simultâneos.
4. Reenviar apenas os afetados, com autorização explícita e após checar duplicidade.

---

## Adendo 3 — análise de `fluxo1_grjr` (`ROTA_GR_JR`) e `db_forms/Solicitações de HE.xlsx` (2026-11-23)

### 1. O que são os dois arquivos
- `db_forms/Solicitações de HE.xlsx`: exportação direta (`query.iqy`) da lista `Controle de Hora Extra de Contratadas` (`a0ccf155-0904-4b4d-7d04-2126928556b3`), com 1.475 registros. Mostra que a coluna onde o Fluxo 2 grava a decisão do Gerente Sr (`item/APROVADOGRJR`) aparece na view do Excel como `APROVADO GR JR`.
- `solucao_atual/fluxo1_grjr` (`ROTA_GR_JR`): dispara **`Quando_um_item_é_criado`** na lista `Controle de Hora Extra de Contratadas` (ou seja, existe um **Fluxo 0** anterior que lê o Forms, cruza com `Planilha1` e `RED` e cria o item na lista).

### 2. Achado no `ROTA_GR_JR` (explica os itens `PENDENTE | PENDENTE | PENDENTE`, ex.: 7045 e 7046)
- `flowlint`: `0 ERRO · 3 AVISO (PA101, PA201, PA202) · 4 INFO (PA102, PA116, PA210, PA303)`.
- A primeira ação do `ROTA_GR_JR` é `Enviar_uma_notificação_por_email_(V3)` (`shared_sendmail`) para o solicitante, e a ação `Iniciar_e_aguardar_uma_aprovação` (Gerente Jr) tem `runAfter: {"Enviar_uma_notificação_por_email_(V3)": ["Succeeded"]}`.
- **Efeito:** se o envio do e-mail inicial falhar no `shared_sendmail` (mesmo conector que falhou em rajada no Fluxo 2), **a aprovação do Gerente Jr nem é criada**, e o item fica travado em `EM ROTA` nas 3 etapas com `ID DO COLABORADOR` vazio (exatamente o estado dos IDs **7045** e **7046**).

### 3. Rastreamento cronológico do de-para Forms × `Planilha1` × `RED`
O cruzamento por data e `ID DA SOLICTAÇÃO` provou por que algumas contratadas e áreas receberam `0` ou `<br>`:

| Caso | Período / IDs afetados | O que aconteceu entre Forms e `Planilha1` / `RED` | Situação atual (nov/2026) |
|---|---|---|---|
| **Contratada-C DO BRASIL** | 187 usos (81 com `<br>` até jul/2026; 6 com `0` entre ago e out/2026: IDs 6453, 6545, 6716, 6792, 6852, 6892) | Na `Planilha1`, `Contratada-C DO BRASIL` tinha `<br>` no fim do e-mail; depois foi desmembrada em `Contratada-C ANDAIME`, `Contratada-C ISOLAMENTO`, `Contratada-C PINTURA`, `Contratada-C ALPINISMO` e **excluída da `Planilha1`**, mas continuou sendo enviada pelo Forms. | **ATIVA COM ERRO** (`Contratada-C DO BRASIL` não existe na `Planilha1`) |
| **PRECIPITAÇÃO** (`REFINARIA`) | 5 usos em set–out/2026 (IDs 6808, 6830, 6852, 6903, 6924) com `EMAIL GERENTE JR/SR = 0` | Na `RED`, `PRECIPITAÇÃO` foi desmembrada em 4 subáreas (`PRECIPITAÇÃO OPERAÇÃO`, `PRECIPITAÇÃO MANUTENÇÃO TRADICIONAL`, `PRECIPITAÇÃO MANUTENÇÃO DE PROCESSOS`, `PRECIPITAÇÃO PRODUÇÃO FILTROS`) e a linha `PRECIPITAÇÃO` pura saiu da `RED`, mas continuou no Forms. | **ATIVA COM ERRO** (`PRECIPITAÇÃO` pura não existe na `RED`) |
| **CONTRATADA-A PPU** | 8 usos com `0` entre abr/2025 e 20/10/2026 (IDs 4118 a 6944) | Estava ausente ou com grafia divergente na `Planilha1`; foi corrigida antes de 18/11/2026 (no ID `7103` já gravou `usuario@exemplo.com`). | Corrigida na `Planilha1`, mas 8 itens históricos ficaram com `0` |
| **CONTRATADA-D** | 48 usos com `0` até mar/2026 (IDs 4636 a 5695) | Não estava cadastrada; após incluírem o `id=66` (`CONTRATADA-D`) na `Planilha1`, os 32 pedidos seguintes (IDs 5834 a 7081) gravaram o e-mail correto. | Corrigida na `Planilha1`, mas 48 itens históricos ficaram com `0` |
| **CONTRATADA-A**, **CONTRATADA-E**, **CONTRATADA-E CIVIL**, **CONTRATADA-L** | Usadas em 2026 (66, 2, 1 e 1 vezes) | Foram substituídas/desmembradas na `Planilha1` (`CONTRATADA-A HIDROJATO/MP/SERVIÇOS/PPU`, `CONTRATADA-E LIMPEZA`, `CONTRATADA-L`). Se ainda existirem como opção no Forms, gerarão `0`. | Conferir e alinhar opções do Forms com `Planilha1` |

