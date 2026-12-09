# Central de Balanças (EMPRESAX) — pacote de handoff de 05/12/2026

Este pacote tem tudo o que é preciso para assumir o projeto: usar, atualizar e manter o relatório como o dono anterior fazia.

## Por onde começar (nesta ordem)

1. **Apresentação de handoff:** `apresentacao-handoff.pptx`, nesta pasta. São 43 slides, com notas do orador em cada um. Os PNG de conferência estão em `projeto\handoff\conferencia-apresentacao\`.
2. **Kit escrito:** `projeto\handoff\README.md`. É o índice: visão geral, arquitetura e fontes, um arquivo por página, rotinas, como manter, pendências, mapa de pastas e glossário.
3. **Diário completo:** `projeto\CLAUDE.md`. Registra cada decisão com data, os números de referência e as validações pendentes. É a fonte de verdade.
4. **Regras de trabalho:** `projeto\00-constitution.md` e `projeto\01-guia-mestre.md`.

## O que tem aqui

| Caminho | O que é |
|---|---|
| `projeto\` | Cópia **exata** da pasta de trabalho, com a mesma estrutura e o histórico do git (`.git`). Não mova as subpastas: os scripts (`deneb\gerar_pagina.py` e outros) dependem desses caminhos. |
| `projeto\pbip-dual\` | O relatório Power BI **vigente** (abrir o `.pbip` no Power BI Desktop). |
| `projeto\testepbip\` | Versão anterior, mantida como referência. |
| `projeto\deneb\` | Specs dos visuais Deneb, gerador das páginas e validador. |
| `projeto\prototipos\` | Protótipos HTML aprovados, um por página. |
| `projeto\_backup\` | Backups datados de cada mudança e os scripts `aplica*.py` / `replica*.py`. **Está fora do git:** mantenha esta pasta. |
| `projeto\certificados-sharepoint\` | Passo a passo da pasta de certificados no SharePoint e planilhas de preenchimento. |
| `projeto\design-system-empresax\` | Design system corporativo, com tokens, kit Office e tema Power BI. |
| `projeto\.claude\` | Agentes e skills do Claude Code usados no projeto. |

## Antes de mexer em qualquer coisa

- Trabalhe numa pasta com **caminho curto**: o Power BI Desktop falha acima de 260 caracteres. Use, por exemplo, `C:\Users\usuario\Downloads\CentralBalancas`.
- Peça acesso aos três sites SharePoint: **CentralBalancasEmpX** (planilha de controle), **RelatoriosEAM** (eAM) e **TIMEPLAN** (certificados). Veja `projeto\handoff\01-arquitetura-e-fontes.md`.
- **Regra de ouro:** antes de criar qualquer visual novo, faça um protótipo HTML e aprove-o. Grave as mudanças com o Power BI Desktop **fechado**. Antes de qualquer alteração, faça backup em `_backup\AAAA-MM-DD-...`.
- Pendências abertas, com a área responsável por cada uma: `projeto\handoff\04-pendencias-e-contatos.md`.

## Estado em 05/12/2026

- A página **Certificados** foi gerada, auditada e confirmada no Desktop pelo dono anterior.
- As outras páginas (Início, Visão Operacional, Horizonte de Atividades, Programação semanal e Como usar) foram geradas. Várias mudanças desde 23/11 ainda **não foram conferidas no Desktop**: veja a coluna "Pendente" no `CLAUDE.md` e em `handoff\00-visao-geral.md`.
- A publicação no Serviço / App (etapa 7) ainda não começou.
