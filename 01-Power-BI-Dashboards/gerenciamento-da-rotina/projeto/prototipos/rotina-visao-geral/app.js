// Protótipo "Gerenciamento da Rotina — visão geral (DMS)". Palco 1600 × 900 escalado para a janela.
// Todos os números vêm de dados.js (gera_dados.py, cópias locais); aqui só se filtra e desenha.
// Reproduz só o que o Deneb (Vega) ou o visual nativo do Power BI conseguem fazer (ver rodapé).
(function () {
  'use strict';
  const D = window.DADOS;
  const palco = document.getElementById('palco');
  const area = palco.parentElement;
  const dica = document.getElementById('dica');

  function escalar() {
    const e = Math.min(area.clientWidth / 1600, area.clientHeight / 900);
    palco.style.setProperty('--escala', e);
  }
  window.addEventListener('resize', escalar);
  escalar();

  // ---------------------------------------------------------------- estado
  const IND = D.indicadores;
  const ROT = Object.fromEntries(IND.map(i => [i.id, i.rotulo]));
  const ROT_CURTO = { ATP: 'ATP', AST: 'AST', RC: 'RC', DDS: 'DDS', CCFV: 'CCFV', TM: 'T&M', INOVA: 'Inova' };
  const META_TXT = { dia: '/dia', semana: '/sem', mes: '/mês' };
  const semanas = D.periodos.filter(p => p.tipo === 'semana');
  const meses = D.periodos.filter(p => p.tipo === 'mes');
  const semanaPadrao = semanas.filter(p => !p.extra).slice(-1)[0].id;
  const mesPadrao = meses.slice(-1)[0].id;
  const inicial = () => ({ visao: 'semana', periodo: semanaPadrao, area: 'Todas', ind: null, pessoa: null });
  let st = Object.assign(inicial(), { variacao: 'A' });

  const per = () => D.periodos.find(p => p.id === st.periodo);
  const chave = (pid, a) => `${pid}|${a || st.area}`;
  const pct = v => `${Math.round(v * 100)}%`;
  const num = v => (Math.round(v * 10) / 10).toLocaleString('pt-BR');
  const dataBR = iso => iso.split('-').reverse().join('/');
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  function linhas() {
    return (D.celulas[st.periodo] || [])
      .map(l => Object.assign({ pessoa: D.pessoas[l.p] }, l))
      .filter(l => st.area === 'Todas' || l.pessoa.area === st.area);
  }
  const naoAtingiu = c => c.s === 'pend' || c.s === 'just';

  // ---------------------------------------------------------------- dica (tooltip)
  function mostrarDica(ev, html) {
    dica.innerHTML = html; dica.style.display = 'block';
    const x = Math.min(ev.clientX + 14, window.innerWidth - dica.offsetWidth - 8);
    const y = Math.min(ev.clientY + 14, window.innerHeight - dica.offsetHeight - 8);
    dica.style.left = x + 'px'; dica.style.top = y + 'px';
  }
  const esconderDica = () => { dica.style.display = 'none'; };

  function textoCelula(i, c, p) {
    const r = ROT[i];
    if (c.s === 'na') return `<b>${esc(p.nome)}</b><br>${r}: não se aplica à função ${esc(p.funcao)} (R005).`;
    if (c.s === 'sd') return `<b>${esc(p.nome)}</b><br>${r}: sem dado local — ${i === 'ATP' ? 'lista ATP' : 'lista Produtividade'} sem export. No Power BI virá da lista do SharePoint.`;
    if (c.s === 'prog') return `<b>${esc(p.nome)}</b><br>Inova no mês (${c.mes}) até o fim da semana: ${c.r} de ${num(c.m)}.<br>Status só no fechamento do mês (cadência mensal).`;
    const nome = { ok: 'OK', pend: 'Pendente', just: 'Justificado' }[c.s];
    let t = `<b>${esc(p.nome)}</b> · ${r}<br>Realizado ${c.r} · meta descontada ${num(c.m)}`;
    if (c.f) t += ` · <b>faltam ${c.f}</b>`;
    t += `<br>Status: <b>${nome}</b>`;
    if (c.s === 'just') t += ' (há dia útil justificado no período)';
    return t;
  }

  // ---------------------------------------------------------------- segmentadores (nativos)
  function blocos(el, opcoes, atual, aoClicar) {
    el.innerHTML = '';
    opcoes.forEach(([v, rot]) => {
      const b = document.createElement('button');
      b.textContent = rot; b.setAttribute('aria-pressed', String(v === atual));
      b.addEventListener('click', () => aoClicar(v));
      el.appendChild(b);
    });
  }
  function desenharSegmentadores() {
    blocos(document.getElementById('seg-visao'), [['semana', 'Semana'], ['mes', 'Mês']], st.visao, v => {
      if (v === st.visao) return;
      st.visao = v; st.periodo = v === 'semana' ? semanaPadrao : mesPadrao; st.pessoa = null; desenhar();
    });
    const sel = document.getElementById('seg-periodo');
    const lista = (st.visao === 'semana' ? semanas : meses).slice().reverse();
    sel.innerHTML = lista.map(p => `<option value="${p.id}"${p.id === st.periodo ? ' selected' : ''}>${p.rotulo}${p.extra ? ' · após ref.' : ''}</option>`).join('');
    sel.onchange = () => { st.periodo = sel.value; st.pessoa = null; desenhar(); };
    blocos(document.getElementById('seg-area'), [['Todas', 'Todas'], ...D.areas.map(a => [a, a])], st.area, v => {
      st.area = v; st.pessoa = null; desenhar();
    });
    const p = per();
    const av = document.getElementById('aviso-r005');
    av.innerHTML = p.ini < '2026-03-30'
      ? `<span class="selo trans">R005 retroativa</span> metas da norma de 30/03/2026 aplicadas desde 01/01/2026 (D-1)`
      : '';
  }
  document.getElementById('limpar').addEventListener('click', () => { st = Object.assign(inicial(), { variacao: st.variacao }); desenhar(); });

  // ---------------------------------------------------------------- geometria por variação
  const GEO = {
    A: { v1: [24, 120, 488, 756], v2: [524, 120, 556, 756], v3: [1092, 120, 484, 464], v4: [1092, 596, 484, 280] },
    B: { v1: null, v2: [24, 120, 900, 756], v3: [936, 120, 640, 464], v4: [936, 596, 640, 280] },
  };
  function posicionar() {
    const g = GEO[st.variacao];
    ['v1', 'v2', 'v3', 'v4'].forEach(id => {
      const el = document.getElementById(id);
      if (!g[id]) { el.style.display = 'none'; return; }
      const [x, y, w, h] = g[id];
      Object.assign(el.style, { display: 'block', left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px' });
    });
  }

  // ---------------------------------------------------------------- (1) lista nominal (variação A)
  function textoFalta(l) {
    const partes = [];
    IND.forEach(i => { const c = l.c[i.id]; if (naoAtingiu(c) && c.f > 0) partes.push(`${ROT_CURTO[i.id]} ${c.f}`); });
    let t = partes.join('  ');
    if (l.sit === 'just') t = `${l.dj} ${l.dj === 1 ? 'dia útil just.' : 'dias úteis just.'}` + (t ? '  ' + t : ' (período todo)');
    return t;
  }
  function ordenar(ls) {
    const n = l => IND.filter(i => naoAtingiu(l.c[i.id])).length;
    return ls.sort((a, b) => n(b) - n(a) || a.pessoa.nome.localeCompare(b.pessoa.nome, 'pt-BR'));
  }
  function filtroInd(ls) { return st.ind ? ls.filter(l => naoAtingiu(l.c[st.ind])) : ls; }

  function desenharLista() {
    const el = document.getElementById('v1');
    if (st.variacao !== 'A') return;
    const p = per();
    const todas = linhas();
    const ls = filtroInd(todas);
    const pend = ordenar(ls.filter(l => l.sit === 'pend'));
    const just = ordenar(ls.filter(l => l.sit === 'just'));
    const unid = st.visao === 'semana' ? 'na semana' : 'no mês';
    let h = `<span class="tipo">Deneb (plano B: 2 tabelas nativas)</span><h2>Meta não atingida</h2>
      <div class="sub">${todas.length} pessoas medidas ${unid}${st.ind ? ` · <span class="filtro-ativo">filtrado: ${ROT[st.ind]}</span>` : ''}</div>
      <div class="cab-lista"><span>Pessoa</span><span>Quanto falta, por indicador</span></div>`;
    const grupo = (cls, titulo, arr, vazio) => {   // estado vazio explicado na própria linha do grupo
      h += `<div class="grupo ${cls}"><span>${titulo}</span><span>${arr.length ? arr.length : '<span class="vazio-g">' + vazio + '</span> 0'}</span></div>`;
      if (!arr.length) return;
      arr.forEach(l => {
        h += `<div class="lin${st.pessoa === l.p ? ' sel' : ''}" data-p="${l.p}"><span class="n">${esc(l.pessoa.nome)}</span><span class="f">${textoFalta(l)}</span></div>`;
      });
    };
    grupo('pend', 'Sem justificativa', pend, 'ninguém');
    const semLanc = p.udu < D.cobertura.justif[0];
    grupo('just', 'Com justificativa', just,
      semLanc ? `sem lançamentos antes de ${dataBR(D.cobertura.justif[0])}` : 'ninguém');
    el.innerHTML = h;
    el.querySelectorAll('.lin').forEach(r => r.addEventListener('click', () => {
      const id = +r.dataset.p; st.pessoa = st.pessoa === id ? null : id; desenhar();
    }));
  }

  // ---------------------------------------------------------------- (2) grade pessoa × indicador
  function celulaHTML(i, c, longo) {
    const cls = 's-' + c.s;
    let t;
    if (c.s === 'ok') t = 'OK';
    else if (c.s === 'pend') t = longo ? `Pend. −${c.f}` : 'Pend.';
    else if (c.s === 'just') t = longo && c.f > 0 ? `Just. −${c.f}` : 'Just.';
    else if (c.s === 'sd') t = 's/d';
    else if (c.s === 'na') t = '—';
    else t = `${c.r}/${num(c.m)}`;
    return `<td class="${cls}" data-i="${i}">${t}</td>`;
  }

  function desenharGrade() {
    const el = document.getElementById('v2');
    const p = per();
    const B = st.variacao === 'B';
    let ls = linhas();
    if (B) ls = filtroInd(ls);
    if (!B && st.pessoa !== null) ls = ls.filter(l => l.p === st.pessoa);   // matriz nativa: o clique filtra
    const cols = st.ind && !B ? IND.filter(i => i.id === st.ind) : IND;      // filtro cruzado vindo do visual (3)
    const inovaCab = st.visao === 'semana' ? 'mês' : '2/mês';
    const wInd = B ? 68 : 41;
    let h = B
      ? `<span class="tipo">Deneb</span><h2>Meta não atingida · pessoa × indicador</h2>`
      : `<span class="tipo">nativo: matriz</span><h2>Pessoa × indicador</h2>`;
    h += `<div class="sub">${p.rotulo} · ${p.du} dias úteis${st.area !== 'Todas' ? ' · ' + st.area : ''}` +
      `${st.ind ? ` · <span class="filtro-ativo">filtrado: ${ROT[st.ind]}</span>` : ''}` +
      `${!B && st.pessoa !== null ? ' · <span class="filtro-ativo">filtrado: 1 pessoa</span>' : ''}` +
      `${B ? ' · número = quanto falta' : ' · passe o mouse para realizado e meta'}</div>`;
    h += `<table class="grade"><colgroup>${B ? '<col style="width:112px">' : ''}<col style="width:${B ? 192 : 160}px"><col style="width:${B ? 80 : 76}px">` +
      cols.map(() => `<col style="width:${wInd}px">`).join('') + '</colgroup>';
    h += `<tr>${B ? '<th class="esq">Situação</th>' : ''}<th class="esq">Pessoa</th><th class="esq">Área</th>` +
      cols.map(i => `<th class="${st.ind === i.id ? 'colsel' : ''}">${ROT_CURTO[i.id]}${i.marca === 'transicao' ? '*' : ''}</th>`).join('') + '</tr>';
    h += `<tr>${B ? '<th class="meta"></th>' : ''}<th class="meta esq">meta R005 →</th><th class="meta"></th>` +
      cols.map(i => `<th class="meta">${i.id === 'INOVA' ? inovaCab : i.n + META_TXT[i.cad]}</th>`).join('') + '</tr>';

    const linhaHTML = (l, pre, sep) =>
      `<tr data-p="${l.p}" class="${st.pessoa === l.p ? 'sel' : ''}${sep ? ' sep' : ''}${B && st.pessoa !== null && st.pessoa !== l.p ? ' esmaecido' : ''}">${pre}` +
      `<td class="nome esq">${esc(l.pessoa.nome)}</td><td class="area esq">${l.pessoa.area}</td>` +
      cols.map(i => celulaHTML(i.id, l.c[i.id], B)).join('') + '</tr>';

    if (B) {
      const grupos = [['pend', 'Sem justificativa'], ['just', 'Com justificativa'], ['ok', 'Em dia']];
      let primeiro = true;
      grupos.forEach(([s, rot]) => {
        const g = ordenar(ls.filter(l => l.sit === s));
        if (!g.length) {
          if (s !== 'ok') {
            const semLanc = s === 'just' && p.udu < D.cobertura.justif[0];
            h += `<tr class="${primeiro ? '' : 'sep'}"><td class="grp ${s}">${rot} (0)</td><td colspan="${cols.length + 2}" class="esq" style="color:var(--text-secondary)">` +
              (semLanc ? `nenhuma justificativa lançada antes de ${dataBR(D.cobertura.justif[0])}` : 'ninguém neste grupo') + '</td></tr>';
            primeiro = false;
          }
          return;
        }
        g.forEach((l, k) => {
          const pre = k === 0 ? `<td class="grp ${s}" rowspan="${g.length}">${rot} (${g.length})</td>` : '';
          h += linhaHTML(l, pre, k === 0 && !primeiro);
        });
        primeiro = false;
      });
    } else {
      ls.forEach((l, k) => { h += linhaHTML(l, '', k > 0 && ls[k - 1].pessoa.area !== l.pessoa.area); });
    }
    h += '</table>';
    h += `<div class="legenda">* transição D-2: AST = toda Inspeção de Atividades; RC = Inspeção com risco crítico = SIM · <b>s/d</b> = sem export local · — = não se aplica à função` +
      (st.visao === 'semana' ? ' · Inova: acumulado do mês, sem status (cadência mensal)' : '') + '</div>';
    el.innerHTML = h;

    el.querySelectorAll('td[data-i]').forEach(td => {
      const tr = td.parentElement; const l = ls.find(x => x.p === +tr.dataset.p);
      td.addEventListener('mousemove', ev => mostrarDica(ev, textoCelula(td.dataset.i, l.c[td.dataset.i], l.pessoa)));
      td.addEventListener('mouseleave', esconderDica);
    });
    el.querySelectorAll('td.nome').forEach(td => td.addEventListener('click', () => {
      const id = +td.parentElement.dataset.p; st.pessoa = st.pessoa === id ? null : id; desenhar();
    }));
  }

  // ---------------------------------------------------------------- (3) aderência + tendência (Deneb/Vega → SVG simples)
  const NS = 'http://www.w3.org/2000/svg';
  function svgEl(tag, attrs, pai, texto) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (texto !== undefined) e.textContent = texto;
    if (pai) pai.appendChild(e);
    return e;
  }
  function semanasDoPeriodo(p) {
    if (p.tipo === 'semana') return [p.id];
    return semanas.filter(s => {   // semana ISO pertence ao mês da sua quinta-feira
      const q = new Date(s.ini + 'T12:00:00'); q.setDate(q.getDate() + 3);
      return q.toISOString().slice(0, 7) === p.ini.slice(0, 7);
    }).map(s => s.id);
  }

  function desenharV3() {
    const el = document.getElementById('v3');
    const p = per();
    const [, , W0] = GEO[st.variacao].v3;
    const W = W0 - 32;
    el.innerHTML = `<span class="tipo">Deneb</span><h2>Aderência e tendência por área</h2>
      <div class="sub">${p.rotulo} · ${st.area === 'Todas' ? 'todas as áreas' : st.area}</div>`;
    const svg = svgEl('svg', { width: W, height: 386 }, el);
    const labelW = st.variacao === 'B' ? 132 : 96;
    const bulletW = st.variacao === 'B' ? 180 : 150;
    const trackW = bulletW - 66;
    const sx0 = labelW + bulletW;
    const sw = (W - sx0) / 3;
    const plotW = sw - 10, plotH = 28;
    const T = (x, y, t, o) => svgEl('text', Object.assign({ x, y, 'font-size': 14, fill: '#566978' }, o || {}), svg, t);

    T(0, 14, 'Clique filtra'); T(labelW, 14, 'Aderência');
    T(sx0, 14, 'Tendência semanal (0–100%)');
    D.areas.forEach((a, k) => T(sx0 + k * sw, 34, a, {
      fill: st.area === 'Todas' || st.area === a ? '#163247' : '#566978', 'font-weight': st.area === a ? 'bold' : 'normal',
    }));
    svgEl('line', { x1: 0, x2: W, y1: 42, y2: 42, stroke: '#BBBDBF' }, svg);

    const ad = Object.fromEntries(D.aderencia[chave(st.periodo)].map(x => [x.i, x]));
    const selSem = semanasDoPeriodo(p);
    const rowH = 42, y0 = 48;
    IND.forEach((ind, k) => {
      const y = y0 + k * rowH;
      const g = svgEl('g', { class: 'linha-ind', opacity: st.ind && st.ind !== ind.id ? 0.4 : 1 }, svg);
      svgEl('rect', { x: 0, y: y - 2, width: W, height: rowH - 2, fill: st.ind === ind.id ? '#E6EEF6' : '#FFFFFF' }, g);
      svgEl('text', { x: 4, y: y + 16, 'font-size': 16, fill: '#163247', 'font-weight': st.ind === ind.id ? 'bold' : 'normal' }, g, ind.rotulo);
      if (ind.marca) svgEl('text', { x: 4, y: y + 34, 'font-size': 14, fill: ind.marca === 'transicao' ? '#8A5A00' : '#566978' }, g,
        ind.marca === 'transicao' ? 'transição D-2' : 'sem export local');
      const a = ad[ind.id];
      if (a.estado === 'ok') {
        svgEl('rect', { x: labelW, y: y + 8, width: trackW, height: 14, fill: '#E6E7E8' }, g);
        svgEl('rect', { x: labelW, y: y + 8, width: Math.max(1, a.ad * trackW), height: 14, fill: '#0057A5' }, g);
        svgEl('line', { x1: labelW + trackW, x2: labelW + trackW, y1: y + 3, y2: y + 27, stroke: '#163247', 'stroke-width': 2 }, g);
        svgEl('text', { x: labelW + trackW + 8, y: y + 20, 'font-size': 16, 'font-weight': 'bold', fill: '#163247' }, g, pct(a.ad));
      } else {
        const msg = { sd: 'sem dado local', mensal: 'mensal: ver Mês', sem_meta: 'sem meta no período' }[a.estado];
        svgEl('text', { x: labelW, y: y + 20, 'font-size': 14, fill: '#566978' }, g, msg);
      }
      // pequenos múltiplos por área, mesma escala
      D.areas.forEach((ar, j) => {
        const x = sx0 + j * sw, yb = y + 34, yt = yb - plotH;
        const ga = svgEl('g', { opacity: st.area === 'Todas' || st.area === ar ? 1 : 0.35 }, g);
        if (ind.cad === 'mes' || a.estado === 'sd') {
          if (ind.cad === 'mes' && a.estado !== 'sd') svgEl('text', { x, y: y + 20, 'font-size': 14, fill: '#566978' }, ga, 'mensal');
          return;
        }
        const xs = i => x + (i / (semanas.length - 1)) * plotW;
        const ys = v => yb - v * plotH;
        semanas.forEach((s, i) => {
          if (selSem.includes(s.id)) svgEl('rect', { x: xs(i) - plotW / (semanas.length - 1) / 2, y: yt - 2, width: plotW / (semanas.length - 1), height: plotH + 4, fill: '#E6EEF6' }, ga);
        });
        svgEl('line', { x1: x, x2: x + plotW, y1: yt, y2: yt, stroke: '#BBBDBF', 'stroke-dasharray': '2 2' }, ga);
        svgEl('line', { x1: x, x2: x + plotW, y1: yb, y2: yb, stroke: '#BBBDBF' }, ga);
        const serie = semanas.map(s => {
          const v = (D.aderencia[`${s.id}|${ar}`] || []).find(z => z.i === ind.id);
          return v && v.estado === 'ok' ? v.ad : null;
        });
        let d = '';
        serie.forEach((v, i) => { if (v === null) return; d += (i && serie[i - 1] !== null ? 'L' : 'M') + xs(i).toFixed(1) + ' ' + ys(v).toFixed(1); });
        svgEl('path', { d, fill: 'none', stroke: '#0057A5', 'stroke-width': 2 }, ga);
        if (p.tipo === 'semana') {
          const i = semanas.findIndex(s => s.id === st.periodo);
          if (serie[i] !== null) svgEl('circle', { cx: xs(i), cy: ys(serie[i]), r: 3.5, fill: '#0057A5' }, ga);
        }
        const alvo = svgEl('rect', { x, y: yt - 4, width: plotW, height: plotH + 8, fill: 'transparent' }, ga);
        alvo.addEventListener('mousemove', ev => mostrarDica(ev, `<b>${ind.rotulo} · ${ar}</b><br>` +
          semanas.map((s, i) => `${s.curto}: ${serie[i] === null ? '—' : pct(serie[i])}`).join(' · ')));
        alvo.addEventListener('mouseleave', esconderDica);
      });
      g.addEventListener('click', () => { st.ind = st.ind === ind.id ? null : ind.id; desenhar(); });
      if (a.estado === 'ok') {
        const alvoB = svgEl('rect', { x: labelW, y, width: bulletW, height: rowH - 4, fill: 'transparent' }, g);
        alvoB.addEventListener('mousemove', ev => mostrarDica(ev, `<b>${ind.rotulo} · ${p.rotulo}</b><br>Aderência ${pct(a.ad)} = Σ mín(realizado, meta) ÷ Σ meta descontada<br>Realizado ${a.real} · meta descontada ${num(a.meta)}<br>${a.nok} de ${a.n} pessoas atingiram a meta`));
        alvoB.addEventListener('mouseleave', esconderDica);
      }
    });
    const yN = y0 + IND.length * rowH + 4;
    svgEl('line', { x1: 0, x2: W, y1: yN - 4, y2: yN - 4, stroke: '#E3EBF0' }, svg);
    const c = D.contagens[chave(st.periodo)];
    const v = t => (c[t] === null ? '—' : c[t]);
    T(4, yN + 16, `Notificação ${v('NOTIF')} · PARE ${v('PARE')}`, { fill: '#163247', 'font-size': 16 });
    T(sx0, yN + 16, 'só contagem, sem meta (D-3)');
    T(4, yN + 36, c.NOTIF === null ? 'sem dado local no período (o export local só cobre jun/2026)' : '');
  }

  // ---------------------------------------------------------------- (4) data de corte por fonte (tabela nativa)
  function desenharV4() {
    const el = document.getElementById('v4');
    const p = per();
    const linhasF = [];
    D.fontes.forEach(f => {
      if (f.chave === 'tm') return;
      let fonte = f.fonte, usa = f.usa, ate, cob, cls;
      if (f.chave === 'atp') { fonte = 'Listas ATP e T&M'; usa = 'ATP, T&M'; ate = '—'; cob = 'sem export'; cls = 'cob-sd'; }
      else {
        const c = D.cobertura[f.chave];
        const cobre = c && c[0] <= p.ini && c[1] >= p.udu;
        if (f.chave === 'notpare') ate = 'só jun/2026';
        else if (f.chave === 'justif') ate = `desde ${dataBR(c[0])}`;
        else ate = dataBR(c[1]);
        if (f.chave === 'justif') { cob = p.udu < c[0] ? 'nenhum' : 'cobre'; cls = p.udu < c[0] ? 'cob-sd' : 'cob-ok'; }
        else { cob = cobre ? 'cobre' : 'não cobre'; cls = cobre ? 'cob-ok' : 'cob-nao'; }
      }
      linhasF.push(`<tr><td>${fonte}</td><td>${usa}</td><td>${ate}</td><td class="${cls}">${cob}</td></tr>`);
    });
    linhasF.push(`<tr><td>Cadastro provisório</td><td>pessoas</td><td>painel antigo</td><td class="cob-sd">${D.pessoas.length} · D-6</td></tr>`);
    el.innerHTML = `<span class="tipo">nativo: tabela</span><h2>Data de corte por fonte</h2>
      <div class="sub">cópias locais de ${D.copia_em} · referência ${D.ref}</div>
      <table class="fontes"><tr><th style="width:34%">Fonte</th><th style="width:16%">Usada em</th><th style="width:26%">Dados até</th><th>No período</th></tr>${linhasF.join('')}</table>`;
  }

  // ---------------------------------------------------------------- rodapé (Deneb × nativo)
  function rodape() {
    const linhasR = [
      ['Topo: assinatura, nome da área', '—', 'Imagem + caixa de texto', '—'],
      ['Visão (Semana | Mês)', '—', 'Segmentador em blocos, seleção única', 'dPeriodo[Tipo] (tabela de períodos desconectada)'],
      ['Período', '—', 'Segmentador suspenso, seleção única; padrão = última semana fechada', 'dPeriodo[Rótulo], ordenado por dPeriodo[Início] desc.'],
      ['Área', '—', 'Segmentador em blocos', 'dPessoa[Área]'],
      ['Limpar filtros', '—', 'Botão (ação Limpar todos os segmentadores) — volta ao padrão', '—'],
      ['Selo "R005 retroativa"', '—', 'Cartão/caixa de texto com valor dinâmico', '[Aviso meta retroativa] (texto; vazio a partir de 30/03/2026)'],
      ['(1) Meta não atingida — lista (var. A)', 'deneb/rotina-lista-pendencias.json (grupos dinâmicos, estado vazio, clique = filtro por pessoa)', 'Plano B se o Deneb não for liberado: 2 tabelas com filtro de visual em [Situação pessoa]', 'dPessoa[Nome], [Situação pessoa], [Texto falta], [Dias úteis justificados]'],
      ['(2) Pessoa × indicador (var. A)', '—', 'Matriz: linhas dPessoa[Nome], dPessoa[Área]; colunas dIndicador[Rótulo]; valor [Status texto]; fundo e fonte por [Status cor fundo]/[Status cor texto] (formatação por valor de campo); dica com realizado/meta', '[Realizado], [Meta descontada], [Falta], [Status texto], cores'],
      ['(1+2) Grade única ordenada (var. B)', 'deneb/rotina-grade-situacao.json (agrupada por situação: precisa de layout dinâmico)', '—', 'idem + [Situação pessoa]'],
      ['(3) Aderência + tendência por área', 'deneb/rotina-aderencia-tendencia.json (barras com marca de 100% + pequenos múltiplos com a mesma escala; clique filtra dIndicador)', '—', '[Aderência teto pessoa] por indicador × área × semana; dPeriodo; [Pessoas na meta]'],
      ['Notificação / PARE', 'linha de texto dentro do (3)', '—', '[Contagem Notificação], [Contagem PARE] (sem meta, D-3)'],
      ['(4) Data de corte por fonte', '—', 'Tabela com formatação condicional de texto', 'dFonte[Fonte], [Dados até], [Cobertura no período]'],
      ['Dicas (tooltips)', 'tooltip do Vega no (1), (3)', 'Dica padrão da matriz no (2)', 'idem'],
    ];
    const tab = '<table><tr><th>Elemento</th><th>Deneb (spec)</th><th>Nativo (tipo)</th><th>Medidas/campos (pedir ao especialista-dados)</th></tr>' +
      linhasR.map(r => '<tr>' + r.map(c => `<td>${c}</td>`).join('') + '</tr>').join('') + '</table>';
    document.getElementById('rodape-conteudo').innerHTML = tab + `
      <h3>Regras aplicadas (brief, seção 13 — D-1…D-5)</h3>
      <ul>
        <li>Metas R005 por pessoa: ATP/AST/RC 1 por dia útil · DDS 3/semana · CCFV 2/semana · T&M 1/semana (só Coordenador) · Inova 2/mês (todos). Notificação/PARE só contagem.</li>
        <li>Dia útil = seg–sex sem feriado (13 nacionais de 2026; no período: ${D.feriados_no_periodo.join(', ')}); semana ISO seg–dom. Meta de período = soma das metas nativas, proporcional aos dias úteis não justificados.</li>
        <li>Dia útil justificado sai da meta. Status: OK (realizado ≥ meta) &gt; Justificado (há dia útil justificado) &gt; Pendente. Aderência = Σ mín(realizado, meta) ÷ Σ meta (teto de 100% por pessoa). Sem índice ponderado.</li>
      </ul>
      <h3>O que foi cortado por redundância</h3>
      <ul>
        <li>Velocímetros e cartões "Realizadas / Prevista" → barra com marca de 100% e números na dica.</li>
        <li>Linha de resumo com contagens (repetiria os títulos dos grupos da lista) e valores nas linhas de tendência (repetiriam a barra).</li>
        <li>Legenda de cores separada → status escrito na célula. Colunas Notificação/PARE na grade → 1 linha de contagem.</li>
        <li>Ícone "DESCONSIDERAR" do Planejador → "—" (não se aplica, R005). Índice ponderado → removido (D-5).</li>
      </ul>
      <h3>Dados</h3>
      <ul>
        <li>Gerado por <code>python -I prototipos/rotina-visao-geral/gera_dados.py</code> em ${D.gerado_em}; cópias locais de ${D.copia_em}; referência ${D.ref}. Números conferem com <code>qualidade/relatorios/reconciliacao-2026-02.md</code> no mesmo escopo.</li>
        <li>Cadastro provisório: ${D.pessoas.length} pessoas do painel antigo, sem exclusão por nome (D-6 pendente). ${D.sem_linha_justificativa} pessoas não têm linha na grade de justificativas.</li>
        <li>Notas, variações e perguntas: <code>NOTAS.md</code>.</li>
      </ul>`;
  }

  // ---------------------------------------------------------------- variações A/B
  const DESC = {
    A: 'A: lista nominal na área nobre + matriz nativa ao lado. Pró: leitura direta no DMS, grade quase toda nativa. Contra: o nome aparece duas vezes.',
    B: 'B: uma grade só, ordenada por situação, com "quanto falta" na célula. Pró: sem repetição, mais espaço para tendência. Contra: depende do Deneb.',
  };
  ['A', 'B'].forEach(v => document.getElementById('var' + v).addEventListener('click', () => { st.variacao = v; st.pessoa = null; desenhar(); }));

  function desenhar() {
    document.getElementById('varA').setAttribute('aria-pressed', String(st.variacao === 'A'));
    document.getElementById('varB').setAttribute('aria-pressed', String(st.variacao === 'B'));
    document.getElementById('desc-var').textContent = DESC[st.variacao];
    esconderDica();
    posicionar();
    desenharSegmentadores();
    desenharLista();
    desenharGrade();
    desenharV3();
    desenharV4();
  }
  rodape();
  // estado inicial pela URL (para capturas): ?var=B&visao=mes&periodo=M2026-02&area=Porto&ind=CCFV
  const q = new URLSearchParams(location.search);
  if (q.get('var')) st.variacao = q.get('var');
  if (q.get('visao')) { st.visao = q.get('visao'); st.periodo = st.visao === 'mes' ? mesPadrao : semanaPadrao; }
  if (q.get('periodo')) st.periodo = q.get('periodo');
  if (q.get('area')) st.area = q.get('area');
  if (q.get('ind')) st.ind = q.get('ind');
  desenhar();
})();
