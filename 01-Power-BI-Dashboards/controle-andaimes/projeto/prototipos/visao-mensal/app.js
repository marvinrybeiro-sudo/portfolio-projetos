// Protótipo Controle de Andaimes — 4 páginas (Visão Mensal, Permanência, Áreas, Documentação).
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
  // Diretoria é o primeiro corte (v2.3, 05/12/2026): REFINARIA, PORTO, REDUÇÃO, PAE (PAE sem lançamentos em 2026).
  const DIRS = ['REFINARIA', 'PORTO', 'REDUÇÃO', 'PAE'];
  const DIRN = { REFINARIA: 'Refinaria', PORTO: 'Porto', 'REDUÇÃO': 'Redução', PAE: 'PAE' };
  // Área = chave composta 'DIRETORIA|ÁREA' (há áreas homônimas em diretorias diferentes: OFICINA CENTRAL).
  const ak = (r) => r.diretoria + '|' + r.area;
  const kDir = (k) => k.slice(0, k.indexOf('|'));
  const kAre = (k) => k.slice(k.indexOf('|') + 1);
  const HOMON = (() => { const c = {}; D.dim_area.forEach(a => { (c[a.area] = c[a.area] || new Set()).add(a.diretoria); }); return new Set(Object.keys(c).filter(n => c[n].size > 1)); })();
  // Nome da área; se homônima, a diretoria vem como etiqueta (entre parênteses no SVG, selo no HTML).
  const rotArea = (k, max) => { const n = kAre(k); return HOMON.has(n) ? corta(n, max - kDir(k).length - 3) + ' (' + kDir(k) + ')' : corta(n, max); };
  const areaHtml = (k) => esc(kAre(k)) + (HOMON.has(kAre(k)) ? ` <span class="etq">${esc(kDir(k))}</span>` : '');
  const PAGINAS = [
    { id: 'mensal', nome: 'Visão Mensal' },
    { id: 'perm', nome: 'Permanência' },
    { id: 'areas', nome: 'Áreas' },
    { id: 'doc', nome: 'Documentação' },
  ];

  // ---------------------------------------------------------------- estado
  // Segmentadores (sincronizados entre páginas) + seleção de visual (filtro cruzado: uma por vez, como no Power BI).
  const S = { tagA: null, pagina: 'mensal', mes: ULTIMO, diretoria: 'Todas', area: null, cross: null, docAba: 0 };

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
      diretoria: c.tipo === 'diretoria' ? c.valor : S.diretoria,
      grupos: c.tipo === 'grupo' ? GV[c.valor].membros : (c.tipo === 'gperm' || c.tipo === 'faixa') ? [c.grupo || c.valor] : null,
      area: c.tipo === 'area' ? c.valor : S.area,
      faixa: c.tipo === 'faixa' ? c.valor : null,
    };
  }
  const POR_MES = {};
  D.mensal.forEach(r => (POR_MES[r.mes] = POR_MES[r.mes] || []).push(r));
  const passa = (r, f) => (f.diretoria === 'Todas' || r.diretoria === f.diretoria)
    && (!f.grupos || f.grupos.includes(r.grupo)) && (!f.area || ak(r) === f.area);

  // KPIs de um mês. Usa o registro exato da réplica (kpis_mes: Total e por diretoria) quando o recorte existe nele;
  // senão soma a tabela "mensal" (mês × diretoria × área × grupo). Assets distintos nunca são somados entre recortes.
  function kpi(mes, f) {
    const r = { valor: 0, andaimes: 0, ml_montado: 0, ml_perm: 0, custo_perm: 0, val_rec: 0, val_fix: 0, and_rec: 0, and_fix: 0, ml_rec: 0, ml_fix: 0, assets: null, assets_perm: null, porGrupo: {} };
    (POR_MES[mes] || []).forEach(x => {
      if (!passa(x, f)) return;
      r.valor += x.valor; r.andaimes += x.andaimes; r.ml_montado += x.ml_montado; r.ml_perm += x.ml_permanencia;
      r.porGrupo[x.grupo] = (r.porGrupo[x.grupo] || 0) + x.valor;
      if (x.grupo === 'RECOBRANÇA') { r.val_rec += x.valor; r.and_rec += x.andaimes; r.ml_rec += x.ml_permanencia; }
      if (x.grupo === 'FIXO') { r.val_fix += x.valor; r.and_fix += x.andaimes; r.ml_fix += x.ml_permanencia; }
    });
    r.custo_perm = r.val_rec + r.val_fix;
    if (!f.grupos && !f.area) {
      const ex = D.kpis_mes.find(k => k.mes === mes && k.diretoria === (f.diretoria === 'Todas' ? 'Total' : f.diretoria));
      r.assets = ex ? ex.assets : 0; r.assets_perm = ex ? ex.assets_permanencia : 0;
      if (ex) {
        r.valor = ex.valor; r.andaimes = ex.andaimes; r.ml_montado = ex.ml_montado; r.ml_perm = ex.ml_permanencia;
        r.custo_perm = ex.custo_permanencia; r.val_rec = ex.valor_recobranca; r.val_fix = ex.valor_fixo;
      }
    } else {
      const d = distintos(mes, f);
      r.assets = d ? d.assets : null; r.assets_perm = d ? d.assets_permanencia : null;
    }
    r.pct_perm = r.valor ? r.custo_perm / r.valor : null;
    return r;
  }
  // Assets distintos (TAG) do recorte: existe por mês × diretoria × área e por mês × (diretoria ×) grupo isolado.
  // Área + grupo juntos, ou um conjunto de grupos (Montagem = 3 grupos), não existe: devolve null (o visual avisa).
  function distintos(mes, f) {
    const z = { assets: 0, assets_permanencia: 0 };
    if (f.area) {
      if (f.grupos) return null;
      return D.distintos.mes_diretoria_area.find(k => k.mes === mes && ak(k) === f.area) || z;
    }
    if (f.grupos) {
      if (f.grupos.length !== 1) return null;
      const g = f.grupos[0];
      const src = f.diretoria === 'Todas' ? D.distintos.mes_grupo : D.distintos.mes_diretoria_grupo;
      return src.find(k => k.mes === mes && k.grupo === g && (f.diretoria === 'Todas' || k.diretoria === f.diretoria)) || z;
    }
    return null;
  }
  // Assets em permanência: kpis_mes (sem recorte), distintos (área ou grupo isolado) ou, para uma faixa de idade, a contagem da própria faixa.
  function assetsPerm(mes, f) {
    if (f.faixa) {
      const fx = FAIXAS.find(x => x.id === f.faixa);
      if (fx.membros.length !== 1 || (f.diretoria === 'Todas' && !f.area)) return null;
      const src = f.area ? D.faixas_idade_area.filter(r => ak(r) === f.area) : D.faixas_idade_diretoria.filter(r => r.diretoria === f.diretoria);
      return src.filter(r => r.mes === mes && r.grupo === f.grupos[0] && r.faixa === fx.membros[0]).reduce((a, r) => a + r.assets, 0);
    }
    const k = kpi(mes, f);
    return k.assets_perm;
  }
  // Faixas de idade: réplica traz mês × diretoria × grupo × faixa e mês × diretoria × área × grupo × faixa.
  function faixas(mes, f) {
    const out = { RECOBRANÇA: {}, FIXO: {} };
    FAIXAS.forEach(fx => { out.RECOBRANÇA[fx.id] = { valor: 0, linhas: 0, ml: 0 }; out.FIXO[fx.id] = { valor: 0, linhas: 0, ml: 0 }; });
    const src = f.area ? D.faixas_idade_area : D.faixas_idade_diretoria;
    src.forEach(r => {
      if (r.mes !== mes) return;
      if (f.area ? ak(r) !== f.area : (f.diretoria !== 'Todas' && r.diretoria !== f.diretoria)) return;
      const fx = FAIXAS.find(x => x.membros.includes(r.faixa));
      const o = out[r.grupo] && out[r.grupo][fx.id];
      if (!o) return;
      o.valor += r.valor; o.linhas += r.andaimes; o.ml += r.ml;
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
    const t = { mes: `Mês: ${rotMes(c.valor)}`, diretoria: `Diretoria: ${DIRN[c.valor]}`, grupo: `Grupo: ${c.valor && GV[c.valor] ? GV[c.valor].nome : ''}`, gperm: `Grupo: ${c.valor === 'FIXO' ? 'Fixo' : 'Recobrança'}`, area: `Área: ${rotArea(c.valor, 40)}`, faixa: `${c.grupo === 'FIXO' ? 'Fixo' : 'Recobrança'} · ${(FAIXAS.find(x => x.id === c.valor) || {}).nome}` }[c.tipo];
    return `<span class="chip"${dica('Seleção feita num visual (filtro cruzado). Clique de novo no item ou no ✕ para tirar.')}>Filtrado por ${esc(t)} <button type="button" data-acao="limpar-cross" aria-label="Tirar seleção">✕</button></span>`;
  }
  function filtros() {
    const corte = `Dados até <b>${rotMes(ULTIMO)}</b> (medição ${ciclo(ULTIMO)})<br>arquivos de ${fData(D.meta.fontes[0].gravado_em.slice(0, 10))}`;
    if (S.pagina === 'doc') return `<div class="abs filtros"><span class="meta-corte" style="margin-left:0;text-align:left">${corte.replace('<br>', ' · ')}</span></div>`;
    const dirAreas = (d) => [...D.dim_area].filter(a => a.diretoria === d).sort((x, y) => x.area.localeCompare(y.area, 'pt'));
    const grupos = (S.diretoria === 'Todas' ? DIRS : [S.diretoria]).map(d => `<optgroup label="${d}">${dirAreas(d).map(a => { const k = a.diretoria + '|' + a.area; return `<option value="${esc(k)}"${k === S.area ? ' selected' : ''}>${esc(a.area)}</option>`; }).join('')}</optgroup>`).join('');
    return `<div class="abs filtros">
      <label class="seg">Mês <select data-acao="mes" aria-label="Mês de fechamento">${MESES.slice().reverse().map(m => `<option value="${m}"${m === S.mes ? ' selected' : ''}>${rotMes(m)}</option>`).join('')}</select></label>
      <div class="seg" role="group" aria-label="Diretoria">Diretoria <span class="botoes">${['Todas', ...DIRS].map(d => `<button type="button" data-acao="dir" data-valor="${d}" aria-pressed="${S.diretoria === d}"${d === 'PAE' ? ' title="PAE: sem lançamentos em 2026"' : ''}>${d === 'Todas' ? d : DIRN[d]}</button>`).join('')}</span></div>
      <label class="seg">Área <select data-acao="area-sel" aria-label="Área" class="sel-area"><option value="">Todas</option>${grupos}</select></label>
      <label class="seg">TAG <input type="search" id="buscaA" list="tagsA" data-acao="tag-in" aria-label="Buscar por TAG" placeholder="buscar TAG" autocomplete="off" class="busca-a"></label><datalist id="tagsA">${D.tags.slice().sort((a, b) => b.valor_ano - a.valor_ano).map(t => `<option value="${esc(t.tag)}"></option>`).join('')}</datalist>
      <button type="button" class="btn-limpar" data-acao="limpar">Limpar filtros</button>
      ${rotCross()}
      <span class="meta-corte">${corte}</span>
    </div>`;
  }
  const resumo = (html) => `<div class="abs resumo" data-vira="Nativo · cartão (medida de texto)"><span>${html}</span></div>`;
  const vis = (pos, vira, corpo) => `<section class="abs vis" style="${pos}" data-vira="${vira}">${corpo}</section>`;
  const contexto = (f) => {
    const p = [];
    if (f.diretoria !== 'Todas') p.push('diretoria ' + DIRN[f.diretoria]);
    if (f.area) p.push('área ' + rotArea(f.area, 40));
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
    const ares = topAreas(f.mes, { ...f, area: null });
    const maior = ares[0];

    // Linha-resumo
    let h = `${esc(contexto(f))}Em <b>${rotMes(f.mes)}</b> o custo foi <b>${fRc(k.valor)}</b>`;
    if (i > 0) h += `, <b>${fD(K[i - 1].valor ? k.valor / K[i - 1].valor - 1 : null)}</b> vs ${rotMes(MESES[i - 1])}`;
    h += ` e <b>${fD(medV ? k.valor / medV - 1 : null)}</b> vs a média jan–${rotCurto(f.mes)}; <b>${k.pct_perm === null ? '—' : fP(k.pct_perm)}</b> é permanência`;
    if (maior && !f.area) h += `. Maior área: <b>${esc(rotArea(maior.k, 34))}</b> (${fP(maior.valor / k.valor)})`;
    h += '.';
    let out = resumo(h);

    // KPIs (1 spec Deneb com 4 cartões)
    const W = 379, gap = 12, top = 232, hK = 150;
    const pos = (j) => `left:${24 + j * (W + gap)}px;top:${top}px;width:${W}px;height:${hK}px`;
    const assetsTxt = k.assets === null ? AVISO_MEDIDA('Assets distintos para Área + grupo juntos, ou para um conjunto de grupos (Montagem = 3 grupos): os dados do protótipo só têm a contagem por Área ou por grupo isolado (a mesma TAG pode estar em mais de um grupo). No modelo é a medida [Assets Distintos] (DISTINCTCOUNT da TAG), que responde a qualquer filtro.') : '';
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
    // Diretorias no mês (Deneb pequeno)
    out += vis('left:1036px;top:394px;width:540px;height:158px', 'Deneb · diretorias-mes', graficoDiretorias(f));
    // Top Áreas (tabela nativa)
    out += vis('left:1036px;top:564px;width:540px;height:312px', 'Nativo · tabela (barra de dados)', tabelaTopAreas(f, ares, k.valor));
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

  function graficoDiretorias(f) {
    const ant = mesAnt(f.mes);
    const fB = { ...f, diretoria: 'Todas' };
    const tot = kpi(f.mes, fB).valor;
    const lin = DIRS.map(d => {
      const a = kpi(f.mes, { ...f, diretoria: d }), b = ant ? kpi(ant, { ...f, diretoria: d }) : null;
      return { d, v: a.valor, d_: b && b.valor ? a.valor / b.valor - 1 : null };
    });
    const w = 508, h = 112, x0 = 92, bmax = 130;
    const mx = Math.max(...lin.map(l => l.v), 1);
    const selD = f.diretoria !== 'Todas' ? f.diretoria : null;
    let c = '';
    lin.forEach((l, j) => {
      const y = 2 + j * 27, on = !selD || selD === l.d;
      const lab = `${fRc(l.v)} · ${tot ? fP(l.v / tot, 0) : '—'} · ${l.d_ === null ? '—' : fD(l.d_) + ' vs ' + rotCurto(ant)}`;
      c += `<g class="clic" data-acao="cross" data-tipo="diretoria" data-valor="${l.d}" opacity="${on ? 1 : 0.45}"${dica(tabDica(`${DIRN[l.d]} · ${rotMes(f.mes)}`, [['Valor', fR(l.v)], ['% do mês', tot ? fP(l.v / tot) : '—'], ['vs ' + (ant ? rotMes(ant) : '—'), l.d_ === null ? '—' : fD(l.d_)]]) + (l.d === 'PAE' ? '<div style="margin-top:4px">PAE: sem lançamentos em 2026</div>' : ''))}>` +
        `<rect x="0" y="${y - 1}" width="${w}" height="27" fill="transparent"/>` +
        txt(0, y + 18, DIRN[l.d], { fs: 16, bold: selD === l.d }) +
        `<rect class="realce" x="${x0}" y="${y + 4}" width="${l.v ? Math.max(2, (l.v / mx) * bmax) : 0}" height="16" fill="${COR.azul}"/>` +
        txt(x0 + bmax + 10, y + 18, lab) + '</g>';
    });
    return `<h2>Valor por diretoria em ${rotMes(f.mes)}</h2>` + svg(w, h, c, 'role="img" aria-label="Valor do mês por diretoria"');
  }

  function topAreas(mes, f) {
    const m = {};
    (POR_MES[mes] || []).forEach(x => { if (!passa(x, f)) return; (m[ak(x)] = m[ak(x)] || { k: ak(x), valor: 0 }).valor += x.valor; });
    return Object.values(m).sort((a, b) => b.valor - a.valor);
  }
  function tabelaTopAreas(f, ares, totalMes) {
    const ant = mesAnt(f.mes);
    const antM = ant ? Object.fromEntries(topAreas(ant, { ...f, area: null }).map(x => [x.k, x.valor])) : {};
    const top = ares.slice(0, 6);
    const mx = top.length ? top[0].valor : 1;
    const tot = ares.reduce((a, b) => a + b.valor, 0);
    const rows = top.map(r => {
      const d = ant && antM[r.k] ? r.valor / antM[r.k] - 1 : null;
      const sel = f.area === r.k, esm = f.area && !sel;
      return `<tr class="${sel ? 'sel' : ''}${esm ? ' esm' : ''}" data-acao="cross" data-tipo="area" data-valor="${esc(r.k)}"${dica(tabDica(kAre(r.k), [['Diretoria', kDir(r.k)], ['Valor ' + rotMes(f.mes), fR(r.valor)], ['Valor ' + (ant ? rotMes(ant) : '—'), ant ? fR(antM[r.k] || 0) : '—'], ['% do mês', fP(r.valor / tot)]]))}>
        <td style="width:46%">${areaHtml(r.k)}</td>
        <td style="width:24%"><div class="barra-celula"><i style="width:${(r.valor / mx * 100).toFixed(1)}%"></i><span>${fMil(r.valor)}</span></div></td>
        <td class="n" style="width:12%">${fP(r.valor / tot)}</td>
        <td class="n" style="width:18%">${d === null ? (ant ? 'novo' : '—') : fD(d)}</td></tr>`;
    }).join('');
    return `<h2>Maiores áreas em ${rotMes(f.mes)}</h2><div class="sub">${ares.length} áreas no mês · <a href="#" data-acao="pagina" data-valor="areas" style="color:${COR.azul};font-weight:bold">ver todas em Áreas →</a></div>
      <table class="pbi" style="margin-top:6px"><thead><tr><th>Área</th><th>R$ mil</th><th class="n">% do mês</th><th class="n">vs ${ant ? rotCurto(ant) : '—'}</th></tr></thead><tbody>${rows || `<tr><td colspan="4">${f.diretoria === 'PAE' ? 'PAE: sem lançamentos em 2026.' : 'Nenhuma área com estes filtros.'}</td></tr>`}</tbody></table>`;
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
    if (f.faixa) {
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
    {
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
    const apTxt = ap === null ? AVISO_MEDIDA('Assets distintos em permanência para: Área + grupo juntos, ou faixa de idade agrupada (menos de 3 meses, 12 meses ou mais) ou sem diretoria/área definida. Os dados do protótipo só têm a contagem por Área, por diretoria ou por grupo/faixa isolados (somar pode contar a mesma TAG 2×). No modelo: [Assets em Permanência].') : `${fN(ap)} assets`;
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
    // Lista da réplica: acumulado de jan até o mês selecionado; 30 assets no Total e 15 por diretoria.
    const esc_ = f.area ? kDir(f.area) : f.diretoria === 'Todas' ? 'Total' : f.diretoria;
    let lst = D.top_assets_permanencia.filter(a => a.mes_ate === f.mes && a.escopo === esc_);
    const base = lst.length;
    if (f.area) lst = lst.filter(a => ak(a) === f.area);
    if (gSel === 'FIXO') lst = lst.filter(a => a.valor_fixo_acum > 0);
    if (gSel === 'RECOBRANÇA') lst = lst.filter(a => a.valor_recobranca_acum > 0);
    const val = (a) => gSel === 'FIXO' ? a.valor_fixo_acum : gSel === 'RECOBRANÇA' ? a.valor_recobranca_acum : a.valor_permanencia_acum;
    lst = lst.slice().sort((a, b) => val(b) - val(a)).slice(0, 12);
    const mx = lst.length ? val(lst[0]) : 1;
    const grupo = (a) => a.valor_recobranca_acum > 0 && a.valor_fixo_acum > 0 ? 'Rec. + fixo' : a.valor_fixo_acum > 0 ? 'Fixo' : 'Recobrança';
    const rows = lst.map(a => `<tr data-acao="cross" data-tipo="area" data-valor="${esc(ak(a))}" class="${f.area === ak(a) ? 'sel' : ''}"${dica(tabDica(a.tag, [['Diretoria', a.diretoria], ['Área', a.area], ['Início mais antigo', fData(a.data_inicio_mais_antiga)], ['Idade no último mês cobrado', a.idade_meses_no_ultimo_mes + ' meses'], ['Último mês cobrado', rotMes(a.ultimo_mes_cobrado)], ['Meses em permanência (rec. + fixo)', fN(a.meses_recobrados)], ['Meses de recobrança', fN(a.meses_recobranca)], ['Meses de fixo', fN(a.meses_fixo)], ['Recobrança até ' + rotCurto(f.mes), fR(a.valor_recobranca_acum)], ['Fixo até ' + rotCurto(f.mes), fR(a.valor_fixo_acum)], ['Valor total do asset até ' + rotCurto(f.mes), fR(a.valor_total_acum)]]) + '<div style="margin-top:4px;color:#566978">Clique filtra a página pela Área deste asset.</div>')}>
      <td style="width:22%;font-weight:bold">${esc(a.tag)}</td><td style="width:25%">${areaHtml(ak(a))}</td><td style="width:11%">${grupo(a)}</td>
      <td class="n" style="width:11%">${fData(a.data_inicio_mais_antiga)}</td><td class="n" style="width:9%">${fN(a.meses_recobrados)}</td><td class="n" style="width:8%">${fN(a.meses_recobranca)}</td>
      <td style="width:14%"><div class="barra-celula"><i style="width:${(val(a) / mx * 100).toFixed(1)}%"></i><span>${fMil(val(a))}</span></div></td></tr>`).join('');
    const lim = f.area || gSel ? ` · <b>recorte feito sobre a lista da réplica (${base} maiores ${f.area ? 'da diretoria' : 'em permanência'}); no Power BI é Top N sobre o filtro</b>` : '';
    return `<h2>Assets que mais custaram em permanência · jan–${rotCurto(f.mes)}</h2><div class="sub">acumulado de jan até ${rotMes(f.mes)} · top 12 de ${lst.length} na lista · TAG = asset (local/equipamento)${lim}</div>
      <table class="pbi" style="margin-top:6px"><thead><tr><th>TAG</th><th>Área</th><th>Grupo</th><th class="n">Início</th><th class="n"${dica('Meses de fechamento em 2026, até o mês selecionado, com recobrança ou fixo deste asset.')}>Meses perm.</th><th class="n"${dica('Meses de fechamento em 2026, até o mês selecionado, com RECOBRANÇA (não conta FIXO).')}>Meses recob.</th><th>R$ mil até o mês</th></tr></thead>
      <tbody>${rows || '<tr><td colspan="7">Nenhum asset da lista com estes filtros.</td></tr>'}</tbody></table>`;
  }

  // ================================================================ PÁGINA 3 — ÁREAS
  function paginaAreas() {
    const f = F();
    const ate = mesesAte(f.mes);
    const fB = { ...f, area: null };
    const anual = {};
    ate.forEach(m => (POR_MES[m] || []).forEach(x => { if (!passa(x, fB)) return; (anual[ak(x)] = anual[ak(x)] || { k: ak(x), valor: 0 }).valor += x.valor; }));
    const todos = Object.values(anual).sort((a, b) => b.valor - a.valor);
    const total = todos.reduce((a, b) => a + b.valor, 0);
    let acc = 0, n80 = null;
    todos.forEach((r, j) => { acc += r.valor; r.acum = total ? acc / total : 0; if (n80 === null && r.acum >= 0.8) n80 = j + 1; });
    const N = 14;
    const top = todos.slice(0, N);
    const resto = todos.slice(N);
    const linhas = top.map(r => ({ ...r, outros: false }));
    if (resto.length) linhas.push({ k: `Outros (${resto.length} áreas)`, valor: resto.reduce((a, b) => a + b.valor, 0), acum: 1, outros: true, membros: resto.map(r => r.k) });

    let h = `${esc(contexto({ ...f, area: null }))}De jan a <b>${rotMes(f.mes)}</b> foram <b>${fRc(total)}</b> em <b>${todos.length}</b> áreas; <b>${n80 || '—'}</b> ${n80 === 1 ? 'área concentra' : 'áreas concentram'} 80% do custo. A maior é <b>${esc(top[0] ? rotArea(top[0].k, 40) : '—')}</b> (${top[0] ? fRc(top[0].valor) + ', ' + fP(top[0].valor / total) : '—'}).`;
    let out = resumo(h);
    out += vis('left:24px;top:232px;width:620px;height:644px', 'Deneb · pareto-area', graficoPareto(f, linhas, total, n80));
    out += vis('left:656px;top:232px;width:920px;height:644px', 'Nativo · matriz (formatação condicional por faixas)', mapaCalor(f, linhas));
    return out;
  }

  function graficoPareto(f, linhas, total, n80) {
    const w = 588, rh = 36, y0 = 26, x0 = 262, bmax = 160;
    const mx = Math.max(1, ...linhas.filter(l => !l.outros).map(l => l.valor));
    let c = txt(0, 16, 'Área', { cor: COR.sec }) + txt(x0, 16, 'R$ no período · % do total', { cor: COR.sec }) + txt(w, 16, '% acum.', { anc: 'end', cor: COR.sec });
    linhas.forEach((l, j) => {
      const y = y0 + j * rh, sel = f.area === l.k, op = f.area && !sel ? 0.4 : 1;
      const bwid = Math.max(2, Math.min(l.valor, mx) / mx * bmax);
      const attrs = l.outros ? dica(`<div class="dt">${esc(l.k)}</div>${esc(l.membros.map(m => rotArea(m, 60)).join(' · '))}<br>${esc(fR(l.valor))}`) : ` class="clic" data-acao="cross" data-tipo="area" data-valor="${esc(l.k)}"` + dica(tabDica(kAre(l.k), [['Diretoria', kDir(l.k)], ['Valor jan–' + rotCurto(f.mes), fR(l.valor)], ['% do total', fP(l.valor / total)], ['% acumulado', fP(l.acum)]]));
      c += `<g${attrs} opacity="${op}"><rect x="0" y="${y}" width="${w}" height="${rh - 2}" fill="${sel ? COR.azul10 : 'transparent'}"/>` +
        txt(4, y + 22, l.outros ? l.k : rotArea(l.k, 31), { bold: sel, cor: l.outros ? COR.sec : COR.texto }) +
        `<rect class="realce" x="${x0}" y="${y + 7}" width="${bwid}" height="${rh - 16}" fill="${l.outros ? '#808284' : COR.azul}"/>` +
        txt(x0 + bwid + 6, y + 22, `${fRc(l.valor).replace('R$ ', '')} · ${fP(l.valor / total, 0)}`) +
        (l.outros ? '' : txt(w, y + 22, fP(l.acum, 0), { anc: 'end', cor: COR.sec })) + '</g>';
      if (n80 && j + 1 === n80 && j < linhas.length - 1) {
        const yl = y + rh - 1;
        c += `<line x1="0" x2="${w}" y1="${yl}" y2="${yl}" stroke="${COR.texto}" stroke-dasharray="6 4" stroke-width="1.5"/>`;
      }
    });
    const hh = y0 + linhas.length * rh + 4;
    return `<h2>Pareto das áreas · jan–${rotMes(f.mes)}</h2><div class="sub">ordenado por valor · tracejado = 80% do custo (${n80 || '—'} ${n80 === 1 ? 'área' : 'áreas'}) · clique numa área para filtrar</div>` + svg(w, hh, c, 'role="img" aria-label="Pareto das áreas"');
  }

  function mapaCalor(f, linhas) {
    const fB = { ...f, area: null };
    const cel = {};
    MESES.forEach(m => (POR_MES[m] || []).forEach(x => { if (!passa(x, fB)) return; const k = ak(x) + '|' + m; cel[k] = (cel[k] || 0) + x.valor; }));
    const val = (l, m) => l.outros ? l.membros.reduce((a, k) => a + (cel[k + '|' + m] || 0), 0) : (cel[l.k + '|' + m] || 0);
    // Faixas = % do maior valor da matriz (regra "Percentual" da formatação condicional nativa); texto escuro/branco por faixa (≥ 4,5:1)
    let vmax = 1; linhas.forEach(l => MESES.forEach(m => { vmax = Math.max(vmax, val(l, m)); }));
    const lim = [0.1, 0.2, 0.4, 0.6].map(p => p * vmax), r = (v) => fMil(v);
    const BINS = [[lim[0], '#E6EEF6', COR.texto, `< ${r(lim[0])}`], [lim[1], '#A9C6E8', COR.texto, `${r(lim[0])}–${r(lim[1])}`], [lim[2], '#7FAEDD', COR.texto, `${r(lim[1])}–${r(lim[2])}`], [lim[3], '#0057A5', '#FFFFFF', `${r(lim[2])}–${r(lim[3])}`], [Infinity, '#092340', '#FFFFFF', `≥ ${r(lim[3])}`]];
    const bin = (v) => BINS.find(b => v < b[0]);
    const w = 888, rh = 36, y0 = 26, x0 = 236, cw = (w - x0) / MESES.length;
    let c = txt(0, 16, 'Área', { cor: COR.sec });
    MESES.forEach((m, j) => {
      const sel = m === f.mes;
      c += `<g class="clic" data-acao="cross" data-tipo="mes" data-valor="${m}">` + `<rect x="${x0 + j * cw}" y="0" width="${cw}" height="22" fill="transparent"/>` + txt(x0 + j * cw + cw / 2, 16, rotCurto(m), { anc: 'middle', bold: sel, cor: sel ? COR.texto : COR.sec, attr: ' class="mes-rot"' }) + '</g>';
    });
    linhas.forEach((l, i) => {
      const y = y0 + i * rh, selR = f.area === l.k, op = f.area && !selR ? 0.35 : 1;
      const nome = l.outros ? l.k : rotArea(l.k, 29);
      c += `<g opacity="${op}"${l.outros ? '' : ` class="clic" data-acao="cross" data-tipo="area" data-valor="${esc(l.k)}"`}>`;
      c += txt(4, y + 22, nome, { bold: selR, cor: l.outros ? COR.sec : COR.texto });
      MESES.forEach((m, j) => {
        const v = val(l, m), b = bin(v);
        const x = x0 + j * cw;
        c += `<g${dica(tabDica(`${l.outros ? l.k : kAre(l.k) + ' (' + kDir(l.k) + ')'} · ${rotMes(m)}`, [['Valor', fR(v)]]))}>` + (v > 0 ? `<rect x="${x + 1}" y="${y + 1}" width="${cw - 2}" height="${rh - 2}" fill="${b[1]}"/>` + txt(x + cw / 2, y + 23, v < 1000 ? '<1' : fMil(v), { anc: 'middle', cor: b[2] }) : txt(x + cw / 2, y + 23, '–', { anc: 'middle', cor: COR.sec })) + '</g>';
      });
      c += '</g>';
    });
    const j = MESES.indexOf(f.mes);
    c += `<rect x="${x0 + j * cw}" y="${y0 - 2}" width="${cw}" height="${linhas.length * rh + 2}" fill="none" stroke="${COR.texto}" stroke-width="2" pointer-events="none"/>`;
    const leg = BINS.map(b => `<span style="white-space:nowrap"><span class="sw" style="background:${b[1]};outline:1px solid #E3EBF0"></span>${b[3]}</span>`).join(' &nbsp;');
    return `<h2>Área × mês</h2><div class="sub">R$ mil · ${rotMes(f.mes)} com contorno · cor = faixa do maior valor: ${leg}</div>` + svg(w, y0 + linhas.length * rh + 4, c, 'role="img" aria-label="Mapa de calor Área por mês"');
  }

  // ================================================================ PÁGINA 4 — DOCUMENTAÇÃO
  function paginaDoc() {
    const abas = ['Como calculamos', 'Diretoria e Área', 'Correções', 'Fontes, data de corte e limites'];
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
        <p>Mês fechado não é editado. Se mudar no arquivo novo, vale o número novo e a qualidade recebe aviso. As planilhas da Refinaria e da Redução <b>somam</b> no mês.</p>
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
      const fa = D.regras_aplicadas.fonte_area;
      const fora = fa.find(x => x.fonte.startsWith('ÁREA crua (solicitante'));
      const spotTot = D.regras_aplicadas.grupos.find(g => g.grupo === 'SPOT').valor;
      const conf = D.regras_aplicadas.depara_a_confirmar;
      const remap = D.regras_aplicadas.remapeadas_para_refinaria;
      const nAr = (d) => D.dim_area.filter(a => a.diretoria === d && a.valor_2026 > 0).length;
      const AC = ' <span class="selo conf" style="white-space:nowrap">a confirmar</span>';
      out += P('left:24px;top:232px;width:760px;height:644px', `
        <h2>Diretoria e Área</h2>
        <p><b>Diretoria</b> é o primeiro corte do relatório. <b>Área</b> é o nível abaixo dela (antes "C.C"), com o nome da fonte.</p>
        <table class="pbi"><thead><tr><th>Linhas de</th><th>Diretoria</th><th>Área</th></tr></thead><tbody>
        <tr><td>Planilha da <b>Redução</b></td><td>sempre REDUÇÃO</td><td>a ÁREA escrita na planilha</td></tr>
        <tr><td>Refinaria, solicitante na lista da Planilha2</td><td>a da lista: REFINARIA ou PORTO (REFINARIA, PORTO, REDUÇÃO ou PAE)</td><td>a FUNÇÃO do solicitante na lista</td></tr>
        <tr><td>Refinaria, solicitante fora da lista</td><td>a da área na lista; senão PORTO se a área for do Porto; senão REFINARIA</td><td>a ÁREA escrita na planilha</td></tr></tbody></table>
        <p style="margin-top:8px"><b>PAE</b>: sem lançamentos em 2026 (fica no filtro com zero). <b>ALMOXARIFADO</b> e <b>OFICINA CENTRAL</b> da Refinaria foram remapeados para REFINARIA: ${fN(remap.reduce((a, r) => a + r.linhas_2026, 0))} linhas, ${fR(remap.reduce((a, r) => a + r.valor_2026, 0))}.</p>
        <p>Áreas em 2026: REFINARIA ${nAr('REFINARIA')} · PORTO ${nAr('PORTO')} · REDUÇÃO ${nAr('REDUÇÃO')} · PAE ${nAr('PAE')}. OFICINA CENTRAL existe na Redução e na Refinaria: nos visuais a diretoria aparece como etiqueta.</p>
        <p>Só o nome do <b>solicitante</b> é normalizado para procurar na lista (maiúsculo, sem espaço sobrando, sem acento na comparação: "José" = "Jose").</p>
        <p>Em 2026, <b>${fN(fora.linhas)} linhas</b> da Refinaria (<b>${fR(fora.valor)}</b>) têm solicitante fora da lista; ${fR(spotTot)} disso são os SPOT.</p>`, 'Nativo · caixa de texto + tabela (Dim_Area)');
      out += P('left:796px;top:232px;width:780px;height:644px', `
        <h2>Nomes de área</h2>
        <p>Os nomes aparecem <b>exatamente como na fonte</b> (Planilha2 para a Refinaria e Porto; coluna ÁREA para a Redução): sem padronização de grafia e sem remover o prefixo "CC:". Nomes longos são cortados no visual; o nome completo está na dica.</p>
        <p>Áreas genéricas e detalhadas (PRECIPITAÇÃO × PRECIPITAÇÃO MANUTENÇÃO PROCESSO; DIGESTÃO × DIGESTÃO PROCESSO; PORTO × MANUTENÇÃO) e grafias variantes continuam separadas${AC}</p>
        <h3 style="margin-top:10px"><span class="selo conf">A CONFIRMAR</span> Nomes com duas áreas na lista (vale a 1ª, mais detalhada)</h3>
        <table class="pbi"><thead><tr><th>Solicitante</th><th>Área adotada</th><th>Alternativa</th><th class="n">Linhas</th><th class="n">R$ que mudaria</th></tr></thead><tbody>
        ${conf.map(c => { const alt = (c.motivo.match(/L\d+ "[^"]+" -> ([^;)]+)\)/) || [])[1] || '—'; return `<tr><td>${esc(c.nome)}${c.nome === 'JOSE SALES' ? ' × JOSÉ SALES' : ''}</td><td>${esc(c.area_adotada)}</td><td>${esc(alt)}</td><td class="n">${fN(c.linhas_que_mudam_vs_procv_exato)}</td><td class="n">${fR(c.valor_que_muda)}</td></tr>`; }).join('')}
        <tr><td colspan="3"><b>Total</b> — a diretoria não muda</td><td class="n"><b>${fN(conf.reduce((a, c) => a + c.linhas_que_mudam_vs_procv_exato, 0))}</b></td><td class="n"><b>${fR(conf.reduce((a, c) => a + c.valor_que_muda, 0))}</b></td></tr>
        </tbody></table>`, 'Nativo · caixa de texto + tabela (Dim_Area, DeParaAjustes)');
    } else if (S.docAba === 2) {
      const set = D.kpis_mes.find(k => k.mes === '2026-09' && k.diretoria === 'Total');
      const efeito = D.correcoes.reduce((a, c) => a + (c.campo === 'VALOR' ? c.efeito : 0), 0);
      out += P('left:24px;top:232px;width:760px;height:644px', `
        <h2>Tabela de correções</h2>
        <p>A planilha é substituída todo mês; por isso as correções ficam numa <b>tabela dentro do relatório</b>, com motivo, data e quem decidiu (e devem ser feitas também na origem).</p>
        <table class="pbi"><thead><tr><th>Id</th><th>Campo</th><th class="n">Na planilha</th><th class="n">Corrigido</th><th>Situação</th></tr></thead><tbody>
        ${D.correcoes.map(c => `<tr><td><b>${c.id}</b></td><td>${c.campo}</td><td class="n">${c.campo === 'VALOR' ? fR(c.original) : fN(c.original, 2) + ' ml'}</td><td class="n">${c.campo === 'VALOR' ? fR(c.corrigido) : fN(c.corrigido, 2) + ' ml'}</td><td><span class="selo ok">✓ ${esc(c.status.split(' (')[0])}</span></td></tr>`).join('')}
        </tbody></table>
        <p style="margin-top:8px"><b>Efeito em set/26 (valor total do mês):</b> ${fR(set.valor - efeito)} na planilha → <b>${fR(set.valor)}</b> no relatório (<b>${fR(efeito)}</b>).</p>`, 'Nativo · caixa de texto + tabela (Correcoes, [Status da Correção])');
      out += P('left:796px;top:232px;width:780px;height:644px', `
        <h2>Linha corrigida</h2>
        <p>Planilha da Refinaria, linha ${D.correcoes[0].linha_arquivo_ref} do arquivo, fechamento ${rotMes(D.correcoes[0].fechamento)}, TAG ${esc(D.correcoes[0].tag)}, ${esc(D.correcoes[0].wo)}, ${D.correcoes[0].tipo_servico.toLowerCase()} de ${fData(D.correcoes[0].data_inicio)}.</p>
        <p><b>Motivo:</b> ${esc(D.correcoes[0].motivo)}; ${esc(D.correcoes[1].motivo)}. Decidido em ${fData(D.correcoes[0].decidido_em)} pelo usuário.</p>
        <p>A correção só vale se a linha ainda estiver igual na planilha. Se a origem for corrigida, ela para sozinha e aparece como "Não aplicada — conferir" (não corrige duas vezes).</p>`, 'Nativo · caixa de texto');
    } else {
      const mp = D.regras_aplicadas.metragem_x_pecas;
      const l5830 = mp.find(x => x.linha === 5830);
      out += P('left:24px;top:232px;width:760px;height:644px', `
        <h2>De onde vêm os dados</h2>
        <table class="pbi"><thead><tr><th>Fonte</th><th>Uso</th><th class="n">Linhas</th><th>Arquivo gravado em</th></tr></thead><tbody>
        ${D.meta.fontes.map(s => `<tr><td><b>${esc(s.tabela)}</b><br><span style="color:${COR.sec}">${esc(s.arquivo)}</span></td><td>${s.apelido === 'BD' ? 'de/para solicitante → Área e Diretoria (Planilha2); 2023–2025 só para tendência' : 'medição mensal — lida direto, todo mês'}</td><td class="n">${s.linhas ? fN(s.linhas) : '—'}</td><td>${fData(s.gravado_em.slice(0, 10))} ${s.gravado_em.slice(11)}</td></tr>`).join('')}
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
        <li>${mp.filter(x => x.origem === 'Redução' && x.grupo === 'FIXO').length} fixos da REDUÇÃO usam metragem fixa recorrente (373,57 ml) diferente das peças.</li>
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
      ['Mês · Diretoria · Área · Limpar filtros', 'Nativo', 'segmentadores (lista suspensa; botões; lista suspensa hierárquica Diretoria › Área) + botão com indicador "limpar"', 'Dim_Calendario[Ano-Mês]; Dim_Area[Diretoria]; Dim_Area[Área]'],
      ['Menu de páginas', 'Nativo', 'navegador de páginas', '—'],
      ['Linha-resumo', 'Nativo', 'cartão com medida de texto', '[Texto Resumo Mês] <b>medida a gerar</b> (usa [Valor (R$)], [Variação M-1 (%)], [Média Mensal do Ano (R$)], [% Custo de Permanência], maior Área)'],
      ['4 KPIs com Δ, média e sparkline', 'Deneb', '1 spec kpis-mensal (4 cartões)', '[Valor (R$)], [Valor M-1 (R$)], [Média Mensal do Ano (R$)], [Custo de Permanência (R$)], [% Custo de Permanência], [ml Montado no Mês], [Andaimes], [Assets Distintos] × Ano-Mês; médias de ml/andaimes/permanência <b>a gerar</b> (ou calcular na spec)'],
      ['Valor por mês e grupo de cobrança', 'Deneb', 'composicao-mensal (colunas empilhadas, mês em destaque, linha de média, rótulo direto; clique = filtro cruzado por mês ou grupo)', '[Valor (R$)] × Ano-Mês × Dim_GrupoCobranca[Grupo Visual] (coluna nova: Montagem/Recobrança/Fixo/HH-ajuste-desm./SPOT) + [Mês Selecionado?] <b>a gerar</b>'],
      ['Valor por diretoria no mês', 'Deneb', 'diretorias-mes (4 barras + rótulo R$ · % · Δ; clique = filtro cruzado por diretoria)', '[Valor (R$)], [Variação M-1 (%)] × Dim_Area[Diretoria]; % do mês <b>a gerar</b>'],
      ['Maiores áreas do mês', 'Nativo', 'tabela com barra de dados, top 6 (filtro Top N), ordenada por R$; diretoria como etiqueta só nas homônimas', 'Dim_Area[Área], Dim_Area[Diretoria], [Valor (R$)], [% do Mês] <b>a gerar</b>, [Variação M-1 (%)]'],
    ],
    perm: [
      ['Mês · Diretoria · Área · Limpar · menu', 'Nativo', 'segmentadores sincronizados com a Visão Mensal', 'idem'],
      ['Linha-resumo', 'Nativo', 'cartão com medida de texto', '[Texto Resumo Permanência] <b>medida a gerar</b>'],
      ['4 KPIs de permanência', 'Deneb', '1 spec kpis-permanencia', '[Custo de Permanência (R$)], [% Custo de Permanência], [Andaimes] (grupo permanência), [Assets em Permanência], [ml em Permanência] × Ano-Mês'],
      ['Idade (faixas) recobrança × fixo', 'Deneb', 'permanencia-faixas (pequenos múltiplos, mesmo eixo); responde a Diretoria e Área', '[Custo de Permanência (R$)], [Andaimes] × Dim_FaixaIdade[Faixa Visual] (coluna nova agrupando as 6 faixas em 4) × Grupo'],
      ['Recobrança × fixo por mês', 'Deneb', 'permanencia-evolucao (2 painéis, mesmo eixo)', '[Valor (R$)] × Ano-Mês × Grupo (RECOBRANÇA, FIXO)'],
      ['Assets que mais custaram até o mês', 'Nativo', 'tabela com barra de dados, top 12 (Top N por [Custo de Permanência (R$)] acumulado até o mês selecionado)', 'Dim_Asset[TAG], Dim_Area[Área], [Data de Início em Permanência], [Meses Recobrados], [Custo de Permanência (R$)] acumulado jan–mês <b>a gerar</b> (acumulado até o mês)'],
    ],
    areas: [
      ['Mês · Diretoria · Área · Limpar · menu', 'Nativo', 'segmentadores sincronizados', 'idem'],
      ['Linha-resumo', 'Nativo', 'cartão com medida de texto', '[Texto Resumo Áreas] <b>medida a gerar</b> (nº de áreas até 80%)'],
      ['Pareto das áreas (jan–mês)', 'Deneb', 'pareto-area (top 14 + Outros, % acumulado como texto, linha dos 80%; etiqueta de diretoria nas homônimas)', '[Valor (R$)] acumulado no ano até o mês × Dim_Area[Área]; [% Acumulado Pareto] <b>a gerar</b> (ou window na spec)'],
      ['Área × mês', 'Nativo', 'matriz com formatação condicional por regras (5 faixas fixas de R$ mil) e cor de fonte por regra', '[Valor (R$)] × Dim_Area[Área] × Ano-Mês; mês selecionado com borda: não é nativo — alternativa: ícone/negrito pela medida [Mês Selecionado?] <b>a gerar</b>'],
    ],
    doc: [
      ['Abas da documentação', 'Nativo', 'navegador de indicadores (4 indicadores)', '—'],
      ['Textos', 'Nativo', 'caixas de texto (conteúdo de modelagem/documentacao-regras.md, 6 Diretoria e Área)', '—'],
      ['Tabela de grupos', 'Nativo', 'tabela', 'Dim_GrupoCobranca (Grupo, Ordem, Preço, Conta Andaime, Conta ml Físico, Permanência) + [Valor (R$)], linhas'],
      ['Diretoria × Área; nomes A CONFIRMAR', 'Nativo', 'tabelas', 'Dim_Area; DeParaAjustes'],
      ['Correções', 'Nativo', 'tabela', 'Correcoes + [Status da Correção], [Efeito das Correções (R$)]'],
      ['Avisos e data de corte', 'Nativo', 'cartão de texto', '[Aviso]; data de corte = máx. Ano-Mês com dado <b>a gerar</b> ([Texto Data de Corte])'],
    ],
  };
  const CORTADO = {
    mensal: 'Cortado por redundância (vs BI atual): filtro Planta/Origem (Diretoria já é o primeiro corte); barra "Total pago por Diretoria" repetida (ficou uma só, "Valor por diretoria", que também filtra); linha de ml no histórico (eixo duplo); 20 rótulos com centavos; tabela de linhas (vai para o detalhe); segmentadores TAG/Tipo; "Contratada" em cinza ilegível; legenda separada (rótulo direto). O total do mês aparece só no KPI e no topo da coluna selecionada.',
    perm: 'Cortado: idade média/mediana (faixas já mostram a distribuição; DATA INÍCIO de 2017 distorce a média); acumulado do ano como 5º KPI (está na tabela); R$ por Área de permanência (página Áreas filtrada por grupo responde); código de C.C nas áreas.',
    areas: 'Cortado: barras divergentes Δ M-1 por área (Δ já está na tabela da Visão Mensal; o mapa mostra a mudança de padrão); eixo de % acumulado (vira texto, sem eixo duplo); rolagem da lista (top 14 + Outros); código de C.C.',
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
      <div class="pend"><b>P1 · FIXO na permanência.</b> Assumido <b>sim</b>, sempre separado da recobrança (cor, painel e linha próprios). Se a resposta for não, KPIs de permanência caem para só recobrança (nov/26: ${fRc(kpi('2026-11', { diretoria: 'Todas', grupos: null, area: null }).val_rec)} em vez de ${fRc(kpi('2026-11', { diretoria: 'Todas', grupos: null, area: null }).custo_perm)}).</div>
      <div class="pend"><b>P2 · 3 nomes ambíguos</b> (Geraldo Amorim, Denis Lobo, José × José Sales). Assumida a 1ª área da lista (a mais detalhada). Afeta ${fN(D.regras_aplicadas.depara_a_confirmar.reduce((a, c) => a + c.linhas_que_mudam_vs_procv_exato, 0))} linhas / ${fR(D.regras_aplicadas.depara_a_confirmar.reduce((a, c) => a + c.valor_que_muda, 0))} no Pareto e no mapa; a diretoria não muda.</div>
      <div class="pend"><b>P3 · HH fora do ml físico.</b> Assumido <b>sim</b> (metragem de HH é fictícia; ${fN(D.regras_aplicadas.ml_hh_excluido, 2)} ml no ano). HH entra no valor e na contagem de andaimes.</div>
      <div class="pend"><b>P4 · PAE.</b> Diretoria sem lançamentos em 2026 (mantida no filtro). ALMOXARIFADO e OFICINA CENTRAL da Refinaria foram remapeados para REFINARIA.</div>
      <div class="pend"><b>P5 · Áreas genéricas × detalhadas não unificadas</b> (PRECIPITAÇÃO × PRECIPITAÇÃO MANUTENÇÃO PROCESSO; DIGESTÃO × DIGESTÃO PROCESSO; PORTO × MANUTENÇÃO). Aparecem como áreas separadas no Pareto e no mapa.</div>
      <h3>Outras premissas desta versão</h3>
      <ul>
        <li>Vocabulário de 05/12/2026: <b>Diretoria</b> (REFINARIA, PORTO, REDUÇÃO, PAE) é o primeiro corte e <b>Área</b> substitui C.C. Não há mais filtro Planta/Origem.</li>
        <li>Área é identificada por Diretoria + Área (OFICINA CENTRAL existe na REDUÇÃO e na REFINARIA); a diretoria aparece como etiqueta nas homônimas.</li>
        <li>Grupos no empilhamento: Montagem = hora normal + hora extra + noturno; "HH, ajuste e desmontagem" juntos (cinza). Ajuste entra no <b>ml montado</b> (definição da réplica).</li>
        <li>Média = meses do ano de jan até o mês selecionado (não há 12 meses de histórico em 2026).</li>
        <li>Faixas de idade pedidas (até 3 / 3–6 / 6–12 / &gt;12) montadas a partir das 6 da réplica: &lt;3 = 0–2 meses completos; 3–5; 6–11; 12 ou mais.</li>
        <li>Top assets: acumulado de jan até o mês selecionado; a réplica traz 30 no Total e 15 por diretoria, então recortes por Área ou por grupo (recobrança/fixo) saem dessas listas.</li>
        <li>KPIs sem cor de status: não existe meta. Setas ▲▼ são só direção.</li>
        <li>Clique num visual = filtro cruzado (um por vez, como no Power BI); some ao trocar de página. Segmentadores são sincronizados entre páginas.</li>
        <li>O visual "Valor por diretoria" ignora o segmentador Diretoria (mostra as 4 e esmaece as não escolhidas): no Power BI, editar interações.</li>
      </ul>
      <h3>Medida a gerar (o protótipo avisa no visual)</h3>
      <ul><li>Assets distintos para Área + grupo juntos ou para um conjunto de grupos (Montagem = 3 grupos); assets em permanência para Área + grupo ou faixa agrupada. Os dados cobrem Área, diretoria e grupo/faixa isolados.</li>
      <li>Textos dinâmicos (resumos), [Mês Selecionado?], % do mês, % acumulado do Pareto, médias do ano de ml/andaimes/permanência, [Texto Data de Corte], colunas Grupo Visual e Faixa Visual.</li></ul>`;
  }

  // ---------------------------------------------------------------- render e eventos
  function escalar() {
    const e = Math.min(area.clientWidth / 1600, area.clientHeight / 900);
    palco.style.setProperty('--escala', e);
    palco.style.setProperty('--dx', Math.max(0, (area.clientWidth - 1600 * e) / 2) + 'px');
  }
  // Busca por TAG (v2.3): chave normalizada = maiúsculas, sem espaços. Enter ou escolha na lista abre o detalhe.
  const nzA = (x) => String(x).toUpperCase().replace(/\s+/g, '');
  const TAGIDX = new Map(D.tags.map(t => [nzA(t.chave), t]));
  function modalTag() {
    const t = S.tagA && TAGIDX.get(nzA(S.tagA));
    if (S.tagA && !t) return `<div class="abs modal-tag" style="left:420px;top:190px;width:760px"><button type="button" class="fecha" data-acao="fecha-tag" aria-label="Fechar">✕</button><h2>Nenhuma TAG encontrada</h2><p>A busca ignora maiúsculas e espaços. Tente outra grafia.</p></div>`;
    if (!t) return '';
    const cl = Object.entries(t.valor_por_classificacao).sort((a, b) => b[1] - a[1]);
    const mx = Math.max(...t.valor_mes) || 1;
    const bars = t.valor_mes.map((v, i) => `<div class="mb"${dica(`${rotMes(MESES[i])}: ${fR(v)}`)}><i style="height:${Math.round(v / mx * 70)}px"></i><span>${NM[+MESES[i].slice(5) - 1][0]}</span></div>`).join('');
    const linhas = (D.linhas_tag.por_chave[t.chave] || []).slice().sort((x, y) => y[0].localeCompare(x[0])).slice(0, 6);
    return `<div class="abs modal-tag" style="left:380px;top:170px;width:840px"><button type="button" class="fecha" data-acao="fecha-tag" aria-label="Fechar">✕</button>
      <h2>${esc(t.tag)}${t.tem_spot ? ' <span class="selo conf">◆ SPOT</span>' : ''}</h2>
      <p>${esc(t.diretorias.map(d => DIRN[d]).join(', '))} · ${esc(t.areas.map(a => a.area).slice(0, 3).join(' · '))}${t.areas.length > 3 ? ' +' + (t.areas.length - 3) : ''}</p>
      <p><b>${fR(t.valor_ano)}</b> em 2026 · ${t.n_wos} WOs · ${t.meses_cobrados} meses cobrados · 1ª data de início ${fData(t.primeira_data_inicio)}${t.em_permanencia_ultimo_mes ? ' · em permanência em ' + rotMes(ULTIMO) : ''}</p>
      <div class="mbs">${bars}</div>
      <p>${cl.map(([c, v]) => `${esc(c)} <b>${fR(v)}</b>`).join(' · ')}</p>
      <table class="pbi"><thead><tr><th>Mês</th><th>WO</th><th>Classificação</th><th>ml</th><th>Valor</th></tr></thead><tbody>${linhas.map(l => `<tr><td>${rotMes(l[0])}</td><td>${esc(l[1] || '—')}</td><td>${esc(l[2])}</td><td>${l[2] === 'SPOT' ? '—' : fN(l[3], 0)}</td><td>${fR(l[5])}</td></tr>`).join('')}</tbody></table>
      <p style="color:${COR.sec}">${(D.linhas_tag.por_chave[t.chave] || []).length} linhas no total; o protótipo B mostra a lista completa.</p></div>`;
  }
  function render() {
    DICAS = [];
    let corpo = topo() + filtros();
    corpo += S.pagina === 'mensal' ? paginaMensal() : S.pagina === 'perm' ? paginaPerm() : S.pagina === 'areas' ? paginaAreas() : paginaDoc();
    corpo += modalTag();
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
    else if (a === 'dir') { S.diretoria = v; if (S.area && v !== 'Todas' && kDir(S.area) !== v) S.area = null; S.cross = null; }
    else if (a === 'limpar') { S.mes = ULTIMO; S.diretoria = 'Todas'; S.area = null; S.cross = null; }
    else if (a === 'limpar-cross') { S.cross = null; }
    else if (a === 'fecha-tag') { S.tagA = null; }
    else if (a === 'docaba') { S.docAba = +v; }
    else if (a === 'cross') { alternarCross(el.dataset.tipo, v, el.dataset.grupo); }
    else return;
    esconderDica(); render();
  });
  palco.addEventListener('change', (e) => {
    const el = e.target.closest('[data-acao]'); if (!el) return;
    if (el.dataset.acao === 'tag-in') { const t = TAGIDX.get(nzA(el.value)); S.tagA = t ? t.chave : (el.value.trim() ? '?' + el.value : null); render(); return; }
    if (el.dataset.acao === 'mes') { S.mes = el.value; if (S.cross && S.cross.tipo === 'mes') S.cross = null; }
    if (el.dataset.acao === 'area-sel') { S.area = el.value || null; S.cross = null; }
    render();
  });
  palco.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && e.target.id === 'buscaA') { const t = TAGIDX.get(nzA(e.target.value)); S.tagA = t ? t.chave : (e.target.value.trim() ? '?' + e.target.value : null); render(); }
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

  // Parâmetros de URL para capturas de teste: ?pagina=perm&mes=2026-08&diretoria=PORTO&area=PORTO|MANUTENÇÃO&etiquetas=1&notas=1&aba=1
  const q = new URLSearchParams(location.search);
  if (q.get('pagina')) S.pagina = q.get('pagina');
  if (q.get('mes') && MESES.includes(q.get('mes'))) S.mes = q.get('mes');
  if (q.get('diretoria')) S.diretoria = q.get('diretoria');
  if (q.get('area')) S.area = q.get('area');
  if (q.get('aba')) S.docAba = +q.get('aba');
  if (q.get('tag')) S.tagA = q.get('tag');
  if (q.get('cross')) { const [t, v, g] = q.get('cross').split(':'); S.cross = { tipo: t, valor: v, grupo: g || null }; }
  if (q.get('etiquetas')) { document.body.classList.add('etiquetas'); document.getElementById('chkEtiquetas').checked = true; }
  if (q.get('rodape') === '0') document.querySelector('.rodape details').open = false;
  notas();
  if (q.get('notas')) document.getElementById('notas').classList.add('aberto');
  render();
})();
