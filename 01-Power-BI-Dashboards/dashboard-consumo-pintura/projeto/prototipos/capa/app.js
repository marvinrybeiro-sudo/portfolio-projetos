// Protótipo da capa. Período calculado dos dados fictícios (primeiro e último mês com fechamento); sem KPI.
(function () {
  'use strict';
  const MESES = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'];
  const rot = k => MESES[+k.slice(5) - 1] + '/' + k.slice(0, 4);
  const meses = [...new Set(window.DADOS.registros.map(r => r.m))].sort();
  const ini = meses[0], fim = meses[meses.length - 1];
  document.getElementById('periodo').textContent = `Fechamentos de ${rot(ini)} a ${rot(fim)}`;
  document.getElementById('fonte').textContent = 'Fonte: Consumo Pintura.xlsx (SharePoint, pasta Pintura) · dia de corte e dono da planilha: a confirmar';

  const palco = document.getElementById('palco'), area = palco.parentElement;
  const escalar = () => palco.style.setProperty('--escala', Math.min(area.clientWidth / 1600, area.clientHeight / 900));
  window.addEventListener('resize', escalar); escalar();

  // ---- Animação do pintor: SMIL dentro do próprio SVG (animacao/gerar_svg.py), sem JS no SVG.
  // Aqui só o controle do protótipo: ?t= (quadro fixo), "reduzir movimento" (quadro final) e botão de pausa.
  const T_FINAL = 9;
  const svg = document.getElementById('ilustra'), btn = document.getElementById('pausa');
  const qs = new URLSearchParams(location.search);
  if (qs.has('solo')) document.documentElement.classList.add('solo');
  const reduz = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (qs.has('t') || reduz) {
    svg.pauseAnimations(); svg.setCurrentTime(qs.has('t') ? parseFloat(qs.get('t')) : T_FINAL);
  } else {
    let pausado = false;
    btn.addEventListener('click', () => {
      pausado = !pausado; btn.setAttribute('aria-pressed', pausado);
      btn.textContent = pausado ? 'Retomar animação' : 'Pausar animação';
      pausado ? svg.pauseAnimations() : svg.unpauseAnimations();
    });
  }
})();
