// Esqueleto das frentes sem dados de execução (TT, HJ, SOI). Mesma anatomia de Tanques e Vasos.
// Real: saldo/consumo das OCs (Hist_Medicao), objetivo de tubos (Metas), fechamentos. Execução: estado vazio honesto.
(function () {
  const { D, E, F, contrato, topo, paineis, dicaEm, esc, svgEl, barraConsumo, noPeriodo, link, PAGINAS } = window.M;
  const qs = new URLSearchParams(location.search);
  const fid = ['tt', 'hj', 'soi'].includes(qs.get('frente')) ? qs.get('frente') : 'tt';
  const meta = D.metas.find(m => m.contrato === 'TT-MON' && m.indicador === 'Tubos trocados');
  const COR = { marca: 'var(--brand-primary)', pri: 'var(--text-primary)', sec: 'var(--text-secondary)', trilho: 'var(--border-subtle)', ctx: 'var(--contexto)' };
  const FR = {
    tt: { nome: 'Troca de tubos', contratos: ['TT-MON', 'TT-FER'], aba: 'Troca de Tubos', dados: D.tt,
      kpi: [{ rot: 'Tubos trocados', txt: `aguardando 1º lançamento · objetivo ${F.num(meta ? meta.meta : 0)}/mês (TT-MON)` }],
      principal: { t: 'Tubos trocados por fechamento × objetivo', s: `Barras = tubos trocados (und, TT-MON) · linha = objetivo ${F.num(meta ? meta.meta : 0)}/mês (Metas, informado em 29/11/2026)`, y: [0, 1500], ref: meta ? meta.meta : null, ticks: [0, 500, 1000, 1500] },
      segundo: { t: 'Tubos por tag, agrupados por área', s: 'Barras horizontais ordenadas · sem objetivo por tag (A1)', tipo: 'barrasH' } },
    hj: { nome: 'Hidrojato', contratos: ['HJ-MON', 'HJ-FER'], aba: 'Hidrojato', dados: D.hj,
      kpi: [{ rot: 'Horas trabalhadas', txt: 'aguardando 1º lançamento · HH e h-máquina (RDO)' },
        { rot: 'Disponibilidade', txt: 'trabalhadas ÷ disponíveis, por equipamento · aguardando' }],
      principal: { t: 'Horas trabalhadas por fechamento', s: 'Pequenos múltiplos com o mesmo eixo: HH (Contratada-A) acima, horas-máquina (CONTRATADA-B) abaixo · não se somam', multiplos: ['HH · Contratada-A', 'h-máquina · CONTRATADA-B'] },
      segundo: { t: 'Disponibilidade por equipamento', s: 'Barra 0–100% = trabalhadas ÷ disponíveis no fechamento · sem meta informada', tipo: 'pct' } },
    soi: { nome: 'SOI', contratos: ['SOI-MON'], aba: 'SOI', dados: D.soi, semPAS: true,
      kpi: [{ rot: 'HH realizadas', txt: 'aguardando 1º lançamento' }, { rot: 'Saldo em HH', txt: 'precisa das HH contratadas (pergunta A3)' }],
      principal: { t: 'HH realizadas por fechamento', s: 'Barras = HH realizadas no fechamento (SOI-MON)' },
      segundo: { t: 'Saldo em HH', s: 'Barra = HH realizadas acumuladas ÷ HH contratadas · traço = vigência decorrida', tipo: 'saldoHH' } },
  }[fid];

  // barra de troca de frente (moldura do protótipo)
  ['tt', 'hj', 'soi'].forEach(f => { const a = document.getElementById('ir-' + f); a.href = link(PAGINAS.find(p => p.id === f));
    if (f === fid) a.style.cssText = 'background:var(--brand-primary);color:#fff;border-color:var(--brand-primary)'; });

  const txt = (svg, x, y, t, o) => svg.appendChild(svgEl('text', Object.assign({ x, y, 'font-size': 16, fill: COR.pri }, o || {}), t));
  const novoSvg = (id) => { const box = document.getElementById(id); box.innerHTML = ''; const W = box.clientWidth, H = box.clientHeight;
    const svg = svgEl('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}` }); box.appendChild(svg); return { svg, W, H }; };
  // Estado vazio desenhado no próprio visual (a spec Deneb faz o mesmo quando o dataset vem vazio)
  function aviso(svg, cx, cy, linha1, linha2) {
    const w = Math.max(linha1.length, (linha2 || '').length) * 8.2 + 40;
    svg.appendChild(svgEl('rect', { x: cx - w / 2, y: cy - 34, width: w, height: linha2 ? 64 : 44, rx: 6, fill: '#fff', stroke: '#B8C7D2', 'stroke-dasharray': '4 3' }));
    txt(svg, cx, cy - 8, linha1, { 'text-anchor': 'middle', 'font-weight': 'bold' });
    if (linha2) txt(svg, cx, cy + 16, linha2, { 'text-anchor': 'middle', 'font-size': 14, fill: COR.sec });
  }
  const fsEixo = M.fechs.filter(f => f >= '2026-03');

  function faixa() {
    const cards = FR.kpi.map(k => `<div class="cartao reservado" style="width:${FR.kpi.length > 1 ? 260 : 360}px;height:118px">
        <div class="rot">${k.rot}</div><div class="vazio-num">—</div><div class="det">${k.txt}</div></div>`).join('');
    document.getElementById('faixa').innerHTML = `
      <div class="cartao" style="width:440px;height:118px;padding:10px 16px"><div class="rot">Saldo das OCs</div><div id="g-saldo" style="height:72px"></div></div>
      ${cards}
      <div class="cartao reservado" style="width:260px;height:118px"><div class="rot">Prazo (variação em dias)</div><div class="vazio-num">—</div>
        <div class="det">depende do que tem data prevista nesta frente (pergunta A2)</div></div>
      <div class="cartao ${FR.semPAS ? '' : 'reservado'}" style="flex:1;height:118px"><div class="rot">PAS</div>
        <div class="det" style="margin-top:10px">${FR.semPAS ? 'O SOI não tem PAS.' : 'Aguardando lançamento (aba Medição). Sem meta (A7).'}</div></div>`;
    const box = document.getElementById('g-saldo'), W = box.clientWidth, svg = svgEl('svg', { width: W, height: 72 });
    box.appendChild(svg);
    FR.contratos.forEach((id, k) => {
      const c = contrato(id), y = (FR.contratos.length === 1 ? 30 : 14 + k * 34);
      txt(svg, 0, y + 10, c.fornecedor, { 'font-size': 14, fill: COR.sec });
      barraConsumo(svg, 80, y - 2, 140, 14, c);
      txt(svg, 230, y + 11, F.pct(c.consumo));
      txt(svg, W - 2, y + 11, 'saldo ' + F.rsMi(c.saldo), { 'font-weight': 'bold', 'text-anchor': 'end' });
      const alvo = svgEl('rect', { x: 0, y: y - 8, width: W, height: 30, fill: 'transparent' }); svg.appendChild(alvo);
      dicaEm(alvo, `<b>${esc(c.rotulo)}</b><br>OC ${F.rsMi(c.oc, 2)} · medido acumulado ${F.rsMi(c.acum, 2)} (${F.pct(c.consumo)})<br>Vigência decorrida: ${F.pct(c.vig)} (traço)`);
    });
  }

  function eixoMeses(svg, L, R, B, destacar) {
    const bw = (R - L) / fsEixo.length;
    fsEixo.forEach((f, k) => {
      const sel = noPeriodo(f) && E.fech !== 'ano';
      if (sel && destacar) svg.appendChild(svgEl('rect', { x: L + k * bw + 2, y: destacar.top, width: bw - 4, height: B - destacar.top + 22, fill: '#EAF2F8', rx: 4 }));
      txt(svg, L + k * bw + bw / 2, B + 18, F.mes(f), { 'font-size': 14, 'text-anchor': 'middle', fill: sel ? COR.pri : COR.sec, 'font-weight': sel ? 'bold' : null });
    });
    svg.appendChild(svgEl('line', { x1: L, x2: R, y1: B, y2: B, stroke: COR.ctx }));
  }

  function principal() {
    const P = FR.principal;
    document.getElementById('t-principal').textContent = P.t;
    document.getElementById('s-principal').textContent = P.s;
    const { svg, W, H } = novoSvg('g-principal');
    const L = 56, R = W - 8;
    if (P.multiplos) {
      const h = (H - 40) / 2;
      P.multiplos.forEach((m, k) => {
        const T = 10 + k * (h + 10), B = T + h - 24;
        txt(svg, L, T + 14, m, { 'font-size': 14, fill: COR.sec, 'font-weight': 'bold' });
        eixoMeses(svg, L, R, B, { top: T + 22 });
        aviso(svg, (L + R) / 2, (T + B) / 2 + 14, 'Aguardando o primeiro fechamento', k === 0 ? `A contratada lança na aba "${FR.aba}" (fonte: RDO).` : null);
      });
      return;
    } else {
      const T = 16, B = H - 28;
      if (P.y) {
        const y = v => B - (B - T) * (v - P.y[0]) / (P.y[1] - P.y[0]);
        eixoMeses(svg, L, R, B, { top: T });
        P.ticks.forEach(v => { svg.appendChild(svgEl('line', { x1: L, x2: R, y1: y(v), y2: y(v), stroke: COR.trilho }));
          txt(svg, L - 8, y(v) + 5, F.num(v), { 'font-size': 14, fill: COR.sec, 'text-anchor': 'end' }); });
        if (P.ref) {
          svg.appendChild(svgEl('line', { x1: L, x2: R, y1: y(P.ref), y2: y(P.ref), stroke: COR.pri, 'stroke-width': 2, 'stroke-dasharray': '6 4' }));
          txt(svg, R, y(P.ref) - 8, `objetivo ${F.num(P.ref)}`, { 'text-anchor': 'end', 'font-size': 14, 'font-weight': 'bold' });
        }
      } else eixoMeses(svg, L, R, B, { top: T });
    }
    aviso(svg, W / 2, H / 2, 'Aguardando o primeiro fechamento', `A contratada lança na aba "${FR.aba}" da planilha de fechamento.`);
  }

  function segundo() {
    const P = FR.segundo;
    document.getElementById('t-segundo').textContent = P.t;
    document.getElementById('s-segundo').textContent = P.s;
    const { svg, W, H } = novoSvg('g-segundo');
    if (P.tipo === 'pct') {   // trilhos 0–100% sem valores
      [0, 0.5, 1].forEach(v => txt(svg, 150 + (W - 170) * v, H - 6, F.pct(v, 0), { 'font-size': 14, fill: COR.sec, 'text-anchor': 'middle' }));
    }
    if (P.tipo === 'saldoHH') {
      const c = contrato('SOI-MON');
      svg.appendChild(svgEl('rect', { x: 0, y: 40, width: W - 10, height: 22, fill: COR.trilho, rx: 2 }));
      const xv = (W - 10) * c.vig;
      svg.appendChild(svgEl('line', { x1: xv, x2: xv, y1: 34, y2: 68, stroke: COR.pri, 'stroke-width': 2 }));
      txt(svg, xv + 6, 30, `vigência decorrida ${F.pct(c.vig)}`, { 'font-size': 14, fill: COR.sec });
      aviso(svg, W / 2, H / 2 + 34, 'HH contratadas a confirmar (A3)', 'Sem elas não há saldo em HH; o saldo em R$ está no topo.');
      return;
    }
    aviso(svg, W / 2, H / 2, 'Aguardando o primeiro fechamento', P.tipo === 'pct' ? 'Fonte: RDO (horas trabalhadas e disponíveis)' : 'Uma linha por tag; cada tag pertence a uma área.');
  }

  function termos() {
    const { svg, W, H } = novoSvg('g-termos');
    aviso(svg, W / 2, H / 2, 'Sem justificativas lançadas', 'Aparecem quando houver desvio com motivo no fechamento.');
  }

  function meta_() {
    document.getElementById('meta').innerHTML = `<span>Fonte: Fechamento Mensal (cópia local) · aba ${FR.aba} vazia · saldo: Hist_Medicao (medição até ${D.ultimoMed})</span><span>Gerado em ${D.gerado}</span>`;
  }
  function tudo() { faixa(); principal(); segundo(); termos(); meta_(); }
  topo(fid, FR.nome, { aoMudar: tudo });
  paineis();
  document.addEventListener('DOMContentLoaded', tudo);
})();
