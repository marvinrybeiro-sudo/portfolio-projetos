# Referência do gerador de páginas (PBIP + Deneb)

Cópia **anotada** do gerador do projeto de origem (`gerar_pagina.py`, ~370 linhas) e de duas specs Deneb. **Não é uma biblioteca nem roda sem adaptação**: serve de modelo para o `especialista-relatorio` do projeto novo criar o seu `deneb/gerar_pagina.py`. Cada seção do arquivo tem um marcador `# >>>`.

## O que reaproveitar

| Parte | Marcador | Reaproveitamento |
|---|---|---|
| Literais/colunas/medidas no formato PBIR (`lit`, `cor`, `coluna`, `medida`) | GENÉRICO | Copiar como está |
| `deneb(spec, projecoes, sinais, valores)` — lê a spec JSON, injeta sinais/dados e monta o visual Deneb (seleção avançada, versão do Vega) | GENÉRICO | Copiar; trocar só o GUID se o Deneb mudar |
| `segmentador`, `segmentador_valor_unico`, botões de menu e transparentes, texto do topo | GENÉRICO | Copiar; ajustar tamanhos/cores ao design system |
| Geometria por constantes (`LARGURA`, `ALTURA`, `MARGEM`, `ESPACO`, `ALT_TOPO`, `RESPIRO_MARCA`, `Y_*`) | GENÉRICO | Copiar o padrão: mudar o tamanho da página = trocar constantes |
| `grava`, `grava_pagina`, `main` (page.json, visual.json, `pages.json`, tema, logo, `publicCustomVisuals`, indicador "Estado Inicial") | GENÉRICO/ADAPTAR | Copiar; ajustar caminhos e a lista de páginas |
| Lista `MENU` | ADAPTAR | Uma linha por página; o menu, os botões do topo e os cartões da página inicial saem dela |
| Cores/tokens, logo e traço | MARCA | Vêm do `templates/design-system.md` |
| `visuais()`, `visuais_home()`, `visuais_simulacao()`, `visuais_ajuda()` | ESPECÍFICO | Usar como **exemplos de composição** (topo + cartões + árvore + agenda + lista); os campos do modelo são do projeto de origem |

## Specs de exemplo (`deneb/`)

- `cartoes-situacao.json` — quatro cartões clicáveis que filtram a página (filtro cruzado `datum.X` + `{limit: 2500}`), estado selecionado via `__selected__`, números que contam na entrada (sinais `duracaoEntrada`/`t0`/`t`; 0 = estado final).
- `agenda-semanal.json` — colunas por semana com rolagem lateral, coluna de atrasadas, marcador de semanas puladas, seleção com contorno.

Em cada spec, o campo `description` lista os **campos do modelo** que o visual usa (o "contrato de dados" da etapa 3). Os nomes (`Situacao`, `Balancas`, `Pesos`, `Semana`…) são do domínio de origem — troque pelos do seu modelo; os padrões (sinais de animação, seleção, filtro cruzado, escalas, rolagem) valem para qualquer projeto.

## Como adaptar (passo a passo)

1. Copie `gerar_pagina.py` para `deneb/gerar_pagina.py` e as specs que servirem para `deneb/`.
2. Ajuste `RAIZ`, `RELATORIO`, `TEMA`, `LOGO`, ids de página (20 caracteres hexadecimais, **fixos para sempre**) e os tokens de cor.
3. Reduza `MENU` e `main()` às suas páginas; apague as funções `visuais_*` que não servem e escreva as suas a partir de uma delas.
4. Faça o **protótipo aprovado** de cada página antes de escrever a spec (regra do usuário).
5. Teste a spec com `vl-convert` (Python) com dados da planilha local; depois rode o gerador com o Desktop **fechado**, com backup em `_backup/`.
6. Valide no Desktop (`checklists/qa-desktop-tmpl.md`); grave o indicador "Estado Inicial" e regere para ligar o botão "Limpar filtros".

Armadilhas (Deneb recria a view, `__selected__`, timer do Vega, segmentador de valor único, schemas PBIR): `metodologia/licoes-tecnicas.md`.
