# 02 — Rotinas de operação

Última atualização: 05/12/2026 · Fontes: `CLAUDE.md` (observações técnicas, 6k, 6n, 6o), `decisoes/plano-publicacao.md`, `handoff/certificados.md` (seção 5), `qualidade/README.md`, memória do usuário.

Voltar ao [índice](README.md) · Anterior: [01](01-arquitetura-e-fontes.md) · Próximo: [03 — Como manter](03-como-manter.md)

Rotinas de quem **usa e alimenta** o relatório. Mudanças de modelo ou visual estão em [03](03-como-manter.md).

---

## 1. Atualizar os dados no Desktop

1. Feche qualquer janela do Power BI Desktop e abra `pbip-dual/Central de Balanças.pbip`.
2. **Página Inicial › Atualizar.** Na primeira vez em cada máquina, o Desktop pede login **Conta organizacional** para cada site: CentralBalancasEmpX (planilha), RelatoriosEAM (eAM) e TIMEPLAN (certificados). Nível de privacidade: Organizacional.
3. Erros esperados e o que fazer:

| Erro | Causa provável | Ação |
|---|---|---|
| `ColunasObrigatorias` | Cabeçalho renomeado ou apagado na planilha, no relatório do Orbit ou na pasta de certificados | Corrigir a fonte (não o modelo). Antes, rodar `qualidade-drift` para ver o que mudou |
| `ColunaParentAsset` | Nenhum peso ativo tem `Parent Asset` | Conferir a aba `PESOS - GERAL` |
| Erro na aba de áreas | Existem as duas abas `Dim_Area_Diretoria` e `ÁREAS E DIRETORIAS` | Deixar só uma |
| `FeriadoRepetido` | Data repetida em `Dim_Feriado` | Corrigir a lista (seção 7) |
| Credencial inválida no Orbit | Credencial gravada em nível errado ou consultas pendentes reaplicadas | Ver [03, armadilhas](03-como-manter.md#5-armadilhas-conhecidas); apagar só a credencial do site e informar de novo |
| Dependência circular | Coluna DAX nova lendo tabela que depende dela | Chamar o `especialista-dados`; voltar o backup |

4. **Nunca deixe alterações pendentes no Power Query.** Se abriu o editor, saia por "Fechar e aplicar" ou "Descartar". Pendências viram `unappliedChanges.json` e o Desktop as reaplica ao abrir (causa do erro do Orbit em 27/11).
5. Antes de **salvar**: o Desktop grava o estado dos segmentadores e a página ativa. Deixe a Início ativa, Horizonte = 12, Período conforme decidido, Visão = Planejado, parâmetros 1 / 7 / 0 e, na Programação, clique em Hoje. Caso contrário o próximo `gerar_pagina.py` (ou o leitor) verá outro estado.

## 2. Atualizar no Serviço

**Ainda não publicado** (etapa 7). Quando publicar, siga `decisoes/plano-publicacao.md` com estas correções, porque ele foi escrito em 26/10 para o `testepbip` com um só site:
- São **3 credenciais OAuth2** (CentralBalancasEmpX, RelatoriosEAM, TIMEPLAN). Se o teste de conexão falhar, marcar "Ignorar teste de conexão" (sugestão do kit de certificados, não testada).
- As fontes são estáticas (URLs literais) para o Serviço aceitar a atualização agendada; não troque por URL montada com parâmetros.
- Fuso: `TODAY()` no Serviço é UTC. A correção UTC−3 (plano D8) não foi aplicada; até lá, não agendar entre 21h e 24h.
- `Atividade_Ocorrencia`, `Param_Periodo`, `Param_Semana` e `Dim_Calendario` só se recalculam na atualização: o modelo precisa atualizar pelo menos a cada poucos dias.
- Quatro falhas seguidas desligam o agendamento; dois meses sem acesso pausam (plano, D7).

## 3. Conferir números

Regra do projeto: **todo número de referência vem de uma réplica em Python com data de referência explícita** e só vale depois de conferido no Desktop.

Opções, da mais simples à mais completa:
1. **Réplica pontual** do assunto (scripts `replica*.py` em `_backup/<data>-<assunto>/preparado/`). Ajuste no topo os caminhos da planilha, da pasta `basesorbit/` e da pasta sincronizada de certificados; rode com `python -I`.

| Assunto | Script |
|---|---|
| WO cancelada no Planejado (Horizonte, Programação) | `_backup/2026-12-03-wo-cancelada/preparado/replica.py` |
| Feriados e capacidade | `_backup/2026-12-03-feriados/preparado/replica.py` |
| Dicas das WOs | `_backup/2026-12-02-dicas-wo-modelo/preparado/replica.py` |
| Certificados (página) | `_backup/2026-12-04-certificados-pagina-modelo/preparado/replica_pagina.py` (saída de 04/12 ao lado) |
| Certificados (validade auxiliar) | `_backup/2026-12-04-certificados-period/preparado/replica_period.py` |
| Próxima WO dos certificados | `_backup/2026-12-05-prox-wo/preparado/replica_wo.py` |

2. **Squad de qualidade** (agentes do Claude Code): `qualidade-lider` orquestra `qualidade-drift → qualidade-perfilador → qualidade-regras → qualidade-reconciliador` e devolve um semáforo em `qualidade/relatorios/`. Rodar quando a planilha mudar, antes de atualizar e antes de publicar. Pedido: "use o qualidade-lider para rodar a rodada de hoje".
3. **No Desktop:** tabela temporária (não salvar) com a medida e as colunas do esperado; ou `especialista-qa` para montar o roteiro (exemplo: `checklists/qa-desktop-2026-10-29.md`).

Se não bater: confira a data de referência, se a planilha ou a extração do eAM é mais nova que a da réplica e se há certificados novos na pasta.

Atenção: `_backup/` está no `.gitignore`. As réplicas e os scripts de aplicação **não estão no GitHub**; copie a pasta `_backup/` junto com o projeto.

## 4. Data de referência

- `[Data de Referência]` = hoje (`TODAY()`), salvo quando há data escolhida em `Param_Data_Referencia[Data]`.
- Para reproduzir um dia (ex.: 03/12/2026 da referência do Horizonte), selecione a data num segmentador **temporário** de `Param_Data_Referencia` e **apague-o antes de salvar**. Nenhuma página publicada deve ter esse segmentador.
- O "hoje" das consultas M (`Atividade_Ocorrencia`, regra da WO cancelada) é a data da **atualização**, não a `[Data de Referência]`.

## 5. Quando a planilha de controle muda

| Mudança | Efeito no BI | O que fazer |
|---|---|---|
| Calibração nova lançada (ÚLT./PRÓX. CALIBRAÇÃO) | Situação muda; o certificado vira "pendente de arquivar" | Subir o PDF (seção 6) |
| Manutenível = 0 | Ativo sai de tudo; certificado dele vira "TAG fora do cadastro" | Esperado |
| Ativo novo | Entra na árvore e nos totais | Conferir Asset Number único; se for peso, `Parent Asset` e `Asset Route` |
| Coluna renomeada ou removida | Atualização para (`ColunasObrigatorias`) | `qualidade-drift` antes; corrigir a planilha |
| Área nova | Precisa existir na aba de áreas com a Diretoria | Incluir na aba `ÁREAS E DIRETORIAS` |
| Rota (Asset Route) alterada | Rota muda na árvore; certificados com a TAG velha ficam fora | Usar a TAG nova nos certificados |
| Coluna `Manutenível` sumiu | Todos contam como manuteníveis; aviso aparece | Recolocar a coluna |

Planilhas locais na raiz e em `basesorbit/` são cópias para análise; o modelo só lê o SharePoint. Ao rodar réplicas, baixe a versão do dia.

## 6. Subir um certificado

Procedimento completo em [certificados.md, seção 5](certificados.md#5-operação-para-quem-mantém-os-dados). Resumo:
1. Só certificado **aprovado**.
2. Salvar em `Certificados/<ÁREA>/<BALANÇAS ou PESOS-PADRÃO>/<ano>/` (3º nível; fora dele o arquivo não aparece).
3. Preencher as colunas: `TAGs` (balança = Asset Number; pesos = TAG da rota `AR-...`; várias separadas por `;`), `DataCalibracao`, `NumeroCertificado`, `TipoDocumento`.
4. Atualizar o Power BI. Conferir a faixa de Conferência ("arquivos para completar", "TAGs fora do cadastro", "pendentes de arquivar").

## 7. Feriados e pontes

- Tabela `Dim_Feriado`: M estático (`#table`) com 31 linhas até 31/12/2027, transcritas de `basesorbit/Calendario_EmpresaX_2027.pdf` + decisões do usuário (03/12): 24/12 e 31/12 sem expediente, Carnaval seg/ter sem expediente, Quarta-feira de Cinzas dia inteiro, 07/12/2026 ponte e 08/12/2026 feriado.
- **Para 2028 (ou correção):** editar a lista em `_backup/2026-12-03-feriados/preparado/feriados.py` e reaplicar com `aplica.py` (Desktop fechado, `--simular` primeiro), ou editar o passo `Origem` da consulta no TMDL. Colunas: `Data`, `Descricao`, `Tipo` (Feriado / Ponte / Meio expediente), `FatorCapacidade` (0 ou 0,5).
- **Alternativa preparada:** virar aba da planilha trocando só o passo `Origem` (mesmas 4 colunas).
- O modelo **não move** ocorrência que cai em feriado (20 no Planejado de 52 semanas em 03/12); quem move é o planejador no eAM.

## 8. WOs e relatórios do Orbit

- Arquivos lidos (pasta `SOA-PROD/EAM` do RelatoriosEAM): `quasar_atividades_contratada_c_cs_calib.xlsx` (atividades), `WOs_contratada_c_cs_calib.xlsx` (WOs, ~22 MB) e `activitiesroutings_cscalib.xlsx` (Routing). **Não troque os nomes nem o layout:** a trava `ColunasObrigatorias` para a atualização.
- O relatório novo de WOs por recurso ("Work Order Operation Resources - New") foi **avaliado e descartado** em 25/11 (quebraria `WOs_Base`). Análise em `qualidade/wo-cs-calib-novo-2026-11-25.md`.
- Rotina do eAM que é **normal** e não deve virar alerta: mudar a data (Sched) e o departamento das WOs.
- O que o BI mostra a partir das WOs: Planejado, "a lançar", reagendada (data fora da grade), cancelada sem substituta (sai do Planejado), atrasada (Sched antes da referência), cobertura de WO.
- Ainda não existe WO **concluída** nos dados (só Released e Cancelled). O último serviço é estimado; a validade pelo último serviço real nos certificados espera essa informação.
- `[Data da Extração eAM]` (rodapé do Horizonte) mostra a data do relatório lido: se estiver velha, o relatório do Orbit não foi regerado.
