// Navegação entre os protótipos na versão pública do portfólio.
// No Power BI, os itens do menu levam às páginas do relatório; aqui levam aos protótipos equivalentes.
(function () {
  var COMO_USAR = 'https://github.com/marvinrybeiro-sudo/portfolio-projetos/blob/main/01-Power-BI-Dashboards/central-balancas/projeto/handoff/pagina-como-usar.md';
  var raiz = (function () {
    var s = document.currentScript && document.currentScript.src;
    return s ? s.slice(0, s.lastIndexOf('/') + 1) : '../';
  })();
  var PAGINAS = {
    'início': 'home/index.html',
    'inicio': 'home/index.html',
    'visão operacional': 'visao-rotas/index.html',
    'horizonte de atividades': 'simulacao-dual/index.html',
    'simulação': 'simulacao/index.html',
    'atividades eam': 'atividades-eam/index.html',
    'programação semanal': 'v3-programacao/index.html',
    'certificados': 'certificados/index.html'
  };
  function destino(nome) {
    var n = (nome || '').trim().toLowerCase().replace(/\s+/g, ' ');
    if (n.indexOf('como usar') === 0) return COMO_USAR;
    for (var k in PAGINAS) if (n === k || n.indexOf(k) === 0) return raiz + PAGINAS[k];
    return null;
  }
  function ligar() {
    document.querySelectorAll('a[href="#"]').forEach(function (a) {
      if (a.dataset.navDemo) return;
      var alvo = a.classList.contains('logo-link') ? raiz + PAGINAS['início']
        : destino(a.getAttribute('aria-label') || a.textContent || a.getAttribute('title'));
      if (!alvo) return;
      a.dataset.navDemo = '1';
      a.setAttribute('href', alvo);
      if (alvo === COMO_USAR) a.setAttribute('target', '_blank');
      a.addEventListener('click', function (ev) {
        if (a.getAttribute('aria-current') === 'page') { ev.preventDefault(); return; }
        ev.stopImmediatePropagation();
      }, true);
    });
    // menu desenhado como caixas (página Início)
    document.querySelectorAll('.menu-b, .cartao-menu, [data-pagina]').forEach(function (el) {
      if (el.dataset.navDemo) return;
      var alvo = destino(el.getAttribute('data-pagina') || el.textContent);
      if (!alvo) return;
      el.dataset.navDemo = '1';
      el.style.cursor = 'pointer';
      el.setAttribute('role', 'link');
      el.tabIndex = 0;
      var ir = function () { if (alvo === COMO_USAR) window.open(alvo, '_blank'); else location.href = alvo; };
      el.addEventListener('click', ir);
      el.addEventListener('keydown', function (ev) { if (ev.key === 'Enter') ir(); });
    });
  }
  new MutationObserver(ligar).observe(document.documentElement, { childList: true, subtree: true });
  document.addEventListener('DOMContentLoaded', ligar);
  ligar();
})();
