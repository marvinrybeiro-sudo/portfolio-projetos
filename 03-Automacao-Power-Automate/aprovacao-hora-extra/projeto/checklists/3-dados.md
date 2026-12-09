# Gate da Fase 3 — Dados e regras

## Obrigatórios (🔴)

- [ ] 🔴 `qualidade/contrato-dados.json` com colunas, tipos, chave e dono de cada fonte.
- [ ] 🔴 `contrato.py verificar` rodado em cópia recente; sem BLOQUEIA ou com decisão registrada.
- [ ] 🔴 Cobertura conferida: todo grupo tem responsável, e só um (`cobertura` no contrato).
- [ ] 🔴 Regras em `qualidade/regras/regras.md`, cada uma com origem.
- [ ] 🔴 `python -I qualidade/regras/test_regras.py` passa, incluindo bordas.
- [ ] 🔴 Regras citadas nas mensagens existem no fluxo ou na fonte, e está dito onde.

## Recomendados (🟡)

- [ ] 🟡 Formato das datas conferido em saída real do conector.
- [ ] 🟡 Dono avisado de que renomear coluna quebra o contrato.

**PASS:** todos os 🔴 → Fase 4.
