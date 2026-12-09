# 03 — Como manter (modelo, visuais, armadilhas, ferramentas)

Última atualização: 05/12/2026 · Fontes: `CLAUDE.md` (regra do usuário, observações técnicas), `00-constitution.md`, `01-guia-mestre.md`, cabeçalhos de `deneb/*.py`, `.claude/agents/`, `.claude/skills/`, memória do usuário.

Voltar ao [índice](README.md) · Anterior: [02](02-rotinas-de-operacao.md) · Próximo: [04 — Pendências](04-pendencias-e-contatos.md)

---

## 1. Fluxo obrigatório de qualquer mudança

```
Discovery (pergunta de negócio) → Modelo (M/DAX) → Protótipo HTML aprovado → Visual no PBIP → Validação no Desktop → Kit de handoff atualizado
```

| Passo | Regra | Onde fica |
|---|---|---|
| Discovery | Nenhuma medida ou visual sem pergunta de negócio confirmada (Constituição, artigos I e VIII). Pedido novo de escopo incerto começa aqui | `discovery/`, `templates/dashboard-brief-tmpl.md`, `checklists/discovery-checklist.md` |
| Modelo | Pode vir **antes** do protótipo. Sempre com backup e réplica dos números | `pbip-dual/…SemanticModel/`, `templates/data-model-tmpl.md`, `templates/measures-catalog-tmpl.md` |
| Protótipo | **Regra do usuário (21/10/2026): nenhum visual é criado no Power BI antes de o usuário aprovar um protótipo HTML + CSS + JS** em `prototipos/<página>/`: 1600 × 900 escalando para a janela, dados reais da cópia local (`gera_dados.py` → `dados.js`), só o que o Deneb ou o nativo conseguem fazer, rodapé dizendo o que vira Deneb e o que vira nativo, design system EMPRESAX | `prototipos/` |
| Visual | Spec em `deneb/` + gerador, com o Desktop fechado | `deneb/` |
| Validação | O usuário confere no Desktop; o `especialista-qa` monta o roteiro | `checklists/` |
| Kit | **Regra do usuário (04/12/2026):** etapa concluída sem atualizar `handoff/` = etapa não concluída. Atualize também a linha da etapa no `CLAUDE.md` | `handoff/`, `CLAUDE.md` |

Gates formais de cada fase: `checklists/*-checklist.md`. O gate de QA (etapa 6) **ainda está aberto** (`checklists/qa-checklist.md`, verdict CONCERNS em 17/11).

## 2. Ferramentas e ambiente

- **Power BI Desktop** com suporte a PBIP/PBIR e TMDL.
- **Python 3** com `python -I` (modo isolado; regra do projeto para scripts e dados não confiáveis). Pacotes: `jsonschema` (validador), `vl-convert-python` (fundos do menu e testes de spec; há a wheel `vl_convert_python-1.9.0.post1-cp37-abi3-win_amd64.whl` na raiz), `openpyxl` (réplicas que leem Excel). Não há `requirements.txt`.
- Node.js **não** é necessário (a TI foi consultada em 20/10; resposta não registrada).
- Navegador para abrir os protótipos (`index.html` funciona sem servidor).

## 3. Como alterar um visual

O que vale é o que está em `deneb/*.json` e em `deneb/gerar_pagina.py`. **Edição feita no editor do Deneb dentro do Desktop é perdida** na próxima geração, a menos que seja copiada de volta para a spec.

| Página | Spec(s) | Construtor (se houver) |
|---|---|---|
| Início | `home.json` | — |
| Visão Operacional | `cartoes-situacao.json`, `arvore-ativos.json`, `agenda-semanal.json`, `proximas-calibracoes.json` | — (as três últimas foram montadas por `prototipos/visao-rotas/deneb/gera_specs.py` em 01/12) |
| Horizonte de Atividades | `simulacao.json`, `simulacao-lista.json` | `construir_simulacao_dual.py` |
| Programação semanal | `programacao-semanal.json` | `construir_programacao.py` |
| Certificados | `certificados-cartoes.json`, `certificados-lista.json` | `construir_certificados.py` |
| (retirada) Atividades eAM | `eam-*.json` | `construir_atividades_eam.py` |

Passo a passo:
1. Protótipo aprovado (seção 1).
2. **Backup** do que vai mudar: `_backup/AAAA-MM-DD-assunto/antes/` (copie `deneb/` e a pasta `pbip-dual/Central de Balanças.Report/definition/`).
3. Edite a spec ou o construtor. Se houver construtor, rode-o: `python -I deneb/construir_<pagina>.py`.
4. Se mudou o **menu** (página nova ou retirada): uma linha em `MENU` (`gerar_pagina.py`) **e** um item na mesma posição em `ITENS` (`gerar_fundos.py`); rode `python -I deneb/gerar_fundos.py`.
5. **Feche o Power BI Desktop.**
6. Gere: `python -I deneb/gerar_pagina.py` (padrão `pbip-dual`; `testepbip` só por argumento ou `CB_PROJETO`).
7. Valide: `python -I deneb/validar_pbir.py` (baixa os schemas uma vez; troca a URL 2.14.0 não publicada pela 2.13.0). Esperado em 05/12: **107 visuais, 6 páginas, 0 erros**.
8. Abra no Desktop e confira; tire capturas para o backup.
9. Atualize o kit e o `CLAUDE.md`.

**Cuidado: `main()` regrava as 6 páginas** e o `pages.json` (ordem, página ativa = Início), o tema, o logo e os fundos. Isso sobrescreve o estado que o Desktop salvou (segmentadores, semana escolhida, ajustes de tamanho). Nas últimas etapas o costume foi regravar **só a página alterada** chamando `grava_pagina(<ID>, <função de visuais>())` sem rodar `main()` (ex.: Certificados em 05/12), ou rodar `main()` e devolver as outras páginas do backup. A forma exata do comando usado não está registrada; um jeito possível (não testado):

```bash
python -I -c "import runpy, sys; sys.argv = ['gerar_pagina.py', 'pbip-dual']; g = runpy.run_path('deneb/gerar_pagina.py', run_name='so_funcoes'); g['grava_pagina'](g['CERT'], g['visuais_certificados']())"
```

Constantes úteis do gerador: `DURACAO_ENTRADA`, `DURACAO_HOME`, `ANIMAR_ILUSTRACAO` (animação); `HORIZONTE_PADRAO`, `TECNICOS_PADRAO`, `HORAS_UTEIS_PADRAO`, `HORAS_SABADO_PADRAO`, `VISAO_PADRAO`, `PERIODO_INICIO` (valores salvos do Horizonte); `ALT_CONTROLES_SIM` = 76 (com menos o segmentador de valor único vira só o funil); `LARGURA`, `MARGEM`, `ESPACO`, `LATERAL` (geometria).

## 4. Como alterar o modelo

1. Peça ao `especialista-dados` (ou faça você) com o **Desktop fechado**.
2. **Backup** em `_backup/AAAA-MM-DD-assunto/antes/` (o `SemanticModel/definition` inteiro ou os `.tmdl` tocados).
3. Padrão dos últimos ciclos: script `_backup/<assunto>/preparado/aplica.py` que edita os TMDL, com `--simular` (grava em `preparado/saida/` sem tocar no projeto), e réplica `replica.py` que calcula o esperado. Os scripts já aplicados **não devem ser reaplicados**.
4. Formato dos arquivos TMDL: UTF-8 **sem BOM**, quebras de linha **CRLF** (conferido em 05/12), indentação por tabulação.
5. Rode a réplica e registre os números com a data de referência.
6. Abra no Desktop, **Atualizar**, confira na tabela temporária, salve sem deixar nada pendente no Power Query.
7. Documente: `templates/data-model-tmpl.md`, `templates/measures-catalog-tmpl.md`, kit, `CLAUDE.md`.

Boas práticas que o projeto exige (memória "otimizar carga"):
- Ler cada arquivo **uma vez** (consultas de apoio `WOs_Base`, `Certificados_Base`); `Table.SelectColumns` e filtros logo após os cabeçalhos; `List.Buffer` + `List.Contains` no lugar de `NestedJoin` linha a linha.
- Fonte do SharePoint por navegação direta à pasta (planilha) ou `Web.Contents` com **URL literal** (Orbit, certificados). Nunca `SharePoint.Files` do site inteiro.
- Trava `ColunasObrigatorias` em toda consulta nova de planilha/relatório.
- Medida antes de coluna calculada; coluna DAX que leia tabela relacionada pode criar **dependência circular** (as tabelas calculadas novas leem as fatos, nunca `Hierarquia_Ativos` quando ela já depende delas).
- Em medidas da Programação/Horizonte, `REMOVEFILTERS` das **27 colunas** de `Atividade_Ocorrencia`, nunca da tabela inteira. Coluna nova nessa tabela = incluir na lista.
- Sem RLS (todos veem tudo).

## 5. Armadilhas conhecidas

| Armadilha | O que acontece | Como evitar |
|---|---|---|
| `SemanticModel/.pbi/unappliedChanges.json` | O Desktop reaplica consultas antigas pendentes ao abrir e desfaz correções (erro do Orbit, 25–27/11) | Nunca deixar o Power Query com pendências; se o arquivo existir, mova-o para um backup com o Desktop fechado. Ele está no `.gitignore` |
| Desktop aberto ao gerar ou aplicar | O Desktop sobrescreve ao salvar | Gerar e aplicar sempre com o Desktop fechado |
| Desktop salvando estado | Segmentadores (Horizonte = 5, Período limpo, Visão sem escolha, semana marcada) e página ativa mudam no PBIR; campos tirados de visuais (ex.: coluna Tipo da lista de certificados, 05/12) | Conferir o `git diff` do Report antes de gerar; devolver do backup o que não foi intencional |
| `///` em relacionamento | O Desktop não abre ("A propriedade 'description' é desconhecida", 19/10) | Descrição só em tabela, coluna e medida |
| Nomes com `@` e variável `Id` em tabela calculada | Erro de sintaxe em `Certificado_Ativo` (05/12) | Usar nomes simples (`cId…`, `vId`) |
| Limite de 260 caracteres do Windows | O Desktop não abre o projeto na pasta do OneDrive | Trabalhar nesta cópia curta; nomes de arquivos e pastas curtos |
| `vega.version` | O Deneb grava `6.4.0` ao salvar | O gerador já repõe; não estranhe no diff |
| Schema 2.14.0 do PBIR | Não publicado (404) | O validador usa 2.13.0 |
| Filtro cruzado do Deneb | Expressão com `@X` ou sem `{limit: 2500}` não filtra ou corta em 50 pontos | `datum.X` e limite 2500 |
| Timer do Vega | Se não rodar no Deneb/Serviço, visuais animados ficam no 1º quadro | Zerar as constantes de animação |
| Segmentador de valor único baixo | Abaixo de ~76 px vira só o funil | Manter `ALT_CONTROLES_SIM` = 76 |
| Filtro salvo de número | `7.0D` não é lido (mostrava 0,0) | O gerador grava `7D` / `0D` |
| Fonte dinâmica | URL montada com parâmetros impede atualização no Serviço | URL literal |
| Pasta de certificados | Arquivo fora do 3º nível não aparece nem avisa | Área › tipo › ano |
| `_backup/` fora do Git | Réplicas e scripts de aplicação não estão no GitHub | Entregar a pasta junto |

## 6. Design system EMPRESAX

- Regra do usuário (21/10): todo protótipo e visual segue `templates/design-system-empresax.md`, **limpo e sem redundância** (o mesmo número em cartão, gráfico e texto; rótulos repetidos; legendas desnecessárias).
- Essenciais: azul **`#0057A5`**; texto `#163247` e secundário `#566978` sobre fundo `#F3F7F9`; Arial; escala 14 px (metadados) / 16 (conteúdo) / 20 (títulos) / 40 (números), **mínimo 14 px**; contraste ≥ 4,5:1 para texto; cores de status só como semântica (vencida, atenção, em dia); raios 2/4/6/10; cabeçalho 114 × 77 + traço `#C5D8EA` + "Central de / Balanças" `#135B93`.
- Fonte da verdade corporativa: `design-system-empresax/` (tokens em `tokens/tokens.json`, v0.3). Pendente o aval da Comunicação antes da v1.0.
- Skills: `design-powerbi-empresax` (aplicar no Power BI e no Deneb), `design-auditoria`, `design-dashboards`, `design-percepcao`, `design-usabilidade`.

## 7. Claude Code: agentes, skills e regras do dono

O dono atual trabalha com o Claude Code nesta pasta. O `CLAUDE.md` e a memória do usuário são lidos a cada sessão. Agentes em `.claude/agents/`:

| Tarefa | Agente |
|---|---|
| Modelo, Power Query, TMDL, DAX, parâmetros | `especialista-dados` |
| Páginas, visuais, protótipos, Deneb, gerador, menu | `especialista-relatorio` |
| Crítica e auditoria de design | `especialista-design` |
| Conferência de números, QA, checklist | `especialista-qa` |
| Publicação, App, licença, tenant, atualização agendada | `especialista-governanca` |
| Pedido novo de escopo incerto | `especialista-discovery` |
| Git e GitHub | `especialista-github` |
| Desempenho | squad `performance-*` (líder → medição → modelo/carga/deneb/relatório) |
| Qualidade dos dados | squad `qualidade-*` (líder → drift → perfilador → regras → reconciliador) |
| Apresentação gerencial | squad `apresentacao-*` (líder → estrategista → narrativa → slides → orador → **revisor por último**) |
| Portfólio | squad `portfolio-*` (revisor confere confidencialidade) |

Regras de trabalho do dono (memória do usuário):
1. **Delegar a agentes** pelo tipo de tarefa; tarefa mista = dados primeiro, relatório depois.
2. **Orquestrar o squad inteiro**, revisor por último.
3. **Protótipo antes do visual** e **design system sempre**.
4. **Otimizar a carga** sempre que mexer em consultas.
5. **Kit de handoff atualizado** a cada etapa.
6. Responder em português.
7. Não inventar números: só os de réplica, com data de referência.

Sem o Claude Code, as mesmas regras valem; os arquivos dos agentes servem como checklists de cada papel.

## 8. Git

- Repositório privado no GitHub (`git remote -v` mostra o endereço), branch `main`.
- O `.gitignore` exclui planilhas (`*.xlsx`, `*.xlsm`), PDFs, zips, wheels, `_backup/`, `_arquivo/`, `dados.js` dos protótipos (dados reais), `cache.abf`, `localSettings.json` e `unappliedChanges.json`. O `pbip-dual/` e o `testepbip/` **são versionados**.
- Commit só quando o dono pedir; branch antes de mudanças grandes; mensagens em português. Use o `git diff` do Report para ver o que o Desktop mudou ao salvar.
- Dados internos da EMPRESAX: não publicar fora da empresa sem revisão.

## 9. Ao terminar uma etapa

1. Linha da etapa no `CLAUDE.md` (o que foi feito, backup, números, o que falta validar).
2. Arquivo da página em `handoff/` (seções "Quando mudar algo, atualize aqui").
3. `templates/data-model-tmpl.md` e `templates/measures-catalog-tmpl.md` se mexeu no modelo.
4. [04 — Pendências](04-pendencias-e-contatos.md).
