// Protótipo da Visão geral. Dados fictícios em dados.js (gera_dados.py). Só usa o que o Deneb/nativo reproduz.
// Filtros: Período (de–até, filtra tudo), Área (destaca nas barras, filtra o resto), Tag (filtra tudo). O cartão 1 é do contrato: ignora área e tag.
// Mês de referência (cartões, frase, barras por área) = último mês do período com fechamento, ou a coluna clicada.
(function () {
  'use strict';
  const D = window.DADOS;
  const MEDIA = D.mediaMensal;                    // R$ 24 mi / 60, fixa (Q7: dono e início do contrato não informados)
  const MESES = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'];
  const TOP_AREAS = 8;

  /* ---------- palco escalado ---------- */
  const palco = document.getElementById('palco');
  const areaEl = palco.parentElement;
  let escala = 1;
  function escalar() {
    escala = Math.min(areaEl.clientWidth / 1600, areaEl.clientHeight / 900);
    palco.style.setProperty('--escala', escala);
  }
  window.addEventListener('resize', escalar); escalar();

  /* ---------- formatos pt-BR ---------- */
  const nf = (n, d) => n.toLocaleString('pt-BR', { minimumFractionDigits: d, maximumFractionDigits: d });
  const rs = v => {                               // R$ legível: mi com 2 casas, mil sem casas
    const a = Math.abs(v);
    if (a >= 1e6) return 'R$ ' + nf(v / 1e6, 2) + ' mi';
    if (a >= 1e3) return 'R$ ' + nf(v / 1e3, 0) + ' mil';
    return 'R$ ' + nf(v, 0);
  };
  const rs2 = v => 'R$ ' + nf(v, 2);
  const pct = (v, d) => nf(v * 100, d == null ? 1 : d) + '%';
  const rotMes = k => MESES[+k.slice(5) - 1] + '/' + k.slice(0, 4);
  const PEQ = new Set(['de', 'da', 'do', 'dos', 'das']);
  const nomeArea = s => s.split(' ').map(w => PEQ.has(w.toLowerCase()) ? w.toLowerCase()
      : (w.length <= 3 || /[&]/.test(w)) ? w : w.charAt(0) + w.slice(1).toLowerCase()).join(' ');
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  /* ---------- dados ---------- */
  const R = D.registros;
  const meses = [...new Set(R.map(r => r.m))].sort();
  const areas = [...new Set(R.map(r => r.a))].sort((a, b) => a.localeCompare(b, 'pt-BR'));
  const soma = (fn) => { let v = 0, q = 0, n = 0; for (const r of R) if (fn(r)) { v += r.v; q += r.q; n++; } return { v, q, n, c: q ? v / q : 0 }; };
  const totMes = {}; meses.forEach(m => totMes[m] = soma(r => r.m === m));
  const ultimo = meses[meses.length - 1];
  const PADRAO = { de: meses[0], ate: ultimo, area: null, tag: null, clique: null };
  const est = Object.assign({}, PADRAO);
  const ord = { k: 'v', desc: true };             // ordenação da tabela (clique no cabeçalho, como na tabela nativa); não entra no Limpar

  const mesesPer = () => meses.filter(m => m >= est.de && m <= est.ate);
  const mesRef = () => est.clique || mesesPer().slice().reverse().find(m => totMes[m].n) || est.ate;
  const passa = r => (!est.area || r.a === est.area) && (!est.tag || r.t === est.tag);   // área + tag (cartões 2–4, colunas, tabela)
  const temFiltro = () => !!(est.area || est.tag);
  const rotFiltro = () => [est.area && nomeArea(est.area), est.tag].filter(Boolean).join(' · ');

  /* ---------- elementos ---------- */
  const $ = id => document.getElementById(id);
  const selDe = $('selDe'), selAte = $('selAte'), selArea = $('selArea'), btnLimpar = $('limpar'), dica = $('dica');
  meses.forEach(m => { selDe.add(new Option(rotMes(m), m)); selAte.add(new Option(rotMes(m), m)); });
  selArea.add(new Option('Todas as áreas', ''));
  areas.forEach(a => selArea.add(new Option(nomeArea(a), a)));
  const ajustarClique = () => { if (est.clique && (est.clique < est.de || est.clique > est.ate)) est.clique = null; };
  selDe.addEventListener('change', () => { est.de = selDe.value; if (est.de > est.ate) est.ate = est.de; ajustarClique(); render(); });
  selAte.addEventListener('change', () => { est.ate = selAte.value; if (est.ate < est.de) est.de = est.ate; ajustarClique(); render(); });
  selArea.addEventListener('change', () => { est.area = selArea.value || null; render(); });
  btnLimpar.addEventListener('click', () => { Object.assign(est, PADRAO); fecharTag(); render(); });

  /* ---------- Tag: lista suspensa com busca (segmentador nativo com pesquisa) ---------- */
  const combo = $('combo'), tagBotao = $('tagBotao'), tagValor = $('tagValor'), tagPainel = $('tagPainel'), tagBusca = $('tagBusca'), tagLista = $('tagLista');
  function tagsDisponiveis() {                     // segmentadores se filtram entre si: só tags do período e da área
    const ms = new Set(mesesPer());
    return [...new Set(R.filter(r => ms.has(r.m) && (!est.area || r.a === est.area)).map(r => r.t))].sort((a, b) => a.localeCompare(b, 'pt-BR', { numeric: true }));
  }
  function listarTags() {
    const q = tagBusca.value.trim().toLowerCase();
    const lista = tagsDisponiveis().filter(t => !q || t.toLowerCase().includes(q));
    let h = q ? '' : `<li><button type="button" class="opc${!est.tag ? ' sel' : ''}" data-t="" role="option" aria-selected="${!est.tag}">Todas as tags</button></li>`;
    h += lista.map(t => `<li><button type="button" class="opc${t === est.tag ? ' sel' : ''}" data-t="${esc(t)}" role="option" aria-selected="${t === est.tag}">${esc(t)}</button></li>`).join('');
    tagLista.innerHTML = h || '<li class="nada">Nenhuma tag com esse texto no período e área escolhidos</li>';
  }
  function abrirTag() { tagPainel.hidden = false; tagBotao.setAttribute('aria-expanded', 'true'); tagBusca.value = ''; listarTags(); tagBusca.focus(); }
  function fecharTag() { tagPainel.hidden = true; tagBotao.setAttribute('aria-expanded', 'false'); }
  tagBotao.addEventListener('click', () => tagPainel.hidden ? abrirTag() : fecharTag());
  tagBusca.addEventListener('input', listarTags);
  tagBusca.addEventListener('keydown', ev => {
    if (ev.key === 'Escape') { fecharTag(); tagBotao.focus(); }
    else if (ev.key === 'ArrowDown') { const b = tagLista.querySelector('.opc'); if (b) { ev.preventDefault(); b.focus(); } }
    else if (ev.key === 'Enter') { const b = tagLista.querySelector('.opc'); if (b) { ev.preventDefault(); b.click(); } }
  });
  tagLista.addEventListener('keydown', ev => {
    const b = ev.target.closest('.opc'); if (!b) return;
    const todos = [...tagLista.querySelectorAll('.opc')], i = todos.indexOf(b);
    if (ev.key === 'ArrowDown' && todos[i + 1]) { ev.preventDefault(); todos[i + 1].focus(); }
    if (ev.key === 'ArrowUp') { ev.preventDefault(); (todos[i - 1] || tagBusca).focus(); }
    if (ev.key === 'Escape') { fecharTag(); tagBotao.focus(); }
  });
  tagLista.addEventListener('click', ev => {
    const b = ev.target.closest('.opc'); if (!b) return;
    est.tag = b.dataset.t || null; fecharTag(); tagBotao.focus(); render();
  });
  document.addEventListener('pointerdown', ev => { if (!tagPainel.hidden && !combo.contains(ev.target)) fecharTag(); });

  /* ---------- atualização no lugar (permite a transição curta de ~150 ms; só no protótipo) ---------- */
  function morph(dest, src) {
    for (const a of [...dest.attributes]) if (!src.hasAttribute(a.name)) dest.removeAttribute(a.name);
    for (const a of [...src.attributes]) if (dest.getAttribute(a.name) !== a.value) dest.setAttribute(a.name, a.value);
    const dc = dest.childNodes, sc = src.childNodes;
    if (dc.length !== sc.length) { dest.innerHTML = src.innerHTML; return; }
    for (let i = 0; i < sc.length; i++) {
      const d = dc[i], n = sc[i];
      if (d.nodeType !== n.nodeType || d.nodeName !== n.nodeName) { d.replaceWith(n.cloneNode(true)); continue; }
      if (n.nodeType === 3) { if (d.nodeValue !== n.nodeValue) d.nodeValue = n.nodeValue; } else morph(d, n);
    }
  }
  function atualizar(el, html, raiz) {
    const t = document.createElement('div'); t.innerHTML = html;
    if (raiz) { const n = t.firstElementChild; n.id = el.id; n.setAttribute('role', 'img'); n.setAttribute('aria-label', el.getAttribute('aria-label')); morph(el, n); } else morph(el, t);
  }

  /* ---------- dica (detalhe sob demanda) ---------- */
  function mostrarDica(ev, html) {
    dica.innerHTML = html; dica.style.display = 'block';
    const p = palco.getBoundingClientRect();
    let x = (ev.clientX - p.left) / escala + 14, y = (ev.clientY - p.top) / escala + 14;
    if (x + 340 > 1590) x = (ev.clientX - p.left) / escala - 354;
    dica.style.left = x + 'px'; dica.style.top = y + 'px';
  }
  const esconderDica = () => { dica.style.display = 'none'; };

  /* ---------- eventos delegados (os elementos persistem entre renders) ---------- */
  const svgMes = $('grafMes');
  const colDe = ev => ev.target.closest && ev.target.closest('.col');
  const clicarMes = m => { est.clique = est.clique === m ? null : m; render(); };   // 2º clique na mesma coluna limpa (como no Deneb)
  svgMes.addEventListener('click', ev => { const g = colDe(ev); if (g) clicarMes(g.dataset.m); });
  svgMes.addEventListener('keydown', ev => { const g = colDe(ev); if (g && (ev.key === 'Enter' || ev.key === ' ')) { ev.preventDefault(); clicarMes(g.dataset.m); } });
  svgMes.addEventListener('mousemove', ev => {
    const g = colDe(ev); if (!g) return esconderDica();
    const m = g.dataset.m, t = totMes[m], a = temFiltro() ? soma(x => x.m === m && passa(x)) : null;
    mostrarDica(ev, `<b>${rotMes(m)}</b><br>Total: ${rs2(t.v)}<br>${nf(t.v / MEDIA * 100, 1)}% da média mensal · ${t.n} fechamentos<br>${nf(t.q, 0)} m² · ${rs2(t.c)}/m²` +
      (a ? `<br><b>${esc(rotFiltro())}:</b> ${rs2(a.v)} (${a.n} fechamentos)` : ''));
  });
  svgMes.addEventListener('mouseleave', esconderDica);
  const boxArea = $('barrasArea');
  const linhaDe = ev => ev.target.closest && ev.target.closest('.linha[data-a]');
  boxArea.addEventListener('click', ev => { const b = linhaDe(ev); if (b) { est.area = est.area === b.dataset.a ? null : b.dataset.a; render(); } });
  boxArea.addEventListener('mousemove', ev => {
    const b = linhaDe(ev); if (!b) return esconderDica();
    const o = ultimoPorA[b.dataset.a];
    mostrarDica(ev, `<b>${nomeArea(b.dataset.a)}</b> · ${rotMes(mesRef())}${est.tag ? ' · ' + esc(est.tag) : ''}<br>${o ? `${rs2(o.v)} · ${o.n} fechamentos<br>${nf(o.q, 0)} m²` : 'sem fechamentos no mês'}`);
  });
  boxArea.addEventListener('mouseleave', esconderDica);
  let ultimoPorA = {};

  /* ---------- Δ (sem meta: texto + seta, cor neutra) ---------- */
  function delta(atual, ref, fmtAbs, rotRef) {
    if (ref == null || ref === 0) return 'sem consumo ' + rotRef + ' para comparar';
    const d = atual - ref, s = d >= 0 ? '▲' : '▼';
    return `${s} ${fmtAbs(Math.abs(d))} · ${pct(Math.abs(d / ref))} ${d >= 0 ? 'acima' : 'abaixo'} ${rotRef}`;
  }

  /* ---------- render ---------- */
  function render() {
    selDe.value = est.de; selAte.value = est.ate; selArea.value = est.area || '';
    tagValor.textContent = est.tag || 'Todas as tags';
    tagBotao.classList.toggle('ativo', !!est.tag);
    btnLimpar.disabled = est.de === PADRAO.de && est.ate === PADRAO.ate && !est.area && !est.tag && !est.clique;
    esconderDica();
    const mk = mesRef();
    const i = meses.indexOf(mk), ant = i > 0 ? meses[i - 1] : null;   // mês anterior do calendário, mesmo fora do período
    const cont = totMes[mk];                                  // contrato: sempre todas as áreas e tags
    const atual = soma(r => r.m === mk && passa(r));
    const prev = ant ? soma(r => r.m === ant && passa(r)) : null;

    resumo(mk, cont, atual);
    kpis(mk, cont, atual, prev, ant);
    graficoMes(mk);
    barrasArea(mk);
    tabela();
    $('fonte').innerHTML = `Dados até <b>${rotMes(ultimo)}</b> (último fechamento na planilha) · fonte: Consumo Pintura.xlsx (SharePoint, pasta Pintura; cópia local de 29/10/2026)<br>` +
      `Consumo = valor executado dos cabeçalhos de OS, por mês de fechamento · média mensal do contrato = R$ 24 mi ÷ 60 meses (valor fixo, R$ ${nf(MEDIA, 2)}); início do contrato a confirmar`;
  }

  function resumo(mk, cont, atual) {
    const share = cont.v ? atual.v / cont.v : 0;
    const porA = {}; R.forEach(r => { if (r.m === mk) porA[r.a] = (porA[r.a] || 0) + r.v; });
    const top = Object.entries(porA).sort((a, b) => b[1] - a[1])[0];
    let t;
    if (temFiltro()) t = `<b>${rotMes(mk)} · ${esc(rotFiltro())}:</b> ${atual.n ? rs(atual.v) + ', ' + (share > 0 && share < 0.005 ? '<1%' : pct(share, 0)) + ' do consumo do mês.' : semFech(mk)}`;
    else t = `<b>${rotMes(mk)}:</b> consumo de ${rs(cont.v)}; ${nomeArea(top[0])} concentra ${pct(top[1] / cont.v, 0)} do mês.`;
    $('resumo').innerHTML = t;
  }

  function semFech(mk) {                         // tag/área sem fechamento no mês de referência: aponta o último mês com fechamento
    const ult = meses.filter(m => m < mk).reverse().find(m => R.some(r => r.m === m && passa(r)));
    return 'nenhum fechamento no mês' + (ult ? `; o último foi em ${rotMes(ult)} (${rs(soma(r => r.m === ult && passa(r)).v)}).` : '.');
  }

  function kpis(mk, cont, atual, prev, ant) {
    const dm = cont.v - MEDIA, sinal = dm >= 0 ? '▲' : '▼';
    // nomes dos filtros ficam na frase-resumo e nos segmentadores; aqui só o aviso curto (sem repetir o nome 3 vezes)
    const f = est.area && est.tag ? 'área e tag filtradas' : est.area ? 'área filtrada' : est.tag ? 'tag filtrada' : '';
    const semAnt = prev && !prev.n;
    const rotPrev = ant ? 'mês anterior (' + MESES[+ant.slice(5) - 1] + ')' : 'mês anterior';
    const cards = [
      { t: 'Consumo do mês vs média', tag: temFiltro() ? 'todas as áreas e tags' : '', n: sinal + ' ' + rs(Math.abs(dm)),
        a: `Executado ${rs(cont.v)} · média ${rs(MEDIA)}`,
        b: `${pct(Math.abs(dm / MEDIA))} ${dm >= 0 ? 'acima' : 'abaixo'} da média mensal`, forte: true },
      { t: 'Valor executado', tag: f, n: rs(atual.v), a: !prev ? 'primeiro mês da base' : semAnt ? `sem fechamento no ${rotPrev}` : `${rotPrev}: ${rs(prev.v)}`,
        b: prev && !semAnt ? delta(atual.v, prev.v, rs, 'do mês anterior') : '' },
      { t: 'm² executados', tag: f, n: nf(atual.q, 0) + ' m²', a: !prev ? 'primeiro mês da base' : semAnt ? `sem fechamento no ${rotPrev}` : `${rotPrev}: ${nf(prev.q, 0)} m²`,
        b: prev && !semAnt ? delta(atual.q, prev.q, v => nf(v, 0) + ' m²', 'do mês anterior') : '' },
      { t: 'Custo por m²', tag: f, n: atual.q ? rs2(atual.c) : '—', a: prev && prev.q ? `${rotPrev}: ${rs2(prev.c)}` : semAnt ? `sem fechamento no ${rotPrev}` : 'sem m² no mês anterior',
        b: prev && prev.q && atual.q ? delta(atual.c, prev.c, rs2, 'do mês anterior') : '' },
    ];
    $('kpis').innerHTML = cards.map(c => `<div class="kpi"><div class="t"><span>${c.t}</span><small title="${c.tag}">${c.tag}</small></div>` +
      `<div class="n">${c.n}</div><div class="l">${c.a}</div><div class="l d${c.forte ? ' forte' : ''}">${c.b}</div></div>`).join('');
  }

  /* ---------- colunas mensais do período + faixa neutra + linha da média + anotação (Deneb) ---------- */
  const FAIXA = '#F1F6F9';                                      // 3,02:1 com a coluna #6791C0; neutra, não é alerta (não há regra de segurar/liberar)
  function graficoMes(mk) {
    const ms = mesesPer(), filtrado = temFiltro();
    $('tMes').innerHTML = `<span>Consumo por mês vs média do contrato <small>R$ mi · ${ms.length > 1 ? rotMes(ms[0]) + ' a ' + rotMes(ms[ms.length - 1]) : rotMes(ms[0])} · clique filtra o mês${filtrado ? ' · cheia = filtro, contorno = total' : ''}</small></span>`;
    const W = 968, H = 186, esq = 4, dir = 150, topo = 34, base = H - 40;
    const largura = (W - esq - dir) / ms.length, bw = 54;
    const dom = Math.max(MEDIA, ...ms.map(m => totMes[m].v)) * 1.06, y = v => base - (v / dom) * (base - topo);
    const ym = y(MEDIA);
    let s = `<svg viewBox="0 0 ${W} ${H}">`;
    s += `<rect class="faixa" x="${esq}" y="${topo - 8}" width="${W - esq - 4}" height="${ym - topo + 8}" fill="${FAIXA}" pointer-events="none"/>`;   // faixa acima da média
    s += `<line x1="${esq}" x2="${W - dir + 8}" y1="${base}" y2="${base}" stroke="#E3EBF0"/>`;          // eixo desde zero
    let rotulos = '';
    ms.forEach((m, k) => {
      const x = esq + k * largura + (largura - bw) / 2, tot = totMes[m].v, sel = m === mk;
      const parte = filtrado ? soma(r => r.m === m && passa(r)).v : tot;
      const apagada = est.clique && !sel;                               // filtro cruzado: as outras colunas esmaecem
      const cor = sel ? '#0057A5' : '#6791C0';
      let g = `<g class="col${sel ? ' sel' : ''}${apagada ? ' apagada' : ''}" data-m="${m}" tabindex="0" role="button" aria-pressed="${est.clique === m}" aria-label="${rotMes(m)}: ${rs(tot)}">`;
      g += `<rect x="${esq + k * largura}" y="0" width="${largura}" height="${base + 36}" fill="transparent"/>`; // alvo de clique
      g += `<rect class="contorno" x="${x}" y="${filtrado ? y(tot) : base}" width="${bw}" height="${filtrado ? base - y(tot) : 0}" fill="#E6EEF6" stroke="#6791C0" stroke-opacity="${filtrado ? 1 : 0}" fill-opacity="${filtrado ? 1 : 0}"/>`;
      g += `<rect class="barra" x="${x}" y="${y(parte)}" width="${bw}" height="${Math.max(0, base - y(parte))}" fill="${cor}"/>`;
      const yl = y(tot) - 6;
      rotulos += `<text class="rot" data-m="${m}" pointer-events="none" x="${x + bw / 2}" y="${yl}" text-anchor="middle" font-size="14" ${sel ? 'font-weight="bold"' : ''} fill="#163247" stroke="${yl < ym ? FAIXA : '#fff'}" stroke-width="4" paint-order="stroke">${nf(tot / 1e6, 2)}</text>`;
      g += `<text x="${x + bw / 2}" y="${base + 18}" text-anchor="middle" font-size="14" ${sel ? 'font-weight="bold"' : ''} fill="${sel ? '#0057A5' : '#566978'}">${MESES[+m.slice(5) - 1]}</text>`;
      g += `<rect class="sublinha" x="${x + 8}" y="${base + 24}" width="${bw - 16}" height="3" fill="#0057A5" fill-opacity="${sel ? 1 : 0}"/>`;
      g += '</g>';
      s += g;
    });
    // anotação do mês de referência: texto calculado dos dados (nunca fixo)
    const ks = ms.indexOf(mk), xs = esq + ks * largura + largura / 2, ya = y(totMes[mk].v) - 24;
    const ancora = ms.length === 1 ? 'middle' : ks === 0 ? 'start' : ks >= ms.length - 2 ? 'end' : 'middle';   // não invade o rótulo da média nem sai do quadro
    const xa = ms.length === 1 ? xs : ks === 0 ? esq + (largura - bw) / 2 : ks >= ms.length - 2 ? xs + bw / 2 : xs;
    s += `<text class="nota" pointer-events="none" x="${xa}" y="${ya}" text-anchor="${ancora}" font-size="14" font-weight="bold" fill="#0057A5" stroke="${ya < ym ? FAIXA : '#fff'}" stroke-width="4" paint-order="stroke">${pct(totMes[mk].v / MEDIA)} da média</text>`;
    s += `<line x1="${esq}" x2="${W - dir + 8}" y1="${ym}" y2="${ym}" stroke="#566978" stroke-width="2" stroke-dasharray="6 4" pointer-events="none"/>`;
    s += `<text x="${W - dir + 16}" y="${ym - 6}" font-size="14" fill="#566978" pointer-events="none">acima da média</text>` +
         `<text x="${W - dir + 16}" y="${ym + 16}" font-size="14" fill="#566978" pointer-events="none">Média mensal</text>` +
         `<text x="${W - dir + 16}" y="${ym + 34}" font-size="14" font-weight="bold" fill="#566978" pointer-events="none">${rs(MEDIA)}</text>`;
    s += rotulos + '</svg>';
    atualizar($('grafMes'), s, true);
  }

  /* ---------- barras por área (Deneb): top 8 + demais; respeitam a tag; a área só destaca ---------- */
  function barrasArea(mk) {
    const ar = est.area, tg = est.tag;
    const porA = {}; R.forEach(r => { if (r.m === mk && (!tg || r.t === tg)) { const o = porA[r.a] || (porA[r.a] = { a: r.a, v: 0, n: 0, q: 0 }); o.v += r.v; o.n++; o.q += r.q; } });
    const lista = Object.values(porA).sort((a, b) => b.v - a.v);
    const total = totMes[mk].v;                                   // % sempre do consumo do mês (todas as áreas e tags)
    let linhas = lista.slice(0, TOP_AREAS), resto = lista.slice(TOP_AREAS);
    if (ar && !linhas.some(o => o.a === ar)) {                    // área filtrada fora do top 8 continua visível
      const o = resto.find(o => o.a === ar) || { a: ar, v: 0, n: 0, q: 0 };
      linhas.push(o); resto = resto.filter(x => x.a !== ar);
    }
    $('tArea').innerHTML = `<span>Consumo por área em ${rotMes(mk)} <small>% do mês · clique destaca</small></span>`;
    ultimoPorA = porA;
    if (!lista.length) { boxArea.innerHTML = `<p class="vazio">Nenhum fechamento da tag ${esc(tg)} em ${rotMes(mk)}.</p>`; return; }
    const max = Math.max(...linhas.map(o => o.v), 1);
    const h = Math.min(26, Math.floor(186 / (linhas.length + (resto.length ? 1 : 0))));
    let html = linhas.map(o => linhaHtml(o, max, total, h, false)).join('');
    if (resto.length) {
      const o = { a: `Demais áreas (${resto.length})`, v: resto.reduce((s, x) => s + x.v, 0), n: resto.reduce((s, x) => s + x.n, 0), q: 0 };
      html += linhaHtml(o, max, total, h, true);
    }
    atualizar(boxArea, html);
  }
  function linhaHtml(o, max, total, h, agreg) {
    const sel = est.area === o.a, suave = est.area && !sel && !agreg;
    const p = total ? o.v / total : 0;
    const w = (o.v / max) * 100;
    const pt = p > 0 && p < 0.005 ? '<1%' : pct(p, 0);
    const attrs = agreg ? 'tabindex="-1"' : `data-a="${o.a}" aria-pressed="${sel}"`;
    return `<button type="button" class="linha${sel ? ' sel' : ''}${suave ? ' suave' : ''}${agreg ? ' agreg' : ''}" style="height:${h}px" ${attrs}>` +
      `<span class="nome" title="${agreg ? o.a : nomeArea(o.a)}">${agreg ? o.a : nomeArea(o.a)}</span><span class="trilho"><i style="width:${w}%"></i></span>` +
      `<span class="val">${rs(o.v)}</span><span class="pct">${pt}</span></button>`;
  }

  /* ---------- tabela com todos os fechamentos (Tabela NATIVA: rolagem, cabeçalho fixo, ordenação, exportar) ---------- */
  const custo = r => r.q ? r.v / r.q : null;
  const COLS = [
    { k: 'os', t: 'OS', w: 64, f: r => esc(r.os) },
    { k: 'wo', t: 'WO', w: 116, f: r => esc(r.wo) },
    { k: 'm', t: 'Mês', w: 84, f: r => rotMes(r.m) },
    { k: 'a', t: 'Área', w: 176, f: r => nomeArea(r.a) },
    { k: 't', t: 'Tag', w: 216, f: r => esc(r.t) },
    { k: 'd', t: 'Descrição do orçamento', w: 0, f: r => esc(r.d || '—') },
    { k: 'v', t: 'Executado (R$)', w: 150, num: true, f: r => nf(r.v, 2) },
    { k: 'q', t: 'm²', w: 80, num: true, f: r => nf(r.q, 0) },
    { k: 'c', t: 'R$/m²', w: 84, num: true, f: r => custo(r) == null ? '—' : nf(custo(r), 2) },
  ];
  const valorOrd = (r, k) => k === 'c' ? (custo(r) == null ? -1 : custo(r)) : r[k];
  function comparar(a, b) {
    const x = valorOrd(a, ord.k), y = valorOrd(b, ord.k);
    const c = typeof x === 'number' ? x - y : String(x).localeCompare(String(y), 'pt-BR', { numeric: true });
    return ord.desc ? -c : c;
  }
  const tab = $('tab');
  tab.addEventListener('click', ev => {
    const th = ev.target.closest('th[data-k]'); if (!th) return;
    const k = th.dataset.k, num = COLS.find(c => c.k === k).num;
    if (ord.k === k) ord.desc = !ord.desc; else { ord.k = k; ord.desc = !!num; }
    tabela();
  });
  function tabela() {
    const ms = est.clique ? [est.clique] : mesesPer(), set = new Set(ms);
    const itens = R.filter(r => set.has(r.m) && passa(r)).sort(comparar);
    const per = ms.length > 1 ? `${rotMes(ms[0])} a ${rotMes(ms[ms.length - 1])}` : rotMes(ms[0]);
    $('tTab').innerHTML = `<span>Fechamentos de ${per}</span><small>${nf(itens.length, 0)} ${itens.length === 1 ? 'fechamento' : 'fechamentos'}</small>`;
    let h = `<colgroup>${COLS.map(c => `<col${c.w ? ` style="width:${c.w}px"` : ''}>`).join('')}</colgroup><thead><tr>` +
      COLS.map(c => `<th data-k="${c.k}" class="${c.num ? 'num' : ''}${ord.k === c.k ? ' ord' : ''}" aria-sort="${ord.k === c.k ? (ord.desc ? 'descending' : 'ascending') : 'none'}">${c.t}${ord.k === c.k ? (ord.desc ? ' ▼' : ' ▲') : ''}</th>`).join('') + '</tr></thead><tbody>';
    if (!itens.length) h += `<tr><td class="vazio" colspan="${COLS.length}">Nenhum fechamento com estes filtros. Amplie o período ou limpe os filtros.</td></tr>`;
    else h += itens.map(r => '<tr>' + COLS.map(c => `<td${c.num ? ' class="num"' : ''}>${c.f(r)}</td>`).join('') + '</tr>').join('');
    tab.innerHTML = h + '</tbody>';
  }

  // Atalho de teste/captura: index.html#de=2026-01&ate=2026-10&mes=2026-09&area=DIGESTÃO&tag=EQ-275-PIN-01
  const hs = new URLSearchParams(decodeURIComponent(location.hash.slice(1)));
  if (meses.includes(hs.get('de'))) est.de = hs.get('de');
  if (meses.includes(hs.get('ate')) && hs.get('ate') >= est.de) est.ate = hs.get('ate');
  if (meses.includes(hs.get('mes')) && hs.get('mes') >= est.de && hs.get('mes') <= est.ate) est.clique = hs.get('mes');
  if (areas.includes(hs.get('area'))) est.area = hs.get('area');
  if (R.some(r => r.t === hs.get('tag'))) est.tag = hs.get('tag');
  render();
  if (hs.has('busca')) { abrirTag(); tagBusca.value = hs.get('busca'); listarTags(); }   // captura da lista de tags aberta
})();
