# Checklist — Construção do App (Gate da Fase 4)

## Obrigatórios (🔴)

- [ ] 🔴 Toda tela/formulário/view tem um `screen-spec-tmpl.md` preenchido.
- [ ] 🔴 Cada tela usa apenas componentes do Design System aprovado (nenhum componente novo não documentado).
- [ ] 🔴 Cada tela usa apenas tabelas/colunas do Data Model aprovado (nenhum campo novo não documentado).
- [ ] 🔴 Nenhum aviso de delegação não resolvido em fórmulas Power Fx sobre dados que podem crescer além de 500/2000 registros.
- [ ] 🔴 Navegação entre telas testada manualmente (todos os caminhos de origem/destino funcionam).

## Recomendados (🟡)

- [ ] 🟡 Nomeação de controles/variáveis consistente (prefixos claros: `btn`, `gal`, `var`, `col`).
- [ ] 🟡 Lógica repetida entre telas centralizada (Named Formula/componente), não copiada e colada.
- [ ] 🟡 Model-Driven: Business Rules preferidas a JavaScript customizado onde possível.

## Verdict

- **PASS**: todos os 🔴 marcados → seguir para Fase 5 (QA).
- **FAIL**: algum 🔴 não marcado → continuar na Fase 4.
