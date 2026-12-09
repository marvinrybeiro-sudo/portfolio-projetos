# Handoff — Página "Certificados de calibração"

Última atualização: 05/12/2026 (revisão do kit completo) · Id `a1c0b2a1ad0e5e1a0007` · 21 visuais

Voltar ao [índice](README.md) · Relacionadas: [Visão Operacional](pagina-visao-operacional.md) (a situação vem dela), [Rotinas: subir certificado](02-rotinas-de-operacao.md#6-subir-um-certificado), [Pendências](04-pendencias-e-contatos.md)

## Quando mudar algo, atualize aqui

| Se mudou... | Atualize |
|---|---|
| Uma decisão do usuário | Seção 3 (tabela) e, se afetar regra, a seção 7 |
| Pasta, colunas ou permissões do SharePoint | Seções 4 e 5 |
| Consulta, tabela, coluna, relação ou medida | Seção 6 e `templates/data-model-tmpl.md` / `templates/measures-catalog-tmpl.md` |
| Números de referência (planilha, data ou PDFs novos) | Seção 8 |
| Protótipo ou página gerada | Seções 2 e 9 |
| Pendência aberta ou fechada | Seção 10 |
| Qualquer etapa concluída | Seção 2 (data) e a linha 6m do `CLAUDE.md` |

Legenda: **[VALIDADO]** conferido pelo usuário no SharePoint ou no Desktop. **[NÃO VALIDADO]** calculado por réplica em Python ou gravado sem teste no Desktop. Até 04/12/2026 nada tinha sido validado no Desktop; **em 05/12 (tarde) o usuário confirmou que a página funciona no Desktop** e a auditoria `checklists/qa-certificados-2026-12-05.md` achou diferença 0 nos números. As marcas [NÃO VALIDADO] das seções 6 e 8 ficam como registro de origem; a conferência número a número da seção 8 no Desktop não está registrada.

---

## 1. Objetivo e público

Pedido do usuário (02/12/2026): uma página para controlar a validade e os últimos certificados de calibração; os PDFs ficam numa pasta do SharePoint; **toda a fábrica** deve poder se informar das últimas certificações e atentar para a validade.

Pergunta de negócio (`discovery/brief-certificados.md`, seção 1; parte é inferência e o "ok final" do usuário ainda falta):

- Operação, supervisão e qualidade: "Posso confiar nesta balança ou peso? Onde está o certificado vigente?"
- Planejamento e Calibração (CS-CALIB): "Que ativos vencem logo e qual certificado ainda falta arquivar?"
- Auditoria: abrir o PDF do último certificado pela TAG, sem pedir à equipe.

Público: "Todos da EMPRESAX" (decisão P6). Isso muda a publicação: leitura da pasta para todos e licença dos leitores (Pro/PPU ou Premium/Fabric) são pendências de governança (seção 10).

Diferença para a Visão Operacional: ela mostra o **prazo** pelas datas digitadas na planilha de controle; a página nova mostra o **documento** (certificado arquivado) e se ele acompanha a planilha.

## 2. Estado atual por etapa

| Etapa | Estado | Data | Observação |
|---|---|---|---|
| Discovery | Concluído, com lacunas | 02–04/12 | Brief rev. 5. Faltam o ok final da pergunta de negócio e o dono que valida os KPIs |
| SharePoint (pasta, colunas, modo de exibição, carga inicial) | Concluído **[VALIDADO]** pelo usuário | 03/12 | 106 PDFs na pasta e metadados colados. Leitura ampla para a fábrica **pendente** (TI) |
| Modelo no `pbip-dual` | Gravado; atualiza no Desktop (página funcionando em 05/12) | 03–05/12 | Quatro gravações (certificados, rota, PERIOD./janela, modelo da página) + correções de 05/12: sintaxe de `Certificado_Ativo` (colunas `@Id/@Tag` e variável `Id` renomeadas; backup `_backup/2026-12-05-corrige-certificado-ativo/`), 9 medidas de fidelidade, Próx. WO, auditoria |
| Protótipo `prototipos/certificados/` | **Aprovado** | 05/12 | Atualizado depois com as colunas Prazo (planilha) e Próx. WO |
| Página no Power BI | **Gerada e confirmada pelo usuário no Desktop** ("funciona") | 05/12 | Página `a1c0b2a1ad0e5e1a0007` (21 visuais em 05/12), menu de 6 itens, cartão na Início, lista em Deneb (opção C). Backups `_backup/2026-12-05-certificados-pagina/`, `-fiel/`, `-lista-deneb/`, `-prox-wo/`, `-qa-certificados/` |
| Auditoria (QA) | PASS com CONCERNS, números com diferença 0 | 05/12 | `checklists/qa-certificados-2026-12-05.md`; C1, C2 e O1 corrigidos; B1 e C3 mantidos por decisão |
| Publicação (App, licença, permissões) | Não iniciada | — | Etapa 7 do projeto |

Decisões tomadas em 05/12 (padrões revisáveis): **situação = planilha de controle** (igual à Visão Operacional; validade de 1 ano só auxiliar, item B1 da auditoria), **tolerância do "pendente de arquivar" = 0 dia** (C3) e **situação da rota = pior peso**. Pendência visual: a faixa de Conferência e o segmentador foram salvos pelo Desktop com 51,6/56 px de altura e passam da margem; se for intencional, levar ao gerador.

## 3. Decisões (data e motivo)

Todas do usuário, salvo indicação. Histórico completo: linha 6m do `CLAUDE.md` e brief (seções 3, 3b, 12, 13).

| Data | Decisão | Motivo |
|---|---|---|
| 02/12 | PDFs em pasta do SharePoint; um certificado pode cobrir vários ativos (P2) | Um documento da Contratada-C cobre grupos de pesos |
| 02/12 | Metadados por colunas da biblioteca; TAGs em várias linhas separadas por `;` (P3) | O Power BI não abre os PDFs |
| 02/12 | Automação = alternativa B; IA (Power Automate) só depois, nas mesmas colunas | Simples e auditável primeiro |
| 02/12 | Escopo = balanças e pesos **manuteníveis** do cadastro (P5) | Igual à Visão Operacional |
| 02/12 | Manter todos os certificados; **último = maior DataCalibracao** (P8) | Histórico preservado |
| 02/12 | Relatório e laudo de verificação contam como certificado; coluna `TipoDocumento` (P9) | Existem na prática |
| 02/12 | TAG da A-8 = `Z35-BL-001` mesmo com `Z35-BL-012` nos documentos (P10) | Associação pela coluna, nunca pelo texto do PDF |
| 02/12 | "Ordem interna" é da Contratada-C, não WO do eAM (P11); sem coluna Laboratório (P12) | Emissor sempre Contratada-C do Brasil |
| 03/12 | Pasta **dentro da biblioteca Documentos** do TIMEPLAN, sem biblioteca própria | Escolha do usuário; colunas opcionais, fora do modo padrão; área, tipo e ano vêm do caminho |
| 03/12 | Colunas: `TAGs`, `DataCalibracao`, `NumeroCertificado`, `TipoDocumento`, `Observacao`, nomes **sem acento** | Nome interno limpo |
| 03/12 | **Sem coluna Validade** | Validade calculada no BI |
| 03/12 | Aprovação do certificado acontece **antes** da entrada na pasta | Sem aprovação de conteúdo na biblioteca |
| 03/12 | Carga inicial: só o **mais recente de cada ativo** (92 copiados + 14 já existentes) | Evitar histórico inútil |
| 03/12 | RESTAURANTE não vai | Só balanças desativadas |
| 03/12 | Sufixos "- MC"/"- NC" ficam; Z34-BL-002 em 2026 = 08/04/2026; marcações fora do cadastro ignoradas | A TAG no eAM é assim; vale a planilha |
| 03/12 | **Pesos pela rota:** a coluna TAGs traz a TAG da rota (`AR-...`) | Rota é calibrada junta; certificado parcial vale para a rota inteira |
| 03/12 | Validade auxiliar: a mais recente entre última WO concluída e DataCalibracao do último certificado, mais a frequência; usar WO concluída real quando existir | Relatório de WOs atual só tem Released e Cancelled |
| 04/12 | Frequência = `PERIOD.` da planilha (eAM só se vazio) | Escolha do usuário |
| 04/12 | **Todo certificado vale 1 ano (365 dias), balança e pesos** — validade = `DataCalibracao` + 365; vale mais que `PERIOD.` | Usuário. **Modelo ainda não ajustado** (`FrequenciaDias` segue `PERIOD.`); a situação da página continua pela Visão Operacional |
| 04/12 | Janela de atenção = 3 semanas (21 dias), só nas medidas auxiliares e na tolerância da divergência | Igual à janela de mudança da programação; a Visão Operacional segue com 30 dias |
| 04/12 | 16 históricos de CALCINAÇÃO saíram da pasta (cópia em `_backup/2026-12-03-certificados-historicos-retirados/`) | Todos tinham certificado mais novo |
| 04/12 | **Situação da página = a da Visão Operacional** (`[Situação do Prazo]`, PRÓX. CALIBRAÇÃO, 30 dias): Vencido / **Vence em breve** / Em dia | Duas páginas não podem se contradizer |
| 04/12 | Conferência **"pendente de arquivar"**: último PDF anterior à ÚLT. CALIBRAÇÃO da planilha, tolerância 0 por ora | O certificado entra como documento |
| 04/12 | Pesos por rota na lista (57 balanças + 35 rotas = 92 linhas) | Um certificado vale para a rota |
| 04/12 | Lista **nativa**, colunas simples, sem 2ª linha; cartões em Deneb | Simplicidade e fallback sem Deneb |
| 04/12 | Página **antes de Como usar** no menu lateral | Ordem escolhida |
| 04/12 | Toda página terá handoff atualizado a cada etapa (este kit) | Continuidade |

## 4. Fontes e acessos

- **Site:** `https://contoso.sharepoint.com/teams/TIMEPLAN`; biblioteca **Documentos** (`Shared Documents`).
- **Pasta:** `PC&S REF/02. Planejamento/Ações de melhoria  planejamento/Calibração de balança/Certificados` (**dois espaços** em "melhoria  planejamento").
- **Caminho de servidor** (na consulta): `/teams/TIMEPLAN/Shared Documents/PC&S REF/02. Planejamento/Ações de melhoria  planejamento/Calibração de balança/Certificados`.
- **Estrutura:** `<Área>/<BALANÇAS | PESOS-PADRÃO>/<Ano>/arquivo.pdf`; nomes de área = coluna ÁREA do cadastro (10 áreas de balança, 7 de pesos). Só o 3º nível é lido: arquivo solto na área, no tipo ou numa subpasta do ano **não aparece** e não gera pendência.
- **Colunas da biblioteca** (criadas pelo usuário):

| Nome interno | Tipo | Conteúdo |
|---|---|---|
| `TAGs` | Várias linhas de texto | Balança: Asset Number. Pesos: TAG da rota `AR-...`. Várias separadas por `;` |
| `DataCalibracao` | Data (sem hora) | Data impressa no certificado |
| `NumeroCertificado` | Uma linha de texto | Ex.: `RS 5272333` |
| `TipoDocumento` | Escolha | Certificado · Relatório · Laudo de verificação |
| `Observacao` | Várias linhas (opcional) | Texto livre |

  O roteiro `certificados-sharepoint/PASSO-A-PASSO-SHAREPOINT.md` ainda lista `OrdemInternaContratada-C` e `Validade` como opcionais; o usuário **não as criou** e a decisão de 03/12 as dispensa.
- **Modo de exibição "Certificados"** (público): Nome, TAGs, Data da calibração, Nº, Tipo, Modificado por; ordem por Data da calibração decrescente. O modo padrão "Todos os documentos" não mostra as colunas novas.
- **OneDrive sincronizado:** `OneDrive - EmpresaX Corporation\Shortcuts\PC&S TECH - 02. Planejamento\...\Certificados` (as réplicas leem daqui).
- **Credencial no Desktop:** Conta organizacional para `https://contoso.sharepoint.com/teams/TIMEPLAN`. É **outro site** que a planilha de controle (`teams/CentralBalancasEmpX`): o Desktop pede login uma vez. No Serviço, se o teste da fonte falhar, marcar "Ignorar teste de conexão". **[NÃO VALIDADO]**
- **Permissões:** hoje só quem tem acesso ao TIMEPLAN abre os PDFs. Para a fábrica toda: na pasta, Gerenciar acesso › Avançado › Parar de herdar permissões › "Todos exceto usuários externos" com **Leitura**; grupo de edição da calibração mantém Editar. Se a política da EmpresaX bloquear, usar o grupo M365/AD indicado pela TI. **PENDENTE com a TI.** Quem não navega até a pasta ainda abre o arquivo pelo link direto do Power BI.
- **Limite técnico:** a biblioteca pode passar de 5.000 itens; a consulta lê **só a pasta Certificados** (nunca `SharePoint.Contents` na biblioteca inteira).
- **Cadastro:** `CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx` no site CentralBalancasEmpX (ver `CLAUDE.md`, "Fonte").

## 5. Operação (para quem mantém os dados)

### 5.1 Subir um certificado novo
1. O certificado já deve estar **aprovado**.
2. Salve o PDF em `Certificados/<ÁREA>/<BALANÇAS ou PESOS-PADRÃO>/<ano>/` (ÁREA = a do cadastro; ex.: B-17 e B-18 estão em RETROPORTO, A-3 em CALCINAÇÃO). Crie a pasta do ano se faltar. Nome curto.
3. No modo "Certificados" (ou Editar no modo de exibição de grade), preencha:
   - **TAGs:** balança = **Asset Number** da balança (coluna Asset Number de `BALANÇAS - GERAL`); pesos = **TAG da rota** `AR-...` (coluna Asset Route de `PESOS - GERAL`); várias separadas por `;`.
   - **Data da calibração**, **Nº do certificado**, **Tipo de documento**.
4. Atualize o Power BI.

### 5.2 Corrigir
- TAG ou data errada: edite a coluna na grade.
- PDF no lugar errado: mova dentro de Certificados; o link muda no próximo Atualizar.
- Arquivo que não aparece: confira se está no 3º nível (área › tipo › ano).

### 5.3 Ver pendências
- **Pendente de arquivar:** `[Unidades Pendentes de Arquivar]` e `[Aviso de Certificados Pendentes]`; na lista, "Arquivar certificado novo". Ação: subir o PDF novo (5.1).
- **Arquivos para completar:** `[Arquivos para Completar]` (sem TAGs e/ou data). Ação: preencher as colunas.
- **TAGs fora do cadastro:** `[TAGs Fora do Cadastro (Texto)]` (hoje 8, ativos com Manutenível 0).
- Avisos globais: `[Aviso dos Certificados]` e `[Aviso de Divergência dos Certificados]`.

### 5.4 Quando a planilha de controle mudar
- Calibração nova lançada (ÚLT./PRÓX. CALIBRAÇÃO): suba o PDF para o item deixar de ser "pendente".
- Rota nova, ativo novo ou Asset Route alterado: use a TAG nova no certificado; os antigos com TAG velha viram "fora do cadastro".
- Manutenível = 0: o ativo sai da página e o certificado vira TAG fora do cadastro (esperado).
- Coluna renomeada: a trava `ColunasObrigatorias` para a atualização com mensagem; rode o agente `qualidade-drift` antes de atualizar.
- Reexecute a réplica (seção 11) e atualize a seção 8.

## 6. Modelo de dados (`pbip-dual/`) **[NÃO VALIDADO no Desktop]**

Detalhes: `templates/data-model-tmpl.md` (seções "Certificados de calibração" e "Página Certificados sobre a Visão Operacional") e `templates/measures-catalog-tmpl.md` (seção "Certificados").

| Objeto | Tipo | Resumo |
|---|---|---|
| `Certificados_Base` | Consulta M de apoio (`expressions.tmdl`, não carregada) | **Uma** chamada `Web.Contents` com URL literal `.../_api/web/GetFolderByServerRelativePath(decodedurl=@p)/Folders?@p='<caminho>'&$expand=Folders/Folders/Files/ListItemAllFields`. Lê só a pasta. Trava `ColunasObrigatorias` (`TAGs`, `DataCalibracao`, `NumeroCertificado`, `TipoDocumento`). Data +12 h antes de tirar o dia (fuso). Pasta vazia não dá erro |
| `Fato_Certificado` | M | 1 linha por arquivo: `IdCertificado` (chave, oculta), Nome, Area, Tipo, Ano (do caminho), `Url` (URL da Web), Modificado, TAGs, DataCalibracao, NumeroCertificado, TipoDocumento, Observacao, `Pendencia` ("sem TAGs", "sem data" ou ambos; vazia = completo) |
| `Certificado_Tag` | M, oculta | 1 linha por TAG de cada arquivo (apoio da ponte) |
| `Certificado_Ativo` | **Tabela calculada DAX** | 1 linha por (arquivo, ativo). Resolve a TAG: balança por `Tag_eAM` › rota (todos os pesos ativos manuteníveis com `AssetRoute` = TAG; `ViaRota` = "Sim") › peso por Asset Number › desativado/fora do cadastro. `Ultimo` = "Sim" no último documento do ativo. Lê só `Certificado_Tag` e as fatos, nunca `Hierarquia_Ativos` (evita dependência circular) |
| Colunas novas em `Hierarquia_Ativos` | M/DAX | `AssetNumber`, `StatusCadastro`, `AtividadeEAM`, `FrequenciaDias` (= PERIOD., reserva eAM), `FrequenciaOrigem`, `UltimaWOConcluida` (hoje vazia), `ProximaCalibracaoPlanilha`; da página: `Unidade`, `TipoUnidade` (Balança / Rota de pesos / Peso), `UnidadeDescricao` |
| `Situacao_Certificado` | Desconectada | 3 faixas dos cartões: Vencido, Vence em breve, Em dia |
| `Situacao_Arquivo` | Desconectada | Segmentador: Pendente de arquivar / Em ordem |
| `Busca_Certificado` | Calculada | `Busca_Tag` + Asset Number da balança + pesos por Parent Asset + rota + TAGs digitadas nos certificados |

**Relacionamentos novos:** `Fato_Certificado[IdCertificado]` 1:N `Certificado_Ativo[IdCertificado]` (único); `Hierarquia_Ativos[ChaveAtivo]` 1:N `Certificado_Ativo[ChaveAtivo]` (único: o ativo filtra a ponte, não o contrário); `Busca_Certificado[ChaveAtivo]` N:1 `Hierarquia_Ativos[ChaveAtivo]` (**bidirecional**, como `Busca_Tag`).

**Medidas** (fórmulas em `measures-catalog-tmpl.md`). Pasta **Certificados**:
- `[Ativos no Escopo dos Certificados]`: ativos manuteníveis (383).
- `[Janela de Atenção (Dias)]`: constante 21; mudar só aqui.
- `[Data do Último Certificado]`, `[Nº do Último Certificado]`, `[Link do Último Certificado]` (URL da Web): do documento com `Ultimo = "Sim"`.
- `[Data-Base da Validade]`, `[Origem da Data-Base]`: a mais recente entre certificado e WO concluída.
- `[Validade do Certificado]`, `[Dias até a Validade]`, `[Situação do Certificado]`: validade auxiliar.
- `[Ativos com Certificado]`, `[Ativos sem Certificado]`, `[Ativos com Certificado Vencido]`, `[Ativos com Certificado Vencendo em Até 3 Semanas]`, `[Ativos com Certificado em Dia]`: contagens da validade auxiliar.
- `[Divergência com a Planilha (Dias)]`: validade menos PRÓX. CALIBRAÇÃO.

Pasta **Certificados - Conferência**:
- `[Ativos com Divergência na Planilha]`, `[Aviso de Divergência dos Certificados]`: divergência acima de 21 dias.
- `[Ativos sem Frequência de Calibração]`, `[Arquivos de Certificado]`, `[Arquivos para Completar]`.
- `[TAGs Fora do Cadastro]`, `[TAGs Fora do Cadastro (Texto)]`, `[Aviso dos Certificados]`.
- `[Unidades Pendentes de Arquivar]`, `[Balanças Pendentes de Arquivar]`, `[Rotas Pendentes de Arquivar]`, `[Aviso de Certificados Pendentes]`.

Pasta **Certificados - Página**:
- `[Situação da Unidade]`, `[Cor da Situação da Unidade]`: situação da Visão Operacional com rótulos da página; na rota, o menor prazo.
- `[Pesos na Unidade]`, `[Tipo do Último Certificado]`.
- `[Defasagem do Certificado (Dias)]`, `[Tolerância de Arquivamento (Dias)]` (0), `[Ativos Pendentes de Arquivar]`, `[Certificado Pendente de Arquivar]`.
- `[Conferência (Texto)]`, `[Cor da Conferência]`, `[Conferência no Filtro]`, `[Unidade no Filtro]` (filtro de visual da lista).
- **Fidelidade ao protótipo (05/12, backup `_backup/2026-12-05-certificados-fiel/antes/`):** `[Conferência (Texto)]` agora devolve Pendente/Arquivado e `[Cor da Conferência]` azul `#0057A5`/cinza `#566978` (coluna Arquivamento). Novas: `[Texto Arquivos para Completar]`, `[Dica Arquivos para Completar]`, `[Texto TAGs Fora do Cadastro]`, `[Dica TAGs Fora do Cadastro]` (lista das TAGs, no campo de dica do cartão), `[Texto Pendentes de Arquivar]`, `[Texto Último Certificado]` (faixa Conferência; "0 ... ✓" quando zero), `[Resumo da Lista de Certificados]` (topo da lista), `[Fundo da Situação da Unidade]` e `[Cor dos Dias]` (formatação condicional da tabela).
- `[Balanças na Faixa]`, `[Rotas na Faixa]`, `[Pesos na Faixa]`, `[Unidades na Faixa]`: cartões.

Reutilizadas da Visão Operacional: `[Situação do Prazo]`, `[Próxima Calibração]`, `[Última Calibração]`, `[Dias até a Calibração]`, `[Data de Referência]`.

## 7. Regras de negócio

- **Escopo:** balanças e pesos **ativos** com Manutenível diferente de 0 (hoje 57 + 326 = 383; Z34-BL-001, Z34-BL-002 e Z06-BL-008 estão com Manutenível 0 na planilha de 03/12).
- **Situação:** igual à Visão Operacional. **Vencido** = PRÓX. CALIBRAÇÃO antes da data de referência; **Vence em breve** = até 30 dias; **Em dia** = depois. Na Visão, a balança usa a PRÓX. CALIBRAÇÃO e o peso usa ÚLT. CALIBRAÇÃO + 730 dias; a página herda isso (hoje as duas regras coincidem nos 383).
- **Rota:** pesos da mesma Asset Route são calibrados juntos; a lista tem **uma linha por rota** (35 rotas). Um certificado vale para todos os pesos da rota, mesmo listando só parte. Situação da rota = a do menor prazo (**premissa a confirmar**).
- **Último certificado:** maior `DataCalibracao` do ativo (desempate: Modificado, depois ID); sem data não concorre.
- **Pendente de arquivar:** o último PDF é **mais antigo** que a ÚLT. CALIBRAÇÃO da planilha (calibração lançada, certificado não arquivado); sem certificado também conta. Tolerância 0 dia (**a confirmar**; com 3 dias o número cai de 212 para 211 ativos).
- **Validade auxiliar (fora da página):** data-base + `PERIOD.`; janela de 21 dias. Serve para conferir a planilha.
- **WO concluída:** medida pronta, dados ausentes (o relatório só tem Released e Cancelled). Vale quando o eAM trouxer WOs concluídas das atividades CS-CALIB.
- **Dia 0:** validade na própria data de referência conta como "vence em até 3 semanas".

## 8. Números de referência (ref. 04/12/2026) **[NÃO VALIDADO no Desktop]**

Origem: réplicas em Python sobre a cópia sincronizada da planilha (03/12 19:22), a pasta local de certificados, a aba Colar de `preenchimento-certificados-rotas.xlsx` e o eAM de 02/12; `[Data de Referência]` = 04/12/2026.

| Item | Esperado |
|---|---|
| Escopo | 383 (57 balanças + 326 pesos) |
| `Fato_Certificado` | **106** (63 BALANÇAS, 43 PESOS-PADRÃO; 88 Certificado, 10 Relatório, 8 Laudo) |
| `[Arquivos para Completar]` | 0 |
| `Certificado_Ativo` | **667** (57 balanças + 602 pesos via rota + 8 fora do cadastro) |
| `[TAGs Fora do Cadastro]` | 8 |
| `[Ativos com Certificado]` | 383 (0 sem) |
| Linhas da lista | **92** (57 balanças + 35 rotas) |
| Situação (Visão Operacional) | Balanças 1 Vencido · 1 Vence em breve · 55 Em dia. Rotas 0 · 1 · 34. Pesos 0 · 24 · 302 |
| Cartões (unidades) | Vencido 1; Vence em breve 2 (1 balança + 1 rota; 24 pesos); Em dia 89 |
| Única balança vencida | SCAL-LC04-Z30-BL-001 (PRÓX. 09/10/2026) |
| Pendentes de arquivar | **29 itens** (17 balanças + 12 rotas) = **212 ativos** (17 + 195 pesos). Tolerância 3 dias: 28 / 211; 30 dias: 27 / 210 |
| Defasagem | 210 acima de 90 dias; 1 de 8–30 dias; 1 de 2 dias (rota Z30) |
| Os 212 pendentes | todos "Em dia" na Visão Operacional |
| Validade auxiliar (PERIOD., 21 dias) | Vencidos 210 (16 bal. · 194 pesos); em até 3 semanas 25 (1 · 24); em dia 148 (40 · 108) |
| Divergência > 21 dias | 211 ativos (17 · 194) |
| Rotas | 35; maior AR-LC01-INST-Z01-001 com 42 pesos |

**Por que a página e a validade auxiliar divergem:** 209 dos 210 "vencidos" pela validade auxiliar têm calibração mais nova na planilha sem PDF novo na pasta. Por isso a página usa a situação da Visão Operacional e destaca o "pendente de arquivar".

### Como testar no Desktop
1. Com o Desktop fechado, abra `pbip-dual/Central de Balanças.pbip`. Na primeira vez informe a credencial Conta organizacional para `https://contoso.sharepoint.com/teams/TIMEPLAN`.
2. **Página Inicial › Atualizar**: sem erro de dependência circular nem `ColunasObrigatorias`. Não deixe nada pendente no Power Query.
3. Em uma tabela temporária (sem salvar): `COUNTROWS(Fato_Certificado)` = 106; `COUNTROWS(Certificado_Ativo)` = 667; `[TAGs Fora do Cadastro]` = 8; `[Arquivos para Completar]` = 0; `[Ativos com Certificado]` = 383.
4. Com `Param_Data_Referencia` vazio e relógio em 04/12/2026 (ou selecionando essa data): tabela por `Hierarquia_Ativos[Unidade]` com `[Situação da Unidade]` e `[Unidade no Filtro]`: 92 linhas; 1 Vencido, 2 Vence em breve, 89 Em dia.
5. Por `Situacao_Certificado[Situacao]` com `[Balanças na Faixa]`, `[Rotas na Faixa]`, `[Pesos na Faixa]`, `[Unidades na Faixa]`: Vencido 1·0·0·1; Vence em breve 1·1·24·2; Em dia 55·34·302·89.
6. `[Unidades Pendentes de Arquivar]` 29; balanças 17; rotas 12; `[Ativos Pendentes de Arquivar]` 212. Segmentador `Situacao_Arquivo`: Pendente = 29 linhas, Em ordem = 63.
7. Busca por "SCAL-LC16-Z06-BL-003" (balança) e "AR-LC01-INST-Z01-001" (rota) traz os ativos.
8. `[Link do Último Certificado]` abre o PDF; nenhuma das 29 linhas pendentes está "Vencido".
9. Confirme que a Visão Operacional **não mudou** (`Busca_Tag` intacta).
10. Se não bater, suspeite da data de referência, de planilha mais nova ou de PDFs novos; reexecute a réplica (seção 11).

## 9. Protótipo e plano da página

- **Protótipo:** `prototipos/certificados/index.html` (1600 × 900). Dados reais de `dados.js`, gerado por `python -I prototipos/certificados/gera_dados.py` (réplica, pasta local, aba Colar, cadastro). Testar: cartões, filtros, busca por TAG, ordenação, ícone de PDF; URL `?sit=Vencida`, `?pend=1`, `?pdf=1`, `?destacar=1`. Captura: `prototipos/certificados/captura.png`. Estado: **aprovado em 05/12**.
- **Deneb:** cartões de situação (clicáveis, filtram a página). **Nativo:** lista por unidade (situação, próxima calibração, dias, última calibração, data/nº/tipo/link do último certificado, pesos na unidade, conferência), busca por TAG (`Busca_Certificado`), segmentador `Situacao_Arquivo`, Diretoria/Área, menu lateral e cabeçalho. Fallback sem Deneb: cartões nativos.
- **Menu:** inserir "Certificados" **antes de Como usar** na lista `MENU` de `deneb/gerar_pagina.py` (a constante `AJUDA` é Como usar) e na lista equivalente de `deneb/gerar_fundos.py`; rodar `gerar_fundos.py` e depois `gerar_pagina.py`. O protótipo já traz isso em `lateral.js`.
- **Ajuste de fidelidade (05/12):** faixa Conferência = rótulo | `[Texto Arquivos para Completar]` (196 px) | `[Texto TAGs Fora do Cadastro]` (258, dica com as TAGs) | `[Texto Pendentes de Arquivar]` (280) | segmentador `Situacao_Arquivo` (240) | `[Texto Último Certificado]`. Lista = cartão branco (textbox, dica à direita) + cartão `[Resumo da Lista de Certificados]` + tabela nativa 40 px abaixo, colunas/rótulos/larguras do protótipo (Ativo 176, Descrição 106, Ativos 56, Últ. calibração 126, Próx. calibração 134, Dias 52, Situação 124, Nº certificado 118, Tipo 150, Calibrado em 108, Arquivamento 108, PDF 50); Situação com fundo colorido, Dias coloridos, Ativos/Dias à direita. Só a página 0007 foi regravada (via `grava_pagina(CERT, visuais_certificados())`, sem rodar o `main` do gerador). Não dá no Power BI: chip "Pendente" com borda, negrito parcial (número) nos textos da faixa, "Último certificado" alinhado à direita, filtros em chips (✕) no topo da lista, dica rica por linha (painel), linhas de 36 px exatas, negrito na coluna Ativo, data em cinza nas pendentes.
- **Gerada em 05/12:** `deneb/construir_certificados.py` grava `deneb/certificados-cartoes.json`; `visuais_certificados()` em `gerar_pagina.py` (lista `tableEx` filtrada por `[Unidade no Filtro]` não vazio, faixa Conferência com cartões `[Aviso de Certificados Pendentes]`/`[Aviso dos Certificados]` e segmentador `Situacao_Arquivo`; Limpar filtros = ClearAllSlicers, pois o indicador Estado Inicial navegaria para a Visão Operacional). Sem medida nova; `[Situação da Unidade]` já usa o menor prazo (rota = pior peso). Validador: 105 visuais, 6 páginas, 0 erros. Outras páginas: restaurado o estado salvo pelo Desktop, só menu e tabOrder mudaram.
- **Lista refeita em Deneb (05/12, decisão do usuário; backup `_backup/2026-12-05-certificados-lista-deneb/antes/`, capturas em `.../capturas/`):** substitui a tabela nativa (`tableEx`), o cartão-fundo e o cartão `[Resumo da Lista de Certificados]` (a medida segue no modelo, sem uso). Spec `deneb/certificados-lista.json` (gravada por `deneb/construir_certificados.py`, junto com `certificados-cartoes.json`); visual `a1c0b2a1ad0e5e1a7031` em `visuais_certificados()` com o filtro `[Unidade no Filtro]` não vazio, sem filtro cruzado (`enableSelection` desligado) e sem clique na linha. Colunas (larguras em px, total 1332 − 16): Ativo 176, Descrição (o que sobra, ~116), Ativos 56, Últ. calibração 112, **Prazo (planilha)** 124 = `[Próxima Calibração]`, **Próx. WO** 100 = `[Próxima WO Released]` (dica com `[Número da Próxima WO]`; vazio = "sem WO"), Dias 50, Situação 120 (`[Situação da Unidade]`, prazo da planilha), Nº certificado 108, Tipo 100, Calibrado em 102, Arquivamento 108 (selo "Pendente"), PDF 44 (ícone com `href` = `[Link do Último Certificado]`). Cabeçalho clicável ordena (vazio sempre por último), rolagem pela roda, entrada animada (`duracaoEntrada`). Protótipo `prototipos/certificados/` atualizado com as duas colunas de data. Medidas projetadas: as já existentes mais `[Próxima WO Released]` e `[Número da Próxima WO]` (backup `_backup/2026-12-05-prox-wo/`). Só a página 0007 foi regravada. Validador: 107 visuais, 6 páginas, 0 erros. Pendente no Desktop: ver se o `href` do Deneb abre o PDF (o Power BI pode pedir confirmação para sair do relatório), formato das datas (o Deneb entrega `Date`; a spec soma 12 h antes de formatar) e a dica por linha.
- **Roteiro de geração** (só após ok e validação do modelo): spec dos cartões em `deneb/` › página nova no gerador com id próprio › backup em `_backup/` › Desktop **fechado** › `python -I deneb/gerar_pagina.py pbip-dual` › `deneb/validar_pbir.py` › abrir e validar no Desktop.
- **Pedidos de modelo pendentes:** nenhum conhecido. Mudar a tolerância ou a situação da rota = só `[Tolerância de Arquivamento (Dias)]` / `[Situação da Unidade]`.

## 10. Pendências e riscos

| # | Pendência / risco | Responsável sugerido |
|---|---|---|
| 1 | ~~Validar o modelo no Desktop~~ Página confirmada pelo usuário em 05/12; falta registrar a conferência número a número da seção 8 e testar o `href` do PDF no Deneb, o formato das datas e a dica por linha | Usuário ou `especialista-qa` |
| 2 | ~~Ok final do protótipo~~ Aprovado em 05/12 | — |
| 3 | ~~Gerar a página e o item de menu~~ Feito em 05/12. Resta: altura da faixa de Conferência salva pelo Desktop (51,6/56 px, passa da margem) — levar ao gerador se for intencional | `especialista-relatorio` |
| 4 | Tolerância do "pendente de arquivar" = 0 dia (mantida em 05/12; revisável) | Usuário |
| 5 | Situação da rota = pior peso (adotada em 05/12; revisável) | Usuário |
| 5b | Validade de 1 ano (decisão de 04/12) não está no modelo: a página segue a planilha (B1 da auditoria); `FrequenciaDias` ainda é PERIOD. Decidir se a validade auxiliar vira `DataCalibracao + 365` | Usuário / `especialista-dados` |
| 5c | `Como usar` não explica esta página | `especialista-relatorio` (com protótipo) |
| 6 | Leitura da pasta para "Todos da EMPRESAX" (ou grupo da TI) | TI / dono do site TIMEPLAN |
| 7 | Política do tenant para o Deneb e licença dos leitores | `especialista-governanca` com a TI |
| 8 | Credencial TIMEPLAN e atualização agendada no Serviço | `especialista-governanca` |
| 9 | WO concluída ainda inexistente no relatório; definir quando trocar a fonte | Usuário / `especialista-dados` |
| 10 | 212 ativos pendentes: subir os PDFs novos (a página e a validade auxiliar divergem até lá) | Planejamento e Calibração |
| 11 | 8 TAGs fora do cadastro (Manutenível 0): corrigir ou ignorar | Planejamento e Calibração |
| 12 | Conferir 7 pesos sem certificado na carga de 03/12 (MOAGEM B-23 P/02; PORTO A6A P31–P36); pela rota o modelo mostra 383/383 | Planejamento e Calibração |
| 13 | Dono que valida os KPIs e ok final da pergunta de negócio (brief, seção 1) | Usuário |
| 14 | Biblioteca com 1 certificado de exemplo e instrução para quem sobe arquivos | Usuário |
| 15 | Risco: `$expand` de 4 níveis pode ser recusado; plano B = uma chamada por nível (fonte dinâmica, evitar no Serviço) | `performance-carga` |
| 16 | Risco: arquivo fora do 3º nível não aparece nem avisa | Quem mantém a pasta |
| 17 | Risco: "acesso negado" para quem não tem leitura; grupo do App = grupo de leitura | Governança |
| 18 | Aval da Comunicação do cabeçalho antes de publicar (`CLAUDE.md`, 6f) | Usuário |
| 19 | `PASSO-A-PASSO-SHAREPOINT.md` cita colunas não criadas; ajustar | Quem mantém o kit |

## 11. Mapa de arquivos, scripts e glossário

### Onde está cada coisa

| Assunto | Caminho |
|---|---|
| Brief e decisões P1–P12 | `discovery/brief-certificados.md` |
| Diário do projeto | `CLAUDE.md` (linha 6m) |
| Roteiro do SharePoint | `certificados-sharepoint/PASSO-A-PASSO-SHAREPOINT.md` |
| Estrutura local de pastas | `certificados-sharepoint/Certificados/` |
| Carga inicial (330 PDFs, OCR em 67) | `certificados-sharepoint/preenchimento/` (`extrai_certificados.py`, `plano-copia.csv`, `preenchimento-certificados.xlsx`, `LEIA-ME.md`) |
| Modelo e medidas (texto) | `templates/data-model-tmpl.md`, `templates/measures-catalog-tmpl.md` |
| Protótipo | `prototipos/certificados/` |
| Projeto Power BI | `pbip-dual/Central de Balanças.pbip` (o `testepbip/` não é alterado) |
| Gerador, menu, validador | `deneb/gerar_pagina.py` (`MENU`), `deneb/gerar_fundos.py`, `deneb/validar_pbir.py` |
| Fluxograma | https://claude.ai/artifact/HNiT6uraDw8RKbCNG4NfZ6 |

### Backups e scripts (cada `_backup/<pasta>/` tem `antes/` e `preparado/`)

| Pasta | Conteúdo |
|---|---|
| `_backup/2026-12-03-certificados-modelo/` | Modelo inicial: `aplica.py`, `replica.py`, `leitor.py`, `replica-saida-2026-12-03.txt` |
| `_backup/2026-12-03-certificados-rota/` | Pesos pela rota: `aplica_rota.py`, `replica_rota.py` |
| `_backup/2026-12-03-certificados-historicos-retirados/` | Os 16 PDFs históricos de CALCINAÇÃO |
| `_backup/2026-12-04-certificados-period/` | PERIOD. e janela de 21 dias: `aplica_period.py`, `replica_period.py` |
| `_backup/2026-12-04-certificados-pagina-modelo/` | Modelo da página: `aplica_pagina.py`, `replica_pagina.py`; conferência completa em `replica-pagina-saida-2026-12-04.txt` |

**Como reexecutar:**
- Aplicar no modelo (Desktop **fechado**): `python -I aplica_pagina.py <raiz do pbip-dual> [--simular]`; `--simular` grava em `preparado/saida/` sem tocar no projeto. Os scripts são sequenciais; já estão aplicados, não reaplicar sem necessidade.
- Réplica de números: `python -I replica_pagina.py` dentro de `preparado/` (ajuste os caminhos das planilhas e da pasta sincronizada no topo se mudar de máquina).
- Voltar um estado: copiar de `antes/` do backup correspondente.

### Glossário

- **Asset Number:** identificador do ativo no eAM; para balança é a TAG principal (`Tag_eAM`); para peso, a TAG do peso.
- **Rota (Asset Route, `AR-...`):** conjunto de pesos calibrados juntos; vira uma atividade no eAM.
- **TAG:** nome do ativo na planilha ou no certificado; no SharePoint, a coluna `TAGs`.
- **eAM / Orbit:** sistema de manutenção e plataforma de relatórios de onde vêm atividades e WOs.
- **Quasar:** relatório de atividades do eAM (filtrado por Recurso `CS-CALIB`).
- **WO:** ordem de trabalho do eAM; "concluída" = Complete/Closed (ainda ausente nos dados).
- **PERIOD.:** coluna da planilha com a periodicidade da calibração, em dias.
- **Manutenível:** coluna da planilha; 0 tira o ativo do BI inteiro.
- **ÚLT. / PRÓX. CALIBRAÇÃO:** datas digitadas na planilha; base da Visão Operacional e da situação da página.
- **ChaveAtivo:** chave do modelo que liga hierarquia, fatos e ponte de certificados.
- **Pendente de arquivar:** calibração lançada na planilha com certificado ainda não arquivado.
- **Réplica:** script em Python que calcula os números esperados fora do Power BI.
