# 05 — Mapa de pastas e arquivos da raiz

Última atualização: 05/12/2026 · Levantado pela listagem da pasta em 05/12/2026 e pelo `CLAUDE.md`.

Voltar ao [índice](README.md) · Anterior: [04](04-pendencias-e-contatos.md)

Legenda: **Em uso** = o projeto depende disso hoje. **Referência** = documentação ou insumo que se consulta. **Histórico** = guardar, não usar. **Pode apagar** = cópia, superado ou regenerável (confirmar com o dono antes). "Git: não" = excluído pelo `.gitignore` (precisa ser entregue à parte).

## Pastas

| Pasta | O que é | Situação |
|---|---|---|
| `pbip-dual/` | **Projeto Power BI vivo** (6 páginas, modelo com Orbit, feriados e certificados) | Em uso |
| `testepbip/` | Projeto anterior (4 páginas, base ATIVIDADES). Só muda se pedido | Histórico (manter: o gerador ainda aceita como alvo) |
| `deneb/` | Specs Vega (fonte da verdade dos visuais), construtores, `gerar_pagina.py`, `gerar_fundos.py`, `validar_pbir.py`, `fundos/` (PNG do menu lateral). `eam-*.json` e `construir_atividades_eam.py` = página retirada | Em uso |
| `prototipos/` | Protótipos HTML aprovados ou em análise (um por assunto). `dados.js` com dados reais (Git: não; regenerar com `gera_dados.py`) | Em uso / Referência. Sem registro de aprovação no `CLAUDE.md`: `gantt-semanal/`, `depto-wo/`, `rodape-programacao/` (feriados, 03/12), `arvore-rotas/` (não aprovado em 05/11). `atividades-eam/` = página retirada, arquivada |
| `templates/` | Modelo de dados, catálogo de medidas, design system do relatório, tema JSON, assets (assinatura PNG) | Em uso (o gerador lê o tema e a assinatura daqui) |
| `checklists/` | Gates por fase e relatórios de QA (`qa-2026-10-26.md`, `qa-desktop-2026-10-29.md`, `qa-certificados-2026-12-05.md`) | Em uso |
| `decisoes/` | ADR-001 (Deneb), ADR-002 (distribuição do design system), plano de publicação (26/10, desatualizado) | Referência |
| `discovery/` | Brief dos certificados | Referência |
| `handoff/` | Este kit | Em uso |
| `certificados-sharepoint/` | Roteiro do SharePoint, estrutura local `Certificados/` (cópia da pasta), `preenchimento/` (carga inicial: extração por OCR, planilhas de colagem) | Referência (a pasta oficial é a do TIMEPLAN) |
| `basesorbit/` | Cópias locais das extrações do Orbit (Quasar, WOs, Routing, asset_routes, WOs_resources), PDFs de certificados de CALCINAÇÃO, calendário EMPRESAX 2027 | Referência para réplicas (o modelo lê o SharePoint). Git: não (xlsx/pdf) |
| `_backup/` | 77 pastas `AAAA-MM-DD-assunto/` com `antes/`, `preparado/` (scripts `aplica*.py`, réplicas `replica*.py`) e capturas | **Em uso como histórico técnico**. Git: não. **Entregar junto** |
| `qualidade/` | Squad de qualidade: README, relatórios de 17/11 e 25/11, análise do relatório novo de WOs | Referência. As subpastas `scripts/`, `regras/`, `snapshots/` citadas no README **não existem** aqui |
| `performance/` | Squad de performance: dados, propostas, scripts | Referência |
| `apresentacao/` | Deck gerencial (v1–v12), A3, encarte, roteiro do squad | Referência (comunicação do projeto) |
| `portfolio/` | Briefing e inventário do case de portfólio | Referência (revisar confidencialidade antes de publicar) |
| `design-system-empresax/` | Design system corporativo v0.3 (site HTML, tokens, shadcn, kit Office/Power BI, Figma, revisão) | Referência (aguarda aval da Comunicação) |
| `final_balance/` | Método do balanceamento v6 (manual, modelo PDF, código) — fonte oficial de "como foi balanceado" | Referência |
| `balanceamento/` | Simuladores e cenários do balanceamento (v4/v5, VBA, CSVs) | Histórico (substituído pelo v6 em `final_balance/`) |
| `auditoria/` | Auditorias de balanças (22/10) e pesos (23/10) e scripts | Histórico |
| `framework-bi-v2/` | Kit genérico (29/11) para iniciar outro projeto com esta metodologia | Referência (não é usado pelo relatório) |
| `kit-projeto-controle/` | Versão anterior (29/10) do mesmo kit | Pode apagar (superado pelo `framework-bi-v2/`) |
| `agents/`, `workflows/` | Personas e ciclo de vida do framework original (14/10) | Referência (os agentes em uso estão em `.claude/agents/`) |
| `.claude/` | Agentes e skills do Claude Code | Em uso (se usar o Claude Code) |
| `.opencode/` | Cópia dos agentes para a ferramenta OpenCode | Histórico |
| `coordenadas-dataload/` | Utilitário de coordenadas do mouse para Dataload (lançamentos no eAM) | Ferramenta à parte, fora do relatório |

## Arquivos da raiz

| Arquivo | O que é | Situação |
|---|---|---|
| `CLAUDE.md` | Diário do projeto (etapas, decisões, referências, observações técnicas) | Em uso |
| `00-constitution.md`, `01-guia-mestre.md`, `README.md` | Framework de BI que rege o processo (README descreve o framework genérico, não o relatório) | Referência |
| `CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx` | Cópia local da planilha de controle (19/11) | Referência para réplicas; a oficial está no SharePoint. Git: não |
| `Assets.xlsx` | Cadastro do eAM (~16 MB), fora do modelo desde 20/10 | Histórico |
| `db_Balancas_Pesos.xlsx`, `db_original_auditar.xlsx` | Base do PBIX antigo; não é mais usada | Histórico / pode apagar |
| `auditoria_balancas_221026.xlsx` | Saída da auditoria de 22/10 | Histórico |
| `Balanceamento Plano de Manutenção - Balança - Tags.xlsx`, `Simulador HH - *.xlsx` (6 arquivos) | Planilhas do balanceamento (nov/2026) | Histórico |
| `mapeamento_asset_location_area.csv` | Mapeamento de áreas de 16/10 | Histórico |
| `Manual de Identidade da EMPRESAX.pdf` | Manual da marca | Referência |
| `design-system-empresax.zip`, `final_balance.zip`, `framework-bi-v2.zip`, `kit-projeto-controle.zip`, `coordenadas-dataload.zip` | Pacotes das pastas de mesmo nome | Pode apagar (regeneráveis); Git: não |
| `vl_convert_python-1.9.0.post1-cp37-abi3-win_amd64.whl` | Pacote Python para `gerar_fundos.py` e testes de spec | Em uso (instalação offline). Git: não |
| `.gitignore` | Exclusões do Git | Em uso |

## Fora desta pasta

- **Pasta original no OneDrive** (`...\Calibração de balança\Central Balanças\Dashboard Balanças`): referência oficial; caminho longo demais para o Desktop. Regra: ao final, copiar de volta o PBIP e os documentos alterados. Pendência de limpeza em [04](04-pendencias-e-contatos.md), 5.1.
- **Memória do Claude Code** do dono: regras de trabalho resumidas em [03, seção 7](03-como-manter.md#7-claude-code-agentes-skills-e-regras-do-dono). Ela não acompanha a pasta; quem assumir deve recriar as regras (ou ler este kit).
