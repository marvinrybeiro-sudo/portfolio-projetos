# Planilhas de Solicitação de Cadastro no eAM (Atividades/PM e Ativos/Rotas)
> Formulários padronizados em Excel para solicitar a criação e a alteração de ativos, grupos de ativos, rotas, atividades e PMs no Oracle eAM, com nomenclatura, listas de validação e contagem de caracteres embutidas.

- **Pasta original:** Planilhas de Cadastro
- **Categoria:** 05-Planilhas-e-Processos
- **Período:** versões de 04/11/2026 a 19/11/2026. O caminho de origem gravado no `.xlsb` aponta para a pasta "Ações de melhoria planejamento/Calibração de balança/Planilhas de Cadastro" do SharePoint PC&S.
- **Status:** em uso. A versão SEM BLOQUEIOS já está preenchida com cerca de 183 PMs de rota de calibração (carga real).

## Problema de negócio
Cadastrar e alterar ativos, rotas, atividades e PMs no eAM exige seguir uma taxonomia rígida (Asset Number, Asset Route Number, código de atividade, especialidade, departamento, classe contábil, categorias de risco). Solicitações fora do padrão geram retrabalho e dados inconsistentes no sistema de manutenção.

## Solução
Duas pastas de trabalho de solicitação:
1. **ATIVIDADE e PM (.xlsx):** abas NOMENCLATURA, CRIAR/ALTERAR ATIVIDADE, CRIAR/ALTERAR PM, e as mesmas quatro para ROTA, além das listas de apoio (Categoria e Classe, Departamento, Classe Contábil, Recurso, Validação de Dados). Os campos incluem unidade organizacional, especialidade, sequência, nome da atividade (com QTD CARACTERES), prioridade, tipo, causa e origem, categorias RISK/MOH/WORK TYPE, periodicidade, recurso, HH, LAST SERVICE e datas da 1ª e 2ª manutenção.
2. **ATIVOS, GRUPO DE ATIVOS e ROTAS (.xlsb, com macros VBA):** abas HIERARQUIA TAXONOMIA, CADASTRO/ALTERAÇÃO DE ATIVOS, CADASTRO SISTEMAS, CADASTRO GRUPO DE ATIVOS, CADASTRO/ALTERAÇÃO ROTA DE ATIVOS e tabelas de domínio (Aplicação Processo, Prédio, Sistemas, Equipamento, Componente, Posição, Grupos, Categoria e Classe, Classe Contábil, Processo, Especialidade). O Asset Number é montado a partir da hierarquia (área, aplicação, sistema, equipamento, sequencial, componente, posição).

O passo a passo de uso no eAM está documentado no deck `06-Apresentacoes/apresentacoes-estagio/projeto/eAM - Criação e Alteração de Ativos e Atividades.pptx`.

## Versões e qual parece ser a final
| Arquivo | Data | Proteção / validação | Conteúdo | Leitura |
|---|---|---|---|---|
| `Solicitação de Cadastro - ATIVIDADE e PM.xlsx` | 05/11 | Todas as abas **protegidas**, com validações de dados | Praticamente vazia (11 linhas em CRIAR PM - ROTA) | **Modelo oficial** para distribuir aos solicitantes |
| `... ATIVIDADE e PM - DESBLOQUEADA.xlsx` | 05/11 | Sem proteção, validações mantidas | Poucos testes (4 a 5 linhas) | Cópia de manutenção do modelo |
| `... ATIVIDADE e PM - SEM BLOQUEIOS E VALIDAÇÕES.xlsx` | **19/11** | Sem proteção e **sem validações** | **Preenchida**: cerca de 55 atividades, cerca de 187 PMs e cerca de 183 PMs de rota (CS-CALIB, calibração e certificação) | **Versão final ou mais recente de trabalho**, usada para a carga real |
| `Solicitação de Cadastro - ATIVOS, GRUPO DE ATIVOS e ROTAS.xlsb` | 04/11 | (binário) | Versão salva no SharePoint, com botão "SALVAR" | Versão anterior |
| `... ATIVOS, GRUPO DE ATIVOS e ROTAS nova - DESBLOQUEADA.xlsb` | **17/11** | Desbloqueada | Versão local mais nova | **Provável versão final** do formulário de ativos e rotas |

**Conclusão:** para **ATIVIDADE e PM**, a mais recente e preenchida é a **SEM BLOQUEIOS E VALIDAÇÕES (19/11)**. Como modelo em branco e com proteção, a versão final é a **sem sufixo**. Para **ATIVOS/ROTAS**, a mais nova é a **"nova - DESBLOQUEADA" (17/11)**. Peça confirmação ao Marvin.

## Tecnologias e ferramentas
Excel avançado (validação de dados, proteção de planilhas, fórmulas de nomenclatura e contagem de caracteres) · Excel binário com VBA (.xlsb) · Oracle eAM (Enterprise Asset Management) · SharePoint

## Arquitetura e fluxo de dados
```mermaid
flowchart LR
  S[Solicitante / Engenharia] -->|preenche modelo protegido| P[Planilha de Solicitação]
  P -->|nomenclatura + validações| PL[Planejamento PC&S]
  PL -->|cadastro / DataLoad| EAM[(Oracle eAM:<br/>Ativos, Rotas, Atividades, PMs)]
```

## Estrutura dos arquivos
- `projeto/Solicitação de Cadastro - ATIVIDADE e PM*.xlsx` (3 versões, descritas na tabela acima)
- `projeto/Solicitação de Cadastro - ATIVOS, GRUPO DE ATIVOS e ROTAS*.xlsb` (2 versões, com macros)
- `projeto/dados-ficticios/gerar_dados_ficticios.py`: gera as duas planilhas fictícias.
- No repositório estão só as duas versões finais (fictícias); as demais versões e os `.xlsb` não foram publicados.

## Resultados e impacto (somente o que está documentado)
- A versão SEM BLOQUEIOS foi usada para preparar o cadastro de cerca de 183 PMs de rota de calibração (recurso CS-CALIB), que corresponde ao **projeto de balanceamento de calibração de balanças** (`05-Planilhas-e-Processos/balanceamento-calibracao-balancas`). Os arquivos não trazem números de redução de erros ou de tempo.

## Habilidades demonstradas
- Padronização de dados mestres de manutenção (taxonomia de ativos e rotas)
- Construção de formulários em Excel com validação, proteção e listas de domínio
- Conhecimento de Oracle eAM (Asset Group, Asset Route, Activity, PM, Last Service)
- Apoio a carga em massa (DataLoad) de planos de manutenção

## Como apresentar em entrevista (STAR)
- **Situação:** as solicitações de cadastro no eAM chegavam sem padrão de nomenclatura e com campos faltando.
- **Tarefa:** padronizar o pedido de criação e alteração de ativos, rotas, atividades e PMs.
- **Ação:** montei formulários Excel com abas por tipo de solicitação, listas de domínio, validações, contagem de caracteres e proteção, além de um guia passo a passo do eAM em PowerPoint.
- **Resultado:** os formulários foram usados para preparar o cadastro de cerca de 183 PMs de rota de calibração no projeto de balanceamento de balanças. O ganho de tempo ou de qualidade ainda precisa ser confirmado com o Marvin.

## Sobre os dados deste repositório
Só a **versão final de cada tipo** foi recriada, com **dados fictícios**, por `projeto/dados-ficticios/gerar_dados_ficticios.py` (semente fixa): `Solicitação de Cadastro - ATIVIDADE e PM - SEM BLOQUEIOS E VALIDAÇÕES.xlsx` (59 PMs de balanças `EQ-xxx-BAL-01` e 35 PMs de rota `AR-PESO-xxx`) e `Solicitação de Cadastro - ATIVOS, GRUPO DE ATIVOS e ROTAS nova - DESBLOQUEADA.xlsx` (no original é `.xlsb` com macros; aqui é `.xlsx` sem macros, com as tabelas `Tabela_CAD.ATIVOS`, `Tabela_ALT.ATIVOS`, `Tabela_CAD.SISTEMAS`, `Tabela_CAD.GRUPOATIVOS`, `Tabela_CAD.ROTA` e `Tabela_ALT.ROTA`). Organização (`ORG1`), departamentos, classes contábeis, recursos e fabricantes são fictícios. As fórmulas de QTD CARACTERES, ASSET NUMBER e STATUS reproduzem a lógica observada no original de forma simplificada; o limite de 30 caracteres é ilustrativo.

**Macros do .xlsb original (não publicadas):** cinco rotinas VBA de botão — `LIMPAR_CADASTROATIVOS`, `LIMPAR_ALTERACAOATIVOS`, `LIMPAR_CADASTROGRUPO`, `LIMPAR_CADASTROROTA` e `LIMPAR_ALTERACAOROTA`. Cada uma pede confirmação (Sim/Não), desprotege a aba, limpa os filtros, apaga o conteúdo das colunas de entrada da tabela correspondente (mantendo as fórmulas), remove o realce de preenchimento e de fonte e protege a aba de novo, liberando filtro, classificação e inserção de linhas. Servem para "zerar" o formulário entre uma solicitação e outra. A senha de proteção fica escrita no código, mais um motivo para não publicar o `.xlsb`.

Os binários originais (.pbix, .msapp, .pptx, .xlsb e as planilhas reais) **não foram publicados**. Nomes de pessoas, matrículas, e-mails, TAGs/Asset Numbers, códigos internos, valores e endereços internos foram substituídos por equivalentes fictícios (empresa = EmpresaX).
