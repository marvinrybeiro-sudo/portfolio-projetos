# Checklist — QA (Gate da Fase 5)

## Obrigatórios (🔴)

- [ ] 🔴 Todos os fluxos críticos do `app-brief` testados do início ao fim, incluindo casos de erro.
- [ ] 🔴 Teste de performance/delegação feito com volume de dados realista (não só dados de desenvolvimento).
- [ ] 🔴 Teste de segurança: usuário com o security role mais restrito só consegue fazer o que deveria.
- [ ] 🔴 Pelo menos um usuário real do público-alvo testou o app (não só quem construiu).
- [ ] 🔴 Nenhum bug funcional crítico em aberto sem plano de correção.

## Recomendados (🟡)

- [ ] 🟡 Acessibilidade básica verificada (contraste, navegação por teclado/leitor de tela).
- [ ] 🟡 Testado nos formatos de tela reais esperados (mobile/tablet/desktop), não só redimensionando o browser.
- [ ] 🟡 Regressão verificada em fluxos que já funcionavam antes de mudanças recentes.

## Verdict

- **PASS**: todos os 🔴 marcados, sem ressalvas → seguir para Fase 6 (Lançamento).
- **CONCERNS**: 🔴 marcados mas com achados 🟡 documentados e aceitos explicitamente pelo usuário → pode seguir para Fase 6 com ressalva registrada.
- **FAIL**: algum 🔴 não marcado → voltar para Fase 4 (bug de construção) ou Fase 3 (achado estrutural de dados).
