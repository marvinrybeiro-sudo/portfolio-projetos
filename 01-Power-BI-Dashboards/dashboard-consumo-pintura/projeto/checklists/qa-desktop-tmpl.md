# Roteiro de validação no Power BI Desktop — Dashboard Consumo Pintura — {data}

> Modelo: copie para `qualidade/relatorios/<data>-desktop.md` e marque o que foi conferido. Use depois de cada etapa que mexe no modelo ou nos visuais (os itens "validar no Desktop" vêm do `CLAUDE.md` e de `pendencias.md`). Marque ✅ / ⚠️ (com observação) / ❌.

## 0. Preparação
- [ ] Desktop fechado antes de rodar qualquer gerador; abrir o `.pbip` sem aviso de erro nem de campo ausente.
- [ ] Tema aplicado (Exibir › Temas) e cores conferidas.
- [ ] Zoom 100% / Exibir › Tamanho real (a marca com a largura mínima definida no design system).

## 1. Carga e modelo
- [ ] Página Inicial › **Atualizar** pela fonte oficial: sem erro; histórico/tempo razoável.
- [ ] Contagem de linhas de cada tabela = `qualidade/referencia-validacao.md`.
- [ ] Sem erro de **dependência circular** ao processar; relacionamentos novos ativos; `Dim_Calendario` marcada como Date Table.
- [ ] Trava `ColunasObrigatorias`: testar renomeando um cabeçalho numa cópia (erro claro, não coluna vazia).

## 2. Números
- [ ] Selecionar a **data de referência** da tabela de referência (parâmetro) e comparar cada indicador com o "esperado" do `qualidade-reconciliador`.
- [ ] Mesma métrica = mesmo valor em todas as páginas (mesmo contexto de filtro).
- [ ] Limpar a data de referência de teste (volta para hoje) e salvar sem segmentador de teste.

## 3. Por página (repetir o bloco)
- [ ] Visual a visual: título, número, filtro cruzado (clique, Ctrl+clique, 2º clique limpa), dica de contexto, estado vazio com explicação.
- [ ] Selecionado visível (`__selected__` no Deneb) e o destaque some ao limpar.
- [ ] Segmentadores de valor único com ~76 px de altura mostram título + caixa (menos, e aparece só o funil).
- [ ] Botão "Limpar filtros" (indicador "Estado Inicial") limpa tudo.
- [ ] Animação de entrada: termina? repete a cada clique (Deneb recria a view)? se incomodar, baixar a duração.
- [ ] Texto alternativo nos visuais principais; ordem de tabulação sensata.

## 4. Menu, marca e cantos
- [ ] Menu navega; página atual destacada; logo volta à página inicial.
- [ ] Botões transparentes por cima de desenhos Deneb alinhados; cantos arredondados conforme o design system.

## 5. Acessibilidade e desempenho
- [ ] Contraste conferido com `paleta.py`; status com texto/ícone além da cor.
- [ ] Abrir cada página com cache frio: tempo aceitável; animação em loop não trava.

## 6. Fechamento do gate
- [ ] Preencher `checklists/qa-checklist.md` → PASS / CONCERNS / FAIL, com os ❌ e ⚠️ listados e o dono de cada correção.
- [ ] Atualizar `pendencias.md` e a tabela de etapas do `CLAUDE.md`.

## Bloqueantes externos
{TI: política do Deneb, licença; Comunicação: aprovação da marca; usuário: decisões em aberto}
