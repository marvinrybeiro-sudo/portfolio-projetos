# Checklist — Medidas & DAX (Gate da Fase 3)

## Obrigatórios (🔴)

- [ ] 🔴 Todos os KPIs do `dashboard-brief` têm medida DAX correspondente, documentada.
- [ ] 🔴 Cada medida foi validada com o dono da métrica (bate com a definição de negócio esperada).
- [ ] 🔴 Nenhuma medida duplica a lógica de outra já existente com nome diferente (Artigo IV da Constitution).
- [ ] 🔴 `measures-catalog-tmpl.md` preenchido e resultados conferidos contra uma fonte independente (`qualidade/referencia-validacao.md`).

## Recomendados (🟡)

- [ ] 🟡 Medidas organizadas em pastas de exibição por tema.
- [ ] 🟡 Fórmulas complexas usam variáveis (`VAR`/`RETURN`) para legibilidade.
- [ ] 🟡 Iterações foram revisadas frente ao tamanho real das fatos.
- [ ] 🟡 Colunas calculadas existentes revisadas — poderiam virar medida?
- [ ] 🟡 Medidas constantes usadas em listas estão guardadas (não multiplicam linhas).

## Verdict

- **PASS**: todos os 🔴 marcados → seguir para Fase 4 (Design do Relatório).
- **FAIL**: algum 🔴 não marcado → continuar na Fase 3.

**Verdict atual:** {pendente}. Registre aqui data e fonte da última validação; se a fonte ou a regra mudar (ex.: nova base entra no modelo), reabra este gate.
