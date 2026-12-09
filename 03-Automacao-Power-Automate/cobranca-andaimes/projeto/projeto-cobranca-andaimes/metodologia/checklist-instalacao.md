# Checklist de instalação

Confira com `python -I verificar-ambiente.py`. Instale só o nível que for usar. Em máquina corporativa, **confirme com a TI** antes de instalar.

## Nível 0 — Offline (obrigatório)

| ☐ | Item | Para quê | Como conferir |
|---|---|---|---|
| ☐ | **Python 3.10+** | Ferramentas (sem `pip install`) | `python --version` |
| ☐ | **Git** | Versionar | `git --version` |
| ☐ | **Claude Code** + conta | Agentes, skills e ganchos | `claude --version` ou o ícone no VS Code |
| ☐ | **Acesso ao Power Automate** | Exportar e importar pacotes | make.powerautomate.com |

Teste: exportar um fluxo (My flows > Export > Package (.zip)) e rodar `python -I ferramentas/flowlint.py pacote.zip`.

## Nível 1 — Conectado (opcional)

| ☐ | Item | Instalação |
|---|---|---|
| ☐ | Node.js 18+ | nodejs.org (LTS) |
| ☐ | Azure CLI | `winget install Microsoft.AzureCLI`, depois `az login` |
| ☐ | Plugin oficial | `/plugin marketplace add microsoft/power-platform-skills` e `/plugin install power-automate@power-platform-skills` |
| ☐ | Telemetria decidida | Ligada por padrão; ver `metodologia/ecossistema.md` |

**Antes de usar:** teste em ambiente de desenvolvimento; confira que o gancho de confirmação dispara (peça uma alteração num fluxo descartável). Não use modos de aprovação automática.

## Nível 2 — ALM (opcional)

| ☐ | Item | Instalação |
|---|---|---|
| ☐ | .NET SDK + `pac` | `dotnet tool install --global Microsoft.PowerApps.CLI.Tool` |
| ☐ | Ambientes com Dataverse | Com a TI |
| ☐ | Managed Environment nos destinos | Necessário para Pipelines |
| ☐ | `gh` (opcional) | cli.github.com; repositório sempre privado |

## Perguntas à TI (não dá para checar por script)

- ☐ A organização cria fluxos em solução por padrão? Pacotes fora de solução podem ser importados?
- ☐ Qual política de dados (DLP) vale no ambiente?
- ☐ Qual licença o dono tem (perfil de desempenho)?
- ☐ Azure CLI, Node e plugins com telemetria são permitidos?
- ☐ É possível usar conta de serviço para as conexões?

## Teste de fumaça (5 minutos)

1. ☐ `python -I verificar-ambiente.py` sem `[FALTA]`.
2. ☐ `python -I ferramentas/testes/test_ferramentas.py` passa.
3. ☐ `python -I iniciar-projeto.py --nome "Teste" --destino C:\Projetos --git` cria a pasta.
4. ☐ Abrir a pasta no Claude Code; `/memory` lista as memórias semente; `/agents` lista os agentes.
5. ☐ Pedir: *"use o especialista-discovery para preencher o brief"*: responde em português.
6. ☐ Pedir ao agente uma gravação inválida em `fluxos/teste/definition.json`: o gancho deve devolver o erro do `flowlint`.

## Problemas comuns

| Sintoma | Causa | O que fazer |
|---|---|---|
| `python` não é reconhecido | Fora do PATH | Reinstalar com "Add to PATH", ou usar `py -3` |
| Gancho não roda | Python fora do PATH do shell do Claude Code, ou sessão antiga | Confira `/hooks`; reabra a sessão |
| Agentes não aparecem | Sessão aberta antes de os arquivos existirem | Reabrir na pasta do projeto |
| `/memory` sem as memórias | Nome da pasta de memória difere | Copie `memoria-semente/` para a pasta indicada pelo `/memory` |
| Import Package não aparece, ou falha | Solução por padrão, cookies de terceiros ou permissão | Ver `.claude/skills/pa-alm/SKILL.md` |
