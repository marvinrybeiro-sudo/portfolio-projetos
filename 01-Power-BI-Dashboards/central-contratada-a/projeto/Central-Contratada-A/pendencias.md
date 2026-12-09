# Pendências — Central Contratada-A

> Uma linha por pendência, **com dono e data**. Concluída: mova para a seção "Concluídas" com a data (não apague). O `CLAUDE.md` só aponta para este arquivo.

## Abertas

| # | Pendência | Dono | Desde | Bloqueia | Estado |
|---|---|---|---|---|---|
| 1 | Aprovar o `dashboard-brief` | {usuário} | 29/11/2026 | etapa 2 | aberta |
| 2 | Confirmar com a TI a política de visuais do AppSource (Deneb) e a licença | {usuário → TI} | 29/11/2026 | etapa 7 | aberta |
| 3 | Confirmar as premissas do modelo P1–P7 e A1 (`templates/measures-catalog-tmpl.md` › Premissas). Recomendação: manter todas; P4 = média | usuário | 29/11/2026 | gate da etapa 3 | aberta |
| 4 | Informar o site e a pasta do SharePoint (A8). Depois, preencher `SharePoint_Site`/`SharePoint_Pasta`, mudar `Origem_Fonte` para `SharePoint` e atualizar | usuário → `especialista-dados` | 29/11/2026 | etapa 7 | aberta |
| 6 | Cadastrar `Equipamentos` do Hidrojato (HJ-FER e equipes de HJ-MON). Sem cadastro não há linhas do HJ nem disponibilidade | usuário/contratada | 29/11/2026 | página Hidrojato | aberta |
| 7 | Atualizar `qualidade/config.json` (ainda é o exemplo) com as tabelas e a trava de cabeçalhos da coleta, igual a `templates/data-model-tmpl.md` | `especialista-qa` | 29/11/2026 | squad qualidade | aberta |
| 8 | Justificativas: desenhar a tabela de termos (nuvem de palavras e Pareto) junto com o protótipo, depois de confirmar o tenant/Deneb | `especialista-relatorio` + `especialista-dados` | 29/11/2026 | etapa 5 | aberta |
| 9 | **Hidrojato também sai?** O usuário pediu foco em TV e TT, mas só autorizou tirar o SOI. Impacto de tirar o HJ: ver relatório do `especialista-dados` de 30/11/2026 (`Frentes_Fora` + `"Hidrojato"`, `Fato_HJ`, `Dim_Equipamento`, 3 relacionamentos, 4 medidas; saldo total 86.750.671,93 → 50.345.059,87). Recomendação: tirar, se a v2 for só TV + TT | usuário | 30/11/2026 | escopo v2 | aberta |
| 10 | Cadastrar as tags de **Troca de Tubos** em `Tags` (Frente = Troca de tubos, Área) e lançar `Fech_TT`. Hoje não há nenhuma: a lista e a micro de TT ficam vazias | usuário/contratada | 30/11/2026 | visão por tag (TT) | aberta |
| 11 | Responder T1–T5 da visão por tag (bancada × filhas, variação por tag, custo de TT por tag, quem cadastra tags/Descrição, "último serviço"). Ver `templates/measures-catalog-tmpl.md` › Perguntas da visão por tag | usuário | 30/11/2026 | gate da etapa 3 (v2) | aberta |
| 12 | `prototipos/_comum/gera_dados.py`: tirar o SOI dos contratos e da medição e a chave `soi` (mesma regra R15). Não alterado pelo `especialista-dados` | `especialista-relatorio` | 30/11/2026 | protótipos v2 | aberta |
| 13 | Planilha de coleta: a aba SOI (`Fech_SOI`/`Hist_SOI`), a coluna `HH_Contratadas` e o SOI nas listas continuam em `coleta/gerar_planilha_coleta.py`. O modelo não lê mais; decidir se saem da planilha (recomendação: manter até o usuário confirmar a v2, não quebra nada) | usuário → `especialista-dados` | 30/11/2026 | — | aberta |
| 14 | Registrar a decisão da v2 (sem SOI, foco TV/TT, visão por tag) no brief ou num ADR; o brief rev. 4 ainda diz "o SOI entra no painel" | `especialista-discovery` | 30/11/2026 | etapa 1 | aberta |

## Validar no Desktop

Roteiro da etapa 2/3 (criado em 29/11/2026; **atualizado para a v2 em 30/11/2026**: sem SOI, com a visão por tag). Feche qualquer outro projeto antes. Registre o resultado em `checklists/qa-desktop-2026-11-29.md` (ok / divergente / não conferido).

| # | O que conferir | Etapa | Roteiro |
|---|---|---|---|
| D1 | Abrir `pbi/CentralContratada-A.pbip`. Deve abrir sem erro de TMDL. Se aparecer "propriedade desconhecida" ou erro de sintaxe, anote a mensagem e não salve | 2 | Arquivo › Abrir |
| D2 | Página Inicial › **Atualizar**. Esperado: termina sem erro. Possíveis erros: `ColunasObrigatorias`, `TabelaAusente`, `ChaveDuplicada` ou erro de M. Na primeira vez, nível de privacidade = Organizacional | 2 | — |
| D3 | Exibição de modelo: 10 tabelas visíveis (4 dimensões, 5 fatos e `_Medidas`; `Fato_SOI` não existe mais), 13 relacionamentos 1:N de direção única, sem `LocalDateTable_*`. No Power Query aparecem as consultas sem carga `Frentes_Fora` (lista com SOI) e `Contratos_Fora` (lista com SOI-MON). Arquivo › Opções › Arquivo atual › Carregamento de dados: data/hora automática desmarcada | 2 | — |
| D4 | Exibição de tabela, contagem de linhas: `Dim_Contrato` 6 (sem SOI-MON) · `Dim_Tag` 44 · `Dim_Equipamento` 0 · `Dim_Periodo` 11 (2026-02 a 2026-12, se atualizar até 20/12) · `Fato_Execucao` 42 · `Fato_TT` 0 · `Fato_HJ` 0 · `Fato_Medicao` 52 · `Fato_Metas` 1 | 2 | — |
| D5 | Numa página temporária (**não salvar**), montar uma tabela com `Dim_Contrato[ID_Contrato]` × `[Valor da OC]`, `[Medido Acumulado]`, `[Saldo do Contrato]`, `[% Consumido]`. Comparar com a 1ª tabela da referência vigente (v2). Total: OC 109.897.259,45 · saldo 86.750.671,93; sem linha "(Em branco)" (seria medição do SOI sem contrato) | 3 | `qualidade/referencia-validacao.md` |
| D6 | Mesma tabela com segmentador `Dim_Periodo[Rotulo]` = jun/2026: saldo TV-MON 34.420.489,90; medido acumulado total 12.316.595,04 (P1) | 3 | idem |
| D7 | Cartões (sem filtro): `[Custo Previsto]` 5.204.517,15 · `[Custo Real]` 6.505.678,22 · `[Variação de Custo]` 1.301.161,08 · `[Custo Adicional]` 1.516.363,22 · `[Impacto Contratada-A (h)]` −727,72 · `[Impacto EmpresaX (h)]` 2.426,88 | 3 | idem |
| D8 | Prazo: `[Serviços Atrasados]` 28 · `[Serviços no Prazo]` 8 · `[Serviços Adiantados]` 6 · `[Variação em Dias]` +5,1 · `[Justificativas TV]` 34. Por `Dim_Periodo[Rotulo]` × `[Serviços Concluídos]`/`[Serviços Atrasados]`/`[Custo Adicional]`: conferir com a tabela por fechamento | 3 | idem |
| D9 | Por `Dim_Tag[Area]`: Digestão 23 serviços / adicional 154.390,37; Clarificação 19 / 1.361.972,85 | 3 | idem |
| D10 | Vazios esperados (em branco, não zero): `[Tubos Trocados]`, `[Horas Trabalhadas]`, `[Disponibilidade HJ]`, `[PAS]`, `[Serviços em Aberto]`. Valores cadastrados: `[Meta de Tubos]` = 1.300 sem filtro; `[Aviso de Dados]` vazio | 3 | idem |
| D11 | Trava de cabeçalhos (teste opcional, numa **cópia** da planilha): renomear "Custo real (R$)" na tabela `Execucao` e Atualizar. Esperado: erro `ColunasObrigatorias` citando a coluna. Depois, desfazer | 2 | — |
| D13 | Visão por tag (página temporária, **não salvar**): tabela com `Dim_Tag[Tag]` × `[Serviços Lançados]`, `[Custo Previsto]`, `[Custo Real]`, `[Custo Adicional]`, `[Variação em Dias]`, `[Justificativas]`, `[Último Término Realizado]`, `[Último Fechamento com Lançamento]`. Conferir as 5 tags da tabela "Conferência por tag" da referência v2 (ex.: Z31-EP-012 adicional 945.783,76; Z07-PI-001 8 serviços no prazo). 34 tags com valor; total do adicional 1.516.363,22. Com Fechamento = set/2026, Z31-LV-012 = 161.294,84 | 3 | `qualidade/referencia-validacao.md` |
| D12 | Antes de fechar: apagar a página temporária, "Fechar e aplicar" (nunca deixar alteração pendente no Power Query), salvar e avisar. O `especialista-dados` compara o PBIP com o backup (o Desktop regrava o TMDL ao salvar) | 2 | `metodologia/licoes-tecnicas.md` |

Divergência: rode `python -I qualidade/scripts/reconcilia_coleta.py` e compare. Liste as chaves que diferem antes de mexer em DAX (skill `validacao-numeros`).

## Concluídas

| # | Pendência | Concluída em | Resultado |
|---|---|---|---|
| 5 | HH contratadas do SOI (A3) | 30/11/2026 | Cancelada: o SOI saiu do painel na v2 (usuário); `[Saldo HH]` e a coluna `HH_Contratadas` foram removidos do modelo |
