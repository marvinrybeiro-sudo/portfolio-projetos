# Sorteador de Plantão PC&S 2027

> ▶ **Demo interativa (dados fictícios):** [abrir no navegador](https://marvinrybeiro-sudo.github.io/portfolio-projetos/04-Python-e-Ferramentas/sorteador-plantao/projeto/sorteador/Sorteador_Plantao_PCS_2027.html?apresentacao) · [todos os cases](https://marvinrybeiro-sudo.github.io/portfolio-projetos/)

> Ferramenta web offline, em um único arquivo .html, que sorteia a escala anual de plantão da equipe PC&S de forma balanceada e justa. Ela aplica as regras de rodízio de feriados, a quantidade de pessoas por bloco e as férias, e permite trocas validadas e ida e volta com o Excel.

- **Pasta original:** projetoplantao
- **Categoria:** 04-Python-e-Ferramentas
- **Período:** arquivos de 03/12/2026 (o design system embutido é de 23 a 27/10/2026); escala alvo de 2027.
- **Status:** concluído e pronto para uso (HTML final gerado e instruções `COMO_USAR.txt`).

## Problema de negócio
A escala anual de plantão de fins de semana e feriados era montada à mão no Excel. Era preciso respeitar regras de justiça: quem pegou Carnaval ou Natal de 2026 não repete em 2027, quem pegou feriado prolongado ou plantão de 4 dias não repete, blocos de 2 dias levam 1 pessoa e blocos de 4 ou mais levam 2, algumas pessoas só entram no 2º semestre, e ninguém pode ser escalado nas férias. Fazer isso manualmente era demorado e sujeito a erro e a questionamentos.

## Solução
- **`build.py` (Python + openpyxl):** lê a escala de 2026 e a planilha de férias de 2027, embute os tokens e a assinatura do Design System EMPRESAX e gera um único HTML offline. O calendário de feriados e compensações de 2027 foi transcrito do `Calendario_EmpresaX_2027.pdf`.
- **`extrair_2026.py`:** lê o histórico de 2026 pela **cor das células** (x verde é quem entrou por troca, célula vermelha é quem saiu, fonte vermelha marca feriado prolongado).
- **`motor.js`:** monta os blocos (fim de semana, feriado e compensação emendados), aplica as regras, faz um **sorteio balanceado com semente** (o mesmo número reproduz o mesmo sorteio), valida e sugere substitutos. Também casa nomes com tolerância a erro de digitação (distância de Levenshtein até 2) e a apelidos.
- **`xlsx.js`:** lê e escreve .xlsx **sem biblioteca externa** (ZIP e XML do Office; a leitura usa DecompressionStream).
- **`ui.js` + `app.css`:** abas Equipe e férias, Calendário (13 meses, com destaque por pessoa e impressão), Regras e Escala. Inclui trocas na tela, com marcação de quem não pode e de quem não é o ideal, e o fluxo "Baixar Excel, editar, Importar Excel editado", que revalida as regras.

## Tecnologias e ferramentas
Python (openpyxl, geração de build) · JavaScript puro (sem dependências), HTML e CSS · leitura e escrita de .xlsx no navegador · localStorage · Design System EMPRESAX (tokens CSS) · algoritmo de sorteio com PRNG de semente

## Arquitetura e fluxo de dados
```mermaid
flowchart LR
  E26[Equipe plantão PC&S 2026.xlsx] --> X[extrair_2026.py<br/>lê cores das células]
  FER[Controle de férias PC&S 2027.xlsx] --> B[build.py]
  CAL[Calendario_EmpresaX_2027.pdf<br/>feriados transcritos] --> B
  DS[design-system-empresax/tokens.css + logo] --> B
  X --> B
  B --> H[Sorteador_Plantao_PCS_2027.html<br/>motor.js + ui.js + xlsx.js]
  H -->|Baixar / Importar Excel| XL[Escala 2027 .xlsx]
```

## Estrutura dos arquivos
- `projeto/sorteador/Sorteador_Plantao_PCS_2027.html`: aplicação final (arquivo único e offline).
- `projeto/sorteador/COMO_USAR.txt`: manual do usuário.
- `projeto/sorteador/fonte/`: `build.py`, `extrair_2026.py`, `motor.js`, `ui.js`, `xlsx.js`, `app.css` e `template.html`.
- `projeto/regras_plantaoanual.txt`: as 8 regras de negócio, como foram levantadas.
- `projeto/Equipe plantão PC&S 2026.xlsx`: escala de 2026 (mais as abas "Table 1/2" com as listas do Porto de 2023).
- `projeto/Controle de férias PC&S 2027.xlsx`: férias da equipe em 2027.
- `projeto/dados-ficticios/gerar_dados_ficticios.py`: gera a escala de 2026 e as férias de 2027 fictícias.
- `projeto/design-system-empresax/`: cópia do design system (sem os logotipos e sem a duplicata aninhada); o `build.py` usa só `tokens/tokens.css`.

## Resultados e impacto (somente o que está documentado)
- A ferramenta transforma 8 regras escritas em validação automática, gera a escala anual com um clique e permite reproduzir qualquer sorteio pelo número da semente.
- Funciona sem instalação e sem internet (Edge ou Chrome) e pode ser distribuída por pendrive, rede ou SharePoint.
- Os arquivos não trazem números de tempo economizado ou de redução de conflitos.

## Habilidades demonstradas
- Modelagem de regras de negócio e restrições (escalonamento com justiça e rodízio)
- Algoritmos: sorteio balanceado com PRNG de semente e casamento aproximado de nomes (Levenshtein)
- JavaScript puro, incluindo leitura e escrita de .xlsx sem bibliotecas
- Python para build e extração de dados de Excel, inclusive a formatação (cores) das células
- Design de UX para usuário não técnico (trocas guiadas, alertas, impressão)
- Aplicação de design system corporativo

## Como apresentar em entrevista (STAR)
- **Situação:** a escala anual de plantão da equipe PC&S era montada à mão e precisava respeitar rodízio de feriados, férias e restrições individuais.
- **Tarefa:** automatizar a escala de 2027 de forma justa, auditável e fácil de ajustar por quem não programa.
- **Ação:** criei um gerador em Python que lê o histórico de 2026 (inclusive pelas cores das células) e as férias, e um app HTML offline em JavaScript puro, com motor de regras, sorteio reproduzível por semente, sugestão de substitutos e exportação e importação de Excel com revalidação.
- **Resultado:** entreguei um arquivo único, pronto para distribuir, que gera e valida a escala de 2027 com um clique. O impacto medido ainda precisa ser confirmado com o Marvin.

## Sobre os dados deste repositório
`projeto/Equipe plantão PC&S 2026.xlsx` e `projeto/Controle de férias PC&S 2027.xlsx` são **fictícias**, geradas por `projeto/dados-ficticios/gerar_dados_ficticios.py` (semente fixa) com o mesmo layout que o sorteador lê (x por bloco, trocas em verde/vermelho, feriados prolongados em fonte vermelha). Equipe, IDs (F0001…) e férias são inventados; as regras 5 e 6 e as constantes do `build.py` (pessoas que entram no 2º semestre, quem saiu do time, apelidos e correções de grafia) usam os mesmos nomes fictícios. O `Sorteador_Plantao_PCS_2027.html` foi **gerado de novo** a partir desses dados, com um logotipo "EmpresaX" de exemplo (os logotipos reais da marca foram retirados). Feriados municipais e estaduais foram renomeados de forma genérica. Não publicados: o calendário corporativo em PDF, o `.zip` de distribuição e a cópia aninhada duplicada do design system.

Para recriar: `python -I dados-ficticios/gerar_dados_ficticios.py` e depois `python -I sorteador/fonte/build.py`.

Os binários originais (.pbix, .msapp, .pptx, .xlsb e as planilhas reais) **não foram publicados**. Nomes de pessoas, matrículas, e-mails, TAGs/Asset Numbers, códigos internos, valores e endereços internos foram substituídos por equivalentes fictícios (empresa = EmpresaX).
