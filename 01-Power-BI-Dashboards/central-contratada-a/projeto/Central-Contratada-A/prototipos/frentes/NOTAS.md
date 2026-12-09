# Protótipo — Troca de tubos, Hidrojato e SOI (esqueleto, v1, 29/11/2026)

Abrir `index.html?frente=tt` (ou `hj`, `soi`). Dados: `../_comum/dados.js`. Estado: **aguardando aprovação**.

As abas de execução (Troca de Tubos, Hidrojato, SOI e Hist_*) estão **vazias** na cópia local. Real nesta página: saldo/consumo das OCs (Hist_Medicao), objetivo de 1.300 tubos/mês (Metas), fechamentos. Nenhum número de execução foi inventado: cada lugar mostra "aguardando o primeiro fechamento" e quem lança.

## Mesma anatomia de Tanques e Vasos
Faixa: Saldo das OCs · indicador próprio · Prazo (A2) · PAS (SOI: não tem). Corpo: indicador por fechamento (esquerda) · detalhe por tag/equipamento (direita acima) · termos das justificativas (direita abaixo, mesma spec de TV).

- **TT:** tubos por fechamento × linha do objetivo 1.300 (total TT-MON, A1); tubos por tag agrupados por área.
- **HJ:** pequenos múltiplos com o mesmo eixo (HH Contratada-A × h-máquina CONTRATADA-B, não se somam); disponibilidade por equipamento 0–100%, sem meta.
- **SOI:** HH realizadas por fechamento; saldo em HH depende das HH contratadas (A3).

## Cortado
Medição mensal em gráfico (está na Visão geral), soma HH + h-máquina.

## Perguntas
1. Esqueleto aprovado? (Desenho final de cada gráfico: novo protótipo rápido com o 1º fechamento real.) 2. A1. 3. HJ-MON: só horas, sem disponibilidade? 4. A2. 5. A3.
