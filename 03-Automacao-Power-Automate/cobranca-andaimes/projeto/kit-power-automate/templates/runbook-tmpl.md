# Runbook — {nome}

> Para quem opera a automação, sem precisar conhecer o fluxo por dentro.

## Em uma frase
{O que faz, quando e para quem.}

## Quem é quem

| Papel | Pessoa | Contato |
|---|---|---|
| Dono do processo | {…} | {…} |
| Substituto | {…} | {…} |
| Coproprietário do fluxo | {…} | {…} |
| Dono das conexões | {…} | {…} |

## Como saber que rodou
{Onde ver; o que é normal; quando estranhar.}

## Antes de cada execução
{Ex.: planilha atualizada até…, sem renomear colunas.}

## Se falhar

| Sintoma | Causa provável | O que fazer | Reenviar é seguro? |
|---|---|---|---|
| {aviso de falha} | {…} | {…} | {sim/não; por quê} |
| Conexão expirada | Senha trocada ou token vencido | Refazer a conexão | {…} |
| Ninguém recebeu e não houve falha | {…} | {…} | {…} |

## Reexecutar sem dano
{Passo a passo. Se reenviar duplica, diga aqui em destaque.}

## Parar em emergência
Abrir o fluxo → Desligar. Execuções em andamento: {como cancelar}.

## Limites operacionais

- O histórico de execuções fica disponível por 30 dias.
- O serviço desliga fluxos com 14 dias de falha contínua, e sem acionamento por 90 dias, salvo licença Premium/capacidade. {Como isso afeta este fluxo.}

## Mudanças

| Data | O quê | Quem | Versão |
|---|---|---|---|
