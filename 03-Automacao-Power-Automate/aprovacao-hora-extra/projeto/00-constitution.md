# Constitution — Framework de automação no Power Automate

Princípios inegociáveis que governam como os agentes constroem qualquer automação neste framework. Os gates em `checklists/` fazem cumprir estes artigos.

## Artigo I — Processo antes do fluxo (NON-NEGOTIABLE)

Nenhuma ação é criada antes de existir um `automacao-brief` aprovado (`templates/automacao-brief-tmpl.md`): o problema, o dono do processo, o gatilho, as exceções, o que acontece quando falha e como saberemos que deu certo.

**Por quê:** automatizar um processo mal entendido só faz o erro acontecer mais rápido e para mais gente.

## Artigo II — Falha visível (MUST)

Toda automação trata erros e avisa um responsável nomeado. Consulta vazia, destinatário ausente ou dado inválido são tratados como condição do processo; não podem terminar como "sucesso" sem que nada tenha acontecido.

**Por quê:** o pior defeito de uma automação é parar de funcionar sem que ninguém perceba.

## Artigo III — Reexecução segura (MUST)

Reexecutar não pode duplicar efeito (e-mail, registro, cobrança) sem decisão explícita registrada. Se a idempotência não compensar, o runbook diz como reexecutar sem dano.

**Por quê:** falha parcial é normal, e a primeira reação de quem opera é reenviar.

## Artigo IV — Contrato de dados (MUST)

Toda fonte tem contrato: colunas, tipos, chave, cobertura e dono (`qualidade/contrato-dados.json`). Mudança de estrutura é detectada antes da execução, não pelo usuário final.

**Por quê:** no Power Automate uma coluna renomeada pode virar valor vazio, e o fluxo segue sem erro.

## Artigo V — Prévia antes de construir (MUST)

Tudo o que uma pessoa vai receber (e-mail, cartão, aprovação) passa por uma prévia aprovada pelo usuário (`previas/`), com dados fictícios ou anonimizados, antes de virar ação.

**Por quê:** corrigir texto e formato depois de implantado custa uma nova rodada de teste; na prévia custa minutos.

## Artigo VI — Definição versionada (MUST)

A fonte da verdade é `fluxos/<nome>/definition.json`, com histórico no Git. Alteração feita no designer é exportada e comparada (`flowdiff`) antes de seguir. Toda mudança passa pelo `flowlint`.

**Por quê:** sem versão não há revisão, comparação nem volta atrás; o histórico de execuções guarda só 30 dias.

## Artigo VII — Nada muda sem confirmação (NON-NEGOTIABLE)

Agente não cria, altera, liga, desliga, exclui nem compartilha fluxo ou conexão, nem envia mensagem real, sem pedido explícito para aquela ação naquele ambiente. O padrão é preparar o pacote e deixar a importação com o usuário. Teste usa destinatários de teste. Produção só depois do gate de publicação.

**Por quê:** um fluxo errado envia centenas de e-mails em segundos, e isso não se desfaz.

## Artigo VIII — Sem invenção (MUST)

Agente não inventa regra de negócio, destinatário, prazo, limite do serviço nem causa de falha. O que falta vira pergunta com recomendação. Fato técnico cita fonte; sugestão é rotulada "(sugestão)". Sem execução para olhar, diz-se "sem evidência".

**Por quê:** uma regra plausível e inventada passa nos testes e falha com o usuário real.

## Artigo IX — Continuidade (MUST)

Toda automação em produção tem dono e substituto, coproprietário, runbook e plano para quando o proprietário das conexões sair ou trocar de senha.

**Por quê:** segundo a Microsoft, um fluxo cujo dono sai da organização volta ao perfil de desempenho mais baixo; na prática, as conexões dessa conta também param.

## Artigo X — Dados internos protegidos (MUST)

Definições e exportações têm e-mails, IDs e caminhos internos. Repositório sempre privado; planilhas, exportações e relatórios fora do Git. Conteúdo só sai da máquina anonimizado (`ferramentas/sanitizar.py`) e revisado. Serviço de terceiros que receba dados do tenant precisa de aprovação da TI, registrada em ADR.

**Por quê:** o que foi publicado não volta, mesmo depois de apagado.

---

**Gates automáticos:** cada fase tem um checklist em `checklists/`. Item obrigatório (🔴) em aberto = fase não concluída; sinalize ao usuário antes de seguir.
