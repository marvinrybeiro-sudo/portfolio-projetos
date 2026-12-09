# Ordem de trabalho típica — do pedido à operação

Sequência recomendada *(sugestão)*. Comandos para PowerShell ou Git Bash, na raiz do projeto.

## Caso A — já existe um fluxo

```powershell
python -I iniciar-projeto.py --nome "Meu Fluxo" --destino C:\Projetos --importar C:\caminho\pacote.zip --git
```

1. Abra a pasta do projeto no Claude Code. Peça: *"use o qualidade-lider para diagnosticar o fluxo importado"*.
2. Leia o relatório com o dono do processo: o que é defeito, o que é risco, o que é por decisão.
3. Preencha o brief com o que o fluxo **deveria** fazer (Fase 1).
4. Priorize: o que corrigir agora, depois, nunca. Registre em `pendencias.md`.
5. Siga para as Fases 3 a 7 só com as mudanças aprovadas.

## Caso B — automação nova

```powershell
python -I iniciar-projeto.py --nome "Minha Automação" --destino C:\Projetos --git
```

## 1. Discovery (`especialista-discovery`)

*"Use o especialista-discovery para preencher o brief."* **Gate:** `checklists/1-discovery.md`.

## 2. Arquitetura (`especialista-arquiteto`)

*"Use o especialista-arquiteto para o solution-design."* Envie as perguntas à TI: nível de acesso, licença, DLP, importação de pacotes. **Gate:** `checklists/2-arquitetura.md`.

## 3. Dados e regras (`especialista-dados`)

```powershell
python -I ferramentas/xlsx_lite.py dados-locais/planilha.xlsx
python -I ferramentas/contrato.py verificar qualidade/contrato-dados.json dados-locais/planilha.xlsx
python -I qualidade/regras/test_regras.py
```

**Gate:** `checklists/3-dados.md`.

## 4. Prévia e especificação

*"Use o especialista-mensagens para a prévia do e-mail"* → aprove → *"use o especialista-fluxo para a spec"*. **Gate:** `checklists/4-especificacao.md`.

## 5. Construção (`especialista-fluxo`)

1. Conexão nova? Crie a ação no designer e exporte.
2. Backup e edição em `fluxos/<nome>/definition.json`.
3. Revisão e pacote:
   ```powershell
   python -I ferramentas/flowlint.py fluxos/<nome>/definition.json --config qualidade/flowlint.json
   python -I ferramentas/pacote.py empacotar fluxos/<nome>/pacote saida/<nome>-v2.zip --definicao fluxos/<nome>/definition.json
   ```
4. **Você** importa: My flows > Import > Import Package (Legacy) > Create as New, em teste. Confira conexões e troque destinatários por destinatários de teste.

**Gate:** `checklists/5-construcao.md`.

## 6. Testes (`especialista-qa` + `qualidade-*`)

Execute `templates/plano-testes-tmpl.md`. **Gate:** `checklists/6-testes.md`.

## 7. Publicação (`especialista-governanca`)

Plano, runbook, coproprietário, pacote de volta. Cada passo em produção é confirmado por você. **Gate:** `checklists/7-publicacao.md`.

## 8. Operação

Falhou? *"Use o especialista-diagnostico"*. Planilha mudou? *"Use o qualidade-contrato"*. Aprendeu algo? Linha em `metodologia/licoes-tecnicas.md`.
