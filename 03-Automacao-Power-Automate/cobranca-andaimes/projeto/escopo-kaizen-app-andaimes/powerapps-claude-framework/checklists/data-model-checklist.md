# Checklist — Modelagem de Dados (Gate da Fase 3)

## Obrigatórios (🔴)

- [ ] 🔴 Todas as tabelas/entidades principais listadas com colunas e tipos.
- [ ] 🔴 Relacionamentos entre tabelas definidos (1:N, N:N) e justificados.
- [ ] 🔴 Plataforma de dados escolhida (Dataverse/SharePoint/SQL) COM justificativa registrada (Artigo III da Constitution).
- [ ] 🔴 Matriz de segurança preenchida: quem pode ver/criar/editar/excluir cada tabela.
- [ ] 🔴 Campos obrigatórios vs opcionais definidos em cada tabela.
- [ ] 🔴 `data-model-tmpl.md` preenchido.

## Recomendados (🟡)

- [ ] 🟡 Plano de migração/importação de dados existentes (se houver dados legados).
- [ ] 🟡 Necessidade de auditoria (audit log) avaliada para tabelas críticas.
- [ ] 🟡 Regras de negócio candidatas a Business Rules/Power Automate (em vez de lógica só na tela) identificadas.
- [ ] 🟡 Column-level security avaliada para campos sensíveis.

## Verdict

- **PASS**: todos os 🔴 marcados → seguir para Fase 4 (Construção do App), assumindo que a Fase 2 também está pronta.
- **FAIL**: algum 🔴 não marcado → continuar na Fase 3.
