# Cobranca Andaimes Contratada-C — contexto de trabalho

Projeto iniciado em 09/11/2026 a partir do kit de automação no Power Automate. Cliente: Refinaria.
Framework: ler `00-constitution.md` e `01-guia-mestre.md`; método em `metodologia/playbook.md`; armadilhas em `metodologia/licoes-tecnicas.md`. **Responder sempre em português.**

> **Mantenha este arquivo enxuto** (alvo < 15 KB). Aqui ficam contexto, regras e **uma linha** de estado por fase. Pendências vão para `pendencias.md`; histórico para `historico/AAAA-MM-DD-assunto.md`; decisões para `decisoes/ADR-*.md`.

## Contexto do projeto

- **Problema que a automação resolve:** cobrar mensalmente dos gerentes a desmontagem dos andaimes da Contratada-C que a coordenação marcou para envio, um e-mail por área e destinatário.
- **Dono do processo / substituto:** Marvin Teixeira (usuario@exemplo.com) / {substituto}
- **Gatilho e frequência:** envio mensal no dia 10 às 09:00 (Brasília), fluxo `v2-envio`; lembrete ao dono no dia 09 às 16:00, fluxo `v2-lembrete` (ADR-002). O fluxo atual dispara no dia 10 às 08:30 e deve ser desligado antes de a v2 sair do modo teste.
- **Processo:** a Contratada-C preenche a tabela principal até o dia 09; no dia 09 o fechamento é copiado para a aba REPORT EMAIL (tabela REPORT_EMAIL, lida pelo fluxo); ali a coordenação marca STATUS COORDENAÇÃO (ENVIAR / NAO ENVIAR); `EMAIL DO ENVIO ` é uma coluna calculada sobre a tabela RED e traz só o GR JR. Decisões: ADR-001, ADR-002.
- **Fontes oficiais:** PLANILHA FINANCEIRA ANDAIME.xlsx (tabela do Excel); tabela RED (Power Query da lista de responsáveis do SharePoint); lista "Registro de envios" (a criar). Cópia local em `dados-locais/` = só análise.
- **Fluxos:** `fluxos/<nome>/definition.json` (fonte da verdade)
- **Ambiente(s) e nível de acesso:** {ex.: Default, Nível 0}. **Conta dona das conexões:** {…}

## Regras do usuário (valem sempre)

1. **Prévia antes do fluxo:** nada que uma pessoa vá receber é construído antes de o usuário aprovar a prévia em `previas/<nome>/`, partindo de `previas/_modelo/`.
2. **Sempre delegar a agentes**, pelo tipo de tarefa (`.claude/agents/`): escopo → `especialista-discovery`; conectores, licença, desenho → `especialista-arquiteto`; planilha, contrato, regras → `especialista-dados`; definição e expressões → `especialista-fluxo`; e-mail e cartão → `especialista-mensagens`; testes → `especialista-qa` e `qualidade-*`; falha em execução → `especialista-diagnostico`; publicação → `especialista-governanca`; versão → `especialista-github`.
3. **Nada muda no serviço sem confirmação** (Artigo VII): agente prepara; quem importa, liga ou envia é o usuário, ou o agente com pedido explícito para aquela ação naquele ambiente.
4. **Nunca inventar** regra, destinatário, prazo ou causa (Artigo VIII): falta vira pergunta com recomendação.
5. **Falha visível e reexecução segura** (Artigos II e III) são requisitos, mesmo que não pedidos.
6. **Testar com destinatários de teste**; nunca com a lista real antes do gate.
7. **Backup antes de mexer:** `_backup/AAAA-MM-DD-assunto/` e `flowdiff` depois.
8. **Dados internos não saem da máquina** (Artigo X): repositório privado; exportações e planilhas fora do Git.

## Fases (com gate) — estado atual

| # | Fase | Estado |
|---|---|---|
| 0 | Importar e diagnosticar (se houver fluxo) | feito 09/11/2026: 0 ERRO · 14 AVISO · 7 INFO |
| 1 | Discovery: brief aprovado | decisões tomadas (ADR-001/002); brief formal pendente |
| 2 | Arquitetura: design + ADR + licença/DLP | ADRs aceitos; licença/DLP pendente |
| 3 | Dados e regras: contrato + testes | contrato em rascunho; aguarda cópias da planilha e da base |
| 4 | Prévia aprovada + spec | prévia em `previas/v2-cobranca/`, aguardando aprovação |
| 5 | Construção: flowlint sem ERRO, AVISOS tratados | {pendente} |
| 6 | Testes com evidência | {pendente} |
| 7 | Publicação + runbook + coproprietário | {pendente} |
| 8 | Operação | {pendente} |

## Pendências

Ver `pendencias.md`. Bloqueantes: {…}

## Observações técnicas (só o que muda o jeito de trabalhar aqui)

- {ex.: a planilha precisa estar fechada na hora da execução; qual coluna é a chave}
- Comandos: `python -I ferramentas/flowlint.py <fluxo>` · `flowdoc.py` · `flowdiff.py <antes> <depois>` · `contrato.py` · `pacote.py` · `sanitizar.py`.
- Armadilhas: `metodologia/licoes-tecnicas.md`.
