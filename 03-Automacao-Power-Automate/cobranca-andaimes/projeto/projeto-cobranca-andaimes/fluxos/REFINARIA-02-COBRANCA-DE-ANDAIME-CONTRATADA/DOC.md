# [REFINARIA 02] COBRANÇA DE ANDAIME Contratada-C

> Documento gerado por `ferramentas/flowdoc.py`. Não edite à mão: gere de novo quando o fluxo mudar.

## Gatilho

- **Recurrence** — recorrência: a cada 1 Month; início `2026-07-10T11:30:00.000Z`; fuso `E. South America Standard Time`.

## Diagrama

```mermaid
flowchart TD
  g(["Recurrence"])
  n1["Listar linhas presentes em uma tabela"]
  n2["Selecionar (dados completos)"]
  subgraph n3["For each 2 (Foreach)"]
    n4["Matriz do filtro"]
    n6["Criar Tabela HTML"]
    n7["Compor"]
    n5["Obter itens"]
    subgraph n8["For each (Foreach)"]
      n9["Enviar um email de uma caixa de correio compartilhada (V2)"]
    end
  end
  n11["Selecionar Áreas"]
  n10["Compose (Áreas Únicas)"]
  g --> n1
  n1 --> n2
  n5 --> n4
  n4 --> n6
  n6 --> n7
  n7 --> n8
  n10 --> n3
  n2 --> n11
  n11 --> n10
```

## Ações

Total: 11. Profundidade máxima: 3.

| Ação | Onde | Tipo / operação | Depende de |
|---|---|---|---|
| Listar_linhas_presentes_em_uma_tabela | raiz | excelonlinebusiness · GetItems | — |
| Selecionar_(dados_completos) | raiz | Select | Listar_linhas_presentes_em_uma_tabela (Succeeded) |
| For_each_2 | raiz | Foreach | Compose_(Áreas_Únicas) (Succeeded) |
| Matriz_do_filtro | For_each_2 | Query | Obter_itens (Succeeded) |
| Criar_Tabela_HTML | For_each_2 | Table | Matriz_do_filtro (Succeeded) |
| Compor | For_each_2 | Compose | Criar_Tabela_HTML (Succeeded) |
| Obter_itens | For_each_2 | sharepointonline · GetItems | — |
| For_each | For_each_2 | Foreach | Compor (Succeeded) |
| Enviar_um_email_de_uma_caixa_de_correio_compartilhada_(V2) | For_each_2 > For_each | office365 · SharedMailboxSendEmailV2 | — |
| Selecionar_Áreas | raiz | Select | Selecionar_(dados_completos) (Succeeded) |
| Compose_(Áreas_Únicas) | raiz | Compose | Selecionar_Áreas (Succeeded) |

## Conexões

- `shared_excelonlinebusiness-1` → API `excelonlinebusiness`, origem `Embedded`
- `shared_sharepointonline` → API `sharepointonline`, origem `Embedded`
- `shared_office365` → API `office365`, origem `Embedded`

## Dados usados

Colunas lidas nas expressões, por ação de origem:

- **Compose_(Áreas_Únicas)**: `AREA`
- **Listar_linhas_presentes_em_uma_tabela**: `AREA`, `DATA DE MONTAGEM 2`, `DESCRIÇÃO`, `METRAGEM (ml)`, `RECORRÊNCIA`, `SOLICITANTE`, `STATUS`, `TAG`, `TIPO DE ANDAIME`, `VALOR (R$)`, `VIGÊNCIA`
- **Obter_itens**: `AREA`, `E- MAIL GR_x00`, `E-MAIL GR JR`
- **Selecionar_(dados_completos)**: `Área`
