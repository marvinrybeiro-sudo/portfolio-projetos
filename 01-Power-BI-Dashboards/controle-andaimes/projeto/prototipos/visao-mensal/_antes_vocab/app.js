// Protótipo Controle de Andaimes — 4 páginas (Visão Mensal, Permanência, Áreas e C.C, Documentação).
// Todos os números vêm de window.DADOS (dados.js ← dados.json da réplica das regras). Nada é inventado:
// quando o recorte pedido não existe nos dados do protótipo, o visual mostra "medida a gerar".
// Só reproduz o que o Deneb (Vega, SVG simples) ou o visual nativo do Power BI conseguem fazer.
(function () {
  'use strict';
  const D = window.DADOS;
  const palco = document.getElementById('palco');
  const area = document.getElementById('area');

  // ---------------------------------------------------------------- constantes
  const MESES = [...new Set(D.kpis_mes.map(k => k.mes))].sort();
  const ULTIMO = MESES[MESES.length - 1];
  const NM = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
  const COR = {
    texto: '#163247', sec: '#566978', borda: '#E3EBF0', azul: '#0057A5', azul10: '#E6EEF6', grade: '#E3EBF0',
  };
  // Grupos de cobrança na ordem fixa do empilhamento (base → topo). Cores medidas com paleta.py.
  const GV = {
    MONT: { id: 'MONT', nome: 'Montagem', curto: 'Montagem', membros: ['HORA NORMAL', 'HORA EXTRA', 'NOTURNO'], cor: '#0057A5' },
    REC: { id: 'REC', nome: 'Recobrança', curto: 'Recobrança', membros: ['RECOBRANÇA'], cor: '#A98C70' },
    FIX: { id: 'FIX', nome: 'Fixo', curto: 'Fixo', membros: ['FIXO'], cor: '#3795BE' },
    OUT: { id: 'OUT', nome: 'HH, ajuste e desmontagem', curto: 'HH, ajuste, desmont.', membros: ['HH', 'AJUSTE', 'DESMONTAGEM'], cor: '#808284' },
    SPOT: { id: 'SPOT', nome: 'SPOT', curto: 'SPOT', membros: ['SPOT'], cor: '#1F3A4D' },
  };
  const ORDEM_GV = ['MONT', 'REC', 'FIX', 'OUT', 'SPOT'];
  const PERM = ['RECOBRANÇA', 'FIXO'];
  const FAIXAS = [
    { id: 'f1', nome: 'menos de 3 meses', membros: ['< 1 mês', '1 a 2 meses'] },
    { id: 'f2', nome: '3 a 5 meses', membros: ['3 a 5 meses'] },
    { id: 'f3', nome: '6 a 11 meses', membros: ['6 a 11 meses'] },
    { id: 'f4', nome: '12 meses ou mais', membros: ['12 a 23 meses', '24 meses ou mais'] },
    { id: 'f5', nome: 'sem data de início', membros: ['Sem data'] },
  ];
  const DIRETORIAS = { Todas: ['REFINARIA', 'PORTO', 'PAE', 'REDUÇÃO'], Refinaria: ['REFINARIA', 'PORTO', 'PAE'], 'Redução': ['REDUÇÃO'] };
  const PAGINAS = [
    { id: 'mensal', nome: 'Visão Mensal' },
    { id: 'perm', nome: 'Permanência' },
    { id: 'areas', nome: 'Áreas e C.C' },
    { id: 'doc', nome: 'Documentação' },
  ];

  // ---------------------------------------------------------------- estado
  // Segmentadores (sincronizados entre páginas) + seleção de visual (filtro cruzado: uma por vez, como no Power BI).
  const S = { pagina: 'mensal', mes: ULTIMO, planta: 'Todas', diretoria: 'Todas', cross: null, docAba: 0 };

  // ---------------------------------------------------------------- formatação pt-BR
  const nf = (d) => new Intl.NumberFormat('pt-BR', { minimumFractionDigits: d, maximumFractionDigits: d });
  const NF0 = nf(0), NF1 = nf(1), NF2 = nf(2);
  const menos = (s) => s.replace('-', '−');
  const fR = (v) => menos('R$ ' + NF2.format(v));
  const fRc = (v) => {
    const a = Math.abs(v);
    if (a >= 1e6) return menos('R$ ' + NF2.format(v / 1e6) + ' mi');
    if (a >= 1e3) return menos('R$ ' + NF1.format(v / 1e3) + ' mil');
    return menos('R$ ' + NF0.format(v));
  };
  const fMil = (v) => menos(NF0.format(v / 1e3));
  const fN = (v, d = 0) => menos(nf(d).format(v));
  const fP = (p, d = 1) => menos(nf(d).format(p * 100) + '%');
  const fPP = (p) => (p > 0 ? '+' : '') + menos(NF1.format(p * 100)) + ' p.p.';
  const seta = (x) => (x > 0.0005 ? '▲' : x < -0.0005 ? '▼' : '=');
  const fD = (p) => (p === null || !isFinite(p) ? '—' : `${seta(p)} ${p > 0 ? '+' : ''}${fP(p)}`);
  const rotMes = (m) => NM[+m.slice(5) - 1] + '/' + m.slice(2, 4);
  const rotCurto = (m) => NM[+m.slice(5) - 1];
  const mesAnt = (m) => { const i = MESES.indexOf(m); return i > 0 ? MESES[i - 1] : null; };
  const mesesAte = (m) => MESES.filter(x => x <= m);
  const pad = (n) => String(n).padStart(2, '0');
  function ciclo(m) {
    const a = +m.slice(0, 4), mm = +m.slice(5);
    const pa = mm === 1 ? 12 : mm - 1, ya = mm === 1 ? a - 1 : a;
    return `21/${pad(pa)}–20/${pad(mm)}/${a}` + (ya !== a ? '' : '');
  }
  const fData = (s) => s ? s.slice(8, 10) + '/' + s.slice(5, 7) + '/' + s.slice(0, 4) : '—';
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const corta = (s, n) => (s.length > n ? s.slice(0, n - 1) + '…' : s);

  // ---------------------------------------------------------------- dicas (tooltips)
  let DICAS = [];
  const dica = (html) => { DICAS.push(html); return ` data-dica="${DICAS.length - 1}"`; };
  const tabDica = (titulo, linhas) =>
    `<div class="dt">${esc(titulo)}</div><table>${linhas.map(([a, b]) => `<tr><td>${esc(a)}</td><td class="n">${esc(b)}</td></tr>`).join('')}</table>`;
  const AVISO_MEDIDA = (motivo) => `<span class="aviso-medida"${dica(`<div class="dt">Medida a gerar</div>${esc(motivo)}`)}>medida a gerar</span>`;

  // ---------------------------------------------------------------- filtros e agregações
  function F() {
    const c = S.cross || {};
    return {
      mes: c.tipo === 'mes' ? c.valor : S.mes,
      origem: c.tipo === 'origem' ? c.valor : S.planta,
      diretoria: S.diretoria,
      grupos: c.tipo === 'grupo' ? GV[c.valor].membros : (c.tipo === 'gperm' || c.tipo === 'faixa') ? [c.grupo || c.valor] : null,
      cc: c.tipo === 'cc' ? c.valor : null,
      faixa: c.tipo === 'faixa' ? c.valor : null,
    };
  }
  const POR_MES = {};
  D.mensal.forEach(r => (POR_MES[r.mes] = POR_MES[r.mes] || []).push(r));
  const passa = (r, f) => (f.origem === 'Todas' || r.origem === f.origem) && (f.diretoria === 'Todas' || r.diretoria === f.diretoria)
    && (!f.grupos || f.grupos.includes(r.grupo)) && (!f.cc || r.cc === f.cc);

  // KPIs de um mês. Usa o registro exato da réplica (kpis_mes / kpis_mes_diretoria) quando o recorte existe nele;
  // senão soma a tabela "mensal" (agregada por mês × origem × diretoria × grupo × C.C).
  function kpi(mes, f) {
    const r = { valor: 0, andaimes: 0, ml_montado: 0, ml_perm: 0, custo_perm: 0, val_rec: 0, val_fix: 0, and_rec: 0, and_fix: 0, ml_rec: 0, ml_fix: 0, assets: null, porGrupo: {} };
    (POR_MES[mes] || []).forEach(x => {
      if (!passa(x, f)) return;
      r.valor += x.valor; r.andaimes += x.andaimes; r.ml_montado += x.ml_montado; r.ml_perm += x.ml_permanencia;
      r.porGrupo[x.grupo] = (r.porGrupo[x.grupo] || 0) + x.valor;
      if (x.grupo === 'RECOBRANÇA') { r.val_rec += x.valor; r.and_rec += x.andaimes; r.ml_rec += x.ml_permanencia; }
      if (x.grupo === 'FIXO') { r.val_fix += x.valor; r.and_fix += x.andaimes; r.ml_fix += x.ml_permanencia; }
    });
    r.custo_perm = r.val_rec + r.val_fix;
    if (!f.grupos && !f.cc) {
      let ex = null;
      if (f.diretoria !== 'Todas') {
        ex = D.kpis_mes_diretoria.find(k => k.mes === mes && k.diretoria === f.diretoria && (f.origem === 'Todas' || k.origem === f.origem));
        const d = D.distintos.find(k => k.mes === mes && k.diretoria === f.diretoria && (f.origem === 'Todas' || k.origem === f.origem));
        r.assets = d ? d.assets : 0;
      } else {
        ex = D.kpis_mes.find(k => k.mes === mes && k.escopo === (f.origem === 'Todas' ? 'Total' : f.origem));
        r.assets = ex ? ex.assets : 0;
      }
      if (ex) {
        r.valor = ex.valor; r.andaimes = ex.andaimes; r.ml_montado = ex.ml_montado; r.ml_perm = ex.ml_permanencia;
        r.custo_perm = ex.custo_permanencia; r.val_rec = ex.valor_recobranca; r.val_fix = ex.valor_fixo;
      }
    }
    r.pct_perm = r.valor ? r.custo_perm / r.valor : null;
    return r;
  }
  // Assets distintos em permanência: só existe na réplica por diretoria (soma entre diretorias pode contar a mesma TAG 2×).
  function assetsPerm(mes, f) {
    if (f.cc || f.faixa || (f.grupos && !(f.grupos.length === 2))) return null;
    let dir = f.diretoria;
    if (dir === 'Todas' && f.origem === 'Redução') dir = 'REDUÇÃO';
    if (dir === 'Todas') return null;
    const d = D.distintos.find(k => k.mes === mes && k.diretoria === dir);
    return d ? d.assets_permanencia : 0;
  }
  // Faixas de idade: a réplica tem mês × origem × grupo × faixa (sem diretoria e sem C.C).
  function faixas(mes, f) {
    if (f.cc) return { erro: 'Faixa de idade por C.C não está nos dados do protótipo (o modelo calcula com Dim_FaixaIdade).' };
    let origem = f.origem;
    if (f.diretoria === 'REDUÇÃO') origem = 'Redução';
    else if (f.diretoria !== 'Todas') return { erro: `Faixa de idade por diretoria (${f.diretoria}) não está nos dados do protótipo; a réplica separa só por planta. No modelo sai de Dim_FaixaIdade × Diretoria.` };
    const out = { RECOBRANÇA: {}, FIXO: {} };
    FAIXAS.forEach(fx => { out.RECOBRANÇA[fx.id] = { valor: 0, linhas: 0, ml: 0 }; out.FIXO[fx.id] = { valor: 0, linhas: 0, ml: 0 }; });
    D.faixas_idade.forEach(r => {
      if (r.mes !== mes || (origem !== 'Todas' && r.origem !== origem)) return;
      const fx = FAIXAS.find(x => x.membros.includes(r.faixa));
      const o = out[r.grupo] && out[r.grupo][fx.id];
      if (!o) return;
      o.valor += r.valor; o.linhas += r.linhas; o.ml += r.ml;
    });
    return out;
  }
  const media = (arr) => arr.length ? arr.reduce((a, b) => a + b, 0) / arr.length : null;

  // ---------------------------------------------------------------- SVG
  const svg = (w, h, corpo, extra = '') => `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" ${extra}>${corpo}</svg>`;
  const txt = (x, y, s, o = {}) => `<text x="${x}" y="${y}" font-size="${o.fs || 14}" fill="${o.cor || COR.texto}" text-anchor="${o.anc || 'start'}"${o.bold ? ' font-weight="bold"' : ''}${o.halo ? ' paint-order="stroke" stroke="#fff" stroke-width="4" stroke-linejoin="round"' : ''}${o.attr || ''}>${esc(s)}</text>`;
  function nice(max, n = 4) {
    if (!(max > 0)) return { step: 1, top: 1 };
    const raw = max / n, p = 10 ** Math.floor(Math.log10(raw));
    const step = [1, 2, 2.5, 5, 10].find(x => x * p >= raw) * p;
    return { step, top: Math.ceil(max / step) * step };
  }
  function sparkline(vals, sel, w = 112, h = 44) {
    const ok = vals.filter(v => v !== null);
    const mn = Math.min(...ok), mx = Math.max(...ok);
    const X = (i) => 4 + i * (w - 8) / (vals.length - 1);
    const Y = (v) => mx === mn ? h / 2 : 4 + (h - 8) * (1 - (v - mn) / (mx - mn));
    const pts = vals.map((v, i) => `${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join(' ');
    const i = sel;
    return svg(w, h, `<polyline points="${pts}" fill="none" stroke="${COR.sec}" stroke-width="1.5"/>` +
      `<circle cx="${X(i)}" cy="${Y(vals[i])}" r="4" fill="${COR.azul}"/>`, 'aria-hidden="true"');
  }

  // ---------------------------------------------------------------- partes comuns
  function topo() {
    return `<div class="abs topo-marca"><img src="img/empresax-assinatura-cor-456.png" alt="EMPRESAX — EmpresaX, Parceira-A, Parceira-B"><span class="traco"></span><span class="descritor">Controle de<br>Andaimes</span></div>
    <nav class="abs menu" aria-label="Páginas">${PAGINAS.map(p => `<button type="button" data-acao="pagina" data-valor="${p.id}"${S.pagina === p.id ? ' aria-current="page"' : ''}>${p.nome}</button>`).join('')}</nav>`;
  }
  function rotCross() {
    const c = S.cross; if (!c) return '';
    const t = { mes: `Mês: ${rotMes(c.valor)}`, origem: `Planta: ${c.valor}`, grupo: `Grupo: ${c.valor && GV[c.valor] ? GV[c.valor].nome : ''}`, gperm: `Grupo: ${c.valor === 'FIXO' ? 'Fixo' : 'Recobrança'}`, cc: `C.C: ${corta(c.valor, 34)}`, faixa: `${c.grupo === 'FIXO' ? 'Fixo' : 'Recobrança'} · ${(FAIXAS.find(x => x.id === c.valor) || {}).nome}` }[c.tipo];
    return `<span class="chip"${dica('Seleção feita num visual (filtro cruzado). Clique de novo no item ou no ✕ para tirar.')}>Filtrado por ${esc(t)} <button type="button" data-acao="limpar-cross" aria-label="Tirar seleção">✕</button></span>`;
  }
  function filtros() {
    const dirs = DIRETORIAS[S.planta];
    const corte = `Dados até <b>${rotMes(ULTIMO)}</b> (medição ${ciclo(ULTIMO)})<br>arquivos de ${fData(D.meta.fontes[0].gravado_em.slice(0, 10))}`;
    if (S.pagina === 'doc') return `<div class="abs filtros"><span class="meta-corte" style="margin-left:0;text-align:left">${corte.replace('<br>', ' · ')}</span></div>`;
    return `<div class="abs filtros">
      <label class="seg">Mês <select data-acao="mes" aria-label="Mês de fechamento">${MESES.slice().reverse().map(m => `<option value="${m}"${m === S.mes ? ' selected' : ''}>${rotMes(m)}</option>`).join('')}</select></label>
      <div class="seg" role="group" aria-label="Planta">Planta <span class="botoes">${['Todas', 'Refinaria', 'Redução'].map(p => `<button type="button" data-acao="planta" data-valor="${p}" aria-pressed="${S.planta === p}">${p}</button>`).join('')}</span></div>
      <label class="seg">Diretoria <select data-acao="diretoria" aria-label="Diretoria"><option value="Todas">Todas</option>${dirs.map(d => `<option value="${d}"${S.diretoria === d ? ' selected' : ''}>${d.charAt(0) + d.slice(1).toLowerCase()}</option>`).join('')}</select></label>
      <button type="button" class="btn-limpar" data-acao="limpar">Limpar filtros</button>
      ${rotCross()}
      <span class="meta-corte">${corte}</span>
    </div>`;
  }
  const resumo = (html) => `<div class="abs resumo" data-vira="Nativo · cartão (medida de texto)"><span>${html}</span></div>`;
  const vis = (pos, vira, corpo) => `<section class="abs vis" style="${pos}" data-vira="${vira}">${corpo}</section>`;
  const contexto = (f) => {
    const p = [];
    if (f.origem !== 'Todas') p.push(f.origem);
    if (f.diretoria !== 'Todas') p.push('diretoria ' + f.diretoria.charAt(0) + f.diretoria.slice(1).toLowerCase());
    if (f.cc) p.push('C.C ' + f.cc);
    if (S.cross && S.cross.tipo === 'grupo') p.push('grupo ' + GV[S.cross.valor].nome);
    return p.length ? p.join(' · ') + ': ' : '';
  };

  function cartaoKpi(pos, titulo, valorHtml, linhas, spark) {
    return `<section class="abs vis kpi" style="${pos}">
      <div class="t">${titulo}</div><div class="v">${valorHtml}</div>
      ${linhas.map(l => `<div class="l${l.s ? ' s' : ''}"${l.dica ? dica(l.dica) : ''}>${l.h}</div>`).join('')}
      <div class="spark"${spark.dica ? dica(spark.dica) : ''}>${spark.svg}</div></section>`;
  }
  // Linhas padrão de contexto de um KPI: Δ vs M-1 e vs média dos meses do ano até o mês.
  function linhasContexto(serie, i, fmt) {
    const v = serie[i], ant = i > 0 ? serie[i - 1] : null;
    const med = media(serie.slice(0, i + 1));
    const l1 = ant === null ? { h: 'sem mês anterior no ano', s: true }
      : { h: `${fD(ant ? v / ant - 1 : null)} vs ${rotMes(MESES[i - 1])} <span style="color:${COR.sec}">(${fmt(ant)})</span>` };
    const l2 = { h: `${fD(med ? v / med - 1 : null)} vs média jan–${rotCurto(MESES[i])} <span style="color:${COR.sec}">(${fmt(med)})</span>` };
    return [l1, l2];
  }
  const dicaSerie = (titulo, serie, fmt, i) => tabDica(titulo, MESES.map((m, k) => [rotMes(m) + (k === i ? ' ◄' : ''), fmt(serie[k])]));

  // ================================================================ PÁGINA 1 — VISÃO MENSAL
  function paginaMensal() {
    const f = F();
    const i = MESES.indexOf(f.mes);
    const K = MESES.map(m => kpi(m, f));
    const k = K[i];
    const serV = K.map(x => x.valor), serP = K.map(x => x.custo_perm), serPct = K.map(x => x.pct_perm || 0), serMl = K.map(x => x.ml_montado), serA = K.map(x => x.andaimes);
    const medV = media(serV.slice(0, i + 1));
    const ccs = topCC(f.mes, { ...f, cc: null });
    const maior = ccs[0];

    // Linha-resumo
    let h = `${esc(contexto(f))}Em <b>${rotMes(f.mes)}</b> o custo foi <b>${fRc(k.valor)}</b>`;
    if (i > 0) h += `, <b>${fD(K[i - 1].valor ? k.valor / K[i - 1].valor - 1 : null)}</b> vs ${rotMes(MESES[i - 1])}`;
    h += ` e <b>${fD(medV ? k.valor / medV - 1 : null)}</b> vs a média jan–${rotCurto(f.mes)}; <b>${k.pct_perm === null ? '—' : fP(k.pct_perm)}</b> é permanência`;
    if (maior && !f.cc) h += `. Maior C.C: <b>${esc(corta(maior.cc, 30))}</b> (${fP(maior.valor / k.valor)})`;
    h += '.';
    let out = resumo(h);

    // KPIs (1 spec Deneb com 4 cartões)
    const W = 379, gap = 12, top = 232, hK = 150;
    const pos = (j) => `left:${24 + j * (W + gap)}px;top:${top}px;width:${W}px;height:${hK}px`;
    const assetsTxt = k.assets === null ? AVISO_MEDIDA('Assets distintos com filtro de C.C ou de grupo: a réplica do protótipo não traz TAGs por C.C/grupo. No modelo é a medida [Assets Distintos] (DISTINCTCOUNT da TAG), que responde a qualquer filtro.') : '';
    out += `<div data-vira="Deneb · kpis-mensal (1 spec, 4 cartões)" class="abs" style="left:24px;top:${top}px;width:1552px;height:${hK}px;pointer-events:none;position:absolute"></div>`;
    const spotMes = k.porGrupo.SPOT || 0;
    out += cartaoKpi(pos(0), 'Valor total do mês', fRc(k.valor), [...linhasContexto(serV, i, fRc), spotMes ? { h: `inclui SPOT: ${fRc(spotMes)} (fora da contagem e do ml)`, s: true } : { h: 'sem SPOT no mês', s: true }],
      { svg: sparkline(serV, i), dica: dicaSerie('Valor total por mês', serV, fR, i) });
    out += cartaoKpi(pos(1), 'Custo de permanência', fRc(k.custo_perm),
      [
        { h: `<b>${k.pct_perm === null ? '—' : fP(k.pct_perm)}</b> do valor do mês` + (i > 0 ? ` · ${seta((k.pct_perm || 0) - (K[i - 1].pct_perm || 0))} ${fPP((k.pct_perm || 0) - (K[i - 1].pct_perm || 0))} vs ${rotCurto(MESES[i - 1])}` : ''), dica: tabDica(`Permanência em ${rotMes(f.mes)}`, [['Recobrança', fR(k.val_rec)], ['Fixo', fR(k.val_fix)], ['Total', fR(k.custo_perm)], ['% do valor do mês', k.pct_perm === null ? '—' : fP(k.pct_perm, 2)]]) },
        ...linhasContexto(serP, i, fRc),
      ],
      { svg: sparkline(serPct, i), dica: dicaSerie('% do mês em permanência', serPct, (v) => fP(v), i) });
    out += cartaoKpi(pos(2), 'ml montado no mês', `${fN(k.ml_montado)}<small>ml</small>`, [...linhasContexto(serMl, i, (v) => fN(v) + ' ml'), { h: `ml em permanência: ${fN(k.ml_perm)} (não somado aqui)`, s: true }],
      { svg: sparkline(serMl, i), dica: dicaSerie('ml montado (HN + HE + noturno + ajuste)', serMl, (v) => fN(v, 2) + ' ml', i) });
    out += cartaoKpi(pos(3), 'Andaimes cobrados', `${fN(k.andaimes)}<small>sem SPOT</small>`, [...linhasContexto(serA, i, (v) => fN(v)), { h: `assets distintos (TAG): ${k.assets === null ? assetsTxt : '<b>' + fN(k.assets) + '</b>'}` }],
      { svg: sparkline(serA, i), dica: dicaSerie('Andaimes cobrados (linhas sem SPOT)', serA, (v) => fN(v), i) });

    // Composição mensal (Deneb)
    out += vis('left:24px;top:394px;width:1000px;height:482px', 'Deneb · composicao-mensal', graficoComposicao(f, i));
    // Plantas no mês (Deneb pequeno)
    out += vis('left:1036px;top:394px;width:540px;height:146px', 'Deneb · plantas-mes', graficoPlantas(f));
    // Top C.C (tabela nativa)
    out += vis('left:1036px;top:552px;width:540px;height:324px', 'Nativo · tabela (barra de dados)', tabelaTopCC(f, ccs, k.valor));
    return out;
  }

  function graficoComposicao(f, iSel) {
    const fBase = { ...f, grupos: null };
    const selG = S.cross && S.cross.tipo === 'grupo' ? S.cross.valor : null;
    const dados = MESES.map(m => {
      const kk = kpi(m, fBase);
      const g = {}; ORDEM_GV.forEach(id => g[id] = GV[id].membros.reduce((a, x) => a + (kk.porGrupo[x] || 0), 0));
      return { m, total: kk.valor, g };
    });
    const w = 968, h = 410, x0 = 52, x1 = w - 196, yT = 26, yB = h - 30;
    const { step, top } = nice(Math.max(...dados.map(d => d.total)));
    const Y = (v) => yB - (v / top) * (yB - yT);
    const band = (x1 - x0) / MESES.length, bw = band * 0.62;
    let c = '';
    for (let v = 0; v <= top + 1e-6; v += step) c += `<line x1="${x0}" x2="${x1}" y1="${Y(v)}" y2="${Y(v)}" stroke="${COR.grade}"/>` + txt(x0 - 8, Y(v) + 5, fMil(v), { anc: 'end', cor: COR.sec });
    const tot = dados.map(d => d.total), mx = Math.max(...tot), mn = Math.min(...tot);
    dados.forEach((d, j) => {
      const xb = x0 + j * band + (band - bw) / 2, sel = j === iSel;
      let acc = 0, segs = '';
      ORDEM_GV.forEach(id => {
        const v = d.g[id]; if (v <= 0) return;
        const yA = Y(acc + v), hh = Y(acc) - Y(acc + v); acc += v;
        let op = sel ? 1 : 0.4; if (selG && selG !== id) op *= 0.3;
        segs += `<rect class="realce" x="${xb}" y="${yA}" width="${bw}" height="${Math.max(hh, 0.5)}" fill="${GV[id].cor}" fill-opacity="${op}" stroke="#fff" stroke-width="1"${dica(tabDica(`${GV[id].nome} · ${rotMes(d.m)}`, [['Valor', fR(v)], ['% do mês', fP(v / d.total)], ['Total do mês', fR(d.total)]]))}/>`;
      });
      c += `<g class="clic" data-acao="cross" data-tipo="mes" data-valor="${d.m}">${segs}<rect x="${x0 + j * band}" y="${yB}" width="${band}" height="28" fill="transparent"/>` +
        txt(xb + bw / 2, yB + 20, rotCurto(d.m), { anc: 'middle', bold: sel, cor: sel ? COR.texto : COR.sec, attr: ' class="mes-rot"' }) + '</g>';
      if (sel || d.total === mx || d.total === mn) c += txt(xb + bw / 2, Y(d.total) - 7, fMil(d.total), { anc: 'middle', bold: sel, cor: sel ? COR.texto : COR.sec });
    });
    // Média do ano até o mês selecionado
    const med = media(tot.slice(0, iSel + 1));
    c += `<line x1="${x0}" x2="${x1}" y1="${Y(med)}" y2="${Y(med)}" stroke="${COR.texto}" stroke-width="1.5" stroke-dasharray="6 4"/>`;
    // Rótulos diretos das séries + rótulo da média na coluna da direita, sem sobreposição
    const last = dados[dados.length - 1];
    let acc = 0; const rots = [];
    ORDEM_GV.forEach(id => { const v = last.g[id]; rots.push({ id, y: Y(acc + v / 2) }); acc += v; });
    rots.push({ id: 'MEDIA', y: Y(med) });
    rots.sort((a, b) => b.y - a.y);
    for (let j = 1; j < rots.length; j++) if (rots[j].y > rots[j - 1].y - 20) rots[j].y = rots[j - 1].y - 20;
    if (rots[rots.length - 1].y < yT) { rots[rots.length - 1].y = yT; for (let j = rots.length - 2; j >= 0; j--) if (rots[j].y < rots[j + 1].y + 20) rots[j].y = rots[j + 1].y + 20; }
    const xl = x1 + 10;
    rots.forEach(r => {
      if (r.id === 'MEDIA') { c += `<line x1="${x1}" x2="${xl + 12}" y1="${Y(med)}" y2="${r.y}" stroke="${COR.texto}" stroke-dasharray="3 3"/>` + txt(xl + 18, r.y + 5, `média jan–${rotCurto(MESES[iSel])}: ${fMil(med)}`); return; }
      const g = GV[r.id], on = !selG || selG === r.id;
      c += `<g class="clic" data-acao="cross" data-tipo="grupo" data-valor="${r.id}"${dica(`<div class="dt">${esc(g.nome)}</div>${esc(g.membros.join(', ').toLowerCase())}<br>Clique para filtrar a página por este grupo.`)} opacity="${on ? 1 : 0.45}">` +
        `<rect x="${xl - 2}" y="${r.y - 11}" width="${w - xl + 2}" height="22" fill="transparent"/>` +
        `<rect x="${xl}" y="${r.y - 6}" width="12" height="12" fill="${g.cor}"/>` + txt(xl + 18, r.y + 5, g.curto, { bold: selG === r.id }) + '</g>';
    });
    const sub = `R$ mil por mês de fechamento · ${rotMes(MESES[iSel])} em destaque · clique num mês para filtrar a página; clique no nome do grupo para filtrar por grupo`;
    return `<h2>Valor por mês e grupo de cobrança</h2><div class="sub">${sub}</div>` + svg(w, h, c, 'role="img" aria-label="Colunas empilhadas do valor por mês e grupo de cobrança"');
  }

  function graficoPlantas(f) {
    const ant = mesAnt(f.mes);
    const fB = { ...f, origem: 'Todas' };
    const tot = kpi(f.mes, fB).valor;
    const lin = ['Refinaria', 'Redução'].map(o => {
      const a = kpi(f.mes, { ...f, origem: o }), b = ant ? kpi(ant, { ...f, origem: o }) : null;
      return { o, v: a.valor, d: b && b.valor ? a.valor / b.valor - 1 : null, dirs: D.kpis_mes_diretoria.filter(x => x.mes === f.mes && x.origem === o && (f.diretoria === 'Todas' || x.diretoria === f.diretoria)) };
    });
    const w = 508, h = 92, x0 = 96, bmax = 150;
    const mx = Math.max(...lin.map(l => l.v), 1);
    const selO = f.origem !== 'Todas' ? f.origem : null;
    let c = '';
    lin.forEach((l, j) => {
      const y = 8 + j * 44, on = !selO || selO === l.o;
      const lab = `${fRc(l.v)} · ${tot ? fP(l.v / tot, 0) : '—'} · ${l.d === null ? '—' : fD(l.d) + ' vs ' + rotCurto(ant)}`;
      c += `<g class="clic" data-acao="cross" data-tipo="origem" data-valor="${l.o}" opacity="${on ? 1 : 0.45}"${dica(tabDica(`${l.o} · ${rotMes(f.mes)}`, [['Valor', fR(l.v)], ...l.dirs.map(d => ['  diretoria ' + d.diretoria, fR(d.valor)]), ['% do mês', tot ? fP(l.v / tot) : '—']]))}>` +
        `<rect x="0" y="${y - 4}" width="${w}" height="40" fill="transparent"/>` +
        txt(0, y + 20, l.o, { fs: 16, bold: selO === l.o }) +
        `<rect class="realce" x="${x0}" y="${y + 4}" width="${Math.max(2, (l.v / mx) * bmax)}" height="24" fill="${COR.azul}"/>` +
        txt(x0 + bmax + 10, y + 21, lab) + '</g>';
    });
    return `<h2>Refinaria × Redução em ${rotMes(f.mes)}</h2>` + svg(w, h, c, 'role="img" aria-label="Valor do mês por planta"');
  }

  function topCC(mes, f) {
    const m = {};
    (POR_MES[mes] || []).forEach(x => { if (!passa(x, f)) return; (m[x.cc] = m[x.cc] || { cc: x.cc, valor: 0, dir: x.diretoria }).valor += x.valor; });
    return Object.values(m).sort((a, b) => b.valor - a.valor);
  }
  function tabelaTopCC(f, ccs, totalMes) {
    const ant = mesAnt(f.mes);
    const antM = ant ? Object.fromEntries(topCC(ant, { ...f, cc: null }).map(x => [x.cc, x.valor])) : {};
    const top = ccs.slice(0, 7);
    const mx = top.length ? top[0].valor : 1;
    const tot = ccs.reduce((a, b) => a + b.valor, 0);
    const rows = top.map(r => {
      const d = ant && antM[r.cc] ? r.valor / antM[r.cc] - 1 : null;
      const sel = f.cc === r.cc, esm = f.cc && !sel;
      return `<tr class="${sel ? 'sel' : ''}${esm ? ' esm' : ''}" data-acao="cross" data-tipo="cc" data-valor="${esc(r.cc)}"${dica(tabDica(r.cc, [['Diretoria', r.dir], ['Valor ' + rotMes(f.mes), fR(r.valor)], ['Valor ' + (ant ? rotMes(ant) : '—'), ant ? fR(antM[r.cc] || 0) : '—'], ['% do mês', fP(r.valor / tot)]]))}>
        <td style="width:46%">${esc(r.cc)}</td>
        <td style="width:24%"><div class="barra-celula"><i style="width:${(r.valor / mx * 100).toFixed(1)}%"></i><span>${fMil(r.valor)}</span></div></td>
        <td class="n" style="width:12%">${fP(r.valor / tot)}</td>
        <td class="n" style="width:18%">${d === null ? (ant ? 'novo' : '—') : fD(d)}</td></tr>`;
    }).join('');
    return `<h2>Maiores C.C em ${rotMes(f.mes)}</h2><div class="sub">${ccs.length} C.C no mês · <a href="#" data-acao="pagina" data-valor="areas" style="color:${COR.azul};font-weight:bold">ver todos em Áreas e C.C →</a></div>
      <table class="pbi" style="margin-top:6px"><thead><tr><th>C.C</th><th>R$ mil</th><th class="n">% do mês</th><th class="n">vs ${ant ? rotCurto(ant) : '—'}</th></tr></thead><tbody>${rows || `<tr><td colspan="4">Nenhum C.C com estes filtros.</td></tr>`}</tbody></table>`;
  }

  // ================================================================ PÁGINA 2 — PERMANÊNCIA
  function paginaPerm() {
    const f = F();
    const i = MESES.indexOf(f.mes);
    const fSemFaixa = { ...f, faixa: null };
    const gSel = S.cross && (S.cross.tipo === 'gperm' || S.cross.tipo === 'faixa') ? (S.cross.grupo || S.cross.valor) : null;
    // séries mensais de permanência
    const fTot = { ...f, grupos: null, faixa: null };
    const K = MESES.map(m => kpi(m, fTot));
    let serC, serA, serMl;
    const fxSerie = f.faixa ? MESES.map(m => faixas(m, f)) : null;
    if (f.faixa && !fxSerie[i].erro) {
      serC = fxSerie.map(x => x[gSel][f.faixa].valor); serA = fxSerie.map(x => x[gSel][f.faixa].linhas); serMl = fxSerie.map(x => x[gSel][f.faixa].ml);
    } else if (gSel) {
      serC = K.map(x => gSel === 'FIXO' ? x.val_fix : x.val_rec); serA = K.map(x => gSel === 'FIXO' ? x.and_fix : x.and_rec); serMl = K.map(x => gSel === 'FIXO' ? x.ml_fix : x.ml_rec);
    } else {
      serC = K.map(x => x.custo_perm); serA = K.map(x => x.and_rec + x.and_fix); serMl = K.map(x => x.ml_perm);
    }
    const serPct = serC.map((v, j) => K[j].valor ? v / K[j].valor : 0);
    const k = K[i];
    const fx = faixas(f.mes, fSemFaixa);
    // Resumo
    let h = `${esc(contexto(f))}Em <b>${rotMes(f.mes)}</b> a permanência custou <b>${fRc(k.custo_perm)}</b> (<b>${k.pct_perm === null ? '—' : fP(k.pct_perm)}</b> do mês): recobrança ${fRc(k.val_rec)} e fixo ${fRc(k.val_fix)}`;
    if (!fx.erro) {
      const velho = fx.RECOBRANÇA.f4.valor + fx.FIXO.f4.valor, tp = FAIXAS.reduce((a, x) => a + fx.RECOBRANÇA[x.id].valor + fx.FIXO[x.id].valor, 0);
      if (tp) h += `; <b>${fP(velho / tp, 0)}</b> vem de andaimes com <b>12 meses ou mais</b>`;
    }
    h += '.';
    let out = resumo(h);
    const W = 379, gap = 12, top = 232, hK = 150;
    const pos = (j) => `left:${24 + j * (W + gap)}px;top:${top}px;width:${W}px;height:${hK}px`;
    const rotG = f.faixa ? `${gSel === 'FIXO' ? 'fixo' : 'recobrança'}, ${FAIXAS.find(x => x.id === f.faixa).nome}` : gSel ? (gSel === 'FIXO' ? 'só fixo' : 'só recobrança') : 'recobrança + fixo';
    out += `<div data-vira="Deneb · kpis-permanencia (1 spec, 4 cartões)" class="abs" style="left:24px;top:${top}px;width:1552px;height:${hK}px;pointer-events:none;position:absolute"></div>`;
    out += cartaoKpi(pos(0), 'Custo de permanência', fRc(serC[i]), [...linhasContexto(serC, i, fRc), !gSel && !f.faixa ? { h: `recobrança ${fRc(k.val_rec)} · fixo ${fRc(k.val_fix)}`, s: true } : { h: `recorte: ${rotG}`, s: true }],
      { svg: sparkline(serC, i), dica: dicaSerie('Custo de permanência por mês', serC, fR, i) });
    out += cartaoKpi(pos(1), '% do valor do mês', fP(serPct[i]),
      [i > 0 ? { h: `${seta(serPct[i] - serPct[i - 1])} ${fPP(serPct[i] - serPct[i - 1])} vs ${rotMes(MESES[i - 1])} <span style="color:${COR.sec}">(${fP(serPct[i - 1])})</span>` } : { h: 'sem mês anterior no ano', s: true },
        (() => { const sc = serC.slice(0, i + 1).reduce((a, b) => a + b, 0), sv = K.slice(0, i + 1).reduce((a, b) => a + b.valor, 0); const m = sv ? sc / sv : 0; return { h: `${seta(serPct[i] - m)} ${fPP(serPct[i] - m)} vs jan–${rotCurto(f.mes)} <span style="color:${COR.sec}">(${fP(m)})</span>`, dica: 'Referência = custo de permanência ÷ valor total, somados de janeiro até o mês.' }; })()],
      { svg: sparkline(serPct, i), dica: dicaSerie('% do mês em permanência', serPct, (v) => fP(v), i) });
    const ap = assetsPerm(f.mes, f);
    const apTxt = ap === null ? AVISO_MEDIDA('Assets distintos em permanência para Todas/Refinaria ou com seleção de grupo, faixa ou C.C: a réplica só traz a contagem por diretoria (somar diretorias pode contar a mesma TAG duas vezes). No modelo: [Assets em Permanência].') : `${fN(ap)} assets`;
    const detA = !gSel && !f.faixa ? `recobrança ${fN(k.and_rec)} · fixo ${fN(k.and_fix)} (linhas)` : `recorte: ${rotG}`;
    out += cartaoKpi(pos(2), 'Andaimes em permanência', `${fN(serA[i])}<small>${ap === null ? apTxt : fN(ap) + ' assets'}</small>`, [...linhasContexto(serA, i, (v) => fN(v)), { h: detA, s: true }],
      { svg: sparkline(serA, i), dica: dicaSerie('Andaimes (linhas) em permanência', serA, (v) => fN(v), i) });
    out += cartaoKpi(pos(3), 'ml em permanência', `${fN(serMl[i])}<small>ml</small>`, [...linhasContexto(serMl, i, (v) => fN(v) + ' ml'), { h: `R$ 1,85/ml recobrança · R$ 4,60/ml fixo`, s: true }],
      { svg: sparkline(serMl, i), dica: dicaSerie('ml em permanência', serMl, (v) => fN(v, 2) + ' ml', i) });

    out += vis('left:24px;top:394px;width:620px;height:236px', 'Deneb · permanencia-faixas', graficoFaixas(f, fx, gSel));
    out += vis('left:24px;top:642px;width:620px;height:234px', 'Deneb · permanencia-evolucao', graficoEvolucaoPerm(f, i, gSel));
    out += vis('left:656px;top:394px;width:920px;height:482px', 'Nativo · tabela (barra de dados)', tabelaTopAssets(f, gSel));
    return out;
  }

  function graficoFaixas(f, fx, gSel) {
    const tit = `<h2>Idade dos andaimes em permanência · ${rotMes(f.mes)}</h2><div class="sub">R$ mil do mês · nº de andaimes · idade = meses do início ao dia 20 · clique filtra</div>`;
    if (fx.erro) return tit + `<div style="margin-top:40px;text-align:center">${AVISO_MEDIDA(fx.erro)}<div class="sub" style="margin-top:8px">${esc(fx.erro)}</div></div>`;
    const lista = FAIXAS.filter(x => x.id !== 'f5' || fx.RECOBRANÇA.f5.linhas + fx.FIXO.f5.linhas > 0);
    const w = 588, rh = 30, x0 = 140, pw = 216, gp = 16;
    const h = 30 + lista.length * rh;
    const mx = Math.max(1, ...lista.flatMap(x => [fx.RECOBRANÇA[x.id].valor, fx.FIXO[x.id].valor]));
    const bmax = pw - 96;
    let c = '';
    [['RECOBRANÇA', GV.REC], ['FIXO', GV.FIX]].forEach(([g, gv], p) => {
      const xp = x0 + p * (pw + gp), on = !gSel || gSel === g;
      c += `<g class="clic" data-acao="cross" data-tipo="gperm" data-valor="${g}"${dica(`<div class="dt">${gv.nome}</div>${g === 'FIXO' ? 'R$ 4,60 por ml a cada mês (andaime anterior ao contrato)' : 'R$ 1,85 por ml a cada mês montado'}<br>Clique para filtrar a página.`)}>` +
        `<rect x="${xp}" y="0" width="${pw}" height="22" fill="transparent"/>` + txt(xp, 16, gv.nome, { bold: true, cor: on ? COR.texto : COR.sec }) + '</g>';
      lista.forEach((fxx, j) => {
        const o = fx[g][fxx.id], y = 28 + j * rh;
        const sel = f.faixa === fxx.id && gSel === g;
        const op = (!gSel || gSel === g) && (!f.faixa || sel) ? 1 : 0.35;
        c += `<g class="clic" data-acao="cross" data-tipo="faixa" data-valor="${fxx.id}" data-grupo="${g}" opacity="${op}"${dica(tabDica(`${gv.nome} · ${fxx.nome} · ${rotMes(f.mes)}`, [['Valor', fR(o.valor)], ['Andaimes (linhas)', fN(o.linhas)], ['ml', fN(o.ml, 2)]]))}>` +
          `<rect x="${xp}" y="${y}" width="${pw}" height="${rh - 2}" fill="transparent"/>` +
          `<rect class="realce" x="${xp}" y="${y + 4}" width="${o.valor ? Math.max(2, o.valor / mx * bmax) : 0}" height="${rh - 10}" fill="${gv.cor}"/>` +
          txt(xp + (o.valor ? Math.max(2, o.valor / mx * bmax) : 0) + 6, y + 19, o.valor ? `${fMil(o.valor)} mil · ${fN(o.linhas)}` : '—', { bold: sel, cor: o.valor ? COR.texto : COR.sec }) + '</g>';
      });
    });
    lista.forEach((fxx, j) => { c += txt(0, 28 + j * rh + 19, fxx.nome, { cor: fxx.id === 'f4' ? COR.texto : COR.texto, bold: fxx.id === 'f4' }); });
    c += txt(0, 16, 'Faixa de idade', { cor: COR.sec });
    return tit + svg(w, h, c, 'role="img" aria-label="Custo de permanência por faixa de idade, recobrança e fixo"');
  }

  function graficoEvolucaoPerm(f, iSel, gSel) {
    const fT = { ...f, grupos: null, faixa: null };
    const K = MESES.map(m => kpi(m, fT));
    const ser = { RECOBRANÇA: K.map(k => k.val_rec), FIXO: K.map(k => k.val_fix) };
    const w = 588, h = 178, x0 = 110, x1 = w - 4, ph = 58, gapP = 16, yT0 = 14;
    const mx = Math.max(1, ...ser.RECOBRANÇA, ...ser.FIXO);
    const band = (x1 - x0) / MESES.length, bw = band * 0.6;
    let c = '';
    [['RECOBRANÇA', GV.REC], ['FIXO', GV.FIX]].forEach(([g, gv], p) => {
      const yb = yT0 + (p + 1) * ph + p * gapP;
      const on = !gSel || gSel === g;
      c += `<line x1="${x0}" x2="${x1}" y1="${yb}" y2="${yb}" stroke="${COR.sec}"/>`;
      c += `<g class="clic" data-acao="cross" data-tipo="gperm" data-valor="${g}">` + txt(0, yb - ph / 2, gv.nome, { bold: true, cor: on ? COR.texto : COR.sec }) + txt(0, yb - ph / 2 + 18, `máx. ${fMil(Math.max(...ser[g]))} mil`, { cor: COR.sec }) + '</g>';
      ser[g].forEach((v, j) => {
        const xb = x0 + j * band + (band - bw) / 2, hh = v / mx * (ph - 4), sel = j === iSel;
        const op = (sel ? 1 : 0.4) * (on ? 1 : 0.35);
        c += `<g class="clic" data-acao="cross" data-tipo="mes" data-valor="${MESES[j]}"${dica(tabDica(`${gv.nome} · ${rotMes(MESES[j])}`, [['Valor', fR(v)], ['Andaimes (linhas)', fN(g === 'FIXO' ? K[j].and_fix : K[j].and_rec)], ['ml', fN(g === 'FIXO' ? K[j].ml_fix : K[j].ml_rec, 2)]]))}>` +
          `<rect x="${x0 + j * band}" y="${yb - ph}" width="${band}" height="${ph}" fill="transparent"/>` +
          `<rect class="realce" x="${xb}" y="${yb - hh}" width="${bw}" height="${Math.max(hh, 0.5)}" fill="${gv.cor}" fill-opacity="${op}"/></g>`;
        if (sel) c += txt(xb + bw / 2, yb - hh - 4, fMil(v), { anc: 'middle', bold: true, halo: true });
      });
    });
    MESES.forEach((m, j) => { c += `<g class="clic" data-acao="cross" data-tipo="mes" data-valor="${m}">` + txt(x0 + j * band + band / 2, h - 4, rotCurto(m), { anc: 'middle', bold: j === iSel, cor: j === iSel ? COR.texto : COR.sec, attr: ' class="mes-rot"' }) + '</g>'; });
    return `<h2>Recobrança × fixo por mês</h2><div class="sub">R$ mil · painéis separados com o mesmo eixo · clique num mês para filtrar</div>` + svg(w, h, c, 'role="img" aria-label="Evolução mensal da recobrança e do fixo"');
  }

  function tabelaTopAssets(f, gSel) {
    let lst = D.top_assets_permanencia.filter(a => (f.origem === 'Todas' || a.origem === f.origem) && (f.diretoria === 'Todas' || a.diretoria === f.diretoria) && (!f.cc || a.cc === f.cc));
    if (gSel === 'FIXO') lst = lst.filter(a => a.valor_fixo_ano > 0);
    if (gSel === 'RECOBRANÇA') lst = lst.filter(a => a.valor_recobranca_ano > 0);
    const val = (a) => gSel === 'FIXO' ? a.valor_fixo_ano : gSel === 'RECOBRANÇA' ? a.valor_recobranca_ano : a.valor_permanencia_ano;
    lst = lst.slice().sort((a, b) => val(b) - val(a)).slice(0, 12);
    const mx = lst.length ? val(lst[0]) : 1;
    const grupo = (a) => a.valor_recobranca_ano > 0 && a.valor_fixo_ano > 0 ? 'Rec. + fixo' : a.valor_fixo_ano > 0 ? 'Fixo' : 'Recobrança';
    const rows = lst.map(a => `<tr data-acao="cross" data-tipo="cc" data-valor="${esc(a.cc)}" class="${f.cc === a.cc ? 'sel' : ''}"${dica(tabDica(a.tag, [['C.C', a.cc], ['Diretoria', a.diretoria], ['Início mais antigo', fData(a.data_inicio_mais_antiga)], ['Idade no último mês cobrado', a.idade_meses_no_ultimo_mes + ' meses'], ['Último mês cobrado', rotMes(a.ultimo_mes_cobrado)], ['Meses recobrados (só recobrança)', fN(a.meses_recobrados)], ['Meses em permanência (rec. + fixo)', fN(a.meses_em_permanencia)], ['Recobrança no ano', fR(a.valor_recobranca_ano)], ['Fixo no ano', fR(a.valor_fixo_ano)], ['Valor total do asset no ano', fR(a.valor_total_ano)]]) + '<div style="margin-top:4px;color:#566978">Clique filtra a página pelo C.C deste asset.</div>')}>
      <td style="width:22%;font-weight:bold">${esc(a.tag)}</td><td style="width:25%">${esc(a.cc)}</td><td style="width:11%">${grupo(a)}</td>
      <td class="n" style="width:11%">${fData(a.data_inicio_mais_antiga)}</td><td class="n" style="width:9%">${fN(a.meses_em_permanencia)}</td><td class="n" style="width:8%">${fN(a.meses_recobrados)}</td>
      <td style="width:14%"><div class="barra-celula"><i style="width:${(val(a) / mx * 100).toFixed(1)}%"></i><span>${fMil(val(a))}</span></div></td></tr>`).join('');
    const nota = f.mes !== ULTIMO ? ` · <b>lista do ano inteiro (jan–${rotCurto(ULTIMO)}), não acompanha o mês</b> ${AVISO_MEDIDA('Top assets "até o mês selecionado": a réplica traz só o acumulado do ano todo. No modelo é [Custo de Permanência (R$)] no contexto jan–mês.')}` : '';
    return `<h2>Assets que mais custaram em permanência no ano</h2><div class="sub">jan–${rotMes(ULTIMO)} · top 12 de ${D.top_assets_permanencia.length} da réplica · TAG = asset (local/equipamento)${nota}</div>
      <table class="pbi" style="margin-top:6px"><thead><tr><th>TAG</th><th>C.C</th><th>Grupo</th><th class="n">Início</th><th class="n"${dica('Meses de fechamento em 2026 com recobrança ou fixo deste asset.')}>Meses perm.</th><th class="n"${dica('Meses de fechamento em 2026 com RECOBRANÇA (não conta FIXO).')}>Meses recob.</th><th>R$ mil no ano</th></tr></thead>
      <tbody>${rows || '<tr><td colspan="7">Nenhum asset da lista com estes filtros.</td></tr>'}</tbody></table>`;
  }

  // ================================================================ PÁGINA 3 — ÁREAS E C.C
  function paginaAreas() {
    const f = F();
    const ate = mesesAte(f.mes);
    const fB = { ...f, cc: null };
    const anual = {};
    ate.forEach(m => (POR_MES[m] || []).forEach(x => { if (!passa(x, fB)) return; (anual[x.cc] = anual[x.cc] || { cc: x.cc, valor: 0, dirs: new Set() }).valor += x.valor; anual[x.cc].dirs.add(x.diretoria); }));
    const todos = Object.values(anual).sort((a, b) => b.valor - a.valor);
    const total = todos.reduce((a, b) => a + b.valor, 0);
    let acc = 0, n80 = null;
    todos.forEach((r, j) => { acc += r.valor; r.acum = total ? acc / total : 0; if (n80 === null && r.acum >= 0.8) n80 = j + 1; });
    const N = 14;
    const top = todos.slice(0, N);
    const resto = todos.slice(N);
    const linhas = top.map(r => ({ ...r, outros: false }));
    if (resto.length) linhas.push({ cc: `Outros (${resto.length} C.C)`, valor: resto.reduce((a, b) => a + b.valor, 0), acum: 1, outros: true, membros: resto.map(r => r.cc), dirs: new Set() });

    let h = `${esc(contexto({ ...f, cc: null }))}De jan a <b>${rotMes(f.mes)}</b> foram <b>${fRc(total)}</b> em <b>${todos.length}</b> C.C; <b>${n80 || '—'}</b> C.C concentram 80% do custo. O maior é <b>${esc(top[0] ? top[0].cc : '—')}</b> (${top[0] ? fRc(top[0].valor) + ', ' + fP(top[0].valor / total) : '—'}).`;
    let out = resumo(h);
    out += vis('left:24px;top:232px;width:620px;height:644px', 'Deneb · pareto-cc', graficoPareto(f, linhas, total, n80));
    out += vis('left:656px;top:232px;width:920px;height:644px', 'Nativo · matriz (formatação condicional por faixas)', mapaCalor(f, linhas));
    return out;
  }

  function graficoPareto(f, linhas, total, n80) {
    const w = 588, rh = 36, y0 = 26, x0 = 262, bmax = 160;
    const mx = Math.max(1, ...linhas.filter(l => !l.outros).map(l => l.valor));
    let c = txt(0, 16, 'C.C', { cor: COR.sec }) + txt(x0, 16, 'R$ no período · % do total', { cor: COR.sec }) + txt(w, 16, '% acum.', { anc: 'end', cor: COR.sec });
    linhas.forEach((l, j) => {
      const y = y0 + j * rh, sel = f.cc === l.cc, op = f.cc && !sel ? 0.4 : 1;
      const bwid = Math.max(2, Math.min(l.valor, mx) / mx * bmax);
      const attrs = l.outros ? dica(`<div class="dt">${esc(l.cc)}</div>${esc(l.membros.join(' · '))}<br>${esc(fR(l.valor))}`) : ` class="clic" data-acao="cross" data-tipo="cc" data-valor="${esc(l.cc)}"` + dica(tabDica(l.cc, [['Diretoria', [...l.dirs].join(', ')], ['Valor jan–' + rotCurto(f.mes), fR(l.valor)], ['% do total', fP(l.valor / total)], ['% acumulado', fP(l.acum)]]));
      c += `<g${attrs} opacity="${op}"><rect x="0" y="${y}" width="${w}" height="${rh - 2}" fill="${sel ? COR.azul10 : 'transparent'}"/>` +
        txt(4, y + 22, corta(l.cc, 27), { bold: sel, cor: l.outros ? COR.sec : COR.texto }) +
        `<rect class="realce" x="${x0}" y="${y + 7}" width="${bwid}" height="${rh - 16}" fill="${l.outros ? '#808284' : COR.azul}"/>` +
        txt(x0 + bwid + 6, y + 22, `${fRc(l.valor).replace('R$ ', '')} · ${fP(l.valor / total, 0)}`) +
        (l.outros ? '' : txt(w, y + 22, fP(l.acum, 0), { anc: 'end', cor: COR.sec })) + '</g>';
      if (n80 && j + 1 === n80 && j < linhas.length - 1) {
        const yl = y + rh - 1;
        c += `<line x1="0" x2="${w}" y1="${yl}" y2="${yl}" stroke="${COR.texto}" stroke-dasharray="6 4" stroke-width="1.5"/>`;
      }
    });
    const hh = y0 + linhas.length * rh + 4;
    return `<h2>Pareto dos C.C · jan–${rotMes(f.mes)}</h2><div class="sub">ordenado por valor · tracejado = 80% do custo (${n80 || '—'} C.C) · clique num C.C para filtrar</div>` + svg(w, hh, c, 'role="img" aria-label="Pareto dos centros de custo"');
  }

  function mapaCalor(f, linhas) {
    const fB = { ...f, cc: null };
    const cel = {};
    MESES.forEach(m => (POR_MES[m] || []).forEach(x => { if (!passa(x, fB)) return; const k = x.cc + '|' + m; cel[k] = (cel[k] || 0) + x.valor; }));
    const val = (l, m) => l.outros ? l.membros.reduce((a, cc) => a + (cel[cc + '|' + m] || 0), 0) : (cel[l.cc + '|' + m] || 0);
    // Faixas = % do maior valor da matriz (regra "Percentual" da formatação condicional nativa); texto escuro/branco por faixa (≥ 4,5:1)
    let vmax = 1; linhas.forEach(l => MESES.forEach(m => { vmax = Math.max(vmax, val(l, m)); }));
    const lim = [0.1, 0.2, 0.4, 0.6].map(p => p * vmax), r = (v) => fMil(v);
    const BINS = [[lim[0], '#E6EEF6', COR.texto, `< ${r(lim[0])}`], [lim[1], '#A9C6E8', COR.texto, `${r(lim[0])}–${r(lim[1])}`], [lim[2], '#7FAEDD', COR.texto, `${r(lim[1])}–${r(lim[2])}`], [lim[3], '#0057A5', '#FFFFFF', `${r(lim[2])}–${r(lim[3])}`], [Infinity, '#092340', '#FFFFFF', `≥ ${r(lim[3])}`]];
    const bin = (v) => BINS.find(b => v < b[0]);
    const w = 888, rh = 36, y0 = 26, x0 = 236, cw = (w - x0) / MESES.length;
    let c = txt(0, 16, 'C.C', { cor: COR.sec });
    MESES.forEach((m, j) => {
      const sel = m === f.mes;
      c += `<g class="clic" data-acao="cross" data-tipo="mes" data-valor="${m}">` + `<rect x="${x0 + j * cw}" y="0" width="${cw}" height="22" fill="transparent"/>` + txt(x0 + j * cw + cw / 2, 16, rotCurto(m), { anc: 'middle', bold: sel, cor: sel ? COR.texto : COR.sec, attr: ' class="mes-rot"' }) + '</g>';
    });
    linhas.forEach((l, i) => {
      const y = y0 + i * rh, selR = f.cc === l.cc, op = f.cc && !selR ? 0.35 : 1;
      c += `<g opacity="${op}"${l.outros ? '' : ` class="clic" data-acao="cross" data-tipo="cc" data-valor="${esc(l.cc)}"`}>`;
      c += txt(4, y + 22, corta(l.cc, 24), { bold: selR, cor: l.outros ? COR.sec : COR.texto });
      MESES.forEach((m, j) => {
        const v = val(l, m), b = bin(v);
        const x = x0 + j * cw;
        c += `<g${dica(tabDica(`${l.cc} · ${rotMes(m)}`, [['Valor', fR(v)]]))}>` + (v > 0 ? `<rect x="${x + 1}" y="${y + 1}" width="${cw - 2}" height="${rh - 2}" fill="${b[1]}"/>` + txt(x + cw / 2, y + 23, v < 1000 ? '<1' : fMil(v), { anc: 'middle', cor: b[2] }) : txt(x + cw / 2, y + 23, '–', { anc: 'middle', cor: COR.sec })) + '</g>';
      });
      c += '</g>';
    });
    const j = MESES.indexOf(f.mes);
    c += `<rect x="${x0 + j * cw}" y="${y0 - 2}" width="${cw}" height="${linhas.length * rh + 2}" fill="none" stroke="${COR.texto}" stroke-width="2" pointer-events="none"/>`;
    const leg = BINS.map(b => `<span style="white-space:nowrap"><span class="sw" style="background:${b[1]};outline:1px solid #E3EBF0"></span>${b[3]}</span>`).join(' &nbsp;');
    return `<h2>C.C × mês</h2><div class="sub">R$ mil · ${rotMes(f.mes)} com contorno · cor = faixa do maior valor: ${leg}</div>` + svg(w, y0 + linhas.length * rh + 4, c, 'role="img" aria-label="Mapa de calor C.C por mês"');
  }

  // ================================================================ PÁGINA 4 — DOCUMENTAÇÃO
  function paginaDoc() {
    const abas = ['Como calculamos', 'Centro de custo e correções', 'Fontes, data de corte e limites'];
    let out = `<div class="abs doc-abas" role="tablist" data-vira="Nativo · navegador de indicadores">${abas.map((a, j) => `<button type="button" role="tab" data-acao="docaba" data-valor="${j}" aria-pressed="${S.docAba === j}">${a}</button>`).join('')}</div>`;
    out += `<div class="abs" style="right:24px;top:186px;font-size:14px;color:${COR.sec}">Regras de 03/12/2026 · itens <span class="selo conf">A CONFIRMAR</span> podem mudar</div>`;
    const P = (pos, html, vira = 'Nativo · caixa de texto') => `<section class="abs vis doc" style="${pos}" data-vira="${vira}">${html}</section>`;
    if (S.docAba === 0) {
      const spot = D.mensal.filter(r => r.grupo === 'SPOT').reduce((a, r) => { a[r.mes] = (a[r.mes] || 0) + r.valor; return a; }, {});
      const spotTot = Object.values(spot).reduce((a, b) => a + b, 0);
      const RG = Object.fromEntries(D.regras_aplicadas.grupos.map(g => [g.grupo, g]));
      const AC = ' <span class="selo conf" style="white-space:nowrap">a confirmar</span>';
      const linhasG = [
        ['SPOT', 'classificação SPOT', 'valor global digitado', 'não', 'não', 'não'],
        ['HH', 'hora-homem (HH, emergência, normal aut.)', 'valor digitado', 'sim', 'não' + AC, 'não'],
        ['AJUSTE', 'ajuste em andaime montado', 'preço do turno', 'sim', 'montado', 'não'],
        ['DESMONTAGEM', 'desmontagem à parte (só Redução)', 'preço do turno', 'sim', 'desmontado', 'não'],
        ['RECOBRANÇA', 'segue montado e é cobrado de novo', 'R$ 1,85/ml a cada mês', 'sim', 'permanência', '<b>sim</b>'],
        ['FIXO', 'andaime fixo, anterior ao contrato', 'R$ 4,60/ml a cada mês', 'sim', 'permanência', '<b>sim</b>' + AC],
        ['HORA NORMAL', 'montagem em horário normal', 'R$ 10,00/ml', 'sim', 'montado', 'não'],
        ['HORA EXTRA', 'montagem em hora extra', 'R$ 14,50/ml', 'sim', 'montado', 'não'],
        ['NOTURNO', 'montagem noturna (e noturno extra)', 'R$ 11,20 ou R$ 16,80/ml', 'sim', 'montado', 'não'],
      ];
      const corG = (g) => GV[ORDEM_GV.find(id => GV[id].membros.includes(g))].cor;
      out += P('left:24px;top:232px;width:520px;height:644px', `
        <h2>Mês de fechamento e ciclo 21–20</h2>
        <p><b>FECHAMENTO</b> é o mês medido e faturado. Todo valor do relatório é do mês de fechamento, não da data em que o andaime foi montado.</p>
        <p>O ciclo vai do <b>dia 21 do mês anterior ao dia 20 do mês</b>. Ex.: fechamento de ${rotMes(ULTIMO)} = medição ${ciclo(ULTIMO)}.</p>
        <p>Mês fechado não é editado. Se mudar no arquivo novo, vale o número novo e a qualidade recebe aviso. Refinaria e Redução <b>somam</b> no mês.</p>
        <h2 style="margin-top:14px">Regra do SPOT</h2>
        <p>SPOT é um serviço com <b>valor global</b> (pacote combinado), não um andaime medido por metro:</p>
        <ul><li><b>entra no valor</b> do mês, como grupo próprio;</li><li><b>não conta</b> como andaime;</li><li><b>não entra</b> no metro linear físico (a metragem do SPOT é valor ÷ preço).</li></ul>
        <p>Em 2026: ${D.regras_aplicadas.grupos.find(g => g.grupo === 'SPOT').linhas} lançamentos, <b>${fR(spotTot)}</b> — ${Object.entries(spot).map(([m, v]) => `${rotMes(m)} ${fR(v)}`).join(' · ')}.</p>

        <h2 style="margin-top:12px">O que conta como andaime</h2>
        <ul><li><b>Andaime</b> = cada linha cobrada, <b>exceto SPOT</b> (um andaime de um asset/TAG no mês).</li>
        <li>Conta o que foi <b>cobrado</b> no mês, não andaimes novos: o mesmo andaime volta todo mês enquanto segue montado.</li>
        <li><b>Assets distintos</b> = TAGs diferentes (sem SPOT e sem TAG vazia).</li>
        <li><b>Custo de permanência</b> = recobrança + fixo; o % é sobre o valor total do mês (com SPOT).</li>
        <li><b>Idade</b> = meses completos do início até o dia 20 do fechamento.</li></ul>`);
      out += P('left:556px;top:232px;width:1020px;height:644px', `
        <h2>Grupos de cobrança e preço do contrato</h2>
        <p style="color:${COR.sec}">Todos os grupos entram no <b>valor</b>. Cada linha cai em <b>um</b> grupo, na ordem de prioridade abaixo. O grupo segue o <b>preço cobrado</b>: ${D.regras_aplicadas.avisos['MONTAGEM com classificação de permanência']} linhas "montagem" cobradas com preço de recobrança/fixo contam como permanência.</p>
        <table class="pbi" style="table-layout:fixed"><thead><tr><th style="width:15%">Grupo</th><th style="width:22%">Quando</th><th style="width:18%">Preço do contrato</th><th style="width:7%">Andaime</th><th style="width:12%">ml físico</th><th style="width:13%">Perm.</th><th class="n" style="width:13%">2026 (linhas · R$)</th></tr></thead><tbody>
        ${linhasG.map(r => `<tr><td style="white-space:nowrap"><span class="sw" style="background:${corG(r[0])}"></span><b>${r[0]}</b></td><td>${r[1]}</td><td style="white-space:nowrap">${r[2]}</td><td>${r[3]}</td><td style="white-space:nowrap">${r[4]}</td><td style="white-space:nowrap">${r[5]}</td><td class="n" style="white-space:nowrap">${fN(RG[r[0]].linhas)} · ${fRc(RG[r[0]].valor)}</td></tr>`).join('')}
        </tbody></table>
        <p style="margin-top:10px"><b>Metro linear (ml)</b> = soma do comprimento das peças do andaime (tubos e acessórios), não a altura. <b>ml montado</b> = hora normal + hora extra + noturno + ajuste. <b>ml em permanência</b> = recobrança + fixo. HH e SPOT ficam fora do ml físico.</p>
        <p>Nos gráficos: <span class="sw" style="background:#0057A5"></span>Montagem (hora normal, extra, noturno) · <span class="sw" style="background:#A98C70"></span>Recobrança · <span class="sw" style="background:#3795BE"></span>Fixo · <span class="sw" style="background:#808284"></span>HH, ajuste e desmontagem · <span class="sw" style="background:#1F3A4D"></span>SPOT. 2023–2025 aparecem só como histórico, sem grupo.</p>
`, 'Nativo · caixa de texto + tabela');
    } else if (S.docAba === 1) {
      const fc = D.regras_aplicadas.fonte_cc;
      const fora = fc.find(x => x.fonte.startsWith('ÁREA (solicitante'));
      const spotTot = D.regras_aplicadas.grupos.find(g => g.grupo === 'SPOT').valor;
      const conf = D.regras_aplicadas.depara_a_confirmar;
      const set = D.kpis_mes.find(k => k.mes === '2026-09' && k.escopo === 'Refinaria');
      const efeito = D.correcoes.reduce((a, c) => a + (c.campo === 'VALOR' ? c.efeito : 0), 0);
      out += P('left:24px;top:232px;width:760px;height:644px', `
        <h2>Centro de custo (C.C) e diretoria</h2>
        <table class="pbi"><thead><tr><th>Planta</th><th>Diretoria</th><th>C.C</th></tr></thead><tbody>
        <tr><td><b>Redução</b></td><td>sempre REDUÇÃO</td><td>a ÁREA escrita na planilha</td></tr>
        <tr><td><b>Refinaria</b></td><td>a do C.C na lista da Planilha2 (REFINARIA, PORTO ou PAE)</td><td>pelo <b>solicitante</b>, na lista da Planilha2</td></tr>
        <tr><td>Refinaria, solicitante fora da lista</td><td>PORTO se a área for do Porto; PAE se for C.C do PAE; senão REFINARIA</td><td>a ÁREA escrita na planilha</td></tr></tbody></table>
        <p style="margin-top:8px">Antes de procurar, o nome do solicitante é padronizado (sem espaço sobrando, maiúsculo, sem acento: "José" = "Jose").</p>
        <p>Em 2026, <b>${fN(fora.linhas)} linhas</b> da Refinaria (<b>${fR(fora.valor)}</b>) têm solicitante fora da lista; ${fR(spotTot)} disso são os SPOT.</p>
        <h3 style="margin-top:12px"><span class="selo conf">A CONFIRMAR</span> Nomes com dois C.C na lista (vale o 1º, mais detalhado)</h3>
        <table class="pbi"><thead><tr><th>Solicitante</th><th>C.C adotado</th><th>Alternativa</th><th class="n">Linhas que mudariam</th><th class="n">R$ que mudaria</th></tr></thead><tbody>
        ${conf.map(c => { const alt = (c.motivo.match(/L\d+ "[^"]+" -> ([^;)]+)\)/) || [])[1] || '—'; return `<tr><td>${esc(c.nome)}${c.nome === 'JOSE SALES' ? ' × JOSÉ SALES' : ''}</td><td>${esc(c.cc_adotada)}</td><td>${esc(alt)}</td><td class="n">${fN(c.linhas_que_mudam_vs_procv_exato)}</td><td class="n">${fR(c.valor_que_muda)}</td></tr>`; }).join('')}
        <tr><td colspan="3"><b>Total</b> — a diretoria não muda</td><td class="n"><b>${fN(conf.reduce((a, c) => a + c.linhas_que_mudam_vs_procv_exato, 0))}</b></td><td class="n"><b>${fR(conf.reduce((a, c) => a + c.valor_que_muda, 0))}</b></td></tr>
        </tbody></table>`, 'Nativo · caixa de texto + tabela (DeParaAjustes)');
      out += P('left:796px;top:232px;width:780px;height:644px', `
        <h2>Tabela de correções</h2>
        <p>A planilha é substituída todo mês; por isso as correções ficam numa <b>tabela dentro do relatório</b>, com motivo, data e quem decidiu (e devem ser feitas também na origem).</p>
        <table class="pbi"><thead><tr><th>Id</th><th>Campo</th><th class="n">Na planilha</th><th class="n">Corrigido</th><th>Situação</th></tr></thead><tbody>
        ${D.correcoes.map(c => `<tr><td><b>${c.id}</b></td><td>${c.campo}</td><td class="n">${c.campo === 'VALOR' ? fR(c.original) : fN(c.original, 2) + ' ml'}</td><td class="n">${c.campo === 'VALOR' ? fR(c.corrigido) : fN(c.corrigido, 2) + ' ml'}</td><td><span class="selo ok">✓ ${esc(c.status.split(' (')[0])}</span></td></tr>`).join('')}
        </tbody></table>
        <p style="margin-top:8px"><b>Linha corrigida:</b> Refinaria, linha ${D.correcoes[0].linha_arquivo_ref} do arquivo, fechamento ${rotMes(D.correcoes[0].fechamento)}, TAG ${esc(D.correcoes[0].tag)}, ${esc(D.correcoes[0].wo)}, ${D.correcoes[0].tipo_servico.toLowerCase()} de ${fData(D.correcoes[0].data_inicio)}.</p>
        <p><b>Motivo:</b> ${esc(D.correcoes[0].motivo)}; ${esc(D.correcoes[1].motivo)}. Decidido em ${fData(D.correcoes[0].decidido_em)} pelo usuário.</p>
        <p><b>Efeito em set/26 (Refinaria):</b> ${fR(set.valor - efeito)} na planilha → <b>${fR(set.valor)}</b> no relatório (<b>${fR(efeito)}</b>).</p>
        <p>A correção só vale se a linha ainda estiver igual na planilha. Se a origem for corrigida, ela para sozinha e aparece como "Não aplicada — conferir" (não corrige duas vezes).</p>`, 'Nativo · caixa de texto + tabela (Correcoes, [Status da Correção])');
    } else {
      const mp = D.regras_aplicadas.metragem_x_pecas;
      const l5830 = mp.find(x => x.linha === 5830);
      out += P('left:24px;top:232px;width:760px;height:644px', `
        <h2>De onde vêm os dados</h2>
        <table class="pbi"><thead><tr><th>Fonte</th><th>Uso</th><th class="n">Linhas</th><th>Arquivo gravado em</th></tr></thead><tbody>
        ${D.meta.fontes.map(s => `<tr><td><b>${esc(s.tabela)}</b><br><span style="color:${COR.sec}">${esc(s.arquivo)}</span></td><td>${s.apelido === 'BD' ? 'de/para solicitante → C.C (Planilha2); 2023–2025 só para tendência' : 'medição mensal — lida direto, todo mês'}</td><td class="n">${s.linhas ? fN(s.linhas) : '—'}</td><td>${fData(s.gravado_em.slice(0, 10))} ${s.gravado_em.slice(11)}</td></tr>`).join('')}
        </tbody></table>
        <p style="margin-top:8px">As duas planilhas financeiras são <b>substituídas todo mês</b> por uma versão acumulada no ano; o relatório lê o arquivo atual (sem empilhar meses). <b>Vale a planilha crua</b>; a Base geral é só comparação.</p>
        <h2 style="margin-top:12px">Data de corte</h2>
        <p>Último mês de fechamento: <b>${rotMes(ULTIMO)}</b> (medição ${ciclo(ULTIMO)}). Réplica das regras gerada em ${fData(D.meta.gerado_em.slice(0, 10))} ${D.meta.gerado_em.slice(11)}.</p>
        <h2 style="margin-top:12px">Avisos de dados</h2>
        <ul><li>${fN(D.regras_aplicadas.avisos['MONTAGEM com classificação de permanência'])} linhas "montagem" com preço de permanência (contam como permanência).</li>
        <li>${fN(D.regras_aplicadas.avisos['permanência sem DATA INICIO'])} linhas de permanência sem data de início (faixa "sem data").</li>
        <li>${mp.length} lançamentos com metragem diferente da soma das peças (conferência; não corrigidos).</li></ul>`, 'Nativo · caixa de texto + tabela');
      out += P('left:796px;top:232px;width:780px;height:644px', `
        <h2>Limites conhecidos</h2>
        <ul>
        <li><b>Não sabemos quantos andaimes estão montados hoje:</b> as planilhas não têm status nem data de desmontagem. O relatório mostra o que foi <b>cobrado</b> em cada mês.</li>
        <li>Andaime montado há menos de um ciclo e ainda não recobrado só aparece no mês em que foi montado.</li>
        <li>Não há <b>meta</b> de faturamento nas fontes; nenhuma meta é mostrada (por isso os KPIs não têm cor de status).</li>
        <li><b>HH e SPOT</b> têm valor digitado; a metragem deles não é física.</li>
        <li>Recobrança de ${rotMes(l5830.fechamento)} (TAG ${esc(l5830.tag)}, ${fR(l5830.valor)}) tem ${fN(l5830.metragem, 2)} ml lançados contra ${fN(l5830.soma_pecas, 0)} ml nas peças; não corrigida — em conferência com a contratada.</li>
        <li>${mp.filter(x => x.origem === 'Redução' && x.grupo === 'FIXO').length} fixos da Redução usam metragem fixa recorrente (373,57 ml) diferente das peças.</li>
        <li>2023–2025 vêm da Base geral antiga, congelada: servem para tendência; não comparar grupo de cobrança nesses anos.</li>
        <li>Na virada para 2027 o arquivo do ano muda; a versão final de 2026 será guardada como ano fechado.</li>
        <li>Os números de 2026 diferem do BI antigo: ele não tinha a Redução de abr, mai e jul–nov, deixava o SPOT de fora e tinha linhas editadas à mão.</li>
        </ul>`);
    }
    return out;
  }

  // ---------------------------------------------------------------- rodapé e notas
  const RODAPE = {
    mensal: [
      ['Mês · Planta · Diretoria · Limpar filtros', 'Nativo', 'segmentadores (lista suspensa seleção única; botões; lista suspensa) + botão com indicador "limpar"', 'Dim_Calendario[Ano-Mês]; Fato_Cobranca[Origem]; Dim_CentroCusto[Diretoria]'],
      ['Menu de páginas', 'Nativo', 'navegador de páginas', '—'],
      ['Linha-resumo', 'Nativo', 'cartão com medida de texto', '[Texto Resumo Mês] <b>medida a gerar</b> (usa [Valor (R$)], [Variação M-1 (%)], [Média Mensal do Ano (R$)], [% Custo de Permanência], maior C.C)'],
      ['4 KPIs com Δ, média e sparkline', 'Deneb', '1 spec kpis-mensal (4 cartões)', '[Valor (R$)], [Valor M-1 (R$)], [Média Mensal do Ano (R$)], [Custo de Permanência (R$)], [% Custo de Permanência], [ml Montado no Mês], [Andaimes], [Assets Distintos] × Ano-Mês; médias de ml/andaimes/permanência <b>a gerar</b> (ou calcular na spec)'],
      ['Valor por mês e grupo de cobrança', 'Deneb', 'composicao-mensal (colunas empilhadas, mês em destaque, linha de média, rótulo direto; clique = filtro cruzado por mês ou grupo)', '[Valor (R$)] × Ano-Mês × Dim_GrupoCobranca[Grupo Visual] (coluna nova: Montagem/Recobrança/Fixo/HH-ajuste-desm./SPOT) + [Mês Selecionado?] <b>a gerar</b>'],
      ['Refinaria × Redução no mês', 'Deneb', 'plantas-mes (2 barras + rótulo R$ · % · Δ)', '[Valor (R$)], [Variação M-1 (%)] × Origem; % do mês <b>a gerar</b>'],
      ['Maiores C.C do mês', 'Nativo', 'tabela com barra de dados, top 7 (filtro Top N), ordenada por R$', 'Dim_CentroCusto[C.C], [Valor (R$)], [% do Mês] <b>a gerar</b>, [Variação M-1 (%)]'],
    ],
    perm: [
      ['Mês · Planta · Diretoria · Limpar · menu', 'Nativo', 'segmentadores sincronizados com a Visão Mensal', 'idem'],
      ['Linha-resumo', 'Nativo', 'cartão com medida de texto', '[Texto Resumo Permanência] <b>medida a gerar</b>'],
      ['4 KPIs de permanência', 'Deneb', '1 spec kpis-permanencia', '[Custo de Permanência (R$)], [% Custo de Permanência], [Andaimes] (grupo permanência), [Assets em Permanência], [ml em Permanência] × Ano-Mês'],
      ['Idade (faixas) recobrança × fixo', 'Deneb', 'permanencia-faixas (pequenos múltiplos, mesmo eixo)', '[Custo de Permanência (R$)], [Andaimes] × Dim_FaixaIdade[Faixa Visual] (coluna nova agrupando as 6 faixas em 4) × Grupo'],
      ['Recobrança × fixo por mês', 'Deneb', 'permanencia-evolucao (2 painéis, mesmo eixo)', '[Valor (R$)] × Ano-Mês × Grupo (RECOBRANÇA, FIXO)'],
      ['Assets que mais custaram no ano', 'Nativo', 'tabela com barra de dados, top 13', 'Dim_Asset[TAG], C.C, [Data de Início em Permanência], [Meses Recobrados], meses em permanência <b>a gerar</b>, [Custo de Permanência (R$)] no ano'],
    ],
    areas: [
      ['Mês · Planta · Diretoria · Limpar · menu', 'Nativo', 'segmentadores sincronizados', 'idem'],
      ['Linha-resumo', 'Nativo', 'cartão com medida de texto', '[Texto Resumo Áreas] <b>medida a gerar</b> (nº de C.C até 80%)'],
      ['Pareto dos C.C (jan–mês)', 'Deneb', 'pareto-cc (top 14 + Outros, % acumulado como texto, linha dos 80%)', '[Valor (R$)] acumulado no ano até o mês × C.C; [% Acumulado Pareto] <b>a gerar</b> (ou window na spec)'],
      ['C.C × mês', 'Nativo', 'matriz com formatação condicional por regras (5 faixas fixas de R$ mil) e cor de fonte por regra', '[Valor (R$)] × C.C × Ano-Mês; mês selecionado com borda: não é nativo — alternativa: ícone/negrito pela medida [Mês Selecionado?] <b>a gerar</b>'],
    ],
    doc: [
      ['Abas da documentação', 'Nativo', 'navegador de indicadores (3 indicadores)', '—'],
      ['Textos', 'Nativo', 'caixas de texto (conteúdo de modelagem/documentacao-regras.md)', '—'],
      ['Tabela de grupos', 'Nativo', 'tabela', 'Dim_GrupoCobranca (Grupo, Ordem, Preço, Conta Andaime, Conta ml Físico, Permanência) + [Valor (R$)], linhas'],
      ['Correções', 'Nativo', 'tabela', 'Correcoes + [Status da Correção], [Efeito das Correções (R$)]'],
      ['Nomes A CONFIRMAR', 'Nativo', 'tabela', 'DeParaAjustes'],
      ['Avisos e data de corte', 'Nativo', 'cartão de texto', '[Aviso]; data de corte = máx. Ano-Mês com dado <b>a gerar</b> ([Texto Data de Corte])'],
    ],
  };
  const CORTADO = {
    mensal: 'Cortado por redundância (vs BI atual): barra "Total pago por Diretoria" (repetia o cartão e o segmentador); linha de ml no histórico (eixo duplo); 20 rótulos com centavos; tabela de linhas (vai para o detalhe); segmentadores TAG/Área/Tipo; "Contratada" em cinza ilegível; legenda separada (rótulo direto). O total do mês aparece só no KPI e no topo da coluna selecionada.',
    perm: 'Cortado: idade média/mediana (faixas já mostram a distribuição; DATA INÍCIO de 2017 distorce a média); acumulado do ano como 5º KPI (está na tabela); R$ por C.C de permanência (Áreas e C.C filtrada por grupo responde).',
    areas: 'Cortado: barras divergentes Δ M-1 por C.C (Δ já está na tabela da Visão Mensal; o mapa mostra a mudança de padrão); eixo de % acumulado (vira texto, sem eixo duplo); rolagem da lista (top 14 + Outros).',
    doc: 'Cortado: termos técnicos de modelo (Power Query, DAX) — ficam em modelagem/proposta-modelo.md.',
  };
  function rodape() {
    const lin = RODAPE[S.pagina];
    document.getElementById('rodapeTitulo').textContent = `O que vira Deneb e o que vira nativo — ${PAGINAS.find(p => p.id === S.pagina).nome}`;
    document.getElementById('rodapeConteudo').innerHTML = `<table><thead><tr><th>Elemento</th><th>Vira</th><th>Tipo / spec</th><th>Medidas e campos (modelagem/proposta-modelo.md 7)</th></tr></thead><tbody>${lin.map(l => `<tr><td>${l[0]}</td><td class="${l[1] === 'Deneb' ? 'vira-deneb' : 'vira-nativo'}">${l[1]}</td><td>${l[2]}</td><td>${l[3]}</td></tr>`).join('')}</tbody></table><div class="cortado">${CORTADO[S.pagina]}</div>`;
  }
  function notas() {
    const el = document.getElementById('notas');
    el.innerHTML = `<h2>Notas do protótipo</h2>
      <p>Dados: <code>dados.json</code> da réplica (<code>${esc(D.meta.script)}</code>, ${esc(D.meta.gerado_em)}). Mais detalhes em <code>NOTAS.md</code>.</p>
      <h3>Decisões pendentes (o protótipo assume)</h3>
      <div class="pend"><b>P1 · FIXO na permanência.</b> Assumido <b>sim</b>, sempre separado da recobrança (cor, painel e linha próprios). Se a resposta for não, KPIs de permanência caem para só recobrança (nov/26: ${fRc(kpi('2026-11', { origem: 'Todas', diretoria: 'Todas', grupos: null, cc: null }).val_rec)} em vez de ${fRc(kpi('2026-11', { origem: 'Todas', diretoria: 'Todas', grupos: null, cc: null }).custo_perm)}).</div>
      <div class="pend"><b>P2 · C.C de 3 nomes ambíguos</b> (Geraldo Amorim, Denis Lobo, José × José Sales). Assumido o 1º da lista (C.C mais detalhado). Afeta ${fN(D.regras_aplicadas.depara_a_confirmar.reduce((a, c) => a + c.linhas_que_mudam_vs_procv_exato, 0))} linhas / ${fR(D.regras_aplicadas.depara_a_confirmar.reduce((a, c) => a + c.valor_que_muda, 0))} no Pareto e no mapa.</div>
      <div class="pend"><b>P3 · HH fora do ml físico.</b> Assumido <b>sim</b> (metragem de HH é fictícia; ${fN(D.regras_aplicadas.ml_hh_excluido, 2)} ml no ano). HH entra no valor e na contagem de andaimes.</div>
      <h3>Outras premissas desta versão</h3>
      <ul>
        <li>Grupos no empilhamento: Montagem = hora normal + hora extra + noturno; "HH, ajuste e desmontagem" juntos (cinza). Ajuste entra no <b>ml montado</b> (definição da réplica).</li>
        <li>Média = meses do ano de jan até o mês selecionado (não há 12 meses de histórico em 2026).</li>
        <li>Faixas de idade pedidas (até 3 / 3–6 / 6–12 / &gt;12) montadas a partir das 6 da réplica: &lt;3 = 0–2 meses completos; 3–5; 6–11; 12 ou mais.</li>
        <li>KPIs sem cor de status: não existe meta. Setas ▲▼ são só direção.</li>
        <li>Clique num visual = filtro cruzado (um por vez, como no Power BI); some ao trocar de página. Segmentadores são sincronizados entre páginas.</li>
        <li>Diretoria Porto e PAE ficam dentro da planta Refinaria.</li>
      </ul>
      <h3>Achado nos dados (para o especialista-dados)</h3>
      <ul><li>ÁREA crua da Redução tem grafias diferentes para o mesmo C.C: "ELETRODOS CHUMBAMENTO<b>S</b> DE ANODOS" × "ELETRODOS CHUMBAMENTO DE ANODOS"; "ELETRODOS MPR/ MANUTENÇÃO" × "ELETRODOS MPR/MANUTENÇÃO". Aparecem como C.C separados no Pareto.</li>
      <li>"OFICINA CENTRAL" existe na Redução e no PAE (mesmo nome, diretorias diferentes).</li></ul>
      <h3>Medida a gerar (o protótipo avisa no visual)</h3>
      <ul><li>Assets distintos com filtro de C.C/grupo, e assets em permanência para Todas/Refinaria (réplica só por diretoria).</li>
      <li>Faixas de idade por diretoria Refinaria/Porto/PAE ou por C.C.</li>
      <li>Top assets até o mês selecionado (réplica = ano todo).</li>
      <li>Textos dinâmicos (resumos), [Mês Selecionado?], % do mês, % acumulado do Pareto, meses em permanência por asset.</li></ul>`;
  }

  // ---------------------------------------------------------------- render e eventos
  function escalar() {
    const e = Math.min(area.clientWidth / 1600, area.clientHeight / 900);
    palco.style.setProperty('--escala', e);
    palco.style.setProperty('--dx', Math.max(0, (area.clientWidth - 1600 * e) / 2) + 'px');
  }
  function render() {
    DICAS = [];
    let corpo = topo() + filtros();
    corpo += S.pagina === 'mensal' ? paginaMensal() : S.pagina === 'perm' ? paginaPerm() : S.pagina === 'areas' ? paginaAreas() : paginaDoc();
    palco.innerHTML = corpo;
    rodape();
    escalar();
  }
  function alternarCross(tipo, valor, grupo) {
    const c = S.cross;
    if (c && c.tipo === tipo && c.valor === valor && (c.grupo || null) === (grupo || null)) S.cross = null;
    else S.cross = { tipo, valor, grupo: grupo || null };
    // Mês clicado igual ao do segmentador não é filtro novo
    if (S.cross && tipo === 'mes' && valor === S.mes) S.cross = null;
  }
  palco.addEventListener('click', (e) => {
    const el = e.target.closest('[data-acao]'); if (!el) return;
    const a = el.dataset.acao, v = el.dataset.valor;
    if (a === 'pagina') { e.preventDefault(); S.pagina = v; S.cross = null; }
    else if (a === 'planta') { S.planta = v; if (!DIRETORIAS[v].includes(S.diretoria)) S.diretoria = 'Todas'; S.cross = null; }
    else if (a === 'limpar') { S.mes = ULTIMO; S.planta = 'Todas'; S.diretoria = 'Todas'; S.cross = null; }
    else if (a === 'limpar-cross') { S.cross = null; }
    else if (a === 'docaba') { S.docAba = +v; }
    else if (a === 'cross') { alternarCross(el.dataset.tipo, v, el.dataset.grupo); }
    else return;
    esconderDica(); render();
  });
  palco.addEventListener('change', (e) => {
    const el = e.target.closest('[data-acao]'); if (!el) return;
    if (el.dataset.acao === 'mes') { S.mes = el.value; if (S.cross && S.cross.tipo === 'mes') S.cross = null; }
    if (el.dataset.acao === 'diretoria') { S.diretoria = el.value; S.cross = null; }
    render();
  });
  const dicaEl = document.getElementById('dica');
  function esconderDica() { dicaEl.style.display = 'none'; }
  document.addEventListener('mousemove', (e) => {
    const el = e.target.closest && e.target.closest('[data-dica]');
    if (!el) return esconderDica();
    dicaEl.innerHTML = DICAS[+el.dataset.dica] || '';
    dicaEl.style.display = 'block';
    const r = dicaEl.getBoundingClientRect();
    let x = e.clientX + 14, y = e.clientY + 14;
    if (x + r.width > window.innerWidth - 8) x = e.clientX - r.width - 14;
    if (y + r.height > window.innerHeight - 8) y = e.clientY - r.height - 14;
    dicaEl.style.left = x + 'px'; dicaEl.style.top = y + 'px';
  });
  document.getElementById('chkEtiquetas').addEventListener('change', (e) => document.body.classList.toggle('etiquetas', e.target.checked));
  const btnN = document.getElementById('btnNotas');
  btnN.addEventListener('click', () => { const ab = document.getElementById('notas').classList.toggle('aberto'); btnN.setAttribute('aria-expanded', String(ab)); });
  document.getElementById('geradoEm').textContent = 'gerada em ' + D.meta.gerado_em;
  window.addEventListener('resize', escalar);
  document.querySelector('.rodape details').addEventListener('toggle', escalar);

  // Parâmetros de URL para capturas de teste: ?pagina=perm&mes=2026-08&planta=Refinaria&diretoria=PORTO&etiquetas=1&notas=1&aba=1
  const q = new URLSearchParams(location.search);
  if (q.get('pagina')) S.pagina = q.get('pagina');
  if (q.get('mes') && MESES.includes(q.get('mes'))) S.mes = q.get('mes');
  if (q.get('planta')) S.planta = q.get('planta');
  if (q.get('diretoria')) S.diretoria = q.get('diretoria');
  if (q.get('aba')) S.docAba = +q.get('aba');
  if (q.get('cross')) { const [t, v, g] = q.get('cross').split(':'); S.cross = { tipo: t, valor: v, grupo: g || null }; }
  if (q.get('etiquetas')) { document.body.classList.add('etiquetas'); document.getElementById('chkEtiquetas').checked = true; }
  if (q.get('rodape') === '0') document.querySelector('.rodape details').open = false;
  notas();
  if (q.get('notas')) document.getElementById('notas').classList.add('aberto');
  render();
})();
