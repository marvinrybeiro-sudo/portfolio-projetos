# Página "Início"

Última atualização: 05/12/2026 · Id `a1c0b2a1ad0e5e1a0002` · 15 visuais · Fontes: `CLAUDE.md` (6c, 6f, observação "Início, menu e animação"), `deneb/gerar_pagina.py` (`visuais_home`, `GEO_HOME`, `MENU`), `deneb/home.json`.

Voltar ao [índice](README.md) · Relacionadas: [Visão Operacional](pagina-visao-operacional.md), [Como manter](03-como-manter.md)

## Quando mudar algo, atualize aqui

| Se mudou... | Atualize |
|---|---|
| Item do menu (página nova ou retirada) | Seção 2 (cartões) e `MENU` do gerador |
| Medida usada no herói ou nos painéis | Seção 3 |
| Animação ou ilustração | Seções 2 e 6 |
| Números de referência | Seção 5 |

---

## 1. Objetivo

Página que abre o relatório. Mostra em um olhar quantos ativos estão vencidos, a proporção em dia e leva às outras páginas. Pedido do usuário em 21/10/2026 ("aba Início animada com menu").

## 2. Visuais

| Visual | Tipo | O que faz |
|---|---|---|
| Cabeçalho (assinatura, traço, "Central de / Balanças") | nativos (imagem, caixas de texto) | Igual em todas as páginas; aqui a assinatura não navega |
| Menu lateral | imagem de fundo `deneb/fundos/menu-inicio.png` + 5 botões nativos transparentes | Navega para as outras páginas (a página atual não tem botão) |
| `a1c0b2a1ad0e5e1a1020` | **Deneb** (`deneb/home.json`) | Herói "N ativos vencidos" contando, botão "Abrir Visão Operacional →" desenhado, ilustração em loop (balança integradora de correia, aprovada em 29/10 no protótipo `prototipos/home/`), painéis com % em dia e barra empilhada (vencidos / até 30 dias / em dia), 5 cartões de menu (Visão Operacional, Horizonte de Atividades, Programação semanal, Certificados, Como usar) |
| `a1c0b2a1ad0e5e1a1030` | botão nativo transparente | Por cima do botão do herói: abre a Visão Operacional |
| `a1c0b2a1ad0e5e1a1031` a `…1035` | botões nativos transparentes | Por cima de cada cartão do menu |

Por que botões transparentes: o Deneb **não navega** entre páginas. A geometria do desenho e dos botões é uma só (`GEO_HOME` no gerador vira sinais da spec), então mexer numa sem a outra desalinha.

## 3. Medidas

Projeções do Deneb (`visuais_home()`): `[Total de Balanças]`, `[Balanças Vencidas]`, `[Balanças Vencendo em Até 30 Dias]`, `[Balanças em Dia]`, `[Balanças sem Data de Próxima Calibração]`, `[Balanças a Calibrar Nesta Semana]`, as seis equivalentes de pesos (`[Total de Pesos]`, `[Pesos Vencidos]`…) e `[Data de Referência]`. Fórmulas em `templates/measures-catalog-tmpl.md` ("Cadastro", "Prazos de Calibração").

## 4. Regras de negócio

- Mesma situação de prazo da [Visão Operacional](pagina-visao-operacional.md) (seção 4 dela). "N ativos vencidos" = balanças vencidas + pesos vencidos.
- Só ativos **manuteníveis** e pesos **ativos** (aba `PESOS - GERAL`).
- Constantes de animação no gerador: `DURACAO_HOME` = 1200 ms, `ANIMAR_ILUSTRACAO` = True (re-render a 25 quadros/s). `0`/`False` deixam tudo parado no estado final.
- O relatório deve abrir nesta página: o gerador grava `activePageName` = Início. Em 05/12 o `pages.json` estava com a Programação semanal ativa (gravado pelo Desktop). Antes de publicar, abrir a Início e salvar.

## 5. Números de referência

| Data de ref. | Origem | Esperado |
|---|---|---|
| 05/11/2026 | `CLAUDE.md`, "Referência de 05/11/2026" | "66 ativos vencidos" (7 balanças + 59 pesos); total 386; em dia 320 → 82,9 %; barra 66 / 0 / 320 |
| 04/12/2026 | Réplica da página Certificados (`_backup/2026-12-04-certificados-pagina-modelo/preparado/replica_pagina.py`), que usa a mesma regra da Visão Operacional; planilha sincronizada de 03/12 | Balanças 57: 1 vencida · 1 até 30 dias · 55 em dia. Pesos 326: 0 · 24 · 302. Logo, herói = **1 ativo vencido** e barra 1 / 25 / 357 (total 383). O % em dia e "Esta semana" **não foram calculados** nessa réplica |

Por que 57 e não 60 balanças: na planilha de 03/12, Z34-BL-001, Z34-BL-002 e Z06-BL-008 estão com Manutenível 0 (`CLAUDE.md`, 6m). Nenhum dos dois números foi conferido no Desktop. Para conferir num dia específico, use `Param_Data_Referencia` (ver [02](02-rotinas-de-operacao.md#4-data-de-referência)).

## 6. Como testar

1. Abrir `pbip-dual` no Desktop, **Atualizar**.
2. A Início abre? O herói conta até o número e não fica zerado (se ficar, o timer do Vega não roda no Deneb: zerar as constantes de animação e regerar).
3. A ilustração não pesa a página (Performance Analyzer).
4. Cada cartão e o botão do herói navegam; os botões transparentes ficam alinhados aos desenhos (hover azul-claro).
5. Conferir o herói e a barra com a referência do dia (seção 5) ou com o QA da Visão Operacional.

## 7. Pendências

- Validar no Desktop o timer do Vega, o desempenho a 25 q/s e o formato pt-BR do totalizador da ilustração (`CLAUDE.md`, 6c, 29/10).
- Validar o alinhamento dos 5 cartões depois da entrada de Certificados (05/12).
- `templates/report-spec-homepage.md` está desatualizado (`CLAUDE.md`, 6b).
- Aval da Comunicação sobre o cabeçalho antes de publicar (6f).
