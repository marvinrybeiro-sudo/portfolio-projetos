# Desenho da solução — Cobranca Andaimes Contratada-C

> Fase 2. Fato com fonte; suposição marcada para confirmar.

## Decisões

| Decisão | Escolha | Motivo | ADR |
|---|---|---|---|
| Nível de acesso (0/1/2) | {…} | {…} | |
| Em solução ou não | {…} | {…} | |
| Ambiente(s) | {…} | {…} | |
| Fluxo único ou filhos | {…} | {…} | |
| Conta dona das conexões | {…} | {…} | |

## Visão geral

```mermaid
flowchart LR
  G[Gatilho] --> L[Ler fontes] --> R[Aplicar regras] --> S[Saída]
  L -. falha .-> E[Aviso ao responsável]
```

## Conectores

| Conector | Operações | Tier | Licença ok? | DLP ok? | Limite relevante |
|---|---|---|---|---|---|
| {…} | {…} | {Standard/Premium} | {…} | {…} | {…} |

## Limites conferidos

| Limite | Valor do serviço | Nosso volume | Folga |
|---|---|---|---|
| Ações por fluxo | 500 | {…} | {…} |
| Itens em laço e paginação (perfil Low / demais) | 1.850 / 37.000 | {…} | {…} |
| Chamadas por conexão | {do conector} | {…} | {…} |

Perfil de desempenho do dono: {Low / Medium / High}.

## Tratamento de erro (Artigo II)

- Quem é avisado e por qual canal: {…}. O canal independe do conector que pode falhar? {…}
- O que dispara o Catch: {…}
- Como a execução termina: {Failed}
- Consulta vazia e dado inválido: {…}

## Reexecução (Artigo III)

- Efeitos que podem duplicar: {…}
- Estratégia: {log de envios / chave / só no runbook}
- Risco que permanece: {…}

## Continuidade (Artigo IX)

Coproprietário: {…} · Conta de serviço: {sim/não; motivo} · Fluxo de baixa frequência: {plano para desligamento automático}

## Riscos

| Risco | Probabilidade/impacto | Como tratar | Dono |
|---|---|---|---|
| {…} | {…} | {…} | {…} |
