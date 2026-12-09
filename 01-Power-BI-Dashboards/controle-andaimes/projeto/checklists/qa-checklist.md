# Checklist — QA & Validação (Gate da Fase 5)

## Obrigatórios (🔴)

- [ ] 🔴 Números das medidas-chave validados contra uma fonte independente.
- [ ] 🔴 Performance testada com volume de dados de produção (não só amostra de desenvolvimento).
- [ ] 🔴 RLS testada com "View as role" para cada papel definido — sem vazamento de dados entre papéis.
- [ ] 🔴 Consistência confirmada: mesma métrica mostra o mesmo valor em todas as páginas (mesmo contexto de filtro).
- [ ] 🔴 Atualização de dados (refresh) testada e roda sem erro.

## Recomendados (🟡)

- [ ] 🟡 Pelo menos um usuário real do público-alvo testou o relatório.
- [ ] 🟡 Acessibilidade básica verificada (contraste, alt text, ordem de tabulação).

## Verdict

- **PASS**: todos os 🔴 marcados, sem ressalvas → seguir para Fase 6 (Governança & Publicação).
- **CONCERNS**: 🔴 marcados mas com achados 🟡 documentados e aceitos explicitamente pelo usuário → pode seguir com ressalva registrada.
- **FAIL**: algum 🔴 não marcado → voltar para Fase 4 (design/medida pontual), Fase 3 (lógica DAX) ou Fase 2 (achado estrutural de modelo/RLS).
