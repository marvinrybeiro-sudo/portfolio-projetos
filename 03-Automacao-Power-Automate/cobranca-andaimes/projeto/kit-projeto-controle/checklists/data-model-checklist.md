# Checklist — Modelagem de Dados (Gate da Fase 2)

## Obrigatórios (🔴)

- [ ] 🔴 Tabelas fato e dimensão identificadas, seguindo esquema estrela (Artigo II da Constitution).
- [ ] 🔴 Relacionamentos definidos, com cardinalidade e direção de filtro justificadas (bidirecional só quando necessário).
- [ ] 🔴 Decisão Import/DirectQuery/Composite registrada com justificativa.
- [ ] 🔴 Tabela calendário existe e está marcada como Date Table.
- [ ] 🔴 Necessidade de RLS resolvida: estratégia (estática/dinâmica) definida, se aplicável.
- [ ] 🔴 `data-model-tmpl.md` preenchido.

## Recomendados (🟡)

- [ ] 🟡 Transformações de Power Query aproveitam query folding onde a fonte suporta.
- [ ] 🟡 Hierarquias naturais das dimensões modeladas explicitamente (calendário: Ano > Trimestre > Mês > Dia).
- [ ] 🟡 Estratégia de atualização (completa vs incremental) avaliada frente ao volume de dados.

## Verdict

- **PASS**: todos os 🔴 marcados → seguir para Fase 3 (Medidas & DAX).
- **FAIL**: algum 🔴 não marcado → continuar na Fase 2.
