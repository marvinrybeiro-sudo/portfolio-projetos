# Playbook — como conduzir um projeto de controle (Power BI + planilha + Deneb)

Método extraído de um projeto real e das decisões do usuário. Os itens marcados *(sugestão)* são recomendações, não decisões do usuário.

## 1. Fluxo de etapas e gates

O framework tem 6 fases (Discovery → Modelo → Medidas → Design → QA → Governança; `01-guia-mestre.md`). O projeto de controle as organiza em **etapas com gate** (tabela no `CLAUDE.md`):

| # | Etapa | Gate (critério de saída) |
|---|---|---|
| 0 | Organização: pasta curta, backups, git, estrutura | Pasta abre no Desktop; `.gitignore` e `_backup/` prontos |
| 1 | Arquitetura: brief aprovado, ADR de visuais (Deneb × nativo), licença/tenant | `discovery-checklist` PASS; ADR registrada; pergunta enviada à TI |
| 2 | Modelo: fontes, trava de cabeçalhos, dimensões, calendário, relacionamentos | `data-model-checklist` PASS; abre e atualiza no Desktop |
| 3 | Contrato de dados: medidas + campos que cada visual vai usar | `dax-checklist` PASS; números = `qualidade/referencia-validacao.md` |
| 4 | Spike do visual mais difícil | Prova de que Deneb/nativo entrega (interação, volume, desempenho) |
| 5 | Demais visuais, um a um | Protótipo aprovado → spec → gerador → Desktop |
| 6 | Interações e QA | `qa-checklist` PASS/CONCERNS; roteiro `qa-desktop-tmpl` |
| 6b | Auditoria de design | `especialista-design`; contrastes medidos; redundâncias cortadas |
| 7 | Publicação via App | `governance-checklist` PASS; plano de publicação; respostas da TI |

Cada etapa termina com: atualizar **uma linha** da tabela no `CLAUDE.md`, mover detalhes para `historico/AAAA-MM-DD-assunto.md`, registrar pendências em `pendencias.md`. Não avance com 🔴 aberto; retrocesso é normal (modelo mudou → volte à etapa 2 e reavalie medidas e visuais).

## 2. Protótipo antes do visual *(decisão do usuário)*

Nenhum visual é criado no Power BI antes de o usuário aprovar um protótipo **HTML + CSS + JS** (arquivos separados) em `prototipos/<página>/`, partindo de `prototipos/_modelo/`:
- 1600 × 900, escalando para a janela; **dados reais** da cópia local;
- só o que o Deneb/nativo consegue reproduzir (mesmos tokens do design system, escala de texto, interações possíveis);
- **rodapé** dizendo o que vira Deneb e o que vira nativo;
- se houver versão "antes × depois" ou variações A/B, mostre-as lado a lado e peça escolha.
O agente entrega o protótipo e **para**. Modelo (M, DAX, relações) pode avançar antes. Depois da aprovação: specs em `deneb/` + gerador. Mudou depois de aprovado? Volta ao protótipo.

## 3. Backup por etapa

Antes de mexer em PBIP, specs, tema ou gerador: copiar para `_backup/AAAA-MM-DD-assunto/` o que vai mudar (ex.: `deneb/`, `definition/`, `StaticResources/`, tema, templates). Depois de gravar, **comparar com o backup** (o Desktop pode ter salvo por cima). `_backup/` fica fora do Git. Registrar o nome do backup na linha da etapa.

## 4. Referência de validação calculada direto na planilha

Os números do relatório precisam bater com uma contagem **independente** feita na planilha (Python, `python -I`, stdlib), por data de referência. Registre em `qualidade/referencia-validacao.md`: regras replicadas, tabela de resultados, data/hora da cópia local. Quando a planilha mudar, calcule de novo e marque a anterior como **superada**. A conferência no Desktop (Atualizar, escolher a data de referência, comparar) fecha o gate. O squad `qualidade-*` automatiza isto (`qualidade/README.md`).

## 5. Spec como fonte da verdade + gerador

- Cada visual Deneb é uma spec JSON versionada em `deneb/` (campos usados listados na `description`).
- O **gerador** (`deneb/gerar_pagina.py`, adaptado de `referencia-gerador/`) regrava as páginas inteiras do PBIP com **nomes fixos**: rodar de novo sobrescreve. Por isso: Desktop **fechado**, backup antes, e edições feitas no editor do Deneb devem voltar para a spec.
- Geometria (constantes de margem, topo, alturas) e menu (lista `MENU`) vivem no gerador: página nova = uma linha no menu.
- Teste sem Desktop: `vl-convert` renderiza o estado final e quadros de animação; valide o PBIR contra o schema; compare com o backup; olhe as capturas.

## 6. Como o usuário e os agentes trabalham *(decisão do usuário: delegar sempre)*

| Tarefa | Agente |
|---|---|
| Modelo, M, TMDL, DAX, parâmetros, regras sobre planilhas | `especialista-dados` |
| Páginas, visuais, protótipos, Deneb, gerador, menu, animação | `especialista-relatorio` |
| Crítica/auditoria de design, paleta, layout | `especialista-design` |
| Validar relatório, fechar o gate de QA | `especialista-qa` |
| Conferir dados e regras (drift, perfil, regras, reconciliação) | `qualidade-lider` e squad |
| Publicar, App, licença, tenant, agendamento | `especialista-governanca` |
| Escopo incerto, requisitos | `especialista-discovery` |
| Git/GitHub | `especialista-github` |
| Case de portfólio, posts, newsletter | `portfolio-lider` e squad |

No prompt de cada agente passe: **decisões já tomadas**, arquivos relevantes, restrições do `CLAUDE.md` e as regras (protótipo antes do visual, design system, otimizar carga). Tarefa que mistura modelo e visual: **um agente de cada, dados primeiro**, cada um no seu escopo. Agente que não pode alterar algo reporta e encaminha. Agentes novos só viram `subagent_type` ao reiniciar a sessão.

## 7. Decisões em ADR

Toda decisão que muda arquitetura, fonte, regra de negócio, visual ou distribuição vira `decisoes/ADR-00N-assunto.md` (`ADR-000-modelo.md`): contexto, opções avaliadas, decisão, consequências, **fallback**, pendências. Decisão superada não é apagada. Quem decide é o usuário.

## 8. Pendências com dono e data

`pendencias.md`: uma linha por pendência com **dono, data de abertura e o que bloqueia**; concluída vai para a seção "Concluídas" com data e resultado. Dependências externas (TI, Comunicação, outra área) têm dono nomeado e data de cobrança. O `CLAUDE.md` só aponta para o arquivo.

## 9. Regras que valem sempre *(do usuário)*

1. Protótipo antes do visual. 2. Delegar a agentes por tipo de tarefa. 3. Otimizar a carga de dados por padrão. 4. Design system sempre, limpo e sem redundância. 5. Nunca inventar KPI, meta ou número. 6. Português. 7. Dados internos não saem da máquina (Git privado, `*.xlsx` fora, portfólio anonimizado).

## 10. Mantendo o `CLAUDE.md` enxuto *(sugestão)*

Alvo < 15 KB. Contexto + regras + uma linha por etapa + observações que mudam o modo de trabalhar. Tudo o que for **histórico, lista de pendências, tabela de números ou decisão detalhada** vai para arquivo próprio e ganha um link. Releia e pode a cada fim de etapa.
