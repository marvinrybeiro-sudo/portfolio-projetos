# Preenchimento dos metadados da biblioteca "Certificados"

Arquivos desta pasta:

- `preenchimento-certificados.xlsx`, com três abas:
  - **Planilha**: os 330 PDFs da origem, um por linha, ordenados por `PastaDestino` e `Arquivo`. A coluna `Acao` diz o que fazer com cada um.
  - **Colar**: só os 106 que vão para a biblioteca (`copiar` e `ja-existe`), na mesma ordem. As colunas A–E são as do SharePoint; F–G servem só de referência e não devem ser coladas.
  - **Resumo**: contagens, mapeamento de áreas, o que conferir, duplicatas e ativos sem certificado.
- `plano-copia.csv` (separador `;`, com as colunas Origem, Destino e Acao), para quem fizer a cópia.
- `extrai_certificados.py`, que gera tudo de novo: `python -I extrai_certificados.py "<pasta de origem>"`. Opções: `--destino`, `--cadastro`, `--sem-ocr` e `--refazer`. A origem e o destino são só lidos. O cache fica em `_cache/` e pode ser apagado.

## Regra da cópia (decisão do usuário, 03/12)

Vai para a biblioteca só o documento **mais recente** (maior `DataCalibracao`) de cada balança e de cada peso do cadastro, identificados pelo Asset Number. Um arquivo vai quando é o mais recente de pelo menos um ativo.

| Acao | Significado |
|---|---|
| `copiar` | Copiar para `Destino` |
| `ja-existe` | O mesmo arquivo (mesmo MD5) já está no destino |
| `conferir` | Precisa de decisão manual antes de copiar |
| `historico-nao-copiar` | Há um documento mais novo para o ativo, o arquivo é duplicata, não é certificado ou só cobre ativos desativados |

Se algum ativo ainda aparecer sem certificado depois da cópia, o próximo da fila é o histórico mais recente dele na aba Planilha.

## Como colar no SharePoint (modo Certificados)

1. Copie os PDFs (`copiar`) conforme `plano-copia.csv`.
2. Na biblioteca, use o modo de exibição **Certificados** com **"Show all items without folders" desligado**, para ver uma pasta de cada vez.
3. Abra a pasta (ex.: `Certificados/LINGOTAMENTO/BALANÇAS/2026`) e ordene por **Nome, crescente**.
4. Clique em **Edit in grid view**.
5. Na aba **Colar**, filtre a coluna F por essa pasta e confira se a coluna G segue a mesma ordem dos nomes na tela. Depois copie as colunas **A–E** dessas linhas e cole na primeira célula de `TAGs` da grade.
6. Clique em **Exit grid view** para salvar e passe para a próxima pasta.

Observações:

- `DataCalibracao` está como texto `dd/mm/aaaa`. A biblioteca deve estar em português (Brasil); se a coluna recusar, cole como `aaaa-mm-dd`.
- `TAGs` traz Asset Numbers separados por `; `. Os grupos de pesos chegam a 42 itens.
- Arquivos com o mesmo nome no mesmo destino foram renomeados com o nº do certificado no fim. Isso aparece na Observacao.

## Mapeamento de áreas (pasta de origem → ÁREA do cadastro)

Quando o ativo foi identificado, vale a ÁREA dele no cadastro. A tabela abaixo é usada só quando ele não é identificado.

| Pasta de origem | ÁREA (pasta no destino) | Observação |
|---|---|---|
| ABC | ABC | |
| AMBULATÓRIO | AMBULATORIO | |
| CALCINAÇÃO | CALCINAÇÃO | |
| DIGESTÃO | RETROPORTO | B-17 e B-18 e seus pesos estão em RETROPORTO. O certificado de pesos de 2020 (010/2020) cai em MOAGEM pelos pesos |
| ELETRODOS | ELETRODOS | |
| LABORATÓRIO DE QUÍMICA | LABORATORIO | |
| LINGOTAMENTO | LINGOTAMENTO | |
| MOINHO | MOAGEM | MO 21/31/41/51 = Z03-BL-021/031/041/051 |
| PORTARIA | PORTARIA | |
| PORTO | PORTO; CALCINAÇÃO para a A-3 | A A-3 (Z16-BL-012) e seus pesos são de CALCINAÇÃO no cadastro |
| RESTAURANTE | RESTAURANTE (não existe no destino) | Só balanças desativadas; nada é copiado |
| UTILIDADES | RETROPORTO (C-13/C-14); PORTO (pesos "C13 e C14") | |

Pastas de origem sem nível de tipo (AMBULATÓRIO, LABORATÓRIO, PORTARIA, RESTAURANTE) foram tratadas como BALANÇAS. O ano de `PastaDestino` vem da data de calibração; sem data, vem da pasta de origem.
