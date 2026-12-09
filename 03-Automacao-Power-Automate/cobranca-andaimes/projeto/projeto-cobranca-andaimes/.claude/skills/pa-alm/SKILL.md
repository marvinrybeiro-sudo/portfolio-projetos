---
name: pa-alm
description: Ciclo de vida de fluxos no Power Platform — pacote fora de solução, soluções, connection references, variáveis de ambiente, pac CLI, Pipelines, coproprietários e desligamento automático. Usar ao decidir solução, mover entre ambientes, publicar, versionar ou tratar continuidade.
---

# ALM

## Fora de solução ou em solução

| Critério | Fora de solução (pacote) | Em solução |
|---|---|---|
| Exige Dataverse | Não | Sim |
| Conexões | Diretas no fluxo | Connection references |
| Configuração por ambiente | Manual | Variáveis de ambiente |
| Mudança de proprietário no lugar | Não disponível | Disponível *(confirme no seu ambiente)* |
| Mover entre ambientes | Importação manual | `pac` ou Pipelines |
| Recomendação da Microsoft para ALM | — | Sim |

Pacote: **My flows > Export > Package (.zip)**; importar em **Import > Import Package (Legacy)**, escolhendo *Create as New* ou *Update*.
- Exportar exige ser dono ou coproprietário; importar exige Environment Maker no destino.
- Precisa de cookies de terceiros habilitados.
- Se o admin ligou **"Create in Dataverse solutions"**, pacotes com fluxos fora de solução não podem ser importados.

Fonte: https://learn.microsoft.com/power-automate/export-import-flow-non-solution

## pac CLI

Fonte: https://learn.microsoft.com/power-platform/developer/cli/reference/solution

```powershell
pac solution export --name MinhaSolucao --path saida\MinhaSolucao.zip
pac solution unpack --zipfile saida\MinhaSolucao.zip --folder src\MinhaSolucao
pac solution pack   --zipfile saida\MinhaSolucao.zip --folder src\MinhaSolucao
pac solution check  --path saida\MinhaSolucao.zip --outputDirectory relatorios --geo Brazil
pac solution import --path saida\MinhaSolucao.zip
```

`check` **envia a solução ao serviço Power Apps Checker**. `import` altera o ambiente: precisa de pedido explícito (Artigo VII). Confira o valor de `--geo` na referência.

## Conceitos

- **Connection reference:** componente de solução que aponta para uma conexão. Quem liga o fluxo precisa ser dono ou ter permissão em todas as conexões. Fluxos fora de solução usam conexões diretamente.
- **Variável de ambiente:** parâmetros que mudam entre ambientes. `$authentication` e `$connection` são nomes reservados. Atualizar um valor pode levar até uma hora.
- **Gerenciada ou não:** gerenciada nos ambientes que não são de desenvolvimento. Limite: 95 MB por solução.

## Pipelines

Fonte: https://learn.microsoft.com/power-platform/alm/pipelines

- Implanta soluções e configuração do destino (conexões, referências, variáveis).
- Destinos precisam ser Managed Environments; só solução gerenciada; uma por vez; mesmo tenant.
- Permite voltar para versão anterior, se a configuração estiver habilitada.

CI/CD: `microsoft/powerplatform-actions` (GitHub) e `microsoft/powerplatform-build-tools` (Azure DevOps).

## Continuidade

Fonte: https://learn.microsoft.com/power-automate/create-team-flows

- Coproprietário: vê histórico, edita, adiciona ou remove donos (não o criador) e pode excluir.
- Pode ser grupo; lista do SharePoint, se o fluxo usa SharePoint.
- Conexão compartilhada só pode ser usada no fluxo onde foi criada.
- Se o dono sai da organização, o fluxo volta ao perfil Low.

## Desligamento automático

Fonte: https://learn.microsoft.com/power-automate/limits-and-config

- 14 dias falhando continuamente, ou sob throttling constante.
- 90 dias sem acionamento (avisos 30 dias antes), salvo licença Premium/capacidade.
- Histórico de execuções: 30 dias.

## DLP

Fonte: https://learn.microsoft.com/power-platform/admin/wp-data-loss-prevention

Política pode impedir salvar o fluxo ou fazê-lo falhar em execução. A aplicação costuma levar até uma hora; no extremo, 24 horas. Confirme com a TI.
