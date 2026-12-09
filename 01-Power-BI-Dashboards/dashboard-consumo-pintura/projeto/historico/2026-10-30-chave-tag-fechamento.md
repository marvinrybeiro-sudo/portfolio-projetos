# Análise da chave TAG + FECHAMENTO — 30/10/2026

Cópia local `db_local/Consumo Pintura.xlsx` (Sheet1, leitura apenas): 646 cabeçalhos (STATUS FINANCEIRO preenchido) + 2.037 itens. `config.json` NÃO alterado; decisão é do usuário.
**Veredito: TAG+FECHAMENTO NÃO é viável como chave** (sem vazios, mas 88 grupos duplicados e 0 itens ligados).

## Cabeçalhos (646)
| Teste | Resultado |
|---|---|
| TAG vazia | **0** (R$ 0) |
| Valores genéricos ("-", N/A, S/TAG etc.) | nenhum. 257 TAGs distintas. Mais frequentes: EQ-275-PIN-01 (46), EQ-129-PIN-01 (32), EQ-353-PIN-01 (20), EQ-314-PIN-01 (18), EQ-119-PIN-01 (15) |
| Formato | 0 com espaço/NBSP nas bordas, 0 com apóstrofo, 0 minúsculas; 14 valores numéricos (não texto). 3 TAGs com variação do mesmo equipamento: EQ-287-PIN-01 / EQ-201-PIN-01; EQ-115-PIN-01 / ...TP 013; EQ-166-PIN-01 / EQ-241-PIN-01 |
| TAG+FECHAMENTO duplicado | **88 grupos, 282 linhas (194 excedentes), R$ 1,14 mi** dentro dos grupos. Todos os 88 grupos têm N° OS distintos (nenhum é a mesma OS repetida): é o mesmo equipamento com várias OS no mês |
| TAG+N° OS+FECHAMENTO | **0 duplicados**; 1 linha com campo vazio (a 2126, N° OS em branco) |
| TAG+WO+FECHAMENTO | 13 linhas com WO vazio e 54 grupos duplicados (133 linhas, R$ 0,59 mi): pior que TAG+OS |
| N° OS+FECHAMENTO (hoje) | 0 duplicados; 1 vazio (linha 2126) |

Exemplos de TAG+FECHAMENTO duplicado (serial 46023 = jan/2026): EQ-353-PIN-01 com 7 OS (1701, 1714, 48, 57, 72, 88, 111; R$ 6.896 cada); EQ-119-PIN-01 com 6 OS; EQ-129-PIN-01 com 6 OS (inclui "63."); EQ-275-PIN-01 com 3 OS. Somar é legítimo; uma chave por TAG fundiria OS diferentes.

## Itens (2.037)
TAG vazia em **todos** os itens. Com TAG+FECHAMENTO, 0 de 2.037 casam com cabeçalho (hoje 2.014 casam por N° OS+FECHAMENTO). Com TAG+N° OS+FECHAMENTO também 0.

## Conclusão e recomendação
- TAG identifica o equipamento, não a OS. Sem vazios, mas 88 grupos duplicados, e quebra o vínculo cabeçalho/item (itens sem TAG).
- Única combinação sem duplicidade: TAG+N° OS+FECHAMENTO, mas depende de N° OS (igual à chave atual, sem ganho) e os itens não têm TAG.
- Recomendação: manter N° OS+FECHAMENTO como chave e corrigir a linha 2126 (informar o N° OS; WO90004366). Usar TAG (e WO) como atributos/agrupadores; normalizar as 3 variações de TAG e os 14 valores numéricos se TAG for usada em análise por equipamento.
- Se a intenção é consolidar por equipamento, é outra granularidade (agregação por TAG), não a chave. Perguntar ao usuário (Artigo VIII). Duas análises (WO e TAG) apontam para a mesma conclusão.
