# Certificados de calibração — montagem no SharePoint (pasta dentro de Documentos)

Decisão do usuário (03/12/2026): os certificados ficam numa **pasta dentro da biblioteca Documentos** do site TIMEPLAN, sem biblioteca própria.

- Site: `https://contoso.sharepoint.com/teams/TIMEPLAN`
- Biblioteca: **Documentos** (`Shared Documents`)
- Pasta: `PC&S REF/02. Planejamento/Ações de melhoria  planejamento/Calibração de balança/Certificados`
  (atenção: o nome "Ações de melhoria  planejamento" tem **dois espaços**)

Consequências desta escolha:
- As colunas criadas valem para a biblioteca Documentos inteira. Elas **não aparecem** para ninguém enquanto não forem colocadas no modo de exibição padrão, por isso não devem entrar em "Todos os documentos".
- As colunas são **opcionais**. Quando um certificado fica sem a TAG ou sem a data, o Power BI mostra o problema numa lista "Arquivos para completar".
- Área e tipo (BALANÇAS / PESOS-PADRÃO) **não são colunas**. O Power BI lê os dois do caminho da pasta, então quem sobe o arquivo não precisa preencher.

---

## 1. Conferir a permissão

1. Abra a pasta **Certificados** no navegador.
2. Clique na engrenagem (canto superior direito) e procure **Configurações da biblioteca**. Também serve **+ Adicionar coluna**, no fim dos cabeçalhos da lista.
   - **Se aparecer:** siga para o passo 2.
   - **Se não aparecer:** peça ao proprietário do site TIMEPLAN a permissão **Editar** na biblioteca Documentos, ou peça que ele crie as colunas do passo 2.

## 2. Criar as colunas (uma vez)

Crie cada coluna (decisão de 04/12: só TAGs, DataCalibracao, NumeroCertificado, TipoDocumento e Observacao; **sem** coluna Validade — calculada no Power BI — e **sem** Ordem interna Contratada-C; nomes sem acento, sem renomear) em **+ Adicionar coluna**. Digite o nome **sem acento** primeiro, salve e só depois renomeie para o nome com acento: assim o nome interno, que o Power BI usa, fica limpo.

| Nome interno (criar assim) | Renomear para | Tipo | Observação |
|---|---|---|---|
| `TAGs` | TAGs | Várias linhas de texto (texto simples) | TAG da balança ou dos pesos, separadas por `;`. Ex.: `Z16-BL-011` ou `PP-001; PP-002` |
| `DataCalibracao` | Data da calibração | Data (sem hora) | A data impressa no certificado |
| `NumeroCertificado` | Nº do certificado | Uma linha de texto | Ex.: `RS 5272333`, `LAUDO 001/2026` |
| `TipoDocumento` | Tipo de documento | Escolha | Certificado · Relatório · Laudo de verificação (padrão: Certificado) |
| `Observacao` | Observação | Várias linhas de texto | Opcional |

Ao criar cada coluna, **desmarque "Adicionar a todos os tipos de conteúdo" / "Mostrar no modo de exibição padrão"** quando a opção aparecer.

> **Lista de escolha dos ativos (fase seguinte):** nesta primeira versão a TAG é digitada. Depois a coluna pode virar uma *pesquisa* (lookup) numa lista "Ativos de calibração", alimentada pela planilha de controle. Isso evita erros de digitação, mas exige criar a lista; fica para depois que a primeira carga funcionar.

## 3. Criar um modo de exibição "Certificados"

1. Dentro da pasta Certificados, abra **Todos os documentos ▾** e escolha **Salvar modo de exibição como**.
2. Dê o nome **Certificados** e marque **público**, para que todos vejam.
3. Em **Editar modo de exibição atual**, mostre as colunas: Nome, TAGs, Data da calibração, Nº do certificado, Tipo de documento, Validade, Modificado por.
4. Em **Pastas**, mantenha "Mostrar itens dentro das pastas" e ordene por **Data da calibração**, decrescente.

O modo de exibição **padrão** da biblioteca continua sendo "Todos os documentos", sem as colunas novas: o resto do site não vê nada diferente.

## 4. Subir os arquivos

1. Copie as pastas de `certificados-sharepoint/Certificados/` (área › BALANÇAS | PESOS-PADRÃO › ano) para dentro de **Certificados**.
2. Abra o modo **Certificados**, clique em **Editar no modo de exibição de grade** e preencha TAGs, Data da calibração, Nº e Tipo, linha por linha, como numa planilha.
3. Para CALCINAÇÃO (25 PDFs) há uma tabela de preenchimento sugerida, gerada pela análise dos PDFs. Ela pode ser colada no modo grade.

**Regra para os próximos certificados:** o arquivo vai para `área › tipo › ano` e as quatro colunas (TAGs, data, nº, tipo) são preenchidas na hora. A aprovação acontece **antes**: só entram na pasta certificados já aprovados.

## 5. Permissão de leitura para toda a EMPRESAX

Hoje só quem tem acesso ao TIMEPLAN abre os PDFs. Para que toda a fábrica abra o PDF pelo link do Power BI:

1. Na pasta **Certificados**, abra **⋯ › Gerenciar acesso › Avançado**.
2. Escolha **Parar de herdar permissões**. A pasta passa a ter permissões próprias; as pastas acima não mudam.
3. Em **Conceder permissões**, adicione **"Todos exceto usuários externos"** com nível **Leitura** e desmarque o envio de e-mail.
4. Mantenha o grupo de edição da equipe de calibração com **Editar**.

Se a política da EmpresaX bloquear "Todos exceto usuários externos", use o grupo do Microsoft 365 / AD que a TI indicar para o público do App. Isso fica registrado como pendência da governança.

Quem não tem acesso ao site **não navega** até a pasta, mas **abre o arquivo pelo link direto** (o link que o Power BI mostra).

## 6. O que acontece no Power BI (feito pelo agente de dados depois dos passos 2–4)

- Uma consulta lê a pasta **Certificados** do site TIMEPLAN: nome, caminho, link do PDF e as colunas acima. Os PDFs não são abertos.
- **Área** e **tipo** saem do caminho; **ano**, da pasta.
- Cada TAG da coluna vira uma linha ligada ao ativo do cadastro. Um grupo de pesos se expande nos pesos do cadastro.
- O último certificado de cada ativo é o de maior Data da calibração.
- Arquivos sem TAG ou sem data, e TAGs que não existem no cadastro, vão para a lista "Arquivos para completar".
- É um site diferente do da planilha de controle (CentralBalancasEmpX), então o Power BI pede **login uma vez**: Conta organizacional, mesma conta.
- **Cuidado técnico:** a biblioteca Documentos do TIMEPLAN pode ter mais de 5.000 arquivos. A consulta precisa ler **só a pasta Certificados**; a biblioteca inteira, filtrada depois, fica lenta ou bate no limite do SharePoint.
