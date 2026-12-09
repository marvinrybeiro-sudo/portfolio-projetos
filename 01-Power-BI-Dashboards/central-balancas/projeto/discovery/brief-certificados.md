# Dashboard Brief — Página "Certificados de calibração" (`pbip-dual`)

> Fase 1 (Discovery), aberta em 02/12/2026. Modelo: `templates/dashboard-brief-tmpl.md` (aquele arquivo é o brief aprovado da Central de Balanças e não foi alterado). Agente: `agents/discovery-agent.md`.
> **Status: RASCUNHO (rev. 5, 03/12).** Pipeline aprovado em 03/12 (seção 13). P1–P12 registradas (seção 3b). Alternativa B escolhida (seção 12). **Validade (P4) pendente.** Pendências no gate (fim do arquivo). Nada foi criado no modelo, nos visuais ou nos protótipos.

Pedido do usuário (02/12/2026): *"uma pagina para nos controlarmos a validade e os ultimos certificados de calibração, os arquivos irao ficar em uma pasta do sharepoint, o objetivo é toda fabrica poder se informar das ultimas certificacoes e se atentar para data da validade daquele certificado"*.

Convenção: **FATO** = conferido no projeto ou na planilha local; **INFERÊNCIA** = proposta a confirmar; **DECISÃO** = definido pelo usuário.

## 1. Pergunta de negócio

**Que decisão esta página apoia?** (INFERÊNCIA, a confirmar)

- **Quem usa a balança na área** (operação, supervisão, qualidade): "Posso confiar nesta balança e neste peso hoje? Onde está o certificado vigente?" Se o certificado venceu ou vai vencer, a pessoa avisa o planejamento ou o dono do ativo e não usa a balança para medições críticas (a regra de uso fica com a área).
- **Planejamento e Calibração:** "Que certificados vencem logo e quais ativos não têm certificado arquivado?" Com isso, cobrar o laboratório ou a UMC, arquivar o PDF que falta e corrigir a planilha.
- **Auditoria e inspeção:** abrir o PDF do último certificado de um ativo pela TAG, sem pedir à equipe.

**Diferença em relação à Visão Operacional (FATO):** a Visão Operacional mostra o **prazo da calibração** pelas datas digitadas na planilha `CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx` (`ÚLTIMA CALIBRAÇÃO`/`PRÓX. CALIBRAÇÃO`). A página nova mostra a **evidência**, que é o certificado arquivado, o link para abri-lo e a validade que consta nele. As duas podem divergir, por exemplo com a calibração lançada na planilha e o PDF ainda não arquivado, ou com datas diferentes entre os dois. A pergunta P4 define se a validade vem do certificado ou da planilha. Se vier da planilha, a página repete a Visão Operacional e só acrescenta o link.

## 2. Público-alvo

| Perfil | Quantidade | Nível de detalhe |
|---|---|---|
| Toda a fábrica: operação, supervisão, qualidade e engenharia das áreas | **A confirmar** (P6). É uma ordem de grandeza bem maior que os "até 10" do brief original | Consulta: buscar pela TAG, ver a validade e abrir o PDF. Sem análise |
| Planejamento e Calibração (CS-CALIB) | Equipe atual | Exceções: vencidos, a vencer e sem certificado arquivado |

**Consequência (FATO, etapas 1 e 7 do `CLAUDE.md` e `decisoes/plano-publicacao.md`):** a publicação deixa de ser para um grupo pequeno. Ainda estão pendentes (1) a licença de quem consome, que pode ser Pro/PPU por usuário ou workspace Premium/Fabric (para muitos leitores sem Pro, só a capacidade resolve), e (2) a política do tenant para o Deneb do AppSource. Se essas duas pendências travarem a publicação ampla, a página pode sair só com visuais nativos (tabela com link) e não depender do Deneb (pergunta P7).

## 3. Decisão registrada: acesso aos PDFs (usuário, 02/12/2026)

**DECISÃO:** todos que veem a página devem conseguir abrir os PDFs. Por isso a página terá **um link por linha** (URL do arquivo do certificado) e o público do relatório precisa de **permissão de leitura** na pasta ou biblioteca do SharePoint.

Desdobramentos:

- **(a) Permissão:** dar leitura na pasta ou biblioteca ao **mesmo grupo que vai receber o App**. Confirmar com a TI ou com o dono do site se dá para liberar leitura ampla (por exemplo "Todos da EMPRESAX" ou um grupo de distribuição) **sem expor o resto do site** `teams/CentralBalancasEmpX` (FATO: é o site da planilha de controle). **Recomendação:** uma **biblioteca dedicada só aos certificados** (ou, no mínimo, uma pasta com herança de permissão quebrada), com leitura para o grupo do App e edição só para a equipe de calibração. Assim a permissão fica num lugar só e ninguém ganha acesso à planilha de controle sem querer.
- **(b) URL:** o link sai da própria listagem do SharePoint no Power Query (pasta + nome do arquivo, ou o caminho completo do item). A coluna fica marcada como **URL da Web** (`dataCategory: WebUrl`) no modelo, e a tabela ou a dica abre o PDF. Não há digitação manual de links. A leitura deve listar **só a pasta ou biblioteca dos certificados**, sem varrer o site inteiro (lição de 19/10 com `SharePoint.Files`, ver `CLAUDE.md`, Observações técnicas). Também vale a lição de 26–27/11: a leitura usa a mesma credencial da conta organizacional e nenhuma alteração pode ficar pendente no Power Query.
- **(c) Risco:** quem vê o relatório sem ter permissão na pasta clica e recebe **"acesso negado"** do SharePoint. O Power BI não verifica isso. Mitigações: o grupo do App e o grupo de leitura da pasta precisam ser o mesmo grupo, a página "Como usar" traz uma linha sobre quem pedir acesso, e o QA (Fase 5) testa com uma conta que não é da equipe.

## 3b. Decisões do usuário (02/12/2026)

| # | Decisão |
|---|---|
| P1 | **Biblioteca/pasta "Certificados"** dedicada, com a permissão da seção 3a. Previsto em `teams/CentralBalancasEmpX`. **03/12:** a estrutura está montada localmente em `certificados-sharepoint/Certificados/` e o usuário vai copiá-la para o SharePoint. **Endereço real pendente** (pode ser outro site ou biblioteca) |
| P2 | Resolvida pela P3: arquivos em **PDF**; **um certificado pode cobrir vários ativos** |
| P3 | **Colunas de metadados na biblioteca**, preenchidas ao subir o arquivo. **Rev. 3 (02/12): alternativa B escolhida** (seção 12.4): área e tipo de ativo vêm do valor padrão da pasta, e balança ou grupo de pesos vem de uma **escolha** (não de TAG digitada). A IA (C ou D) fica para depois e preencherá **as mesmas colunas**. Lista abaixo |
| P4 | **PENDENTE.** O usuário vai verificar com cuidado. Nenhum dos 24 PDFs reais imprime data de validade (seção 12.2). **Recomendado (não decidido):** validade = **data da calibração do certificado + `PERIOD.` do cadastro**, com aviso quando divergir da planilha. A decisão original ("validade impressa", 02/12) não se sustenta com a amostra. Coluna `Validade` opcional enquanto isso |
| P5 | **Balanças e pesos manuteníveis do cadastro** (hoje 60 + 326). Arquivos com TAG fora do cadastro entram **só no aviso** de arquivos não associados |
| P6 | Público = **"Todos da EMPRESAX"**: a biblioteca tem leitura para toda a empresa e o App vai para o mesmo grupo. O **impacto de licença** (Pro/PPU por usuário × workspace Premium/Fabric) fica como **pendência da governança** (`especialista-governanca` com a TI) e não é resolvido aqui |
| P7 | **6º item do menu lateral**: página nova no padrão da Visão Operacional. O desenho é decidido no protótipo (`prototipos/certificados/`). Se o Deneb não for liberado no tenant, a alternativa é uma versão só com visuais nativos |
| P8 | **Manter todos os certificados** na biblioteca (histórico). O **último** certificado de cada ativo é o de maior `DataCalibracao` |
| P9 | **Relatório de verificação e laudo técnico de verificação contam como certificado** na página, identificados pela coluna `Tipo de documento` |
| P10 | **TAG da A-8 = `Z35-BL-001`** (o cadastro está correto). Os documentos da Contratada-C trazem `Z35-BL-012`, por isso a **associação é pela escolha na coluna**, nunca pelo texto do PDF |
| P11 | **"Ordem interna nº" = número interno da Contratada-C** (uma "WO" deles), **não é WO do eAM**. Guardado só como referência (`OrdemInternaContratada-C`), sem ligação com `Fato_WO` |
| P12 | **Emissor sempre Contratada-C do Brasil**: a coluna Laboratório saiu da biblioteca. Se mudar, volta como Escolha com padrão "Contratada-C do Brasil" |

### Colunas da biblioteca "Certificados" (rev. 4, alternativa B; para o usuário pedir a criação)

**Emissor (P12, 02/12):** os certificados são sempre da **Contratada-C do Brasil**, por isso não há coluna Laboratório. O BI trata o emissor como constante. Se um dia mudar, a coluna volta como **Escolha com valor padrão "Contratada-C do Brasil"**.

Pastas mantidas como hoje: **área › BALANÇAS | PESOS-PADRÃO › ano**. Nas configurações da biblioteca, em "Configurações de valor padrão da coluna", cada pasta de área define `Area` e cada subpasta define `TipoAtivo`. Quem sobe o arquivo não digita esses dois campos.

| Nome (exibição) | Nome interno | Tipo no SharePoint | Obrigatória | Preenchimento / observação |
|---|---|---|---|---|
| Nome (arquivo) | `FileLeafRef` | nativa | nativa | Livre. Dele o BI tira só a URL (`WebUrl`) |
| Área | `Area` | Escolha (mesmas áreas de `Dim_Area_Diretoria`) | sim | **Valor padrão da pasta** |
| Tipo de ativo | `TipoAtivo` | Escolha: `Balança` · `Pesos-padrão` | sim | **Valor padrão da subpasta** |
| Balança / grupo de pesos | `AtivoCertificado` | **Pesquisa** (lookup, uma opção) na lista **"Ativos de calibração"** (seção 13); reserva: Escolha com lista manual | **sim** | Por exemplo `CALCINAÇÃO · Balança A-8 · SCAL-LC20-Z35-BL-001` e `CALCINAÇÃO · Pesos da A-1 e A-2 (compartilhados)`. Substitui a coluna `TAGs` de texto livre |
| Marcações dos pesos | `Marcacoes` | Várias linhas de texto, sem formatação | não | Só quando o certificado cobre **parte** do grupo: marcações separadas por `;` (`C-05; P-30`). Vazio = o grupo inteiro |
| Tipo de documento | `TipoDocumento` | Escolha: `Certificado de calibração/verificação` · `Relatório de verificação` · `Laudo técnico de verificação` | sim | P9 |
| Data da calibração | `DataCalibracao` | Data e hora, só data | sim | Data da calibração ou verificação impressa no documento. "Último" = maior data (P8) |
| Validade | `Validade` | Data e hora, só data | **não** | Enquanto a P4 está pendente. Preencher só se o documento trouxer uma data explícita |
| Nº do documento | `NumeroDocumento` | Uma linha de texto | sim | Texto (`ISO-020/2026`, `001/2026`, `P24/4890-1`). Nos relatórios sem número próprio, usar o nº do relatório/OS da Contratada-C |
| Ordem interna Contratada-C | `OrdemInternaContratada-C` | Uma linha de texto | não | Referência (P11); sem ligação com o eAM |
| Observação | `Observacao` | Várias linhas de texto, sem formatação | não | Livre |

**Configurações:**

- **Validação da lista:** `=OR(ISBLANK([Validade]),[Validade]>=[Data da calibração])`.
- **Nomes internos:** criar cada coluna primeiro com o nome interno (sem acento nem espaço) e só depois renomear para o nome de exibição.
- **Um documento novo = um arquivo novo**, sem substituir o anterior (P8).

**Por que escolha, e não TAG digitada (rev. 3):**

1. Os documentos não trazem chave confiável. A A-8 vem com a TAG errada (P10), os pesos vêm só com a marcação, e a marcação se repete entre áreas (20 de 90 em CALCINAÇÃO).
2. A escolha elimina erro de digitação e casa 100% com o cadastro.
3. Os pesos são calibrados e certificados **por grupo** (16 a 24 por documento), então escolher o grupo evita digitar 16 marcações.

**Proposta para o `especialista-dados` (a verificar na Fase 2):**

- **Opções de balança:** uma por balança manutenível (área · código de LOCALIZAÇÃO · Asset Number).
- **Opções de grupo de pesos:** "Pesos da <balança>" = pesos cujo `Parent Asset` é a balança; "Pesos da X e Y (compartilhados)" = pesos com `StatusVinculo` "Indicado nas observações" (`BalancasObservacao`). É a mesma regra da árvore da Visão Operacional. Na amostra, esses grupos coincidem com a "Localização" impressa: A1 16, A2 16, A1 e A2 16, A8 24.
- **Manutenção da lista:** a lista de escolha é estática. Quando o cadastro muda (balança nova, grupo novo), alguém atualiza a lista. O BI avisa quando um grupo do cadastro não aparece em nenhum documento ("sem certificado"), e o aviso de arquivos não associados pega opção órfã. A alternativa a uma lista estática é uma **coluna de pesquisa** numa lista "Ativos e grupos" alimentada pelo cadastro, mas é mais trabalho e não é necessária agora.

**Nota técnica para o `especialista-dados` (INFERÊNCIA, verificar na Fase 2):** `SharePoint.Files`/`SharePoint.Contents` não trazem colunas personalizadas da biblioteca. Para ler os metadados e a URL do arquivo (`FileRef`/`EncodedAbsUrl`) é preciso ler a biblioteca **como lista**, com `SharePoint.Tables` (ApiVersion 15) ou com a API REST/OData, sem abrir o conteúdo do PDF.

## 4. Cadência

- Consulta: sob demanda (inspeção, auditoria, dúvida na área), mais a rotina semanal do planejamento (INFERÊNCIA).
- Atualização: a mesma do modelo, que é manual ou agendada no Serviço. Um certificado novo só aparece **depois que o PDF é arquivado e o modelo atualizado**. A frequência de atualização agendada fica para a Fase 6.

## 5. KPIs candidatos (Artigo VIII: nenhum está aprovado)

| KPI candidato | Definição proposta | Depende de | Dono da definição |
|---|---|---|---|
| Certificados vencidos | Ativos manuteníveis cujo **último** certificado tem validade anterior a `[Data de Referência]` | P3, P4 | Calibração/Metrologia (usuário) |
| Vencendo em até 30 dias | Validade entre a referência e referência + 30. Recomendo **as mesmas faixas da Visão Operacional** (Vencidas / Esta semana / Até 30 dias / Em dia) para não haver duas regras de prazo (Artigo IV) | P4 | idem |
| Sem certificado arquivado | Ativo manutenível (balança 60 / peso 326, ver referência de 29/10) sem nenhum arquivo na pasta | P2, P3 | idem |
| Último certificado por ativo | Por TAG: nº do certificado (se houver), data da calibração, validade, emissor (se houver) e link | P3 | idem |
| (opcional) Divergência certificado × planilha | Validade do certificado diferente de `PRÓX. CALIBRAÇÃO` da planilha. Só faz sentido se P4 = "data do certificado" | P4 | idem |

Fora do escopo, a menos que o usuário peça: metas, % de conformidade e evolução mensal. Para evolução seria preciso guardar o histórico (ver risco R5).

## 6. Fontes de dados

| Fonte | Tipo | Acesso confirmado? |
|---|---|---|
| Biblioteca "Certificados" em `teams/CentralBalancasEmpX` (P1) | PDF + colunas de metadados (seção 3b) | **Não**: biblioteca **a criar**. Mesmo site da planilha, então a credencial deve ser a mesma (R4 reduzido) |
| `CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx` (já no modelo) | Excel no SharePoint | Sim. Fornece o cadastro (TAG/Asset Number, área, Manutenível) e, conforme P4, as datas |
| `Hierarquia_Ativos` / `Dim_Area_Diretoria` (já no `pbip-dual`) | Modelo | Sim. Fornecem filtros Diretoria › Área e a chave `ChaveAtivo` |

**Fatos da planilha local (02/12):**

- `BALANÇAS - GERAL` e `PESOS - GERAL` **não têm coluna de certificado**. O que existe é `ÚLTIMA CALIBRAÇÃO`/`ÚLT. CALIBRAÇÃO`, `PRÓX. CALIBRAÇÃO`, `PERIOD.` e `INFORMAÇÕES` (texto livre: "UMC", "Laboratório", "A-1"…).
- Só `BALANÇAS DESATIVADOS` e `PESOS DESATIVADOS` têm a coluna `CERTIFICADO`, quase sempre "-" (exemplos reais: `315401`, `P24/4890-1`). O nº do certificado não está estruturado em nenhum lugar hoje.
- Chave de cruzamento disponível: `Asset Number` (balança) e `Tag` do peso (= Asset Number aparado › TAG-MARCAÇÃO › TAG, regra de 28/10). O arquivo precisa trazer **essa** chave.

## 7. Segmentação / Segurança (RLS)

Sem RLS (INFERÊNCIA, igual ao relatório atual): toda a fábrica vê todos os ativos. A segurança relevante é a **permissão no SharePoint** (seção 3), não a do modelo. Confirmar que nenhum certificado contém dado sensível que exija restrição por área.

## 8. Volume

Hoje são cerca de 386 ativos manuteníveis (60 balanças + 326 pesos). Os pesos costumam vir em **certificados de lote**, um PDF para vários pesos de uma rota ou estojo (INFERÊNCIA, P3). Se houver histórico, isso dá algumas centenas a poucos milhares de arquivos. Cabe em Import. O que pesa é a listagem da pasta, que deve ser enxuta e sem abrir o conteúdo dos PDFs.

## 9. Riscos e restrições

| # | Risco | Recomendação |
|---|---|---|
| R1 | **O Power Query não lê o conteúdo do PDF de forma confiável.** `Pdf.Tables` depende do layout de cada laboratório e não funciona bem com PDF escaneado | Não extrair a validade do PDF. Usar **colunas de metadados na biblioteca** (TAG, data da calibração, validade, nº do certificado), ou um nome de arquivo padronizado, ou uma planilha índice (P3) |
| R2 | Um certificado cobrindo vários pesos (lote/rota) | Com metadados ou planilha índice, a relação vira "TAGs do certificado" (1 arquivo → N ativos). Pelo nome do arquivo isso fica inviável |
| R3 | Permissão e "acesso negado" | Ver a seção 3 (decisão registrada) |
| R4 | Credencial e fonte no Serviço: um site novo pede login de novo, como no caso do Orbit em 23/11 | Preferir uma biblioteca no **mesmo site** da planilha (`teams/CentralBalancasEmpX`) ou confirmar a credencial antes |
| R5 | Histórico: a planilha sobrescreve as datas (memória "sem histórico") | Se a pasta **guardar todos os certificados** (sem apagar o anterior), o histórico aparece de graça e "último" = maior data por ativo. Recomendo manter todos |
| R6 | Divergência entre planilha e certificado (P4) | Uma única regra de prazo. Se a fonte for o certificado, mostrar a divergência como aviso, não como segundo KPI |
| R7 | Público amplo × licença e Deneb (etapas 1/7) | P7: versão só com visuais nativos se a publicação ampla travar |
| R8 | Arquivo sem TAG reconhecível ou TAG inexistente no cadastro | A carga não para. O arquivo entra num aviso "arquivos não associados", como o `[Aviso da Simulação]` |

## 10. Perguntas ao usuário (priorizadas, com recomendação)

> **02/12:** todas respondidas (P1–P8, ver seção 3b). O texto abaixo fica como registro.

1. **P1. Onde ficam os arquivos e a pasta já existe?** Preciso do site, da biblioteca e da pasta. **Recomendado:** uma biblioteca nova "Certificados" no mesmo site da planilha (`teams/CentralBalancasEmpX`), dedicada, com leitura para o grupo do App (seção 3a). Se já existir, envie o caminho e 3 ou 4 nomes de arquivo de exemplo.
2. **P2. Formato e granularidade dos arquivos.** É sempre PDF? É um arquivo por ativo, ou um certificado cobre vários pesos (lote/estojo/rota)? **Recomendado:** PDF, aceitando um certificado para vários ativos.
3. **P3. Como o BI descobre TAG e datas de cada arquivo?** (a) **colunas de metadados na biblioteca** (TAG ou TAGs, data da calibração, validade, nº do certificado, laboratório), preenchidas ao subir o arquivo; (b) nome padronizado, por exemplo `TAG_AAAA-MM-DD_AAAA-MM-DD.pdf` (calibração_validade); (c) planilha índice com uma linha por certificado e o nome do arquivo. **Recomendado: (a)**, porque aceita vários ativos por certificado, valida datas na digitação e dispensa uma planilha a mais. (b) é o plano B, para 1 ativo por arquivo.
4. **P4. De onde vem a validade?** (a) a data impressa no certificado, levada para o metadado; (b) data da calibração + `PERIOD.` da planilha; (c) a `PRÓX. CALIBRAÇÃO` da planilha, e nesse caso o certificado só traz o link. **Recomendado: (a)**, com aviso de divergência em relação à planilha. A pergunta do usuário é sobre a validade do certificado, e com (c) a página repete a Visão Operacional.
5. **P5. Quais ativos entram?** Balanças, pesos padrão ou ambos? Inclui padrões da equipe que não estão na planilha? **Recomendado:** balanças e pesos manuteníveis do cadastro atual (60 + 326), com o filtro Manutenível já existente. Ativos fora do cadastro aparecem só no aviso de arquivos não associados.
6. **P6. Quem é "toda a fábrica" e quantas pessoas são?** Há um grupo do AD ou de distribuição que possa receber o App e a leitura da pasta? Quem tem Pro? **Recomendado:** um único grupo para o App e para a pasta. Levar à TI junto com a licença (Pro/PPU × capacidade), que já está pendente.
7. **P7. Lugar no menu e visuais.** É uma página nova no menu lateral (6º item; hoje são 5) ou ela substitui algo? Pode ser só com visuais nativos (tabela com link, busca por TAG, cartões) para não depender do Deneb na publicação ampla? **Recomendado:** página nova com cartões e lista no padrão da Visão Operacional, decidida no protótipo. Se a TI não liberar o Deneb a tempo, a versão nativa é o caminho.
8. **P8. Histórico e dono da definição.** Os certificados antigos ficam na pasta (não são apagados)? Quem valida as definições dos KPIs da seção 5? **Recomendado:** manter todos os certificados (R5), com a definição validada pelo gestor de Calibração/Metrologia.

## 12. Certificados reais e alternativas de automação (02/12/2026)

Amostra fornecida pelo usuário: `basesorbit/CALCINAÇÃO/` com a estrutura **área › BALANÇAS | PESOS-PADRÃO › ano**. São **24 PDFs únicos** de 2021 a 2026. As 3 cópias soltas em `basesorbit/` (ISO-022, ISO-023, LAUDO 001) têm o mesmo MD5 dos arquivos da pasta. Leitura com PyMuPDF; cruzamento com `CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx` (cópia local), área CALCINAÇÃO: 4 balanças e 90 pesos.

### 12.1 O que os PDFs trazem (FATO)

| Grupo | Arquivos | Emissor / tipo | Texto selecionável | Identificação do ativo impressa | Nº / data impressos | Validade impressa | Ativos por arquivo |
|---|---:|---|---|---|---|---|---|
| Balanças 2022–2024 | 8 | Contratada-C, Filial Fortaleza (integradora Engeletro): "Relatório da Balança" / "Relatório de verificação" | 7 sim, **1 digitalizado** (A-8 2023, OS 5249739) | TAG eAM (`Z16-BL-011`, às vezes com travessão "–"), transportador, **código A-1/A-2/A-8**, **nº de série** | Relatório/OS (ex. 5272333), data do relatório | **Não** | 1 |
| Balanças 2025 | 2 | Contratada-C: "Relatório de verificação" (20+ páginas) | sim | TAG eAM, série | OS (5375169…), datas | **Não**: só "etiqueta de manutenção preventiva (validade: 6 meses)" | 1 |
| Balanças 2026 | 2 (+1 cópia) | Contratada-C: "Laudo técnico de verificação" nº 001/2026, 004/2026 | sim | TAG eAM, código A-3/A-8, série | Laudo nº, OS, data da verificação e da emissão | **Não como data**: "validade de seis (06) meses a partir da data de emissão" | 1 |
| Pesos 2021–2024 | 8 | Contratada-C: "Certificado de verificação" (massa-padrão) nº 057/2021 … 093/2024 | 7 sim, **1 digitalizado** (A-8 069/2022) | **Marcação** de cada peso (C-05, P-30, P/13-13…) + "Localização: Calcinação Pesos A1 e A2" | Certificado nº, data da calibração, "ordem interna nº" (ex. 5325960; provavelmente WO do eAM, **a confirmar**) | **Não** (a única validade citada é a dos padrões de referência da Contratada-C, 2 ou 5 anos) | 16 a 24 |
| Pesos 2026 | 4 (+2 cópias) | Contratada-C: "Certificado de verificação" ISO-020…023/2026 | sim | Marcação + "Localização: Calcinação - Pesos da Balança A1" | nº, data 10/04/2026, ordem interna 5402828 | **Não** | 16 a 24 |

**Cruzamento com o cadastro**

- **Balanças:** a TAG impressa casa com o fim do `Asset Number` (`SCAL-LC20-Z16-BL-011`) em **8 de 13** arquivos: A-1, A-2 e A-3.
- **Os 4 arquivos de texto da A-8** trazem `Z35-BL-012`, mas o cadastro diz `SCAL-LC20-Z35-BL-001`. A **série 1374** e o código A-8 batem, então a TAG da A-8 está divergente e precisa ser confirmada no eAM ou na planilha.
- O laudo 001/2026 cita o transportador `015X-TP-012`. É provável erro de digitação de Z16; não afeta a balança.
- **Pesos:** nos 10 certificados com texto, **206 de 207** marcações casam com a coluna TAG da aba `PESOS - GERAL` dentro de CALCINAÇÃO. A exceção é `P/14` (ISO-023) contra `P/14-14` no cadastro.
- A "Localização" do certificado (A1, A2, A1 e A2, A8) bate com os grupos da coluna OBSERVAÇÕES: 16 / 16 / 16 / 24 pesos.
- **A marcação não é única na fábrica:** 20 das 90 marcações de CALCINAÇÃO se repetem em outra área. A chave de um peso precisa ser **área + marcação** (ou o Asset Number, que nenhum certificado imprime).

**Associação automática possível**

- **Balanças:** 12 de 13 pela TAG ou pela série, mais o código da balança. O caso da A-8 entra pela série enquanto a TAG não for corrigida.
- **Pesos:** 10 de 11 por área + marcação. Os 2 digitalizados precisam de OCR ou de uma pessoa.
- **Nome do arquivo:** o código da balança aparece em 24 de 24 nomes, em formatos variados (A-1, A1, "BALANÇA A3", "A1 e A-2"). A TAG eAM aparece em 5. A data completa aparece em 2.

**Lacunas na amostra:**

- Não há PDF das calibrações de balança que o cadastro registra entre setembro e novembro de 2026 (A-1 em 15/09, A-3 em 07/10, A-8 em 09/10, A-2 em 13/11).
- Os 18 pesos da A-3 (calibrados em 22/04/2026) não têm certificado.
- Não há pasta PESOS-PADRÃO/2025.
- A data dos pesos de 2026 bate com a planilha (10/04/2026).

### 12.2 Consequência para a decisão P4 (precisa voltar ao usuário)

**Nenhum dos 24 documentos imprime uma data de validade.** Os pesos não citam validade nenhuma. As balanças trazem "6 meses a partir da emissão" (laudos 2026) ou "etiqueta … validade: 6 meses" (relatórios 2025), enquanto o cadastro usa `PERIOD.` de 366 dias (A-1, A-2) e 153 dias (A-3, A-8). A decisão P4 ("validade impressa") não se sustenta com esses documentos.

**Proposta:** validade = **data da calibração do certificado + `PERIOD.` do cadastro** (opção b da P4), com a coluna `Validade` da biblioteca **opcional**, usada só quando o documento trouxer uma data explícita. O aviso de divergência continua: compara a data do último certificado com `ÚLTIMA CALIBRAÇÃO` da planilha. Também falta confirmar se "relatório" e "laudo de verificação" contam como "certificado" para a página. Recomendo que contem, com a coluna `Tipo de documento`.

### 12.3 Alternativas de automação

Todas reaproveitam a estrutura **área › tipo › ano** como pastas da biblioteca. Em todas, o BI calcula a validade como na seção 12.2 e lista os arquivos não associados no aviso.

| | Como funciona | O que a equipe faz ao subir | Ferramenta / licença | Esforço | Risco de erro | Resolve na amostra | Migração dos 24 antigos |
|---|---|---|---|---|---|---|---|
| **A. Nome padronizado + pastas** (sem IA) | O Power Query (`SharePoint.Files`, só a biblioteca) lê área e tipo pela pasta e, pelo nome `<código>_<AAAA-MM-DD>_<nº>.pdf` (ex. `A-1_2026-04-10_ISO-020-2026.pdf`; grupo de pesos `A1eA2_…`), o código da balança e a data. O código liga à balança por LOCALIZAÇÃO e aos pesos pelo grupo (OBSERVAÇÕES) dentro da área | Renomear o PDF antes de subir (cerca de 30 s) | Nenhuma além do M365 | Baixo (só M) | Médio: erro de digitação no nome vai para o aviso. Depende de o código da balança ser único na área e de o grupo de pesos estar em OBSERVAÇÕES (convenção frágil) | 24 de 24 depois de renomear | Renomear 24 arquivos (cerca de 30 min) |
| **B. Colunas obrigatórias na biblioteca** (seção 3b, ajustada) | Área e tipo vêm do **valor padrão por pasta** (configuração de colunas da biblioteca), sem digitar. A pessoa preenche Balança/grupo (escolha), Data da calibração, Nº do documento, Tipo e Laboratório. As marcações dos pesos vão em `TAGs` só quando o certificado não cobre o grupo inteiro. O BI lê com `SharePoint.Tables` | Preencher 4 ou 5 campos no painel de propriedades (cerca de 1 min) | Nenhuma além do M365 | Baixo a médio (colunas + M) | Baixo: escolha validada, datas validadas, campos obrigatórios | 24 de 24, incluindo os 2 digitalizados (a pessoa lê) | Grade "Editar no modo de exibição em grade" (cerca de 30 a 45 min) |
| **C. Power Automate + IA** (fluxo já proposto) | Ao criar o arquivo, o AI Builder ("Extrair informações de documentos" ou prompt GPT) lê o PDF e o fluxo grava as **mesmas colunas da B**, com `Status` = Identificado/Revisar e aviso no Teams. São 5 layouts diferentes na amostra, por isso um modelo de prompt funciona melhor que um modelo de formulário treinado | Só subir. Revisar quando o status for "Revisar" | Power Automate com conector **premium** (AI Builder) + créditos do AI Builder: **confirmar com a TI**. Arquivos digitalizados precisam de OCR | Médio a alto (fluxo, prompt, testes, manutenção quando o laboratório mudar o layout) | Médio: IA pode errar a data (há 3 ou 4 datas por documento); por isso precisa do Status | Cerca de 20 de 24 sem revisão (estimativa): balanças A-1/A-2/A-3 e os pesos com texto. A-8 (TAG divergente) e os 2 digitalizados vão para "Revisar" | Rodar o fluxo nos 24 (consome créditos) |
| **D. SharePoint Premium: preenchimento automático de colunas** | Na própria biblioteca, a coluna recebe um prompt ("extraia a data da calibração…") e o SharePoint preenche ao subir. Não há fluxo para manter | Só subir e revisar | SharePoint Premium / Microsoft Syntex **pago por uso** (assinatura Azure ligada ao tenant): **confirmar com a TI** se está habilitado | Baixo a médio (configuração na biblioteca) | Médio, como a C, e sem status de revisão nativo (exige uma coluna manual) | Parecido com a C (cerca de 20 de 24) | Reprocessar a biblioteca (cobrado por página; os relatórios têm 10 a 22 páginas) |

### 12.4 Recomendação

> **Decisões do usuário (02/12, rev. 3):** alternativa **B** escolhida (P3); validade **pendente** (P4, a recomendação abaixo continua sem decisão); relatório e laudo contam como certificado (P9); TAG da A-8 = `Z35-BL-001` (P10); "ordem interna" = nº interno da Contratada-C, só referência (P11). Os itens (i) a (iv) do fim desta seção estão resolvidos, exceto a validade (i) e a lista de escolha (iii), que fica para a Fase 2.

**Começar com a B**, montada de forma que C ou D possam assumir o preenchimento depois **sem mudar o BI**: as colunas são o contrato e quem as preenche pode mudar.

1. **Custo:** licença zero, 100% da amostra resolvida (incluindo os digitalizados) e cerca de 1 minuto por upload, numa rotina de poucos documentos por mês.
2. **Área e tipo de graça:** vêm das pastas que a equipe já usa, pelo valor padrão por pasta.
3. **Pesos sem digitar 16 marcações:** a escolha "Pesos da A1 / A1 e A2 / …" associa o grupo, e as marcações impressas servem de conferência.
4. **IA depois, se valer a pena:** C ou D (prompt preenchendo as mesmas colunas, com `Status` Revisar) só quando a TI confirmar licença e custo e o volume justificar. A amostra mostra 5 layouts, 2 digitalizados e nenhuma validade impressa, então a IA não elimina a revisão.
5. **Descarto a A como solução principal:** o nome não carrega a TAG eAM e o código A-x só é único dentro da área. Ela serve como plano de contingência se a biblioteca com colunas atrasar.

**Antes de seguir:**

- (i) O usuário confirma a mudança da P4 (validade = data + `PERIOD.`) e se relatório/laudo contam como certificado.
- (ii) Corrigir ou confirmar a TAG da A-8 (`Z35-BL-001` × `Z35-BL-012`).
- (iii) Definir a lista de escolha "Balança / grupo de pesos" por área. Esse é o trabalho do `especialista-dados`, a partir de LOCALIZAÇÃO e OBSERVAÇÕES, e precisa checar que o grupo está preenchido nas outras áreas.
- (iv) Confirmar se "ordem interna nº" é a WO do eAM. Se for, ela é uma chave útil para ligar ao `Fato_WO`.

## 13. Pipeline aprovado (03/12/2026)

| # | Etapa | Como funciona | Responsável / ferramenta | Pendência |
|---|---|---|---|---|
| 1 | **Entrada** | Só entra o PDF **já aprovado**, salvo em `Certificados/<Área>/<BALANÇAS ou PESOS-PADRÃO>/<Ano>/`. **A aprovação acontece antes da entrada** (decisão do usuário, 03/12): **sem aprovação de conteúdo na biblioteca** e **sem filtro de moderação no BI** (tudo o que está na pasta vale) | Equipe de calibração (upload) | Endereço real da biblioteca (P1) |
| 2 | **Cadastro** | Colunas obrigatórias (seção 3b, rev. 4). Área e tipo vêm do valor padrão da pasta. O ativo ou grupo de pesos é escolhido na lista **"Ativos de calibração"**, sincronizada da planilha de controle por **Power Automate diário** | Power Automate (conector padrão Excel Online + SharePoint, sem premium: **confirmar com a TI**) | O fluxo lê **Tabela do Excel**: as abas `BALANÇAS - GERAL`/`PESOS - GERAL` precisam virar Tabela (cuidado: o Power Query do BI lê as abas pelo nome; a Tabela não deve mudar cabeçalhos nem a posição dos dados, conferir a trava `ColunasObrigatorias`). **Alternativa:** lista mantida à mão |
| 3 | **Leitura no BI** | `SharePoint.Tables` (ApiVersion 15) na biblioteca: metadados + URL do arquivo (`WebUrl`), sem abrir o PDF. Mesmo login da planilha se ficar no mesmo site | `especialista-dados` | Testar com a biblioteca real |
| 4 | **Modelo** | `Fato_Certificado` (1 linha por documento: área, tipo de ativo, tipo de documento, nº, ordem interna Contratada-C, data da calibração, validade [P4], URL) + **ponte certificado → ativo** (o grupo de pesos expande para N pesos; marcações parciais filtram), ligada a `Hierarquia_Ativos` por `ChaveAtivo`. "Último" = maior `DataCalibracao` por ativo | `especialista-dados` (Fase 2) | Regra da validade (P4) |
| 5 | **Uso** | Página "Certificados de calibração" no App (P7) + **alerta semanal** (Teams ou e-mail) com os vencimentos dos próximos 30 dias | `especialista-relatorio` (protótipo) e Power Automate (alerta) | Canal do alerta (Teams × e-mail) e destinatários; o alerta depende da P4 |

**Estrutura local criada (03/12):** `certificados-sharepoint/Certificados/`, com área › BALANÇAS | PESOS-PADRÃO › ano. Os nomes de área são os da coluna ÁREA do cadastro:
- **Balanças:** ABC, AMBULATORIO, CALCINAÇÃO, ELETRODOS, LABORATORIO, LINGOTAMENTO, MOAGEM, PORTARIA, PORTO, RETROPORTO.
- **Pesos:** ABC, CALCINAÇÃO, ELETRODOS, LINGOTAMENTO, MOAGEM, PORTO, RETROPORTO.
- Pasta 2026 em todas. CALCINAÇÃO traz os arquivos de `basesorbit/` (contagem local: 25 arquivos).

**Notas:**
- **Nome da área:** como o nome da pasta vira o valor padrão de `Area`, ele precisa ser **igual** ao da coluna ÁREA (com acento, como em CALCINAÇÃO). Uma área nova no cadastro exige uma pasta nova e o valor padrão dela.
- **Alerta semanal:** pode sair do próprio BI (assinatura ou alerta do serviço) ou de um fluxo que lê a biblioteca. Isso fica para a Fase 6 (governança).
- **Sem moderação:** a responsabilidade pelo conteúdo é de quem sobe o arquivo. Por isso a permissão de edição na biblioteca fica só com a equipe de calibração (seção 3a).

## 11. Divisão do trabalho (depois do gate da Fase 1)

| Quem | O quê |
|---|---|
| `especialista-dados` | Consulta M da biblioteca: listagem só da pasta, metadados ou parse do nome conforme P3, URL do arquivo como `WebUrl`, sem ler o conteúdo do PDF; tabela de certificados (1 linha por certificado) e ponte certificado → ativo, se um certificado cobrir N TAGs, ligada a `Hierarquia_Ativos` por `ChaveAtivo`; medidas de último certificado, validade, situação (reusando as faixas da Visão Operacional), sem certificado e aviso de arquivos não associados; réplica em Python com números de referência; backup antes de mexer no `pbip-dual` |
| `especialista-relatorio` | Protótipo `prototipos/certificados/` (1600 × 900, dados reais ou de exemplo, design system EMPRESAX, rodapé nativo × Deneb) **para aprovação antes de qualquer visual**. Depois: página no gerador, item no menu lateral e cartão na Início, se aprovado, e linha no "Como usar" sobre o acesso à pasta |
| `especialista-governanca` | Grupo do App = grupo de leitura da biblioteca, licença e atualização agendada (com a TI) |
| `especialista-qa` | Teste com conta fora da equipe (link abre ou dá "acesso negado"), conferência dos números contra a réplica |

## Gate (checklist `checklists/discovery-checklist.md`), rev. 5 de 03/12, com o pipeline aprovado

- 🔴 Pergunta de negócio: **falta o ok final** do usuário na seção 1.
- 🔴 Público: **sim**.
- 🔴 KPIs com definição confirmada: **não**. Faltam a validade (P4) e o dono que valida as definições.
- 🔴 Fontes e acesso: **parcial**. A estrutura local está pronta. Falta o **endereço real da biblioteca** no SharePoint, com colunas, valores padrão por pasta e leitura "Todos da EMPRESAX". Falta também decidir a lista "Ativos de calibração": sincronizada (aba como Tabela + fluxo diário) ou manual.
- 🔴 RLS: **sim** (sem RLS; sem moderação no BI).
- 🔴 Brief revisado: **parcial**.

**Verdict: FAIL.** Pendências: validade (P4), dono dos KPIs, endereço da biblioteca, Tabela do Excel ou lista manual, canal do alerta, ok na seção 1.

### Gate anterior (rev. 3–4, 02/12), substituído pelo de cima

#### Gate (checklist `checklists/discovery-checklist.md`), rev. 3 de 02/12, após a análise dos PDFs e P9–P11

- 🔴 Pergunta de negócio: **falta o ok final** do usuário na seção 1.
- 🔴 Público: **sim** ("Todos da EMPRESAX"; licença com a governança).
- 🔴 KPIs com definição confirmada: **não**. Faltam a **regra da validade (P4, pendente)** e o **dono que valida** as definições.
- 🔴 Fontes e acesso: **não**. Falta a biblioteca criada com as colunas da rev. 4, os valores padrão por pasta, a leitura "Todos da EMPRESAX" e alguns documentos reais (sugestão: os 24 de CALCINAÇÃO).
- 🔴 RLS avaliada: **sim** (sem RLS).
- 🔴 Brief revisado com o usuário: **parcial**.

**Verdict: FAIL.** Pendências: validade (P4), dono dos KPIs, biblioteca criada e carregada, ok na seção 1. A lista de escolha "Balança / grupo de pesos" sai do cadastro na Fase 2 (`especialista-dados`).

### Gate anterior (rev. 2, 02/12), substituído pelo de cima

- 🔴 Pergunta de negócio: **confirmada em parte**. P4 e P6 fixaram o foco: a fábrica inteira consulta a validade do certificado e abre o PDF. Falta o usuário dar o ok final ao texto da seção 1.
- 🔴 Público: **sim**. "Todos da EMPRESAX" (P6). A licença é pendência da governança e não bloqueia a Fase 1.
- 🔴 KPIs com definição confirmada: **não**. As regras estão decididas (validade do certificado, escopo P5, último = maior `DataCalibracao`, aviso de divergência). Falta o **dono que valida as definições** e confirmar que valem as faixas da Visão Operacional.
- 🔴 Fontes e acesso: **não**. A biblioteca **ainda não existe**: falta criá-la com as colunas da seção 3b, a leitura para "Todos da EMPRESAX" e **1 certificado de exemplo**. Faltam também os **valores da coluna Laboratório**.
- 🔴 RLS avaliada: **sim** (sem RLS).
- 🔴 Brief revisado com o usuário: **parcial**.
- 🟡 Cadência: inferida. 🟡 Volume: estimado. 🟡 Licença: pendência da governança (P6).

**Verdict: FAIL.** Pendências: (1) dono que valida os KPIs; (2) valores da coluna Laboratório; (3) biblioteca criada, com permissão e 1 certificado de exemplo; (4) ok final na seção 1. Paralelo, sem bloquear a Fase 1: licença do App para toda a empresa (governança) e liberação do Deneb (P7 tem a alternativa nativa).

### Gate anterior (rev. 1, 02/12), substituído pelo de cima

- 🔴 Pergunta de negócio: **rascunho**. A seção 1 ainda precisa ser confirmada; P4 fixou o foco na validade do certificado.
- 🔴 Público: **parcial** (falta P6: grupo e quantidade).
- 🔴 KPIs com definição confirmada: **parcial**. Já estão definidos a fonte da validade (P4), o escopo (P5) e o "último" por `DataCalibracao`. Falta a validação pelo dono (P8) e confirmar as faixas da Visão Operacional.
- 🔴 Fontes e acesso: **parcial**. A fonte está decidida (P1/P3), mas a biblioteca **ainda não existe**. É preciso criá-la com as colunas da seção 3b e com a permissão da seção 3a.
- 🔴 RLS avaliada: **sim** (sem RLS; segurança pela permissão da biblioteca).
- 🔴 Brief revisado com o usuário: **parcial** (respostas incorporadas; falta revisão final).
- 🟡 Cadência: inferida. 🟡 Volume: estimado. 🟡 Licença: aberta (P6, com a TI).

**Verdict: FAIL.** Para fechar faltam P6, P8, a confirmação da seção 1 e a biblioteca criada com pelo menos um certificado de exemplo, para a Fase 2 testar a leitura dos metadados. P7 (menu e visuais) pode ser decidida no protótipo, na Fase 4.
