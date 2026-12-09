# Plano de publicação — {nome}

> Fase 7. Cada passo em produção é confirmado pelo usuário (Artigo VII).

## Confirmar com a TI

Mensagem pronta para enviar:

> Vamos publicar uma automação no Power Automate no ambiente {…}. Conectores: {…}. Dados: {…}; destinatários externos: {sim/não}. Precisamos confirmar: (1) a política de dados permite esses conectores juntos; (2) a licença do dono atende ao volume; (3) a conta das conexões é adequada ou deve ser conta de serviço; (4) as permissões na caixa compartilhada {…}.

| Pergunta | Resposta | Quem | Data |
|---|---|---|---|
| {…} | {…} | {…} | {…} |

## Antes

- [ ] Versão testada: `{commit}`, plano de testes em {link}
- [ ] Pacote de volta guardado em {…}
- [ ] Destinatários reais revisados por {dono}
- [ ] Envolvidos avisados

## Sequência

| # | Passo | Quem | Confirmado | Como voltar |
|---|---|---|---|---|
| 1 | Desligar a versão antiga | {…} | | Religar |
| 2 | Importar o pacote (ou solução gerenciada) | {…} | | Importar o anterior |
| 3 | Conferir conexões, coproprietário e destinatários | {…} | | — |
| 4 | Ligar o fluxo | {…} | | Desligar |
| 5 | Acompanhar a primeira execução | {…} | | Runbook |

## Critério para voltar atrás

{Ex.: mensagem para destinatário errado, ou divergência com a conferência independente → desligar e seguir o runbook.}

## Depois

- [ ] Primeira execução conferida contra a referência
- [ ] `runbook` publicado para quem opera
- [ ] `CLAUDE.md` e `pendencias.md` atualizados
