---
name: confidencialidade-dados
description: O que pode e o que não pode sair do projeto em portfólio, post, newsletter, apresentação externa ou repositório — dados de empresa (nomes de ativos, TAGs, áreas, volumes, prints), pessoas, endereços de tenant/SharePoint, marca e manual de identidade; técnicas de anonimização e checklist de liberação. Usar antes de publicar qualquer peça fora do grupo de trabalho.
---

# Confidencialidade

## 1. Classificação rápida
| Conteúdo | Interno (equipe) | Liderança da empresa | Público (LinkedIn, portfólio) |
|---|---|---|---|
| Método, arquitetura, aprendizados | ✓ | ✓ | ✓ |
| Prints com dados reais (TAGs, áreas) | ✓ | ✓ | ✗ → anonimizar |
| Números operacionais (qtd. ativos, HH, atrasos) | ✓ | ✓ | só ordem de grandeza e com aval |
| Nome da empresa / marca / logo | ✓ | ✓ | só com aval da Comunicação |
| URLs de tenant, SharePoint, e-mails | ✓ (no código) | ✗ | ✗ |
| Nomes de pessoas | com permissão | com permissão | ✗ sem consentimento |
| Manual de identidade, PDFs internos | ✓ | ✓ | ✗ |

## 2. Anonimizar
- TAGs → padrão fictício consistente (`BL-001`), áreas → "Área A/B".
- Números → proporções ou índices ("−40 % de retrabalho"), ou faixas.
- Prints → recriar com dados sintéticos no protótipo (mesmo layout) em vez de borrar.
- Remover metadados de arquivos (autor, caminho) e nomes de pasta nos prints.

## 3. Checklist de liberação
- [ ] Nenhum dado real identificável sem aval  - [ ] Nenhuma URL/e-mail interno
- [ ] Marca só com aval  - [ ] Pessoas citadas autorizaram  - [ ] Claim verificável nos arquivos
- [ ] Quem aprovou e quando (registrar na peça)

## 4. Na dúvida
Tratar como interno e perguntar ao usuário, com a versão anonimizada já pronta como alternativa.
