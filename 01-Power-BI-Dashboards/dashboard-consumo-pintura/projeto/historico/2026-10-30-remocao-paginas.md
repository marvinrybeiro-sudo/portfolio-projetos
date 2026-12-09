# 2026-10-30 - Remoção de páginas do PBIP

Decisão do usuário: Visão geral aprovada; relatório de página única.
- Backup: `_backup/2026-10-30-remover-paginas/` (pasta Report completa).
- Removidas: `detail` (Itens por OS), `audit` (Conferência), `native` (Visão nativa, oculta).
- `pages.json`: pageOrder = [overview], activePageName = overview.
- `overview` renomeada de "Consumo Pintura EmpresaX" para "Visão geral". Visuais da página intocados.
- Sem referências a páginas removidas (pageNavigation, drillthrough, bookmarks). `deneb/gerar_pagina.py` ainda não existe.
- Desktop fechado na gravação; JSON válidos; maior caminho do PBIP conferido (< 260).
- Consequência: a Conferência (sinalização de executado fora do cabeçalho) deixa de existir no relatório.
