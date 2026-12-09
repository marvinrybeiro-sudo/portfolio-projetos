# 01 — Arquitetura, fontes e modelo

Última atualização: 05/12/2026 · Fontes: `CLAUDE.md` (observações técnicas, linhas 6g, 6k, 6m), `templates/data-model-tmpl.md`, `templates/measures-catalog-tmpl.md`, `decisoes/ADR-001-visuais-html-deneb.md`, arquivos TMDL do `pbip-dual`.

Voltar ao [índice](README.md) · Anterior: [00](00-visao-geral.md) · Próximo: [02 — Rotinas](02-rotinas-de-operacao.md)

---

## 1. Visão em camadas

```mermaid
flowchart LR
  subgraph SP[SharePoint Online - 3 sites]
    A[CentralBalancasEmpX<br/>CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx]
    B[RelatoriosEAM<br/>Quasar, WOs, Routing do eAM]
    C[TIMEPLAN<br/>pasta Certificados - PDFs + colunas]
  end
  A -->|SharePoint.Contents| PQ[Power Query M]
  B -->|Web.Contents URL literal| PQ
  C -->|Web.Contents API REST| PQ
  PQ --> M[Modelo semântico Import<br/>pbip-dual]
  M --> D[Visuais Deneb - specs deneb/*.json]
  M --> N[Visuais nativos - segmentadores, botões, tabela]
  D --> R[Relatório 6 páginas]
  N --> R
  R -.etapa 7, não feita.-> APP[App do Power BI Service]
```

Por que cada camada:
- **Planilha de controle** é a fonte oficial do cadastro e das datas de calibração (decisão do usuário, 20/10/2026). O eAM não guarda essas datas.
- **Orbit/eAM** é a fonte das **atividades** (Quasar) e das **WOs** desde 23/11/2026; a aba `ATIVIDADES` da planilha foi descontinuada.
- **Pasta de certificados** guarda os PDFs; o Power BI lê só os metadados (colunas) e o link, nunca o conteúdo do PDF.
- **Import:** fontes Excel/SharePoint não têm DirectQuery e o volume é pequeno (`data-model-tmpl.md`, "Decisão de Conectividade").
- **Deneb:** ver seção 6.

## 2. Fontes, endereços e credenciais

| Fonte | Endereço (literal no modelo) | Consultas que leem | Como lê | Credencial no Desktop |
|---|---|---|---|---|
| Planilha de controle | Site `https://contoso.sharepoint.com/teams/CentralBalancasEmpX`, pasta `Shared Documents/General/`, arquivo `CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx` | `Fato_Balanca_Calibracao`, `Fato_Peso_Calibracao`, `Dim_Area_Diretoria` | `SharePoint.Contents(Site, [ApiVersion = 15])` navegando pelos segmentos da pasta | Conta organizacional, site CentralBalancasEmpX |
| Orbit (eAM) | `https://contoso.sharepoint.com/sites/RelatoriosEAM/Shared Documents/SOA-PROD/EAM/` + `quasar_atividades_contratada_c_cs_calib.xlsx`, `WOs_contratada_c_cs_calib.xlsx`, `activitiesroutings_cscalib.xlsx` | `Dim_Atividade_eAM` (2 leituras: Quasar e Routing), `WOs_Base` (WOs) | `Web.Contents("<URL completa literal do arquivo>")` | Conta organizacional (outro site: login próprio) |
| Certificados | `https://contoso.sharepoint.com/teams/TIMEPLAN`, biblioteca Documentos, pasta `PC&S REF/02. Planejamento/Ações de melhoria  planejamento/Calibração de balança/Certificados` (**dois espaços** em "melhoria  planejamento") | `Certificados_Base` → `Fato_Certificado`, `Certificado_Tag` | 1 `Web.Contents` na API REST `_api/web/GetFolderByServerRelativePath(...)/Folders?$expand=Folders/Folders/Files/ListItemAllFields` | Conta organizacional, site TIMEPLAN |

Regras e porquês:
- **Orbit por `Web.Contents` e URL literal:** a biblioteca do RelatoriosEAM tem mais de 5.000 itens e `SharePoint.Contents` falha com HTTP 500 (limite de exibição de lista). URL **literal** (sem montar a partir de parâmetros) para a fonte ser estática no Serviço. Os parâmetros `Orbit_Site`, `Orbit_Pasta` e `Orbit_Atividade_Antiga` existem em `expressions.tmdl`, mas a URL dos arquivos está escrita por extenso nas consultas.
- **Histórico da credencial do Orbit:** 26/11, tentativa de um login único pela raiz `https://contoso.sharepoint.com` falhou ("credencial inválida") e foi revertida; 27/11, a causa de o erro voltar era o `unappliedChanges.json` (ver [03](03-como-manter.md), armadilhas). O nível exato em que a credencial do Orbit foi gravada no Desktop do dono **não está registrado** (ver [lacunas](README.md#lacunas-do-kit)).
- **Certificados:** ler só a pasta (a biblioteca Documentos do TIMEPLAN pode passar de 5.000 itens). Só o 3º nível (área › tipo › ano) é lido.
- **Arquivos locais** na raiz (`CONTROLE AUXILIAR ... .xlsx`, `basesorbit/`, `Assets.xlsx` etc.) servem **só para análise e réplicas**; o modelo não os lê.
- **Contrato da planilha:** se faltar cabeçalho essencial, a atualização para com o erro `ColunasObrigatorias` (lista em `data-model-tmpl.md`, "Contrato da planilha"). `Manutenível` é opcional. A aba de áreas pode se chamar `Dim_Area_Diretoria` **ou** `ÁREAS E DIRETORIAS`, mas tem de existir **exatamente uma** (duas = erro).
- **Gateway:** não precisa (tudo é nuvem). No Serviço, cada site terá credencial OAuth2 própria (ver `decisoes/plano-publicacao.md`, D5–D6; o plano foi escrito para o `testepbip` com um só site e precisa ser revisto).

## 3. `pbip-dual` × `testepbip`

| | `pbip-dual/` (em uso) | `testepbip/` (anterior) |
|---|---|---|
| Criado | 23/11/2026, cópia do `testepbip` | 19/10/2026 |
| Páginas | Início, Visão Operacional, Horizonte de Atividades, Programação semanal, Certificados, Como usar (107 visuais) | Início, Visão Operacional, Simulação, Como usar |
| Atividades | eAM/Orbit (Quasar + WOs) | aba `ATIVIDADES` (descontinuada em 23/11) |
| Altera? | Sim, é o projeto vivo | Só se pedido (`python -I deneb/gerar_pagina.py testepbip` ou `CB_PROJETO`) |

Arquivo para abrir: `pbip-dual/Central de Balanças.pbip`.

## 4. Modelo semântico (`pbip-dual`)

Detalhe de cada tabela e coluna: `templates/data-model-tmpl.md`. Fórmulas: `templates/measures-catalog-tmpl.md`. O modelo tem **216 medidas** na tabela `_Medidas` (contagem do TMDL em 05/12/2026), organizadas em pastas.

### 4.1 Tabelas

| Tabela | Tipo | Grão / papel |
|---|---|---|
| `Fato_Balanca_Calibracao` | M (planilha, aba `BALANÇAS - GERAL`) | 1 linha por balança manutenível; `Tag_eAM` = Asset Number |
| `Fato_Peso_Calibracao` | M (abas `PESOS - GERAL` e `PESOS DESATIVADOS`) | 1 linha por peso; `Tag` = Asset Number; `Parent Asset` faz o vínculo; `AssetRoute` = rota |
| `Dim_Area_Diretoria` | M (aba de áreas) | Área → Diretoria; `AreaVirtual` = "Sim" só na linha reservada `REFINARIA` (atendimento semanal) |
| `Dim_Calendario` | M, dinâmica | Da calibração mais antiga até a mais distante; semana ISO |
| `Hierarquia_Ativos` | DAX | 1 linha por ativo (balança ou peso): árvore, filtro de área, rota, unidade dos certificados |
| `Busca_Tag` | DAX | Termos de busca da Visão Operacional (TAG de balança traz os pesos) |
| `Situacao_Prazo` | DAX desconectada | Faixas dos cartões da Visão Operacional |
| `Opcao_Pesos` | desconectada | "Incluir desativados"; caixa retirada em 20/10, tabela mantida |
| `Param_Data_Referencia` | DAX desconectada | Data de referência para reproduzir um dia (usar só em conferência) |
| `Dim_Atividade_eAM` | M (Quasar + Routing) | 1 linha por atividade CS-CALIB (95 em 23/11) |
| `Fato_WO` | M (de `WOs_Base`) | 1 linha por WO das atividades (139 em 23/11); isolada |
| `Fato_WO_Duplicata` | M | WOs abertas da atividade antiga do Z26; sem uso em página desde 29/11 |
| `Atividade_Ocorrencia` | M | Ocorrências: grade da Quasar e WOs, com `Visao` (Ideal, Planejado, Ambas) |
| `Busca_Atividade` | DAX | Busca da página Atividades eAM (retirada); sem uso |
| `Param_Visao`, `Param_Horizonte`, `Param_Periodo`, `Param_Tecnicos`, `Param_Horas_Uteis`, `Param_Horas_Sabado`, `Param_Semana` | desconectadas | Parâmetros do Horizonte e da Programação |
| `Dim_Feriado` | M estática (`#table`) | 31 linhas de feriados e pontes; sem relação |
| `Fato_Certificado`, `Certificado_Tag` | M (de `Certificados_Base`) | 1 por arquivo / 1 por TAG do arquivo |
| `Certificado_Ativo` | DAX | Ponte arquivo × ativo (balança, rota expandida em pesos, peso) |
| `Situacao_Certificado`, `Situacao_Arquivo`, `Busca_Certificado` | DAX | Cartões, segmentador e busca da página Certificados |

Consultas de apoio (não carregadas, em `expressions.tmdl`): `WOs_Base` (arquivo de WOs de 22 MB lido uma vez) e `Certificados_Base`.

### 4.2 Relacionamentos

| De | Para | Card. | Filtro |
|---|---|---|---|
| `Dim_Area_Diretoria[Area]` | `Hierarquia_Ativos[Area]` | 1:N | único |
| `Hierarquia_Ativos[ChaveAtivo]` | `Fato_Balanca_Calibracao[ChaveAtivo]`, `Fato_Peso_Calibracao[ChaveAtivo]` | 1:N | único |
| `Busca_Tag[ChaveAtivo]` | `Hierarquia_Ativos[ChaveAtivo]` | N:1 | **duplo** |
| `Dim_Calendario[Data]` | ativas: `Fato_Balanca_Calibracao[ProximaCalibracao]` e `Fato_Peso_Calibracao[ValidadeCertificado]` (última + 730 dias); inativas: `UltimaCalibracao` das duas | 1:N | único |
| `Dim_Area_Diretoria[Area]` | `Dim_Atividade_eAM[Area]` | 1:N | único |
| `Dim_Atividade_eAM[Atividade]` | `Atividade_Ocorrencia[Atividade]` | 1:N | único |
| `Busca_Atividade[Atividade]` | `Dim_Atividade_eAM[Atividade]` | N:1 | duplo |
| `Fato_Certificado[IdCertificado]` | `Certificado_Ativo[IdCertificado]` | 1:N | único |
| `Hierarquia_Ativos[ChaveAtivo]` | `Certificado_Ativo[ChaveAtivo]` | 1:N | único |
| `Busca_Certificado[ChaveAtivo]` | `Hierarquia_Ativos[ChaveAtivo]` | N:1 | **duplo** |

Por que assim: as fatos não se ligam direto a `Dim_Area_Diretoria`; o filtro de área passa pela hierarquia (o peso vinculado fica na área **da balança**, decisão de 19/10). `Atividade_Ocorrencia` não se liga a `Dim_Calendario` para não interferir no segmentador de período da Visão Operacional. `Fato_WO`, `Dim_Feriado` e os `Param_*` não têm relacionamento: as medidas leem por `TREATAS`, `LOOKUPVALUE` ou `SELECTEDVALUE`.

### 4.3 Data de referência

`[Data de Referência]` = data escolhida em `Param_Data_Referencia` ou `TODAY()`. Todos os prazos partem dela. No Serviço, `TODAY()` é UTC: entre 21h e 24h de São Luís o relatório já estará no dia seguinte. A correção proposta (UTC−3) está em `decisoes/plano-publicacao.md`, D8, e **não foi aplicada** (conferido no TMDL em 05/12).

### 4.4 Regras de negócio centrais

- **Manutenível = 0** tira o ativo do BI inteiro; vazio com TAG = 1. Coluna opcional.
- **Situação do prazo** (Visão Operacional, Início, Certificados): Vencida = próxima calibração antes da referência; Até 30 dias; Em dia; Sem data. Balança usa `PRÓX. CALIBRAÇÃO`; peso usa `ÚLT. CALIBRAÇÃO + 730 dias` (constante `DiasValidadeCertificado` = 730 em `Fato_Peso_Calibracao`). "Esta semana" = vence até o domingo da semana da referência.
- **Vínculo do peso:** `Parent Asset` = Asset Number de exatamente uma balança manutenível. Pesos com Parent = prédio são **compartilhados de propósito** (regra do usuário, 19/11); só os 13 de LINGOTAMENTO sem Parent ficam "Pesos não vinculados".
- **Rota de pesos:** pesos são calibrados por rota (`AR-...`); 1 atividade por rota, nunca ocorrência por peso.
- **Ideal × Planejado:** Ideal = grade `Último serviço + k × Intervalo`; Planejado = WOs não canceladas + a grade "a lançar" depois da cobertura das WOs. A WO nunca desloca a grade. WO cancelada sem substituta = serviço cancelado na data (03/12).
- **Capacidade:** técnicos × horas por dia (seg–sex, sábado) × fator do dia em `Dim_Feriado`. Padrão 1 × 7 h, sábado 0 = 35 HH/semana.

## 5. Relatório

- **Página 1600 × 900**, menu lateral de 220 px (imagem de fundo por página, `deneb/fundos/`, mais botões nativos transparentes), conteúdo de x = 244 a 1576.
- **Cabeçalho:** assinatura EMPRESAX 114 × 77, traço `#C5D8EA`, "Central de / Balanças" em `#135B93`.
- **Tema:** `templates/central-balancas-empresax-theme.json` (o gerador copia para o relatório).
- Todas as páginas são **geradas** por `deneb/gerar_pagina.py` com ids fixos. Ver [03](03-como-manter.md).

| Página | Id | Visuais (05/12) |
|---|---|---:|
| Início | `a1c0b2a1ad0e5e1a0002` | 15 |
| Visão Operacional | `a1c0b2a1ad0e5e1a0001` | 19 |
| Horizonte de Atividades | `a1c0b2a1ad0e5e1a0004` | 20 |
| Programação semanal | `a1c0b2a1ad0e5e1a0006` | 20 |
| Certificados | `a1c0b2a1ad0e5e1a0007` | 21 |
| Como usar | `a1c0b2a1ad0e5e1a0003` | 12 |

## 6. Deneb: o que é e por quê

Deneb é um visual do AppSource (gratuito, MIT, certificado) que desenha **specs Vega/Vega-Lite** com os dados do modelo. ADR-001 (19/10/2026) escolheu a opção B, Deneb dentro do Power BI, porque:
- mantém o modelo semântico, a atualização agendada e o App (a opção A, HTML solto, sairia da governança);
- a árvore Diretoria › Área › Balança › Peso, a agenda com rolagem e os cartões clicáveis não saem bem nos visuais nativos;
- o visual customizado próprio (`pbiviz`, opção C) exigiria Node.js e aprovação de visual organizacional.

Detalhes que quem mantém precisa saber:
- GUID `deneb7E15AEF80B9E4D4F8E12924291ECE89A`; o gerador repõe `vega.version = '6.4.0'` (o Deneb grava isso ao salvar).
- **Filtro cruzado:** `pbiCrossFilterApply(event, 'datum.Campo == _{campo}_', {limit: 2500})`, modo de seleção avançado. Expressão é filtro Vega sobre o dataset (`datum.X`, não `@X`). Limite padrão de 50 pontos não basta (REFINARIA tem ~266).
- **Seleção:** destaque por `datum.__selected__ == 'on'`, com sinal interno de reserva (o Deneb pode recriar a view a cada filtro, issue #504).
- **Animação de entrada:** sinais `t0`/`t` e `duracaoEntrada`; zerar `DURACAO_ENTRADA`, `DURACAO_HOME` e `ANIMAR_ILUSTRACAO = False` no gerador se o timer não rodar.
- **Risco aberto:** a política do tenant para visuais do AppSource **no Serviço**. Funcionar no Desktop não prova que funciona publicado. Plano B (ADR-001): refazer em nativos sobre o mesmo modelo, com protótipo aprovado antes.
