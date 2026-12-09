# Framework de BI v2 — Power BI + planilha/SharePoint + Deneb

> **v2 (29/11/2026)** — atualização do kit de 29/10 com o que o projeto Central de Balanças aprendeu até 29/11:
> - **Squad de performance** (`performance-lider`, `-medicao`, `-carga`, `-modelo`, `-relatorio`, `-deneb`; roteiro em `metodologia/squad-performance.md`).
> - **Squad de apresentações executivas** (`apresentacao-lider`, `-estrategista`, `-narrativa`, `-slides`, `-orador`, `-revisor`).
> - **Design system EMPRESAX completo** em `marca-empresax/design-system-empresax/` (site, tokens DTCG + gerador, shadcn, kit Office/Power BI/Figma, decisões v0.3) e skill `design-powerbi-empresax` atualizada.
> - **Gerador de referência atualizado** (`referencia-gerador/`): `gerar_pagina.py`, construtores das specs, `gerar_fundos.py` (menu lateral), `validar_pbir.py` e as 21 specs Deneb do projeto como exemplo.
> - **20 skills novas para os agentes** (total 25; todo agente tem ≥ 5 no `skills:`). Dados/relatório: `pbip-tmdl`, `dax-padroes`, `power-query-sharepoint`, `deneb-vega-powerbi`, `prototipo-html-pbi`, `modelo-estrela-otimizacao`, `discovery-requisitos`. Qualidade/performance: `validacao-numeros`, `testes-regras-negocio`, `qualidade-dados-fontes`, `performance-medicao-pbi`. Publicação: `publicacao-servico-pbi`, `git-pbip-versionamento`. Comunicação: `apresentacao-executiva`, `storytelling-dados`, `slides-executivos`, `confidencialidade-dados`, `linkedin-conteudo`, `newsletter-conteudo`, `documentacao-case`.
> - **ADR-001/002** como exemplo, lições novas em `metodologia/licoes-tecnicas.md` e memória semente "orquestrar squads".
>
> Os agentes `apresentacao-*` e `performance-*` vieram do projeto de origem e ainda citam a Central de Balanças como exemplo: ajuste ao domínio novo na primeira tarefa.

<!-- texto original do kit abaixo -->


Pasta para **copiar e iniciar** um projeto novo de controle (acompanhamento de prazos, ativos, atividades…) com a metodologia do projeto Central de Balanças (EMPRESAX): etapas com gate, protótipo antes do visual, agentes especialistas por tipo de tarefa, squads de qualidade e de portfólio, design system, armadilhas já pagas e scripts que funcionam sem instalar nada além do Python.

## Iniciar em 5 passos

> **Antes de tudo:** instale o que o fluxo exige. Veja `metodologia/checklist-instalacao.md` e confira com `python -I verificar-ambiente.py`.

1. **Copie a pasta `kit-projeto-controle`** (ou descompacte `kit-projeto-controle.zip`) para qualquer lugar. Ela é só a fonte; o projeto novo é criado em outra pasta.
2. **Rode** (Python 3.8+; PowerShell ou Git Bash) dentro da pasta do kit:
   ```powershell
   python -I iniciar-projeto.py --nome "Meu Projeto" --destino C:\Projetos --marca empresax --git
   ```
   Sem argumentos o script pergunta. `--marca nenhuma` cria um design system em branco. Mantenha o caminho **curto** (limite de 260 caracteres do Power BI Desktop).
3. **Abra a pasta criada** no VS Code / Claude Code. O script já preencheu o `CLAUDE.md`, copiou agentes, skills, templates, checklists e instalou as **memórias semente** (regras do usuário) na pasta de memória do Claude Code. Confira com `/memory`.
4. **Preencha** a seção "Contexto do projeto" do `CLAUDE.md` e peça: *"use o especialista-discovery para preencher o dashboard-brief"*. Coloque as planilhas de análise em `dados-locais/` (fora do Git) e ajuste `qualidade/config.json`.
5. **Siga** `metodologia/ordem-de-trabalho-tipica.md` (do pedido ao Publicar). A cada etapa: protótipo aprovado → modelo/spec → gerador → Desktop → gate → atualizar **uma linha** do `CLAUDE.md`.

## Mapa do kit

```
kit-projeto-controle/
├─ LEIA-ME.md                  este arquivo (vira metodologia/LEIA-ME-kit.md no projeto)
├─ verificar-ambiente.py       confere o que está instalado no PC (só leitura)
├─ iniciar-projeto.py          cria o projeto, substitui placeholders, instala memórias, git init opcional
├─ CLAUDE.md.tmpl              esqueleto vivo do CLAUDE.md (regras do usuário + etapas com gate)
├─ pendencias.md               pendências com dono e data
├─ 00-constitution.md          8 artigos inegociáveis do framework
├─ 01-guia-mestre.md           as 6 fases + camada de etapas do projeto de controle
├─ workflows/ agents/ checklists/ templates/     framework genérico (brief, modelo, medidas, spec, governança,
│                                                plano de publicação, design system, roteiro de QA no Desktop)
├─ decisoes/ADR-000-modelo.md  modelo de registro de decisão
├─ metodologia/                checklist-instalacao.md · playbook.md · licoes-tecnicas.md · ordem-de-trabalho-tipica.md
├─ .claude/agents/             7 especialistas + squad qualidade-* (5) + squad portfolio-* (6)
├─ .claude/skills/             design-percepcao · design-dashboards · design-usabilidade · design-auditoria (+paleta.py) · design-powerbi
├─ qualidade/                  config.json · scripts (xlsx_lite, drift, perfil, reconcilia) · regras/test_regras.py · referencia-validacao.md
├─ prototipos/_modelo/         protótipo HTML+CSS+JS 1600×900 para copiar
├─ referencia-gerador/         gerador de páginas PBIP/Deneb ANOTADO + 2 specs de exemplo (não roda sem adaptar)
├─ portfolio/README.md         squad de portfólio (case, LinkedIn, newsletter)
├─ memoria-semente/            5 memórias de feedback do usuário (instaladas pelo script)
├─ marca-empresax/               (opcional) design system, tema Power BI, logo e skill da marca EMPRESAX
└─ .gitignore                  dados reais, backups e caches fora do Git
```

## O que o script faz (e não faz)

- **Faz:** copia o kit; troca os placeholders (marcadores entre chaves duplas: nome do projeto, cliente, data de início, pasta do projeto, nome em 2 linhas…); sobrepõe a marca EMPRESAX se pedida; cria `_backup/`, `deneb/`, `historico/`, `dados-locais/`, `qualidade/{scripts,regras,snapshots,relatorios}`, `portfolio/…`; confere se sobrou algum marcador sem substituir ou referência quebrada; `git init -b main` com `--git`; instala as memórias.
- **Não faz:** commit, push, criação do PBIP, conexão com SharePoint nem qualquer chamada de rede.

## Decisões de organização deste kit *(sugestão)*

- O framework genérico fica na raiz (como no projeto de origem) para os agentes e checklists continuarem se referenciando por caminho relativo.
- O gerador (`referencia-gerador/`) é **referência anotada**, não biblioteca: o domínio (calibração) e o PBIP são específicos demais para uma abstração honesta. O agente do projeto novo copia e adapta.
- A marca EMPRESAX é opcional e sobreposta por cima (`templates/design-system.md`, tema, logo, skill). Na v2 o design system completo vai em `marca-empresax/design-system-empresax/` (o PDF do manual de marca não, por ser documento interno).
- O `CLAUDE.md` do projeto de origem passou de 49 KB; aqui a regra é < 15 KB, com pendências, histórico, referência e decisões em arquivos próprios.

## Dados e confidencialidade

O kit não tem dados reais, planilhas nem endereços do tenant. Os exemplos (campos de specs, cores de status, regras R01–R06) são do domínio de origem e estão rotulados como exemplo. Os repositórios dos projetos criados devem ser **sempre privados**; `*.xlsx`, `dados-locais/`, `_backup/` e relatórios de qualidade ficam fora do Git.
