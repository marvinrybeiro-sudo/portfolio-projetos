# Padrões de fluxo

Fragmentos prontos para copiar em `actions` de uma definição. Cada arquivo tem `_leia` (quando usar e o que trocar) e `actions`.

| Arquivo | Resolve | Regra do flowlint |
|---|---|---|
| `try-catch.json` | Falha silenciosa: Try, Catch com alerta, Terminate | PA101, PA115 |
| `retry-exponencial.json` | Falha temporária derrubando a execução | PA103 |
| `consulta-vazia.json` | Consulta sem resultado que não avisa ninguém | PA106 |
| `filtro-odata-seguro.json` | Apóstrofo quebrando o filtro | PA107 |
| `conversao-segura.json` | Valor vazio derrubando a ação | PA104 |
| `idempotencia-log.json` | Reexecução enviando duas vezes | PA105 |
| `agrupar-por-chave.json` | Uma mensagem por grupo sem laço caro | — |

## Antes de usar

- `<...>` marca o que precisa ser trocado.
- A estrutura destes arquivos passa no `flowlint` (`ferramentas/testes/`), mas **eles nunca rodaram no serviço**. Confira cada um no ambiente de teste na primeira vez e registre o resultado em `metodologia/licoes-tecnicas.md`.
- Nomes de parâmetro variam por conector e versão: em dúvida, crie a ação no designer, exporte e copie.
