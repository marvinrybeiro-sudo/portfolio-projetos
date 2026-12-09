# Gate da Fase 2 — Arquitetura

## Obrigatórios (🔴)

- [ ] 🔴 Nível de acesso (0, 1 ou 2) e tipo de fluxo (em solução ou não) decididos, com motivo.
- [ ] 🔴 Conectores listados com tier (Standard/Premium) e licença confirmada.
- [ ] 🔴 Política de dados (DLP) do ambiente conferida para os conectores usados.
- [ ] 🔴 Conta dona das conexões decidida, com plano para saída da pessoa.
- [ ] 🔴 Limites conferidos contra o volume: 500 ações, itens de laço, paginação, chamadas por conector.
- [ ] 🔴 Desenho do tratamento de erro definido (Artigo II).
- [ ] 🔴 Estratégia de reexecução definida (Artigo III).
- [ ] 🔴 Item incerto provado em spike ou registrado como risco.

## Recomendados (🟡)

- [ ] 🟡 Ambiente de teste separado, ou pelo menos fluxo de teste e destinatários de teste.
- [ ] 🟡 Fluxos filhos avaliados, se o desenho for grande.
- [ ] 🟡 ADR para cada decisão com alternativa real.

**PASS:** todos os 🔴 → Fase 3.
