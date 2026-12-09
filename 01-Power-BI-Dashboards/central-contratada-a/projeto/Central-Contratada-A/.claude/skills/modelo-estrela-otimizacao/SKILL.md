---
name: modelo-estrela-otimizacao
description: Desenho e enxugamento do modelo semântico para VertiPaq — esquema estrela, granularidade da fato, chaves inteiras/curtas, cardinalidade, colunas e tabelas removíveis, data/hora automática desligada, tabela DAX × M, colunas calculadas × medidas, relacionamentos (direção, ativos/inativos, M:N via ponte) e tabelas desconectadas. Usar ao criar tabela ou relacionamento, quando o modelo cresce ou uma consulta é lenta por varredura.
---

# Modelo estrela e VertiPaq

## 1. Desenho
- Fato = um evento/linha por grão claro (calibração, ocorrência, WO). Escreva o grão na descrição da tabela.
- Dimensões descrevem (ativo, área, calendário). Atributo de dimensão **não** vai repetido na fato.
- Hierarquia (Diretoria › Área › Ativo › Sub-ativo) numa tabela própria (`Hierarquia_*`) quando a árvore é visual principal.
- M:N → tabela-ponte; bidirecional só para busca/segmentador ponte, com motivo escrito.
- Parâmetros e seletores = tabelas **desconectadas** (não poluem o filtro).

## 2. Tamanho
- Remover colunas não usadas por medida, visual, relação ou RLS (VertiPaq Analyzer lista).
- Cardinalidade: dividir data/hora em data + hora; arredondar decimais; texto longo (observações) fora ou numa tabela de detalhe.
- Chave: inteira ou texto curto normalizado; nunca GUID se não precisar.
- Desligar data/hora automática (some `LocalDateTable_*`).
- Calendário dinâmico (min–max das datas reais), marcado como tabela de datas.

## 3. Onde calcular
| Precisa | Faça em |
|---|---|
| Limpeza, junção com fonte, chaves | M (Power Query) |
| Atributo por linha usado em eixo/filtro/relação | coluna M (preferível) ou DAX |
| Agregação sensível a filtro | medida |
| Grade gerada (ocorrências futuras) | M se depende só da fonte; DAX se depende de outras tabelas do modelo |
Coluna DAX que depende de tabela ligada por relação nova → risco de dependência circular.

## 4. Relacionamentos
1:N da dimensão para a fato, filtro único; inativos ativados com `USERELATIONSHIP` na medida; nunca dois caminhos ativos entre as mesmas tabelas (ambiguidade).

## 5. Checklist
- [ ] Grão escrito  - [ ] Sem colunas órfãs  - [ ] Sem data/hora automática  - [ ] Bidirecional justificado
- [ ] Tamanho medido antes/depois (skill `performance-medicao-pbi`)
