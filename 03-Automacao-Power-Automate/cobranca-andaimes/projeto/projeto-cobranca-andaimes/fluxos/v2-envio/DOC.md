# [REFINARIA 02] COBRANÇA DE ANDAIME Contratada-C v2 - ENVIO

> Documento gerado por `ferramentas/flowdoc.py`. Não edite à mão: gere de novo quando o fluxo mudar.

## Gatilho

- **Recorrencia_mensal** — recorrência: a cada 1 Month; início `2026-12-10T09:00:00`; fuso `E. South America Standard Time`.

## Diagrama

```mermaid
flowchart TD
  g(["Recorrencia mensal"])
  n1["Configuracao"]
  n2["Parametros da execucao"]
  n3["Iniciar enviados"]
  n4["Iniciar linhas enviadas"]
  n5["Iniciar falhas html"]
  n6["Iniciar linhas com falha"]
  n7["Iniciar registros pendentes"]
  n8["Iniciar ja enviados"]
  n9["Iniciar grupos com falha"]
  n10["Iniciar nao enviados html"]
  n11["Iniciar etapa"]
  subgraph n12["Executar envio (Scope)"]
    n13["Marcar etapa leitura"]
    n14["Ler REPORT EMAIL"]
    n15["Colunas ausentes"]
    subgraph n16["Faltam colunas (If)"]
      subgraph n16r0["sim"]
        n17["Nomes das colunas ausentes"]
        n18["Montar aviso de colunas"]
        n19["Avisar colunas ausentes"]
        n20["Encerrar por colunas ausentes"]
      end
    end
    n21["Marcar etapa selecao"]
    n22["Normalizar linhas"]
    n23["Separar fechamento"]
    n24["Validar formatos"]
    n25["Classificar linhas"]
    n26["Linhas do fechamento"]
    n27["Linhas de outro fechamento"]
    n28["Rotulos de outro fechamento"]
    n29["Fechamentos ignorados"]
    n30["Identificar ignoradas"]
    n31["Montar secao de ignoradas"]
    subgraph n32["Fechamento esta na aba (If)"]
      subgraph n32r0["sim"]
        n33["Linhas elegiveis"]
        n34["Linhas marcadas ENVIAR"]
        n35["Emails das linhas ENVIAR"]
        n36["Emails unicos"]
        n37["Separar partes dos emails"]
        n38["Partes dos emails"]
        n39["Partes invalidas"]
        n40["Emails invalidos"]
        n41["Linhas para envio"]
        n42["Linhas que precisam de acao"]
        n43["Montar precisa de acao"]
        n44["Linhas com status fora da lista"]
        n45["Linhas com numero invalido"]
        n46["Identificar numero invalido"]
        n47["Linhas nao enviadas"]
        n48["Areas nao enviadas"]
        n49["Areas nao enviadas unicas"]
        subgraph n50["Para cada area nao enviada (Foreach)"]
          n51["Linhas da area nao enviada"]
          n52["Sem analise da area"]
          n53["Identificar sem analise da area"]
          n54["Guardar area nao enviada"]
        end
        n55["Listar grupos"]
        n56["Grupos unicos"]
        n57["Marcar etapa envio"]
        subgraph n58["Para cada grupo (Foreach)"]
          n59["Linhas do grupo"]
          n60["Destinatarios do grupo"]
          n61["Dados do grupo"]
          n62["Buscar registro do envio"]
          subgraph n63["Ainda nao enviado (If)"]
            subgraph n63r0["sim"]
              n64["Montar linhas da tabela"]
              n65["Montar tabela do grupo"]
              n66["Enviar cobranca ao gerente"]
              n67["Guardar enviado"]
              n68["Somar linhas enviadas"]
              n69["Registrar envio"]
              n70["Guardar registro pendente"]
              n71["Montar linhas da falha"]
              n72["Guardar falha de envio"]
              n73["Somar linhas com falha"]
              n74["Contar grupo com falha"]
              n75["Fim do grupo"]
            end
            subgraph n63r1["não"]
              n76["Contar ja enviado"]
            end
          end
        end
      end
    end
  end
  subgraph n77["Enviar resumo (Scope)"]
    n78["Marcar etapa resumo"]
    subgraph n79["Fechamento foi encontrado (If)"]
      subgraph n79r0["sim"]
        n80["Listar enviados"]
        n81["Montar secoes do resumo"]
        n82["Montar resumo"]
        n83["Enviar resumo ao dono"]
        subgraph n84["Houve falha no envio (If)"]
          subgraph n84r0["sim"]
            n85["Encerrar com falha no envio"]
          end
        end
      end
      subgraph n79r1["não"]
        n86["Montar aviso sem fechamento"]
        n87["Enviar aviso sem fechamento"]
      end
    end
  end
  subgraph n88["Tratar falha (Scope)"]
    n89["Listar acoes com falha"]
    n90["Nomes das acoes com falha"]
    n91["Listar enviados da falha"]
    n92["Montar aviso de falha"]
    n93["Avisar dono da falha"]
    n94["Encerrar como falha"]
  end
  g --> n1
  n1 --> n2
  n2 --> n3
  n3 --> n4
  n4 --> n5
  n5 --> n6
  n6 --> n7
  n7 --> n8
  n8 --> n9
  n9 --> n10
  n10 --> n11
  n13 --> n14
  n14 --> n15
  n17 --> n18
  n18 --> n19
  n19 -->|"Succeeded,Failed,TimedOut"| n20
  n15 --> n16
  n16 --> n21
  n21 --> n22
  n22 --> n23
  n23 --> n24
  n24 --> n25
  n25 --> n26
  n26 --> n27
  n27 --> n28
  n28 --> n29
  n29 --> n30
  n30 --> n31
  n33 --> n34
  n34 --> n35
  n35 --> n36
  n36 --> n37
  n37 --> n38
  n38 --> n39
  n39 --> n40
  n40 --> n41
  n41 --> n42
  n42 --> n43
  n43 --> n44
  n44 --> n45
  n45 --> n46
  n46 --> n47
  n47 --> n48
  n48 --> n49
  n51 --> n52
  n52 --> n53
  n53 --> n54
  n49 --> n50
  n50 --> n55
  n55 --> n56
  n56 --> n57
  n59 --> n60
  n60 --> n61
  n61 --> n62
  n64 --> n65
  n65 --> n66
  n66 --> n67
  n67 --> n68
  n68 --> n69
  n69 -->|"Failed,TimedOut"| n70
  n66 -->|"Failed,TimedOut,Skipped"| n71
  n71 --> n72
  n72 --> n73
  n73 --> n74
  n70 -->|"Succeeded,Skipped,Failed,TimedOut"| n75
  n74 -->|"Succeeded,Skipped"| n75
  n62 --> n63
  n57 --> n58
  n31 --> n32
  n11 --> n12
  n80 --> n81
  n81 --> n82
  n82 --> n83
  n83 --> n84
  n86 --> n87
  n78 --> n79
  n12 --> n77
  n89 --> n90
  n90 --> n91
  n91 --> n92
  n92 --> n93
  n93 -->|"Succeeded,Failed,TimedOut"| n94
  n77 -->|"Failed,TimedOut,Skipped"| n88
```

## Ações

Total: 94. Profundidade máxima: 5.

| Ação | Onde | Tipo / operação | Depende de |
|---|---|---|---|
| Configuracao | raiz | Compose | — |
| Parametros_da_execucao | raiz | Compose | Configuracao (Succeeded) |
| Iniciar_enviados | raiz | InitializeVariable | Parametros_da_execucao (Succeeded) |
| Iniciar_linhas_enviadas | raiz | InitializeVariable | Iniciar_enviados (Succeeded) |
| Iniciar_falhas_html | raiz | InitializeVariable | Iniciar_linhas_enviadas (Succeeded) |
| Iniciar_linhas_com_falha | raiz | InitializeVariable | Iniciar_falhas_html (Succeeded) |
| Iniciar_registros_pendentes | raiz | InitializeVariable | Iniciar_linhas_com_falha (Succeeded) |
| Iniciar_ja_enviados | raiz | InitializeVariable | Iniciar_registros_pendentes (Succeeded) |
| Iniciar_grupos_com_falha | raiz | InitializeVariable | Iniciar_ja_enviados (Succeeded) |
| Iniciar_nao_enviados_html | raiz | InitializeVariable | Iniciar_grupos_com_falha (Succeeded) |
| Iniciar_etapa | raiz | InitializeVariable | Iniciar_nao_enviados_html (Succeeded) |
| Executar_envio | raiz | Scope | Iniciar_etapa (Succeeded) |
| Marcar_etapa_leitura | Executar_envio | SetVariable | — |
| Ler_REPORT_EMAIL | Executar_envio | excelonlinebusiness · GetItems | Marcar_etapa_leitura (Succeeded) |
| Colunas_ausentes | Executar_envio | Query | Ler_REPORT_EMAIL (Succeeded) |
| Faltam_colunas | Executar_envio | If | Colunas_ausentes (Succeeded) |
| Nomes_das_colunas_ausentes | Executar_envio > Faltam_colunas | Select | — |
| Montar_aviso_de_colunas | Executar_envio > Faltam_colunas | Compose | Nomes_das_colunas_ausentes (Succeeded) |
| Avisar_colunas_ausentes | Executar_envio > Faltam_colunas | office365 · SendEmailV2 | Montar_aviso_de_colunas (Succeeded) |
| Encerrar_por_colunas_ausentes | Executar_envio > Faltam_colunas | Terminate | Avisar_colunas_ausentes (Succeeded/Failed/TimedOut) |
| Marcar_etapa_selecao | Executar_envio | SetVariable | Faltam_colunas (Succeeded) |
| Normalizar_linhas | Executar_envio | Select | Marcar_etapa_selecao (Succeeded) |
| Separar_fechamento | Executar_envio | Select | Normalizar_linhas (Succeeded) |
| Validar_formatos | Executar_envio | Select | Separar_fechamento (Succeeded) |
| Classificar_linhas | Executar_envio | Select | Validar_formatos (Succeeded) |
| Linhas_do_fechamento | Executar_envio | Query | Classificar_linhas (Succeeded) |
| Linhas_de_outro_fechamento | Executar_envio | Query | Linhas_do_fechamento (Succeeded) |
| Rotulos_de_outro_fechamento | Executar_envio | Select | Linhas_de_outro_fechamento (Succeeded) |
| Fechamentos_ignorados | Executar_envio | Compose | Rotulos_de_outro_fechamento (Succeeded) |
| Identificar_ignoradas | Executar_envio | Select | Fechamentos_ignorados (Succeeded) |
| Montar_secao_de_ignoradas | Executar_envio | Compose | Identificar_ignoradas (Succeeded) |
| Fechamento_esta_na_aba | Executar_envio | If | Montar_secao_de_ignoradas (Succeeded) |
| Linhas_elegiveis | Executar_envio > Fechamento_esta_na_aba | Query | — |
| Linhas_marcadas_ENVIAR | Executar_envio > Fechamento_esta_na_aba | Query | Linhas_elegiveis (Succeeded) |
| Emails_das_linhas_ENVIAR | Executar_envio > Fechamento_esta_na_aba | Select | Linhas_marcadas_ENVIAR (Succeeded) |
| Emails_unicos | Executar_envio > Fechamento_esta_na_aba | Compose | Emails_das_linhas_ENVIAR (Succeeded) |
| Separar_partes_dos_emails | Executar_envio > Fechamento_esta_na_aba | Select | Emails_unicos (Succeeded) |
| Partes_dos_emails | Executar_envio > Fechamento_esta_na_aba | Select | Separar_partes_dos_emails (Succeeded) |
| Partes_invalidas | Executar_envio > Fechamento_esta_na_aba | Query | Partes_dos_emails (Succeeded) |
| Emails_invalidos | Executar_envio > Fechamento_esta_na_aba | Select | Partes_invalidas (Succeeded) |
| Linhas_para_envio | Executar_envio > Fechamento_esta_na_aba | Query | Emails_invalidos (Succeeded) |
| Linhas_que_precisam_de_acao | Executar_envio > Fechamento_esta_na_aba | Query | Linhas_para_envio (Succeeded) |
| Montar_precisa_de_acao | Executar_envio > Fechamento_esta_na_aba | Select | Linhas_que_precisam_de_acao (Succeeded) |
| Linhas_com_status_fora_da_lista | Executar_envio > Fechamento_esta_na_aba | Query | Montar_precisa_de_acao (Succeeded) |
| Linhas_com_numero_invalido | Executar_envio > Fechamento_esta_na_aba | Query | Linhas_com_status_fora_da_lista (Succeeded) |
| Identificar_numero_invalido | Executar_envio > Fechamento_esta_na_aba | Select | Linhas_com_numero_invalido (Succeeded) |
| Linhas_nao_enviadas | Executar_envio > Fechamento_esta_na_aba | Query | Identificar_numero_invalido (Succeeded) |
| Areas_nao_enviadas | Executar_envio > Fechamento_esta_na_aba | Select | Linhas_nao_enviadas (Succeeded) |
| Areas_nao_enviadas_unicas | Executar_envio > Fechamento_esta_na_aba | Compose | Areas_nao_enviadas (Succeeded) |
| Para_cada_area_nao_enviada | Executar_envio > Fechamento_esta_na_aba | Foreach | Areas_nao_enviadas_unicas (Succeeded) |
| Linhas_da_area_nao_enviada | Executar_envio > Fechamento_esta_na_aba > Para_cada_area_nao_enviada | Query | — |
| Sem_analise_da_area | Executar_envio > Fechamento_esta_na_aba > Para_cada_area_nao_enviada | Query | Linhas_da_area_nao_enviada (Succeeded) |
| Identificar_sem_analise_da_area | Executar_envio > Fechamento_esta_na_aba > Para_cada_area_nao_enviada | Select | Sem_analise_da_area (Succeeded) |
| Guardar_area_nao_enviada | Executar_envio > Fechamento_esta_na_aba > Para_cada_area_nao_enviada | AppendToStringVariable | Identificar_sem_analise_da_area (Succeeded) |
| Listar_grupos | Executar_envio > Fechamento_esta_na_aba | Select | Para_cada_area_nao_enviada (Succeeded) |
| Grupos_unicos | Executar_envio > Fechamento_esta_na_aba | Compose | Listar_grupos (Succeeded) |
| Marcar_etapa_envio | Executar_envio > Fechamento_esta_na_aba | SetVariable | Grupos_unicos (Succeeded) |
| Para_cada_grupo | Executar_envio > Fechamento_esta_na_aba | Foreach | Marcar_etapa_envio (Succeeded) |
| Linhas_do_grupo | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo | Query | — |
| Destinatarios_do_grupo | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo | Query | Linhas_do_grupo (Succeeded) |
| Dados_do_grupo | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo | Compose | Destinatarios_do_grupo (Succeeded) |
| Buscar_registro_do_envio | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo | sharepointonline · GetItems | Dados_do_grupo (Succeeded) |
| Ainda_nao_enviado | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo | If | Buscar_registro_do_envio (Succeeded) |
| Montar_linhas_da_tabela | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo > Ainda_nao_enviado | Select | — |
| Montar_tabela_do_grupo | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo > Ainda_nao_enviado | Compose | Montar_linhas_da_tabela (Succeeded) |
| Enviar_cobranca_ao_gerente | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo > Ainda_nao_enviado | office365 · SharedMailboxSendEmailV2 | Montar_tabela_do_grupo (Succeeded) |
| Guardar_enviado | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo > Ainda_nao_enviado | AppendToArrayVariable | Enviar_cobranca_ao_gerente (Succeeded) |
| Somar_linhas_enviadas | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo > Ainda_nao_enviado | IncrementVariable | Guardar_enviado (Succeeded) |
| Registrar_envio | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo > Ainda_nao_enviado | sharepointonline · PostItem | Somar_linhas_enviadas (Succeeded) |
| Guardar_registro_pendente | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo > Ainda_nao_enviado | AppendToStringVariable | Registrar_envio (Failed/TimedOut) |
| Montar_linhas_da_falha | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo > Ainda_nao_enviado | Select | Enviar_cobranca_ao_gerente (Failed/TimedOut/Skipped) |
| Guardar_falha_de_envio | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo > Ainda_nao_enviado | AppendToStringVariable | Montar_linhas_da_falha (Succeeded) |
| Somar_linhas_com_falha | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo > Ainda_nao_enviado | IncrementVariable | Guardar_falha_de_envio (Succeeded) |
| Contar_grupo_com_falha | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo > Ainda_nao_enviado | IncrementVariable | Somar_linhas_com_falha (Succeeded) |
| Fim_do_grupo | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo > Ainda_nao_enviado | Compose | Guardar_registro_pendente (Succeeded/Skipped/Failed/TimedOut), Contar_grupo_com_falha (Succeeded/Skipped) |
| Contar_ja_enviado | Executar_envio > Fechamento_esta_na_aba > Para_cada_grupo > Ainda_nao_enviado | IncrementVariable | — |
| Enviar_resumo | raiz | Scope | Executar_envio (Succeeded) |
| Marcar_etapa_resumo | Enviar_resumo | SetVariable | — |
| Fechamento_foi_encontrado | Enviar_resumo | If | Marcar_etapa_resumo (Succeeded) |
| Listar_enviados | Enviar_resumo > Fechamento_foi_encontrado | Select | — |
| Montar_secoes_do_resumo | Enviar_resumo > Fechamento_foi_encontrado | Compose | Listar_enviados (Succeeded) |
| Montar_resumo | Enviar_resumo > Fechamento_foi_encontrado | Compose | Montar_secoes_do_resumo (Succeeded) |
| Enviar_resumo_ao_dono | Enviar_resumo > Fechamento_foi_encontrado | office365 · SendEmailV2 | Montar_resumo (Succeeded) |
| Houve_falha_no_envio | Enviar_resumo > Fechamento_foi_encontrado | If | Enviar_resumo_ao_dono (Succeeded) |
| Encerrar_com_falha_no_envio | Enviar_resumo > Fechamento_foi_encontrado > Houve_falha_no_envio | Terminate | — |
| Montar_aviso_sem_fechamento | Enviar_resumo > Fechamento_foi_encontrado | Compose | — |
| Enviar_aviso_sem_fechamento | Enviar_resumo > Fechamento_foi_encontrado | office365 · SendEmailV2 | Montar_aviso_sem_fechamento (Succeeded) |
| Tratar_falha | raiz | Scope | Enviar_resumo (Failed/TimedOut/Skipped) |
| Listar_acoes_com_falha | Tratar_falha | Query | — |
| Nomes_das_acoes_com_falha | Tratar_falha | Select | Listar_acoes_com_falha (Succeeded) |
| Listar_enviados_da_falha | Tratar_falha | Select | Nomes_das_acoes_com_falha (Succeeded) |
| Montar_aviso_de_falha | Tratar_falha | Compose | Listar_enviados_da_falha (Succeeded) |
| Avisar_dono_da_falha | Tratar_falha | office365 · SendEmailV2 | Montar_aviso_de_falha (Succeeded) |
| Encerrar_como_falha | Tratar_falha | Terminate | Avisar_dono_da_falha (Succeeded/Failed/TimedOut) |

## Conexões

- `shared_excelonlinebusiness-1` → API `excelonlinebusiness`, origem `Embedded`
- `shared_sharepointonline` → API `sharepointonline`, origem `Embedded`
- `shared_office365` → API `office365`, origem `Embedded`

## Dados usados

Colunas lidas nas expressões, por ação de origem:

- **(sem origem)**: `area_html`, `linhas`, `para`
- **Classificar_linhas**: `mes`
- **Executar_envio**: `status`
- **Grupos_unicos**: `area_chave`, `email`
- **Ler_REPORT_EMAIL**: `AREA`, `CLASSIFICAÇÃO`, `DATA DE MONTAGEM 2`, `DESCRIÇÃO`, `EMAIL DO ENVIO `, `FECHAMENTO`, `METRAGEM (ml)`, `N° OS`, `RECORRÊNCIA`, `SOLICITANTE`, `STATUS`, `STATUS COORDENAÇÃO`, `TAG`, `TIPO DE ANDAIME`, `VALOR (R$)`, `VIGÊNCIA`
- **Linhas_com_numero_invalido**: `os_html`, `rec_html`, `rec_ok`, `rec_txt`, `tag_html`, `valor_html`, `valor_ok`, `valor_txt`
- **Linhas_da_area_nao_enviada**: `status_sit`
- **Linhas_de_outro_fechamento**: `fech`, `mes`, `os_html`, `tag_html`
- **Linhas_do_fechamento**: `classif_sit`
- **Linhas_do_grupo**: `area_html`, `data_montagem`, `descricao`, `metragem`, `os_html`, `recorrencia`, `solicitante`, `status`, `tag_html`, `tipo`, `valor`, `vigencia`
- **Linhas_elegiveis**: `classif_sit`, `email`, `email_vazio`, `numero_invalido`, `status_sit`
- **Linhas_marcadas_ENVIAR**: `classif_sit`, `email`, `email_vazio`
- **Linhas_nao_enviadas**: `area_chave`
- **Linhas_para_envio**: `area_chave`, `email`
- **Linhas_que_precisam_de_acao**: `area_html`, `classif_html`, `classif_sit`, `email`, `email_html`, `email_vazio`, `os_html`, `status_coord_html`, `status_sit`, `tag_html`
- **Listar_acoes_com_falha**: `name`
- **Normalizar_linhas**: `fech`, `fech_pad`, `rec_txt`, `valor_txt`
- **Partes_dos_emails**: `parte`
- **Partes_invalidas**: `email`
- **Sem_analise_da_area**: `os_html`, `tag_html`
- **Separar_fechamento**: `f_dd`, `f_dig`, `f_mascara`, `f_mo`, `f_tracos`, `f_y`, `f_z`
- **Validar_formatos**: `classif`, `email`, `fech`, `fech_iso_ok`, `fech_serie_ok`, `rec_ok`, `rec_txt`, `status_coord`, `valor_ok`, `valor_txt`
