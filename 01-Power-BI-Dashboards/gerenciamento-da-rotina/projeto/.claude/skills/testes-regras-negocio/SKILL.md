---
name: testes-regras-negocio
description: Transformar regras de negócio do BI em testes executáveis em Python — catálogo de regras numerado (R01…), caso mínimo com entrada e saída esperada, casos de borda (vazio, fronteira de data, texto "0,0"), teste de regressão contra a referência, rodar sem dependências e manter o teste em dia quando a regra muda. Usar ao criar ou mudar uma regra, antes de alterar DAX/M que a implementa e no gate de QA.
---

# Regras de negócio como testes

## 1. Catálogo
`qualidade/regras/regras.md`, uma regra por item:
```
R03 — Situação do prazo
Entrada: próxima data, data de referência
Regra: vazia → "Sem data"; < ref → "Vencida"; ≤ ref+30 → "Até 30 dias"; senão "Em dia"
Implementação: [Situação do Prazo] (DAX), replica.situacao() (Python)
Decidido por: usuário, DD/MM
```

## 2. Teste
`qualidade/regras/test_regras.py`, só `assert` (roda com `python -I test_regras.py`, sem pytest):
```python
def test_r03_fronteiras():
    ref = date(2026, 10, 15)
    assert situacao(None, ref) == "Sem data"
    assert situacao(date(2026,10,14), ref) == "Vencida"
    assert situacao(ref, ref) == "Até 30 dias"        # hoje não é vencida
    assert situacao(date(2026,11,14), ref) == "Até 30 dias"
    assert situacao(date(2026,11,15), ref) == "Em dia"
```

## 3. Casos que sempre testar
Fronteira exata (= referência, = +30); vazio/nulo; texto que parece número ("0", "0,0", "Não"); NBSP; chave em minúscula; duplicata; série periódica cruzando o ano ISO (semana 53); domingo; período 0/vazio.

## 4. Regressão
Um teste roda a réplica completa sobre um arquivo congelado (`qualidade/fixtures/`) e compara com a tabela de referência registrada. Mudou o número → ou a regra mudou (atualizar referência com motivo) ou é bug.

## 5. Ciclo de mudança
Regra nova/alterada → atualizar `regras.md` → escrever/ajustar o teste (falha) → mudar réplica (passa) → mudar DAX/M → conferir no Desktop. Nunca mudar DAX sem o teste correspondente.
