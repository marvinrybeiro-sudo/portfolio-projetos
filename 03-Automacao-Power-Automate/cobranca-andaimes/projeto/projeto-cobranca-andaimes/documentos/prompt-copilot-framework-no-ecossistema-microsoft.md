# Prompt para o Copilot: dá para ter um framework agêntico de Power Automate dentro do ecossistema Microsoft?

> Como usar: cole o **Prompt completo** no Copilot. Se ele responder com generalidades, use as **perguntas de aprofundamento**. A **checklist para a TI** está no fim. Confira as afirmações do Copilot na documentação oficial (Microsoft Learn) antes de decidir: ele pode errar sobre o que está em preview e sobre licenças.

---

## Prompt completo

Você é um arquiteto da Power Platform e do Microsoft 365 Copilot. Preciso de uma análise de viabilidade **técnica, de licença e de governança**, e peço que seja honesto sobre o que você não sabe.

### O que eu tenho hoje (fora do ecossistema Microsoft)

Construí um framework agêntico para desenvolver e manter fluxos do Power Automate. Ele roda localmente, com uma ferramenta de agentes de código, e tem estas peças:

1. **Constituição**: 10 regras inegociáveis. Por exemplo: nada muda no serviço sem confirmação humana; todo fluxo precisa de tratamento de falha visível e de reexecução segura; nunca inventar regra de negócio; dados internos não saem da empresa.
2. **Ciclo de vida em fases com gates**: descoberta, arquitetura, dados e regras, prévia aprovada, construção, testes, publicação e operação. Cada fase tem um checklist e um critério para passar.
3. **15 agentes especialistas**, cada um com uma função e instruções próprias: descoberta, arquitetura, dados, construção do fluxo, mensagens de e-mail, testes, diagnóstico de falhas, governança e versionamento. Há também uma equipe de revisão independente, que não pode editar o que revisa.
4. **7 skills**: bases de conhecimento carregadas sob demanda, sobre a definição de fluxos, expressões, padrões de confiabilidade, limites dos conectores, ALM, diagnóstico e escrita de mensagens.
5. **Ferramentas determinísticas, em Python, sem rede**:
   - um *linter* com 40 regras que lê a definição de um fluxo (JSON) e aponta erros, com correção sugerida;
   - gerador de documentação e diagramas;
   - comparador de versões de fluxo pelo significado;
   - verificador de contrato de dados contra uma planilha;
   - empacotador de pacote de importação;
   - anonimizador de dados antes de compartilhar.
6. **Ganchos de segurança** que rodam automaticamente: revisam o arquivo depois de cada gravação e pedem confirmação antes de qualquer ação que altere o serviço.
7. **Templates** (brief, desenho, especificação, plano de testes, plano de publicação, manual de operação) e **memória persistente** entre sessões.
8. **Fragmentos reutilizáveis de fluxo**, como try/catch, nova tentativa com espera crescente, consulta vazia e idempotência.

O que ele faz de ponta a ponta: lê um fluxo exportado, diagnostica, projeta a mudança com ADRs, valida dados e regras, gera prévia dos e-mails, constrói a definição, testa por simulação e monta o pacote para importar. **Nada disso toca o serviço sem ação humana.**

### O que eu quero saber

Quero ter **algo equivalente dentro do ambiente Microsoft da minha empresa**, ou o mais próximo possível. Para cada peça acima (1 a 8), diga:

- **Qual recurso Microsoft cumpre esse papel**, ou se não há equivalente. Considere, por exemplo: Copilot Studio (agentes, conhecimento, ferramentas, orquestração entre agentes), Agent Builder e agentes declarativos do Microsoft 365 Copilot, Copilot no Power Automate, GitHub Copilot (instruções personalizadas, agentes, prompts reutilizáveis, MCP, ganchos), Power Platform CLI, Dataverse, ALM e Pipelines da Power Platform, Azure DevOps ou GitHub Actions para executar verificações automáticas. Cite outros recursos que você conheça e que façam mais sentido.
- **Status:** disponível em geral (GA), preview ou apenas planejado. Se não tiver certeza, diga.
- **Licença necessária**: quem constrói e quem usa. Diga o que exige Copilot Studio, Power Apps Premium, Power Automate Premium ou licença de pagamento por uso, e o que funciona com Microsoft 365 padrão.
- **Configurações do administrador** necessárias: ambientes, ambientes gerenciados, políticas de dados (DLP), controle de conectores, permissões de criação, publicação de agentes.
- **Limitações** que eu precisaria conhecer: volume, tempo de execução, o que o agente não pode fazer, o que dá para rodar sem instalar nada na máquina.

Depois, responda:

1. **Dá para reproduzir o conjunto todo?** Se não, qual é a melhor combinação possível e o que se perde. Em especial:
   - **ferramentas determinísticas** (verificar a definição de um fluxo contra regras, comparar versões, validar uma planilha). Isso rodaria onde? Em ação do Power Automate, em Azure Function, em pipeline, num ambiente de código? O que exige licença ou aprovação extra?
   - **ganchos e confirmação humana antes de alterar o serviço.** Há mecanismo equivalente? Por exemplo, aprovações do Power Automate, fluxos de aprovação ou pipelines com aprovação.
   - **agentes com papéis separados**, incluindo um revisor independente que não pode editar. Como modelar isso no Copilot Studio ou em agentes do Microsoft 365?
   - **memória entre sessões** e **versionamento das instruções** do agente.
2. **Um agente consegue criar ou editar fluxos do Power Automate diretamente?** Em que condições, com quais permissões e com qual nível de controle? O que ele pode fazer em ambiente de desenvolvimento e o que deveria ficar só com um humano?
3. **Onde ficam os dados e as instruções?** Os dados internos da empresa saem do tenant? O que o Copilot guarda, e por quanto tempo? Como garantir que as definições de fluxo, que trazem e-mails e IDs, continuem dentro do tenant?
4. **Arquitetura recomendada** em 3 níveis, do mais simples ao mais completo, com o que cada um entrega, o esforço, o que cada um exige da TI e os riscos.
5. **O que eu devo pedir à TI**, em ordem de prioridade: permissões, ambientes, licenças, liberações de política de dados, repositório e ferramentas na máquina.
6. **Principais riscos** de governança e segurança, e como mitigá-los: agentes que alteram fluxos de produção, injeção de instruções por conteúdo de e-mail ou documento, vazamento de dados, dependência de uma só pessoa.

### Minhas restrições

- Ambiente corporativo, com governança e políticas de dados da empresa.
- Eu tenho (ou posso ter) licença Premium como construtor. **Quem vai usar as soluções tem só Microsoft 365 padrão.**
- Hoje a máquina não tem Node.js nem a CLI da Power Platform instalados, e instalar exige aprovação da TI.
- Os dados são internos. Nada pode ir para serviços fora do tenant sem aprovação.
- O resultado precisa ser **explicável para a TI e para a gestão**, em linguagem de negócio.

### Formato da resposta

1. Um **resumo de 5 linhas** com a resposta direta: dá, dá em parte ou não dá.
2. Uma **tabela**: peça do meu framework, equivalente Microsoft, status (GA ou preview), licença, o que se perde.
3. As **3 arquiteturas** (item 4), numa tabela comparativa.
4. A **lista de pedidos à TI** (item 5), com prioridade.
5. Os **riscos** (item 6).
6. No final, **três seções separadas**: "Tenho certeza", "Não tenho certeza, confirmar na documentação" e "Não sei". Para cada afirmação importante, **cite a fonte** (página do Microsoft Learn) e a data da página, quando possível.

Não invente nome de recurso nem de comando. Se um recurso puder ter mudado de nome, diga isso.

---

## Perguntas de aprofundamento (use depois da primeira resposta)

1. "Mostre o passo a passo para criar, no Copilot Studio, um agente que **só leia** a definição de um fluxo exportado e aponte problemas de confiabilidade, sem poder alterar nada. Quais permissões ele precisa?"
2. "Como faço para o agente **só propor** a mudança num fluxo e exigir **aprovação humana** antes de qualquer alteração? Dá para usar o fluxo de aprovação do Power Automate?"
3. "Onde rodo a verificação determinística das regras? Compare: ação do Power Automate com código, Azure Function, pipeline no Azure DevOps ou GitHub Actions. Qual exige menos licença e menos aprovação da TI?"
4. "O que o **GitHub Copilot** (instruções personalizadas, agentes e prompts reutilizáveis) consegue fazer no VS Code que o Copilot Studio não consegue, e vice-versa, para este caso?"
5. "Como organizar uma **equipe de agentes** (descoberta, arquitetura, construção, revisão) no Copilot Studio? Um agente pode chamar outro? Quais são os limites?"
6. "Qual o **custo** aproximado de cada arquitetura (licenças, capacidade, consumo)? Se não souber o preço oficial, diga como eu cotaria."

---

## Checklist para levar à TI (pode ser enviada junto)

| # | Pergunta | Por que importa |
|---|---|---|
| 1 | Existe um ambiente de **desenvolvimento** separado do de produção, onde eu possa criar fluxos e agentes? | Nada do que é testado deve tocar produção |
| 2 | Quais **licenças** eu tenho e quais os usuários finais têm? Existe Copilot Studio no tenant? | Define o que é viável |
| 3 | O Copilot Studio e os agentes do Microsoft 365 Copilot estão **habilitados** para criação? Há restrição de quem publica? | Sem isso, não há agentes |
| 4 | Qual a **política de dados (DLP)** e quais conectores estão liberados? | Decide o que o agente e os fluxos podem usar |
| 5 | Posso instalar **Node.js, Git e a CLI da Power Platform** na máquina? Há proxy para o npm? | Necessário para ferramentas locais e ALM |
| 6 | Há **repositório Git privado** corporativo (Azure DevOps ou GitHub)? | Versionar fluxos, instruções e ferramentas |
| 7 | Os dados e as conversas do Copilot ficam **dentro do tenant**? Qual a retenção? | Dados internos e confidencialidade |
| 8 | Existe **conta de serviço** para as conexões dos fluxos? | Evita fluxo preso a uma pessoa |
| 9 | Pipelines e **ambientes gerenciados** estão disponíveis para promoção entre ambientes? | ALM e publicação controlada |
| 10 | Quem **aprova** o uso de ferramentas de IA para gerar ou alterar fluxos? | Governança |
