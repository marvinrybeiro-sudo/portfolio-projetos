// Comum aos protótipos: escala do palco, estado (simula segmentadores sincronizados), formatação pt-BR,
// regras de cálculo (as mesmas que o modelo semântico deve implementar) e o topo com navegação.
(function () {
  const D = window.DADOS;
  if (!D) { document.body.innerHTML = '<p style="padding:24px;font:16px Arial">Falta <b>_comum/dados.js</b>. Rode <code>python -I prototipos/_comum/gera_dados.py</code>.</p>'; return; }

  // ---------- escala 1600 × 900 ----------
  function escalar() {
    const palco = document.getElementById('palco'); if (!palco) return;
    const area = palco.parentElement;
    palco.style.setProperty('--escala', Math.min(area.clientWidth / 1600, area.clientHeight / 900));
  }
  window.addEventListener('resize', escalar);

  // ---------- formatação pt-BR ----------
  const nf = (d) => new Intl.NumberFormat('pt-BR', { minimumFractionDigits: d, maximumFractionDigits: d });
  const F = {
    num: (v, d = 0) => nf(d).format(v),
    pct: (v, d = 1) => nf(d).format(v * 100) + '%',
    rs: (v) => {  // R$ curto: Mi / mil (Few: precisão que serve à decisão)
      const a = Math.abs(v), s = v < 0 ? '−' : '';
      if (a >= 1e6) return s + 'R$ ' + nf(a >= 1e8 ? 1 : 2).format(a / 1e6) + ' Mi';
      if (a >= 1e3) return s + 'R$ ' + nf(0).format(a / 1e3) + ' mil';
      return s + 'R$ ' + nf(0).format(a);
    },
    rsMi: (v, d = 1) => 'R$ ' + nf(d).format(v / 1e6) + ' Mi',
    h: (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + nf(0).format(Math.abs(v)) + ' h',
    dias: (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + nf(1).format(Math.abs(v)) + ' d',
    data: (iso) => iso ? iso.slice(8, 10) + '/' + iso.slice(5, 7) + '/' + iso.slice(0, 4) : '—',
    dataCurta: (iso) => iso ? iso.slice(8, 10) + '/' + iso.slice(5, 7) : '—',
    mes: (id) => { const m = ['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez'][+id.slice(5) - 1]; return m + '/' + id.slice(2, 4); },
  };

  // ---------- fechamentos e estado ----------
  const fechs = D.fechamentos.map(f => f.id);
  const temLanc = (f) => D.medicao.some(m => m.fech === f && m.valor) || D.tv.some(i => i.fech === f)
    || D.tt.some(x => x.fech === f) || D.hj.some(x => x.fech === f) || D.soi.some(x => x.fech === f);
  const ultimoComLanc = [...fechs].reverse().find(temLanc);
  const qs = new URLSearchParams(location.search);
  const E = {
    fech: qs.get('fech') && (fechs.includes(qs.get('fech')) || qs.get('fech') === 'ano') ? qs.get('fech') : ultimoComLanc,
    area: qs.get('area') || 'todas',
    v: qs.get('v') || 'A',
  };
  const fechInfo = (id) => D.fechamentos.find(f => f.id === id);
  const fechFim = () => E.fech === 'ano' ? ultimoComLanc : E.fech;          // "até" quando é o ano
  const noPeriodo = (f) => E.fech === 'ano' ? f.slice(0, 4) === ultimoComLanc.slice(0, 4) : f === E.fech;
  const rotuloPeriodo = () => E.fech === 'ano' ? 'Ano ' + ultimoComLanc.slice(0, 4) + ' (até ' + ultimoComLanc + ')'
    : E.fech + ' · ' + F.data(fechInfo(E.fech).ini) + ' a ' + F.data(fechInfo(E.fech).fim);

  // ---------- regras (contrato de dados: o modelo semântico deve dar o mesmo resultado) ----------
  function contrato(id) {
    const c = D.contratos.find(x => x.id === id);
    const ate = fechFim();
    const med = D.medicao.filter(m => m.contrato === id && m.valor);
    const acum = med.filter(m => m.fech <= ate).reduce((s, m) => s + m.valor, 0);
    const noPer = med.filter(m => noPeriodo(m.fech));
    const lancado = E.fech === 'ano' ? noPer.length > 0 : noPer.length === 1;
    const fimF = new Date(fechInfo(ate).fim), ini = new Date(c.ini), fim = new Date(c.fim);
    const vig = Math.max(0, Math.min(1, (fimF - ini) / (fim - ini)));
    const serie = fechs.map(f => ({ fech: f, valor: (med.find(m => m.fech === f) || {}).valor ?? null }));
    const pas = noPer.map(m => m.pas).filter(p => p != null);
    return { ...c, acum, saldo: c.oc - acum, consumo: acum / c.oc, vig, medPer: noPer.reduce((s, m) => s + m.valor, 0),
      lancado, serie, pas: pas.length ? pas[pas.length - 1] : null };
  }
  function itensTV() {
    return D.tv.filter(i => noPeriodo(i.fech) && (E.area === 'todas' || i.area === E.area));
  }
  function resumoTV(itens) {
    const prev = itens.reduce((s, i) => s + i.prev, 0), real = itens.reduce((s, i) => s + i.real, 0);
    const adic = itens.reduce((s, i) => s + i.adic, 0), acima = itens.filter(i => i.adic > 0).length;
    const atras = itens.filter(i => i.dias > 0), pior = [...itens].sort((a, b) => b.dias - a.dias)[0];
    return { n: itens.length, prev, real, adic, acima, liq: real - prev, atras: atras.length, pior,
      hMon: itens.reduce((s, i) => s + i.hMon, 0), hAlu: itens.reduce((s, i) => s + i.hAlu, 0) };
  }

  // ---------- topo: marca, título, navegação e segmentadores ----------
  const PAGINAS = [
    { id: 'visao', rot: 'Visão geral', href: '../visao-geral/index.html' },
    { id: 'tv', rot: 'Tanques e Vasos', href: '../tanques-vasos/index.html' },
    { id: 'tt', rot: 'Troca de tubos', href: '../frentes/index.html', frente: 'tt' },
    { id: 'hj', rot: 'Hidrojato', href: '../frentes/index.html', frente: 'hj' },
    { id: 'soi', rot: 'SOI', href: '../frentes/index.html', frente: 'soi' },
  ];
  function link(p, extra) {
    const q = new URLSearchParams({ fech: E.fech, ...(extra || {}) });
    if (p.frente) q.set('frente', p.frente);
    return p.href + '?' + q.toString();
  }
  function topo(paginaAtual, titulo, opcoes) {
    const o = opcoes || {};
    const el = document.getElementById('topo');
    const optF = ['ano', ...[...fechs].reverse()].map(f => {
      const vazio = f !== 'ano' && !temLanc(f);
      const r = f === 'ano' ? 'Ano ' + ultimoComLanc.slice(0, 4) + ' (todos)' : f + (vazio ? ' · sem lançamento' : '');
      return `<option value="${f}" ${f === E.fech ? 'selected' : ''}>${r}</option>`;
    }).join('');
    el.innerHTML = `
      <img class="marca marca-img" src="../_comum/empresax-assinatura.png" alt="EMPRESAX (marca fictícia)">
      <div class="titulos"><div class="t1">${titulo}</div><div class="t2">${rotuloPeriodo()}</div></div>
      <nav class="nav" aria-label="Páginas">${PAGINAS.map(p => `<a href="${link(p)}" ${p.id === paginaAtual ? 'aria-current="page"' : ''}>${p.rot}</a>`).join('')}</nav>
      <span class="esp"></span>
      ${o.area ? `<div class="seg"><label for="sel-area">Área</label><select id="sel-area" style="min-width:150px">
          ${['todas', 'Digestão', 'Clarificação'].map(a => `<option value="${a}" ${a === E.area ? 'selected' : ''}>${a === 'todas' ? 'Todas' : a}</option>`).join('')}</select></div>` : ''}
      <div class="seg"><label for="sel-fech">Fechamento (21 a 20)</label><select id="sel-fech">${optF}</select></div>
      <button class="bt-limpar" id="bt-limpar" title="Volta ao estado inicial (indicador 'Estado Inicial')">Limpar filtros</button>`;
    el.querySelector('#sel-fech').onchange = (e) => { E.fech = e.target.value; o.aoMudar && o.aoMudar(); topo(paginaAtual, titulo, o); };
    if (o.area) el.querySelector('#sel-area').onchange = (e) => { E.area = e.target.value; o.aoMudar && o.aoMudar(); topo(paginaAtual, titulo, o); };
    el.querySelector('#bt-limpar').onclick = () => { E.fech = ultimoComLanc; E.area = 'todas'; o.aoLimpar && o.aoLimpar(); o.aoMudar && o.aoMudar(); topo(paginaAtual, titulo, o); };
  }

  // ---------- painéis do protótipo (notas, mapa Deneb × nativo) ----------
  function paineis() {
    document.querySelectorAll('[data-painel]').forEach(b => {
      b.onclick = () => {
        const p = document.getElementById(b.dataset.painel), aberto = p.classList.contains('aberto');
        document.querySelectorAll('.painel-lateral').forEach(x => x.classList.remove('aberto'));
        document.querySelectorAll('[data-painel]').forEach(x => x.setAttribute('aria-pressed', 'false'));
        if (!aberto) { p.classList.add('aberto'); b.setAttribute('aria-pressed', 'true'); }
      };
    });
    document.querySelectorAll('.painel-lateral .fechar').forEach(b => b.onclick = () => {
      b.closest('.painel-lateral').classList.remove('aberto');
      document.querySelectorAll('[data-painel]').forEach(x => x.setAttribute('aria-pressed', 'false'));
    });
  }
  function variacoes(aoMudar) {
    document.querySelectorAll('[data-var]').forEach(b => {
      b.setAttribute('aria-pressed', String(b.dataset.var === E.v));
      b.onclick = () => { E.v = b.dataset.var; document.querySelectorAll('[data-var]').forEach(x => x.setAttribute('aria-pressed', String(x.dataset.var === E.v))); aoMudar(); };
    });
  }

  // ---------- dica ----------
  const dica = document.createElement('div'); dica.className = 'dica'; document.addEventListener('DOMContentLoaded', () => document.body.appendChild(dica));
  function dicaEm(el, html) {
    el.addEventListener('mousemove', (e) => { dica.innerHTML = typeof html === 'function' ? html() : html; dica.style.display = 'block';
      const x = Math.min(e.clientX + 14, innerWidth - dica.offsetWidth - 8), y = Math.min(e.clientY + 14, innerHeight - dica.offsetHeight - 8);
      dica.style.left = x + 'px'; dica.style.top = y + 'px'; });
    el.addEventListener('mouseleave', () => { dica.style.display = 'none'; });
  }

  // ---------- SVG ----------
  const esc = (s) => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  function svgEl(tag, at, txt) {
    const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const k in at) {
      if (at[k] == null) continue;
      if ((k === 'fill' || k === 'stroke') && String(at[k]).startsWith('var(')) e.style[k] = at[k];  // token CSS
      else e.setAttribute(k, at[k]);
    }
    if (txt != null) e.textContent = txt;
    return e;
  }

  // Componente reutilizado: barra "consumo da OC" com marcador de "vigência decorrida" (bullet de Few, sem meta).
  function barraConsumo(svg, x, y, w, h, c) {
    svg.appendChild(svgEl('rect', { x, y, width: w, height: h, fill: 'var(--border-subtle)', rx: 2 }));
    svg.appendChild(svgEl('rect', { x, y, width: Math.max(1, w * c.consumo), height: h, fill: 'var(--brand-primary)', rx: 2 }));
    const xv = x + w * c.vig;
    svg.appendChild(svgEl('line', { x1: xv, x2: xv, y1: y - 5, y2: y + h + 5, stroke: 'var(--text-primary)', 'stroke-width': 2 }));
  }
  // Componente reutilizado: mini barras de medição por fechamento (lacuna = sem lançamento; selecionado em azul)
  function miniMedicao(svg, x, y, w, h, c, escalaMax) {
    const n = c.serie.length, bw = w / n;
    c.serie.forEach((s, k) => {
      const sel = noPeriodo(s.fech);
      if (s.valor == null) {
        svg.appendChild(svgEl('line', { x1: x + k * bw + 2, x2: x + (k + 1) * bw - 2, y1: y + h, y2: y + h, stroke: sel ? 'var(--status-atencao)' : 'var(--border-subtle)', 'stroke-width': sel ? 3 : 2 }));
        return;
      }
      const bh = Math.max(1, h * s.valor / escalaMax);
      svg.appendChild(svgEl('rect', { x: x + k * bw + 2, y: y + h - bh, width: bw - 4, height: bh, fill: sel ? 'var(--brand-primary)' : 'var(--contexto)', rx: 1 }));
    });
  }

  window.M = { D, E, F, fechs, ultimoComLanc, temLanc, fechInfo, fechFim, noPeriodo, rotuloPeriodo, contrato, itensTV, resumoTV,
    topo, paineis, variacoes, escalar, dicaEm, esc, svgEl, barraConsumo, miniMedicao, PAGINAS, link };
  document.addEventListener('DOMContentLoaded', escalar);
})();
