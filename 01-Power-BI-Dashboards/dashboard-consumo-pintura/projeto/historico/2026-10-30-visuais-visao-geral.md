# 30/10/2026 — Visuais da Visão geral gravados no PBIP (protótipo aprovado)

Responsável: `especialista-relatorio`. Entrada: protótipo `prototipos/visao-geral/` aprovado pelo usuário + `deneb/contrato-dados-visao-geral.md` (48 medidas novas). Usuário reclamou que os visuais do PBIP ainda não tinham mudado.

## O que foi feito
- Desktop fechado (conferido); backup do `.Report` em `_backup/2026-10-30-visuais/` (23 arquivos).
- Criados `deneb/gerar_pagina.py` (adaptado de `referencia-gerador/`), 6 specs `deneb/*.json`, `deneb/PintorAnimado.svg`, `deneb/README.md`, testes `deneb/testes/`.
- `python -I deneb/gerar_pagina.py` regravou a página `overview`: saíram os 14 visuais antigos; entraram 12: assinatura, traço, descritor, pintor (imagem SVG), segmentador Área, botão Limpar filtros, frase-resumo (Deneb), 4 cartões KPI (Deneb), colunas mensais (Deneb), barras por área (Deneb), tabela 10 maiores (Deneb), rodapé (Deneb). Fundo da página `#F3F7F9`; tema `EmpresaXTheme` mantido. `report.json`: acrescentados o GUID do Deneb em `publicCustomVisuals` e os recursos `EmpresaXLogo.png` e `PintorAnimado.svg`.
- Decisões D-1 a D-4 do agente de dados adotadas; no protótipo só foi removida a frase "detalhe completo na página de detalhe" (D-3).
- Conferências: 12 `visual.json`, `page.json`, `pages.json`, `report.json` e `version.json` validados contra os schemas publicados (visualContainer 2.10.0 + visualConfiguration 2.5.0, page 2.1.0, report 3.3.0); 48 campos usados existem no TMDL (0 inexistentes); maior caminho do relatório 168 caracteres; diff contra o backup só em `page.json`, `report.json`, visuais da página e 2 recursos novos.
- Renderização com `vl-convert` e dados reais (estado padrão, área Asset Integrity, mês jan/2026, quadros 0 e 350 ms): `capturas/visao-geral-deneb/`.

## Não conferido (precisa do Desktop)
Tudo o que é comportamento do Deneb e do Power BI: instalação do visual Deneb, cruzamento de filtros, `__selected__`, tooltips, entrada animada, SVG animado no visual Imagem, botão Limpar (sem indicador), medidas novas (ainda não validadas no Desktop, conforme o contrato), altura do segmentador Área, alinhamento do descritor.

## Cortes por redundância (mantidos do protótipo)
Cartão de fechamentos, gráfico "OS por área", tabela-resumo de 1 célula, faixa azul antiga, filtro Tag, rótulos em caixa de cor, legenda das colunas, coluna Área da tabela com área filtrada, menu e título de página, sparklines, valor total informado, acumulado vs média, "equivale a X% da média", e agora o segmentador Mês (D-1) e a frase de "página de detalhe" (D-3). Na frase-resumo/rodapé: "dia de corte e dono da planilha: a confirmar" saiu do rodapé (consta da medida do contrato).
