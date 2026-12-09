// Capa com KPIs. Dados fictícios de ../visao-geral/dados.js. Mesmas regras de cálculo da Visão geral (app.js).
(function () {
  'use strict';
  const D = window.DADOS, R = D.registros, MEDIA = D.mediaMensal;   // R$ 24 mi / 60 (fixa; Q7)
  const MESES = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'];
  const nf = (n, d) => n.toLocaleString('pt-BR', { minimumFractionDigits: d, maximumFractionDigits: d });
  const rs = v => { const a = Math.abs(v); return a >= 1e6 ? 'R$ ' + nf(v / 1e6, 2) + ' mi' : a >= 1e3 ? 'R$ ' + nf(v / 1e3, 0) + ' mil' : 'R$ ' + nf(v, 0); };
  const rs2 = v => 'R$ ' + nf(v, 2);
  const rot = k => MESES[+k.slice(5) - 1] + '/' + k.slice(0, 4);
  const meses = [...new Set(R.map(r => r.m))].sort();
  const ini = meses[0], fim = meses[meses.length - 1];          // mês de referência = último com fechamento (automático; mês adicionado é completo)
  const soma = fn => { let v = 0, q = 0; for (const r of R) if (fn(r)) { v += r.v; q += r.q; } return { v, q, c: q ? v / q : 0 }; };
  const mes = soma(r => r.m === fim), per = soma(() => true);
  const dm = mes.v - MEDIA;
  const jp = `${rot(ini).slice(0, 3)}–${rot(fim).slice(0, 3)}`;
  document.getElementById('periodo').textContent = `Fechamentos de ${rot(ini)} a ${rot(fim)}`;
  const cards = [
    { t: `Consumo de ${rot(fim)} vs média`, n: (dm >= 0 ? '▲ ' : '▼ ') + rs(Math.abs(dm)), a: `${nf(Math.abs(dm / MEDIA) * 100, 1)}% ${dm >= 0 ? 'acima' : 'abaixo'} da média mensal`, b: `Média mensal do contrato: ${rs(MEDIA)}`, forte: 1 },
    { t: `Valor executado em ${rot(fim)}`, n: rs(mes.v), a: `Total do período (${jp}): ${rs(per.v)}` },
    { t: `m² executados em ${rot(fim)}`, n: nf(mes.q, 0) + ' m²', a: `Total do período (${jp}): ${nf(per.q, 0)} m²` },
    { t: `Custo por m² em ${rot(fim)}`, n: rs2(mes.c), a: `Período (${jp}): ${rs2(per.c)} por m²` },
  ];
  document.getElementById('kpis').innerHTML = cards.map(c => `<div class="kpi"><div class="t">${c.t}</div><div class="n">${c.n}</div>` +
    `<div class="l${c.forte ? ' d' : ''}">${c.a}</div>${c.b ? `<div class="l">${c.b}</div>` : ''}</div>`).join('');
  document.getElementById('fonte').textContent = `Dados até ${rot(fim)} (último fechamento na planilha) · fonte: Consumo Pintura.xlsx (SharePoint, pasta Pintura; cópia local) · dia de corte e dono da planilha: a confirmar`;

  const palco = document.getElementById('palco'), area = palco.parentElement;
  const escalar = () => palco.style.setProperty('--escala', Math.min(area.clientWidth / 1600, area.clientHeight / 900));
  window.addEventListener('resize', escalar); escalar();

  const svg = document.getElementById('ilustra'), btn = document.getElementById('pausa'), qs = new URLSearchParams(location.search);
  if (qs.has('t') || matchMedia('(prefers-reduced-motion: reduce)').matches) {
    svg.pauseAnimations(); svg.setCurrentTime(qs.has('t') ? parseFloat(qs.get('t')) : 9);
  } else {
    let pausado = false;
    btn.addEventListener('click', () => {
      pausado = !pausado; btn.setAttribute('aria-pressed', pausado);
      btn.textContent = pausado ? 'Retomar animação' : 'Pausar animação';
      pausado ? svg.pauseAnimations() : svg.unpauseAnimations();
    });
  }
})();
