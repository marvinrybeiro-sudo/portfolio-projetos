# Kit de automação — Power Automate + agentes

Framework agêntico para **diagnosticar, construir, testar e publicar fluxos do Power Automate**, com fases e gates, agentes especialistas, skills, ferramentas offline e ganchos de segurança. Inspirado no kit de projeto de controle (Power BI) e adaptado ao que muda em automação: aqui, um erro envia e-mails de verdade.

## Começar

> Antes: `python -I verificar-ambiente.py` e `metodologia/checklist-instalacao.md`. O Nível 0 só precisa de Python, Git e Claude Code.

**Fluxo existente:** exporte em My flows > Export > Package (.zip), e rode na pasta do kit:

```powershell
python -I iniciar-projeto.py --nome "Meu Fluxo" --destino C:\Projetos --importar C:\caminho\pacote.zip --git
```

Abra a pasta criada no Claude Code e peça: *"use o qualidade-lider para diagnosticar o fluxo importado"*.

**Automação nova:** o mesmo comando, sem `--importar`, e peça: *"use o especialista-discovery para preencher o brief"*.

Depois, siga `metodologia/ordem-de-trabalho-tipica.md`.

**Só quer revisar um fluxo agora?**

```powershell
python -I ferramentas/flowlint.py C:\caminho\pacote.zip
```

## Como funciona

```
Pedido → 1 Discovery → 2 Arquitetura → 3 Dados e regras → 4 Prévia e spec → 5 Construção → 6 Testes → 7 Publicação → 8 Operação
              brief        design/ADR       contrato          aprovação       flowlint     evidência     runbook      diagnóstico
```

Cada fase tem agente, template e gate. O gate só passa com os itens 🔴 cumpridos.

**Três níveis de acesso:** 0 Offline (padrão: o agente prepara, você importa) · 1 Conectado (plugin oficial da Microsoft) · 2 ALM (solução, `pac`, Pipelines).

## Mapa do kit

```
kit-power-automate/
├─ LEIA-ME.md                 este arquivo
├─ verificar-ambiente.py      confere o que está instalado (só leitura)
├─ iniciar-projeto.py         cria o projeto, instala memórias, importa um fluxo
├─ CLAUDE.md.tmpl             esqueleto vivo do CLAUDE.md
├─ 00-constitution.md         10 artigos inegociáveis
├─ 01-guia-mestre.md          quando usar o quê; fases; decisões
├─ workflows/                 ciclo de vida, fase a fase
├─ checklists/                gates 1 a 7
├─ templates/                 brief, design, spec, testes, publicação, runbook
├─ decisoes/                  modelo de ADR
├─ metodologia/               playbook · lições · ordem de trabalho · instalação · ecossistema
├─ .claude/agents/            9 especialistas + squad qualidade-* (6)
├─ .claude/skills/            pa-definicao · expressoes · padroes · conectores · alm · diagnostico · mensagens
├─ .claude/settings.json      ganchos: revisar ao gravar; confirmar antes de alterar o serviço
├─ ferramentas/               flowlint · flowdoc · flowdiff · contrato · pacote · sanitizar · ganchos + testes
├─ padroes/                   7 fragmentos: try-catch, consulta vazia, idempotência…
├─ previas/_modelo/           modelo de prévia de e-mail
├─ qualidade/                 contrato, regras, referência de validação, config do lint
└─ memoria-semente/           5 memórias instaladas no Claude Code
```

## Ferramentas

Python puro, sem instalar nada, sem rede, sem login. Nenhuma altera o serviço. Rode com `python -I`.

| Ferramenta | O que faz |
|---|---|
| `flowlint.py` | Revisa a definição contra 40 regras (`--regras` lista todas), com correção e fonte |
| `flowdoc.py` | Gera documentação com diagrama Mermaid, sem expor dados |
| `flowdiff.py` | Compara duas versões pelo significado; detecta edição no designer |
| `contrato.py` | Extrai as colunas usadas; confere a planilha: tipos, chaves, cobertura de responsáveis |
| `pacote.py` | Extrai e monta `.zip`; recusa montar com ERRO ou conexão sem mapa |
| `sanitizar.py` | Anonimiza ou verifica antes de compartilhar |
| `gancho_lint.py`, `gancho_guarda.py` | Ganchos do Claude Code |

## O que está testado, e o que não está

- **Testado:** as ferramentas, com testes automatizados (`python -I ferramentas/testes/test_ferramentas.py`) e com a exportação de um fluxo real, em Python 3.15 no Windows. O mínimo é 3.10, não testado aqui. `contrato.py` só foi exercitado com planilhas sintéticas.
- **Não testado no serviço:** a importação de pacotes montados por `pacote.py` e os fragmentos de `padroes/`. Valide em ambiente de teste na primeira vez e registre em `licoes-tecnicas.md`.
- **Ganchos:** os scripts têm teste; o disparo pelo Claude Code está no teste de fumaça da instalação.
- **O `flowlint` não prova que um fluxo roda:** ele vê a definição, não licença, conexão, DLP nem dados reais. Algumas regras são heurísticas: um AVISO é algo a conferir, nem sempre um defeito.

## O que o script faz, e não faz

- **Faz:** copia o kit, troca os marcadores, cria as pastas, instala memórias, importa o pacote (`--importar`), `git init` (`--git`).
- **Não faz:** commit, push, instalação de plugin, acesso à rede nem ao Power Automate.

## O que mudou em relação ao kit de projeto de controle

| Kit de origem | Este kit | Motivo |
|---|---|---|
| Protótipo antes do visual | Prévia antes do fluxo | Mesma regra: ver antes de construir |
| Spec Deneb + gerador | `definition.json` + `pacote.py` | A definição já é a fonte da verdade |
| Drift, perfil, reconciliação | `contrato.py` + agentes | Mesmo objetivo, com cobertura de responsáveis |
| Design system, marca | `pa-mensagens` | O produto aqui é a mensagem |
| `agents/` + `.claude/agents/` | Só `.claude/agents/` | Uma fonte, menos divergência |
| Squad de portfólio | Não incluído | Não ajuda a construir; copie do kit de origem se quiser |
| `iniciar-projeto.py`, memórias, ADR, pendências | Mantidos | Funcionam bem |

## Dados e confidencialidade

O kit não tem dados reais. **Os projetos criados terão:** definições trazem e-mails, IDs e caminhos internos. Repositório sempre privado. `exports/`, `*.zip`, `*.xlsx`, `dados-locais/` e relatórios ficam fora do Git. Antes de compartilhar, rode `sanitizar.py --verificar`.
