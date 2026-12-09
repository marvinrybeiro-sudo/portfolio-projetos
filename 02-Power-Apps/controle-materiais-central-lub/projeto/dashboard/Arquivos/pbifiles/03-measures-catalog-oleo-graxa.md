# Catálogo de Medidas — Retirada de Óleo e Graxa

> Preenchido na Fase 3. Ver `agents/dax-agent.md`. Nenhuma destas medidas existia previamente no catálogo do modelo — todas são novas (Artigo IV: cada uma existe uma única vez aqui).

**Decisão de localização:** todas as 5 medidas ficam na tabela `_Medidas` já existente no modelo (junto das 12 medidas de "Materiais"), em vez de criar uma tabela de medidas separada — mantém o padrão que o time já usa. Para não misturar visualmente com as medidas de Materiais no painel de dados, usar a **Pasta de Exibição** `Lubrificação` em cada uma (Propriedades da Medida → Pasta de Exibição). Fisicamente é a mesma tabela; a separação é só de organização visual.

## Lubrificação

### Óleo Retirado (L)

```dax
Óleo Retirado (L) =
CALCULATE(
    SUM(fRetiradaLubrificante[Quantidade]),
    dLubrificantes[Unidade] = "L"
)
```

- **Descrição de negócio:** volume total de óleo retirado da Central de Lubrificação, em litros, no contexto de filtro atual (área, período, etc.).
- **Dono/validador:** Marvin Teixeira
- **Usada em (páginas/relatórios):** Retirada de Óleo e Graxa
- **Observações de performance:** agregação simples (`SUM` filtrado), sem iteração — performático mesmo com crescimento do volume.

### Graxa Retirada (kg)

```dax
Graxa Retirada (kg) =
CALCULATE(
    SUM(fRetiradaLubrificante[Quantidade]),
    dLubrificantes[Unidade] = "kg"
)
```

- **Descrição de negócio:** volume total de graxa retirada, em quilos, no contexto de filtro atual.
- **Dono/validador:** Marvin Teixeira
- **Usada em (páginas/relatórios):** Retirada de Óleo e Graxa
- **Observações de performance:** mesma lógica de `Óleo Retirado (L)` — nunca somar as duas na mesma medida (unidades diferentes).

### Qtd Retiradas

```dax
Qtd Retiradas = COUNTROWS(fRetiradaLubrificante)
```

- **Descrição de negócio:** número de retiradas registradas no formulário, independente de tipo/unidade.
- **Dono/validador:** Marvin Teixeira
- **Usada em (páginas/relatórios):** Retirada de Óleo e Graxa
- **Observações de performance:** trivial.

### Qtd Retiradas Óleo

```dax
Qtd Retiradas Óleo =
CALCULATE([Qtd Retiradas], dLubrificantes[TipoLubrificante] = "Óleo")
```

- **Descrição de negócio:** número de retiradas cujo lubrificante é do tipo Óleo — base do gráfico de rosca "Retiradas por tipo".
- **Dono/validador:** Marvin Teixeira
- **Usada em (páginas/relatórios):** Retirada de Óleo e Graxa

### Qtd Retiradas Graxa

```dax
Qtd Retiradas Graxa =
CALCULATE([Qtd Retiradas], dLubrificantes[TipoLubrificante] = "Graxa")
```

- **Descrição de negócio:** número de retiradas cujo lubrificante é do tipo Graxa.
- **Dono/validador:** Marvin Teixeira
- **Usada em (páginas/relatórios):** Retirada de Óleo e Graxa

### Média por Retirada — Óleo (L)

```dax
Média por Retirada — Óleo (L) =
DIVIDE([Óleo Retirado (L)], [Qtd Retiradas Óleo])
```

- **Descrição de negócio:** volume médio de óleo por retirada, no contexto de filtro atual (~21 L hoje). Sinaliza mudança de padrão — se esse número subir de repente numa área/equipamento específico, é sinal de possível vazamento ou desperdício, mais sensível que olhar só o total acumulado. `DIVIDE` em vez de `/` porque protege contra divisão por zero quando o filtro não tem nenhuma retirada de óleo (ex: filtrando só por Graxa).
- **Dono/validador:** Marvin Teixeira
- **Usada em (páginas/relatórios):** Retirada de Óleo e Graxa

### Média por Retirada — Graxa (kg)

```dax
Média por Retirada — Graxa (kg) =
DIVIDE([Graxa Retirada (kg)], [Qtd Retiradas Graxa])
```

- **Descrição de negócio:** mesma lógica da medida de óleo, mas em quilos (~12 kg hoje) — nunca combinar as duas num único card ou eixo, são unidades diferentes.
- **Dono/validador:** Marvin Teixeira
- **Usada em (páginas/relatórios):** Retirada de Óleo e Graxa

## Colunas Calculadas (usar com moderação — Artigo III)

| Coluna | Tabela | Justificativa (por que não é medida) |
|---|---|---|
| `TipoLubrificante` | `dLubrificantes` | precisa existir por linha para uso em slicer/legenda do gráfico de rosca e para filtrar as medidas de tipo |
| `Unidade` | `dLubrificantes` | precisa existir por linha para filtrar as medidas de volume por unidade |

---
**Status:** Aprovado
**Aprovado por:** Marvin Teixeira, 2026-07-22
