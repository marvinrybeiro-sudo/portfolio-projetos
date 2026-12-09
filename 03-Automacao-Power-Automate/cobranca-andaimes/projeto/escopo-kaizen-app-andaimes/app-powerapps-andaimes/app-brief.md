# App Brief — Gestão de Andaimes (Power Apps)

> Fase 1 — Discovery. Brief revisado e aprovado pelo solicitante; as pendências marcadas abaixo permanecem abertas e não devem ser tratadas como regras confirmadas.

## Problema de Negócio

**O que estamos resolvendo?**  
Decisões mensais sobre andaimes montados hoje são coletadas por e-mail e consolidadas manualmente. Isso dificulta acompanhar solicitações de manutenção, desmontagem e remontagem, autorizações e confirmação da execução pela contratada.

**Como é feito hoje (sem o app)?**  
A contratada atualiza uma planilha mensal de andaimes e fechamento de cobrança. A coordenação revisa os itens elegíveis e envia e-mails aos gerentes das áreas. Os gerentes respondem por e-mail se devem manter, desmontar ou solicitar remontagem. A gestão do contrato faz o contato com a contratada.

## Usuários

| Perfil | Quantidade estimada | Frequência de uso | Interno/Externo |
|---|---:|---|---|
| Gerentes jr/sr (mesma role; sr pode atuar como backup) | 70 | Mensal, para consultar e decidir | Interno |
| Coordenação / PC&S (mesmo perfil) | 5 | Mensal e durante as solicitações | Interno |
| Funcionários/supervisores da contratada | 5 | Para consultar itens e registrar execução | Externo |
| Administradores | 3 | Administração e acompanhamento | Interno |

## Ambiente de Uso

- Dispositivos: celular e computador.
- Precisa funcionar offline/campo? Sim. Viabilidade de uso offline e sincronização é pendência técnica para validação na arquitetura.
- Perfis e ações offline: pendentes; não presumir funcionamento offline nesta rodada.
- Gerentes veem somente itens das áreas associadas. A permissão efetiva nas listas ainda precisa ser desenhada e validada com a TI.

## Dados Envolvidos

- Planilha mensal da contratada, dados dos andaimes, fechamento, classificação, área, gerente, status, solicitações, justificativas, datas previstas, aprovações, confirmações de execução, autoria e histórico.
- A planilha de controle receberá `id_projeto`, numérico e obrigatório; precisão/formato e regra de validação serão confirmados na planilha atualizada.
- Fonte desejada para o app: listas do SharePoint. A planilha permanece como entrada mensal.
- O solicitante autorizou que a contratada veja preço e valor; escopo final dos demais campos e permissões ainda precisa ser validado com TI/gestão.
- Volume estimado: cerca de 600 linhas por fechamento, conforme escopo existente; confirmar volume atual e retenção.
- Classificações elegíveis/excluídas e equivalências: **pendente de definição pelo solicitante**. O solicitante indicou exclusões como “FIXO, HH NORMAL AUT”, cuja correspondência com os valores existentes na planilha deve ser confirmada antes de construir a regra.

## Processo: Estruturado ou Fluido?

Processo estruturado e mensal:

1. A contratada entrega a planilha mensal.
2. O administrador importa o fechamento; a coordenação revisa os itens elegíveis.
3. No ciclo definido no escopo existente, a importação ocorre no dia 09, os gerentes são notificados no dia 10 e o prazo de decisão é até o dia 16.
4. Gerentes jr/sr registram uma das decisões:
   - **Manter:** o andaime continua montado e entra no fechamento seguinte.
   - **Desmontar:** solicitação segue diretamente para a contratada.
   - **Remontar:** passa pela coordenação para autorização e envio à contratada; é necessária nova data prevista de desmontagem.
5. Se o gerente não decidir até o prazo, o item fica pendente e não gera ação automática.
6. A contratada acessa o app para consultar o que continuará montado e as solicitações aplicáveis, além de registrar a confirmação da desmontagem e da remontagem.

**Notificações já identificadas:**

- E-mail aos gerentes com link para o app/painel.
- Aviso à coordenação quando os gerentes alterarem o status de um andaime.
- Aviso à coordenação quando a contratada confirmar uma desmontagem.
- Notificações à contratada conforme o fluxo aprovado de desmontagem/remontagem.
- Gerentes sr podem escolher receber ou não os e-mails; por padrão, não recebem.

**Feature nova — acompanhamento mensal por coordenador:**

- Cada gerente será associado a um coordenador responsável; um coordenador pode acompanhar vários gerentes.
- No painel da coordenação, por fechamento/mês, mostrar cada gerente associado e seu progresso de resposta: **Pendente** (nenhum item decidido), **Parcial** (alguns itens decididos), **Completo** (todos os itens elegíveis atribuídos decididos) ou **Sem itens elegíveis**.
- Exibir progresso como itens decididos / itens elegíveis, para a coordenação distinguir resposta parcial de conclusão.
- O estado é calculado a partir dos itens e decisões do fechamento. Atribuição da decisão quando o gerente sr atua como backup do jr precisa de regra explícita antes da implementação.

**Campos informados para solicitação:** justificativa e previsão de desmontagem; para remontagem, uma nova previsão de desmontagem. Outros campos ainda podem ser definidos na fase de dados.

## Decisão de Arquitetura

**Tipo de app:** Canvas.

**Justificativa:** interface com painel e formulários próprios, uso em celular e computador, fonte desejada em SharePoint e licenças básicas M365. O requisito offline, o acesso de usuários externos e as permissões efetivas nas listas precisam ser validados antes de confirmar a arquitetura técnica e o pacote de importação.

## Métrica de Sucesso

Meta aprovada: pelo menos 90% dos andaimes com decisão registrada até o dia 16 no segundo ciclo do app. A linha de base será medida antes do piloto.

## Restrições

- Prazo: a definir.
- Orçamento/licenciamento: preferência por licenças básicas M365, sem Dataverse ou conectores premium. Acesso/licenciamento dos cinco usuários externos da contratada precisa de validação da TI.
- Compliance/segurança: gerentes veem apenas áreas associadas; contratada pode ver preço e valor conforme decisão do solicitante. Escopo restante e permissões efetivas devem ser validados com TI; o filtro visual não substitui permissões nas listas.
- O assistente deve preparar os arquivos-fonte e materiais de implantação para o solicitante importar. Formato e viabilidade de uma solution importável serão definidos nas fases de arquitetura e lançamento; nada será publicado no tenant pelo assistente.
- Classificação dos andaimes permanece pendente de definição pelo solicitante.
- O Design System existente da EMPRESAX será reutilizado; não será criada uma identidade visual paralela.

## Integrações

| Sistema | Tipo de integração | Obrigatório para o lançamento? |
|---|---|---|
| SharePoint | Entrada da planilha e listas de dados do app | Sim, sujeito à validação de permissões e acesso externo |
| Outlook / e-mail M365 | Notificações para gerentes, coordenação e contratada | Sim |

## Pendências para as próximas fases

- Confirmar classificação, equivalências e regra de elegibilidade da planilha.
- Validar com TI acesso externo, licenciamento, DLP e segurança das listas SharePoint.
- Definir quais perfis e ações precisam funcionar offline e validar sincronização/conflitos para o volume esperado.
- Definir o dono do processo e o substituto operacional do administrador.
- Confirmar formato de empacotamento/importação da solution e ambientes de desenvolvimento, teste e produção.

---
**Status:** Discovery aprovado para avanço, com pendências técnicas e de regra registradas acima.  
**Aprovado por:** solicitante do projeto, nesta conversa.
