# Protótipo: página Certificados

Abrir `index.html` no navegador (1600 × 900, escala para a janela). Dados reais: `python -I prototipos/certificados/gera_dados.py` gera `dados.js` a partir da réplica do modelo (`_backup/2026-12-04-certificados-period/preparado/`), da pasta local de certificados, da aba Colar (rotas) e do cadastro; referência 04/12/2026. Nada foi gravado no Power BI.

Para testar: clicar nos cartões, filtros, busca por TAG, cabeçalhos (ordenar), ícone de PDF, "211 ativos com planilha ≠ certificado" e o botão "Coluna Planilha". Parâmetros de URL: `?sit=Vencido`, `?dif=1`, `?pdf=1`, `?destacar=1`.

## Decisões de 04/12 aplicadas

1. Menu: Certificados vem antes de Como usar (`lateral.js`; no gerador, ao implementar: inserir antes de AJUDA em `MENU` e em `gerar_fundos.py`).
2. Base = Visão Operacional: situação por PRÓX. CALIBRAÇÃO da planilha (Vencida / Vence em breve até 30 dias / Em dia, mesmas cores). O certificado aparece como documento; selo **Pendente** quando o último PDF é anterior à ÚLT. CALIBRAÇÃO da planilha (filtro na faixa Conferência, dica explicativa). Validade por PERIOD. e botão "Coluna Planilha" saíram.
3. Pesos por rota: 57 balanças + 35 rotas = 92 linhas. 4. Lista nativa, colunas simples. 5. Selo "Vence em breve".

Referência 04/12/2026: balanças 1 vencida · 1 vence em breve · 55 em dia; pesos 0 · 24 · 302; 212 ativos (29 itens) com certificado pendente; 0 arquivos para completar; 8 TAGs fora do cadastro. Parâmetros de URL: `?sit=Vencida`, `?pend=1`, `?pdf=1`, `?destacar=1`.
