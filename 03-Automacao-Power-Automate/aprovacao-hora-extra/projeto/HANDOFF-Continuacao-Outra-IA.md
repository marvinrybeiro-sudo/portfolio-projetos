# HANDOFF — Continuação em outra IA
## Projeto: Fluxo de Aprovação de Hora Extra de Contratadas (Forms → SharePoint → Power Automate)

**Data do handoff:** 24/11/2026
**Pasta raiz:** `C:\Users\usuario\Downloads\FluxoHoraExtra`
**Idioma:** Português (BR)

---

## 1. PEDIDO ORIGINAL DO USUÁRIO

> "Forms: solicitação de hora extra. 3 lists: Planilha 1, RED (área), Controle de hora extra de contratadas. Identificar por que algumas contratadas não recebem um e-mail quando passam nas 3 fluxos de aprovação. Erro: após as 3 etapas, a contratada não recebe e-mail."

Antes disso, o usuário pediu: **"inicie os agentes da pasta antes de tudo"** → carreguei as 15 definições em `.claude/agents/` (9 especialistas + 6 squad qualidade) e os ganchos de segurança de `.claude/settings.json`.

---

## 2. ARQUIVOS DE ENTRADA (FONTE DA VERDADE)

| Arquivo | O que é | Tamanho / linhas |
|---|---|---|
| `db_lists/Controle de Hora Extra de Contratadas.csv` | Lista principal do SharePoint (export) | 1.475 solicitações, 39 colunas |
| `db_lists/Planilha1.csv` | Cadastro de contratadas → e-mails | 50 linhas, colunas: `Identificação`, `Selecionar sua resposta`, `E-MAIL`, `feedback`, `_OldID` |
| `db_lists/RED.csv` | Cadastro de aprovadores por Diretoria/Área | 91 linhas, colunas: `DIRETORIA`, `AREA`, `E-MAIL GR JR`, `E- MAIL GR SR`, `GERENTE EXECUTIVO`, `ID` |
| `solucao_atual/Microsoft.Flow/flows/c76e4c5a-330b-4703-cd50-6097d704c279/definition.json` | Fluxo 2: `FLUXO_DE_APROVAÇÃO_HE ROTA GR SR Rev1` | 48 KB, 16 ações |
| `solucao_atual/fluxo1_grjr/.../787d3575-.../definition.json` | Fluxo 1: `ROTA_GR_JR` (Forms → cria item) | 3 ações |
| `db_forms/Solicitações de HE.xlsx` | Export (`query.iqy`) da lista principal | 1.475 linhas (aba `query`), abas `Planilha2`, `query` |
| `flow-adbb181c-50b7-4ae9-bdfd-93df97990afc-20261123t175126z.csv` (estava em Downloads) | Export de 100 runs do Fluxo 2 | 66 colunas (linha 1 é `sep=`, cabeçalho real é a linha 2) |

**Site SharePoint:** `https://contoso.sharepoint.com/teams/TIMEPLAN`
**Lista principal ID:** `a0ccf155-0904-4b4d-7d04-2126928556b3`

---

## 3. DIAGNÓSTICO — CAUSAS ENCONTRADAS

### 3.1 Estrutura do Fluxo 2 (`Rev1`)

```
Gatilho: Quando um item ou arquivo é modificado (5 min)
└─ Condição_3 [APROVADOGERENTEJR = 'Approve' E IDDOCOLABORADOR = 'ETAPA-GER SR']
   ├─ SIM:
   │  ├─ APROVAÇÃO_GR_SR → assignedTo: [EMAILGERENTESRAREA] + aprovador.apoio1 + aprovador.apoio2 + aprovador.apoio3 + aprovador.apoio4
   │  ├─ Atualizar_item → grava IDDOCOLABORADOR = 'ETAPA-COOR CONTRATOS' (ou 'REPROVADO ETAPA-GER SR') e APROVADOGRJR = outcome
   │  └─ Condição [GR SR = 'Approve']
   │     ├─ SIM:
   │     │  ├─ Compor → e-mails PC&S por Diretoria (PORTO / REDUÇÃO / REFINARIA - fixed ~79 e-mails chumbados)
   │     │  ├─ APROVAÇÃO_COORDENAÇÃO_PCS → assignedTo: [Compor] + aprovador.apoio4 + aprovador.apoio2 + aprovador.apoio3
   │     │  ├─ Atualizar_item_2 → IDDOCOLABORADOR = if(outcome == 'Finalizado','Approve','REPROVADO ETAPA-COORD CONTRATOS')
   │     │  └─ Condição_2 [PC&S = 'Approve']
   │     │     ├─ SIM: Aplicar_a_cada(body/responses) → Enviar_uma_notificação_por_email_(V3)_2 → Para = field_1;EMAILDACONTRATADA;
   │     │     └─ NÃO: Aplicar_a_cada_2 → Enviar..._3 (rejeição PC&S)
   │     └─ NÃO: Aplicar_a_cada_3 → Enviar... (rejeição GR SR, só para field_1)
   └─ NÃO: Condição_4 [IDDOCOLABORADOR = 'REPROVADO ETAPA-GR JR'] → Enviar..._4
```

**Bugs estruturais do `Rev1` original:**
1. E-mail final dentro de `Aplicar_a_cada` sobre `body/responses` → risco de 0 ou N envios (PA105).
2. `Atualizar_item_2` compara outcome com `'Finalizado'` (valor que nunca existe; o correto é `'Approve'`) → 964 itens aprovados gravados como `REPROVADO ETAPA-COORD CONTRATOS`.
3. `Condição_4` testa `'REPROVADO ETAPA-GR JR'` (GR), mas o Fluxo 1 grava `'REPROVADO ETAPA-GER JR '` (GER + espaço) → e-mail de rejeição JR quase nunca disparava.
4. Sem tratamento de erro (`PA101`) e `flowFailureAlertSubscribed=false` (`PA102`) → falha silenciosa.
5. Gatilho sem condição (`PA116`) → 78 de 100 runs eram `Skipped`.

### 3.2 Estrutura do Fluxo 1 (`ROTA_GR_JR`)
```
Gatilho: Quando um item é criado (5 min)
└─ Enviar_uma_notificação_por_email_(V3) (para field_1)
   └─ Iniciar_e_aguardar_uma_aprovação [runAfter: Succeeded] → Gerente Jr
      └─ Atualizar_item → IDDOCOLABORADOR = 'ETAPA-GER SR' (ou 'REPROVADO ETAPA-GER JR ')
```
→ **Se o e-mail inicial falhar, a aprovação do Gerente Jr nem é criada** (explica IDs 7045/7046 presos em PENDENTE).

### 3.3 Causas nos DADOS

| Causa | Quantidade | Contratadas afetadas |
|---|---|---|
| `EMAIL DA CONTRATADA` = `0` ou `-` | 76 linhas (60 com 3 aprovações) | CONTRATADA-D 48, Contratada-C DO BRASIL 9, CONTRATADA-A PPU 8, CONTRATADA-E 6, CONTRATADA-A TERMICA 3, CONTRATADA-H 1, CONTRATADA-I 1 |
| `EMAIL DA CONTRATADA` com `<br>` colado | 81 linhas (76 aprovadas) | 100% Contratada-C DO BRASIL (`usuario@exemplo.com<br>`) |
| Contratadas do Forms com nome divergente/ausente na Planilha1 | 16 variações | Contratada-C DO BRASIL (187), CONTRATADA-A (115), CONTRATADA-E CIVIL (68), CONTRATADA-G (36), CONTRATADA-E (35), CONTRATADA-J (30), CONTRATADA-K (26), CONTRATADA-L (5), GR (5), etc. |
| Áreas do Forms divergentes/ausentes na RED | várias | `REFINARIA|PRECIPITAÇÃO` (239 usos, 5 com gerente `0`), `REFINARIA|DIGESTÃO`, `CALCINAÇÃO`, `CLARIFICAÇÃO`, `UTILIDADES`, `RETROPORTO`, `PORTO|CC: 0101 - Engenharia...` |
| Aprovações forçadas direto na lista | ~500 | `APROVACAOFORCADA` 95, `IDDOCOLABORADOR = 0` 406, `COD202` 14, `REJEICAO FORCADA` 485 |

**Erros de digitação encontrados na `Planilha1`:**
- ID 2 CONTRATADA-M: `@contratadam.exemplo.com.br` → `@contratada-m.exemplo.com.br` (letra faltando no domínio)
- ID 10 CONTRATADA-K: `@contratadak.exemplo.com.br` → `@contratada-k.exemplo.com.br` (+ quebra de linha `Enter` dentro da célula)
- ID 70 CONTRATADA-L: `@contratada-l.exempl.com` → `@contratada-l.exemplo.com`
- Duplicados na mesma célula: IDs 4, 7, 9, 13, 14, 15, 26, 43, 72
- 12 células com espaço após `;`; linha ID 74 (`-`) com e-mail vazio

**Erros na `RED`:** 37 células com espaço (IDs 25, 30, 33, 35, 42, 44, 46-52, 54, 56, 62, 80, 82, 89, 90, 108-112). Também o ID 90 usa o domínio com `.br` e os IDs 54 e 82 usam o mesmo domínio sem `.br`.

### 3.4 Evidência das RUNS (lote CONTRATADA-F)

Export com 100 runs (17/11 a 23/11/2026): **94 Succeeded, 4 Failed, 2 Running**.
As 4 falhas: **todas as ações anteriores Succeeded** (`APROVAÇÃO_GR_SR`, `Atualizar_item`, `Compor`, `Atualizar_item_2`, `APROVAÇÃO_COORDENAÇÃO_PCS`), apenas `Enviar_uma_notificação_por_email_(V3)_2` = **Failed**.

| Horário (17/11/2026) | FormID | Run ID (final) |
|---|---|---|
| 19:04:34 | 7053 | `08580000000000115497184869979CU00` |
| 19:05:13 | 7052 | `08580000000000190230402406661CU00` |
| 19:05:13 | 7037 | `08580000000000051605595431910CU00` |
| 19:07:20 | 7051 | `08580000000000099987709355150CU00` |

**Padrão decisivo:** falhas intercaladas com sucessos no MESMO segundo (19:04:34 → 7053 falhou / 7035 sucedeu; 19:07:20 → 7051 falhou / 7050 sucedeu). Após 19:08, 100% de sucesso. → **Falha transitória / throttling do conector `shared_sendmail` em rajada**. `responses = 1` em todas as runs analisadas.

**2 runs `Running` também exportadas:** FormID `7101` (Contratada-C ISOLAMENTO, run `08580000000000114700724077322CU00`) e FormID `7040` (CONTRATADA-F, run `08580000000000156078416139849CU00`), ambas com `APROVAÇÃO_GR_SR = Waiting`.

### 3.5 Linha do tempo Forms × Planilha1/RED (extraído do XLSX)
- **Contratada-C DO BRASIL:** até jul/2026 com `<br>` (81); depois dividida em Contratada-C ANDAIME/ISOLAMENTO/PINTURA/ALPINISMO e removida da Planilha1, mas continuou no Forms → 9 pedidos com `0` (IDs 6453, 6545, 6716, 6792, 6852, 6892 + 3 antigos).
- **PRECIPITAÇÃO:** dividida em 4 subáreas na RED, nome genérico removido mas continuou no Forms → 5 pedidos com gerente `0` (IDs 6808, 6830, 6852, 6903, 6924).
- **CONTRATADA-D:** ausente até mar/2026 (48 com `0`); corrigida na Planilha1 (ID 66) → 32 pedidos seguintes OK.
- **CONTRATADA-A PPU:** `0` até 20/10/2026 (8); corrigida → ID 7103 (18/11) já veio com `usuario@exemplo.com`.

---

## 4. ID DO COLABORADOR — O QUE DEFINE CADA VALOR (máquina de estados)

| Valor | Qtd | Quem grava / significado |
|---|---|---|
| `""` (vazio) | 42 | Início: aguardando Gerente Jr (ou Fluxo 1 falhou no e-mail → 7045/7046) |
| `ETAPA-GER SR` | 50 | Fluxo 1: Gerente Jr aprovou → dispara Condição 3 do Fluxo 2 |
| `REPROVADO ETAPA-GER JR` (+ `...GR JR`) | 115 | Fluxo 1: Gerente Jr reprovou |
| `ETAPA-COOR CONTRATOS` | 48 | Fluxo 2: Gerente Sr aprovou, aguardando PC&S |
| `REPROVADO ETAPA-GER SR` | 41 | Fluxo 2: Gerente Sr reprovou |
| `REPROVADO ETAPA-COORD CONTRATOS` | 992 | Fluxo 2: passou pelo PC&S (mesmo quando aprovou, por causa do bug 'Finalizado') |
| `0` | 406 | Carga em lote (Criado por Moraes, Valéria S) |
| `REJEICAO FORCADA` / `REJEITADOFORCADA` | 495 | Edição manual |
| `APROVACAOFORCADA` | 95 | Edição manual (aprovação forçada) |
| `COD202` | 14 | Edição manual antiga |

---

## 5. CONTAGEM POR CONTRATADA (pedidos afetados)

- **CONTRATADA-F: 10 aprovados sem e-mail** (falha de envio em rajada): `7034, 7037, 7051, 7052, 7053, 7054, 7055, 7056, 7058, 7059` (todos com 3× `Approve`, mesmo solicitante `usuario@exemplo.com`, diretoria PORTO/CC 0101) + 3 pendentes: `7040` (aguardando SR), `7045`, `7046` (presos no JR).
- **Outras contratadas com `0`/`-` (60 aprovados):** CONTRATADA-D 34 (IDs 4636…5695), Contratada-C DO BRASIL 8 (4522, 5565, 6009, 6453, 6716, 6792, 6852, 6892), CONTRATADA-A PPU 7 (4118, 4967, 5535, 5621, 5627, 5796, 6944), CONTRATADA-E 6 (3890, 3993, 4067, 4076, 4083, 4103), CONTRATADA-A TERMICA 3 (3835, 3846, 3867), CONTRATADA-H 1, CONTRATADA-I 1.
- **Contratada-C DO BRASIL com `<br>`:** 76 aprovados (sem ID Forms).
- **1 ainda EM ROTA com e-mail `0`:** FormID `6884` (CONTRATADA-A PPU, SP ID 4081, `usuario@exemplo.com`).

---

## 6. ARQUIVOS GERADOS (todos dentro da pasta do projeto)

### Relatórios e apresentações
- `qualidade/relatorios/2026-11-23-incidente.md` — relatório técnico completo (com Adendo 1: runs, Adendo 2: lote CONTRATADA-F, Adendo 3: Fluxo 1 + XLSX)
- `Apresentacao-Diagnostico-Fluxo-Hora-Extra.pdf` — 5 slides de diagnóstico
- `Apresentacao-Proposta-Solucao-Eficiente-HE.pdf` — 7 slides de proposta/protótipos visuais
- `Apresentacao-Visual-Melhorias-Fluxo-Rev2.pdf` — 4 slides explicando as 6 melhorias do Rev2
- `saida/DOC_Rev2_Otimizado.md` — documentação gerada pelo `flowdoc.py`

### Correção de listas (prontas para copiar/colar no SharePoint)
- `correcao_listas/1_Linhas_Para_Adicionar_Na_Planilha1.csv`
- `correcao_listas/2_Linhas_Para_Adicionar_Na_RED.csv`
- `correcao_listas/Planilha1_100_Limpa_E_Completa.csv` — 64 linhas (sem espaços/`<br>`/duplicados, domínios corrigidos + linhas-espelho)
- `correcao_listas/RED_100_Limpa_E_Completa.csv` — 101 linhas (higienizada + linhas-espelho)

### Pacotes de fluxo
- `_backup/2026-11-24-rev1-original/` — backup do `solucao_atual/` original
- `saida/FLUXO_DE_APROVACAO_HE_ROTA_GR_SR_Rev2_Com_Reenvio.zip` — 1ª versão
- `saida/FLUXO_DE_APROVACAO_HE_ROTA_GR_SR_Rev2_Otimizado.zip` — **versão final**, validada com **0 ERRO · 5 AVISO · 3 INFO** no `flowlint`, já com `usuario@exemplo.com` no lugar de `usuario@exemplo.com`
- `solucao_atual/.../definition.json` — foi atualizado com a mesma versão otimizada

### 6 melhorias embutidas no pacote otimizado
1. **Trigger Condition** no gatilho: só liga para `ETAPA-GER SR`, `REPROVADO ETAPA-GER JR` ou `REENVIAR EMAIL` (corta ~78% das runs inúteis)
2. **Concorrência = 3** no gatilho (fila para evitar rajada no conector)
3. **3 laços `Aplicar_a_cada` removidos** — e-mails fora de laço, `first(responses)` para nome/comentário
4. **Correção dos bugs:** `'Finalizado'` → `'Approve'` no `Atualizar_item_2`; `Condição_4` com `trim()` e `or` aceitando `REPROVADO ETAPA-GER JR` e `REPROVADO ETAPA-GR JR`
5. **Limpeza de `<br>`/espaços** em todos os campos `Para` + **Retry exponencial 4× / PT20S** em todas as ações de e-mail
6. **Porta direta `REENVIAR EMAIL`** (`Condicao_Reenvio_Direto_Contratada`): envia e-mail direto à contratada com Cc/Bcc (Mário Duarte + Marvin) e trava em `EMAIL ENVIADO` + **Catch** (`Registrar_erro_envio_email` grava `ERRO ENVIO EMAIL`) + **Terminate Failed** (`Encerrar_com_falha_visivel`) + `flowFailureAlertSubscribed=true`

---

## 7. ESTADO ATUAL — EDIÇÕES FEITAS PELO USUÁRIO NO PORTAL

⚠️ **Importante:** o usuário **editou manualmente o `Rev1` e o `ROTA_GR_JR` no designer do Power Automate** para trocar `usuario@exemplo.com` por **`usuario@exemplo.com`**. Portanto:
- Na interface dele, a nova `Condition` (`REENVIAR EMAIL`) existe e foi confirmada por print:
  - `ID DO COLABORADOR is equal to REENVIAR EMAIL`
  - **E** `APROVADO PC&S is equal to Approve`
  - Ramo `If yes`: `Send an email notification (V3)` com `To = [Email];[EMAIL DA CONTRATADA]`, Subject `Solicitação de Hora Extra N - [ID DA SOLICTAÇÃO]`, corpo HTML com tokens dinâmicos (print conferido e aprovado)
  - Depois: `Update item` (SharePoint, lista TIMEPLAN/Controle de Hora Extra de Contratadas, `Id = [ID]`, `ID DO COLABORADOR = EMAIL ENVIADO`) (print conferido e aprovado)
- O usuário perguntou sobre cópia para **Mário Duarte** → responder: usar `Bcc` em `Show advanced options` com `usuario@exemplo.com;usuario@exemplo.com;` (ou atualizado para Marvin).
- **Não importar o `.zip` novamente sem conferir**, para não sobrescrever as edições manuais dele — mas o `.zip` em `saida/` já contém todas essas alterações (inclusive Marvin).

### Caso `6941` — último assunto tratado
- **FormID `6941`**, SharePoint `ID = 4138`, contratada **`CONTRATADA-A SERVIÇOS`**, solicitante `Tânia Farias` (`usuario@exemplo.com`), diretoria `REFINARIA`, área `CALCINAÇÃO MANUTENÇÃO`, Data Exec `2026-10-05`, e-mail contratada `usuario@exemplo.com`.
- Estado: `APROVADO GERENTE JR = Approve`, `ID DO COLABORADOR = ETAPA-GER SR`, `APROVADO GR SR = EM ROTA`, `APROVADO PC&S = EM ROTA`.
- `EMAIL GERENTE SR AREA = usuario@exemplo.com` (com `.br`; a RED ID 90 também tem `.br`, mas os IDs 54/82 usam o domínio sem `.br`).
- **Gerente Sr já aprovou**, e o usuário **não quer que ele receba de novo**: quer mandar direto para a **coordenação PC&S** aprovar e o fluxo seguir.
- **Orientação final dada:** na linha do `6941`, trocar `EMAIL GERENTE SR AREA` para `usuario@exemplo.com` (isso modifica a linha → gatilho dispara; Roberto não recebe). O cartão da Rota Gerente Sr vai chegar para o próprio usuário (Marvin, agora aprovador fixo) + Flávio/Mário/Aline. O usuário clica `Approve` nesse cartão (formalidade) → o fluxo grava `APROVADO GR SR = Approve`, muda `ID DO COLABORADOR` para `ETAPA-COOR CONTRATOS` e **dispara a aprovação PC&S** para Patrícia Gouveia, Márcio Moura, Hélio Nunes, Heloísa Prado, Edson Peixoto, Renato Ribas, Mário Duarte. Depois o PC&S aprova e o e-mail final vai para a CONTRATADA-A SERVIÇOS.
- ⚠️ **Não usar `REENVIAR EMAIL` no 6941** — esse comando pula o PC&S e manda direto o e-mail para a contratada.
- Foi oferecido (ainda não executado) adicionar o comando **`ENVIAR PCS`** ao pacote: digitar `ENVIAR PCS` em `ID DO COLABORADOR` pularia o Gerente Sr e abriria direto a aprovação PC&S.

---

## 8. COMANDOS / FERRAMENTAS ÚTEIS (rodam com `python -I`)

```powershell
# Validar definição
python -I "ferramentas\flowlint.py" "<caminho>\definition.json" --config "qualidade\flowlint.json"

# Ver diferenças entre duas versões
python -I "ferramentas\flowdiff.py" "<antes>\definition.json" "<depois>\definition.json"

# Gerar documentação Mermaid
python -I "ferramentas\flowdoc.py" "<caminho>\definition.json" --saida "<saida>.md"

# Montar pacote .zip para importar
python -I "ferramentas\pacote.py" empacotar "<pasta do pacote>" "<arquivo>.zip"

# Ler XLSX
python -I "ferramentas\xlsx_lite.py" "db_forms\Solicitações de HE.xlsx"
```

---

## 9. PENDÊNCIAS / PRÓXIMOS PASSOS SUGERIDOS

1. **6941:** aplicar a orientação da seção 7 (trocar `EMAIL GERENTE SR AREA` → Marvin, aprovar cartão GR SR, PC&S aprova, e-mail final).
2. **10 da CONTRATADA-F:** se quiserem reenviar agora, usar `REENVIAR EMAIL` na coluna `ID DO COLABORADOR` (de 3 em 3), com o `Rev1` atualizado. Se o e-mail da coordenação precisar ir para o PC&S antes, usar o fluxo normal (`ETAPA-GER SR` + aprovações) ou implementar o comando `ENVIAR PCS`.
3. **7040, 7045, 7046:** destravar conforme orientado (trocar status/manter `ETAPA-GER SR` e editar linha para reengatilhar).
4. **6884:** corrigir `EMAIL DA CONTRATADA = 0` → `usuario@exemplo.com` antes da aprovação final.
5. **Listas:** aplicar os CSVs limpos de `correcao_listas/` (que cobrem Planilha1 e RED). Também tirar `.br` de `usuario@exemplo.com` na RED ID 90.
6. **Opcional:** incluir comando `ENVIAR PCS` no `.zip` e revalidar com `flowlint`/`pacote.py`.

---

## 10. LIÇÕES / ARMADILHAS IMPORTANTES

- **Nunca confundir `ID DA SOLICTAÇÃO` (ID do Forms, ex.: 7034) com `ID` (interno do SharePoint, ex.: 4231).** O fluxo usa `IDDASOLICTA_x00c7__x00c3_O` para o número do pedido e `body/ID` para o PatchItem.
- **Editar a lista principal dispara o fluxo automaticamente** (gatilho "Quando um item é modificado"). Editar Planilha1/RED **não dispara nada**.
- **Reenviar (Resubmit) uma run antiga recomeça o fluxo desde o topo** → volta a pedir aprovação do Gerente Sr e PC&S. Para os 10 casos CONTRATADA-F já aprovados, usar o comando `REENVIAR EMAIL` (ou um fluxo auxiliar de envio único), nunca Resubmit.
- **O e-mail final lê `outputs('Atualizar_item_2')?['body/EMAILDACONTRATADA']`**, ou seja, o valor gravado na linha do SharePoint no momento da execução — corrigir a célula da lista antes da aprovação final funciona mesmo com a run já iniciada.
- **O conector `shared_sendmail` falha em rajada** quando várias aprovações PC&S são clicadas no mesmo segundo → ritmo de ~5–10 s entre cliques, ou usar fila (Concorrência=3) + Retry.
- **O kit de agentes em `.claude/agents/` define regras rígidas:** reportar, não corrigir; cobertura parcial não vira "OK"; nunca inventar regra; previa antes do fluxo; nada muda sem confirmação.
