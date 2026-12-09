---
name: otimizar-carga-dados
description: Sempre otimizar a carga de dados (Power Query/modelo) ao mexer ou criar consultas
metadata:
  node_type: memory
  type: feedback
---

Sempre que criar ou alterar consultas/tabelas do modelo, otimizar a carga de dados por padrão, sem esperar o usuário pedir.

**Why:** no projeto de origem a atualização era lenta (várias consultas com `SharePoint.Files` listando o site inteiro, um arquivo de ~16 MB lido várias vezes) e o usuário aprovou a troca e pediu: "sempre otimiza essa carga de dados".

**How to apply:**
- SharePoint: navegar direto à pasta (`SharePoint.Contents` + segmentos da pasta), nunca `SharePoint.Files` do site todo.
- Selecionar só as colunas necessárias e filtrar linhas o mais cedo possível; tipar colunas logo.
- Evitar ler o mesmo arquivo várias vezes; evitar `Table.NestedJoin`/contagem por linha (usar `List.Buffer` + `List.Contains`); evitar tabelas calculadas/colunas pesadas quando uma medida resolve.
- Avisar o usuário quando a otimização mudar comportamento ou exigir validação no Desktop. Ver [[usar-agentes]].
