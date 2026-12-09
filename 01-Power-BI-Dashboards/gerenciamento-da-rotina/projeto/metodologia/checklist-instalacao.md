# Checklist de instalação — o que ter no PC para rodar o fluxo

Para quem vai executar (ou aprender) o fluxo do kit. Marque cada item. Para conferir o que dá por script: `python -I verificar-ambiente.py` (na raiz do kit ou do projeto).

> Sistema: **Windows 10/11**. O Power BI Desktop só roda em Windows; o resto do fluxo (scripts, agentes) funciona em qualquer sistema.

## 1. Obrigatório

| ☐ | Item | Para quê | Como instalar | Como conferir |
|---|---|---|---|---|
| ☐ | **Power BI Desktop** (versão atual) | Abrir o `.pbip`, validar o modelo e os visuais | Microsoft Store ou instalador oficial | Abrir o programa; Ajuda › Sobre |
| ☐ | **Python 3.8+** | `iniciar-projeto.py`, geradores, scripts de qualidade (só biblioteca padrão, sem `pip install`) | python.org (marcar "Add to PATH") | `python --version` |
| ☐ | **Git** | Versionar, `git init` do projeto | git-scm.com | `git --version` |
| ☐ | **Claude Code** (extensão do VS Code ou CLI) + conta Claude | Os agentes e skills do kit rodam nele | Extensões do VS Code › "Claude Code", ou instalador do CLI; entrar com a conta | `claude --version` ou o ícone na barra lateral |
| ☐ | **Acesso à planilha fonte** | É a fonte única dos dados | Pedir permissão na pasta do SharePoint/Teams | Abrir o arquivo no navegador |

## 2. Configurar no Power BI Desktop (uma vez)

☐ Arquivo › Opções e configurações › Opções › **Recursos de versão prévia**, ativar os três (os nomes mudam um pouco entre versões): **Projeto do Power BI (.pbip)**, **modelo semântico em TMDL** e **relatório em formato PBIR**. Reiniciar o programa.

☐ Instalar o visual **Deneb**: Inserir › Mais visuais › **AppSource** › Deneb (gratuito, certificado). Se não aparecer ou for bloqueado, é política do tenant: falar com a TI. No Power BI Service também precisa estar liberado para publicar.

☐ Entrar com a conta da empresa (para ler o SharePoint ao Atualizar): a credencial pede organização/conta Microsoft na primeira atualização.

## 3. Recomendado

| ☐ | Item | Para quê |
|---|---|---|
| ☐ | **VS Code** | Editor onde o Claude Code roda bem; abre a pasta do projeto |
| ☐ | **Navegador atual** (Edge ou Chrome) | Abrir os protótipos HTML (`prototipos/`) e o design system |
| ☐ | **Fontes Helvetica/Arial** | Tipografia do design system (Arial substitui a Helvetica) |
| ☐ | **Licença para publicar**: Power BI Pro/PPU ou workspace em capacidade Premium/Fabric | Etapa 7: publicar e distribuir via App (o consumidor também precisa de licença, salvo capacidade Premium) |
| ☐ | **Pasta curta**, ex.: `C:\Projetos\<nome>` | O Power BI Desktop falha com caminhos acima de 260 caracteres; evite OneDrive/SharePoint sincronizado como pasta de trabalho |

## 4. Opcional

| ☐ | Item | Para quê | Instalar |
|---|---|---|---|
| ☐ | **vl-convert-python** | Renderizar e testar specs Vega/Deneb fora do Power BI | `pip install vl-convert-python` |
| ☐ | **GitHub CLI (`gh`)** + conta GitHub | Criar e enviar o repositório (sempre **privado** para dados da empresa) | cli.github.com, depois `gh auth login` |
| ☐ | **python-pptx, python-docx, pymupdf, jsonschema** | Só para gerar modelos Office/PDF do design system | `pip install ...` (num ambiente virtual) |
| ☐ | **Node.js** | Não é necessário para este fluxo | — |
| ☐ | **Conta Figma** | Só se for montar o design system/templates no Figma | figma.com |

## 5. Teste de fumaça (5 minutos)

1. ☐ `python -I verificar-ambiente.py` mostra tudo `[OK]` nos obrigatórios.
2. ☐ `python -I iniciar-projeto.py --nome "Teste" --destino C:\Projetos --marca nenhuma --git` cria a pasta sem erro.
3. ☐ Abrir `C:\Projetos\Teste` no VS Code; no Claude Code, `/memory` lista as 5 memórias semente.
4. ☐ Pedir: *"use o especialista-discovery para preencher o dashboard-brief"* — o agente responde em português.
5. ☐ No Power BI Desktop, criar um relatório vazio e **Salvar como Projeto do Power BI (.pbip)** na pasta curta — grava uma pasta com `.SemanticModel` e `.Report`.
6. ☐ Inserir o visual Deneb na página: se carregar, o ambiente está pronto.

## 6. Problemas comuns

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| `python` não é reconhecido | Python fora do PATH | Reinstalar marcando "Add to PATH", ou usar `py -3` |
| Power BI não abre o `.pbip` | Recursos de versão prévia desligados, ou caminho > 260 caracteres | Seção 2; mover a pasta para um caminho curto |
| Deneb não aparece no AppSource | Política do tenant | Pedir à TI a liberação do visual |
| Erro de credencial ao Atualizar | Conta sem acesso ao SharePoint ou credencial antiga | Arquivo › Opções › Configurações da fonte de dados › Editar permissões |
| `/memory` sem as memórias semente | O nome da pasta de memória do Claude Code difere do que o script supôs | Copiar `memoria-semente/` à mão para a pasta indicada pelo `/memory` |
| Agentes `qualidade-*`/`portfolio-*` não aparecem | A sessão do Claude Code abriu antes de os arquivos existirem | Reabrir a sessão na pasta do projeto |
