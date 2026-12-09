/* Renderiza as specs atuais (deneb/) e os rascunhos (esta pasta) com o mesmo Vega do vl-convert, sem animação
   (duracaoEntrada = 0), com dados fictícios de ../dados.js montados por rascunho.py.
   ?v=lista  → lista do Horizonte: atual (400 px) × rascunho (420 px), as 12 WOs com a linha 2 mais longa
   ?v=prog   → Programação semanal 2026-S52: atual × rascunho (1332 px)
   ?dica=N   → escreve abaixo a dica (tooltip) da N-ésima linha do rascunho */
(async function () {
  'use strict';
  const Q = new URLSearchParams(location.search);
  const v = Q.get('v') === 'prog' ? 'prog' : 'lista';
  const palco = document.getElementById('palco'), erros = document.getElementById('erros');
  const casos = v === 'lista'
    ? [['listaAtual', 'Atual (deneb/simulacao-lista.json) · 400 px', 400, 668, 'lista'], ['listaProposta', 'Rascunho · 420 px', 420, 668, 'lista']]
    : [['progAtual', 'Atual (deneb/programacao-semanal.json) · 1332 px', 1332, 668, 'prog'], ['progProposta', 'Rascunho · 1332 px', 1332, 668, 'prog']];
  const linha = document.createElement('div'); linha.className = 'linha'; if (v === 'prog') linha.style.flexDirection = 'column';
  palco.appendChild(linha);
  const views = {};
  for (const [nome, titulo, w, h, dados] of casos) {
    const bloco = document.createElement('div');
    bloco.innerHTML = `<h2>${titulo}</h2><div class="caixa" style="width:${w}px;height:${h}px"></div>`;
    linha.appendChild(bloco);
    const spec = JSON.parse(JSON.stringify(window.SPECS[nome]));
    spec.width = w; spec.height = h;
    spec.signals.find((s) => s.name === 'duracaoEntrada').value = 0;
    try {
      const view = new vega.View(vega.parse(spec), { renderer: 'svg', container: bloco.querySelector('.caixa'), hover: true });
      view.insert('dataset', JSON.parse(JSON.stringify(window.TESTE[dados])));
      await view.runAsync();
      views[nome] = view;
    } catch (e) { erros.textContent += `${nome}: ${e.message}\n`; }
  }
  if (Q.get('dica') !== null) {
    const nome = v === 'lista' ? 'listaProposta' : 'progProposta';
    const view = views[nome]; if (!view) return;
    const itens = [];
    (function anda(cena) {
      (cena.items || []).forEach((it) => {
        if (it.tooltip) itens.push(it.tooltip);
        if (it.items) anda(it);
      });
    })(view.scenegraph().root);
    const t = itens[Number(Q.get('dica'))];
    const pre = document.createElement('pre'); pre.id = 'dica';
    pre.textContent = 'Dica (rascunho, linha ' + Q.get('dica') + '):\n' + Object.entries(t || {}).map(([k, x]) => `${k}: ${x}`).join('\n');
    palco.appendChild(pre);
  }
  document.body.dataset.pronto = '1';
})();
