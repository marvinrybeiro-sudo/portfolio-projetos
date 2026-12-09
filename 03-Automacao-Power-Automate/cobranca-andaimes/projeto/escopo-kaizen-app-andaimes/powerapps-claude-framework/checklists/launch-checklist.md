# Checklist — Lançamento (Gate da Fase 6)

## Obrigatórios (🔴)

- [ ] 🔴 Pelo menos dois ambientes existem (Dev + Produção; idealmente + Test/UAT).
- [ ] 🔴 App está empacotado como solution gerenciada, incluindo connection references e environment variables.
- [ ] 🔴 Acesso de administrador em produção segue princípio de menor privilégio.
- [ ] 🔴 DLP policies do tenant validadas contra os conectores usados pelo app.
- [ ] 🔴 Plano de rollback definido antes do deploy.
- [ ] 🔴 `alm-plan-tmpl.md` preenchido.

## Recomendados (🟡)

- [ ] 🟡 Plano de comunicação/treinamento para usuários no dia do lançamento.
- [ ] 🟡 Responsável definido para monitorar erros/uso nos primeiros dias após o lançamento.
- [ ] 🟡 Changelog da versão da solution documentado.

## Verdict

- **PASS**: todos os 🔴 marcados → deploy autorizado para Produção.
- **FAIL**: algum 🔴 não marcado → não lançar até resolver.
