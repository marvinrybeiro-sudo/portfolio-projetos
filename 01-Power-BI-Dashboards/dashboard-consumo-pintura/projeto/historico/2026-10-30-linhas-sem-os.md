# Linhas sem N° OS (1653 em diante) — 30/10/2026

Fonte: `db_local/Consumo Pintura.xlsx` (Sheet1), só leitura.

## Resultado
- 18 linhas com N° OS vazio: 1653-1658, 1689-1694, 1777, 1952-1956. Nenhuma antes da 1653.
- Todas são **itens**, não cabeçalhos: STATUS FINANCEIRO, ÁREA, VALOR EXECUTADO, WO/ST/EDAP, TAG, LINHAS e dimensões vazios.
- FECHAMENTO = 46266 (01/09/2026, set/2026) em todas.
- WO: vazio em todas. ÁREA: vazia (só ÁREA BASE: CVI nas linhas 1653-1658, CVI-2 em 1689-1694, DIGESTÃO em 1777, ASSET INTEGRITY PORTO em 1952-1956).
- Valores: M° ² TOTAL = 0 e TOTAL GERAL = 0 em todas. Descrição do item preenchida em 4 (1653, 1689, 1777, 1952: "Tinta de Acabamento Poliuretano Alifático DD - ET-18"), vazia nas demais. Preço 100% preenchido só em 1653-1658 (32,56) e 1689-1694 (37,54 em 1658; 1689 sem preço).
- Casamento com cabeçalho: **0 casam** (chave de ligação N° OS vazia; cabeçalho exige N° OS+FECHAMENTO).
- Valor/m² que ficam fora de qualquer OS: **R$ 0,00 e 0 m²** (todos zerados).

## Impacto nos números de referência
Nenhum: as linhas não têm valor nem m², e o consumo vem dos cabeçalhos (646, chave sem duplicidade). Efeito só em contagem de linhas de item e em eventual validação de "item sem OS".

## Observação (não é regra)
Cada bloco aparece logo acima de um cabeçalho (ex.: 1653-1658 acima da 1659, OS 771) e se parece com linhas-modelo de item que sobraram sem preenchimento. Não confirmado: pode ser lacuna de digitação ou resíduo de fórmula/cópia.

## Pergunta ao usuário
Essas 18 linhas são resíduo (podem ser apagadas na planilha) ou itens que deveriam ter N° OS? Recomendação: apagar/preencher na planilha; se ficarem, o modelo deve ignorá-las (sem valor, sem efeito nos totais).

## Config e perfil
- `N° OS` reclassificada de `ignorar` para `normal` em `qualidade/config.json` (conflito de config resolvido: nenhum "CONFLITO A CONFIRMAR" no perfil).
- perfil.py: semáforo **ATENÇÃO** (1 ATENÇÃO = estas 18 linhas; 3 INFO de itens). Sem BLOQUEIA.
