# Gate da Fase 3 — Dados e regras

## Obrigatórios (🔴)

- [x] 🔴 `qualidade/contrato-dados.json` com colunas, tipos, chave e dono de cada fonte. — 09/11/2026: v2 sobre a REPORT_EMAIL; colunas novas marcadas "a criar"; chave nula com motivo; dono da RED a confirmar.
- [ ] 🔴 `contrato.py verificar` rodado em cópia recente; sem BLOQUEIA ou com decisão registrada. — 09/11/2026 (cópia de 09/11): saída 2; EMAIL DO ENVIO ausente (esperado: a criar) e PRECIPITAÇÃO sem cadastro (real).
- [ ] 🔴 Cobertura conferida: todo grupo tem responsável, e só um (`cobertura` no contrato). — conferida e falha: PRECIPITAÇÃO (158 de 618 linhas) e 2 divergências de diretoria.
- [x] 🔴 Regras em `qualidade/regras/regras.md`, cada uma com origem. — 09/11/2026: R01–R05 com origem; P01 descartada, P02 virou R05.
- [x] 🔴 `python -I qualidade/regras/test_regras.py` passa, incluindo bordas. — 09/11/2026: 38 testes OK (R01–R05, com bordas e trava do fechamento).
- [ ] 🔴 Regras citadas nas mensagens existem no fluxo ou na fonte, e está dito onde. — "20 dias" citado e não aplicado (ADR-001); divergência registrada em `regras.md`.

## Recomendados (🟡)

- [ ] 🟡 Formato das datas conferido em saída real do conector. — Fase 6.
- [ ] 🟡 Dono avisado de que renomear coluna quebra o contrato. — pendente; cabeçalho `EMAIL DO ENVIO ` tem espaço no fim.

Detalhe: `qualidade/relatorios/2026-11-09-perfil-dados.md` (fora do Git).

**PASS:** todos os 🔴 → Fase 4.
