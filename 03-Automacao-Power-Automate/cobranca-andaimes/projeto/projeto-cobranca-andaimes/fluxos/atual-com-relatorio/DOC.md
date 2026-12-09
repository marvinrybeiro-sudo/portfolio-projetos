# [REFINARIA 02] COBRANÇA DE ANDAIME Contratada-C (com relatório)

> Documento gerado por `ferramentas/flowdoc.py`. Não edite à mão: gere de novo quando o fluxo mudar.

## Gatilho

- **Recurrence** — recorrência: a cada 1 Month; início `2026-07-10T11:30:00.000Z`; fuso `E. South America Standard Time`.

## Diagrama

```mermaid
flowchart TD
  g(["Recurrence"])
  n1["Iniciar envios"]
  n2["Iniciar linhas enviadas"]
  n3["Listar linhas presentes em uma tabela"]
  n4["Selecionar (dados completos)"]
  subgraph n5["For each 2 (Foreach)"]
    n6["Matriz do filtro"]
    n8["Criar Tabela HTML"]
    n9["Compor"]
    n7["Obter itens"]
    subgraph n10["For each (Foreach)"]
      n11["Enviar um email de uma caixa de correio compartilhada (V2)"]
      n12["Registrar envio ok"]
      n13["Somar linhas enviadas"]
      n14["Registrar envio com falha"]
      n15["Fim do envio"]
    end
  end
  n17["Selecionar Áreas"]
  n16["Compose (Áreas Únicas)"]
  n18["Envios com sucesso"]
  n19["Envios com falha"]
  n20["Montar linhas do relatorio"]
  n21["Montar relatorio"]
  n22["Enviar relatorio ao dono"]
  subgraph n23["Houve falha no envio (If)"]
    subgraph n23r0["sim"]
      n24["Encerrar com falha"]
    end
  end
  g --> n1
  n1 --> n2
  n2 --> n3
  n3 --> n4
  n7 --> n6
  n6 --> n8
  n8 --> n9
  n11 --> n12
  n12 --> n13
  n11 -->|"Failed,TimedOut"| n14
  n13 -->|"Succeeded,Skipped"| n15
  n14 -->|"Succeeded,Skipped"| n15
  n9 --> n10
  n16 --> n5
  n4 --> n17
  n17 --> n16
  n5 -->|"Succeeded,Failed,Skipped,TimedOut"| n18
  n18 --> n19
  n19 --> n20
  n20 --> n21
  n21 --> n22
  n22 -->|"Succeeded,Failed,TimedOut"| n23
```

## Ações

Total: 24. Profundidade máxima: 3.

| Ação | Onde | Tipo / operação | Depende de |
|---|---|---|---|
| Iniciar_envios | raiz | InitializeVariable | — |
| Iniciar_linhas_enviadas | raiz | InitializeVariable | Iniciar_envios (Succeeded) |
| Listar_linhas_presentes_em_uma_tabela | raiz | excelonlinebusiness · GetItems | Iniciar_linhas_enviadas (Succeeded) |
| Selecionar_(dados_completos) | raiz | Select | Listar_linhas_presentes_em_uma_tabela (Succeeded) |
| For_each_2 | raiz | Foreach | Compose_(Áreas_Únicas) (Succeeded) |
| Matriz_do_filtro | For_each_2 | Query | Obter_itens (Succeeded) |
| Criar_Tabela_HTML | For_each_2 | Table | Matriz_do_filtro (Succeeded) |
| Compor | For_each_2 | Compose | Criar_Tabela_HTML (Succeeded) |
| Obter_itens | For_each_2 | sharepointonline · GetItems | — |
| For_each | For_each_2 | Foreach | Compor (Succeeded) |
| Enviar_um_email_de_uma_caixa_de_correio_compartilhada_(V2) | For_each_2 > For_each | office365 · SharedMailboxSendEmailV2 | — |
| Registrar_envio_ok | For_each_2 > For_each | AppendToArrayVariable | Enviar_um_email_de_uma_caixa_de_correio_compartilhada_(V2) (Succeeded) |
| Somar_linhas_enviadas | For_each_2 > For_each | IncrementVariable | Registrar_envio_ok (Succeeded) |
| Registrar_envio_com_falha | For_each_2 > For_each | AppendToArrayVariable | Enviar_um_email_de_uma_caixa_de_correio_compartilhada_(V2) (Failed/TimedOut) |
| Fim_do_envio | For_each_2 > For_each | Compose | Somar_linhas_enviadas (Succeeded/Skipped), Registrar_envio_com_falha (Succeeded/Skipped) |
| Selecionar_Áreas | raiz | Select | Selecionar_(dados_completos) (Succeeded) |
| Compose_(Áreas_Únicas) | raiz | Compose | Selecionar_Áreas (Succeeded) |
| Envios_com_sucesso | raiz | Query | For_each_2 (Succeeded/Failed/Skipped/TimedOut) |
| Envios_com_falha | raiz | Query | Envios_com_sucesso (Succeeded) |
| Montar_linhas_do_relatorio | raiz | Select | Envios_com_falha (Succeeded) |
| Montar_relatorio | raiz | Compose | Montar_linhas_do_relatorio (Succeeded) |
| Enviar_relatorio_ao_dono | raiz | office365 · SendEmailV2 | Montar_relatorio (Succeeded) |
| Houve_falha_no_envio | raiz | If | Enviar_relatorio_ao_dono (Succeeded/Failed/TimedOut) |
| Encerrar_com_falha | Houve_falha_no_envio | Terminate | — |

## Conexões

- `shared_excelonlinebusiness-1` → API `excelonlinebusiness`, origem `Embedded`
- `shared_sharepointonline` → API `sharepointonline`, origem `Embedded`
- `shared_office365` → API `office365`, origem `Embedded`

## Dados usados

Colunas lidas nas expressões, por ação de origem:

- **(sem origem)**: `area`, `erro`, `horario`, `linhas`, `para`, `status`
- **Compose_(Áreas_Únicas)**: `AREA`
- **Listar_linhas_presentes_em_uma_tabela**: `AREA`, `DATA DE MONTAGEM 2`, `DESCRIÇÃO`, `METRAGEM (ml)`, `RECORRÊNCIA`, `SOLICITANTE`, `STATUS`, `TAG`, `TIPO DE ANDAIME`, `VALOR (R$)`, `VIGÊNCIA`
- **Obter_itens**: `AREA`, `E- MAIL GR_x00`, `E-MAIL GR JR`
- **Selecionar_(dados_completos)**: `Área`

---

## Relatório de envio (10/11/2026): o que muda e como aplicar

> Seção escrita à mão. O restante foi gerado pelo `flowdoc`: se o documento for gerado de novo, cole esta seção outra vez.
> Origem: pedido do dono em 10/11/2026. Prévia: `previas/relatorio-envio/previa.html` (**aprovar antes de importar**). Backup do original: `_backup/2026-11-10-relatorio-envio/`.

**O que muda (`flowdiff` contra o original): 13 ações acrescentadas e 1 runAfter alterado.**

- **Sem mudança:**
  - gatilho;
  - leitura (Excel e SharePoint);
  - os dois laços;
  - Para, Cc, assunto, corpo e caixa do e-mail aos gerentes.
- **Única alteração em ação existente:** `Listar_linhas_presentes_em_uma_tabela` passa a esperar as duas variáveis novas. Inicializar variável precisa vir antes de qualquer uso.
- **Novas ações:**
  - `Iniciar_envios` (array) e `Iniciar_linhas_enviadas` (inteiro).
  - No laço interno:
    - `Registrar_envio_ok` + `Somar_linhas_enviadas` (depois do envio, *é bem-sucedido*);
    - `Registrar_envio_com_falha` (depois do envio, *falhou* / *atingiu o tempo limite*), com o status "Falhou" e a mensagem curta do erro;
    - `Fim_do_envio` (Compose neutro, depois dos dois, com *é bem-sucedido* / *foi ignorado*), para a falha tratada não derrubar o laço.
  - Depois de `For_each_2`, com as 4 opções marcadas: `Envios_com_sucesso` → `Envios_com_falha` → `Montar_linhas_do_relatorio` → `Montar_relatorio` → `Enviar_relatorio_ao_dono` (Office 365 **Enviar um email (V2)**, mesma conexão `shared_office365`) → `Houve_falha_no_envio`. Se houve falha ou se o laço não terminou bem, `Encerrar_com_falha` (Terminate Failed).
- **Pacote:** `flowFailureAlertSubscribed` = true; nome "[REFINARIA 02] COBRANÇA DE ANDAIME Contratada-C (com relatório)".

**Opção A — importar o pacote como fluxo novo** (`saida/atual-com-relatorio-v1.zip`)

1. Em My flows > Import > Import Package (Legacy), escolha o zip.
2. Em *Setup*, escolha **Create as New**. Não escolha *Update*: ele sobrescreveria o fluxo atual.
3. Selecione as 3 conexões existentes: Excel, SharePoint e Outlook.
4. Desligue o fluxo novo ou mude o Cc enquanto testa. Ele envia para os gerentes reais, como o atual.
5. Para virar produção, desligue o fluxo antigo antes de ligar o novo. Com os dois ligados, os gerentes recebem tudo em dobro.

**Opção B — aplicar à mão no fluxo existente** (o mesmo resultado, sem trocar o fluxo)

1. Exporte o fluxo atual (backup no serviço) e confira com `flowdiff` contra `fluxos/REFINARIA-02-COBRANCA-DE-ANDAIME-CONTRATADA/`.
2. No topo, antes de "Listar linhas…", acrescente:
   - **Inicializar variável** `envios`, tipo Matriz, valor `[]`;
   - **Inicializar variável** `linhas_enviadas`, tipo Inteiro, valor `0`.
3. Dentro de "For each" (o interno), depois de "Enviar um email de uma caixa de correio compartilhada (V2)":
   1. **Acrescentar à variável de matriz** `envios`, com o valor em `definition.json` > `Registrar_envio_ok`.
   2. Depois dela, **Incrementar variável** `linhas_enviadas` em `length(body('Matriz_do_filtro'))`.
   3. Uma ação paralela **Acrescentar à variável de matriz** (`Registrar_envio_com_falha`). Em *Configurar execução após*, marque só *falhou* e *atingiu o tempo limite*.
   4. **Compor** `Fim_do_envio` depois das duas cadeias. Em *Configurar execução após*, marque *é bem-sucedido* e *foi ignorado* nas duas.
4. Depois de "For each 2", acrescente as ações de `Envios_com_sucesso` a `Houve_falha_no_envio`. Copie as expressões de `definition.json`. Na primeira, marque as 4 opções de *Configurar execução após*.
5. Em Detalhes do fluxo, ligue o aviso de falha (o equivalente a `flowFailureAlertSubscribed`).
6. Salve, exporte de novo e rode `flowdiff` contra `fluxos/atual-com-relatorio/definition.json`. O esperado é "Sem diferenças de significado", fora os IDs e `metadata`.

**Validar no serviço**

- O texto de `actions('…')?['error']?['message']` numa falha real do Outlook.
- A data e a hora em Brasília em "Horário".
- O relatório chega mesmo com uma falha forçada.
- A execução termina como Failed depois do relatório.
- O link da execução abre.

**Simulação offline:** `python -I qualidade/simulacao/cenarios_atual_com_relatorio.py [--eager]`. São 4 cenários (tudo enviado, 1 falha no meio, área sem responsável, nenhuma área), todos OK nos dois modos. Os e-mails aos gerentes saem idênticos aos do fluxo original.
