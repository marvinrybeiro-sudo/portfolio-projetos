---
name: pa-conectores
description: Limites e armadilhas dos conectores Excel Online (Business), SharePoint e Office 365 Outlook no Power Automate, com fontes. Usar ao escolher conector, ler planilha ou lista, enviar e-mail, ou investigar throttling, arquivo bloqueado, paginação e caixa compartilhada.
---

# Conectores

Valores lidos em 06/11/2026. Limites mudam: confira a página antes de decidir.

## Excel Online (Business)

Fonte: https://learn.microsoft.com/connectors/excelonlinebusiness/

| Item | Valor |
|---|---|
| Listar linhas sem paginação | Até **256** linhas; ligue a paginação |
| Chamadas por conexão | 100 a cada 60 s |
| Tamanho máximo do arquivo | 25 MB |
| Bloqueio do arquivo | Até **6 minutos** depois do último uso pelo conector |
| Requisição | 5 MB |
| Filtro | `eq`, `ne`, `contains`, `startswith`, `endswith`; 1 por coluna |
| Colunas | 500 |
| Efeito de uma alteração | Pode levar até 30 s |
| Escrita concorrente de outros clientes | Não suportada; pode gerar conflito |

- Coluna-chave diferencia maiúsculas; com várias linhas iguais, só a primeira é afetada.
- Erros: 429 (excesso), 502 (arquivo somente leitura), 403 (sem escrita).
- Data: use `dateTimeFormat` e confira uma saída real. A página não lista valores nem o padrão.

## SharePoint

Fonte: https://learn.microsoft.com/connectors/sharepointonline/

- 600 chamadas por conexão a cada 60 s.
- Nomes internos de coluna aparecem codificados (`_x0020_` = espaço) e podem vir truncados: confira numa saída real.
- A documentação não detalha escape de apóstrofo: use o padrão `filtro-odata-seguro`, que segue a regra do OData.
- Consulta por filtro que volta vazia não dá erro: trate o vazio.

## Office 365 Outlook

Fonte: https://learn.microsoft.com/connectors/office365/

| Item | Valor |
|---|---|
| Chamadas por conexão | 300 a cada 60 s |
| Cada e-mail | 1 chamada, seja qual for o nº de destinatários |
| Tamanho do e-mail | 49 MB |
| Imagem inline | 1 MB por data URI |
| Timeout | Em 504, repete até 4 vezes: **e-mail duplicado é possível** |

Caixa compartilhada ("Send an email from a shared mailbox"):
- A conta da conexão precisa de permissão na caixa; a replicação pode levar **cerca de 2 horas**.
- A operação se destina ao recurso de caixa compartilhada do Microsoft 365; não funciona com caixa convertida de pessoal.
- Endereço de grupo não serve como caixa compartilhada.
- Office 365 não aceita autenticação por service principal.

## Geral

Fonte: https://learn.microsoft.com/power-automate/limits-and-config

- Paginação: até 1.850 itens no perfil Low, 37.000 nos demais. Acima do limite, o corte é silencioso.
- Requisições por 24 h: cerca de 3.700 (Low), 74.000 (Medium), 185.000 (High).
- O fluxo usa o plano do proprietário.

Conector desconhecido: leia a página em `learn.microsoft.com/connectors/<nome>/` antes de prometer. Não invente limite (Artigo VIII).
