# Checklist — Medidas & DAX (Gate da Fase 3)

## Obrigatórios (🔴)

- [x] 🔴 Todos os KPIs do `dashboard-brief` têm medida DAX correspondente, documentada.
- [x] 🔴 Cada medida foi validada com o dono da métrica (bate com a definição de negócio esperada).
- [x] 🔴 Nenhuma medida duplica a lógica de outra já existente com nome diferente (Artigo IV da Constitution).
- [x] 🔴 `measures-catalog-tmpl.md` preenchido e resultados conferidos manualmente no PBIX em 15/10/2026 (validação histórica; revalidar no PBIP após atualizar as fontes SharePoint).

## Recomendados (🟡)

- [x] 🟡 Medidas organizadas em pastas de exibição por tema.
- [x] 🟡 Fórmulas complexas usam variáveis (`VAR`/`RETURN`) para legibilidade.
- [x] 🟡 Iterações foram revisadas; os filtros das medidas operam em fatos pequenas (62 balanças e 404 pesos na referência).
- [ ] 🟡 Colunas calculadas existentes revisadas — poderiam virar medida?

## Verdict

- **PASS**: todos os 🔴 marcados → seguir para Fase 4 (Design do Relatório).
- **FAIL**: algum 🔴 não marcado → continuar na Fase 3.

**Verdict atual:** PASS histórico no PBIX — resultados conferidos manualmente em 15/10/2026. Revalidar no PBIP após atualizar as fontes SharePoint. A integração futura da base de OS pode alterar a fonte/regra da próxima calibração e deve reabrir esta validação.
