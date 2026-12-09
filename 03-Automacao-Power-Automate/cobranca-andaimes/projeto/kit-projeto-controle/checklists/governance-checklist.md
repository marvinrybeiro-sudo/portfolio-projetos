# Checklist — Governança & Publicação (Gate da Fase 6)

## Obrigatórios (🔴)

- [ ] 🔴 Workspace(s) organizados por estágio (Dev/Test/Produção) ou Deployment Pipeline configurada.
- [ ] 🔴 Distribuição para usuários finais via App do Power BI Service (não `.pbix` compartilhado nem link direto ao workspace).
- [ ] 🔴 Gateway configurado e testado, se há fonte de dados on-premises.
- [ ] 🔴 Agendamento de atualização definido e validado.
- [ ] 🔴 Mapeamento de RLS para usuários/grupos de segurança configurado no Power BI Service.
- [ ] 🔴 Responsável/dono do relatório definido.
- [ ] 🔴 `governance-plan-tmpl.md` preenchido.

## Recomendados (🟡)

- [ ] 🟡 Dataset certificado/promovido, se for reutilizado por outros relatórios.
- [ ] 🟡 Plano de comunicação para os usuários finais definido.

## Verdict

- **PASS**: todos os 🔴 marcados → publicação/distribuição autorizada.
- **FAIL**: algum 🔴 não marcado → não distribuir amplamente até resolver.
