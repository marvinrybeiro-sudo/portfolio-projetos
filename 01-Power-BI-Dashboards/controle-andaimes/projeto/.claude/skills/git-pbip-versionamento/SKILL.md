---
name: git-pbip-versionamento
description: Versionar um projeto Power BI (PBIP/TMDL/PBIR) e seus scripts no git/GitHub — .gitignore (dados, cache, backups, localSettings), repositório sempre privado, commits pequenos com mensagem em português, o que o Desktop altera sozinho, diffs de TMDL legíveis, branch para mudança grande, nunca commitar segredo e tags de release. Usar ao criar o repositório, commitar, enviar ou revisar o histórico.
---

# Git para projetos PBIP

## 1. .gitignore mínimo
```
*.xlsx
*.xlsm
*.csv
dados-locais/
_backup/
**/.pbi/localSettings.json
**/.pbi/cache.abf
**/.pbi/unappliedChanges.json
__pycache__/
*.zip
.env
.claude/settings.local.json
```
Planilhas reais e relatórios de qualidade com dados **nunca** entram. Repositório **sempre privado**.

## 2. Ritual de commit
1. `git status` e `git diff --stat` — conferir que só mudou o esperado.
2. Separar: "estado salvo pelo Desktop" (normalizações de `visual.json`, `vega.version`) ≠ mudança sua.
3. Mensagem curta em português, no imperativo/descritiva: "Corrige filtro de Diretoria nas medidas da Programação".
4. Corpo: o quê e por quê + backup usado + "Pendente: validar no Desktop" se for o caso.
5. Commit/push **só quando o usuário pedir**; se estiver na `main` e a mudança for grande, criar branch.

## 3. Ler diffs do Power BI
- TMDL é texto: diff de medida é legível — revisar como código.
- PBIR: `visual.json` muda posição/estilo; o gerador regravando a página inteira gera diffs grandes mas determinísticos (ids fixos).
- Arquivo `.pbip` e `definition.pbism` quase nunca mudam — se mudarem, entender por quê.

## 4. Segurança
Nada de token, senha, URL com chave, e-mail pessoal em commit. Se entrou: remover, trocar o segredo e avisar; reescrever histórico só com aval.

## 5. Release
Ao publicar no Serviço: `git tag vAAAA.MM.DD` + nota curta (páginas, mudanças de modelo, referência de validação).
