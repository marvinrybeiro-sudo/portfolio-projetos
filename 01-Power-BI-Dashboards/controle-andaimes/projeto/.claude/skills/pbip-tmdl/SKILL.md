---
name: pbip-tmdl
description: Como editar um projeto Power BI em formato PBIP (Report em PBIR + SemanticModel em TMDL) direto nos arquivos, sem quebrar o Desktop — estrutura de pastas, regras de sintaxe TMDL, o que o Desktop sobrescreve, backup, unappliedChanges.json, limite de 260 caracteres e checagem antes de abrir. Usar sempre que for criar ou alterar tabela, coluna, medida, relacionamento, parâmetro, página ou visual por arquivo.
---

# PBIP e TMDL — editar por arquivo com segurança

## 1. Estrutura
```
<Projeto>.pbip
<Projeto>.SemanticModel/
  definition/
    model.tmdl            cultura, ordem das tabelas (ref table …)
    relationships.tmdl    todos os relacionamentos
    expressions.tmdl      parâmetros M (Orbit_Site, Pasta…) e consultas sem carga
    tables/<Tabela>.tmdl  colunas, medidas, partition (M ou DAX)
  .pbi/unappliedChanges.json   ⚠ ver 4
<Projeto>.Report/
  definition/
    report.json, pages/pages.json (ordem + activePageName)
    pages/<id>/page.json, pages/<id>/visuals/<id>/visual.json
    bookmarks/
```

## 2. Regras de ouro
1. **Desktop fechado** ao editar arquivos. Ele grava por cima ao salvar.
2. **Backup antes** de cada mudança: `_backup/AAAA-MM-DD-<assunto>/` com cópia só do que vai mudar (tabelas, Report) + um `LEIA-ME` de uma linha.
3. **Nomes curtos** de pasta e arquivo: o Desktop falha com caminho > 260 caracteres.
4. Ids de página/visual **fixos e legíveis** (ex.: `a1c0b2a1ad0e5e1a0001`, visuais `…0101`) — o gerador regrava a página inteira sem mudar ids, e bookmarks/interações continuam válidos.
5. Mudou o modelo → documentar em `templates/data-model-tmpl.md` e no catálogo de medidas.

## 3. Sintaxe TMDL que já quebrou o Desktop
- `///` (descrição) **só** em tabela, coluna e medida. Em relacionamento → erro "A propriedade 'description' é desconhecida". Comentário de relacionamento vai na documentação.
- Indentação com **tab**; expressões multilinha começam na linha seguinte ao `=`, um nível a mais.
- Nome com espaço ou acento: `'Data de Referência'`; medida referenciada como `[Medida]`.
- `formatString` em pt-BR: `#,0.0` (o Desktop aplica a cultura); percentuais `0.0%`.
- Medida em pasta: `displayFolder: Simulação - Capacidade`.
- Tabela DAX: `partition X = calculated` + `source = …`; tabela M: `partition X = m` + `mode: import` + `source = let … in …`.
- Coluna calculada que depende de tabela relacionada por relação nova pode criar **dependência circular** — prefira medida com `LOOKUPVALUE`/`REMOVEFILTERS` ou coluna no M.
- Relacionamento bidirecional só com motivo escrito (busca/segmentador ponte); declarar `crossFilteringBehavior: bothDirections`.
- Tirar a data/hora automática (`__PBI_TimeIntelligenceEnabled` = 0 e apagar `LocalDateTable_*`) — reduz tabelas e relacionamentos ocultos.

## 4. unappliedChanges.json (lição cara)
O Desktop guarda ali consultas editadas e **não aplicadas** e as reaplica ao abrir, desfazendo correções feitas no `.tmdl`. Antes de editar consultas por arquivo:
- se `SemanticModel/.pbi/unappliedChanges.json` existir, mover para `_backup/…` (não apagar);
- no Desktop, sempre "Fechar e aplicar" ou "Descartar" — nunca fechar com alterações pendentes.

## 5. PBIR (relatório)
- Visual = `visual.json` com `$schema` (usar a versão publicada; ex. 2.13.0 se 2.14.0 não existe).
- Segmentador de valor salvo: filtro com literal `7D` (não `7.0D`), `12L` para inteiro, `'texto'`.
- `altText` e `tabOrder` **únicos** por página; bookmarks não podem citar visual inexistente.
- `visualInteractions` em `page.json` para isolar visuais (`NoFilter`).
- O Deneb regrava `vega.version` ao salvar — o gerador deve repor o valor.

## 6. Checagem antes de abrir no Desktop
- [ ] JSONs válidos (`python -I -m json.tool`), validador do projeto (`validar_pbir.py`) com 0 erros.
- [ ] Nenhum `unappliedChanges.json` pendente.
- [ ] Tabelas novas em `model.tmdl` (`ref table`).
- [ ] Medidas novas não colidem com nome de coluna.
- [ ] Linha do `CLAUDE.md` atualizada com backup e "Pendente: validar no Desktop".
