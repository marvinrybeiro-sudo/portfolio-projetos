// Visão geral: faixa de KPIs (nativos) + painel de contratos (Deneb). Variação A = linhas; B = cartões por frente.
(function () {
  const { D, E, F, contrato, itensTV, resumoTV, topo, paineis, variacoes, dicaEm, esc, svgEl, barraConsumo, miniMedicao, link, PAGINAS, rotuloPeriodo, ultimoComLanc, noPeriodo } = window.M;
  const FRENTES = [
    { id: 'tv', nome: 'Tanques e Vasos', contratos: ['TV-MON', 'TV-FER'] },
    { id: 'tt', nome: 'Troca de tubos', contratos: ['TT-MON', 'TT-FER'] },
    { id: 'hj', nome: 'Hidrojato', contratos: ['HJ-MON', 'HJ-FER'] },
    { id: 'soi', nome: 'SOI', contratos: ['SOI-MON'] },
  ];
  const ALVO = Object.fromEntries(PAGINAS.map(p => [p.id, p]));
  const irPara = (fid) => { location.href = link(ALVO[fid]); };
  const maxMed = Math.max(...D.medicao.map(m => m.valor || 0));
  const meta = D.metas.find(m => m.contrato === 'TT-MON' && m.indicador === 'Tubos trocados');

  // Indicador próprio de cada contrato no período (texto curto, 2 linhas). Vazio = diz o que falta.
  function execucao(id) {
    const r = resumoTV(itensTV());
    switch (id) {
      case 'TV-MON':
        if (!r.n) return [{ t: 'nenhum serviço no período', c: 'sec' }, { t: '', c: 'sec' }];
        return [{ t: `${r.n} serviços · ${r.atras ? '▲ ' + r.atras + ' com atraso' : 'nenhum atraso'}`, c: r.atras ? 'crit' : 'ok',
          partes: [{ t: `${r.n} serviços · `, c: 'pri' }, { t: r.atras ? `▲ ${r.atras} com atraso` : '✓ nenhum atraso', c: r.atras ? 'crit' : 'ok' }] },
          { t: r.adic > 0 ? `▲ adicional ${F.rs(r.adic)}` : 'adicional R$ 0', c: r.adic > 0 ? 'crit' : 'sec' }];
      case 'TT-MON': return [{ t: 'tubos: aguardando 1º lançamento', c: 'sec' }, { t: `objetivo ${F.num(meta ? meta.meta : 0)}/mês`, c: 'sec' }];
      case 'HJ-MON': return [{ t: 'HH: aguardando 1º lançamento', c: 'sec' }, { t: 'fonte: RDO', c: 'sec' }];
      case 'HJ-FER': return [{ t: 'disponibilidade: aguardando', c: 'sec' }, { t: '1º lançamento (RDO)', c: 'sec' }];
      case 'SOI-MON': return [{ t: 'HH: aguardando 1º lançamento', c: 'sec' }, { t: 'HH contratadas: A3', c: 'sec' }];
      default: return [{ t: 'prazo: aguarda programação', c: 'sec' }, { t: '(pergunta A2)', c: 'sec' }];
    }
  }
  const COR = { crit: 'var(--status-critico-texto)', ok: 'var(--status-ok-texto)', sec: 'var(--text-secondary)', aten: 'var(--status-atencao-texto)', pri: 'var(--text-primary)' };

  function faixa() {
    const cs = D.contratos.map(c => contrato(c.id));
    const oc = cs.reduce((s, c) => s + c.oc, 0), saldo = cs.reduce((s, c) => s + c.saldo, 0);
    const lanc = cs.filter(c => c.lancado).length, med = cs.reduce((s, c) => s + c.medPer, 0);
    const r = resumoTV(itensTV());
    const perRot = E.fech === 'ano' ? 'no ano' : 'em ' + E.fech;
        // Destaques nomeiam a exceção (qual tag); as contagens ficam na tabela -> sem repetir número.
    const itens = itensTV(), destaques = [];
    const maiorAd = [...itens].sort((x, y) => y.adic - x.adic)[0];
    if (itens.length) destaques.push(maiorAd.adic > 0
      ? `<span class="st-critico"><span class="ico">▲</span></span>Maior adicional TV: <b>${esc(maiorAd.tag)}</b> (+${F.rs(maiorAd.adic)})`
      : `<span class="st-ok"><span class="ico">✓</span></span>TV: nenhum serviço acima do custo previsto`);
    if (itens.length) destaques.push(r.atras
      ? `<span class="st-critico"><span class="ico">▲</span></span>Maior atraso TV: <b>${esc(r.pior.tag)}</b> (${F.dias(r.pior.dias)} no término)`
      : `<span class="st-ok"><span class="ico">✓</span></span>TV: nenhum serviço terminou depois do previsto`);
    destaques.push(`<span class="st-atencao"><span class="ico">!</span></span>Sem execução lançada: <b>Troca de tubos, Hidrojato e SOI</b>`);
    document.getElementById('faixa').innerHTML = `
      <div class="cartao" style="width:300px;height:128px">
        <div class="rot">Saldo dos 7 contratos</div>
        <div class="num">${F.rsMi(saldo)}</div>
        <div class="det">${F.pct(saldo / oc)} do valor das OCs (${F.rsMi(oc)}) · até ${M.fechFim()}</div>
      </div>
      <div class="cartao" style="width:300px;height:128px">
        <div class="rot">Medido ${perRot}</div>
        ${lanc ? `<div class="num">${F.rsMi(med, 2)}</div>` : `<div class="num st-atencao" style="font-size:28px;margin-top:10px"><span class="ico">!</span> não lançado</div>`}
        <div class="det">medição lançada em <b class="${lanc < 7 ? 'st-atencao' : ''}">${lanc} de 7</b> contratos</div>
      </div>
      <div class="cartao reservado" style="width:240px;height:128px">
        <div class="rot">Incidentes de segurança</div>
        <div class="det" style="margin-top:10px">Lugar reservado. Indicador e fonte em definição (pergunta A5). Sem número até lá.</div>
      </div>
      <div class="cartao" style="flex:1;height:128px">
        <div class="rot">Destaques ${perRot}</div>
        <div class="det destaques">${destaques.map(d => `<div>${d}</div>`).join('')}</div>
      </div>`;
  }

  // ---------------- Variação A: uma linha por contrato, agrupada por frente ----------------
  function variacaoA(svg, W, H) {
    const X = { frente: 0, contrato: 160, barra: 390, barraW: 220, saldo: 800, mini: 830, miniW: 230, med: 1190, exe: 1215, pas: W - 8 };
    const topoH = 40, rowH = (H - topoH - 8) / 7;
    const hdr = (x, t, anchor) => svg.appendChild(svgEl('text', { x, y: 22, 'font-size': 14, fill: 'var(--text-secondary)', 'text-anchor': anchor || 'start' }, t));
    hdr(X.frente + 8, 'Frente'); hdr(X.contrato, 'Contrato');
    hdr(X.barra, 'Consumo da OC');
    svg.appendChild(svgEl('line', { x1: X.barra + 112, x2: X.barra + 112, y1: 10, y2: 26, stroke: 'var(--text-primary)', 'stroke-width': 2 }));
    hdr(X.barra + 118, 'vigência decorrida');
    hdr(X.saldo, 'Saldo', 'end');
    hdr(X.mini, `Medição ${F.mes(M.fechs[0])}–${F.mes(M.fechs[M.fechs.length - 1])}`);
    hdr(X.med, E.fech === 'ano' ? 'Medido no ano' : 'Medido em ' + F.mes(E.fech), 'end');
    hdr(X.exe, 'Execução no período'); hdr(X.pas, 'PAS', 'end');
    svg.appendChild(svgEl('line', { x1: 0, x2: W, y1: topoH - 6, y2: topoH - 6, stroke: 'var(--border-subtle)' }));
    let y = topoH;
    FRENTES.forEach((fr, gi) => {
      const gh = rowH * fr.contratos.length;
      const g = svgEl('g', { class: 'grupo clicavel', role: 'link', tabindex: 0, 'aria-label': 'Abrir ' + fr.nome });
      const fundo = svgEl('rect', { x: 0, y: y + 2, width: W, height: gh - 4, rx: 6, fill: 'var(--surface-card)', class: 'fundo-grupo' });
      g.appendChild(fundo);
      g.appendChild(svgEl('text', { x: X.frente + 8, y: y + gh / 2 - 2, 'font-size': 16, 'font-weight': 'bold', fill: 'var(--text-title)' }, fr.nome));
      g.appendChild(svgEl('text', { x: X.frente + 8, y: y + gh / 2 + 18, 'font-size': 14, fill: 'var(--brand-primary)', class: 'abrir' }, 'abrir análise ›'));
      fr.contratos.forEach((id, k) => {
        const c = contrato(id), ry = y + k * rowH, cy = ry + rowH / 2;
        g.appendChild(svgEl('text', { x: X.contrato, y: cy - 4, 'font-size': 16, fill: 'var(--text-primary)' }, c.fornecedor));
        g.appendChild(svgEl('text', { x: X.contrato, y: cy + 16, 'font-size': 14, fill: 'var(--text-secondary)' }, `${c.recurso.toLowerCase()} · ${c.unidade}`));
        barraConsumo(g, X.barra, cy - 9, X.barraW, 18, c);
        g.appendChild(svgEl('text', { x: X.barra + X.barraW + 12, y: cy + 5, 'font-size': 16, fill: 'var(--text-primary)' }, F.pct(c.consumo)));
        g.appendChild(svgEl('text', { x: X.saldo, y: cy + 5, 'font-size': 16, 'font-weight': 'bold', fill: 'var(--text-primary)', 'text-anchor': 'end' }, F.rsMi(c.saldo)));
        miniMedicao(g, X.mini, cy - 20, X.miniW, 36, c, maxMed);
        g.appendChild(svgEl('text', { x: X.med, y: cy + 5, 'font-size': 16, 'text-anchor': 'end', fill: c.lancado ? 'var(--text-primary)' : COR.aten },
          c.lancado ? F.rs(c.medPer) : '! não lançado'));
        const ex = execucao(id);
        const t0 = svgEl('text', { x: X.exe, y: cy - 4, 'font-size': 14, fill: 'var(--text-secondary)' });
        ex[0].partes ? ex[0].partes.forEach(p => t0.appendChild(svgEl('tspan', { fill: COR[p.c] }, p.t))) : t0.appendChild(svgEl('tspan', { fill: COR[ex[0].c] }, ex[0].t));
        g.appendChild(t0);
        g.appendChild(svgEl('text', { x: X.exe, y: cy + 15, 'font-size': 14, fill: COR[ex[1].c] }, ex[1].t));
        g.appendChild(svgEl('text', { x: X.pas, y: cy + 5, 'font-size': 16, 'text-anchor': 'end', fill: 'var(--text-secondary)' },
          id.startsWith('SOI') ? 'n/a' : c.pas == null ? '—' : F.pct(c.pas)));
        const alvo = svgEl('rect', { x: X.contrato - 4, y: ry, width: W - X.contrato + 4, height: rowH, fill: 'transparent' });
        g.appendChild(alvo);
        dicaEm(alvo, () => dicaContrato(c));
        if (k > 0) g.appendChild(svgEl('line', { x1: X.contrato, x2: W - 8, y1: ry, y2: ry, stroke: 'var(--border-subtle)', 'stroke-dasharray': '2 3' }));
      });
      g.addEventListener('click', () => irPara(fr.id));
      g.addEventListener('keydown', (e) => { if (e.key === 'Enter') irPara(fr.id); });
      svg.appendChild(g);
      y += gh;
      if (gi < FRENTES.length - 1) svg.appendChild(svgEl('line', { x1: 0, x2: W, y1: y, y2: y, stroke: 'var(--border-subtle)', 'stroke-width': 1.5 }));
    });
  }

  // ---------------- Variação B: um cartão por frente (2 × 2) ----------------
  function variacaoB(svg, W, H) {
    const gap = 12, cw = (W - gap) / 2, ch = (H - 2 - gap) / 2;
    FRENTES.forEach((fr, i) => {
      const x0 = (i % 2) * (cw + gap), y0 = Math.floor(i / 2) * (ch + gap);
      const g = svgEl('g', { class: 'grupo clicavel', role: 'link', tabindex: 0, 'aria-label': 'Abrir ' + fr.nome });
      g.appendChild(svgEl('rect', { x: x0, y: y0, width: cw, height: ch, rx: 6, fill: 'var(--surface-card)', stroke: 'var(--border-subtle)', class: 'fundo-grupo' }));
      g.appendChild(svgEl('text', { x: x0 + 16, y: y0 + 28, 'font-size': 20, 'font-weight': 'bold', fill: 'var(--text-title)' }, fr.nome));
      g.appendChild(svgEl('text', { x: x0 + cw - 16, y: y0 + 28, 'font-size': 14, fill: 'var(--brand-primary)', 'text-anchor': 'end', class: 'abrir' }, 'abrir análise ›'));
      // indicador próprio da frente (linha de destaque)
      const ex = execucao(fr.contratos[0]);
      const th = svgEl('text', { x: x0 + 16, y: y0 + 56, 'font-size': 16, fill: 'var(--text-secondary)' });
      (ex[0].partes || [ex[0]]).forEach(p => th.appendChild(svgEl('tspan', { fill: COR[p.c] }, p.t)));
      if (ex[1].t) th.appendChild(svgEl('tspan', { fill: COR[ex[1].c] }, ' · ' + ex[1].t));
      g.appendChild(th);
      const rows = fr.contratos.length, rh = (ch - 80) / 2;
      fr.contratos.forEach((id, k) => {
        const c = contrato(id), ry = y0 + 72 + k * rh, cy = ry + rh / 2;
        g.appendChild(svgEl('text', { x: x0 + 16, y: cy - 16, 'font-size': 16, fill: 'var(--text-primary)', 'font-weight': 'bold' }, c.fornecedor));
        g.appendChild(svgEl('text', { x: x0 + 16, y: cy + 4, 'font-size': 14, fill: 'var(--text-secondary)' }, c.recurso.toLowerCase() + ' · ' + c.unidade.replace('Hora-máquina', 'h-máquina')));
        g.appendChild(svgEl('text', { x: x0 + 16, y: cy + 24, 'font-size': 14, fill: c.lancado ? 'var(--text-secondary)' : COR.aten },
          c.lancado ? 'medido ' + F.rs(c.medPer) : '! medição não lançada'));
        barraConsumo(g, x0 + 236, cy - 22, 230, 16, c);
        g.appendChild(svgEl('text', { x: x0 + 236, y: cy + 16, 'font-size': 16, fill: 'var(--text-primary)' }, `saldo ${F.rsMi(c.saldo)} · ${F.pct(c.consumo)} consumido`));
        miniMedicao(g, x0 + 500, cy - 26, cw - 516, 44, c, maxMed);
        const alvo = svgEl('rect', { x: x0 + 8, y: ry, width: cw - 16, height: rh, fill: 'transparent' });
        g.appendChild(alvo); dicaEm(alvo, () => dicaContrato(c));
        if (k > 0) g.appendChild(svgEl('line', { x1: x0 + 16, x2: x0 + cw - 16, y1: ry, y2: ry, stroke: 'var(--border-subtle)', 'stroke-dasharray': '2 3' }));
      });
      if (rows === 1) g.appendChild(svgEl('text', { x: x0 + 16, y: y0 + ch - 20, 'font-size': 14, fill: 'var(--text-secondary)' }, 'Saldo em HH: aguardando HH contratadas (A3)'));
      g.addEventListener('click', () => irPara(fr.id));
      svg.appendChild(g);
    });
  }

  function dicaContrato(c) {
    return `<b>${esc(c.rotulo)}</b> (${c.id})<br>Valor da OC: ${F.rsMi(c.oc, 2)} · vigência ${F.data(c.ini)} a ${F.data(c.fim)}<br>
      Medido acumulado até ${M.fechFim()}: ${F.rsMi(c.acum, 2)} (${F.pct(c.consumo)})<br>Saldo: <b>${F.rsMi(c.saldo, 2)}</b><br>
      Vigência decorrida no fim do fechamento: ${F.pct(c.vig)}<br>${c.lancado ? 'Medido no período: ' + F.rs(c.medPer) : '<span class="st-atencao">! Medição do período não lançada</span>'}`;
  }

  function corpo() {
    // textos primeiro, medida depois (o subtítulo muda a altura disponível)
    document.getElementById('corpo-titulo').textContent = E.v === 'A' ? 'Contratos' : 'Frentes';
    document.getElementById('corpo-sub').innerHTML = 'Clique numa frente para abrir a análise própria · passe o mouse num contrato para ver OC, vigência e acumulado · consumo = medido acumulado ÷ valor da OC';
    const box = document.getElementById('grafico'); box.innerHTML = '';
    const W = box.clientWidth, H = box.clientHeight;
    const svg = svgEl('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}` });
    box.appendChild(svg);
    (E.v === 'A' ? variacaoA : variacaoB)(svg, W, H);
  }

  function meta_() {
    document.getElementById('meta').innerHTML = `<span>Fonte: Fechamento Mensal (cópia local; carga inicial da planilha de controle de 16/11/2026)</span>
      <span>Execução lançada até ${D.ultimoExec} · medição até ${D.ultimoMed}</span><span>Gerado em ${D.gerado}</span>`;
  }
  function tudo() { faixa(); corpo(); meta_(); document.getElementById('n-ultimo').textContent = ultimoComLanc; }

  topo('visao', 'Central Contratada-A', { aoMudar: tudo });
  paineis(); variacoes(tudo);
  document.addEventListener('DOMContentLoaded', tudo);
  if (document.readyState !== 'loading') tudo();
})();
