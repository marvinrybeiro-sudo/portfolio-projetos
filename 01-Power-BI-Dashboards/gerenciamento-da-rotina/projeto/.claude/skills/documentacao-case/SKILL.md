---
name: documentacao-case
description: Documentação técnica e didática de um projeto de BI — README (o quê, por quê, como rodar), arquitetura em diagrama, modelo de dados, catálogo de medidas, ADRs (contexto, decisão, consequências), passo a passo reproduzível, glossário, lições e CLAUDE.md enxuto (< 15 KB, histórico em arquivos próprios). Usar ao documentar o projeto, escrever case de portfólio/tutorial ou organizar a pasta.
---

# Documentação do projeto

## 1. Conjunto mínimo
| Arquivo | Conteúdo |
|---|---|
| `README.md` | problema, público, o que o relatório responde, prints (anonimizados se público), como abrir/atualizar, estrutura de pastas |
| `docs/arquitetura.md` | fontes → Power Query → modelo → relatório → Serviço, num diagrama |
| `templates/data-model-tmpl.md` | tabelas, grão, chaves, relacionamentos, regras de carga |
| `templates/measures-catalog-tmpl.md` | medida, fórmula em português, pasta, onde é usada |
| `decisoes/ADR-NNN-*.md` | uma decisão por arquivo |
| `metodologia/licoes-tecnicas.md` | armadilhas pagas |
| `glossario.md` | termos do domínio e técnicos |

## 2. ADR
```
# ADR-003 — <decisão em uma frase>
Data · Status (proposta/aceita/substituída por ADR-x)
Contexto: o problema e as restrições
Opções: A, B, C com prós e contras
Decisão: qual e por quê (quem decidiu)
Consequências: o que fica mais fácil/difícil, o que monitorar
```

## 3. Passo a passo reproduzível
Numerado, um comando/ação por passo, com o resultado esperado ("deve aparecer 60 linhas"). Testar seguindo do zero.

## 4. CLAUDE.md enxuto
Só o que o agente precisa em toda sessão: regras do usuário, status das etapas (uma linha cada), onde está a referência vigente. Histórico, referências antigas e detalhes vão para `historico/`, `qualidade/referencia-validacao.md` e ADRs.

## 5. Didático (case/tutorial)
Para cada etapa: o problema, o que tentamos, o que funcionou, trecho mínimo, erro comum. Diagramas simples > texto longo. Dados sintéticos.
