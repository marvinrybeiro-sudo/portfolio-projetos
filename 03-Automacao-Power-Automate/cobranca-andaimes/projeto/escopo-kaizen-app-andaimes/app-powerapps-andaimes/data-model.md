# Modelo de Dados — Gestão de Andaimes

> Fase 3 — rascunho inicial com base na planilha existente e na preferência informada por SharePoint Lists. Não criar listas ou conexões no tenant antes da aprovação do modelo e da estratégia de segurança.

## Plataforma de Dados

**Escolha proposta:** SharePoint Lists, conforme preferência do solicitante e restrição atual a licenças básicas M365.

**Justificativa e ressalvas:** a planilha será fonte de entrada e as listas sustentam o Canvas App e os fluxos padrão de e-mail. O volume de cerca de 600 linhas por fechamento, aproximadamente 2.664 novas linhas anuais se houver 12 ciclos, os relacionamentos, os cinco usuários externos e o requisito offline exigem validação de desempenho, delegação, licenciamento, DLP, acesso e retenção com a TI. A preferência não é uma confirmação de que esses riscos já foram resolvidos.

## Tabelas/Listas Propostas

### Lista: Fechamentos

| Coluna | Tipo proposto | Obrigatório? | Descrição |
|---|---|---|---|
| ID interno | ID SharePoint | Sim | Chave do registro |
| Mês de referência | Data ou texto normalizado | Sim | Identifica o ciclo mensal |
| Data/hora da importação | Data/hora | Sim | Auditoria da carga |
| Importado por | Pessoa | Sim | Administrador que iniciou a carga |
| Arquivo de origem | Texto/hiperlink | Sim | Referência ao arquivo do SharePoint |
| Estado do fechamento | Escolha | Sim | Valores finais a aprovar |
| Prazo de decisão | Data | Sim | Até o dia 16 do ciclo, conforme brief |

**Relacionamento:** um Fechamento tem muitos ItensAndaime. Reimportação de um fechamento já carregado deve ser bloqueada, salvo substituição explicitamente autorizada e auditada.

### Lista: ItensAndaime

Uma linha representa um registro do andaime em um fechamento; TAG não é tratada como chave única.

| Coluna | Tipo proposto | Obrigatório? | Descrição |
|---|---|---|---|
| ID interno | ID SharePoint | Sim | Chave do item no app; não reutilizar TAG como chave |
| Fechamento | Lookup | Sim | Fechamento mensal relacionado |
| `id_projeto` | Número | Sim | Nova coluna obrigatória da planilha; precisão/formato a confirmar na versão atualizada |
| N° OS | Texto | Pendente | Número da ordem de serviço; validar formato |
| TAG | Texto | Pendente | Identificação fornecida pela planilha; pode se repetir |
| Tipo de andaime | Texto/Escolha | Pendente | Valores conforme contrato de dados |
| Classificação | Texto/Escolha | Pendente | Elegibilidade e equivalências ainda não definidas |
| Data de montagem | Data | Pendente | Data da planilha |
| Data de desmontagem | Data | Pendente | Data da planilha, se preenchida |
| Diretoria | Texto/Lookup | Pendente | Conforme planilha/cadastro |
| Área | Texto/Lookup | Pendente | Base de escopo e associação a responsáveis |
| Descrição | Texto multilinha | Pendente | Descrição da montagem |
| Solicitante | Texto | Pendente | Conforme planilha |
| Status de origem | Texto/Escolha | Pendente | Valor recebido na planilha; não substituir o histórico de decisão |
| Metragem, preço e valor | Decimal/moeda | A confirmar | Campos existentes; solicitante autorizou acesso da contratada a preço e valor, sujeito a validação de segurança pela TI/gestão |
| Vigência/recorrência | Número/data conforme origem | Pendente | Confirmar contrato e tipos antes da importação |
| Observações | Texto multilinha | Não | Texto de origem |

As colunas finais devem ser mapeadas contra a versão definitiva da planilha. Cabeçalhos existentes incluem fechamento, OS, TAG, tipo, classificação, datas, status, área, descrição, metragem e valores; a coluna `id_projeto` ainda não existe na versão inspecionada e deverá ser numérica e obrigatória.

**Relacionamentos:** uma Área tem muitos ItensAndaime; um ItemAndaime tem muitos Solicitações e EventosHistorico.

### Lista: AreasResponsaveis

| Coluna | Tipo proposto | Obrigatório? | Descrição |
|---|---|---|---|
| Área | Texto normalizado | Sim | Identificador da área |
| Diretoria | Texto | Pendente | Diretoria associada |
| Gerentes associados | Pessoas/mapeamento | Sim | Gerentes jr/sr e cobertura de backup |
| Ativa | Sim/Não | Sim | Controla uso no ciclo |

O mapeamento entre pessoa, área e substituição precisa suportar mais de uma área por gerente. A definição de um sr como backup e a preferência de e-mail (sr não recebe por padrão, mas pode optar por receber) pode exigir lista separada de PreferenciasUsuario.

### Lista: VinculosGerenteCoordenador

Associa gerentes aos coordenadores que acompanham suas respostas mensais. Um coordenador pode estar associado a vários gerentes.

| Coluna | Tipo proposto | Obrigatório? | Descrição |
|---|---|---|---|
| Gerente | Pessoa | Sim | Gerente acompanhado |
| Coordenador | Pessoa | Sim | Coordenador responsável pelo acompanhamento |
| Ativo | Sim/Não | Sim | Indica se o vínculo vale para novos fechamentos |

O vínculo usado em cada mês deve ficar rastreável no acompanhamento do fechamento, para que mudanças futuras de responsável não alterem o histórico. Se um gerente puder ter mais de um coordenador responsável simultaneamente, definir se todos acompanham o mesmo progresso ou se há um responsável principal.

### Acompanhamento mensal por gerente (visão derivada)

Uma linha lógica por fechamento e gerente associado. O estado vem das decisões registradas em `Solicitações` para os itens elegíveis daquele gerente/área; a visão não substitui os registros individuais.

| Campo | Tipo proposto | Obrigatório? | Descrição |
|---|---|---|---|
| Fechamento | Lookup | Sim | Mês acompanhado |
| Gerente | Pessoa | Sim | Gerente cuja resposta é monitorada |
| Coordenador | Pessoa | Sim | Responsável pelo acompanhamento no fechamento |
| Total de itens elegíveis | Número | Sim | Denominador do progresso |
| Itens decididos | Número | Sim | Itens com decisão registrada |
| Progresso | Escolha/calculado | Sim | Sem itens elegíveis (total 0), Pendente (0 decididos e total > 0), Parcial (entre 0 e total), Completo (decididos = total e total > 0) |
| Última decisão | Data/hora | Não | Momento da última decisão considerada |

Proposta: calcular/atualizar a visão a partir dos itens do fechamento e decisões, sem transformar contadores em fonte de verdade. Se for materializada em lista para desempenho, o fluxo de atualização deve ser idempotente e reconciliável com as decisões item a item.

### Lista: Solicitações

| Coluna | Tipo proposto | Obrigatório? | Descrição |
|---|---|---|---|
| ItemAndaime | Lookup | Sim | Item mensal relacionado |
| Ação | Escolha | Sim | Manter, Desmontar ou Remontar |
| Justificativa | Texto multilinha | Conforme ação | Exigida para os casos definidos pelo negócio |
| Data prevista de desmontagem | Data | Conforme ação | Data necessária para remontagem; demais validações pendentes |
| Solicitante | Pessoa | Sim | Gerente que registrou a ação |
| Data/hora da solicitação | Data/hora | Sim | Auditoria |
| Estado da solicitação | Escolha | Sim | Pendente, enviado, aprovado/rejeitado quando aplicável, concluído; valores a validar |
| Decisão da coordenação | Escolha | Aplicável a Remontar | Coordenação entra no fluxo de remontagem |
| Decidido por/data | Pessoa + data/hora | Aplicável | Auditoria da coordenação |
| Confirmação da contratada | Escolha/data/hora/pessoa | Aplicável | Registro da conclusão da desmontagem ou da remontagem |

`Manter` indica que o andaime continua montado e será considerado no fechamento seguinte. `Desmontar` segue diretamente à contratada. `Remontar` passa pela coordenação. Se não houver decisão até o dia 16, permanece pendente e não gera ação automática.

### Lista: EventosHistorico

| Coluna | Tipo proposto | Obrigatório? | Descrição |
|---|---|---|---|
| ItemAndaime | Lookup | Sim | Item relacionado |
| Solicitação | Lookup | Não | Solicitação/evento relacionado |
| Tipo de evento | Escolha | Sim | Mudança, aprovação, notificação, execução ou confirmação |
| Estado anterior/novo | Texto/Escolha | Conforme evento | Rastreabilidade |
| Autor/papel | Pessoa + texto/Escolha | Sim | Gerente, coordenação, contratada ou administrador |
| Data/hora | Data/hora | Sim | Carimbo da ocorrência |
| Origem/correlação | Texto | Não | App, fluxo ou importação; referência de execução quando aplicável |

Histórico é append-only para os usuários do app; não apagar eventos anteriores quando uma decisão for retificada.

### Lista: PendenciasImportacao

| Coluna | Tipo proposto | Obrigatório? | Descrição |
|---|---|---|---|
| Fechamento | Lookup | Sim | Carga relacionada |
| Número da linha de origem | Número | Sim | Posição na planilha |
| Campo/valor inválido | Texto | Sim | Problema de validação sem copiar dados desnecessários |
| Estado da pendência | Escolha | Sim | Aberta, corrigida ou devolvida |
| Tratada por/data | Pessoa + data/hora | Não | Auditoria da correção |

## Choices/Option Sets Reutilizáveis

| Nome | Valores propostos | Estado |
|---|---|---|
| AcaoSolicitada | Manter, Desmontar, Remontar | Confirmados pelo solicitante |
| EstadoSolicitacao | Pendente, em aprovação, enviado, concluído, rejeitado | Proposta; validar com o processo |
| ClassificacaoAndaime | Valores da planilha e equivalências | Pendente; não codificar até o solicitante fechar a regra |
| PreferenciaEmail | Recebe / Não recebe | Necessário para preferência individual dos gerentes sr; padrão informado: não recebe |

## Matriz de Segurança Provisória

| Perfil | Fechamentos/Itens | Solicitações | Histórico | Cadastro |
|---|---|---|---|---|
| Administrador | Administrar | Administrar | Consultar | Administrar |
| Coordenação/PC&S | Consultar e acompanhar gerentes/itens associados | Tratar autorizações de Remontar | Consultar | Escopo exato a definir |
| Gerente jr/sr | Apenas itens das áreas associadas (regra confirmada; proteção real pendente) | Criar suas decisões/solicitações | Consultar eventos permitidos | Sem administração |
| Contratada | Consultar itens/solicitações aplicáveis e preço/valor (aprovado pelo solicitante; escopo final pendente) | Confirmar desmontagem e remontagem | Eventos relacionados à execução | Sem administração |

**Regras de negócio aprovadas:** gerentes veem apenas itens das áreas associadas; a contratada pode consultar preço e valor. A estratégia de segurança SharePoint ainda não está aprovada; filtro Power Fx não é fronteira de segurança. Definir com TI se será permissão por item, listas por área ou outra estratégia, e validar a exposição dos demais campos à contratada.

## Migração/Importação

- Origem: planilha mensal da contratada em pasta SharePoint.
- Estratégia proposta: administrador importa o fechamento; validar cabeçalhos, tipos, duplicidade, classificação e cadastro antes de gravar.
- O contrato de dados deve ser atualizado depois que a coluna `id_projeto` existir, incluindo precisão/formato numérico, cobertura e regra de validação.
- Não usar TAG como chave única. Cada linha importada precisa de ID interno do SharePoint e referência ao fechamento.

## Regras Candidatas a Power Automate/Validação

- Validar layout e `id_projeto` depois da alteração da planilha.
- Bloquear duplicidade do fechamento; falha/linha inválida deve gerar pendência visível.
- Enviar aviso aos gerentes no ciclo e registrar preferência de e-mail dos srs.
- No painel mensal da coordenação, acompanhar cada gerente associado com estado Pendente/Parcial/Completo e contagem de itens decididos/elegíveis.
- Ao escolher Desmontar, notificar a contratada diretamente.
- Remontar aguarda decisão da coordenação antes do envio à contratada.
- Mudanças de gerente e confirmação de desmontagem notificam coordenação.
- Item sem decisão até dia 16 permanece pendente, sem solicitação automática.
- Registrar decisões e eventos sem sobrescrever o histórico anterior.

## Auditoria

Auditar importações, decisões, retificações, aprovações, notificações e confirmações da contratada. Definir retenção com a política interna e a TI.

## Pendências que Bloqueiam o Gate da Fase 3

- Precisão/formato e regra de validação do novo `id_projeto`, após a planilha atualizada ser disponibilizada.
- Classificações elegíveis, exclusões e equivalências.
- Confirmar a regra de atribuição de decisões de jr/sr para o progresso mensal do gerente quando um atua como backup do outro.
- Confirmar se cada gerente tem exatamente um coordenador responsável ou se pode haver múltiplos responsáveis ativos.
- Estratégia de segurança real em SharePoint para gerentes por área e contratada.
- Escopo dos demais campos visíveis à contratada; preço e valor foram autorizados pelo solicitante, sujeito a revisão de segurança.
- Acesso externo/licenciamento e DLP aprovados pela TI.
- Abordagem offline, sincronização, conflitos e duplicidade de gravação definidos.
- Definir o resultado/campos de rejeição ou devolução de uma solicitação de remontagem.

**Status:** Draft — listas, campos, relacionamentos e matriz de segurança sujeitos a revisão; gate FAIL até resolver as pendências obrigatórias.
