# Página "Como usar"

Última atualização: 05/12/2026 · Id `a1c0b2a1ad0e5e1a0003` · 12 visuais · Fontes: `deneb/gerar_pagina.py` (`AJUDA_COLUNAS`, `visuais_ajuda`, `texto_ajuda`), `CLAUDE.md` (6c, 6g), `checklists/qa-checklist.md` (achado B3).

Voltar ao [índice](README.md)

## Quando mudar algo, atualize aqui

| Se mudou... | Atualize |
|---|---|
| Interação, filtro ou página nova | O texto em `AJUDA_COLUNAS` (gerador) e a seção 2 abaixo |

---

## 1. Objetivo

Ajuda de um minuto: o que cada clique, filtro e busca faz. Fica por último no menu lateral.

## 2. Visuais

- Cabeçalho, nome da página e menu lateral (como em todas as páginas).
- **3 caixas de texto nativas** (`a1c0b2a1ad0e5e1a2021` a `…2023`), uma por coluna, com título (15 pt) e itens (nome em azul negrito + explicação, 12 pt). Conteúdo vem de `AJUDA_COLUNAS`:

| Coluna | Itens |
|---|---|
| Cartões e árvore | Cartões de situação; Árvore de ativos; (compartilhado); Pesos não vinculados |
| Agenda, lista e período | Agenda por semana; Lista de calibrações; Próxima calibração entre |
| Filtros e dados | Diretoria e Área; Buscar TAG; Limpar filtros; Prazos (fonte: planilha CONTROLE AUXILIAR, abas BALANÇAS - GERAL e PESOS - GERAL); Programação semanal (semana ISO, Hoje, Exportar) |

Nenhuma medida; nenhum Deneb.

## 3. Regras

- O texto é **gerado**: editar no Desktop não adianta (o gerador sobrescreve). Mude `AJUDA_COLUNAS` em `deneb/gerar_pagina.py` e regere (ver [03](03-como-manter.md#3-como-alterar-um-visual)).
- Mesmo sendo só texto, uma mudança de layout (coluna nova, imagem) segue a regra do protótipo antes do visual.

## 4. Como testar

1. Abrir a página: 3 colunas lado a lado, sem texto cortado (altura de 756 px).
2. Ler cada item contra o comportamento real das páginas.

## 5. Pendências

- **O texto não cobre o Horizonte de Atividades nem os Certificados** (conferido em 05/12): falta explicar Ideal × Planejado, horizonte × período, capacidade, clique na semana, e na página Certificados a faixa de Conferência e o link do PDF. O item "Diretoria e Área" diz "no cabeçalho da Visão Operacional e do Horizonte de Atividades" e não cita Programação nem Certificados. O QA de 17/11 (B3) já apontava a falta do bloco da Simulação.
- "Cartões de situação" lista "Vencidas, Esta semana, Até 30 dias e Em dia"; na página Certificados os rótulos são outros (Vencido, Vence em breve, Em dia).
- Qualquer ampliação: protótipo, aprovação, depois gerador.
