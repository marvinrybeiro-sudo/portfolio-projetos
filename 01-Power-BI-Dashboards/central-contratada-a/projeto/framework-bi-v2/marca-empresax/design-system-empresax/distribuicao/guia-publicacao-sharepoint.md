# Guia — publicar o design system EMPRESAX no SharePoint

Decisão e fontes: `decisoes/ADR-002-distribuicao-design-system.md`. Escrito em 23/10/2026.

Resumo: uma **biblioteca** guarda o kit e uma **página moderna** é a porta de entrada (PDF no visualizador, downloads e tokens). O HTML vai em `.zip` para quem quiser a versão completa. Nada disso precisa de administrador. A TI só entra para pôr os modelos dentro do PowerPoint/Word e o tema dentro do Power BI (seção 6).

> Por que não publicar o `index.html` direto: o SharePoint Online **baixa** arquivos `.html` em vez de abri-los, e isso não é configurável. Renomear para `.aspx` é bloqueado (ADR-002, F1 e F2).

> Antes de divulgar para todos: validar com a Comunicação EMPRESAX (a v0.3 ainda depende da aprovação dela). Publique primeiro para um grupo piloto.

---

## 1. Preparar os arquivos (no seu computador)

1. **Gerar o kit:** rodar `kit/gerar_kit.py` (instruções no topo do script). Ele grava em `design-system-empresax/kit/` o PDF (`Design-System-EMPRESAX-vX.Y.pdf`, A4), o HTML completo em `.zip` (`Design-System-EMPRESAX-vX.Y-site.zip`, abre offline depois de extraído), o kit em `.zip` e os modelos já salvos como **modelo** (`.potx`, `.dotx`), com Arial, porque a Helvetica é comercial (ADR-002, S4).
2. A versão vem da capa do `index.html`: trocar lá antes de gerar (hoje v0.3; v1.0 só depois da aprovação da Comunicação).
3. Conferir o PDF e abrir o `.potx`/`.dotx` uma vez no Office antes de subir.
4. Escolher uma **imagem de capa** 1200 × 675 px (PNG), por exemplo a assinatura colorida sobre fundo claro, para a página e para a miniatura da biblioteca da organização.

## 2. Criar o site (sem admin)

1. Em **sharepoint.com** › **+ Criar site** › **Site de comunicação** › modelo **Em branco** (ou **Tópico**).
2. Nome: **Design System EMPRESAX**. Endereço curto: `/sites/DesignSystemEMPRESAX`. Idioma: Português (Brasil).
   - Se a opção "Criar site" não aparecer, a criação pelo usuário está desligada no tenant. Duas saídas: (a) usar um site em que você já seja proprietário (ex.: o do Teams CentralBalancasEmpX), criando nele a biblioteca e a página; ou (b) pedir o site à TI (o e-mail da seção 6 já inclui o pedido).
3. **Permissões** (engrenagem › Permissões do site):
   - **Proprietários:** você + 1 pessoa da Comunicação (nunca um só dono).
   - **Membros (editar):** só quem mantém o kit.
   - **Visitantes (ler):** o público. Use o grupo de e-mail/segurança da EMPRESAX, se existir, ou "Todos exceto usuários externos", se a política do tenant permitir. Se o tenant for compartilhado com outras unidades (EmpresaX), prefira o grupo EMPRESAX.

## 3. Criar a biblioteca e as pastas

1. No site › **+ Novo** › **Biblioteca de documentos** › nome **Kit** (curto e sem espaço: a URL fica limpa). Depois, em Configurações › Nome e descrição, o nome de exibição pode virar "Design System EMPRESAX".
2. Configurações da biblioteca › **Configurações de controle de versão**: confirmar **Criar versões principais** ligado (é o padrão). Com isso, substituir um arquivo de mesmo nome guarda o histórico, e os links não quebram.
3. Estrutura sugerida:

```
Kit (Design System EMPRESAX)
├── 01 Leia primeiro
│   ├── Design-System-EMPRESAX-v1.0.pdf          ← versão atual (só uma aqui)
│   └── Novidades.docx (opcional; ou só na página)
├── 02 Apresentações (PowerPoint)
│   └── EMPRESAX-apresentacao.potx  (+ EMPRESAX-apresentacao-exemplo.pptx)
├── 03 Documentos (Word)
│   └── EMPRESAX-documento.dotx  (+ EMPRESAX-documento-exemplo.docx)
├── 04 Power BI
│   ├── EMPRESAX-powerbi-tema.json
│   └── Como aplicar o tema.pdf (1 página, passos da seção 7)
├── 05 Logos
│   ├── PNG  (empresax-assinatura-cor.png, -negativa, -pb, empresax-nome-*.png)
│   └── SVG  (mesmos nomes)
├── 06 Web e código
│   ├── tokens.json
│   ├── empresax.css + empresax-tailwind-v3.css + registry/empresax-theme.json (pasta shadcn/)
│   └── Design-System-EMPRESAX-v1.0-site.zip
└── _Versões anteriores
    └── Design-System-EMPRESAX-v0.9.pdf …
```

4. Carregar os arquivos (arrastar para cada pasta). Os SVG podem não ter pré-visualização no navegador. Por isso existem também os PNG.

## 4. Montar a página

1. No site › **+ Novo** › **Página** › modelo **Em branco** › título **Design System EMPRESAX**.
2. Seções, de cima para baixo (todas as web parts são nativas):
   1. **Título** com a imagem de capa e uma linha: "Marca, cor, tipografia e componentes para slides, documentos e dashboards. Versão atual: v1.0 (mês/ano)."
   2. **Texto + Imagem** (3 colunas): **Cores** (amostras como imagem + HEX em texto), **Logos** (qual versão usar em fundo claro/escuro), **Tipografia** (Arial no Office; escala 14/16/20/40 px nos dashboards).
   3. **Links rápidos** (layout "Botão") com os downloads por público: *Vou fazer slides* → `.potx` · *Vou escrever um documento* → `.dotx` · *Vou fazer um dashboard* → tema `.json` · *Preciso do logo* → pasta 05 · *Sou de web/dev* → pasta 06 · *Versão completa (HTML)* → `.zip`.
   4. **Visualizador de arquivos** apontando para o PDF da pasta 01 (o colega lê, amplia e imprime sem baixar).
   5. **Trecho de código** (linguagem CSS) com as variáveis principais (`--azul-empresax`, neutros, status). Uma segunda instância com o `tokens.json` resumido. A web part só exibe o texto: dá para copiar, mas não executa.
   6. **Texto — Novidades** (ver seção 8) e **Contato**: "Dúvidas ou pedidos: <seu nome / canal do Teams>".
3. **Publicar**. Opcional: na lista Páginas do site › … › **Tornar esta a página inicial**.
4. Teste com uma conta de visitante: peça a um colega do piloto para abrir o link, baixar o `.potx` e ler o PDF.

## 5. Divulgar

1. **Guia no Teams:** no canal de interesse › **+** › **SharePoint** › escolher a página. Você precisa ser proprietário do site.
2. **Mensagem curta** (e-mail ou post no Teams). Mande o **link da página**, não anexos:

> Assunto: Design system EMPRESAX v1.0, onde pegar modelos, logos e cores
>
> Pessoal, publiquei o design system EMPRESAX (validado com a Comunicação): modelos de PowerPoint e Word, logos, cores e o tema do Power BI, tudo num lugar só: <link da página>.
> Usem sempre os arquivos dessa página. Ela é atualizada a cada versão, e os PDFs que circularem por e-mail podem estar desatualizados.

## 6. O que pedir à TI (opcional; não bloqueia nada acima)

Antes de enviar, crie no site **duas bibliotecas próprias** (a OAL só aceita bibliotecas, não pastas): **ModelosOffice** (`.potx` e `.dotx`) e **LogosEMPRESAX** (PNG), com a imagem de capa `empresax-capa.png` nas duas, porque a miniatura precisa estar no mesmo site. Elas espelham as pastas 02, 03 e 05 do Kit. A cada versão, atualize as duas.

**E-mail pronto** (troque `<tenant>` e os nomes do site):

> Assunto: Pedido: modelos Office e tema Power BI EMPRESAX como recursos da organização
>
> Olá, equipe de TI,
>
> Mantenho o design system EMPRESAX (modelos PowerPoint/Word, logos e tema do Power BI) no site https://<tenant>.sharepoint.com/sites/DesignSystemEMPRESAX. Para que os colegas encontrem os modelos direto em Arquivo › Novo, peço, se a política permitir:
>
> **1. Organization Assets Library (SharePoint Administrator)**. Primeiro, conferir se já existe OAL no tenant, porque todas as bibliotecas precisam estar no mesmo site (limite de 30):
> ```powershell
> Connect-SPOService -Url https://<tenant>contoso.sharepoint.com
> Get-SPOOrgAssetsLibrary
> ```
> Se não houver (ou se for possível usar este site):
> ```powershell
> Add-SPOOrgAssetsLibrary -LibraryUrl "https://<tenant>.sharepoint.com/sites/DesignSystemEMPRESAX/ModelosOffice" -ThumbnailUrl "https://<tenant>.sharepoint.com/sites/DesignSystemEMPRESAX/ModelosOffice/empresax-capa.png" -OrgAssetType OfficeTemplateLibrary
> Add-SPOOrgAssetsLibrary -LibraryUrl "https://<tenant>.sharepoint.com/sites/DesignSystemEMPRESAX/LogosEMPRESAX" -ThumbnailUrl "https://<tenant>.sharepoint.com/sites/DesignSystemEMPRESAX/LogosEMPRESAX/empresax-capa.png" -OrgAssetType ImageDocumentLibrary
> ```
> O tipo de CDN fica a critério de vocês. A documentação diz que o padrão é privado e que a CDN privada configurada manualmente está sendo descontinuada. Se já existir OAL em outro site, posso mover as duas bibliotecas para lá, se me derem permissão de membro.
> Requisitos (Microsoft Learn): "Todos exceto usuários externos" como visitante do site, Microsoft 365 Apps 2002 ou posterior e até 24 h para aparecer. No PowerPoint na Web, só com licença E3/E5.
>
> **2. Tema organizacional do Power BI (preview, administrador do Fabric)**. Em Portal de administração › Temas organizacionais (preview) › + Adicionar tema › carregar `EMPRESAX-powerbi-tema.json` (anexo) › habilitar para a galeria de temas.
>
> **3.** Se não for possível criar site de comunicação pelo usuário: criar o site "Design System EMPRESAX" com o meu usuário como proprietário.
>
> Observação: se o tenant for compartilhado com outras unidades, os itens 1 e 2 aparecem para todos os usuários do tenant. Se isso não for aceitável, seguimos só com o site (já funciona sem esses itens).
>
> Referências: https://learn.microsoft.com/sharepoint/organization-assets-library · https://learn.microsoft.com/powershell/module/sharepoint-online/add-spoorgassetslibrary · https://learn.microsoft.com/power-bi/create-reports/desktop-organizational-themes
>
> Obrigado!

**Não pedir:** liberação de script personalizado, renomear HTML para `.aspx`, fontes da organização com Helvetica (CDN público, licença comercial) ou Brand center (um por tenant, decisão corporativa). Motivos no ADR-002.

## 7. Instruções para os colegas (vão na página e no PDF de 1 página)

- **Power BI (sem tema organizacional):** baixar `EMPRESAX-powerbi-tema.json` › Power BI Desktop › **Exibição › Temas › Procurar temas** › escolher o arquivo. Se a TI publicar o tema organizacional, ele aparece em **Exibição › Temas › Temas organizacionais**.
- **PowerPoint/Word (sem OAL):** baixar o `.potx`/`.dotx` e dar duplo clique. Isso abre um arquivo **novo** baseado no modelo, sem alterar o modelo. Com a OAL ativa: **Arquivo › Novo** › aba com o nome da organização.
- **A testar antes de divulgar** (fonte: fóruns, não documentação oficial): sincronizar a pasta do Kit (OneDrive › **Adicionar atalho a Meus arquivos** ou **Sincronizar**) e apontar **Arquivo › Opções › Salvar › Local padrão dos modelos pessoais** para a pasta sincronizada. Os modelos aparecem em Arquivo › Novo › **Pessoal** e se atualizam sozinhos.

## 8. Convenção de versões e "Novidades"

- **Número:** `vMAIOR.MENOR`.
  - **MAIOR** sobe quando muda algo que obriga refazer peças: cor da marca, logo, regra de uso, estrutura do modelo. A v1.0 é a primeira versão aprovada pela Comunicação.
  - **MENOR** sobe para acréscimos e correções compatíveis: novo componente, novo exemplo, texto corrigido.
- **Onde aparece:** no **nome do PDF e do ZIP** (`Design-System-EMPRESAX-v1.1.pdf`), na **capa/rodapé** do HTML e do PDF ("Versão 1.1 · nov/2026 · versão atual em <link>"), no topo da página e nas propriedades dos modelos (Arquivo › Informações › Título/Comentários).
- **Nomes fixos** (sem versão) para `.potx`, `.dotx`, `.json` e `tokens.json`: são substituídos no lugar, com o histórico de versões da biblioteca guardando o anterior, e assim os links e a OAL continuam valendo. No tema do Power BI, ponha a versão no campo `"name"` (ex.: `"EMPRESAX v1.1"`) para o autor saber qual aplicou.
- **A cada versão:** (1) gerar o PDF e o ZIP novos; (2) mover os anteriores para `_Versões anteriores`; (3) substituir modelos e tema (mesmo nome) no Kit e, se houver, em ModelosOffice/LogosEMPRESAX; (4) atualizar na página os links do Visualizador de arquivos e dos Links rápidos (eles apontam para o arquivo, e o nome do PDF mudou); (5) acrescentar uma entrada em Novidades; (6) avisar no Teams só quando a versão MAIOR subir.
- **Formato de "Novidades"** (mais recente no topo, 3 a 5 linhas por versão):

```
v1.1 — 15/11/2026
• Novo: modelo Word A4 retrato.
• Ajuste: cinza de texto secundário #566978 (contraste 4,5:1).
• Sem impacto em peças já feitas.

v1.0 — 01/11/2026
• Primeira versão aprovada pela Comunicação EMPRESAX.
```
