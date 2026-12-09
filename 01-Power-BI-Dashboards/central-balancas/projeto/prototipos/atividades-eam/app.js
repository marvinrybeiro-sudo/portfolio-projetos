/* Protótipo da página "Atividades eAM" (Central de Balanças), 23/11/2026.
   Fonte: relatórios do Orbit em basesorbit\ (Quasar, Activities Routing, WOs, Asset Routes), 95 atividades CS-CALIB.
   Só o que o Deneb/nativo reproduz: barras, textos, linhas e retângulos em SVG; clique = filtro cruzado; sem animação. */
(function () {
  'use strict';
  const D = window.DADOS, A = D.atividades, W = D.wos;
  const Q = new URLSearchParams(location.search);
  window.__erros = [];
  window.addEventListener('error', (e) => { window.__erros.push(String(e.message)); document.body.setAttribute('data-erros', window.__erros.join(' | ')); });

  // ---------- tokens EMPRESAX ----------
  const C = { azul: '#0057A5', titulo: '#123E60', texto: '#163247', sec: '#566978', borda: '#E3EBF0', bordaAzul: '#C5D8EA', bloco: '#E6EFF8', pagina: '#F3F7F9', atencao: '#8A5A00' };
  const NS = 'http://www.w3.org/2000/svg';
  const f2 = (n) => String(n).padStart(2, '0');
  const dBR = (iso) => iso ? iso.slice(8, 10) + '/' + iso.slice(5, 7) + '/' + iso.slice(0, 4) : '—';
  const dCurta = (iso) => iso.slice(8, 10) + '/' + iso.slice(5, 7);
  const fmt = (v) => new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 }).format(v);
  const int = (v) => new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 }).format(v);
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const regua = document.createElement('canvas').getContext('2d');
  const larg = (t, px, bold) => { regua.font = `${bold ? 'bold ' : ''}${px}px Arial`; return regua.measureText(t).width; };
  function corta(t, w, px, bold) {
    if (larg(t, px, bold) <= w) return t;
    let s = t; while (s.length > 1 && larg(s + '…', px, bold) > w) s = s.slice(0, -1);
    return s + '…';
  }
  const NOME_PER = { 7: 'semanal', 84: 'trimestral', 168: 'semestral', 336: 'anual' };
  const NOME_TIPO = { balanca: 'balança', rota: 'rota de pesos', semanal: 'atendimento semanal' };
  const MES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];

  // ---------- SVG mínimo ----------
  function raiz(id) { const s = document.getElementById(id); s.innerHTML = ''; return s; }
  function no(pai, tag, at, txt) {
    const e = document.createElementNS(NS, tag);
    for (const k in at) if (at[k] != null) e.setAttribute(k, at[k]);
    if (txt != null) e.textContent = txt;
    pai.appendChild(e); return e;
  }
  const rect = (p, x, y, w, h, fill, extra) => no(p, 'rect', Object.assign({ x, y, width: Math.max(0, w), height: Math.max(0, h), fill }, extra || {}));
  // texto: tam 14/16/20/40 (px); âncora start/end/middle
  const txt = (p, x, y, t, tam, fill, extra) => no(p, 'text', Object.assign({ x, y, 'font-size': tam, fill, 'font-family': 'Arial, Helvetica, sans-serif' }, extra || {}), t);

  // ---------- dados derivados ----------
  const wosDe = {}; for (const a of A) wosDe[a.id] = [];
  for (const w of W) wosDe[w.a].push(w);
  const mesDe = (a) => a.prox.slice(0, 7);
  const nomeMes = (k) => MES[Number(k.slice(5)) - 1];
  const meses = [...new Set(A.map(mesDe))].sort();
  const alvoBusca = (a) => (a.cod + ' ' + a.ativo + ' ' + a.nome + ' ' + a.desc + ' ' + wosDe[a.id].map((w) => w.no).join(' ')).toLowerCase();
  const ALVOS = new Map(A.map((a) => [a.id, alvoBusca(a)]));

  // ---------- estado (o que o Power BI guardaria como seleção/filtros) ----------
  const st = { per: new Set(), dir: new Set(), mes: new Set(), extra: null, busca: '', sel: null, rolagem: 0 };
  const DIM = { per: (a) => a.per, dir: (a) => a.dir, mes: mesDe };
  function filtradas(ignora) {
    const b = st.busca.trim().toLowerCase();
    return A.filter((a) => {
      for (const d of ['per', 'dir', 'mes']) if (d !== ignora && st[d].size && !st[d].has(DIM[d](a))) return false;
      if (st.extra && !st.extra.ids.has(a.id)) return false;
      if (b && !ALVOS.get(a.id).includes(b)) return false;
      return true;
    });
  }
  const temFiltro = () => st.per.size || st.dir.size || st.mes.size || st.extra || st.busca.trim();
  function alterna(dim, v, ev) {
    const s = st[dim];
    if (ev && (ev.ctrlKey || ev.shiftKey || ev.metaKey)) { s.has(v) ? s.delete(v) : s.add(v); }
    else if (s.size === 1 && s.has(v)) s.clear(); else { s.clear(); s.add(v); }
    st.rolagem = 0; desenha();
  }

  // ---------- dica ----------
  const dica = document.getElementById('dica'), palco = document.getElementById('palco');
  function mostraDica(ev, texto) {
    dica.textContent = texto; dica.hidden = false;
    const r = palco.getBoundingClientRect(), e = r.width / 1600;
    let x = (ev.clientX - r.left) / e + 14, y = (ev.clientY - r.top) / e + 14;
    const w = dica.offsetWidth, h = dica.offsetHeight;
    if (x + w > 1590) x = (ev.clientX - r.left) / e - w - 14;
    if (y + h > 890) y = (ev.clientY - r.top) / e - h - 14;
    dica.style.left = Math.max(4, x) + 'px'; dica.style.top = Math.max(4, y) + 'px';
  }
  palco.addEventListener('mousemove', (ev) => {
    const t = ev.target.closest && ev.target.closest('[data-dica]');
    if (t) mostraDica(ev, t.getAttribute('data-dica')); else dica.hidden = true;
  });
  palco.addEventListener('mouseleave', () => { dica.hidden = true; });

  // ---------- composição de blocos ----------
  function titulo(p, t, sub, subCor) {
    txt(p, 16, 30, t, 20, C.titulo, { 'font-weight': 'bold' });
    if (sub) txt(p, 16, 50, sub, 14, subCor || C.sec);
  }
  const contaTipos = (lista) => {
    const n = { balanca: 0, rota: 0, semanal: 0 }; for (const a of lista) n[a.tipo]++; return n;
  };
  const textoTipos = (lista) => { const n = contaTipos(lista); return [n.balanca && `${n.balanca} balança${n.balanca > 1 ? 's' : ''}`, n.rota && `${n.rota} rota${n.rota > 1 ? 's' : ''}`, n.semanal && `${n.semanal} semanal`].filter(Boolean).join(' · '); };

  // ===== KPIs (Deneb: eam-kpis.json) =====
  function kpis() {
    const s = raiz('kpis'), fa = filtradas(null), ids = new Set(fa.map((a) => a.id));
    const ws = W.filter((w) => ids.has(w.a));
    const cobertas = fa.filter((a) => wosDe[a.id].length).length;
    const extras = ws.filter((w) => w.ciclo > 1 && A[w.a].tipo !== 'semanal');
    const atvExtras = new Set(extras.map((w) => w.a)).size;
    const stat = [...new Set(ws.map((w) => w.status))];
    const hh = fa.reduce((t, a) => t + a.hh, 0), pesos = fa.reduce((t, a) => t + a.pesos, 0);
    const nRotas = fa.filter((a) => a.tipo === 'rota').length;
    const cards = [
      ['Atividades CS-CALIB', int(fa.length), textoTipos(fa).replace('balanças', 'bal.').replace('balança', 'bal.')],
      ['Ordens de serviço (WO)', int(ws.length), stat.length === 1 ? `todas ${stat[0]}` : stat.length ? `${stat.length} status` : 'nenhuma'],
      ['Cobertura de WO', `${int(cobertas)} de ${int(fa.length)}`, 'atividades com WO'],
      ['HH por ciclo', fmt(hh), 'soma de 1 execução de cada'],
      ['WOs de 2º+ ciclo', int(extras.length), extras.length ? `próximos ciclos · ${atvExtras} atividades` : 'apenas 1º ciclo'],
      ['Pesos nas rotas', int(pesos), `em ${nRotas} rota${nRotas === 1 ? '' : 's'}`],
    ];
    const g = 12, w = (1552 - g * 5) / 6;
    cards.forEach((c, i) => {
      const x = i * (w + g), gp = no(s, 'g', {});
      rect(gp, x + 0.5, 0.5, w - 1, 99, '#FFFFFF', { rx: 6, stroke: C.borda });
      txt(gp, x + 16, 28, c[0], 14, C.sec);
      txt(gp, x + 16, 70, c[1], 40, C.titulo, { 'font-weight': 'bold' });
      txt(gp, x + 16, 90, corta(c[2], w - 32, 14), 14, C.sec);
    });
  }

  // ===== barras horizontais (periodicidade, diretoria) =====
  function barras(id, dim, tit, sub, itens, textoDica) {
    const s = raiz(id); titulo(s, tit, sub);
    const filtro = st[dim], base = filtradas(dim);
    const maxTotal = Math.max(...itens.map((k) => A.filter((a) => DIM[dim](a) === k.chave).length));
    const x0 = 150, wMax = 168, y0 = 62, ln = 34;
    itens.forEach((k, i) => {
      const y = y0 + i * ln, sel = filtro.has(k.chave), apagado = filtro.size && !sel;
      const doGrupo = base.filter((a) => DIM[dim](a) === k.chave), n = doGrupo.length;
      const g = no(s, 'g', { class: 'clicavel', 'data-dica': textoDica(k, doGrupo), opacity: apagado ? 0.4 : 1, tabindex: 0, role: 'button', 'aria-pressed': sel, 'aria-label': `${k.rotulo}: ${n}` });
      rect(g, 8, y - 4, 356, 30, sel ? C.bloco : 'transparent', { rx: 4 });
      txt(g, 16, y + 17, k.rotulo, 16, sel ? C.azul : C.texto, { 'font-weight': sel ? 'bold' : 'normal' });
      const w = Math.round(wMax * n / maxTotal);
      rect(g, x0, y + 1, Math.max(n ? 3 : 0, w), 18, C.azul, { rx: 2 });
      txt(g, x0 + Math.max(n ? 3 : 0, w) + 8, y + 17, int(n), 16, C.texto, { 'font-weight': 'bold' });
      g.addEventListener('click', (ev) => alterna(dim, k.chave, ev));
      g.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); alterna(dim, k.chave, ev); } });
    });
  }
  const hhDe = (l) => l.reduce((t, a) => t + a.hh, 0);
  function periodicidade() {
    const itens = [7, 84, 168, 336].map((p) => ({ chave: p, rotulo: `${p} d · ${NOME_PER[p]}` }));
    barras('per', 'per', 'Periodicidade', 'intervalo cadastrado no eAM', itens,
      (k, l) => `${k.rotulo}\n${l.length} atividades (${textoTipos(l) || 'nenhuma'})\n${fmt(hhDe(l))} HH por ciclo`);
  }
  function diretoria() {
    const ord = [...new Set(A.map((a) => a.dir))].sort((x, y) => A.filter((a) => a.dir === y).length - A.filter((a) => a.dir === x).length);
    barras('dir', 'dir', 'Diretoria', 'pela sigla do código da atividade', ord.map((d) => ({ chave: d, rotulo: d })),
      (k, l) => `${k.rotulo}\n${l.length} atividades (${textoTipos(l) || 'nenhuma'})\n${fmt(hhDe(l))} HH por ciclo`);
  }

  // ===== próxima execução por mês (colunas) =====
  function porMes() {
    const s = raiz('mes'); titulo(s, 'Próxima execução', 'mês da data cadastrada no Quasar');
    const base = filtradas('mes'), maxTotal = Math.max(...meses.map((m) => A.filter((a) => mesDe(a) === m).length));
    const slot = 340 / meses.length, bw = 20, y0 = 172, altMax = 80;
    meses.forEach((m, i) => {
      const doMes = base.filter((a) => mesDe(a) === m), n = doMes.length, sel = st.mes.has(m), apagado = st.mes.size && !sel;
      const x = 16 + i * slot, h = Math.round(altMax * n / maxTotal);
      const g = no(s, 'g', { class: 'clicavel', 'data-dica': `${nomeMes(m)}/${m.slice(0, 4)}\n${n} atividades (${textoTipos(doMes) || 'nenhuma'})`, opacity: apagado ? 0.4 : 1, tabindex: 0, role: 'button', 'aria-pressed': sel, 'aria-label': `${nomeMes(m)}/${m.slice(0, 4)}: ${n}` });
      rect(g, x, 66, slot, 140, sel ? C.bloco : 'transparent', { rx: 4 });
      rect(g, x + (slot - bw) / 2, y0 - h, bw, h, C.azul, { rx: 2 });
      if (n) txt(g, x + slot / 2, y0 - h - 6, int(n), 14, C.texto, { 'text-anchor': 'middle', 'font-weight': 'bold' });
      txt(g, x + slot / 2, y0 + 18, nomeMes(m), 14, sel ? C.azul : C.sec, { 'text-anchor': 'middle', 'font-weight': sel ? 'bold' : 'normal' });
      g.addEventListener('click', (ev) => alterna('mes', m, ev));
      g.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); alterna('mes', m, ev); } });
    });
    rect(s, 16, y0, 340, 1, C.bordaAzul);
    const anos = [...new Set(meses.map((m) => m.slice(0, 4)))];
    anos.forEach((an, k) => { const ix = meses.map((m, i) => (m.startsWith(an) ? i : -1)).filter((i) => i >= 0), x1 = 16 + ix[0] * slot, x2 = 16 + (ix[ix.length - 1] + 1) * slot; txt(s, k === 0 && ix.length === 1 ? x2 : (x1 + x2) / 2, y0 + 38, an, 14, C.sec, { 'text-anchor': k === 0 && ix.length === 1 ? 'end' : 'middle' }); });
  }

  // ===== configuração padrão (a regra e as exceções) =====
  function moda(valores) {
    const m = new Map(); for (const v of valores) m.set(v, (m.get(v) || 0) + 1);
    const [v, n] = [...m.entries()].sort((a, b) => b[1] - a[1])[0]; return { valor: v, n, total: valores.length, outros: [...m.entries()].filter(([k]) => k !== v) };
  }
  function excecaoWO(campo, v) {
    const ws = W.filter((w) => w[campo] === v), ids = [...new Set(ws.map((w) => w.a))];
    const onde = ids.length === 1 ? A[ids[0]].nome : `${ids.length} atividades`;
    return { ids: new Set(ids), nWO: ws.length, texto: `${ws.length} ${campo === 'dept' ? 'em ' : ''}${v} · ${onde}`, wos: ws };
  }
  function config() {
    const s = raiz('cfg'); titulo(s, 'Configuração padrão no eAM', 'o que se repete e onde há exceção');
    let y = 70;
    const grupo = (t) => { txt(s, 16, y + 4, t, 14, C.sec, { 'font-weight': 'bold' }); rect(s, 16, y + 12, 368, 1, C.borda); y += 30; };
    const linha = (rot, val, exc) => {
      txt(s, 16, y + 4, rot, 14, C.sec); txt(s, 196, y + 4, val, 16, C.texto, { 'font-weight': 'bold' });
      if (!exc) { y += 28; return; }
      txt(s, 384, y + 4, `${exc.m.n} de ${exc.m.total}`, 14, C.atencao, { 'text-anchor': 'end', 'font-weight': 'bold' });
      const yy = y + 28, sel = st.extra && st.extra.chave === exc.chave;
      const g = no(s, 'g', { class: 'clicavel', 'data-dica': `${exc.e.texto}
WOs: ${exc.e.wos.map((w) => w.no).join(', ')}
Clique para ver as atividades na lista`, tabindex: 0, role: 'button', 'aria-pressed': !!sel });
      rect(g, 12, yy - 14, 376, 24, sel ? C.bloco : 'transparent', { rx: 4 });
      no(g, 'path', { d: `M20 ${yy + 2} l12 0 l-6 -11 z`, fill: C.atencao });
      txt(g, 40, yy + 2, corta(exc.e.texto, 340, 14, sel), 14, C.atencao, { 'text-decoration': sel ? 'underline' : 'none', 'font-weight': sel ? 'bold' : 'normal' });
      g.addEventListener('click', () => { st.extra = sel ? null : { chave: exc.chave, rotulo: exc.e.texto, ids: exc.e.ids }; st.rolagem = 0; desenha(); });
      g.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); g.dispatchEvent(new MouseEvent('click')); } });
      y += 56;
    };
    const um = (campo) => { const m = moda(A.map((a) => a[campo])); return m; };
    grupo(`NA ATIVIDADE · iguais nas ${A.length}`);
    linha('Recurso', um('recurso').valor);
    linha('Departamento atribuído', um('dept').valor);
    linha('Operação · seq. do recurso', `${um('op').valor} · ${moda(A.map((a) => a.seqres)).valor}`);
    linha('Técnicos por execução', String(um('tec').valor));
    linha('Schedule · status', `${um('sched').valor === 'Yes' ? 'Ativo' : um('sched').valor} · ${um('statusQ').valor}`);
    y += 4;
    grupo(`NAS WOs · ${W.length}`);
    linha('Status', moda(W.map((w) => w.status)).valor);
    const mt = moda(W.map((w) => w.tipo)), md = moda(W.map((w) => w.dept));
    linha('Tipo de WO', mt.valor, mt.outros.length ? { m: { n: mt.n, total: mt.total }, chave: 'cfg-tipo', e: excecaoWO('tipo', mt.outros[0][0]) } : null);
    linha('Departamento da WO', md.valor, md.outros.length ? { m: { n: md.n, total: md.total }, chave: 'cfg-dept', e: excecaoWO('dept', md.outros[0][0]) } : null);
    const ct = W.length ? W[0] : null;
    txt(s, 16, 412, `Criadas por ${A[0].criador}`, 14, C.sec);
    txt(s, 16, 430, `atividades em ${dBR(A[0].criada)} · WOs em ${dBR(ct.criada)}`, 14, C.sec);
  }

  // ===== para conferir =====
  function pontos() {
    const dups = D.dups, ult = {};
    const sem = A.find((a) => a.tipo === 'semanal');
    const wSem = sem ? wosDe[sem.id].map((w) => w.data).sort() : [];
    const itens = [];
    if (sem && wSem.length) itens.push({ chave: 'c-sem', t: `Semanal sem WO depois de ${dBR(wSem[wSem.length - 1])}`, sub: `${wSem.length} WOs lançadas (${dCurta(wSem[0])} a ${dCurta(wSem[wSem.length - 1])})`, ids: new Set([sem.id]), dica: `Atendimento semanal (7 d): última WO em ${dBR(wSem[wSem.length - 1])}; a seguinte (${dBR(new Date(Date.parse(wSem[wSem.length - 1]) + 7 * 864e5).toISOString().slice(0, 10))}) ainda não existe.` });
    if (dups.length) {
      const dentro = dups.filter((d) => d.a != null), fora = [...new Set(dups.filter((d) => d.a == null).map((d) => d.ativo.replace(/^SCAL-[A-Z0-9]+-/, '')))];
      itens.push({ chave: 'c-dup', t: `${dups.length} duplicatas abertas (activity antiga)`, sub: `${dentro.length} nas 95${fora.length ? ` · ${fora.length} fora do escopo (${fora.join(', ')})` : ''}`, ids: new Set(dentro.map((d) => d.a)), dica: `WOs ${dups.map((d) => d.no).join(', ')}\nStatus: ${[...new Set(dups.map((d) => d.status))].join(', ')} · activity Y1ZSCALE-IN-INSPSCALE-OFCEL001` });
    }
    const semUlt = A.filter((a) => !a.ultimo);
    if (semUlt.length) itens.push({ chave: 'c-ult', t: `Última execução vazia nas ${semUlt.length}`, sub: 'a Quasar ainda não traz Dt Último Serviço', ids: null, dica: 'Dt Ultimo Serviço está vazia em todas as linhas do Quasar: nenhuma WO foi concluída.' });
    const s = raiz('conf'); titulo(s, 'Para conferir no eAM', null);
    itens.forEach((it, i) => {
      const y = 58 + i * 42, sel = st.extra && st.extra.chave === it.chave, clic = !!it.ids;
      const g = no(s, 'g', Object.assign({ 'data-dica': it.dica }, clic ? { class: 'clicavel', tabindex: 0, role: 'button', 'aria-pressed': !!sel } : {}));
      rect(g, 8, y - 6, 384, 42, sel ? C.bloco : 'transparent', { rx: 4 });
      no(g, 'path', { d: `M16 ${y + 11} l12 0 l-6 -11 z`, fill: C.atencao });
      txt(g, 38, y + 10, corta(it.t, 346, 16, true), 16, C.texto, { 'font-weight': 'bold' });
      txt(g, 38, y + 28, corta(it.sub, 346, 14), 14, C.sec);
      if (clic) {
        g.addEventListener('click', () => { st.extra = sel ? null : { chave: it.chave, rotulo: it.t, ids: it.ids }; st.rolagem = 0; desenha(); });
        g.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); g.dispatchEvent(new MouseEvent('click')); } });
      }
    });
  }

  // ===== lista + detalhe =====
  const LISTA = { topo: 84, linha: 32, visiveis: 9, w: 756 };
  const COL = { nome: 16, cod: 228, per: 496, hh: 562, prox: 620, wo: 722 };
  function lista() {
    const s = raiz('lista'), fa = filtradas(null).slice().sort((a, b) => a.prox.localeCompare(b.prox) || a.cod.localeCompare(b.cod));
    if (st.sel != null && !fa.some((a) => a.id === st.sel)) st.sel = null;
    // cabeçalho
    txt(s, 16, 30, 'Atividades', 20, C.titulo, { 'font-weight': 'bold' });
    txt(s, 16 + larg('Atividades', 20, true) + 12, 30, `${fa.length} de ${A.length}`, 16, C.sec);
    const filtros = [...st.per].map((p) => `${p} d`).concat([...st.dir], [...st.mes].map((m) => `${nomeMes(m)}/${m.slice(2, 4)}`), st.extra ? [st.extra.rotulo] : [], st.busca.trim() ? [`“${st.busca.trim()}”`] : []);
    const linhaSub = filtros.length ? `Filtrado por: ${filtros.join(' · ')}` : 'ordenada pela próxima execução · clique numa linha para ver as WOs';
    txt(s, 16, 54, corta(linhaSub, 520, 14), 14, filtros.length ? C.azul : C.sec, { 'font-weight': filtros.length ? 'bold' : 'normal' });
    if (filtros.length) {
      const g = no(s, 'g', { class: 'clicavel', tabindex: 0, role: 'button', 'aria-label': 'Limpar filtros' });
      const x = 16 + Math.min(520, larg(linhaSub, 14, true)) + 12;
      rect(g, x - 4, 38, 90, 24, 'transparent');
      txt(g, x, 54, 'limpar ✕', 14, C.azul, { 'text-decoration': 'underline' });
      g.addEventListener('click', limpa);
      g.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); limpa(); } });
    }
    // cabeças de coluna
    rect(s, 0, 62, 756, 22, C.pagina);
    const cab = [['Ativo / rota', COL.nome, 'start'], ['Código no eAM', COL.cod, 'start'], ['Intervalo', COL.per + 52, 'end'], ['HH', COL.hh + 28, 'end'], ['Próxima exec.', COL.prox + 84, 'end'], ['WOs', COL.wo + 18, 'end']];
    cab.forEach(([t, x, an]) => txt(s, x, 79, t, 14, C.sec, { 'text-anchor': an, 'font-weight': 'bold' }));
    // linhas com rolagem
    const alt = LISTA.linha * LISTA.visiveis, max = Math.max(0, fa.length * LISTA.linha - alt);
    st.rolagem = Math.max(0, Math.min(max, st.rolagem));
    const clip = no(s, 'clipPath', { id: 'clipLista' }); rect(clip, 0, LISTA.topo, 756, alt, '#000');
    const gr = no(s, 'g', { 'clip-path': 'url(#clipLista)' });
    fa.forEach((a, i) => {
      const y = LISTA.topo + i * LISTA.linha - st.rolagem;
      if (y + LISTA.linha < LISTA.topo || y > LISTA.topo + alt) return;
      const sel = st.sel === a.id, ws = wosDe[a.id].length;
      const g = no(gr, 'g', { class: 'clicavel', tabindex: 0, role: 'button', 'aria-pressed': sel, 'data-dica': `${a.desc}\n${a.cod}\n${ws} WO${ws === 1 ? '' : 's'}` });
      rect(g, 0, y, 756, LISTA.linha, sel ? C.bloco : '#FFFFFF');
      rect(g, 0, y + LISTA.linha - 1, 756, 1, C.borda);
      if (sel) rect(g, 0, y, 4, LISTA.linha, C.azul);
      txt(g, COL.nome, y + 21, corta(a.nome.replace('Pesos da balança', 'Pesos bal.'), 204, 16, sel), 16, sel ? C.azul : C.texto, { 'font-weight': sel ? 'bold' : 'normal' });
      txt(g, COL.cod, y + 21, corta(a.cod, 266, 14), 14, C.sec);
      txt(g, COL.per + 52, y + 21, `${a.per} d`, 14, C.texto, { 'text-anchor': 'end' });
      txt(g, COL.hh + 28, y + 21, fmt(a.hh), 14, C.texto, { 'text-anchor': 'end' });
      txt(g, COL.prox + 84, y + 21, dBR(a.prox), 14, C.texto, { 'text-anchor': 'end' });
      txt(g, COL.wo + 18, y + 21, String(ws), 14, ws ? C.texto : C.atencao, { 'text-anchor': 'end', 'font-weight': ws ? 'normal' : 'bold' });
      g.addEventListener('click', () => { st.sel = sel ? null : a.id; desenha(); });
      g.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); st.sel = sel ? null : a.id; desenha(); } });
    });
    if (!fa.length) {
      txt(s, 378, LISTA.topo + 90, 'Nenhuma atividade com estes filtros', 16, C.texto, { 'text-anchor': 'middle', 'font-weight': 'bold' });
      txt(s, 378, LISTA.topo + 114, 'Use “limpar” ou escolha outro intervalo, diretoria ou mês.', 14, C.sec, { 'text-anchor': 'middle' });
    }
    // indicador de rolagem
    if (max > 0) {
      rect(s, 748, LISTA.topo, 4, alt, C.borda, { rx: 2 });
      const h = Math.max(24, alt * alt / (fa.length * LISTA.linha));
      rect(s, 748, LISTA.topo + (alt - h) * st.rolagem / max, 4, h, C.sec, { rx: 2 });
    }
    rect(s, 0, LISTA.topo + alt, 756, 1, C.bordaAzul);
    detalhe(s, fa);
    s.onwheel = (ev) => { if (max > 0) { ev.preventDefault(); st.rolagem += ev.deltaY > 0 ? 64 : -64; lista(); } };
  }

  function detalhe(s, fa) {
    const y0 = LISTA.topo + LISTA.linha * LISTA.visiveis;       // 372
    const a = st.sel != null ? A[st.sel] : null;
    if (!a) {
      rect(s, 0, y0 + 1, 756, 643 - y0 + 1, '#FFFFFF');
      txt(s, 378, y0 + 100, 'Escolha uma atividade na lista', 16, C.texto, { 'text-anchor': 'middle', 'font-weight': 'bold' });
      txt(s, 378, y0 + 124, 'O detalhe mostra a descrição, o ativo no eAM e as WOs lançadas com número e data.', 14, C.sec, { 'text-anchor': 'middle' });
      return;
    }
    const ws = wosDe[a.id];
    txt(s, 16, y0 + 30, a.nome, 20, C.titulo, { 'font-weight': 'bold' });
    txt(s, 16 + larg(a.nome, 20, true) + 12, y0 + 30, `${NOME_TIPO[a.tipo]} · ${a.dir}`, 14, C.sec);
    txt(s, 16, y0 + 52, corta(a.desc, 724, 14), 14, C.sec);
    const campos = [['Ativo no eAM', a.ativo, 16, 232], ['Intervalo', `${a.per} d · ${NOME_PER[a.per]}`, 256, 150], ['HH × técnicos', `${fmt(a.hh)} × ${a.tec}`, 416, 120],
      ['Próxima execução', dBR(a.prox), 546, 150]];
    if (a.tipo === 'rota') campos.push(['Pesos na rota', String(a.pesos), 676, 70]);
    campos.forEach(([l, v, x, w]) => { txt(s, x, y0 + 80, l, 14, C.sec); txt(s, x, y0 + 100, corta(v, w, 16, true), 16, C.texto, { 'font-weight': 'bold' }); });
    // WOs
    rect(s, 16, y0 + 112, 724, 1, C.borda);
    const col = [['WO', 16, 'start'], ['Ciclo', 150, 'start'], ['Agendada', 230, 'start'], ['Status', 340, 'start'], ['Tipo', 440, 'start'], ['Departamento', 580, 'start'], ['HH', 740, 'end']];
    col.forEach(([t, x, an]) => txt(s, x, y0 + 132, t, 14, C.sec, { 'text-anchor': an, 'font-weight': 'bold' }));
    if (!ws.length) txt(s, 16, y0 + 158, 'Nenhuma WO lançada para esta atividade', 14, C.atencao, { 'font-weight': 'bold' });
    ws.slice(0, 5).forEach((w, i) => {
      const y = y0 + 156 + i * 22;
      txt(s, 16, y, String(w.no), 14, C.texto);
      txt(s, 150, y, String(w.ciclo), 14, C.texto);
      txt(s, 230, y, dBR(w.data), 14, C.texto);
      txt(s, 340, y, w.status, 14, C.texto);
      txt(s, 440, y, w.tipo, 14, w.tipo === 'REPAIR' ? C.texto : C.atencao, { 'font-weight': w.tipo === 'REPAIR' ? 'normal' : 'bold' });
      txt(s, 580, y, w.dept, 14, w.dept === 'T801-CIVIL' ? C.texto : C.atencao, { 'font-weight': w.dept === 'T801-CIVIL' ? 'normal' : 'bold' });
      txt(s, 740, y, fmt(w.hh), 14, C.texto, { 'text-anchor': 'end' });
    });
  }

  function limpa() { st.per.clear(); st.dir.clear(); st.mes.clear(); st.extra = null; st.sel = null; st.rolagem = 0; document.getElementById('busca').value = ''; st.busca = ''; desenha(); }
  function desenha() { kpis(); periodicidade(); diretoria(); porMes(); config(); pontos(); lista(); }

  // ---------- menu e cabeçalho (6f) ----------
  const MENU = [['Início', 916, 84], ['Visão Operacional', 1008, 172], ['Simulação', 1188, 112], ['Atividades eAM', 1308, 148], ['Como usar', 1464, 112]];
  const menu = document.getElementById('menu');
  menu.innerHTML = MENU.map(([r, x, w]) => `<a href="#" style="left:${x}px;width:${w}px"${r === 'Atividades eAM' ? ' aria-current="page"' : ''} title="No Power BI: vai para a página ${r}">${r}</a>`).join('');
  menu.addEventListener('click', (ev) => ev.preventDefault());
  document.querySelector('.logo-link').addEventListener('click', (ev) => ev.preventDefault());
  const ext = dBR(D.extracao);
  document.getElementById('carimbo').innerHTML = `Dados do eAM de<br>${ext}`;
  document.getElementById('mostrarVisuais').addEventListener('change', (ev) => palco.classList.toggle('mostrar-visuais', ev.target.checked));
  document.getElementById('busca').addEventListener('input', (ev) => { st.busca = ev.target.value; st.rolagem = 0; desenha(); });
  document.getElementById('notaDados').textContent = `Dados fictícios: ${A.length} atividades CS-CALIB (${A.filter((a) => a.tipo === 'balanca').length} balanças, ${A.filter((a) => a.tipo === 'rota').length} rotas de pesos, 1 atendimento semanal) e ${W.length} WOs, relatórios do Orbit de ${ext}; diretoria pela sigla do código; ${D.dups.length} WOs abertas da activity antiga (duplicatas).`;

  const externo = document.getElementById('palcoExterno');
  function escala() {
    const barra = document.querySelector('.barra-prototipo').offsetHeight;
    const e = Q.get('captura') ? 1 : Math.max(0.3, Math.min((window.innerWidth - 24) / 1600, (window.innerHeight - barra - 24) / 900));
    palco.style.transform = `scale(${e})`; externo.style.width = 1600 * e + 'px'; externo.style.height = 900 * e + 'px';
  }
  window.addEventListener('resize', escala); escala();
  if (Q.get('captura')) document.body.classList.add('captura');

  // parâmetros de teste
  if (Q.get('per')) st.per.add(Number(Q.get('per')));
  if (Q.get('dir')) st.dir.add(Q.get('dir'));
  if (Q.get('mes')) st.mes.add(Q.get('mes'));
  if (Q.get('busca')) { st.busca = Q.get('busca'); document.getElementById('busca').value = st.busca; }
  desenha();
  if (Q.get('extra')) {                       // cfg-tipo | cfg-dept | c-dup | c-sem
    const alvo = [...document.querySelectorAll('#cfg g.clicavel, #conf g.clicavel')];
    const i = { 'cfg-tipo': 0, 'cfg-dept': 1, 'c-sem': 2, 'c-dup': 3 }[Q.get('extra')];
    const g = Q.get('extra').startsWith('cfg') ? document.querySelectorAll('#cfg g.clicavel')[i] : document.querySelectorAll('#conf g.clicavel')[i - 2];
    if (g) g.dispatchEvent(new MouseEvent('click'));
  }
  if (Q.get('sel')) { st.sel = Number(Q.get('sel')); desenha(); }
  if (Q.get('rolar')) { st.rolagem = Number(Q.get('rolar')); desenha(); }

  if (Q.get('teste')) {
    const rel = [];
    palco.querySelectorAll('svg text').forEach((t) => {
      const tam = Number(t.getAttribute('font-size')); if (tam < 14) rel.push('fonte<14: ' + t.textContent);
      const svg = t.ownerSVGElement, b = t.getBBox(), W_ = Number(svg.getAttribute('width')), H_ = Number(svg.getAttribute('height'));
      if (b.x < -0.5 || b.x + b.width > W_ + 0.5 || b.y < -0.5 || b.y + b.height > H_ + 0.5) if (!t.closest('[clip-path]')) rel.push(`corte(${svg.id}): ${t.textContent}`);
    });
    // sobreposição horizontal entre textos da mesma linha nas colunas da lista é conferida pela largura medida
    const out = { erros: window.__erros, problemas: rel, larguras: { cod: Math.max(...A.map((a) => larg(a.cod, 14))), nome: Math.max(...A.map((a) => larg(a.nome, 16, true))), nomeSel: Math.max(...A.map((a) => larg(a.nome, 20, true))) }, kpis: [...document.querySelectorAll('#kpis text')].map((t) => t.textContent) };
    document.body.setAttribute('data-teste', JSON.stringify(out));
  }
})();
