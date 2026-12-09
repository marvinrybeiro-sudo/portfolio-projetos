(function () {
  'use strict';
  const D = window.DADOS, U = D.unidades, REF = new Date(D.ref + 'T00:00:00');
  const $ = (id) => document.getElementById(id);
  const fd = (s) => s ? s.slice(8, 10) + '/' + s.slice(5, 7) + '/' + s.slice(0, 4) : '—';
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const nf = (n) => n.toLocaleString('pt-BR');
  const CLASSE = { 'Vencida': 'venc', 'Vence em breve': 'atenc', 'Em dia': 'dia' };
  const ROTULO = { 'Vencida': 'Vencida', 'Vence em breve': 'Vence em breve', 'Em dia': 'Em dia' };
  const dataAte = new Date(REF.getTime() + D.janela * 864e5);

  // textos legíveis (a descrição do eAM vem em caixa alta)
  function legivel(u) {
    let t = (u.desc || '').replace(/^\d+D\s+/, '');
    if (u.tipo === 'Rota') {
      t = t.replace(/^ROTA\s+\w+\s+DE\s+CALIBRACAO\s+E\s+CERTIFICACAO\s+D[OA]S?\s+/i, '').replace(/^PESOS?\s+D[AO]\s+/i, 'Pesos da ').replace(/^PESOS?\s+/i, 'Peso ');
      if (/^BALANCA/i.test(t)) t = 'Pesos da ' + t;
    }
    t = t.replace(/BALANCA/gi, 'balança').replace(/\s*-\s*$/, '');
    t = t.split(' ').map((w, i) => (/\d/.test(w) ? w : (i === 0 ? w.charAt(0).toUpperCase() + w.slice(1).toLowerCase() : w.toLowerCase()))).join(' ');
    return t;
  }
  U.forEach((u) => {
    u.leg = legivel(u); u.ativos = u.tipo === 'Rota' ? u.pesos : 1;
    u.rotuloTag = u.tipo === 'Rota' ? u.tag : u.tagCurta;
        u.busca = [u.tag, u.tagCurta, u.desc].concat(u.membros).join('|').toUpperCase();
  });

  const st = { sit: null, dir: '', area: '', tag: '', soPend: false, sort: { k: 'dias', d: 1 }, planilha: true };
  const dirs = [...new Set(U.map((u) => u.dir))].sort(), areas = [...new Set(U.map((u) => u.area))].sort();
  $('fDiretoria').innerHTML = '<option value="">Todos</option>' + dirs.map((d) => `<option>${d}</option>`).join('');
  const preencheAreas = () => { $('fArea').innerHTML = '<option value="">Todos</option>' + [...new Set(U.filter((u) => !st.dir || u.dir === st.dir).map((u) => u.area))].sort().map((a) => `<option>${a}</option>`).join(''); $('fArea').value = st.area; };
  preencheAreas();

  const base = () => U.filter((u) => (!st.dir || u.dir === st.dir) && (!st.area || u.area === st.area) && (!st.tag || u.busca.includes(st.tag.toUpperCase())));
  const visivel = () => base().filter((u) => (!st.sit || u.sit === st.sit) && (!st.soPend || u.pend));

  // ---------- cartões (Deneb) ----------
  function cartoes() {
    const b = base(), conta = (sit, tipo) => b.reduce((s, u) => s + ((tipo ? (tipo === 'Balança' ? u.tipo === 'Balança' : u.tipo === 'Rota') : true) ? (u.sit === sit ? u.ativos : 0) : 0), 0);
    const totB = b.filter((u) => u.tipo === 'Balança').length, totP = b.reduce((s, u) => s + (u.tipo === 'Rota' ? u.pesos : 0), 0), tot = totB + totP;
    const ate = fd(dataAte.toISOString().slice(0, 10));
    const defs = [['Vencida', 'venc', 'Vencidas', 'próx. calibração antes de ' + fd(D.ref)],
                  ['Vence em breve', 'atenc', 'Vence em breve', 'de ' + fd(D.ref) + ' a ' + ate],
                  ['Em dia', 'dia', 'Em dia', 'próx. calibração após ' + ate]];
    $('vCartoes').style.cssText += ';display:grid;grid-template-columns:repeat(3,1fr);gap:12px';
    $('vCartoes').innerHTML = defs.map(([sit, c, rot, sub]) => {
      const n = conta(sit), nb = conta(sit, 'Balança'), np = conta(sit, 'Rota');
      return `<button type="button" class="cartao-sit ${c}" data-sit="${sit}" aria-pressed="${st.sit === sit}" title="Clique para filtrar a lista; clique de novo para limpar">
        <div class="cab"><span class="rot">${rot}</span><span class="dica-clique">${st.sit === sit ? 'clique para limpar' : 'clique para filtrar'}</span></div>
        <div class="num">${nf(n)}<small>de ${nf(tot)} ativos</small></div>
        <div class="sub">${nb} de ${totB} balanças · ${np} de ${nf(totP)} pesos · ${sub}</div></button>`;
    }).join('');
    $('vCartoes').classList.toggle('tem-filtro', !!st.sit);
  }

  // ---------- tabela (nativa) ----------
  const COLS = [
    ['rotuloTag', 'Ativo', 176], ['leg', 'Descrição', 0], ['ativos', 'Ativos', 56, 'dir'], ['ultp', 'Últ. calibração', 112], ['prox', 'Prazo (planilha)', 124], ['proxwo', 'Próx. WO', 100], ['dias', 'Dias', 50, 'dir'],
    ['sit', 'Situação', 120], ['num', 'Nº certificado', 108], ['doc', 'Tipo', 100], ['cal', 'Calibrado em', 102], ['pend', 'Arquivamento', 108], ['pdf', 'PDF', 44, 'dir'],
  ];
  function cols() { return COLS; }
  function tabela() {
    const cs = cols(), soma = cs.reduce((s, c) => s + c[2], 0), extra = 1316 - soma;
    const tpl = cs.map((c, i) => (i === 1 ? extra : c[2]) + 'px').join(' ');
    $('vLista').style.setProperty('--cols', tpl);
    $('tabCab').innerHTML = cs.map((c) => {
      const ord = st.sort.k === c[0] ? `<span class="ord">${st.sort.d > 0 ? '▲' : '▼'}</span>` : '';
      return c[0] === 'pdf' ? `<div class="dir" style="padding:0 6px">${c[1]}</div>` : `<button type="button" data-k="${c[0]}" class="${c[3] || ''}" aria-sort="${st.sort.k === c[0] ? (st.sort.d > 0 ? 'ascending' : 'descending') : 'none'}">${c[1]}${ord}</button>`;
    }).join('');
    const k = st.sort.k, d = st.sort.d;
    const ls = visivel().sort((a, b) => {
      let x = a[k], y = b[k];
      if (k === 'sit') { const o = { 'Vencida': 0, 'Vence em breve': 1, 'Em dia': 2 }; x = o[x]; y = o[y]; }
      if (x == null) return 1; if (y == null) return -1;
      return (x < y ? -1 : x > y ? 1 : 0) * d || (a.dias - b.dias);
    });
    const nb = ls.filter((u) => u.tipo === 'Balança').length, nr = ls.length - nb, np = ls.reduce((s, u) => s + (u.tipo === 'Rota' ? u.pesos : 0), 0);
    const chips = [st.sit ? ['sit', ROTULO[st.sit]] : null, st.soPend ? ['pend', 'Certificado pendente de arquivar'] : null].filter(Boolean);
    $('listaTopo').innerHTML = `<b>${ls.length} ${ls.length === 1 ? 'item' : 'itens'}</b><span>${nb} balanças · ${nr} rotas (${nf(np)} pesos)</span>` +
      chips.map(([c, t]) => `<button type="button" class="chip" data-chip="${c}" title="Remover filtro">${t} ✕</button>`).join('') +
      `<span class="espaco"></span><span>Pesos de uma rota são calibrados juntos · clique no cabeçalho para ordenar</span>`;
    $('tabCorpo').innerHTML = ls.length ? ls.map((u) => linha(u, cs)).join('') :
      '<div class="vazio"><b>Nenhum certificado com estes filtros</b>Limpe os filtros ou escolha outra situação.</div>';
  }
  const ICONE_PDF = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 14h6M9 17h4"/></svg>';
  function linha(u, cs) {
    const c = CLASSE[u.sit], dias = u.dias;
    const cel = {
      rotuloTag: `<div class="tag" data-dica="${u.id}">${esc(u.rotuloTag)}</div>`,
      leg: `<div class="sec" title="${esc(u.leg)}">${esc(u.leg)}</div>`,
      ativos: `<div class="dir">${u.ativos}</div>`, area: `<div>${esc(u.area)}</div>`, num: `<div>${esc(u.num || '—')}</div>`, doc: `<div>${esc(u.doc || '—')}</div>`,
      ultp: `<div>${fd(u.ultp)}</div>`, prox: `<div>${fd(u.prox)}</div>`, proxwo: `<div class="${u.proxwo ? '' : 'sec'}">${u.proxwo ? fd(u.proxwo) : 'sem WO'}</div>`, cal: `<div class="${u.pend ? 'sec' : ''}">${fd(u.cal)}</div>`,
      dias: `<div class="dir dias ${c !== 'dia' ? c : ''}">${dias < 0 ? '−' + nf(-dias) : nf(dias)}</div>`,
      sit: `<div class="sit ${c}">${ROTULO[u.sit]}</div>`,
      pend: `<div>${u.pend ? `<span class="selo-pend" data-dica="${u.id}">Pendente</span>` : '<span class="sec">Arquivado</span>'}</div>`,
      pdf: `<div class="dir"><button type="button" class="btn-pdf" data-pdf="${u.id}" aria-label="Abrir PDF de ${esc(u.rotuloTag)}" title="Abrir PDF">${ICONE_PDF}</button></div>`,
    };
    return `<div class="tab-lin" data-id="${u.id}">${cs.map((x) => cel[x[0]]).join('')}</div>`;
  }

  // ---------- conferência (nativo) ----------
  function conferencia() {
    const fora = D.foraCadastro;
    $('vConf').innerHTML = `<span class="t">Conferência</span>
      <span class="item ok" data-dica-txt="Arquivos sem TAG, sem data ou fora da estrutura de pastas. Zero = todos os ${D.nArquivos} arquivos completos."><b>${D.nParaCompletar}</b> arquivos para completar ✓</span>
      <span class="item" id="itFora"><b>${fora.length}</b> TAGs de certificados fora do cadastro</span>
      <button type="button" class="item" id="itPend" aria-pressed="${st.soPend}" title="Mostrar só os itens cuja planilha tem calibração mais nova que o último certificado arquivado"><b>${nf(D.nAtivosPend)}</b> ativos (${D.nUnidPend} itens) com certificado pendente de arquivar</button>
      <span class="item fim">Último certificado: <b>${fd(D.ultimoCert)}</b> · ref. <b>${fd(D.ref)}</b></span>`;
  }

  // ---------- renderização ----------
  function tudo() { cartoes(); tabela(); conferencia(); }
  $('vCartoes').addEventListener('click', (e) => { const b = e.target.closest('[data-sit]'); if (!b) return; st.sit = st.sit === b.dataset.sit ? null : b.dataset.sit; tudo(); });
  $('fDiretoria').addEventListener('change', (e) => { st.dir = e.target.value; st.area = ''; preencheAreas(); tudo(); });
  $('fArea').addEventListener('change', (e) => { st.area = e.target.value; tudo(); });
  $('fTag').addEventListener('input', (e) => { st.tag = e.target.value.trim(); tudo(); });
  $('limpar').addEventListener('click', () => { Object.assign(st, { sit: null, dir: '', area: '', tag: '', soPend: false }); $('fDiretoria').value = ''; $('fTag').value = ''; preencheAreas(); tudo(); });
  $('tabCab').addEventListener('click', (e) => { const b = e.target.closest('[data-k]'); if (!b) return; const k = b.dataset.k; st.sort = { k, d: st.sort.k === k ? -st.sort.d : 1 }; tabela(); });
  $('listaTopo').addEventListener('click', (e) => { const c = e.target.closest('[data-chip]'); if (!c) return; if (c.dataset.chip === 'sit') st.sit = null; else st.soPend = false; tudo(); });
  $('vConf').addEventListener('click', (e) => { const b = e.target.closest('#itPend'); if (b) { st.soPend = !st.soPend; tudo(); } });
  $('mostrar').addEventListener('change', (e) => document.body.classList.toggle('mostrar', e.target.checked));

  // ---------- dicas ----------
  const dica = $('dica'), porId = Object.fromEntries(U.map((u) => [u.id, u]));
  function htmlDica(u) {
    const f = (a, b) => `<tr><td>${a}</td><td>${b}</td></tr>`;
    let h = '<table>' + f('Ativo', esc(u.tag) + (u.tipo === 'Rota' ? '' : ' · ' + esc(u.tagCurta))) + f(u.tipo === 'Rota' ? 'Rota' : 'Descrição', esc(u.desc || ''));
    if (u.tipo === 'Rota') h += f('Pesos', `${u.pesos} (${esc(u.membros.slice(0, 3).join(', '))}${u.pesos > 3 ? '…' : ''})`);
    h += f('Calibração (planilha)', `última em ${fd(u.ultp)} · prazo em ${fd(u.prox)} (mesma regra da Visão Operacional)`);
    h += f('Próxima WO', u.proxwo ? `${fd(u.proxwo)} · WO ${esc(u.nwo)}` : 'sem WO Released futura');
    h += f('Último certificado', u.cal ? `${esc(u.doc || '')} ${esc(u.num || '')} · calibração em ${fd(u.cal)}` : 'nenhum arquivado');
    if (u.pend) h += f('Pendente', `a planilha registra calibração em ${fd(u.ultp)}; o último certificado arquivado é de ${fd(u.cal)}. Arquive o PDF novo na pasta.`);
    h += f('Arquivo', esc(u.caminho || '')) + '</table>';
    return h;
  }
  function mostraDica(e, h) {
    dica.innerHTML = h; dica.hidden = false;
    const w = dica.offsetWidth, hh = dica.offsetHeight;
    dica.style.left = Math.min(e.clientX + 14, innerWidth - w - 8) + 'px'; dica.style.top = Math.min(e.clientY + 14, innerHeight - hh - 8) + 'px';
  }
  document.addEventListener('mousemove', (e) => {
    const a = e.target.closest && e.target.closest('[data-dica]'), t = e.target.closest && e.target.closest('#itFora, [data-dica-txt]');
    if (a) mostraDica(e, htmlDica(porId[a.dataset.dica]));
    else if (t && t.id === 'itFora') mostraDica(e, '<table><tr><td>TAGs fora do cadastro</td><td>Têm certificado na pasta, mas não estão entre as 57 balanças e 326 pesos ativos do cadastro (desativados ou fora do escopo):<br>' + D.foraCadastro.map(esc).join('<br>') + '</td></tr></table>');
    else if (t) mostraDica(e, esc(t.dataset.dicaTxt));
    else dica.hidden = true;
  });

  // ---------- painel do PDF ----------
  const camada = $('camada');
  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-pdf]');
    if (b) {
      const u = porId[b.dataset.pdf];
      camada.innerHTML = `<div class="cobre" id="cobre"></div><div class="painel" style="left:420px;top:230px;width:760px" role="dialog" aria-label="Abrir PDF">
        <button type="button" class="chip fechar" id="fechar">Fechar ✕</button>
        <h3>Abrir PDF</h3>
        <p>No relatório, o ícone é um link: o PDF abre <strong>em nova aba</strong> no SharePoint, com a conta do próprio usuário (quem não tem leitura na pasta vê "sem acesso").</p>
        <dl><dt>Ativo</dt><dd>${esc(u.rotuloTag)}${u.tipo === 'Rota' ? ' · ' + u.pesos + ' pesos' : ''}</dd><dt>Certificado</dt><dd>${esc(u.doc)} ${esc(u.num)} · calibrado em ${fd(u.cal)}</dd><dt>Arquivo</dt><dd>${esc(u.arquivo)}</dd><dt>Pasta</dt><dd>${esc(u.caminho)}</dd></dl>
        <p class="nota">Protótipo: nada é aberto aqui.</p></div>`;
      $('fechar').focus(); return;
    }
    if (e.target.id === 'cobre' || e.target.id === 'fechar') camada.innerHTML = '';
  });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') camada.innerHTML = ''; });

  // ---------- escala ----------
  function escala() {
    const ext = $('palcoExterno'), barra = $('barra').offsetHeight, k = Math.min((innerWidth - 16) / 1600, (innerHeight - barra - 16) / 900);
    ext.style.width = 1600 * k + 'px'; ext.style.height = 900 * k + 'px'; $('palco').style.transform = `scale(${k})`;
  }
  addEventListener('resize', escala);
  const Q = new URLSearchParams(location.search);
  if (Q.get('sit')) st.sit = Q.get('sit');
  if (Q.get('pend')) st.soPend = true;
  if (Q.get('sort')) st.sort = { k: Q.get('sort'), d: 1 };
  if (Q.get('pdf')) setTimeout(() => document.querySelector('[data-pdf]').click(), 50);
  if (Q.get('destacar')) { document.body.classList.add('mostrar'); $('mostrar').checked = true; }
  tudo(); escala();
})();
