// Pintor: toca UMA vez por carga e para no quadro final (SMIL repeatCount=1 fill=freeze, gerado por capa/animacao/gerar_svg.py --unico).
// No Power BI ela roda ao renderizar o visual. Para rever no protótipo, recarregue a página.
// ?t=N congela no segundo N; prefers-reduced-motion mostra o quadro final direto.
(function () {
  'use strict';
  const svg = document.getElementById('ilustra'), qs = new URLSearchParams(location.search);
  if (qs.has('t') || matchMedia('(prefers-reduced-motion: reduce)').matches) {
    svg.pauseAnimations(); svg.setCurrentTime(qs.has('t') ? parseFloat(qs.get('t')) : 9);
  }
})();
