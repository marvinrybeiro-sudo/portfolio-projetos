/* Menu lateral (v3): ícones SVG de traço único (24 px, 2 px, pontas arredondadas, sem dependência externa),
   recolher/expandir e item ativo "vazando" para o painel (forma SVG com cantos côncavos). */
(function () {
  'use strict';
  const palco = document.getElementById('palco');
  const ITENS = [
    ['Início', '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9v11h5v-6h4v6h5V9"/>'],
    ['Visão Operacional', '<path d="M10 10V5a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1v5"/><path d="M14 6a6 6 0 0 1 6 6v3"/><path d="M4 15v-3a6 6 0 0 1 6-6"/><rect x="2" y="15" width="20" height="4" rx="1"/>'],
    ['Horizonte de Atividades', '<path d="M2 19h20"/><path d="M6.5 19a5.5 5.5 0 0 1 11 0"/><path d="M12 6v3"/><path d="M4.9 10.4 6.8 12"/><path d="M19.1 10.4 17.2 12"/>'],
    ['Atividades eAM', '<rect x="8" y="2" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="M9 12h6"/><path d="M9 16h6"/>'],
    ['Programação semanal', '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M3 9h18"/><path d="M8 2v4"/><path d="M16 2v4"/><path d="M8 13h.01"/><path d="M12 13h.01"/><path d="M16 13h.01"/><path d="M8 17h.01"/><path d="M12 17h.01"/>'],
    ['Como usar', '<circle cx="12" cy="12" r="9.5"/><path d="M9.1 9.2a3 3 0 0 1 5.8 1c0 2-2.9 2.6-2.9 2.6"/><path d="M12 17h.01"/>'],
  ];
  const PITCH = 60, TOP = 120, ALT = 52, XL = 12, R = 20, r = 12;
  const SW_EXP = 220, SW_COMP = 72;
  const st = { sw: SW_EXP, y0: 0, ativo: 4, expandida: true };
  const itens = document.getElementById('itens'), path = document.getElementById('lateralPath');
  const reduz = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const yDe = (i) => TOP + i * PITCH;

  itens.innerHTML = ITENS.map(([t, svg], i) => `<li style="top:${i * PITCH}px"><a href="#" data-i="${i}" title="${t}" aria-label="${t}"${i === st.ativo ? ' aria-current="page"' : ''}><svg viewBox="0 0 24 24" aria-hidden="true">${svg}</svg><span>${t}</span></a></li>`).join('');

  function desenha() {
    const SW = st.sw, y0 = st.y0, y1 = y0 + ALT;
    path.setAttribute('d', `M0 0H${SW}V${y0 - R}A${R} ${R} 0 0 1 ${SW - R} ${y0}H${XL + r}A${r} ${r} 0 0 0 ${XL} ${y0 + r}V${y1 - r}A${r} ${r} 0 0 0 ${XL + r} ${y1}H${SW - R}A${R} ${R} 0 0 1 ${SW} ${y1 + R}V900H0Z`);
    palco.style.setProperty('--sw', SW + 'px'); palco.style.setProperty('--cx', SW + 24 + 'px');
  }
  const suave = (t) => 1 - Math.pow(1 - t, 3);
  let raf = 0;
  function anima(alvo, dur, aoFim) {
    cancelAnimationFrame(raf);
    const de = { sw: st.sw, y0: st.y0 }, t0 = performance.now();
    if (reduz() || dur === 0) { Object.assign(st, alvo); desenha(); if (aoFim) aoFim(); return; }
    (function passo(agora) {
      const t = Math.min(1, (agora - t0) / dur), e = suave(t);
      if ('sw' in alvo) st.sw = de.sw + (alvo.sw - de.sw) * e;
      if ('y0' in alvo) st.y0 = de.y0 + (alvo.y0 - de.y0) * e;
      desenha();
      if (t < 1) raf = requestAnimationFrame(passo); else if (aoFim) aoFim();
    })(t0);
  }
  function ativa(i, dur) {
    st.ativo = i;
    itens.querySelectorAll('a').forEach((a) => { if (Number(a.dataset.i) === i) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
    anima({ y0: yDe(i) }, dur === undefined ? 320 : dur);
  }
  function alterna(exp, dur) {
    st.expandida = exp; palco.classList.toggle('compacta', !exp);
    const b = document.getElementById('recolher');
    b.setAttribute('aria-expanded', String(exp)); b.setAttribute('aria-label', exp ? 'Recolher o menu' : 'Expandir o menu');
    anima({ sw: exp ? SW_EXP : SW_COMP }, dur === undefined ? 260 : dur, () => window.__defineLargura && window.__defineLargura(1600 - st.sw - 48));
  }
  itens.addEventListener('click', (ev) => { const a = ev.target.closest('a'); if (!a) return; ev.preventDefault(); ativa(Number(a.dataset.i)); });
  document.getElementById('recolher').addEventListener('click', () => alterna(!st.expandida));
  document.querySelector('.logo-link').addEventListener('click', (ev) => { ev.preventDefault(); ativa(0); });

  // parâmetros de teste: ?lateral=compacta&ativo=0
  const Q = new URLSearchParams(location.search);
  st.y0 = yDe(st.ativo);
  if (Q.get('ativo') !== null) { st.ativo = Number(Q.get('ativo')); st.y0 = yDe(st.ativo); ativa(st.ativo, 0); }
  desenha();
  if (Q.get('lateral') === 'compacta') alterna(false, 0);
  window.__lateral = { ativa, alterna, st };
})();
