/* Protótipo depto-wo (01/12/2026): alterna página (Horizonte / Programação) e versão (Proposta / Atual) num iframe
   e monta a conferência de WOs por departamento a partir de dados.js (gera_dados.py). */
(function () {
  'use strict';
  const D = window.DADOS;
  const Q = new URLSearchParams(location.search);
  const estado = { pagina: Q.get('pagina') === 'programacao' ? 'programacao' : 'horizonte', modo: Q.get('modo') === 'atual' ? 'atual' : 'proposta' };
  const quadro = document.getElementById('quadro'), abrir = document.getElementById('abrirSo');
  // Programação: abre na 2026-S52 (k = 3 a partir da referência de 30/11): a semana com mais departamentos diferentes
  const url = (embed) => `${estado.pagina}/index.html?modo=${estado.modo}${estado.pagina === 'programacao' ? '&k=3' : ''}${embed ? '&embed=1' : ''}`;

  function aplica() {
    document.querySelectorAll('[data-pagina]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.pagina === estado.pagina)));
    document.querySelectorAll('[data-modo]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.modo === estado.modo)));
    quadro.src = url(true); abrir.href = url(false);
    quadro.title = (estado.pagina === 'horizonte' ? 'Horizonte de Atividades' : 'Programação semanal') + ' · ' + estado.modo;
    const barra = document.getElementById('barra').offsetHeight;
    quadro.style.height = `calc(100vh - ${barra}px)`;
  }
  document.querySelectorAll('[data-pagina]').forEach((b) => b.addEventListener('click', () => { estado.pagina = b.dataset.pagina; aplica(); }));
  document.querySelectorAll('[data-modo]').forEach((b) => b.addEventListener('click', () => { estado.modo = b.dataset.modo; aplica(); }));
  window.addEventListener('resize', aplica);
  aplica();

  // conferência
  const dl = (s) => { const [a, m, d] = s.split('-'); return `${d}/${m}/${a}`; };
  const atv = new Map();
  D.wos.forEach((w) => { if (!atv.has(w.dep)) atv.set(w.dep, new Set()); atv.get(w.dep).add(w.a); });
  let t = '<table><thead><tr><th>Departamento dono da WO (Owning Department)</th><th class="n">WOs</th><th class="n">Atividades</th></tr></thead><tbody>';
  D.porDepartamento.forEach(([dep, n]) => { t += `<tr><td>${dep}</td><td class="n">${n}</td><td class="n">${atv.get(dep === '(vazio)' ? null : dep).size}</td></tr>`; });
  const total = D.porDepartamento.reduce((s, x) => s + x[1], 0);
  t += `<tr><th>Total</th><th class="n">${total}</th><th class="n">${new Set(D.wos.map((w) => w.a)).size}</th></tr></tbody></table>`;
  document.getElementById('conferencia').innerHTML = t;
  document.getElementById('notaDados').textContent = `Dados fictícios: WOs de ${dl(D.extracao)} (basesorbit\\WOs_contratada_c_cs_calib.xlsx, ${total} não canceladas; `
    + `canceladas fora: ${D.canceladas.join(', ') || 'nenhuma'}), Quasar e Activity Routing de ${dl(D.extracaoQuasar)}, Área/Diretoria pela planilha de controle local. `
    + `Referência ${dl(D.referencia)} (segunda-feira da extração das WOs). Atualizar: python -I prototipos/depto-wo/gera_dados.py · gerado em ${D.geradoEm}.`;
})();
