# [REFINARIA 02] COBRANÇA DE ANDAIME Contratada-C v2 - LEMBRETE

> Documento gerado por `ferramentas/flowdoc.py`. Não edite à mão: gere de novo quando o fluxo mudar.

## Gatilho

- **Recorrencia_mensal** — recorrência: a cada 1 Month; início `2026-12-09T16:00:00`; fuso `E. South America Standard Time`.

## Diagrama

```mermaid
flowchart TD
  g(["Recorrencia mensal"])
  n1["Configuracao"]
  n2["Parametros da execucao"]
  n3["Iniciar linhas por area html"]
  subgraph n4["Executar lembrete (Scope)"]
    n5["Ler REPORT EMAIL"]
    n6["Colunas ausentes"]
    subgraph n7["Faltam colunas (If)"]
      subgraph n7r0["sim"]
        n8["Nomes das colunas ausentes"]
        n9["Montar aviso de colunas"]
        n10["Avisar colunas ausentes"]
        n11["Encerrar por colunas ausentes"]
      end
    end
    n12["Normalizar linhas"]
    n13["Separar fechamento"]
    n14["Validar formatos"]
    n15["Classificar linhas"]
    n16["Linhas do fechamento"]
    subgraph n17["Copia foi feita (If)"]
      subgraph n17r0["sim"]
        n18["Linhas elegiveis"]
        n19["Linhas sem analise"]
        n20["Linhas marcadas ENVIAR"]
        n21["Emails das linhas ENVIAR"]
        n22["Emails unicos"]
        n23["Separar partes dos emails"]
        n24["Partes dos emails"]
        n25["Partes invalidas"]
        n26["Emails invalidos"]
        n27["Linhas ENVIAR sem email valido"]
        n28["Linhas com status fora da lista"]
        n29["Identificar status fora da lista"]
        subgraph n30["Ha pendencia (If)"]
          subgraph n30r0["sim"]
            n31["Areas elegiveis"]
            n32["Areas unicas"]
            subgraph n33["Para cada area (Foreach)"]
              n34["Linhas da area"]
              n35["Sem analise da area"]
              n36["ENVIAR da area"]
              n37["NAO ENVIAR da area"]
              n38["Identificar sem analise da area"]
              n39["Guardar linha da area"]
            end
            n40["Grupos sem email valido"]
            n41["Grupos sem email unicos"]
            n42["Chaves sem email"]
            n43["Texto das chaves"]
            n44["Frases sem email"]
            n45["Montar lembrete"]
            n46["Enviar lembrete"]
          end
        end
      end
      subgraph n17r1["não"]
        n47["Montar aviso de copia"]
        n48["Enviar aviso de copia"]
      end
    end
  end
  subgraph n49["Tratar falha (Scope)"]
    n50["Listar acoes com falha"]
    n51["Nomes das acoes com falha"]
    n52["Montar aviso de falha"]
    n53["Avisar dono da falha"]
    n54["Encerrar como falha"]
  end
  g --> n1
  n1 --> n2
  n2 --> n3
  n5 --> n6
  n8 --> n9
  n9 --> n10
  n10 -->|"Succeeded,Failed,TimedOut"| n11
  n6 --> n7
  n7 --> n12
  n12 --> n13
  n13 --> n14
  n14 --> n15
  n15 --> n16
  n18 --> n19
  n19 --> n20
  n20 --> n21
  n21 --> n22
  n22 --> n23
  n23 --> n24
  n24 --> n25
  n25 --> n26
  n26 --> n27
  n27 --> n28
  n28 --> n29
  n31 --> n32
  n34 --> n35
  n35 --> n36
  n36 --> n37
  n37 --> n38
  n38 --> n39
  n32 --> n33
  n33 --> n40
  n40 --> n41
  n41 --> n42
  n42 --> n43
  n43 --> n44
  n44 --> n45
  n45 --> n46
  n29 --> n30
  n47 --> n48
  n16 --> n17
  n3 --> n4
  n50 --> n51
  n51 --> n52
  n52 --> n53
  n53 -->|"Succeeded,Failed,TimedOut"| n54
  n4 -->|"Failed,TimedOut"| n49
```

## Ações

Total: 54. Profundidade máxima: 5.

| Ação | Onde | Tipo / operação | Depende de |
|---|---|---|---|
| Configuracao | raiz | Compose | — |
| Parametros_da_execucao | raiz | Compose | Configuracao (Succeeded) |
| Iniciar_linhas_por_area_html | raiz | InitializeVariable | Parametros_da_execucao (Succeeded) |
| Executar_lembrete | raiz | Scope | Iniciar_linhas_por_area_html (Succeeded) |
| Ler_REPORT_EMAIL | Executar_lembrete | excelonlinebusiness · GetItems | — |
| Colunas_ausentes | Executar_lembrete | Query | Ler_REPORT_EMAIL (Succeeded) |
| Faltam_colunas | Executar_lembrete | If | Colunas_ausentes (Succeeded) |
| Nomes_das_colunas_ausentes | Executar_lembrete > Faltam_colunas | Select | — |
| Montar_aviso_de_colunas | Executar_lembrete > Faltam_colunas | Compose | Nomes_das_colunas_ausentes (Succeeded) |
| Avisar_colunas_ausentes | Executar_lembrete > Faltam_colunas | office365 · SendEmailV2 | Montar_aviso_de_colunas (Succeeded) |
| Encerrar_por_colunas_ausentes | Executar_lembrete > Faltam_colunas | Terminate | Avisar_colunas_ausentes (Succeeded/Failed/TimedOut) |
| Normalizar_linhas | Executar_lembrete | Select | Faltam_colunas (Succeeded) |
| Separar_fechamento | Executar_lembrete | Select | Normalizar_linhas (Succeeded) |
| Validar_formatos | Executar_lembrete | Select | Separar_fechamento (Succeeded) |
| Classificar_linhas | Executar_lembrete | Select | Validar_formatos (Succeeded) |
| Linhas_do_fechamento | Executar_lembrete | Query | Classificar_linhas (Succeeded) |
| Copia_foi_feita | Executar_lembrete | If | Linhas_do_fechamento (Succeeded) |
| Linhas_elegiveis | Executar_lembrete > Copia_foi_feita | Query | — |
| Linhas_sem_analise | Executar_lembrete > Copia_foi_feita | Query | Linhas_elegiveis (Succeeded) |
| Linhas_marcadas_ENVIAR | Executar_lembrete > Copia_foi_feita | Query | Linhas_sem_analise (Succeeded) |
| Emails_das_linhas_ENVIAR | Executar_lembrete > Copia_foi_feita | Select | Linhas_marcadas_ENVIAR (Succeeded) |
| Emails_unicos | Executar_lembrete > Copia_foi_feita | Compose | Emails_das_linhas_ENVIAR (Succeeded) |
| Separar_partes_dos_emails | Executar_lembrete > Copia_foi_feita | Select | Emails_unicos (Succeeded) |
| Partes_dos_emails | Executar_lembrete > Copia_foi_feita | Select | Separar_partes_dos_emails (Succeeded) |
| Partes_invalidas | Executar_lembrete > Copia_foi_feita | Query | Partes_dos_emails (Succeeded) |
| Emails_invalidos | Executar_lembrete > Copia_foi_feita | Select | Partes_invalidas (Succeeded) |
| Linhas_ENVIAR_sem_email_valido | Executar_lembrete > Copia_foi_feita | Query | Emails_invalidos (Succeeded) |
| Linhas_com_status_fora_da_lista | Executar_lembrete > Copia_foi_feita | Query | Linhas_ENVIAR_sem_email_valido (Succeeded) |
| Identificar_status_fora_da_lista | Executar_lembrete > Copia_foi_feita | Select | Linhas_com_status_fora_da_lista (Succeeded) |
| Ha_pendencia | Executar_lembrete > Copia_foi_feita | If | Identificar_status_fora_da_lista (Succeeded) |
| Areas_elegiveis | Executar_lembrete > Copia_foi_feita > Ha_pendencia | Select | — |
| Areas_unicas | Executar_lembrete > Copia_foi_feita > Ha_pendencia | Compose | Areas_elegiveis (Succeeded) |
| Para_cada_area | Executar_lembrete > Copia_foi_feita > Ha_pendencia | Foreach | Areas_unicas (Succeeded) |
| Linhas_da_area | Executar_lembrete > Copia_foi_feita > Ha_pendencia > Para_cada_area | Query | — |
| Sem_analise_da_area | Executar_lembrete > Copia_foi_feita > Ha_pendencia > Para_cada_area | Query | Linhas_da_area (Succeeded) |
| ENVIAR_da_area | Executar_lembrete > Copia_foi_feita > Ha_pendencia > Para_cada_area | Query | Sem_analise_da_area (Succeeded) |
| NAO_ENVIAR_da_area | Executar_lembrete > Copia_foi_feita > Ha_pendencia > Para_cada_area | Query | ENVIAR_da_area (Succeeded) |
| Identificar_sem_analise_da_area | Executar_lembrete > Copia_foi_feita > Ha_pendencia > Para_cada_area | Select | NAO_ENVIAR_da_area (Succeeded) |
| Guardar_linha_da_area | Executar_lembrete > Copia_foi_feita > Ha_pendencia > Para_cada_area | AppendToStringVariable | Identificar_sem_analise_da_area (Succeeded) |
| Grupos_sem_email_valido | Executar_lembrete > Copia_foi_feita > Ha_pendencia | Select | Para_cada_area (Succeeded) |
| Grupos_sem_email_unicos | Executar_lembrete > Copia_foi_feita > Ha_pendencia | Compose | Grupos_sem_email_valido (Succeeded) |
| Chaves_sem_email | Executar_lembrete > Copia_foi_feita > Ha_pendencia | Select | Grupos_sem_email_unicos (Succeeded) |
| Texto_das_chaves | Executar_lembrete > Copia_foi_feita > Ha_pendencia | Compose | Chaves_sem_email (Succeeded) |
| Frases_sem_email | Executar_lembrete > Copia_foi_feita > Ha_pendencia | Select | Texto_das_chaves (Succeeded) |
| Montar_lembrete | Executar_lembrete > Copia_foi_feita > Ha_pendencia | Compose | Frases_sem_email (Succeeded) |
| Enviar_lembrete | Executar_lembrete > Copia_foi_feita > Ha_pendencia | office365 · SendEmailV2 | Montar_lembrete (Succeeded) |
| Montar_aviso_de_copia | Executar_lembrete > Copia_foi_feita | Compose | — |
| Enviar_aviso_de_copia | Executar_lembrete > Copia_foi_feita | office365 · SendEmailV2 | Montar_aviso_de_copia (Succeeded) |
| Tratar_falha | raiz | Scope | Executar_lembrete (Failed/TimedOut) |
| Listar_acoes_com_falha | Tratar_falha | Query | — |
| Nomes_das_acoes_com_falha | Tratar_falha | Select | Listar_acoes_com_falha (Succeeded) |
| Montar_aviso_de_falha | Tratar_falha | Compose | Nomes_das_acoes_com_falha (Succeeded) |
| Avisar_dono_da_falha | Tratar_falha | office365 · SendEmailV2 | Montar_aviso_de_falha (Succeeded) |
| Encerrar_como_falha | Tratar_falha | Terminate | Avisar_dono_da_falha (Succeeded/Failed/TimedOut) |

## Conexões

- `shared_excelonlinebusiness-1` → API `excelonlinebusiness`, origem `Embedded`
- `shared_office365` → API `office365`, origem `Embedded`

## Dados usados

Colunas lidas nas expressões, por ação de origem:

- **Classificar_linhas**: `mes`
- **Executar_lembrete**: `status`
- **Grupos_sem_email_unicos**: `area_chave`, `email_bruto`
- **Ler_REPORT_EMAIL**: `AREA`, `CLASSIFICAÇÃO`, `DATA DE MONTAGEM 2`, `DESCRIÇÃO`, `EMAIL DO ENVIO `, `FECHAMENTO`, `METRAGEM (ml)`, `N° OS`, `RECORRÊNCIA`, `SOLICITANTE`, `STATUS`, `STATUS COORDENAÇÃO`, `TAG`, `TIPO DE ANDAIME`, `VALOR (R$)`, `VIGÊNCIA`
- **Linhas_ENVIAR_sem_email_valido**: `area_chave`, `email_bruto`
- **Linhas_com_status_fora_da_lista**: `os_html`, `status_coord_html`, `tag_html`
- **Linhas_da_area**: `status_sit`
- **Linhas_do_fechamento**: `classif_sit`
- **Linhas_elegiveis**: `area_chave`, `status_sit`
- **Linhas_marcadas_ENVIAR**: `email`, `email_vazio`
- **Listar_acoes_com_falha**: `name`
- **Normalizar_linhas**: `fech`, `fech_pad`, `rec_txt`, `valor_txt`
- **Partes_dos_emails**: `parte`
- **Partes_invalidas**: `email`
- **Sem_analise_da_area**: `os_html`, `tag_html`
- **Separar_fechamento**: `f_dd`, `f_dig`, `f_mascara`, `f_mo`, `f_tracos`, `f_y`, `f_z`
- **Validar_formatos**: `classif`, `email`, `fech`, `fech_iso_ok`, `fech_serie_ok`, `rec_ok`, `rec_txt`, `status_coord`, `valor_ok`, `valor_txt`
