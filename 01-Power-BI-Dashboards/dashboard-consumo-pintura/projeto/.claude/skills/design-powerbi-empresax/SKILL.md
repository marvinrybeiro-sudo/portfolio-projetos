---
name: design-powerbi-empresax
description: Tokens e regras da marca EMPRESAX aplicados ao Power BI deste projeto — cores, status, superfícies, escala de texto, topo com assinatura, raios e o tema JSON. Usar junto com a skill design-powerbi quando o relatório usa a marca EMPRESAX e uma recomendação precisar virar mudança no tema, numa spec Deneb ou no gerador.
---

# Marca EMPRESAX no Power BI — Dashboard Consumo Pintura

Complementa `design-powerbi` (padrões Vega e fluxo spec → gerador). A fonte da verdade da identidade é `templates/design-system.md`; os tokens de máquina estão em `design-system-empresax/tokens.json`. O documento completo (site, kit Office, Figma) fica na pasta de origem do design system EMPRESAX, fora deste projeto.

## Tokens (resumo — conferir no design system)

- `brand-primary` `#0057A5`: marca, títulos, séries neutras, selecionado. Nome da área ao lado da assinatura: `#135B93`. Traço vertical: `#C5D8EA`, 1 px.
- Superfícies: página `#F3F7F9`, cartão `#FFFFFF`, bloco de apoio `#E6EFF8`; texto `#163247`, secundário `#566978`, borda `#E3EBF0`.
- **Status** (semântica de dados, **não** cor de marca). Exemplo do projeto de origem (prazos de calibração) — redefina o significado para o seu domínio e meça os contrastes: vencida `#D84A52` · atenção `#C2820F` · em dia `#239874` · sem dado `#7D8D99`; textos de status em tons escuros (`#B83740`, `#8A5A00`, `#17694F`, `#56697A`).
- Fonte: Helvetica (oficial) → **Arial** no Power BI/web.
- Escala de texto (página 1600 × 900): **14 px** metadados (mínimo; 10,5 pt nativo), **16 px** conteúdo principal (12 pt), **20 px** títulos, **40 px** números de destaque. Caixa alta só em rótulos curtos.
- Raios: selo 2 · botão/campo 4 · cartão 6 · painel 10. Margem de página 24 px, espaço entre blocos 12 px.
- Topo das páginas: assinatura 114 × 77 (≥ 113 px de largura em tela) · traço · nome da área em 2 linhas (`Dashboard / Consumo Pintura`); conteúdo a partir de y = 120.
- **Marca:** não recolorir, distorcer, decompor nem recompor; versão colorida em fundo claro. Logotipagem com nome de área precisa de aval da Comunicação antes de publicar.

## Como aplicar

1. Tema: `templates/tema-powerbi.json` (Exibir › Temas › Procurar temas).
2. Marca: `templates/assets/empresax-assinatura-cor-456.png` (PNG a 4× do tamanho de uso), registrada no relatório como imagem de recurso pelo gerador.
3. Cores novas: medir com `.claude/skills/design-auditoria/scripts/paleta.py` (≥ 4,5:1 para texto, ≥ 3:1 para marcas gráficas; ΔE ≥ 10 entre séries também em daltonismo).
4. Mudou um token? Atualize `templates/design-system.md`, o tema, as specs e o gerador **no mesmo passo**, com backup em `_backup/`.
