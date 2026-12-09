# Gate da Fase 6 — Testes

Cada linha precisa de evidência: ID da execução, saída ou print. Sem evidência = não testado.

## Obrigatórios (🔴)

- [ ] 🔴 Executado em teste, só com destinatários de teste.
- [ ] 🔴 Caminho feliz: saída confere com um cálculo independente da fonte.
- [ ] 🔴 Consulta vazia: o responsável é avisado; não termina em silêncio.
- [ ] 🔴 Valor vazio e valor inválido nas colunas convertidas: comportamento conforme a spec.
- [ ] 🔴 Coluna renomeada ou faltando: detectada.
- [ ] 🔴 Grupo sem responsável e com dois responsáveis: comportamento conforme a spec.
- [ ] 🔴 Falha forçada: Catch avisa e a execução termina como Failed.
- [ ] 🔴 Reexecução: não duplica, ou o comportamento está no runbook.
- [ ] 🔴 Volume real, ou maior: sem corte de paginação nem throttling.
- [ ] 🔴 Horário real de disparo conferido (fuso).

## Recomendados (🟡)

- [ ] 🟡 Destinatário real leu a mensagem de teste e entendeu o que fazer.
- [ ] 🟡 Conferido em Outlook desktop, web e celular.

**PASS:** todos os 🔴. **CONCERNS:** 🔴 passam, com 🟡 aceito pelo usuário. **FAIL:** algum 🔴 não passa → volte à fase da causa.
