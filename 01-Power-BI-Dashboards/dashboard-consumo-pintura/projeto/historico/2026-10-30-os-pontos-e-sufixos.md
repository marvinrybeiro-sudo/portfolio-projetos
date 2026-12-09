# N° OS com ponto final e sufixos com traço — 30/10/2026

Cópia local `db_local/Consumo Pintura.xlsx` (mod time 30/10/2026 10:10:16), Sheet1, 2.683 linhas de dados = 646 cabeçalhos (STATUS FINANCEIRO preenchido) + 2.037 itens. Só leitura.

## a) Linha 2126
- N° OS agora = **821** (antes " "); WO = WO90004366; FECHAMENTO 46296 (out/2026); ÁREA ASSET INTEGRITY; R$ 616,67.
- Nos 646 cabeçalhos: N° OS vazio = **0**; N° OS+FECHAMENTO duplicado = **0**; espaços/NBSP nas bordas do N° OS = **0**. 6 linhas de item usam 821/out.
- Chave `N° OS|FECHAMENTO` está íntegra.

## b) Ponto final
- 42 cabeçalhos terminam em ponto: 35 com 1 ponto ("122."), 5 com 2 ("534.."), 2 com 3 ("534..."). 62 linhas de item também (63., 486., 600., 678., 659., 534...).
- Padrões do N° OS (cabeçalhos): inteiro numérico; "nnn." ; "nnn-n" (20+1); "nnn.n" (15, ex. 1443.2, 609.1, 502.1: sufixo decimal, outra convenção); "P-01"; "304/".
- **Se tirar o(s) ponto(s) finais, a chave passa a ter duplicidade: 13 grupos (27 linhas; R$ 503,5 mil)**. Com ponto removido só uma vez são os mesmos 13 grupos (26 linhas, "534.." fica de fora).
- Em quase todos a OS com ponto é **outra OS**: WO/ST, TAG, valor e m² diferentes.
  - WO diferente (8 grupos): 63, 250, 248, 247, 304, 103, 512, 600.
  - Mesma WO, TAG/valor diferentes (4): 122 (R$ 34.845 e 18.376), 296, 534 (PLANTÃO; 3 linhas incl. "534.." 90001517 R$ 85.446), 659 (PLANTÃO).
  - **Único par idêntico: 306 / 306.** (linhas 635 e 648: mesma 90001221, TAG, área, R$ 1.662,90, 164 m²) = provável linha duplicada.
- Conclusão: remover o ponto **não é seguro**. Fundiria 12 pares de OS distintas (R$ perdido no agrupamento ou chave quebrada). O ponto parece ser um jeito de numerar OS "irmã" no mês.

## c) Sufixos com traço
21 cabeçalhos "nnn-n" em 16 famílias (base = parte antes do traço, mesmo mês). Só **1 família tem a OS base no mesmo mês (747)**; nas outras 15 a base não existe naquele mês, então o sufixo está sozinho (ex.: 166-1, 193-4, 534-4).
- Famílias com 2+ linhas comparáveis: **4** (369, 609, 669, 747).
  - **WO igual: 3** (369-1/2/3 = 90011285; 609-2/3 = OVERHAUL, que não é WO; 747, 747-1, 747-2 = WO90001776).
  - **WO diferente: 1** (669-1 = PLANTÃO; 669-2 = WO90004699).
- Nas 4: mesma TAG e mesma ÁREA em cada família; **descrição do trabalho, m² e VALOR EXECUTADO diferentes** entre irmãos (partes diferentes da obra: piso, paredes, silo...). **VALOR TOTAL (R$) é repetido** em todos os irmãos (369: 22.481,43 nos três; 747: 26.992,97 nos três).
- Valores executados parecem **independentes e somáveis**: em 369 a soma executada (3.463,45 + 7.332,33 + 11.685,65) = 22.481,43 = VALOR TOTAL. Em 747: 6.691,60 + 12.900,46 + 4.120,22 = 23.712,27 (< total 26.992,97). 609: 16.123,22 (< 31.054,34). 669: 34.661,94 (< 38.793,33). VALOR TOTAL não deve ser somado entre irmãos.
- Itens: os sufixos têm itens próprios (ex.: 669-2 com 69, 497-2 com 33, 747-1 com 24).
- Com chave N° OS+FECHAMENTO os sufixos são únicos (sem colisão). Com chave só pela base, 369 e 747 etc. colidiriam.

## Para o usuário decidir
1. Manter "122." etc. como OS distinta (recomendado: manter a chave N° OS completa, sem normalizar)? Ou o ponto é erro de digitação?
2. 306 / 306. (linhas 635 e 648) é duplicidade? Se sim, qual apagar.
3. O sufixo "-n" é parte da OS (sub-OS) que deve somar ao consumo da OS-pai? Dados indicam valores executados somáveis, VALOR TOTAL repetido. Confirmar.
4. 669-1 (PLANTÃO) e 669-2 (WO90004699): é a mesma obra com WO diferente, ou erro?
5. Formato "nnn.n" (1443.2, 609.1): mesma convenção do "-n"?
