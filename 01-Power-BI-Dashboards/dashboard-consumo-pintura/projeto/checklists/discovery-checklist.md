# Checklist — Discovery (Gate da Fase 1)

Marque cada item. Se algum item obrigatório (🔴) não estiver marcado, a fase NÃO está concluída — não avance para a Modelagem de Dados.

## Obrigatórios (🔴)

- [ ] 🔴 Pergunta(s) de negócio e decisão que o dashboard apoia estão descritas.
- [ ] 🔴 Público-alvo identificado (cargo, quantidade, nível de detalhe necessário por perfil).
- [ ] 🔴 3-5 KPIs principais listados, cada um com definição oficial confirmada com o dono da métrica.
- [ ] 🔴 Fontes de dados identificadas e acesso confirmado (ou solicitação em andamento).
- [ ] 🔴 Necessidade de RLS avaliada (mesmo que a resposta seja "não é necessário").
- [ ] 🔴 `dashboard-brief-tmpl.md` preenchido e revisado com o usuário/dono do processo.

## Recomendados (🟡)

- [ ] 🟡 Cadência de uso e de atualização de dados definida.
- [ ] 🟡 Ordem de grandeza do volume de dados estimada (afeta decisão Import/DirectQuery na Fase 2).
- [ ] 🟡 Restrições de prazo/licenciamento identificadas.
- [ ] 🟡 Importância de cada coluna da base perguntada ao usuário (crítica / normal / ignorar) e registrada em `qualidade/config.json` antes da auditoria de dados.

## Verdict

- **PASS**: todos os 🔴 marcados → seguir para Fase 2 (Modelagem de Dados).
- **FAIL**: algum 🔴 não marcado → continuar na Fase 1, listar explicitamente o que falta.
