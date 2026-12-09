// Animação de entrada (protótipo): surgir escalonado, colunas/barras crescendo, números dos KPIs contando. ~1,7 s, uma vez.
// Pula com clique, tecla ou rolagem; não roda com prefers-reduced-motion. ?e=700 congela no instante 700 ms (captura de teste).
(function () {
  'use strict';
  const qs = new URLSearchParams(location.search), congela = qs.has('e');
  if (!congela && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const DUR = 1750, body = document.body;
  const nf = (n, d) => n.toLocaleString('pt-BR', { minimumFractionDigits: d, maximumFractionDigits: d });
  // KPIs: primeiro número de cada cartão (formato pt-BR); conta de 0 ao valor entre 300 e 1100 ms
  const alvos = [...document.querySelectorAll('.kpi .n')].map(el => {
    const t = el.textContent, m = t.match(/(\d[\d.]*)(?:,(\d+))?/);
    if (!m) return null;
    const dec = m[2] ? m[2].length : 0, v = parseFloat(m[1].replace(/\./g, '') + (m[2] ? '.' + m[2] : ''));
    return { el, t, m, dec, v };
  }).filter(Boolean);
  const contar = ms => {
    const p = Math.min(1, Math.max(0, (ms - 300) / 800)), f = 1 - Math.pow(1 - p, 3);
    alvos.forEach(a => { a.el.textContent = p >= 1 ? a.t : a.t.replace(a.m[0], nf(a.v * f, a.dec)); });
  };
  let fim = false;
  const ouvidos = ['pointerdown', 'keydown', 'wheel'];
  function terminar() {
    if (fim) return; fim = true; body.classList.remove('entrada');
    alvos.forEach(a => { if (a.el.isConnected && /\d/.test(a.el.textContent)) { /* render pode ter trocado o cartão: só restaura o que continua o mesmo */ } });
    contar(DUR);
    ['pointerdown', 'keydown', 'wheel'].forEach(e => removeEventListener(e, terminar, true));
  }
  function iniciar() {
    fim = false; body.classList.remove('entrada'); void body.offsetWidth; body.classList.add('entrada');
    ouvidos.forEach(e => addEventListener(e, terminar, { capture: true, passive: true }));
    const t0 = performance.now();
    (function quadro(agora) {
      if (fim) return;
      const ms = agora - t0;
      if (ms >= DUR) return terminar();
      contar(ms); requestAnimationFrame(quadro);
    })(t0);
  }
  window.repetirEntrada = iniciar;
  if (congela) {
    body.classList.add('entrada');
    const ms = parseFloat(qs.get('e'));
    contar(ms);
    document.getAnimations().forEach(an => { an.pause(); an.currentTime = ms; });
    return;
  }
  iniciar();
})();
