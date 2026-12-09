# História: Cobrança Automatizada de Andaimes (Power Automate + escopo de app Kaizen)

> Redesenho do fluxo mensal do Power Automate que cobra dos gerentes da EMPRESAX a decisão de desmontar ou manter os andaimes alugados da contratada Contratada-C, com envio filtrado pela coordenação, proteção contra envio duplicado, falha visível e relatório ao dono, além do escopo de um app Power Apps para registrar a decisão de cada gerente.

O contexto completo está no [README.md](README.md): problema, solução, stack e como apresentar o projeto.

- **Período:** projeto iniciado em 09/11/2026; decisões, prévia, construção e revisão da v2 em 09/11/2026; melhoria "relatório de envio" no fluxo atual em 10/11/2026; escopo do Kaizen v0.2 de 09/11/2026
- **Status:** em andamento. Fluxos v2 (`v2-envio` e `v2-lembrete`) construídos (pacotes v3), com 0 ERRO no linter; o gate da Fase 5 ainda não fechou porque faltam o aceite dos AVISOs pelo dono, o repositório Git e a importação em modo teste (`qualidade/relatorios/2026-11-09-revisao-v2.md`, Rodada 2). Fases 6 a 8 (testes no serviço, publicação, operação) pendentes. App Kaizen: escopo em rascunho e protótipo HTML.

## Rotina
Ao fim de cada sessão de trabalho neste projeto, registre abaixo uma entrada, com a mais recente no topo. Também acrescente uma linha na seção "Histórico de sessões" do Wiki de Lições no claude.ai, para que o wiki continue sendo alimentado.

Modelo:
```
### AAAA-MM-DD: <título curto>
- O que foi feito:
- Decisões (e por quê):
- Problemas e como foram resolvidos:
- Próximo passo:
```

## Histórico

### 2026-12-08: Entrada no portfólio
- **O que foi feito:** projeto organizado no portfólio, documentado no README e anonimizado para publicação. Os dados reais foram trocados por dados fictícios gerados por script; os binários (.pbix, .msapp, .pptx) não foram publicados.
- **Decisões:** manter os frameworks, os agentes e as skills usados no projeto, para mostrar o método de trabalho com IA.
- **Próximo passo:** publicar no GitHub e completar no README os resultados medidos (ganho de tempo e de custo).
