// Tanques e Vasos: saldo das OCs + cartões (adicional, prazo, horas, PAS) + serviços do fechamento (Deneb)
// + custo por fechamento (Deneb) + termos das justificativas (Deneb; A = barras, B = nuvem).
(function () {
  const { D, E, F, contrato, itensTV, resumoTV, topo, paineis, variacoes, dicaEm, esc, svgEl, barraConsumo, noPeriodo, fechInfo } = window.M;
  if (E.v !== 'A' && E.v !== 'B') E.v = 'A';
  const S = { termo: null, ordem: 'adic', rolagem: 0 };   // sinais internos do Deneb (zeram se a view for recriada)
  const COR = { marca: 'var(--brand-primary)', crit: 'var(--status-critico)', critT: 'var(--status-critico-texto)', ok: 'var(--status-ok)', okT: 'var(--status-ok-texto)',
    pri: 'var(--text-primary)', sec: 'var(--text-secondary)', ctx: 'var(--contexto)', trilho: 'var(--border-subtle)', tit: 'var(--text-title)' };
  const perRot = () => E.fech === 'ano' ? 'no ano' : 'em ' + E.fech;
  const novoSvg = (id) => { const box = document.getElementById(id); box.innerHTML = ''; const W = box.clientWidth, H = box.clientHeight;
    const svg = svgEl('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}` }); box.appendChild(svg); return { svg, W, H }; };
  const txt = (svg, x, y, t, o) => svg.appendChild(svgEl('text', Object.assign({ x, y, 'font-size': 16, fill: COR.pri }, o || {}), t));

  // ---------------- faixa ----------------
  function faixa() {
    const r = resumoTV(itensTV());
    const vazio = !r.n;
    document.getElementById('faixa').innerHTML = `
      <div class="cartao" style="width:440px;height:118px;padding:10px 16px"><div class="rot">Saldo das OCs</div><div id="g-saldo" style="height:72px"></div></div>
      <div class="cartao" style="width:300px;height:118px">
        <div class="rot">Adicional ${perRot()}</div>
        ${vazio ? '<div class="det" style="margin-top:12px">Nenhum serviço lançado</div>' : `
        <div class="num ${r.adic > 0 ? 'st-critico' : ''}" style="font-size:36px">${r.adic > 0 ? '<span class="ico" style="font-size:24px">▲</span> ' : ''}${F.rs(r.adic)}</div>
        <div class="det">${r.acima} de ${r.n} serviços acima do previsto · líquido real − previsto ${r.liq >= 0 ? '+' : ''}${F.rs(r.liq)}</div>`}
      </div>
      <div class="cartao" style="width:260px;height:118px">
        <div class="rot">Prazo (término)</div>
        ${vazio ? '<div class="det" style="margin-top:12px">Nenhum serviço lançado</div>' : `
        <div class="num ${r.atras ? 'st-critico' : 'st-ok'}" style="font-size:36px"><span class="ico" style="font-size:24px">${r.atras ? '▲' : '✓'}</span> ${r.atras} <small>de ${r.n}</small></div>
        <div class="det">${r.atras ? `com atraso · maior ${F.dias(r.pior.dias)}` : 'nenhum terminou depois do previsto'}</div>`}
      </div>
      <div class="cartao" style="width:300px;height:118px">
        <div class="rot">Impacto em horas</div>
        ${vazio ? '<div class="det" style="margin-top:12px">Nenhum serviço lançado</div>' : `
        <div style="display:flex;gap:24px;margin-top:4px">
          <div><div class="num" style="font-size:30px">${F.h(r.hAlu)}</div><div class="det" style="margin-top:0">EmpresaX</div></div>
          <div><div class="num" style="font-size:30px">${F.h(r.hMon)}</div><div class="det" style="margin-top:0">Contratada-A</div></div>
        </div><div class="det" style="margin-top:0">negativo = ganho de horas</div>`}
      </div>
      <div class="cartao reservado" style="flex:1;height:118px">
        <div class="rot">PAS</div>
        <div class="det" style="margin-top:8px">Aguardando lançamento (aba Medição, coluna PAS). Sem meta (A7).</div>
      </div>`;
    // saldo: mesmo componente da Visão geral
    const box = document.getElementById('g-saldo'), W = box.clientWidth, svg = svgEl('svg', { width: W, height: 72 });
    box.appendChild(svg);
    ['TV-MON', 'TV-FER'].forEach((id, k) => {
      const c = contrato(id), y = 14 + k * 34;
      txt(svg, 0, y + 10, c.fornecedor, { 'font-size': 14, fill: COR.sec });
      barraConsumo(svg, 80, y - 2, 140, 14, c);
      txt(svg, 230, y + 11, F.pct(c.consumo), { 'font-size': 16 });
      txt(svg, W - 2, y + 11, 'saldo ' + F.rsMi(c.saldo), { 'font-size': 16, 'font-weight': 'bold', 'text-anchor': 'end' });
      const alvo = svgEl('rect', { x: 0, y: y - 8, width: W, height: 30, fill: 'transparent' }); svg.appendChild(alvo);
      dicaEm(alvo, `<b>${esc(c.rotulo)}</b><br>OC ${F.rsMi(c.oc, 2)} · medido acumulado ${F.rsMi(c.acum, 2)} (${F.pct(c.consumo)})<br>Vigência decorrida: ${F.pct(c.vig)} (traço)`);
    });
  }

  // ---------------- serviços do fechamento ----------------
  const ORDENS = { adic: (a, b) => b.adic - a.adic || b.dias - a.dias, dias: (a, b) => b.dias - a.dias, alu: (a, b) => b.hAlu - a.hAlu };
  function itens() {
    const lista = itensTV().slice().sort(ORDENS[S.ordem]);
    document.getElementById('t-itens').textContent = 'Serviços ' + (E.fech === 'ano' ? 'do ano' : 'do fechamento') + (E.area !== 'todas' ? ' · ' + E.area : '');
    document.getElementById('s-itens').innerHTML = `Barra = real · traço = previsto · <span class="st-critico">vermelho = acima do previsto</span> · ▲ atraso ▼ antecipação · horas: − = ganho · mouse: datas e justificativa`;
    const { svg, W, H } = novoSvg('g-itens');
    if (!lista.length) {
      txt(svg, W / 2, H / 2 - 10, `Nenhum serviço de Tanques e Vasos lançado ${perRot()}`, { 'text-anchor': 'middle', fill: COR.sec });
      txt(svg, W / 2, H / 2 + 14, 'A contratada lança na aba "Tanques e Vasos" da planilha de fechamento.', { 'text-anchor': 'middle', fill: COR.sec, 'font-size': 14 });
      return;
    }
    const X = { tag: 4, serv: 160, barra: 312, barraW: 210, adic: 622, tc: 686, th: 30, tl: 806, mon: 900, alu: W - 6 };
    const hdrY = 20, top = 34, rh = 32, cabem = Math.floor((H - top - 22) / rh);
    const maxC = Math.max(...lista.map(i => Math.max(i.real, i.prev)));
    const maxD = Math.max(1, ...lista.map(i => Math.abs(i.dias)));
    const hdr = (x, t, anchor, ord) => {
      const e = svgEl('text', { x, y: hdrY, 'font-size': 14, fill: ord && S.ordem === ord ? COR.marca : COR.sec, 'text-anchor': anchor || 'start', 'font-weight': ord && S.ordem === ord ? 'bold' : null, class: ord ? 'cab-ord' : null },
        t + (ord ? (S.ordem === ord ? ' ▼' : ' ↕') : ''));
      if (ord) e.addEventListener('click', () => { S.ordem = ord; S.rolagem = 0; itens(); });
      svg.appendChild(e);
    };
    hdr(X.tag, 'Tag'); hdr(X.serv, 'Serviço'); hdr(X.barra, 'Custo real × previsto');
    hdr(X.adic, 'Adicional', 'end', 'adic'); hdr(X.tl, 'Término', 'end', 'dias');
    hdr(X.mon, 'Contratada-A (h)', 'end'); hdr(X.alu, 'EmpresaX (h)', 'end', 'alu');
    svg.appendChild(svgEl('line', { x1: 0, x2: W, y1: top - 6, y2: top - 6, stroke: COR.trilho }));
    const ini = Math.min(S.rolagem, Math.max(0, lista.length - cabem));
    const vis = lista.slice(ini, ini + cabem);
    const g = svgEl('g', {}); svg.appendChild(g);
    vis.forEach((i, k) => {
      const y = top + k * rh, cy = y + rh / 2;
      const apagado = S.termo && !i.termos.includes(S.termo);
      const linha = svgEl('g', { class: 'linha-item', opacity: apagado ? 0.3 : 1 });
      linha.appendChild(svgEl('rect', { x: 0, y: y + 1, width: W, height: rh - 2, fill: S.termo && !apagado ? '#EAF2F8' : 'transparent', class: 'fundo-linha', rx: 3 }));
      linha.appendChild(svgEl('text', { x: X.tag, y: cy + 5, 'font-size': 16, fill: COR.pri }, i.tag));
      linha.appendChild(svgEl('text', { x: X.serv, y: cy + 5, 'font-size': 14, fill: COR.sec },
        (i.servico === 'Serviço de caldeiraria' ? 'Caldeiraria' : i.servico) + (i.tipo === 'ADICIONAL' ? ' · adicional' : '')));
      // custo: trilho não; barra real (marca até o previsto, vermelho no excesso) + traço previsto
      const sx = v => X.barraW * v / maxC, base = Math.min(i.real, i.prev);
      linha.appendChild(svgEl('rect', { x: X.barra, y: cy - 7, width: Math.max(1, sx(base)), height: 14, fill: COR.marca, rx: 1 }));
      if (i.real > i.prev) linha.appendChild(svgEl('rect', { x: X.barra + sx(i.prev), y: cy - 7, width: sx(i.real - i.prev), height: 14, fill: COR.crit }));
      linha.appendChild(svgEl('line', { x1: X.barra + sx(i.prev), x2: X.barra + sx(i.prev), y1: cy - 11, y2: cy + 11, stroke: COR.pri, 'stroke-width': 2 }));
      linha.appendChild(svgEl('text', { x: X.adic, y: cy + 5, 'font-size': 16, 'text-anchor': 'end', fill: i.adic > 0 ? COR.critT : COR.sec }, i.adic > 0 ? '+' + F.rs(i.adic) : '—'));
      // término: barra divergente a partir do zero + rótulo com ícone
      const w = X.th * Math.abs(i.dias) / maxD;
      linha.appendChild(svgEl('line', { x1: X.tc, x2: X.tc, y1: cy - 10, y2: cy + 10, stroke: COR.ctx }));
      if (i.dias) linha.appendChild(svgEl('rect', { x: i.dias > 0 ? X.tc : X.tc - w, y: cy - 6, width: Math.max(2, w), height: 12, fill: i.dias > 0 ? COR.crit : COR.ok, rx: 1 }));
      linha.appendChild(svgEl('text', { x: X.tl, y: cy + 5, 'font-size': 16, 'text-anchor': 'end', fill: i.dias > 0 ? COR.critT : i.dias < 0 ? COR.okT : COR.sec },
        (i.dias > 0 ? '▲ ' : i.dias < 0 ? '▼ ' : '') + F.dias(i.dias)));
      linha.appendChild(svgEl('text', { x: X.mon, y: cy + 5, 'font-size': 16, 'text-anchor': 'end', fill: i.hMon ? COR.pri : COR.sec }, i.hMon ? F.h(i.hMon) : '0 h'));
      linha.appendChild(svgEl('text', { x: X.alu, y: cy + 5, 'font-size': 16, 'text-anchor': 'end', fill: i.hAlu ? COR.pri : COR.sec }, i.hAlu ? F.h(i.hAlu) : '0 h'));
      dicaEm(linha, () => `<b>${esc(i.tag)}</b> · ${esc(i.area || '')} · ${esc(i.servico)} (${esc(i.tipo)}) · fechamento ${i.fech}<br>
        Custo previsto ${F.rs(i.prev)} · real ${F.rs(i.real)} · adicional ${F.rs(i.adic)}<br>
        Início realizado ${F.data(i.iniReal)} · término previsto ${F.data(i.termPrev)} · realizado ${F.data(i.termReal)} (${F.dias(i.dias)})<br>
        Impacto: Contratada-A ${F.h(i.hMon)} · EmpresaX ${F.h(i.hAlu)}<br>
        <span style="color:var(--text-secondary)">${esc(i.just.length > 380 ? i.just.slice(0, 380) + '…' : i.just || 'sem justificativa')}</span>`);
      g.appendChild(linha);
    });
    // rodapé da lista: posição da rolagem + total
    const fim = H - 6;
    txt(svg, 0, fim, lista.length > cabem ? `Linhas ${ini + 1}–${ini + vis.length} de ${lista.length} · role com a roda do mouse` : `${lista.length} serviços`, { 'font-size': 14, fill: COR.sec });
    if (S.termo) {
      const n = lista.filter(i => i.termos.includes(S.termo)).length;
      const t = svgEl('text', { x: W, y: fim, 'font-size': 14, fill: COR.marca, 'text-anchor': 'end', class: 'clicavel' }, `Destacando "${S.termo}" (${n} serviços) · limpar ✕`);
      t.addEventListener('click', () => { S.termo = null; itens(); termos(); }); svg.appendChild(t);
    }
    svg.onwheel = (e) => { if (lista.length <= cabem) return; e.preventDefault();
      S.rolagem = Math.max(0, Math.min(lista.length - cabem, ini + Math.sign(e.deltaY) * 3)); itens(); };
  }

  // ---------------- custo por fechamento ----------------
  function mensal() {
    const fs = M.fechs.filter(f => f >= '2026-03');   // a partir do início da vigência TV (01/03/2026)
    const dados = fs.map(f => {
      const it = D.tv.filter(i => i.fech === f && (E.area === 'todas' || i.area === E.area));
      return { f, n: it.length, prev: it.reduce((s, i) => s + i.prev, 0), real: it.reduce((s, i) => s + i.real, 0) };
    });
    document.getElementById('s-mensal').innerHTML = 'R$ Mi · mesmo código da lista · selecionado em destaque';
    const { svg, W, H } = novoSvg('g-mensal');
    const L = 44, B = H - 24, T = 22, maxV = Math.max(...dados.map(d => Math.max(d.real, d.prev))) * 1.05;
    const y = v => B - (B - T) * v / maxV, bw = (W - L) / dados.length;
    [0, 1, 2, 3, 4].map(k => k * 1e6).filter(v => v <= maxV).forEach(v => {
      svg.appendChild(svgEl('line', { x1: L, x2: W, y1: y(v), y2: y(v), stroke: COR.trilho }));
      txt(svg, L - 6, y(v) + 5, F.num(v / 1e6), { 'font-size': 14, fill: COR.sec, 'text-anchor': 'end' });
    });
    dados.forEach((d, k) => {
      const x = L + k * bw + bw * 0.2, w = bw * 0.6, sel = noPeriodo(d.f);
      if (sel && E.fech !== 'ano') svg.appendChild(svgEl('rect', { x: L + k * bw + 2, y: T - 14, width: bw - 4, height: B - T + 36, fill: '#EAF2F8', rx: 4 }));
      const g = svgEl('g', {});
      if (d.n) {
        const base = Math.min(d.real, d.prev);
        g.appendChild(svgEl('rect', { x, y: y(base), width: w, height: B - y(base), fill: COR.marca }));
        if (d.real > d.prev) g.appendChild(svgEl('rect', { x, y: y(d.real), width: w, height: y(d.prev) - y(d.real), fill: COR.crit }));
        g.appendChild(svgEl('line', { x1: x - 4, x2: x + w + 4, y1: y(d.prev), y2: y(d.prev), stroke: COR.pri, 'stroke-width': 2 }));
      } else {
        g.appendChild(svgEl('line', { x1: x, x2: x + w, y1: B, y2: B, stroke: 'var(--status-atencao)', 'stroke-width': 3 }));
      }
      g.appendChild(svgEl('text', { x: x + w / 2, y: B + 18, 'font-size': 14, 'text-anchor': 'middle', fill: sel ? COR.pri : COR.sec, 'font-weight': sel && E.fech !== 'ano' ? 'bold' : null }, F.mes(d.f)));
      svg.appendChild(g);
      const alvo = svgEl('rect', { x: L + k * bw, y: T - 10, width: bw, height: B - T + 30, fill: 'transparent' }); svg.appendChild(alvo);
      dicaEm(alvo, d.n ? `<b>Fechamento ${d.f}</b> (${F.data(fechInfo(d.f).ini)} a ${F.data(fechInfo(d.f).fim)})<br>${d.n} serviços · real ${F.rs(d.real)} · previsto ${F.rs(d.prev)}<br>real − previsto: ${d.real - d.prev >= 0 ? '+' : ''}${F.rs(d.real - d.prev)}`
        : `<b>Fechamento ${d.f}</b><br><span class="st-atencao">! sem serviços lançados</span>`);
    });
  }

  // ---------------- termos das justificativas ----------------
  function contagem() {
    const c = {};
    itensTV().forEach(i => i.termos.forEach(t => { c[t] = (c[t] || 0) + 1; }));
    return Object.entries(c).map(([termo, n]) => ({ termo, n })).sort((a, b) => b.n - a.n || a.termo.localeCompare(b.termo));
  }
  function termos() {
    const lista = contagem(), nItens = itensTV().filter(i => i.just).length;
    document.getElementById('s-termos').innerHTML = E.v === 'A'
      ? `Nº de serviços que citam cada termo (de ${nItens} com justificativa) · clique para destacar na lista`
      : `Tamanho = nº de serviços que citam (de ${nItens} com justificativa) · clique para destacar na lista`;
    const { svg, W, H } = novoSvg('g-termos');
    if (!lista.length) { txt(svg, W / 2, H / 2, `Nenhuma justificativa ${perRot()}`, { 'text-anchor': 'middle', fill: COR.sec }); return; }
    const clicar = (t) => { S.termo = S.termo === t ? null : t; itens(); termos(); };
    if (E.v === 'A') {
      const top = lista.slice(0, Math.min(10, Math.floor(H / 30))), rh = Math.min(30, H / top.length), L = 130, maxN = top[0].n;
      top.forEach((d, k) => {
        const y = k * rh, sel = S.termo === d.termo, apagado = S.termo && !sel;
        const g = svgEl('g', { class: 'termo clicavel', role: 'button', 'aria-pressed': String(sel) });
        g.appendChild(svgEl('rect', { x: 0, y, width: W, height: rh, fill: 'transparent' }));
        g.appendChild(svgEl('text', { x: L - 10, y: y + rh / 2 + 5, 'font-size': 16, 'text-anchor': 'end', fill: apagado ? COR.sec : COR.pri, 'font-weight': sel ? 'bold' : null }, d.termo));
        const w = (W - L - 40) * d.n / maxN;
        g.appendChild(svgEl('rect', { x: L, y: y + rh * 0.18, width: w, height: rh * 0.64, fill: apagado ? COR.ctx : COR.marca, class: 'barra-termo', rx: 2 }));
        g.appendChild(svgEl('text', { x: L + w + 6, y: y + rh / 2 + 5, 'font-size': 14, fill: COR.pri }, d.n));
        g.addEventListener('click', () => clicar(d.termo));
        dicaEm(g, `<b>${esc(d.termo)}</b>: citado em ${d.n} serviço(s) ${perRot()}<br>Clique para destacar na lista (2º clique limpa)`);
        svg.appendChild(g);
      });
    } else {
      nuvem(svg, W, H, lista.slice(0, 30), clicar);
    }
  }
  // Nuvem: layout em espiral (o Deneb usa o transform "wordcloud" do Vega, mesmo princípio).
  function nuvem(svg, W, H, lista, clicar) {
    const ctx = document.createElement('canvas').getContext('2d');
    const maxN = lista[0].n, minN = lista[lista.length - 1].n;
    const tam = n => maxN === minN ? 24 : 14 + 26 * Math.sqrt((n - minN) / (maxN - minN));
    const caixas = [];
    lista.forEach((d, k) => {
      const fs = tam(d.n); ctx.font = `bold ${fs}px Arial`;
      const w = ctx.measureText(d.termo).width + 6, h = fs * 1.05;
      for (let t = 0; t < 2000; t += 1) {
        const a = 0.35 * t, r = 2.2 * a;
        const x = W / 2 + r * Math.cos(a) * 1.6 - w / 2, y = H / 2 + r * Math.sin(a) - h / 2;
        if (x < 0 || y < 0 || x + w > W || y + h > H) continue;
        if (caixas.some(c => x < c.x + c.w && x + w > c.x && y < c.y + c.h && y + h > c.y)) continue;
        caixas.push({ x, y, w, h });
        const sel = S.termo === d.termo, apagado = S.termo && !sel;
        const e = svgEl('text', { x: x + w / 2, y: y + h * 0.82, 'font-size': fs, 'font-weight': 'bold', 'text-anchor': 'middle', class: 'clicavel',
          fill: apagado ? COR.ctx : k < 5 ? COR.marca : COR.pri, 'text-decoration': sel ? 'underline' : null }, d.termo);
        e.addEventListener('click', () => clicar(d.termo));
        dicaEm(e, `<b>${esc(d.termo)}</b>: citado em ${d.n} serviço(s) ${perRot()}`);
        svg.appendChild(e);
        break;
      }
    });
  }

  function meta_() {
    document.getElementById('meta').innerHTML = `<span>Fonte: Fechamento Mensal (cópia local) · aba Tanques e Vasos (Hist_Execucao) + Programacao + Hist_Medicao</span>
      <span>Variação em dias = término realizado − término previsto (início previsto não existe na carga inicial)</span><span>Gerado em ${D.gerado}</span>`;
  }
  function tudo() { S.rolagem = 0; faixa(); itens(); mensal(); termos(); meta_(); }
  topo('tv', 'Tanques e Vasos', { area: true, aoMudar: () => { S.termo = null; tudo(); }, aoLimpar: () => { S.termo = null; S.ordem = 'adic'; } });
  paineis(); variacoes(termos);
  document.addEventListener('DOMContentLoaded', tudo);
})();
