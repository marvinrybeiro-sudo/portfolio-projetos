# ADR-002 — Distribuição do design system EMPRESAX (PDF, SharePoint ou site)

**Data:** 23/10/2026
**Status:** Proposta. A parte que não depende da TI pode começar já. A parte da TI (Organization Assets Library e tema organizacional do Power BI) espera resposta.
**Decisor:** Usuário (responsável pelo design system e pelo projeto Central de Balanças)
**Pesquisa:** documentação Microsoft Learn / Suporte Microsoft consultada em 23/10/2026 (datas de atualização das páginas nas fontes)

## Contexto

O design system EMPRESAX (`design-system-empresax/`) é um documento HTML estático (index.html + estilos.css + script.js + img/, ~88 KB sem imagens, **sem dependência externa**: não carrega fonte, CDN nem `fetch`, abre offline) que imprime em A4. Em breve vira um kit: `tokens.json`, tema shadcn/ui em CSS, modelo PowerPoint `.potx`, modelo Word `.dotx`, tema Power BI `.json` e um PDF gerado do HTML. O documento está na **versão 0.1**, um rascunho que ainda precisa ser validado com a Comunicação EMPRESAX (pendências: master vetorial oficial, HEX/Pantone oficiais, fonte alternativa para Office/web).

O objetivo é que os colegas usem o kit **sempre** em slides, dashboards, documentos e `.pptx`. O ambiente é um tenant Microsoft 365 corporativo (SharePoint, Teams, Power BI). Pelo ADR-001, o tenant é da EmpresaX, e isso ainda está por confirmar. O usuário não é administrador, e o Node.js está bloqueado pela TI.

Duas perguntas: (1) em que formato o conteúdo chega ao colega (PDF, página ou site); (2) como os modelos Office e o tema do Power BI aparecem **dentro** dos aplicativos, sem o colega precisar procurar arquivos.

## Fatos da pesquisa (com fonte)

| # | Fato | Fonte |
|---|---|---|
| F1 | No SharePoint Online, o tratamento de arquivos no navegador é **Strict** e **não dá para mudar**: arquivos `.htm`/`.html` em bibliotecas **não abrem no navegador**, o SharePoint pede para baixar. O motivo é segurança (JavaScript num HTML poderia agir com as permissões de quem abre). O Page Viewer apontando para um HTML também pede download. | [Migration Assessment Scan: Browser File Handling](https://learn.microsoft.com/sharepointmigration/migration-assessment-scan-browser-file-handling) (atualizado em 08/04/2025) |
| F2 | O truque de renomear para `.aspx` não funciona em site com script personalizado bloqueado, que é o padrão em sites de comunicação, sites de equipe modernos e sites criados pelo usuário: `.aspx`, `.htc`, `.master` etc. **não podem ser carregados nem abertos**. Script personalizado só pode ser liberado por um **SharePoint Administrator**, e a liberação **volta para "bloqueado" em até 24 h**. Com script bloqueado, ficam indisponíveis as web parts Embed clássica, Content Editor e Script Editor. | [Allow or prevent custom scripts](https://learn.microsoft.com/sharepoint/allow-or-prevent-custom-script) (ms.date 03/02/2026) |
| F3 | A web part **Embed** só aceita iframes dos domínios permitidos em **HTML Field Security** (configuração do administrador do conjunto de sites). Não resolve o caso: um HTML hospedado no próprio SharePoint continua sendo servido como download (F1). | [Allow or restrict the ability to embed content](https://support.microsoft.com/en-US/sharepoint/sites-pages/allow-or-restrict-the-ability-to-embed-content-on-sharepoint-pages) |
| F4 | A web part **Visualizador de arquivos** (File viewer) mostra PDF, Word, Excel, PowerPoint e outros dentro da página moderna. Em página publicada, o colega pode abrir em nova janela e imprimir. Não precisa de administrador, basta editar a página. | [Usar a web part Arquivo e mídia](https://support.microsoft.com/en-US/SharePoint/sites-pages/use-the-file-and-media-web-part) |
| F5 | Página moderna tem a web part **Trecho de código** (Code snippet), que **exibe** código com realce (não executa). Serve para mostrar tokens CSS/JSON prontos para copiar. | [Usar a web part Trecho de código](https://support.microsoft.com/en-US/SharePoint/sites-pages/use-the-code-snippet-web-part) |
| F6 | A **Organization Assets Library** (OAL) é ativada pelo cmdlet `Add-SPOOrgAssetsLibrary`, executado por **pelo menos um SharePoint Administrator**. Os tipos são `ImageDocumentLibrary` (padrão: imagens no seletor "Sua organização" das páginas) e `OfficeTemplateLibrary` (modelos na aba da organização ao criar arquivo no Office). O cmdlet aceita também `OfficeFontLibrary` e `BrandKitLibrary`, e a combinação `"ImageDocumentLibrary,OfficeTemplateLibrary"`. | [Create an organization assets library](https://learn.microsoft.com/sharepoint/organization-assets-library) (ms.date 03/04/2026); [Add-SPOOrgAssetsLibrary](https://learn.microsoft.com/powershell/module/sharepoint-online/add-spoorgassetslibrary) (18/09/2025) |
| F7 | Limites da OAL: **até 30 bibliotecas por tenant, todas no mesmo site**. Só bibliotecas (não pastas). "Todos exceto usuários externos" precisa ser visitante. O nome exibido é o **nome da organização** (tenant). Formatos `.potx`, `.dotx`, `.xltx`. Funciona em Word/Excel/PowerPoint desktop (Microsoft 365 Apps **2002 ou posterior**) e no **PowerPoint na Web** (só com licença **E3/E5**, pela página inicial › Office Template Library). **Não existe em Word na Web nem Excel na Web.** Prazo: **até 24 h** para aparecer nos apps desktop ("de algumas horas a um dia", segundo o cmdlet). | idem F6 |
| F8 | Fontes da organização (`OfficeFontLibrary`) exigem **CDN público**: os arquivos de fonte e o catálogo ficam **acessíveis publicamente** a quem tiver a URL. A Microsoft recomenda **não usar** com fontes que tenham restrição de licença. | [Support for organization fonts in PowerPoint and Word](https://learn.microsoft.com/sharepoint/support-for-organization-fonts-in-powerpoint-for-the-web) |
| F9 | **Brand center** do SharePoint: **um por tenant**, ativado pelo **Administrador Global** no Centro de administração do Microsoft 365. Exige CDN público e usa a OAL por trás. Gerencia cores, fontes (pacotes de fontes do SharePoint) e imagens. | [SharePoint brand center](https://learn.microsoft.com/sharepoint/brand-center-overview) (atualizado em 31/07/2026) |
| F10 | **Brand kits** (PowerPoint / Microsoft 365 Copilot): kit com modelos, cores, fontes e logos, escolhido no painel do Copilot. Exige **licença Copilot**, e kits "oficiais" são definidos por gerentes de marca. | [Create and manage official Brand kits](https://support.microsoft.com/en-US/Microsoft-365-Copilot/create-and-manage-official-brand-kits-in-the-microsoft-365-copilot-app) (outubro de 2026) |
| F11 | **Temas organizacionais do Power BI**: ainda em **preview**. Só **administradores do tenant**, no portal de administração do Fabric, carregam o `.json`. O tema nasce **oculto** e precisa ser habilitado para a galeria. Depois aparece em "Temas organizacionais" no Desktop (Exibição › Temas) e também no serviço. Pode ser o tema padrão do Copilot. | [Use Organizational Themes (Preview)](https://learn.microsoft.com/power-bi/create-reports/desktop-organizational-themes) (ms.date 31/08/2026) |
| F12 | Sem administrador, qualquer autor importa o tema em **Exibição › Temas › Procurar temas** escolhendo o `.json`. O Power BI valida o arquivo na importação. | [Create custom report themes](https://learn.microsoft.com/power-bi/create-reports/report-themes-create-custom) |
| F13 | Página, lista ou biblioteca do SharePoint vira **guia num canal do Teams** (+ › SharePoint). É preciso ser **proprietário do site**. | [Add a SharePoint page, list, or library as a tab in Teams](https://support.microsoft.com/office/add-a-sharepoint-page-list-or-document-library-as-a-tab-in-teams-131edef1-455f-4c67-a8ce-efa2ebf25f0b) |
| F14 | GitHub Pages **privado** exige **GitHub Enterprise Cloud** e acesso de leitura ao repositório. Sem isso, o site é público na internet. | [Changing the visibility of your GitHub Pages site](https://docs.github.com/en/enterprise-cloud@latest/pages/getting-started-with-github-pages/changing-the-visibility-of-your-github-pages-site) |
| F15 | Azure Static Web Apps restrito ao tenant (Entra ID com registro próprio) exige o **plano Standard**, que é pago por app/mês. Também é preciso ter assinatura Azure e registro de aplicativo no Entra, coisas que normalmente só a TI faz. | [Custom authentication in Azure Static Web Apps](https://learn.microsoft.com/azure/static-web-apps/authentication-custom) |

### Suposições (não confirmadas: testar ou perguntar)

- **S1.** O tenant é **EmpresaX**, compartilhado com outras unidades. Se for, OAL, Brand center e tema organizacional do Power BI valem para **todos os usuários do tenant** (F7, F9, F11), e não só para quem é da EMPRESAX. A TI pode recusar, ou exigir que a biblioteca EMPRESAX fique no site de OAL que já existe (F7: todas no mesmo site).
- **S2.** O usuário consegue **criar um site de comunicação** (a criação de sites pelo usuário pode estar desligada) e compartilhar com um grupo amplo. Se não conseguir, usa um site em que já seja proprietário, por exemplo o do Teams CentralBalancasEmpX, ou pede o site à TI.
- **S3.** Sem administrador, o Word e o PowerPoint desktop podem mostrar os modelos na aba **Pessoal** se o colega sincronizar a pasta da biblioteca (OneDrive › Sincronizar ou "Adicionar atalho") e apontar **Arquivo › Opções › Salvar › Local padrão dos modelos pessoais** para essa pasta. A fonte são fóruns da comunidade, não documentação oficial: **testar** antes de recomendar.
- **S4.** A Helvetica (fonte do manual) é comercial. Os modelos Office usam **Arial**, como o design system já faz. Não carregar Helvetica em `OfficeFontLibrary` (F8).
- **S5.** O colega tem Microsoft 365 Apps atualizado (≥ 2002) e licença E3/E5 (F7). Confirmar com a TI.

## Opções avaliadas

| Opção | Esforço | Precisa de TI/admin? | Experiência do colega | Manutenção | Avaliação |
|---|---|---|---|---|---|
| A. HTML na biblioteca do SharePoint, aberto pelo link | Baixo | Não, mas **não funciona** | Clica e **baixa** um `.html` solto: sem CSS/imagens, quebrado (F1) | n/a | **Rejeitada** (F1) |
| B. HTML renomeado para `.aspx` / script personalizado / Embed clássica | Médio | **Sim** (SharePoint Admin), e a liberação **reverte em 24 h** (F2) | Instável | Alta (repetir a liberação) | **Rejeitada** (F2, F3): contraria a política de segurança e não se sustenta |
| C. Só PDF (e-mail / Teams) | Muito baixo | Não | Ótima para ler e imprimir offline; ruim para copiar HEX/tokens; vários PDFs antigos circulando | Cada versão = PDF novo, e as cópias antigas continuam por aí | **Parcial**: bom formato de leitura, ruim como fonte única |
| D. **Biblioteca SharePoint "Design System EMPRESAX" + página moderna** (texto e imagens nativos, PDF no Visualizador de arquivos, links de download, tokens em Trecho de código) | Médio (1 a 2 dias para montar) | **Não** (dono do site); só depende de poder criar o site (S2) | Um link só, sempre atual; lê no navegador, baixa o kit, copia tokens; vira guia no Teams (F13) | Baixa: trocar arquivo mantendo o nome preserva links e histórico de versões | **Escolhida como base** |
| E. **Organization Assets Library** (`OfficeTemplateLibrary` + `ImageDocumentLibrary`) | Baixo para o usuário; o comando é da TI | **Sim**: SharePoint Administrator, até 24 h (F6, F7) | Melhor experiência: o modelo aparece em Arquivo › Novo › aba da organização e o logo no seletor de imagens | Baixa: substituir o `.potx`/`.dotx` na biblioteca | **Escolhida, pedir à TI**; com impacto no tenant inteiro (S1) |
| F. Brand center / fontes da organização / Brand kits | Médio | **Sim**: Administrador Global, CDN público, licença Copilot para Brand kits (F8 a F10) | Bom no SharePoint e no PowerPoint com Copilot | Média | **Adiada**: um por tenant (decisão corporativa), fonte comercial (S4) |
| G. **Tema organizacional do Power BI** | Baixo; o upload é da TI | **Sim**: administrador do Fabric/tenant; **preview** (F11) | O tema aparece na galeria do Desktop e do serviço | Baixa | **Pedir à TI como opcional**; enquanto isso, `.json` na biblioteca + "Procurar temas" (F12) |
| H. Site externo (GitHub Pages / Azure Static Web Apps) | Alto | **Sim**: GitHub Enterprise Cloud (F14) ou assinatura Azure + Entra + plano pago (F15) | Site navegável de verdade | Média, com pipeline de publicação | **Rejeitada nesta versão**: público na internet se feito sem a TI, ou caro e burocrático com ela; o Node.js já foi bloqueado |
| I. Loop / Viva Connections / Viva Amplify | Médio | Viva depende de licença e de configuração da TI | Bom para divulgar, ruim como repositório de arquivos | Duplica o conteúdo | **Rejeitada como repositório**; pode servir para **anunciar** versões (opcional) |

## Decisão

1. **Fonte única = biblioteca SharePoint "Design System EMPRESAX"** num site de comunicação (ou num site em que o usuário seja proprietário), com permissão de **leitura** ampla e edição só para o usuário e a Comunicação. Guarda o kit completo: PDF, `.potx`, `.dotx`, tema Power BI `.json`, `tokens.json`, CSS shadcn, logos (PNG e SVG) e o **HTML completo em `.zip`**, que o colega extrai e abre offline no navegador (o HTML não depende de nada externo). O HTML continua sendo a **fonte de autoria**: o PDF é gerado a partir dele.
2. **Página moderna "Design System EMPRESAX"** como porta de entrada: resumo em texto e imagens nativos (cores com HEX, versões do logo, tipografia, escala), **PDF no Visualizador de arquivos** (F4), botões de download por público (slides, documentos, dashboards, web), tokens em **Trecho de código** (F5) e uma seção **Novidades** com a versão vigente. A página vira **guia no Teams** (F13) dos canais de interesse.
3. **PDF** é o formato de **leitura, impressão e e-mail**. Ele circula sempre com o **número da versão no nome e na capa**, e o texto aponta para a página como a referência atual. Por e-mail ou Teams vai o **link** da página, e não o anexo.
4. **Pedido à TI (opcional, não bloqueia a distribuição):** (a) OAL `OfficeTemplateLibrary` para `.potx`/`.dotx` e `ImageDocumentLibrary` para os logos; (b) tema organizacional do Power BI (preview). Os dois valem para o tenant inteiro (S1), e a TI decide. Enquanto isso, ficam o download na página, as instruções "Procurar temas" (F12) e a pasta sincronizada (S3, depois de testada).
5. **Não fazer:** liberar script personalizado, renomear para `.aspx`, carregar Helvetica em CDN público, hospedar fora do Microsoft 365.
6. **Só divulgar amplamente depois da validação com a Comunicação EMPRESAX.** A v0.1 é rascunho: publicar primeiro para um grupo piloto e chamar de **v1.0** a versão aprovada.

## Consequências

- O colega não navega no HTML dentro do SharePoint, e isso é uma limitação da plataforma (F1). A página moderna resume e o PDF mostra o documento inteiro. Quem quiser a versão interativa baixa o `.zip`.
- Haverá **duas apresentações** do mesmo conteúdo (página-resumo e PDF/HTML). Para não divergirem, a página **só resume e aponta**: regras detalhadas ficam no PDF/HTML. Cada versão nova regenera o PDF e atualiza "Novidades".
- Cópias antigas do PDF continuam circulando. A mitigação é a versão no nome e na capa e o aviso "versão atual em <link>".
- Se a TI ativar a OAL: os modelos passam a aparecer no Office do tenant em até 24 h, com o **nome da organização** do tenant (F7), não "EMPRESAX". Nomear os arquivos com "EMPRESAX" no início, por exemplo `EMPRESAX - Apresentação.potx`, para não confundir.
- Os modelos Office ficam fora do Word na Web (F7). Para documentos, o caminho é o desktop.
- Se a TI recusar o tema organizacional do Power BI, a importação manual (F12) resolve, mas depende de cada autor.

## Pendências para fechar a decisão

- [ ] Comunicação EMPRESAX valida o conteúdo (v0.1 → v1.0).
- [ ] Confirmar se o usuário pode criar site de comunicação (S2), ou pedir o site à TI.
- [ ] Testar a pasta sincronizada como "Local padrão dos modelos pessoais" (S3).
- [ ] TI responde sobre a OAL, o tema organizacional do Power BI e o escopo do tenant (S1, S5).

## Fontes

- Microsoft Learn: [Migration Assessment Scan — Browser File Handling](https://learn.microsoft.com/sharepointmigration/migration-assessment-scan-browser-file-handling)
- Microsoft Learn: [Allow or prevent custom scripts in SharePoint sites](https://learn.microsoft.com/sharepoint/allow-or-prevent-custom-script)
- Microsoft Learn: [Create an organization assets library](https://learn.microsoft.com/sharepoint/organization-assets-library)
- Microsoft Learn: [Add-SPOOrgAssetsLibrary](https://learn.microsoft.com/powershell/module/sharepoint-online/add-spoorgassetslibrary)
- Microsoft Learn: [Support for organization fonts in PowerPoint and Word](https://learn.microsoft.com/sharepoint/support-for-organization-fonts-in-powerpoint-for-the-web)
- Microsoft Learn: [SharePoint brand center](https://learn.microsoft.com/sharepoint/brand-center-overview)
- Microsoft Learn: [Use Organizational Themes (Preview) — Power BI](https://learn.microsoft.com/power-bi/create-reports/desktop-organizational-themes)
- Microsoft Learn: [Create custom report themes in Power BI](https://learn.microsoft.com/power-bi/create-reports/report-themes-create-custom)
- Microsoft Learn: [Custom authentication in Azure Static Web Apps](https://learn.microsoft.com/azure/static-web-apps/authentication-custom)
- Suporte Microsoft: [Allow or restrict the ability to embed content on SharePoint pages](https://support.microsoft.com/en-US/sharepoint/sites-pages/allow-or-restrict-the-ability-to-embed-content-on-sharepoint-pages)
- Suporte Microsoft: [Use the File and Media web part](https://support.microsoft.com/en-US/SharePoint/sites-pages/use-the-file-and-media-web-part)
- Suporte Microsoft: [Use the Code snippet web part](https://support.microsoft.com/en-US/SharePoint/sites-pages/use-the-code-snippet-web-part)
- Suporte Microsoft: [Add a SharePoint page, list, or document library as a tab in Teams](https://support.microsoft.com/office/add-a-sharepoint-page-list-or-document-library-as-a-tab-in-teams-131edef1-455f-4c67-a8ce-efa2ebf25f0b)
- Suporte Microsoft: [Create and manage official Brand kits](https://support.microsoft.com/en-US/Microsoft-365-Copilot/create-and-manage-official-brand-kits-in-the-microsoft-365-copilot-app)
- GitHub Docs: [Changing the visibility of your GitHub Pages site](https://docs.github.com/en/enterprise-cloud@latest/pages/getting-started-with-github-pages/changing-the-visibility-of-your-github-pages-site)
