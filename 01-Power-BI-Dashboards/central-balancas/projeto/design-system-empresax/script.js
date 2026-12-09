/* Design system EMPRESAX — melhorias só para a tela.
   Sem este arquivo o documento continua navegável (âncoras) e imprime igual. */
(function () {
  'use strict';
  var raiz = document.documentElement;
  raiz.classList.add('js');

  /* Imprimir */
  document.querySelectorAll('[data-acao="imprimir"]').forEach(function (b) {
    b.addEventListener('click', function () { window.print(); });
  });

  /* Copiar: data-copiar="#0057A5" copia o texto; data-copiar-de="id" copia o conteúdo do elemento */
  function copiarTexto(texto) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(texto);
    }
    return new Promise(function (ok, falha) {
      var area = document.createElement('textarea');
      area.value = texto;
      area.setAttribute('readonly', '');
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      try { document.execCommand('copy') ? ok() : falha(); } catch (e) { falha(e); }
      document.body.removeChild(area);
    });
  }

  document.querySelectorAll('[data-copiar], [data-copiar-de]').forEach(function (b) {
    var rotulo = b.textContent;
    b.addEventListener('click', function () {
      var texto = b.getAttribute('data-copiar');
      if (texto === null) {
        var alvo = document.getElementById(b.getAttribute('data-copiar-de'));
        texto = alvo ? alvo.textContent : '';
      }
      copiarTexto(texto).then(function () {
        b.textContent = 'Copiado';
        b.setAttribute('data-ok', '');
      }, function () {
        b.textContent = 'Não foi possível copiar';
      }).then(function () {
        setTimeout(function () { b.textContent = rotulo; b.removeAttribute('data-ok'); }, 1600);
      });
    });
  });

  /* Prévia do modo escuro: liga .dark nas vitrines dos componentes (seção 10).
     tokens.css só aplica .dark na tela; a impressão sai sempre clara. */
  var botoesEscuro = document.querySelectorAll('[data-acao="modo-escuro"]');
  botoesEscuro.forEach(function (b) {
    b.addEventListener('click', function () {
      var ligar = b.getAttribute('aria-pressed') !== 'true';
      document.querySelectorAll('.vitrine').forEach(function (v) { v.classList.toggle('dark', ligar); });
      botoesEscuro.forEach(function (x) { x.setAttribute('aria-pressed', ligar ? 'true' : 'false'); });
    });
  });

  /* Abas (Tabs): clique e setas do teclado, padrão WAI-ARIA */
  document.querySelectorAll('[data-abas]').forEach(function (grupo) {
    var abas = Array.prototype.slice.call(grupo.querySelectorAll('[role="tab"]'));
    function ativar(aba, focar) {
      abas.forEach(function (a) {
        var sel = a === aba;
        a.setAttribute('aria-selected', sel ? 'true' : 'false');
        a.tabIndex = sel ? 0 : -1;
        var painel = document.getElementById(a.getAttribute('aria-controls'));
        if (painel) { painel.hidden = !sel; }
      });
      if (focar) { aba.focus(); }
    }
    abas.forEach(function (a, i) {
      a.addEventListener('click', function () { ativar(a, false); });
      a.addEventListener('keydown', function (e) {
        var j = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? abas.length - 1 : null;
        if (j === null) { return; }
        e.preventDefault();
        ativar(abas[(j + abas.length) % abas.length], true);
      });
    });
  });

  /* Sumário lateral: marca a seção visível */
  var links = Array.prototype.slice.call(document.querySelectorAll('.nav a[href^="#"]'));
  if (!('IntersectionObserver' in window) || !links.length) { return; }
  var porId = {};
  links.forEach(function (a) { porId[a.getAttribute('href').slice(1)] = a; });
  var observador = new IntersectionObserver(function (entradas) {
    entradas.forEach(function (e) {
      if (!e.isIntersecting) { return; }
      links.forEach(function (a) { a.removeAttribute('aria-current'); });
      var a = porId[e.target.id];
      if (a) { a.setAttribute('aria-current', 'true'); }
    });
  }, { rootMargin: '-20% 0px -70% 0px' });
  Object.keys(porId).forEach(function (id) {
    var s = document.getElementById(id);
    if (s) { observador.observe(s); }
  });
})();
