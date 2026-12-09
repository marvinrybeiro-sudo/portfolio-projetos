# Planilha mensal de andaimes da Contratada-C — especificação do layout

| | |
|---|---|
| **Versão** | v1.0 |
| **Data** | 09/11/2026 |
| **Em vigor a partir de** | {data a definir pelo dono} |
| **Definida por** | Empresa, pela coordenação de contratos. A Contratada-C, como contratada, entrega neste formato |
| **Quem importa** | O dono do app de cobrança |
| **Modelo** | `modelo-planilha-contratada.xlsx` (abas DADOS, LISTAS e INSTRUÇÕES) |
| **Checagem automática** | `contrato-layout-contratada.json` |

## 1. Para que serve

Todo mês, a Contratada-C entrega uma planilha com os andaimes do fechamento. Essa planilha tem dois usos:
- **hoje**, alimenta a planilha de controle da empresa e o e-mail de cobrança enviado aos gerentes;
- **depois**, será importada direto pelo app de cobrança.

Por isso o formato é fixo. Uma coluna renomeada, uma data digitada como texto ou uma área escrita de outro jeito faz a linha sumir da cobrança sem ninguém perceber.

## 2. Princípio: a Contratada-C manda só fatos

- A planilha leva **só o que a Contratada-C sabe e mede**: o andaime, onde está, quando foi montado, quanto mede e quanto custa.
- **Não use fórmula** em nenhuma célula. Data é data real; número é número.
- As colunas abaixo **não fazem parte** da planilha da Contratada-C. A empresa as calcula ou preenche:

| Coluna da empresa | Quem cuida |
|---|---|
| VIGÊNCIA, RECORRÊNCIA, DATA CALCULO, DATA DE DESMONTAGEM (prevista), DIAS PARA DESMONTAGEM, DATA DE MONTAGEM 2 | Calculadas pela empresa |
| EMAIL DO ENVIO | Calculada pela empresa, a partir da área |
| STATUS COORDENAÇÃO | Preenchida pela coordenação |

## 3. Colunas, nesta ordem

Use os nomes exatos, sem espaço antes ou depois. A primeira linha da aba DADOS é o cabeçalho.

| # | Coluna | O que é | Tipo e formato | Obrigatória | Valores permitidos | Exemplo fictício |
|---|---|---|---|---|---|---|
| 1 | FECHAMENTO | Mês de referência da planilha | Data real, sempre o **dia 1** (dd/mm/aaaa) | Sim | Igual em todas as linhas | 01/10/2026 |
| 2 | N° OS | Número da ordem de serviço | Texto (mesmo que só tenha números) | Sim | — | 000001.EX |
| 3 | TAG | Identificação do local ou do equipamento | Texto | Sim | — | EQ-845-EX-47 |
| 4 | TIPO DE ANDAIME | Tipo de estrutura | Texto | Sim | Ex.: TORRE, BANCADA, GUARDA CORPO, PASSARELA | TORRE |
| 5 | CLASSIFICAÇÃO | Regime de cobrança do andaime | Texto da lista | Sim | Lista fechada (seção 4) | HR NORMAL |
| 6 | DATA DE MONTAGEM | Dia em que o andaime foi montado | Data real (dd/mm/aaaa) | Sim | Até o último dia do mês do FECHAMENTO | 15/09/2026 |
| 7 | SOLICITANTE | Quem pediu o andaime | Texto | Sim | — | SOLICITANTE EXEMPLO A |
| 8 | STATUS | Situação no fim do mês | Texto da lista | Sim | Montado, Desmontado | Montado |
| 9 | DIRETORIA | Diretoria dona da área | Texto da lista | Sim | Lista fechada (seção 4) | REFINARIA |
| 10 | AREA | Área responsável pelo andaime | Texto da lista | Sim | Lista fechada, da diretoria informada | OFICINA CENTRAL |
| 11 | DESCRIÇÃO | Para que serve o andaime | Texto | Sim | — | EXEMPLO: ANDAIME PARA INSPEÇÃO DE TUBULAÇÃO |
| 12 | METRAGEM (ml) | Metragem total do andaime, em metros lineares | Número maior que zero, até 2 casas, sem unidade | Sim | — | 14,98 |
| 13 | PREÇO (R$/ml) | Preço por metro linear da classificação | Número maior que zero, sem "R$" | Sim | Preço do contrato para a classificação | 10,00 |
| 14 | VALOR (R$) | Valor cobrado no mês | Número maior que zero, 2 casas, sem "R$" | Sim | **METRAGEM × PREÇO**, arredondado em 2 casas | 149,85 |
| 15 | OBSERVAÇÕES | Comentário da Contratada-C | Texto | Não | — | (vazio) |
| 16 | ID ANDAIME | Código único da montagem (seção 5) | Texto `CTC-AAAA-NNNNN` | Sim | Único no arquivo; repete nos meses seguintes | CTC-2026-00001 |
| 17 | DATA DESMONTAGEM REAL | Dia em que o andaime foi desmontado | Data real (dd/mm/aaaa) | Só se STATUS = Desmontado | Entre a DATA DE MONTAGEM e o fim do mês do FECHAMENTO | 20/10/2026 |

**Observações sobre as colunas:**
- **METRAGEM.** Mande sempre o **total** do andaime. Se a Contratada-C calcula a metragem por componente, o cálculo fica do lado da Contratada-C; a planilha leva só o resultado.
- **PREÇO e VALOR.** Na cópia de 09/11/2026, o VALOR dividido pela METRAGEM dá sempre um de 6 preços, um por classificação. Já a coluna PREÇO estava vazia em 08 e 09/2026 e, em 07/2026, trazia o valor total. A partir desta versão, o PREÇO é o preço por metro, e o VALOR precisa bater com METRAGEM × PREÇO.
- **DATA DESMONTAGEM REAL** é a data em que a desmontagem aconteceu. Não confunda com a "DATA DE DESMONTAGEM" da planilha da empresa, que é uma data prevista e calculada.

## 4. Listas fechadas

Os valores estão na aba LISTAS do modelo. Só são aceitos os valores da lista, escritos como nela.

**CLASSIFICAÇÃO.** As opções são FIXO, HH, HR NORMAL, HR EXTRA, PER.NOTURNO EX e RECOBRANÇA.
- As grafias **HORA NORMAL, HORA EXTRA, NOTURNO e NOTURNO EX deixam de ser aceitas**. Use HR NORMAL, HR EXTRA e PER.NOTURNO EX.
- Na cópia de 09/11/2026, essas grafias aparecem em HORA NORMAL (479 linhas), HORA EXTRA (55), NOTURNO (11) e NOTURNO EX (3).

**STATUS.** As opções são Montado e Desmontado.
- RECOBRANÇA e FIXO não são STATUS. Eles pertencem à CLASSIFICAÇÃO.
- Na cópia de 09/11/2026, 25 linhas tinham RECOBRANÇA e 3 tinham FIXO no STATUS.

**DIRETORIA e AREA.** Vêm da tabela de áreas da empresa (tabela tb_areaatual, aba AREAS): 4 diretorias (PAE, PORTO, REDUÇÃO e REFINARIA) e 82 áreas. A combinação DIRETORIA + AREA também precisa existir na lista.

**Áreas fora da lista.** Se a área não estiver na lista, **não invente nem escreva de outro jeito**. Peça o cadastro à coordenação de contratos **antes** de entregar a planilha. A coordenação inclui a área na tabela de áreas e na lista de responsáveis e manda o modelo atualizado.
- Na cópia de 09/11/2026, 751 linhas usavam 8 áreas fora da lista: PRECIPITAÇÃO (717), cinco variações de "ELETRODOS ..." (29), SISTEMA DE FORÇA (4) e ALUCOQUE (1).
- Uma linha tinha a área vazia.

## 5. Identificação da linha: ID ANDAIME

**Por que precisa.** A TAG não identifica o andaime. Números da tabela de controle (cópia de 09/11/2026, 818 linhas):

| Evidência | Número |
|---|---|
| TAGs distintas / TAGs que se repetem | 844 / 497 |
| TAG repetida dentro do **mesmo** fechamento | 438 TAGs, 447 linhas |
| TAG + DATA DE MONTAGEM repetidas no mesmo fechamento | 247 casos, 605 linhas |
| TAG + N° OS + DATA DE MONTAGEM repetidas no mesmo fechamento | 124 casos, 249 linhas |
| Andaimes (TAG + montagem) cujo N° OS muda entre um fechamento e outro | 282 de 491 |

**Regra.**
- **Quem gera:** a Contratada-C, uma vez por montagem, no formato `CTC-AAAA-NNNNN`. AAAA é o ano da montagem e NNNNN é um número sequencial de 5 dígitos.
- **O mesmo ID se repete** em todo fechamento enquanto o andaime existir. Se o andaime for ampliado ou reduzido, o ID continua o mesmo; a mudança aparece na METRAGEM.
- **Desmontou e montou de novo,** mesmo no mesmo local e com a mesma TAG: ID novo.
- **Nunca reutilize** um ID.
- **No primeiro mês** desta versão, a Contratada-C gera um ID para cada andaime ativo.

O ID permite que a empresa e o app guardem, mês a mês, a decisão sobre cada andaime (liberar ou manter, quem decidiu e por quê).

**Alternativa, só se a Contratada-C não puder gerar o ID:** a empresa monta uma chave com TAG + DATA DE MONTAGEM + N° OS. Essa chave tem riscos:
- não é única: são 124 casos no mesmo fechamento;
- muda quando o N° OS muda, o que já aconteceu em 282 andaimes;
- muda quando a Contratada-C corrige um erro de digitação na TAG ou na data.

Qualquer um desses casos separa o andaime da sua história, e o gerente pode ser cobrado de novo por algo que já decidiu. Por isso o ID é a regra desta versão.

## 6. Regras do arquivo

1. **Nome:** `CONTRATADA_ANDAIMES_AAAA-MM.xlsx`, em que AAAA-MM é o mês do FECHAMENTO. Exemplo: `CONTRATADA_ANDAIMES_2026-10.xlsx` para o fechamento 01/10/2026.
2. **Uma aba "DADOS"**, com os dados numa tabela formatada do Excel, como no modelo. As abas LISTAS e INSTRUÇÕES do modelo podem ficar no arquivo, sem alteração.
3. **O cabeçalho fica na linha 1,** com as 17 colunas na ordem da seção 3.
4. **Não use** células mescladas, linhas em branco, linha de totais, colunas extras no meio, fórmulas ou cores com significado.
5. **Uma linha por andaime por fechamento.** O andaime que continua montado entra de novo no mês seguinte, com o mesmo ID ANDAIME.
6. **FECHAMENTO** é o dia 1 do mês e é o mesmo em todas as linhas.
7. **Apague as linhas de exemplo** do modelo antes de entregar.

## 7. Como entregar

1. Salve o arquivo com o nome padrão (seção 6).
2. Grave o arquivo na **pasta do SharePoint definida pela empresa**: {endereço da pasta: a definir pelo dono}.
3. Prazo: **até o dia 09** do mês seguinte ao fechamento. Exemplo: o fechamento 01/10/2026 é entregue até 09/11/2026.
4. Se precisar corrigir, grave uma versão nova com o mesmo nome e avise a coordenação de contratos. Depois da importação, só o dono do app pode substituir um fechamento, e a troca fica registrada.

## 8. Como a empresa confere a planilha recebida

Há três resultados possíveis: o arquivo é **rejeitado inteiro**, a linha fica **pendente** ou a linha entra **com aviso**.

| Resultado | Quando acontece |
|---|---|
| **Arquivo rejeitado inteiro.** Volta para a Contratada-C com o motivo; nada é importado | Falta a aba DADOS, ou o cabeçalho não está na linha 1 |
| | Falta coluna, ou há coluna renomeada, fora de ordem ou extra no meio |
| | O FECHAMENTO não é o dia 1, varia entre as linhas ou não é o mês esperado (o anterior ao da entrega) |
| | O nome do arquivo não bate com o FECHAMENTO |
| | O fechamento já foi importado |
| | Há ID ANDAIME repetido no arquivo |
| | O arquivo está vazio ou tem fórmula, célula mesclada ou linha de totais |
| **Linha pendente.** A linha não entra até ser corrigida; as outras entram | Campo obrigatório vazio |
| | Data digitada como texto ou número com "R$" ou unidade |
| | Valor fora da lista (CLASSIFICAÇÃO, STATUS, DIRETORIA ou AREA) |
| | Par DIRETORIA + AREA que não existe |
| | VALOR diferente de METRAGEM × PREÇO em mais de R$ 0,00 |
| | STATUS Desmontado sem DATA DESMONTAGEM REAL, ou data de desmontagem antes da montagem ou depois do fim do mês |
| | DATA DE MONTAGEM depois do fim do mês do FECHAMENTO |
| | ID ANDAIME fora do formato |
| | ID ANDAIME que já existia com outra TAG ou outra DATA DE MONTAGEM |
| **Linha com aviso.** Entra e é reportada | Espaço antes ou depois do texto (a empresa remove) |
| | PREÇO diferente do preço do contrato para a classificação |
| | Andaime Montado no mês anterior que sumiu sem aparecer como Desmontado |
| | ID novo para uma TAG que já tem outro andaime montado |
| | Coluna extra depois da última coluna (é ignorada) |

A checagem automática (`contrato-layout-contratada.json`) cobre a estrutura, os campos obrigatórios, os tipos, as listas e o ID único. As outras checagens fazem parte da importação.

## 9. Correspondência com a planilha de controle da empresa

Até o app ficar pronto, a coordenação cola os dados da Contratada-C na tabela principal (aba CONTROLE DE ANDAIME, tabela `Financeira_Redução`). Depois copia o fechamento para a aba REPORT EMAIL (tabela `REPORT_EMAIL`), que o fluxo de e-mail lê. As duas tabelas têm as mesmas colunas de B a U.

| Layout Contratada-C | Coluna na tabela principal e na REPORT_EMAIL | Nome exato na tabela da empresa |
|---|---|---|
| FECHAMENTO | B | `FECHAMENTO` |
| N° OS | C | `N° OS` |
| TAG | D | `TAG` |
| TIPO DE ANDAIME | E | `TIPO DE ANDAIME` |
| CLASSIFICAÇÃO | F | `CLASSIFICAÇÃO` |
| DATA DE MONTAGEM | G | `DATA DE MONTAGEM ` (**com espaço no fim**) |
| — (empresa) | H a L | `DATA CALCULO ` (com espaço no fim), `DATA DE DESMONTAGEM`, `DIAS PARA DESMONTAGEM`, `VIGÊNCIA`, `RECORRÊNCIA` |
| SOLICITANTE | M | `SOLICITANTE` |
| STATUS | N | `STATUS` |
| DIRETORIA | O | `DIRETORIA` |
| AREA | P | `AREA` |
| DESCRIÇÃO | Q | `DESCRIÇÃO` |
| METRAGEM (ml) | R | `METRAGEM (ml)` |
| PREÇO (R$/ml) | S | `PREÇO (R$/ml)` |
| VALOR (R$) | T | `VALOR (R$)` |
| OBSERVAÇÕES | U | `OBSERVAÇÕES` |
| — (empresa) | V em diante | `DATA DE MONTAGEM 2`, `EMAIL DO ENVIO ` (com espaço no fim), `STATUS COORDENAÇÃO` |
| ID ANDAIME | **coluna nova**, no fim da tabela | `ID ANDAIME` (a criar) |
| DATA DESMONTAGEM REAL | **coluna nova**, no fim da tabela | `DATA DESMONTAGEM REAL` (a criar) |

**Como colar sem quebrar o fluxo da versão 2:**
- Cole **só os valores**, nunca o cabeçalho, em três blocos:
  - colunas A a F da Contratada-C nas colunas **B a G** da tabela da empresa;
  - colunas G a O da Contratada-C nas colunas **M a U**;
  - colunas P e Q da Contratada-C nas duas colunas novas.
- Não mexa nos cabeçalhos da tabela da empresa. Eles mantêm o espaço no fim (`DATA DE MONTAGEM `, `DATA CALCULO `, `EMAIL DO ENVIO `), e o fluxo usa esses nomes exatos.
- Cole **dentro da tabela existente**, sem apagar e recriar a tabela. O fluxo identifica a REPORT_EMAIL pelo ID.
- Crie as colunas novas **no fim** das tabelas, sem inserir no meio.

## 10. Versões e mudanças

- Esta é a versão **v1.0**. Qualquer mudança no layout ganha um novo número de versão e uma data de vigência, e a empresa avisa a Contratada-C com pelo menos um fechamento de antecedência.
- Para pedir uma área nova, um valor novo numa lista ou uma mudança no layout, a Contratada-C fala com a coordenação de contratos. Nenhuma mudança vale antes de entrar numa nova versão deste documento e do modelo.

## 11. Perguntas para a Contratada-C

Estas perguntas dependem de informação que só a Contratada-C tem. Mande as respostas para a coordenação de contratos.

1. **Vocês conseguem gerar e manter o ID ANDAIME** (seção 5) para todos os andaimes ativos, a partir do primeiro mês desta versão? Se não conseguirem, expliquem o motivo. A alternativa (seção 5) tem riscos.
2. **A metragem é calculada por componente** (peças, pesos ou fatores)? Se for, confirmem que conseguem mandar só o total por andaime.
3. **O PREÇO (R$/ml) depende só da CLASSIFICAÇÃO?** Ou há casos com preço diferente para a mesma classificação?
4. **Vocês têm a data real de desmontagem** de cada andaime desmontado no mês?

---

## Uso interno: resolver antes de publicar (retirar esta parte da versão enviada à Contratada-C)

**Decisões do dono:**

| # | Decisão | Recomendação |
|---|---|---|
| D1 | Data de vigência | **Recomendação:** o fechamento 11/2026, entregue até 09/12/2026, com um mês de transição em que os erros só geram aviso |
| D2 | Endereço da pasta do SharePoint e quem tem acesso | **Recomendação:** pasta só para isso. A Contratada-C grava; a coordenação e o dono do app leem |
| D3 | O que fazer com as áreas fora da lista | **Recomendação:** antes de publicar, decidir com as áreas se PRECIPITAÇÃO vira uma das 4 áreas "PRECIPITAÇÃO ..." da lista ou uma área nova; mapear as 5 variações para ELETRODOS; cadastrar SISTEMA DE FORÇA e ALUCOQUE na tabela de áreas e na lista de responsáveis (e atualizar a consulta RED) |
| D4 | Prazo do dia 09 | O dia 09 é a data pedida. **Recomendação:** pedir a entrega até o dia 07, para dar tempo de uma rodada de rejeição e correção antes do envio do dia 10 |
| D5 | VALOR vem da Contratada-C ou é calculado | **Recomendação:** vem da Contratada-C, porque é o que ela fatura, e a empresa confere METRAGEM × PREÇO e o preço do contrato |
| D6 | Colunas incluídas por recomendação do especialista: ID ANDAIME, DATA DESMONTAGEM REAL, TIPO DE ANDAIME e DIRETORIA obrigatórios | **Recomendação:** manter. O dono pode retirar qualquer uma antes de publicar |
| D7 | TIPO DE ANDAIME como lista fechada | **Recomendação:** sim, na v1.1, depois de levantar os tipos com a Contratada-C. Hoje há pelo menos 12 tipos e 324 linhas vazias |
| D8 | Fluxo v2 e dados antigos | As equivalências da regra R03 (HORA NORMAL = HR NORMAL e outras) continuam no fluxo para os dados antigos. Na fonte, deixam de ser aceitas |

**Achados na planilha de controle (cópia de 09/11/2026), que afetam a colagem:**

- **Fórmulas automáticas desalinhadas.** As colunas calculadas da tabela `Financeira_Redução` estão uma coluna fora do lugar. A FECHAMENTO guarda a fórmula da DATA CALCULO, a PREÇO a do VALOR, a OBSERVAÇÕES a da DATA DE MONTAGEM 2, e a RECORRÊNCIA uma soma ponderada antiga (SUMPRODUCT) que aponta para colunas que não existem mais. Ao criar linhas novas, o Excel pode preencher essas fórmulas nas colunas erradas. Isso pode explicar o PREÇO igual ao VALOR em 07/2026. **Recomendação:** corrigir as colunas calculadas antes da primeira colagem no layout novo.
- **METRAGEM.** Não há colunas de componentes na cópia. A METRAGEM é um número digitado em 818 linhas, sem fórmula. A única SUMPRODUCT é a fórmula antiga citada acima.
- **EMAIL DO ENVIO.** Nas 818 linhas com dados, a coluna tem só valores, sem fórmula; a fórmula existe apenas nas 113 linhas vazias do fim. Uma atualização da lista de responsáveis não muda as linhas antigas.
- **Lista suspensa de DIRETORIA.** Ela aponta para AREAS!E4:E8, que está vazio.
