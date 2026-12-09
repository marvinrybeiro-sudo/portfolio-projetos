/* Protótipo dicas-wo (02/12/2026): alterna página (Horizonte / Programação) e versão (Proposta / Atual) num iframe
   e monta, a partir de dados.js (gera_dados.py) e de dica.js, os três exemplos reais de dica do rodapé. */
(function () {
  'use strict';
  const D = window.DADOS, W = window.DicaWO;
  const Q = new URLSearchParams(location.search);
  const estado = { pagina: Q.get('pagina') === 'programacao' ? 'programacao' : 'horizonte', modo: Q.get('modo') === 'atual' ? 'atual' : 'proposta' };
  const quadro = document.getElementById('quadro'), abrir = document.getElementById('abrirSo');
  const EX = { balanca: '97773220', rota: '94076834' };          // exemplos reais (2026-S52); a 3ª dica é a 1ª linha "a lançar" de balança
  const url = (embed) => `${estado.pagina}/index.html?modo=${estado.modo}${estado.pagina === 'programacao' ? '&k=3' : ''}${embed ? '&embed=1' : ''}`;

  function aplica() {
    document.querySelectorAll('[data-pagina]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.pagina === estado.pagina)));
    document.querySelectorAll('[data-modo]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.modo === estado.modo)));
    quadro.src = url(true); abrir.href = url(false);
    quadro.title = (estado.pagina === 'horizonte' ? 'Horizonte de Atividades' : 'Programação semanal') + ' · ' + estado.modo;
    quadro.style.height = `calc(100vh - ${document.getElementById('barra').offsetHeight}px)`;
  }
  document.querySelectorAll('[data-pagina]').forEach((b) => b.addEventListener('click', () => { estado.pagina = b.dataset.pagina; aplica(); }));
  document.querySelectorAll('[data-modo]').forEach((b) => b.addEventListener('click', () => { estado.modo = b.dataset.modo; aplica(); }));
  window.addEventListener('resize', () => { if (!quadro.hidden) aplica(); });
  if (Q.get('so') === 'rodape') { document.getElementById('barra').style.display = 'none'; quadro.hidden = true; quadro.style.display = 'none'; } else aplica();

  // ---------- exemplos reais (mesma regra das páginas) ----------
  const DIA = 86400000;
  const dn = (s) => { const [a, m, d] = s.split('-').map(Number); return Math.round(Date.UTC(a, m - 1, d) / DIA); };
  const R0 = dn(D.referencia), ATIV = D.atividades;
  const wo = (no) => D.wos.find((w) => w.no === no);
  const ex = [];
  [['Balança com WO', EX.balanca], ['Rota de pesos com WO', EX.rota]].forEach(([nome, no]) => {
    const w = wo(no); if (!w) return;
    const a = ATIV[w.a];
    ex.push({ nome: `${nome} · ${a.tipo === 'balanca' ? a.tag : a.nome}`, d: W.proposta({ a, dn: dn(w.data), hh: w.hh, wo: w, visao: 'planejado' }) });
  });
  // "a lançar": grade depois da cobertura por WO (maior entre Sched e Próxima + (ciclo − 1) × Intervalo), ou toda a grade sem WO
  let alancar = null;
  ATIV.filter((a) => a.tipo === 'balanca').forEach((a) => {
    const ws = D.wos.filter((w) => w.a === a.id), prox = dn(a.prox);
    const cobre = ws.length ? Math.max(...ws.map((w) => Math.max(dn(w.data), prox + (w.ciclo - 1) * a.per))) : -Infinity;
    const g = D.grade[a.id].map(dn).find((x) => x > cobre && x >= R0);
    if (g !== undefined && (!alancar || g < alancar.dn)) alancar = { a, dn: g };
  });
  if (alancar) ex.push({ nome: `Linha "a lançar" · ${alancar.a.tag}`, d: W.proposta({ a: alancar.a, dn: alancar.dn, hh: alancar.a.hh, wo: null, visao: 'planejado' }) });
  document.getElementById('exemplos').innerHTML = ex.map((e) => `<figure><figcaption>${e.nome}</figcaption><div class="dica-exemplo">${W.html(e.d)}</div>`
    + `<p class="nota">${Object.keys(e.d).length} linhas · maior valor: ${Math.max(...Object.values(e.d).map((v) => String(v).length))} caracteres</p></figure>`).join('');
  window.__exemplos = ex;

  // ---------- tabelas de regras ----------
  document.getElementById('tabStatus').innerHTML = Object.entries(W.STATUS).map(([k, v]) => `<tr><td>${k}</td><td>${v}</td></tr>`).join('');
  document.getElementById('tabAcentos').textContent = Object.entries(D.acentos).map(([k, v]) => `${k} → ${v}`).join(' · ');
  const amostra = [...new Map(ATIV.map((a) => [a.descL, a])).values()].slice(0, 400)
    .filter((a, i, l) => l.findIndex((b) => b.descL.replace(/\S*\d\S*/g, '#') === a.descL.replace(/\S*\d\S*/g, '#')) === i);
  document.getElementById('tabDescricao').innerHTML = amostra.map((a) => `<tr><td><code>${a.desc}</code></td><td>${a.descL}</td><td class="n">${a.descL.length}</td></tr>`).join('');

  // ---------- conferência dos dados ----------
  const dl = (s) => { const [a, m, d] = s.split('-'); return `${d}/${m}/${a}`; };
  const bal = ATIV.filter((a) => a.tipo === 'balanca');
  const hor = new Map(); D.wos.forEach((w) => { const k = `${w.ini} às ${w.fim}`; hor.set(k, (hor.get(k) || 0) + 1); });
  document.getElementById('notaDados').innerHTML = `Dados fictícios: relatório de WOs de ${dl(D.extracao)} (<code>basesorbit\\WOs_contratada_c_cs_calib.xlsx</code>, o mesmo que <code>WOs_Base</code> lê): `
    + `${D.wos.length} WOs não canceladas (canceladas fora: ${D.canceladas.length}), todas "Released"; Sched Start e Sched Completion no mesmo dia em ${D.wos.filter((w) => w.fimData === w.data).length} de ${D.wos.length} `
    + `(${[...hor.entries()].sort((a, b) => b[1] - a[1]).map(([k, n]) => `${k}: ${n}`).join(' · ')}); nenhuma sem fim. `
    + `Atividades, Área e Diretoria do protótipo aprovado (Quasar de ${dl(D.extracaoQuasar)}); LOCALIZAÇÃO em ${bal.filter((a) => a.local).length} de ${bal.length} balanças (pesos não têm). `
    + `Referência ${dl(D.referencia)} (segunda-feira da extração). Atualizar: <code>python -I prototipos/dicas-wo/gera_dados.py</code> · gerado em ${D.geradoEm}.`;
})();
