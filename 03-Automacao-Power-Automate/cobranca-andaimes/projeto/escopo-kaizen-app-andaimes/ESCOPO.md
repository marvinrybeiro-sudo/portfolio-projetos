# Escopo do Kaizen: app de cobrança e liberação de andaimes

**Versão:** 0.2, rascunho para a preparação do Kaizen, com as decisões do dono de 09/11/2026
**Data:** 09/11/2026
**Dono do processo e administrador do app:** Marvin Teixeira
**Público:** equipe do Kaizen e patrocinadores (gestão, coordenação de contratos, PC&S, TI/Power Platform e um representante da contratada)
**Uso:** documento interno. Os dados reais ficam nas fontes oficiais; aqui aparecem só números agregados.

> **Como ler:** **Decidido** traz a data e quem decidiu. **Recomendação** é uma proposta, e a decisão é do Kaizen, com a TI quando envolver tecnologia. Números sem linha de base aparecem como **"medir na semana 0"**.

---

## 1. Resumo do Kaizen (A3)

| | |
|---|---|
| **Problema** | Todo mês, cerca de 600 linhas de andaimes alugados precisam de uma decisão: desmontar ou manter. Hoje a decisão depende de e-mail, de planilha copiada à mão e de cadastro incompleto. Cerca de 1 em cada 4 linhas não tem destinatário, as respostas ficam espalhadas na caixa de entrada e não se sabe quem decidiu o quê. Andaime que não é mais necessário continua montado e continua sendo pago. |
| **Objetivo** | Os gerentes, **jr e sr**, entram num app e veem **só os andaimes das áreas deles**. Para cada item, um por um ou em lote, registram **liberar a desmontagem** ou **manter**; manter exige justificativa e nova data. A coordenação acompanha em tempo real, e a contratada recebe a lista do que foi liberado. |
| **Resultado esperado** | Decisão rastreável (quem, quando e por quê) para 100% dos andaimes do mês. Fim da cópia manual e das respostas por e-mail. Menos dias de aluguel pagos por andaime ocioso. Metas na seção 8. |
| **Decisões do dono (09/11/2026)** | (1) A planilha fica **numa pasta do SharePoint**. (2) Só **licenças básicas** do Microsoft 365. (3) Quem importa é o **Marvin**, dono e administrador do app. (4) A Contratada-C é contratada: **a empresa define o layout** e comunica; a Contratada-C não acessa o app. (5) **Gerente jr e gerente sr** decidem. |
| **Escopo do evento** | Mapear o processo atual e o futuro, confirmar a fonte de dados e o modelo de segurança, definir como jr e sr decidem juntos e testar um protótipo com gerentes. O MVP é construído depois, em outra pasta, com um framework de desenvolvimento de Power Apps. |
| **Ponte** | Até o app ficar pronto, a **versão 2 do fluxo de e-mail** (em construção) já envia só o que a coordenação marcou, por área e responsável, sem envio duplicado, e avisa sobre problemas de cadastro. |

---

## 2. Situação atual (as-is)

### Como funciona hoje

1. A **contratada (Contratada-C)** lança na planilha de controle (PLANILHA FINANCEIRA ANDAIME) os andaimes de cada **fechamento** mensal. O andaime que continua montado entra como linha nova a cada mês.
2. No **dia 09**, o fechamento é **copiado à mão** para a aba REPORT EMAIL.
3. A **coordenação** analisa linha por linha e marca **ENVIAR** ou **NAO ENVIAR**. Essa marcação entra na versão 2 do fluxo.
4. No **dia 10**, um fluxo do Power Automate (a automação que dispara os e-mails) envia **um e-mail por área** ao gerente responsável, com a tabela dos andaimes.
5. O gerente **responde por e-mail** e preenche a coluna de observação quando precisa manter o andaime.
6. **Sem manifestação até o dia 16**, o andaime é tratado como liberado para desmontagem.

### Dores, com evidências da análise de 09/11/2026

| Dor | Evidência | Efeito |
|---|---|---|
| Volume manual | Cerca de 600 linhas por mês (618 no fechamento de 08/2026), em 15 a 20 grupos de área e responsável | Muita triagem num prazo curto (cópia no dia 09, envio no dia 10) |
| Linhas sem destinatário | **26%** das linhas do extrato de 08/2026 (160 de 618) ficariam sem responsável. A maior parte é de uma única área sem cadastro; 8 áreas usadas não estão na lista de responsáveis | A cobrança não chega a ninguém |
| Grafias diferentes | A mesma área escrita de 5 formas; classificações como "HR NORMAL" e "HORA NORMAL"; status com maiúsculas e minúsculas misturadas | Filtros e cruzamentos falham sem que ninguém perceba |
| Validação incompleta | As listas suspensas da planilha não cobrem a tabela inteira | Entram valores fora do padrão |
| Identificação fraca | A TAG do andaime se repete (497 TAGs repetidas na tabela principal), até dentro do mesmo fechamento | Difícil apontar "qual andaime" numa resposta |
| Cadastro desatualizado | A lista de responsáveis do SharePoint chega à planilha por uma consulta (Power Query) que alguém precisa atualizar à mão | O e-mail pode ir para quem já mudou de área |
| Cópia manual | A REPORT EMAIL é montada à mão todo mês | Retrabalho e risco de mês errado ou de linhas que sobram |
| Resposta sem rastreio | As decisões ficam em respostas de e-mail | Não se sabe quem respondeu, quando, nem o que decidiu; consolidar para a Contratada-C é manual |
| Envio sem filtro | O fluxo atual envia tudo o que está no extrato e reenvia tudo se for executado de novo | Cobrança indevida e e-mails duplicados |
| Sem visibilidade | Não existe painel de pendências por área ou gerente | A gestão só vê o problema na fatura |

### O que já está sendo feito (versão 2 do fluxo)

- Envia só as linhas marcadas **ENVIAR** do fechamento do mês anterior, nas classificações cobradas (hora normal, hora extra, noturno e recobrança).
- Agrupa por área e responsável (só o gerente jr recebe) e não reenvia o que já foi enviado no mês.
- Manda um **lembrete** ao dono no dia 09 e um **resumo** no dia 10, com linhas sem destinatário, linhas sem análise e falhas.

A versão 2 resolve o envio. **Não resolve** a coleta da decisão do gerente, que continua por e-mail. Essa é a lacuna que o app preenche.

---

## 3. Situação futura (to-be)

### Jornada por papel

| Papel | O que faz no futuro | Onde |
|---|---|---|
| **Contratada-C (contratada)** | Entrega a **planilha de dados do fechamento** no **layout fixo definido pela empresa** e salva numa **pasta do SharePoint**. **Não acessa o app.** Recebe de volta a **lista de andaimes liberados para desmontagem** | Pasta do SharePoint (entrada); e-mail ou arquivo (saída) |
| **Marvin: importação e administração (dia 09)** | Importa a planilha da pasta para a fonte do app, o que substitui a cópia manual para a REPORT EMAIL. A importação valida o layout e as regras, rejeita o que está fora do padrão, gera um relatório de pendências e impede importar o mesmo fechamento duas vezes. Como administrador, mantém o cadastro de áreas e responsáveis | App (área do administrador) |
| **Coordenação de contratos** | Resolve as pendências da importação, faz a **triagem** (o que vai para análise dos gerentes) e acompanha o andamento por área | App, na visão da coordenação |
| **Gerente jr** | Recebe a notificação com **link direto**, entra no app e vê **só os itens das áreas dele**. Para cada andaime decide **liberar a desmontagem** ou **manter**; manter exige justificativa e **nova data prevista**. Pode decidir vários itens de uma vez | App (celular ou computador) |
| **Gerente sr** | Vê **todas as áreas sob ele**, com as decisões dos jr. Pode decidir ou alterar até o prazo, se a recomendação da Q14 for aceita | App |
| **Prazo** | Continua: sem decisão até o dia 16, vale a regra contratual de hoje (liberado). O app mostra quantos dias faltam | App e notificação |
| **Gestão / PC&S** | Acompanha um painel: decididos e pendentes por área e gerente, andaimes mantidos e justificativas | Painel no app, ou relatório |

### Diagrama

```mermaid
flowchart LR
    Contratada-C[Contratada-C salva a planilha<br/>no layout fixo<br/>na pasta do SharePoint] --> IMPORT[Marvin importa no dia 09<br/>valida layout e regras]
    IMPORT -->|Fechamento já importado| BLOQ[Bloqueia: não duplica]
    IMPORT -->|Linhas com problema| PEND[Relatório de pendências]
    IMPORT -->|Linhas válidas| LISTAS[(Listas do SharePoint<br/>fonte do app)]
    PEND --> TRIAGEM
    LISTAS --> TRIAGEM[Coordenação faz a triagem]
    TRIAGEM --> NOTIF[Notificação com link<br/>gerentes jr e sr]
    NOTIF --> JR{Gerente jr decide}
    JR -->|Liberar| LIB[Liberado para desmontagem]
    JR -->|Manter| MAN[Mantido: justificativa<br/>+ nova data]
    SR[Gerente sr revisa<br/>até o dia 16] -.->|pode alterar| JR
    JR -->|Sem resposta até o dia 16| LIB
    LIB --> EXPORT[Lista liberada<br/>enviada à Contratada-C]
    MAN --> PAINEL[Painel da gestão]
    LIB --> PAINEL
```

O gerente sr revisando a decisão do jr depende da Q14. A fonte do app em listas do SharePoint depende da Q12.

---

## 4. Escopo do MVP

| Dentro do MVP | Fora do MVP (fica para depois, ou nunca) |
|---|---|
| **Importação da planilha da pasta do SharePoint** pelo Marvin no dia 09, com validação, relatório de pendências e proteção contra importação duplicada. Substitui a cópia manual para a REPORT EMAIL | Faturamento, medição e cálculo de valores (continuam na planilha) |
| Triagem da coordenação (enviar ou não para análise) | Integração com SAP ou outros sistemas corporativos |
| Tela do gerente jr com os itens dele e a decisão Liberar / Manter | **Acesso da Contratada-C ao app.** Decidido pelo dono em 09/11/2026: a Contratada-C entrega a planilha e recebe a lista, mas não entra no app |
| Visão do gerente sr com todas as áreas dele e a regra de decisão jr/sr (Q14) | Aprovação obrigatória por mais de um nível (por exemplo, até o gerente executivo) |
| Justificativa obrigatória e nova data prevista ao manter | Dataverse e conectores premium. **Decidido:** só licenças básicas |
| Histórico de decisões (quem, quando, o quê, papel jr/sr) | Fotos, anexos e inspeção de campo |
| Notificação com link e lembrete antes do prazo | Aplicativo offline |
| Visão da coordenação por área e gerente | Gestão do cadastro de preços e contratos |
| Envio da lista liberada para a Contratada-C, por e-mail ou arquivo | Relatórios avançados de BI (o painel do MVP é simples) |
| Cadastro de áreas e responsáveis (jr e sr) mantido num só lugar, pelo administrador | Reescrever a planilha financeira da Contratada-C |

---

## 5. Requisitos do MVP

**Prioridade:** **O** = obrigatório para o MVP; **D** = desejável.

### Funcionais

| # | Requisito | P | Critério de aceite |
|---|---|---|---|
| F01 | Entrar com a conta Microsoft 365 da empresa, sem senha nova | O | Um gerente de teste entra com a conta corporativa e não vê tela de cadastro |
| F02 | O **gerente jr** vê os andaimes das áreas dele no fechamento aberto, e o **gerente sr** vê todas as áreas sob ele | O | Com gerentes de teste, cada jr vê só os seus itens; um jr com 2 áreas vê as duas, separadas; o sr vê todas as áreas dos seus jr |
| F03 | Decisão por item: **Liberar** ou **Manter** | O | A decisão fica gravada e aparece no histórico com usuário, papel (jr ou sr), data e hora |
| F04 | Manter exige justificativa e nova data prevista | O | Sem justificativa ou sem data, o app não deixa salvar |
| F05 | Decisão em lote (selecionar vários e liberar) | O | Liberar 20 itens de uma vez grava 20 decisões com o mesmo autor e horário |
| F06 | Prazo visível (dias até o dia 16) e pendentes em destaque | O | A tela inicial mostra o prazo e a quantidade de pendentes |
| F07 | Notificação com link no início do ciclo e lembrete antes do prazo, para jr e sr | O | O gerente recebe o link e, ao clicar, cai na lista dele |
| F08 | Visão da coordenação: triagem, andamento por área e gerente, itens sem responsável | O | A coordenação vê o total e os pendentes por área e encontra as linhas sem responsável |
| F09 | Lista liberada para a Contratada-C, que não acessa o app | O | Depois do prazo, a Contratada-C recebe por e-mail ou arquivo a lista dos andaimes liberados do fechamento |
| F10 | Histórico e auditoria: alteração de decisão registra antes e depois | O | Quando o sr muda a decisão do jr, a decisão anterior continua no histórico |
| F15 | Importação da planilha da pasta do SharePoint pelo **administrador (Marvin)** | O | No dia 09, o Marvin importa o fechamento a partir da pasta. Não há cópia manual para a REPORT EMAIL |
| F16 | Validação na importação | O | A importação confere as colunas obrigatórias e os nomes do layout, a classificação (lista oficial e equivalências), a área cadastrada e o fechamento esperado (mês anterior). Planilha fora do layout é rejeitada inteira, com o motivo. Linhas com problema geram um relatório de pendências |
| F17 | Proteção contra importação duplicada | O | Reimportar um fechamento já importado é bloqueado. Substituir só por ação explícita do administrador, que fica registrada |
| F18 | Regra de decisão entre jr e sr (Q14) | O | Recomendação (b): o jr decide e o sr pode alterar até o dia 16; cada alteração fica no histórico com o papel de quem decidiu |
| F11 | Cadastro de áreas e responsáveis (jr, sr e substituto) editável pelo administrador | O | O Marvin inclui uma área nova, com jr e sr, sem depender de planilha. Passou para obrigatório, porque é a base da F02 |
| F12 | Painel da gestão: decididos e pendentes, mantidos e motivos | D | Mostra os indicadores da seção 8 do fechamento corrente |
| F13 | Comentário do gerente visível para a coordenação | D | O comentário aparece na visão da coordenação |
| F14 | Delegação (gerente em férias indica substituto) | D | O substituto vê os itens no período informado |

### Não funcionais

| # | Requisito | P | Critério de aceite |
|---|---|---|---|
| N01 | **Segurança conforme a opção escolhida na seção 7**, nunca só na tela | O | Teste de acesso direto à lista, fora do app, com um gerente de teste: o resultado bate com a opção escolhida |
| N02 | Funciona no celular e no computador | O | A tela do gerente pode ser usada num celular comum |
| N03 | Volume: cerca de 600 linhas por mês e pelo menos 12 meses de histórico, **sem esbarrar nos limites de consulta do Power Apps** | O | As telas usam só filtros delegáveis às listas do SharePoint. A lista do gerente traz todos os itens dele, e não só os primeiros 500 ou 740 |
| N04 | Rastreabilidade: nenhuma decisão é apagada | O | O usuário final não consegue excluir uma decisão |
| N05 | Continuidade: o app e os fluxos têm **coproprietário**, e as conexões não dependem de uma pessoa só | O | Pelo menos 2 donos; substituto do Marvin nomeado (Q15) |
| N06 | Só conectores padrão, aprovados pela política de dados da TI (DLP) | O | Usa apenas SharePoint, Office 365 Users e Outlook (mais Excel, só na importação). Nenhum conector premium |
| N07 | Usabilidade: o gerente decide 20 itens em menos de 5 minutos | D | Medido no teste do Kaizen |

---

## 6. Dados

### Onde ficam os dados

**Decidido (dono, 09/11/2026), resposta literal:** "planilha em uma pasta no SharePoint".

**Interpretação:** a planilha da Contratada-C chega numa **pasta do SharePoint**, que é a **entrada** do processo. Falta decidir onde o app guarda e lê os dados. Com só licenças básicas, o **Dataverse está fora**. Restam duas opções:

| Critério | Excel na pasta como base do app | **Listas do SharePoint** como base do app (Excel só como entrada) |
|---|---|---|
| Licença | Básica (M365) | Básica (M365) |
| Consultas com muitos itens | **Fraco:** o conector do Excel não delega filtros ao arquivo, e o app só recebe as primeiras **500 a 740 linhas**. Com cerca de 600 linhas por mês, o histórico de poucos meses já passa disso | **Bom**, com filtros simples (área, fechamento, responsável) que o SharePoint resolve no servidor |
| Vários gerentes gravando ao mesmo tempo | **Não suporta escrita simultânea**: no dia 10, dezenas de gerentes gravam decisões | Suporta |
| Bloqueio de arquivo | **Bloqueia o arquivo** enquanto está em uso, também para a Contratada-C e para quem importa | Não há arquivo para bloquear |
| Segurança por linha | **Não tem** | Não nativa; há opções (seção 7) |
| Auditoria | Não | Criado por, modificado por e versões em cada item |
| Esforço do MVP | Baixo para começar, alto para manter | Médio |
| Risco | **Alto**: perda e sobrescrita de decisões, lentidão, sem segurança | Médio: desenho de permissões e consultas |

**Recomendação forte:** o Excel na pasta é **só a entrada**. A importação grava em **listas do SharePoint**, que passam a ser a fonte da verdade do app. **Ainda falta a confirmação do dono (Q12).**

### Importação da planilha da Contratada-C

| Ponto | Definição |
|---|---|
| Quem importa | **Decidido (dono, 09/11/2026):** o **Marvin**, dono e administrador do app. O mecanismo (botão no app que aciona um fluxo, ou outro) fica para o desenvolvimento |
| De onde | Planilha salva pela Contratada-C numa **pasta do SharePoint** definida pela empresa |
| Quando | **Dia 09**, depois que a Contratada-C salva a planilha. Substitui a cópia manual para a REPORT EMAIL |
| Layout | **Definido pela empresa e comunicado à Contratada-C** (decidido pelo dono em 09/11/2026: "nós definimos como receber"). O **contrato de dados atual** (`qualidade/contrato-dados.json` do projeto do fluxo) é a base da especificação: colunas obrigatórias, nomes exatos, tipos e lista de classificações |
| Validação | Colunas e nomes do layout; classificação na lista oficial (com as equivalências); área cadastrada; fechamento esperado (mês anterior); campos obrigatórios preenchidos |
| Resultado | Planilha fora do layout é **rejeitada inteira**, com o motivo. As linhas válidas entram. As linhas com problema geram um **relatório de pendências** para corrigir ou devolver à Contratada-C |
| Duplicidade | Cada fechamento é importado uma única vez. Reimportar exige ação explícita do administrador e fica registrado |

### Modelo de dados inicial (listas do SharePoint, se a Q12 for confirmada)

| Lista | O que guarda | Observação |
|---|---|---|
| **Fechamento** | Mês de referência, data e autor da importação, arquivo de origem, status (aberto, em decisão, encerrado), prazo (dia 16) | Uma por mês. Base da proteção contra duplicidade |
| **Linha/Andaime** | Fechamento, área, diretoria, TAG, N° OS, tipo, classificação, data de montagem, vigência, solicitante, descrição, metragem, valor, triagem da coordenação, decisão vigente | A TAG **não é única**, então o app usa o ID próprio da lista. Os gerentes só leem |
| **Área-Responsáveis** | Área padronizada, diretoria, **gerente jr**, **gerente sr**, substituto, ativa ou inativa | Lista única de áreas, sem grafias diferentes. Substitui a consulta atualizada à mão. Mantida pelo administrador |
| **Decisão** | Linha, decisão (Liberar ou Manter), justificativa, nova data prevista, autor, **papel (jr ou sr)**, data e hora, origem (app ou prazo vencido) | Só recebe registros novos, nunca apaga: é a auditoria. A decisão que vale é definida pela regra da Q14 |

### Regras herdadas do fluxo, já testadas no projeto do fluxo

| Regra | Conteúdo |
|---|---|
| R01 | Só entra na análise o que a coordenação marcou para envio (triagem) |
| R03 | Classificações cobradas: HR NORMAL, HR EXTRA, PER.NOTURNO EX e RECOBRANÇA, com equivalências (HORA NORMAL → HR NORMAL; HORA EXTRA → HR EXTRA; NOTURNO e NOTURNO EX → PER.NOTURNO EX). FIXO, HH e vazio ficam fora |
| R04 | O responsável precisa ter e-mail válido. Linha sem cadastro vai para correção, não some |
| R05 | O ciclo do dia 10 trata o **fechamento do mês anterior**. Se o fechamento esperado não estiver carregado, nada é disparado e o dono é avisado |
| Demais | Catálogo completo em `qualidade/regras/regras.md`, no projeto do fluxo |

### Pré-requisito: qualidade de cadastro

O app não corrige cadastro ruim, só o torna visível. **Antes do piloto:**
- cadastrar as 8 áreas que faltam, já com gerente jr e sr;
- unificar as grafias das áreas;
- padronizar as classificações na lista oficial;
- estender as validações a toda a tabela.

---

## 7. Segurança e acesso (licenças básicas)

**Decidido (dono, 09/11/2026):** só licenças básicas do Microsoft 365, porque muitos gerentes vão acessar. Consequências:
- não há Dataverse;
- não há conectores premium;
- não há **segurança por linha nativa**;
- o app usa só conectores padrão (SharePoint, Office 365 Users e Outlook).

**Filtrar no app não é segurança.** O app só *mostra* menos itens. Quem tem acesso ao app tem acesso às **listas** por trás dele e pode abri-las direto no SharePoint, ou montar outro app ou fluxo com a própria conexão, e ver tudo o que a permissão da lista libera. A restrição real vem da **permissão no SharePoint**. Há três opções:

| Opção | Como funciona | Custo e limites | Quando faz sentido |
|---|---|---|---|
| **(a) Permissão por item** | O fluxo de importação quebra a herança de cada linha e dá leitura só ao jr e ao sr da área | Muitos itens com permissão única (cerca de 600 por mês, que se acumulam) deixam a lista lenta e esbarram em limites do SharePoint. A Microsoft recomenda poucos milhares de permissões únicas por lista e tem um limite máximo por lista. Exige arquivar fechamentos antigos e um fluxo robusto, e cada mudança de responsável exige refazer as permissões | Quando os dados de uma área **precisam** ficar invisíveis para as outras |
| **(b) Listas separadas por área ou diretoria** | Uma lista por área ou diretoria, com permissão na lista inteira | Muitas listas (dezenas de áreas). App e importação mais complexos, porque precisam juntar várias fontes; as visões da coordenação e da gestão ficam difíceis. Área nova exige lista nova | Quando há poucas diretorias com necessidade real de separação |
| **(c) Dados visíveis entre gerentes, gravação controlada** | Todos os gerentes **leem** as linhas. Só o administrador e a coordenação **editam** as linhas. A lista Decisão aceita que cada usuário **crie** registros e **edite só os próprios**. O autor é gravado pelo SharePoint e não pode ser forjado. Um fluxo confere se o autor é o jr ou o sr da área e marca como inválida qualquer decisão fora da regra | Simples, rápida, sem limite de permissões únicas. **Exige aceitar** que valores e descrições de uma área fiquem visíveis para gerentes de outras áreas | Quando os dados **não são sigilosos** entre gerentes da mesma empresa |

**Recomendação:** a **(c)**, se a gestão e o PC&S confirmarem que os dados não são sigilosos entre gerentes. Ela entrega rastreabilidade forte (quem decidiu, conferido contra o cadastro) com o menor custo e o menor risco técnico. Se houver sigilo, a **(a)**, com arquivamento anual. **A decisão é do Kaizen, com a TI (Q13).**

Também valem:
- **Usuários externos (Contratada-C):** não se aplica ao MVP. Decidido pelo dono em 09/11/2026: a Contratada-C não acessa o app.
- **Arquivo vindo de fora:** a planilha da Contratada-C é dado externo. A importação aceita só o layout definido e não executa nada que venha no arquivo (macros, vínculos).
- **Política de dados (DLP):** a TI confirma que SharePoint, Office 365 Users, Outlook e Excel podem ser usados juntos no ambiente escolhido.
- **Conta de serviço e coproprietário:** os fluxos de importação e notificação devem rodar com **conta de serviço**, ou ter coproprietário. Fluxo preso à conta de uma pessoa para quando ela sai ou muda de função.
- **Dados pessoais:** o app guarda nome e e-mail de gestores e decisões com autoria. Vale a política interna de retenção.

---

## 8. Indicadores do Kaizen

| Indicador | Linha de base | Meta (proposta) | Como medir |
|---|---|---|---|
| % de andaimes do fechamento com decisão registrada até o dia 16 | Medir na semana 0 (hoje não há registro estruturado) | ≥ 90% no 2º ciclo do app | Decisões ÷ linhas triadas |
| Tempo médio entre a notificação e a decisão | Medir na semana 0 | A definir no Kaizen | Data e hora da decisão − data e hora da notificação |
| % de linhas sem responsável | 26% (extrato de 08/2026) | 0% antes do piloto | Linhas sem responsável ÷ linhas do fechamento |
| Horas de trabalho manual por mês (cópia, triagem, consolidação de respostas) | Medir na semana 0 | Reduzir (meta no Kaizen) | Cronometragem com a coordenação e o administrador |
| Andaimes mantidos sem justificativa | Medir na semana 0 | 0% | Decisões "Manter" sem texto |
| % de decisões do jr alteradas pelo sr | Não existe hoje | Acompanhar (sem meta no MVP) | Decisões com papel sr que alteram a do jr |
| Custo de recobrança evitado (dias de aluguel não pagos por desmontagem antecipada) | Medir na semana 0 (definir o método com PC&S) | A definir | Andaimes liberados × dias evitados × preço |

---

## 9. Plano do Kaizen

### Equipe e papéis sugeridos

| Papel | Quem (sugestão) | Responsabilidade |
|---|---|---|
| Patrocinador | Gestão da área | Remove barreiras, aprova metas e recursos |
| Dono do processo e administrador do app | Marvin Teixeira | Conduz, decide prioridades, importa os fechamentos, mantém o cadastro e responde pelos indicadores |
| Substituto do administrador | A definir (Q15) | Importa e administra na ausência do Marvin |
| Facilitador | Melhoria contínua | Método, agenda, A3 |
| Coordenação de contratos | 1 ou 2 pessoas | Triagem, regras, pendências da importação |
| Gerentes usuários | 2 ou 3 gerentes jr de áreas diferentes (um deles com mais de uma área) e 1 gerente sr | Testam o protótipo e validam a jornada e a regra jr/sr |
| TI / Power Platform | 1 pessoa | Ambiente, DLP, permissões do SharePoint, opção de segurança (Q13) |
| PC&S / financeiro | 1 pessoa | Indicador de custo, regra contratual, sigilo dos dados (Q13) |
| Representante da Contratada-C | 1 pessoa | **Recebe** o layout fixo e a data de vigência, e confirma o recebimento. Não usa o app |
| Desenvolvedor do MVP | Quem vai construir na outra pasta | Protótipo e estimativa |

### Preparação (2 a 3 semanas antes)

- Medir as linhas de base da seção 8 (semana 0).
- Corrigir o cadastro (seção 6), já com gerente jr e sr por área, ou ter pelo menos a lista do que falta.
- TI: confirmar ambiente, DLP e as possibilidades de permissão no SharePoint.
- **Comunicar à Contratada-C o layout fixo**, a partir do contrato de dados, com a **pasta do SharePoint** e a **data de vigência**. Pedir uma planilha de exemplo já nesse layout.
- PC&S e gestão: responder se os dados de andaimes são sigilosos entre gerentes, o que define a Q13.
- Reunir exemplos reais anonimizados de um fechamento.

### Semana do evento

| Dia | Atividade | Saída |
|---|---|---|
| 1 | Processo atual (as-is): percorrer o processo com a coordenação, os gerentes e o representante da Contratada-C; medir esperas e retrabalho; conferir a planilha de exemplo no layout fixo | Mapa as-is com dores priorizadas; exemplo do layout conferido |
| 2 | Processo futuro (to-be): jornada por papel, regras, prazo; confirmar **listas do SharePoint como fonte** (Q12), a **opção de segurança** (Q13) e a **regra jr/sr** (Q14) | Mapa to-be e decisões registradas |
| 3 | Protótipo: importação com validação a partir da planilha de exemplo; telas do gerente jr, do gerente sr e da coordenação, com dados fictícios | Protótipo navegável |
| 4 | Teste com 2 ou 3 gerentes jr e 1 sr: decidir itens reais anonimizados, medir o tempo, testar o acesso direto à lista (N01), coletar ajustes | Lista de ajustes e tempos medidos (N07) |
| 5 | Ajustes e apresentação aos patrocinadores: plano do MVP, riscos, metas | A3 atualizado e plano 30-60-90 aprovado |

### Acompanhamento

| Marco | Entrega |
|---|---|
| **30 dias** | Primeira importação real, feita pelo Marvin a partir da pasta, no layout fixo. MVP em teste com os gerentes do piloto num fechamento real; a versão 2 do fluxo continua enviando em paralelo |
| **60 dias** | MVP em produção para todas as áreas; o fluxo passa a mandar só a notificação com link |
| **90 dias** | Indicadores comparados com a linha de base; decisão sobre as próximas ondas (painel avançado, delegação, importação automática) |

---

## 10. Riscos, premissas e dependências

### Riscos

| Risco | Probabilidade | Impacto | Mitigação |
|---|---|---|---|
| **A planilha da Contratada-C chega fora do padrão** (colunas renomeadas, grafia nova de área ou classificação, fechamento errado). É o **principal risco de qualidade**, porque a Contratada-C continua sendo a origem dos dados | Alta | Alto | Layout fixo **definido pela empresa e comunicado** à Contratada-C com data de vigência. Validação na importação, com rejeição e relatório de pendências (F16) |
| Usar o Excel como base do app, e não só como entrada | Média | Alto | Recomendação forte pelas listas do SharePoint (Q12), com a comparação da seção 6 |
| Segurança feita só na tela | Média | Alto | Opção de segurança decidida (Q13) e teste de acesso direto à lista (N01) |
| Limites do SharePoint: permissões únicas na opção (a) e consultas não delegáveis | Média | Alto | Preferir a opção (c); se for a (a), arquivar fechamentos; usar só filtros delegáveis (N03) |
| **Pessoa única:** só o Marvin importa e administra | Alta | Alto | Nomear um substituto (Q15), com coproprietário no app e nos fluxos e um runbook da importação |
| Conflito de decisão entre jr e sr | Média | Médio | Regra clara (Q14), histórico com papel e notificação ao jr quando o sr alterar |
| Gerentes não aderem ("prefiro e-mail") | Média | Alto | Link direto, decisão em lote, teste no Kaizen, patrocínio da gestão |
| O cadastro continua ruim | Alta | Alto | Pré-requisito do piloto; cadastro mantido pelo administrador (F11) |
| Mesmo fechamento importado duas vezes | Média | Alto | Bloqueio de duplicidade (F17) |
| Prazo do dia 16 apertado com a importação no dia 09 | Média | Médio | Avaliar no Kaizen uma data mais cedo para a Contratada-C entregar a planilha, ou ajustar o prazo (questão contratual) |

### Premissas

- A regra contratual (vigência de 30 dias e liberação sem manifestação até o dia 16) continua valendo.
- Os gerentes jr e sr têm conta corporativa do M365 com licença básica.
- **A Contratada-C entrega a planilha no layout definido pela empresa, numa pasta do SharePoint, e não acessa o app** (decidido pelo dono em 09/11/2026).
- **Só licenças básicas; sem Dataverse e sem conectores premium** (decidido pelo dono em 09/11/2026).

### Dependências

- Confirmação das listas do SharePoint como fonte do app (Q12).
- Opção de segurança decidida com a TI (Q13), e sigilo dos dados respondido por PC&S e pela gestão.
- Regra de decisão jr/sr (Q14).
- Substituto do administrador (Q15).
- Ambiente e DLP liberados (TI).
- Cadastro de áreas completo, com jr e sr.
- Adesão dos gerentes (patrocinador).
- **Layout fixo comunicado à Contratada-C** com data de vigência, e pasta do SharePoint criada.
- Formato e canal da lista liberada para a Contratada-C.

---

## 11. Relação com o que já existe

- A **versão 2 do fluxo** (envio filtrado, lembrete e resumo) entra em produção antes e **continua até o app estar estável**. Quando o app assumir a decisão, o fluxo passa a mandar **só a notificação com link e os lembretes**.
- **Diferença intencional:** na versão 2 do fluxo, **só o gerente jr** recebe o e-mail (ADR-001). No app, **jr e sr** acessam e decidem. As duas coisas são coerentes: o e-mail é um aviso e continua enxuto, enquanto o app amplia o acesso com regra e histórico.
- **Levar para a pasta do MVP:**

| Artefato | Origem (projeto do fluxo) | Uso no MVP |
|---|---|---|
| Contrato de dados | `qualidade/contrato-dados.json` | **Base do layout fixo comunicado à Contratada-C**, do modelo de dados e das validações da importação |
| Catálogo de regras e testes | `qualidade/regras/regras.md`, `test_regras.py` | Regras R01 a R05 e equivalências |
| Decisões | `decisoes/ADR-001…`, `ADR-002…` | Contexto: destinatário, fechamento, registro de envios |
| Perfil dos dados | `qualidade/relatorios/2026-11-09-perfil-dados.md` | Linha de base de qualidade. **Tem dados reais: não versionar** |
| Prévia aprovada das mensagens | `previas/v2-cobranca/previa.html` | Modelo da notificação e do resumo |
| Pendências de cadastro | `pendencias.md` (itens 2, 3, 6) | Pré-requisitos do piloto |
| Este escopo | `escopo-kaizen-app-andaimes/ESCOPO.md` | Entrada do framework de Power Apps |

---

## 12. Questões

### Decididas

| # | Questão | Decisão (dono, 09/11/2026) |
|---|---|---|
| Q1 | Onde ficam os dados? | "Planilha em uma pasta no SharePoint". A pasta é a entrada. Onde o app guarda os dados virou a Q12 |
| Q2 | Que licenças? | Só as básicas do M365, porque muitos gerentes vão acessar. Sem Dataverse e sem premium |
| Q3 | A Contratada-C entra no app? | Não. Entrega a planilha e recebe a lista liberada |
| Q4 | Quem decide? | Gerente jr **e** gerente sr. Como os dois decidem juntos virou a Q14 |
| Q5 | Quem importa a planilha? | O Marvin, dono e administrador do app. O substituto virou a Q15 |
| Q11 | Layout da planilha da Contratada-C | Definido pela empresa e comunicado à Contratada-C ("nós definimos como receber"), sem negociação |

### Em aberto

| # | Questão | Recomendação |
|---|---|---|
| Q12 | A fonte do app é o Excel da pasta ou listas do SharePoint? | **Listas do SharePoint** (Fechamento, Linha/Andaime, Área-Responsáveis, Decisão); o Excel fica só como entrada. Ver a comparação na seção 6. **Falta a confirmação do dono** |
| Q13 | Qual opção de segurança: (a) permissão por item, (b) listas por área ou (c) dados visíveis com gravação controlada? | **(c)**, se PC&S e gestão confirmarem que não há sigilo entre gerentes; caso contrário, **(a)** com arquivamento. Decisão do Kaizen com a TI |
| Q14 | Como jr e sr decidem juntos: (a) qualquer um, vale a última; (b) o jr decide e o sr pode revisar ou alterar até o dia 16; (c) é preciso os dois? | **(b):** o jr decide; o sr vê todas as áreas dele e pode alterar até o dia 16, com auditoria e aviso ao jr. A (c) atrasa e depende de duas pessoas dentro do prazo |
| Q15 | Quem substitui o Marvin na importação e na administração? | Nomear uma pessoa da coordenação antes do piloto, como coproprietária do app e dos fluxos, com um runbook da importação |
| Q6 | "Manter": o que acontece no mês seguinte? | O item volta no próximo fechamento com o histórico da decisão anterior visível |
| Q7 | O prazo do dia 16 continua com a importação no dia 09? | Manter no MVP e medir. Mudar o prazo é questão contratual |
| Q8 | Qual o identificador único do andaime? | O app usa o ID da lista. Pedir no layout fixo que a Contratada-C preencha sempre a TAG e o N° OS |
| Q9 | Qual conta de serviço roda os fluxos? | Definir com a TI antes do piloto (N05) |
| Q10 | Formato e canal da lista liberada para a Contratada-C | E-mail automático com o arquivo anexo depois do dia 16, no formato definido pela empresa |
