# Correções do modelo — 30/10/2026

Backup: `_backup/2026-10-30-modelo/definition/` (cópia de `db_local/BI arquivos/Dashboard Consumo Pintura.SemanticModel/definition`). Desktop fechado na gravação. Fins de linha (CRLF) e UTF-8 sem BOM preservados.

## Decisões do usuário (30/10/2026, "faça o recomendado")
- Chave = N° OS completo (com ponto final, sem normalizar) + FECHAMENTO; WO e TAG descartados como chave.
- Linha 2126 corrigida na planilha (N° OS 821); FECHAMENTO já é data real.
- Só entram linhas com STATUS FINANCEIRO preenchido. Separador do período: " vs ". Medida 'Valor Médio por WO', página "native" e média fixa no DAX: não mexer.
- Atualização 30/10/2026 (usuário: "pode"): medida 'Valor Médio por WO' **removida** de `f_os_fechamento.tmdl` (apontava para `[WOs Distintas]`, inexistente; sem uso no Report nem nas specs Deneb); fica `Custo Médio Executado por WO` em `d_area`. Backup em `_backup/2026-10-30-remover-valor-medio-wo/`. Antes, no mesmo dia: `VAR TopN` renomeada para `QtdTopo` em `Executado Demais Areas Mes Ref` e `Qtd Demais Areas Mes Ref` (backup `_backup/2026-10-30-fix-topn/`).

## O que mudou
1. `expressions.tmdl` / `stg_pintura` (linhas 1-48):
   - `SharePoint.Files(site)` trocado por `SharePoint.Contents(site)` + navegação por segmentos da pasta (`SegmentosPasta` -> `EntrarNaPasta` via `List.Accumulate`); os segmentos saem de `PastaSharePointPintura` menos o prefixo `SiteSharePointPintura` (erro claro se a pasta não começar pelo site ou se um segmento não existir, listando os itens do nível). Parâmetros mantidos.
   - Arquivo único: erro com nome e quantidade encontrada.
   - Trava `ColunasObrigatorias` (as 20 colunas tipadas, nomes conferidos contra a planilha): falta = erro "colunas obrigatorias ausentes: ..." listando as faltantes.
   - `Table.SelectColumns` só das 20 + `LinhaExcel`, antes de tipar; filtro STATUS FINANCEIRO igual (agora por `[#"STATUS FINANCEIRO"]`); chave `ChaveOSMes` inalterada.
2. `tables/f_os_fechamento.tmdl`: linha 87, separador de `Periodo Comparacao Mensal` = " vs " (lixo de codificação removido); linha 280, descrição de `Media Mensal Contrato` = "Média teórica do contrato de R$ 24 milhões ao longo de 60 meses; não varia com filtros." Resto do arquivo idêntico (diff só nessas 2 linhas).
3. Páginas/visuais: não alterados.

## Conferência na planilha local (30/10/2026, mesma regra do stg)
646 linhas com STATUS FINANCEIRO (todas cabeçalho); 646 chaves N° OS+FECHAMENTO distintas; R$ 3.358.918,81 executado; 93.343 m²; R$ 35,98/m²; out/2026 (46296): 78 fechamentos, R$ 369.450,86. Iguais à referência vigente. `f_os_fechamento` e `f_itens_pintura` = 646 linhas cada (f_itens parte do mesmo stg filtrado, então contém só os cabeçalhos).

## Não validado (depende do Desktop)
O M não roda fora do Desktop: conferir (a) navegação "Shared Documents" no SharePoint.Contents, (b) credencial, (c) 646 linhas, (d) cartões.

## Proposta para a página Conferência (para o `especialista-relatorio`; nada gravado)
Trocar cabeçalho x itens por checagens de qualidade. Medidas DAX propostas (dependem do desenho da página):
- `Fechamentos Sem Area` = COUNTROWS(FILTER(f_os_fechamento, ISBLANK([Area])))
- `Fechamentos Sem Metragem` = linhas com MetragemInformada vazia ou 0
- `Fechamentos Executado Zerado` = ExecutadoInformado vazio ou 0
- `OS Com Ponto Final` = linhas com RIGHT([OS],1)="." (informativo; 42 hoje)
- `OS Com Sufixo` = linhas com "-" no OS (21 hoje)
- `Possivel Duplicidade` = grupos por WO, Tag, Area, ExecutadoInformado e MetragemInformada iguais em OS distintas no mesmo mês (par 306 / 306. é o caso conhecido)
- `Executado Fora Cabecalho` (já existe `ExecutadoForaCabecalho`) e `Fechamentos Com Diferenca` (já existe na conciliação)
- `Fechamento Fora do Dia 1` = DAY(DataFechamento)<>1 (confere a convenção de mês)
