# Ordem de trabalho típica — do pedido ao Publicar

Sequência recomendada *(sugestão, extraída do projeto de origem)*. Cada passo diz **quem faz** (agente), **o que sai** e **o gate**. Comandos para Windows (PowerShell/Git Bash), na raiz do projeto.

## 0. Preparar o projeto (uma vez)

```powershell
python -I iniciar-projeto.py --nome "Meu Projeto" --destino C:\Projetos --marca empresax --git   # já feito se você está lendo isto dentro do projeto
git status                                  # repositório privado, *.xlsx fora
```
- Copie as planilhas de análise para uma subpasta (`dados-locais/` — ignorada pelo Git) com data/hora.
- Confira o comprimento do caminho: `(Get-Location).Path.Length` (alvo bem abaixo de 200).
- Abra o `CLAUDE.md` e preencha **Contexto do projeto**.

## 1. Discovery (`especialista-discovery`)

1. Peça: *"use o especialista-discovery para preencher o dashboard-brief"*. Saída: `templates/dashboard-brief-tmpl.md` preenchido com perguntas, KPIs (definição oficial + dono), fontes, RLS, volume, restrições.
2. Inspecione as planilhas (`python -I qualidade/scripts/xlsx_lite.py <arquivo.xlsx>` lista abas, cabeçalhos e nº de linhas).
3. **Gate:** `checklists/discovery-checklist.md`. O usuário aprova o brief.
4. Em paralelo: abra `decisoes/ADR-001-*` (Deneb × nativo) e envie a mensagem à TI (`templates/plano-publicacao-tmpl.md`, seção 2).

## 2. Modelo (`especialista-dados`)

1. Configure `qualidade/config.json` (abas, colunas obrigatórias, chave, datas) — é também a **trava de cabeçalhos**.
2. Rode a primeira rodada do squad: *"use o qualidade-lider para a primeira rodada"* (drift → perfil). Corrija a planilha com o usuário.
3. Crie o projeto PBIP (Desktop › Salvar como projeto) numa pasta **curta**; consultas M com `SharePoint.Contents`; fatos, dimensões, `Dim_Calendario` dinâmica, `Param_Data_Referencia`.
4. Backup `_backup/AAAA-MM-DD-modelo/` antes de gravar; Desktop fechado.
5. **Gate:** `checklists/data-model-checklist.md`; abrir no Desktop e **Atualizar** sem erro de dependência circular.

## 3. Medidas e contrato de dados (`especialista-dados`)

1. Medidas na tabela `_Medidas` com pastas de exibição; catálogo em `templates/measures-catalog-tmpl.md`.
2. `qualidade-reconciliador`: gera o **esperado** por data de referência → `qualidade/referencia-validacao.md`.
3. No Desktop: escolha a data de referência e compare; ajuste o modelo. **Gate:** `checklists/dax-checklist.md`.
4. Para cada visual previsto, liste os campos na spec (`description`).

## 4. Spike do visual mais difícil (`especialista-relatorio`)

1. Protótipo HTML (`prototipos/_modelo/` → `prototipos/<visual>/`), com dados reais.
2. Aprovado → spec Deneb em `deneb/` → teste com `vl-convert` → gerador → Desktop.
3. Decida pelo ADR se o Deneb dá conta; senão, plano B nativo.

## 5. Demais visuais (`especialista-relatorio`)

Para cada página/visual: **protótipo → aprovação do usuário → spec → gerador**. Desktop fechado e backup antes de rodar:

```powershell
tasklist | findstr /i PBIDesktop            # tem que voltar vazio
Copy-Item -Recurse deneb _backup\AAAA-MM-DD-assunto\deneb
python -I deneb\gerar_pagina.py
```
Abra no Desktop, valide, grave o indicador "Estado Inicial" com a página limpa e **regere** para ligar o botão "Limpar filtros".

## 6. Interações e QA (`especialista-qa` + `qualidade-*`)

1. `checklists/qa-desktop-tmpl.md` → `qualidade/relatorios/<data>-desktop.md`.
2. Rodada completa do squad (`qualidade-lider`); resultado: semáforo.
3. Preencha `checklists/qa-checklist.md` (PASS / CONCERNS / FAIL).

## 6b. Auditoria de design (`especialista-design`)

Skills `design-*`; contrastes com `python -I .claude/skills/design-auditoria/scripts/paleta.py contraste "#566978" "#FFFFFF"`; implementar só o aprovado nas specs/tema; regerar com o Desktop fechado.

## 7. Publicar (`especialista-governanca`)

1. Preencha `templates/plano-publicacao-tmpl.md` com as respostas da TI; resolva o fuso UTC (D8).
2. Página inicial ativa; sem segmentador de teste; indicador gravado; Salvar.
3. Publicar no workspace `[Dev]` → credencial OAuth2 → Atualizar agora → testes 3.9 → produção → agendamento → App → piloto → comunicação.
4. **Gate:** `checklists/governance-checklist.md`; preencha `templates/governance-plan-tmpl.md`.

## 8. Depois (opcional)

- Portfólio: *"use o portfolio-lider"* — só com dados anonimizados e `portfolio-revisor`.
- Versionar: *"use o especialista-github"* — repositório privado, commit por assunto.
- Ao final: copiar de volta para a pasta oficial só o PBIP e os documentos alterados.
