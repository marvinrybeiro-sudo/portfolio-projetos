// Menu lateral estático (a página real usa a imagem de fundo + botões nativos). 6 itens (Certificados antes de Como usar, decisão de 04/12); ativo = Certificados.
(function () {
  const ITENS = [
    ['Início', '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9v11h5v-6h4v6h5V9"/>'],
    ['Visão Operacional', '<path d="M10 10V5a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1v5"/><path d="M14 6a6 6 0 0 1 6 6v3"/><path d="M4 15v-3a6 6 0 0 1 6-6"/><rect x="2" y="15" width="20" height="4" rx="1"/>'],
    ['Horizonte de Atividades', '<path d="M2 19h20"/><path d="M6.5 19a5.5 5.5 0 0 1 11 0"/><path d="M12 6v3"/><path d="M4.9 10.4 6.8 12"/><path d="M19.1 10.4 17.2 12"/>'],
    ['Programação semanal', '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M3 9h18"/><path d="M8 2v4"/><path d="M16 2v4"/><path d="M8 13h.01"/><path d="M12 13h.01"/><path d="M16 13h.01"/><path d="M8 17h.01"/><path d="M12 17h.01"/>'],
    ['Certificados', '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="m9 15 2 2 4-4"/>'],
    ['Como usar', '<circle cx="12" cy="12" r="9.5"/><path d="M9.1 9.2a3 3 0 0 1 5.8 1c0 2-2.9 2.6-2.9 2.6"/><path d="M12 17h.01"/>'],
  ];
  const ATIVO = 4, TOP = 120, PITCH = 60, ALT = 52, XL = 12, R = 20, r = 12, SW = 220;
  document.getElementById('itens').innerHTML = ITENS.map(([t, svg], i) => `<li style="top:${i * PITCH}px"><a href="#" data-i="${i}" title="${t}"${i === ATIVO ? ' aria-current="page"' : ''}><svg viewBox="0 0 24 24" aria-hidden="true">${svg}</svg><span>${t}</span></a></li>`).join('');
  const y0 = TOP + ATIVO * PITCH, y1 = y0 + ALT;
  document.getElementById('lateralPath').setAttribute('d', `M0 0H${SW}V${y0 - R}A${R} ${R} 0 0 1 ${SW - R} ${y0}H${XL + r}A${r} ${r} 0 0 0 ${XL} ${y0 + r}V${y1 - r}A${r} ${r} 0 0 0 ${XL + r} ${y1}H${SW - R}A${R} ${R} 0 0 1 ${SW} ${y1 + R}V900H0Z`);
  document.getElementById('itens').addEventListener('click', (e) => e.preventDefault());
})();
