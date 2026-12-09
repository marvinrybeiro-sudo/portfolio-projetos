# Pendências — Dashboard Consumo Pintura

> Uma linha por pendência, **com dono e data**. Concluída: mova para a seção "Concluídas" com a data (não apague). O `CLAUDE.md` só aponta para este arquivo.

## Abertas

| # | Pendência | Dono | Desde | Bloqueia | Estado |
|---|---|---|---|---|---|
| 1 | Aprovar o `dashboard-brief` | {usuário} | 29/10/2026 | etapa 2 | aberta |
| 5 | Q5/Q9: quem alimenta a planilha e dia de corte do mês (resolvido 30/10/2026: mês adicionado é sempre completo, out/2026 é completo; Q4 resolvida) | usuário | 29/10/2026 | brief (acesso à fonte) | parcial |
| 7 | Q7 (baixa prioridade): dono do número R$ 24 mi / 60 e data de início do contrato; por ora fixo no DAX | usuário | 29/10/2026 | validação do KPI Consumo vs média | aberta |
| 6b | Q8b (baixa prioridade): foco consumo x cobrança não respondido explicitamente; cobrança fora até pedido | usuário | 29/10/2026 | — | aberta |
| 9 | Q13/Q14: prazo e evolução futura | usuário | 29/10/2026 | brief | aberta |
| 10 | Q15 (follow-up): revisar depois a página "native" e as medidas sem uso (decisão atual: não mexer) | usuário | 29/10/2026 | etapa 5 | adiada |
| 11 | Conferir no Desktop (30/10/2026): (a) f_itens_pintura tem 646 linhas = só cabeçalhos, porque o stg filtra STATUS FINANCEIRO (regra mantida); (b) RESOLVIDO: FECHAMENTO já é data real; (c) RESOLVIDO: mojibake do separador e da descrição corrigido no TMDL. Falta: atualizar no Desktop e conferir navegação SharePoint.Contents, trava de cabeçalhos e os cartões de referência. Reformular a página Conferência (checagens de qualidade; ver `historico/2026-10-30-correcoes-modelo.md`) | especialista-dados / especialista-relatorio | 29/10/2026 | etapa 2 | parcial |
| 12 | Chave decidida em 30/10/2026: N° OS completo (com ponto, sem normalizar) + FECHAMENTO; WO e TAG descartados. Linha 2126 corrigida (821). Implementado (sem mudança de código). Em aberto, só perguntas de qualidade: 306 / 306. (linhas 635 e 648) é duplicidade? sufixo "-n" soma na OS-pai? 669-1 PLANTÃO vs 669-2 WO? Ver `historico/2026-10-30-os-pontos-e-sufixos.md`. `qualidade/config.json` ainda marca N° OS como 'ignorar' (ajustar para critica) | usuário | 30/10/2026 | qualidade | parcial |

| 13 | Segmentadores (30/10/2026), premissas a confirmar: P-1 área/TAG não mudam o mês de referência; P-2 período por `d_calendario[Data]` (Entre) ou lista de meses; P-3 TAG com várias no mesmo campo (25 de 257) usada como escrita; D-4 RESOLVIDA 03/11/2026 (`AreaRotulo` em Title Case com siglas; falta só confirmar acento em "Areas Comuns" e "de" minúsculo em "Sistema de Força"/"Time de Correias"). Ver `deneb/contrato-dados-visao-geral.md` seção 5 | usuário | 30/10/2026 | — | parcial |

## Validar no Desktop

| # | O que conferir | Etapa | Roteiro |
|---|---|---|---|
| — | {item gerado por uma etapa} | {n} | `checklists/qa-desktop-tmpl.md` |
| 03/11 | Atualizar: `WOExibicao` (25 vazios, 3 sem apóstrofo), `d_area[AreaRotulo]` e `p_area[AreaRotulo]` (16 rótulos), medidas sem erro; cenários 1 a 8 do contrato com nomes em Title Case | 3 | `deneb/contrato-dados-visao-geral.md` seção 6 |
| 03/11b | Report regravado (#15): segmentador Área e coluna Área da tabela mostram o rótulo ("Asset Integrity"); coluna WO sem apóstrofo e vazia onde a planilha tem "-"/"—"; barras com eixo `p_area[AreaRotulo]` e destaque pelo segmentador; frase, cartões e subtítulo das colunas com o nome como vem do DAX | 5 | `historico/2026-10-30-visuais-segmentadores.md` (adendo 03/11) |

## Concluídas

| # | Pendência | Concluída em | Resultado |
|---|---|---|---|
| 2 | Política de visuais do AppSource (Deneb) e licença | 03/11/2026 | Usuário informou: Deneb liberado. Logo da placa do pintor: usar EMPRESAX (não EmpresaX) |
| 3 | Q1/Q2 decisão e ação | 29/10/2026 | Gestor do contrato vê consumo mensal vs média contratual e decide onde segurar ou liberar novas OS de pintura |
| 4 | Q3 público | 29/10/2026 | Gestor do contrato + equipe de planejamento e controle (quantidade não informada) |
| 5a | Q4 cadência de consulta | 29/10/2026 | Ancorada no fechamento de mês |
| 6 | Q6/Q8 KPIs e metas | 29/10/2026 | Valor Executado (R$), m² executados, Custo por m², Consumo vs média do contrato; sem metas |
| 8 | Q10/Q11 | 29/10/2026 | Por área = coluna ÁREA (16); executado fora do cabeçalho não entra no consumo, só sinalizar na Conferência |
| 9a | Q12 RLS | 29/10/2026 | Sem RLS nesta versão |
| 10a | Q15 | 29/10/2026 | Não mexer agora na página "native" nem nas medidas sem uso |
| 14 | Remover medidas sem uso: `Flag Fechamento Mes Ref`, `Executado Demais Areas Mes Ref`, `Qtd Demais Areas Mes Ref`, `Texto Demais Areas` | 03/11/2026 | Autorizado pelo usuário; grep em SemanticModel, Report, `deneb/`, `prototipos/` sem referências; removidas (backup `_backup/2026-11-03-ajustes-modelo/`) |
| 15 | Gerador e specs com os rótulos do modelo: segmentador Área → `d_area[AreaRotulo]`; tabela WO → `f_os_fechamento[WOExibicao]`, Área → `d_area[AreaRotulo]`; barras → `p_area[AreaRotulo]`; conversão de caixa retirada de `barras-area`, `cartoes-kpi`, `colunas-mes`, `frase-resumo` | 03/11/2026 | Autorizado pelo usuário; backup `_backup/2026-11-03-gerador-rotulos/`; gerador OK (45 campos no TMDL, 14 visuais, caminho 168), 18 JSON válidos nos schemas, 8 cenários renderizados (`capturas/visao-geral-rotulos-pbi/`); **falta conferir no Desktop** |
