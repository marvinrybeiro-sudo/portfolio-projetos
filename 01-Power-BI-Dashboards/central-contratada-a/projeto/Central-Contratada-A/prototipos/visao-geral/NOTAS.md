# Protótipo — Visão geral (v1, 29/11/2026)

Abrir `index.html` no navegador. Dados: `../_comum/dados.js`, gerado por `python -I prototipos/_comum/gera_dados.py` (lê `coleta/Contratada-A - Fechamento Mensal.xlsx`, só leitura; o `dados.js` fica fora do Git). Estado: **aguardando aprovação**.

## Pergunta
Como estão os 7 contratos no fechamento (saldo, medido, pendências de lançamento, frente que pede atenção) e por onde entrar no detalhe.

## Variações
- **A — Linhas por contrato (recomendada):** 7 barras de consumo na mesma escala, alinhadas; coluna "Execução" com o indicador próprio da frente.
- **B — Cartões por frente:** um cartão por frente com o indicador próprio em destaque; barras em 4 lugares.

## Decisões
- Consumo da OC = medido acumulado ÷ valor da OC; traço = vigência decorrida no fim do fechamento (referência de tempo, não meta).
- Mini barras de medição com a mesma escala nos 7 contratos; fechamento sem lançamento = lacuna.
- Fechamento padrão = último com algum lançamento (2026-10). "Ano 2026 (todos)" = soma do ano, saldo até o último.
- Destaques nomeiam a exceção (qual tag); as contagens ficam na tabela.
- Incidentes: lugar reservado, sem número (A5).

## Cortado por redundância
Valor da OC (dica), Δ contra o fechamento anterior (mini barras), total por frente, legenda separada, datas de vigência (dica), pendência de medição repetida nos destaques (já está no cartão "Medido").

## Contraste (paleta.py)
Texto: #163247 13,28:1 · #566978 5,69:1 (branco) / 5,28:1 (página) / 5,03:1 (#EAF2F8) · #B83740 5,74:1 · #8A5A00 5,93:1 · #17694F 6,62:1. Marcas: #0057A5 7,22:1 · #D84A52 4,18:1 · #C2820F 3,23:1 · #7D8D99 3,42:1 · #239874 3,61:1.

## Perguntas
1. A ou B? 2. Traço de vigência fica? 3. Fechamento padrão: último com lançamento (2026-10) ou com medição (2026-09)? 4. Saldo usa o medido (≠ custo real da execução TV): confirmar. 5. Coluna PAS vazia até lançarem: ok?

## Conferência (gera_dados.py)
OC total R$ 130.048.704,95 · medido acumulado R$ 27.278.744,89 · saldo R$ 102.769.960,06 (79,0%). Por contrato, consumo: TV-MON 22,1% · TV-FER 9,6% · TT-MON 22,2% · TT-FER 21,1% · HJ-MON 20,6% · HJ-FER 26,9% · SOI-MON 20,5%.
