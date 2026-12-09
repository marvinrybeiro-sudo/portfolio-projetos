# ADR-001 — Envio decidido pela coordenação, um e-mail por área e destinatário

**Data:** 09/11/2026 (revisada no mesmo dia, depois da análise da planilha)
**Status:** Aceita
**Decisor:** Marvin Teixeira, dono do projeto

## Contexto

O fluxo atual manda e-mails no dia 10 a partir da tabela `REPORT_EMAIL`, um extrato do mês preparado à mão. As mensagens saem por área e vão para o GR SR e o GR JR da lista do SharePoint. O texto fala em "20 dias ou mais", mas o fluxo não aplica essa regra, e a coordenação não tem como tirar uma linha do envio.

Processo real, confirmado pelo dono:

- A Contratada-C alimenta a tabela principal (`Financeira_Redução`, aba CONTROLE DE ANDAIME) linha por linha, sem substituir a tabela.
- A cada fechamento, a Contratada-C lança o andaime como **linha nova**, com a coluna FECHAMENTO no dia 1 do mês. Isso vale também para o andaime que continua montado.
- A coordenação analisa cada linha e marca STATUS COORDENAÇÃO.
- O EMAIL DO ENVIO é uma fórmula sobre a tabela RED, que é a cópia da lista do SharePoint feita pelo Power Query. A fórmula traz o **GR JR** da área.

## Opções avaliadas

| Opção | Resumo | Motivo |
|---|---|---|
| A. Filtro automático de 20 dias | O fluxo calcula a idade | Rejeitada: a decisão é da coordenação |
| B. Status numa aba ou lista separada | Protege o status se a Contratada-C substituir a base | Rejeitada: a Contratada-C atualiza linha por linha |
| **C. Ler a tabela REPORT_EMAIL** | O fechamento do mês é copiado para a aba REPORT EMAIL todo mês, e a coordenação marca o status ali | **Escolhida (dono, 09/11/2026):** a aba fica só com o mês em análise, que é menor e mais fácil para a coordenação, e o fluxo continua lendo a mesma tabela de hoje |
| D. Ler a tabela principal | Filtrar pelo fechamento na tabela de 851 linhas | Rejeitada pelo dono: o processo é copiar o fechamento para a REPORT EMAIL |

## Decisão

Todo mês, o fechamento é **copiado para a tabela REPORT_EMAIL** (aba REPORT EMAIL), e é nela que a coordenação marca STATUS COORDENAÇÃO. O fluxo lê essa tabela e envia só as linhas que atendem **todas** estas condições:

1. **FECHAMENTO = mês anterior ao da execução** (exemplo: em 10/12/2026 vai o fechamento 11/2026). É uma trava: se a cópia do mês não foi feita, a aba ainda tem o fechamento antigo, e o fluxo **não reenvia o mês passado**. Nesse caso, não envia nada e avisa o dono. Linhas de outro fechamento, que sobraram de uma cópia anterior, são ignoradas e aparecem no resumo.
2. **CLASSIFICAÇÃO** de hora normal, hora extra, noturno ou recobrança, com as grafias equivalentes da regra R03. FIXO, HH e vazio ficam fora.
3. **STATUS COORDENAÇÃO = ENVIAR.** A comparação ignora maiúsculas e espaços.

O STATUS (Montado/Desmontado) **não filtra**: quem decide é a coordenação.

As linhas são agrupadas por **ÁREA + EMAIL DO ENVIO**, com um e-mail por grupo. Recebe **somente o gerente jr** (EMAIL DO ENVIO). A lista do SharePoint deixa de ser usada no envio.

## Consequências

- **Gerentes sênior:** o GR SR deixa de receber. Hoje recebe; segundo a cópia de 09/11/2026, 45 dos 57 GR SR. A decisão foi tomada pelo dono com esse dado.
- **Validade do status:** a cópia de cada mês substitui o conteúdo da REPORT_EMAIL, então o status vale só para aquele fechamento. A coluna DATA ANÁLISE foi descartada.
- **Colunas novas na REPORT_EMAIL:** a tabela precisa ganhar `EMAIL DO ENVIO` e `STATUS COORDENAÇÃO`. O e-mail deve ser uma coluna calculada da própria REPORT_EMAIL (a mesma fórmula, apontando para a REPORT_EMAIL), e não um valor colado.
- **Como copiar:** colar os valores **dentro da tabela existente**, depois de limpar as linhas do mês anterior. Não apagar e recriar a tabela, porque o fluxo a identifica pelo ID e pararia de funcionar.
- **EMAIL DO ENVIO inválido:** se a coluna trouxer "Área/diretoria não cadastrada", "Informe a diretoria", "GR JR sem e-mail cadastrado" ou um e-mail inválido, a linha não é enviada e vai para o resumo com o motivo.
- **Linha sem decisão:** NAO ENVIAR ou vazio não é enviada. A linha vazia aparece como "sem análise" no lembrete e no resumo.
- **Cópias:** as 8 cópias (Cc) de hoje continuam, num ponto único de configuração no início do fluxo.
- **Texto:** o texto do e-mail continua igual, citando 20 dias, 30 dias de vigência e o prazo até o dia 16.
- **Nomes de colunas:** o fluxo usa os nomes exatos das colunas, inclusive o espaço no fim de `EMAIL DO ENVIO `. Renomear um cabeçalho quebra o fluxo.
- **Instrução à Contratada-C:** a Contratada-C recebe orientação sobre o que preencher. A coluna de status não tem proteção técnica.
- **Plano B:** se a Contratada-C passar a substituir a base, o status vai para uma aba separada.

## Pendências para fechar

- [ ] Cadastrar as 8 áreas que faltam na lista do SharePoint, atualizar a consulta RED e unificar as grafias de ELETRODOS. Dono: Marvin.
- [ ] Criar a lista suspensa ENVIAR / NAO ENVIAR e estender as validações das colunas F e N. Dono: Marvin.
