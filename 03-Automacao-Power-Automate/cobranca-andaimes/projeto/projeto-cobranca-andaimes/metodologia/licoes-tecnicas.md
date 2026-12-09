# Lições técnicas — armadilhas e como evitá-las

Cada item: **o que acontece → o que fazer**. Legenda da confiança:

- **[D]** documentado (Microsoft), lido em 06/11/2026.
- **[R]** visto em fluxo real.
- **[E]** experiência geral, não confirmada na documentação lida: teste no seu ambiente.

Achou algo novo? Acrescente com a data e a evidência. A lista cresce a cada projeto.

## 1. Falhas silenciosas

| Armadilha | O que fazer | |
|---|---|---|
| Consulta vazia: o laço roda 0 vezes, e o fluxo termina com **sucesso** sem enviar nada | Condição com `length` e alerta (`padroes/consulta-vazia.json`) | [R] |
| Sem Try/Catch, a falha só aparece no histórico | Escopos e `runAfter` Failed/TimedOut | [D] |
| Catch sem `Terminate`: pode aparecer como sucesso | Termine como Failed depois de avisar | [D] |
| Grupo da planilha sem linha na lista de responsáveis: ninguém recebe, nada avisa | `cobertura` no contrato; tratar no fluxo | [R] |
| Regra citada no e-mail ("20 dias") sem filtro no fluxo: depende de a planilha já vir filtrada | Documente onde a regra vive; PA304 | [R] |
| Alertas de falha: exportação mostrou `flowFailureAlertSubscribed: false` com `failureAlertSubscription: true` nos metadados | Não dependa do alerta nativo; tenha seu próprio aviso | [R] |

## 2. Dados

| Armadilha | O que fazer | |
|---|---|---|
| `float('')` ou `formatNumber` sobre vazio dentro de um `Select` derruba a ação, e a execução inteira | `if(empty(...))`; contrato de dados | [D] |
| `coalesce` não trata texto vazio: só nulo | Use `empty` | [D] |
| Excel: "Listar linhas" devolve só 256 linhas sem paginação | Ligue a paginação | [D] |
| Paginação acima do limite (1.850 no perfil Low) corta em silêncio | Confira o perfil do dono e o volume | [D] |
| Excel: data pode vir como número de série | `dateTimeFormat` e conferir saída real | [E] |
| Coluna auxiliar de data ("DATA 2") para contornar formato: frágil se alguém a remover | Coloque no contrato | [R] |
| Espaço nas bordas cria dois grupos e buscas sem resultado | `trim` ao ler; contrato | [D/E] |
| Apóstrofo quebra filtro OData | `replace` (`padroes/filtro-odata-seguro.json`) | [E] |
| Colunas do SharePoint com nome interno codificado e truncado (`..._x00`) | Copie de uma saída real; não digite | [R] |

## 3. Excel como fonte

| Armadilha | O que fazer | |
|---|---|---|
| Arquivo bloqueado por até 6 min depois do uso pelo conector | Evite escritas seguidas; retry | [D] |
| Escrita concorrente de outros clientes não é suportada | Para muitas escritas, use lista | [D] |
| Limite de 25 MB e 100 chamadas/min por conexão | Confira no desenho | [D] |
| `retryPolicy: none` em leitura: uma instabilidade perde a execução | Política exponencial | [R] |
| Alteração pode levar até 30 s para valer | Não leia logo depois de escrever | [D] |

## 4. E-mail

| Armadilha | O que fazer | |
|---|---|---|
| "Caixa compartilhada" com endereço pessoal | Confira a caixa; a operação é para caixas compartilhadas do M365 e não funciona com caixa convertida de pessoal | [D] |
| Permissão recém-dada na caixa falha | Pode levar cerca de 2 horas para replicar | [D] |
| 504 no envio: repete até 4 vezes, e **duplicidade é possível** | Confira antes de reenviar | [D] |
| Reenviar a execução duplica para todos | Log de envios, ou runbook | [E] |
| Destinatário vazio ou inválido | Validar antes | [E] |
| Cc fixo dentro do laço: cada pessoa em Cc recebe uma mensagem por grupo | Combine com o dono; talvez um resumo único | [R] |
| Pede resposta na "coluna de observação" de uma tabela de e-mail, e ninguém consolida | Defina quem lê; prefira um formulário | [R] |
| `<style>` em bloco pode ser ignorado em alguns clientes | Estilo inline | [E] |

## 5. Gatilho

| Armadilha | O que fazer | |
|---|---|---|
| `startTime` com `Z` e `timeZone`: o `Z` faz o fuso ser ignorado (doc. do Logic Apps) | Tire o `Z`; confira o horário real | [D] |
| Recorrência mensal cai em fim de semana (dia 10 foi sábado em out/2026) | Decida com o dono | [R] |
| Polling, ao religar, processa o que acumulou | Considere antes de desligar | [D] |
| Controle de concorrência do gatilho não se desfaz | Decida antes de ativar | [D] |
| Documentação diverge sobre o paralelismo padrão ao ligar a concorrência (25 × 1) | Defina um valor explícito | [D] |

## 6. Limites e desligamento

| Armadilha | O que fazer | |
|---|---|---|
| Fluxo desliga sozinho: 14 dias falhando; 90 dias sem acionamento, salvo Premium/capacidade | Runbook; aviso vai aos donos 30 dias antes | [D] |
| Histórico de execuções some em 30 dias | Guarde o que importa | [D] |
| Dono sai da organização: fluxo vai ao perfil Low | Coproprietário; plano de conexões | [D] |
| Conexões em uma só conta: ponto único de falha | ADR de conta de serviço, se a TI aceitar | [R] |
| Fora de solução, não há troca de proprietário no lugar | Considere isso ao escolher solução | [D] |

## 7. Pacotes

| Armadilha | O que fazer | |
|---|---|---|
| Admin ligou "Create in Dataverse solutions": pacotes fora de solução não importam | Confirme antes de planejar | [D] |
| Importar exige Environment Maker; exportar exige ser dono ou coproprietário; requer cookies de terceiros | Confira | [D] |
| Conexão nova não nasce do JSON | Crie a ação no designer e exporte | [D/E] |
| *Update* em produção sem teste | Primeiro *Create as New* em teste | [E] |
| `.zip` feito à mão no Windows pode gerar caminhos inválidos | Use `pacote.py` | [E] |

## 8. Processo com agentes

| Armadilha | O que fazer | |
|---|---|---|
| "Passou no lint" tratado como "funciona" | Lint vê a definição, não o serviço | — |
| Agente corrige o texto ou a regra por conta própria | Divergência é reportada (Artigo VIII) | — |
| Edição no designer perdida ao importar a versão do repositório | `flowdiff` antes de importar | — |
| Agentes novos não aparecem na sessão em curso | Reinicie a sessão | [R] |
| Skill ou MCP de terceiro com aprovação automática | `metodologia/ecossistema.md` | — |
