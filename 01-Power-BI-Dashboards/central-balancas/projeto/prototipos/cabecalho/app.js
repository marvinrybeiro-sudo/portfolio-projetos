// Protótipo do cabeçalho novo. A geometria espelha deneb/gerar_pagina.py: "antes" = posições gravadas hoje no PBIP;
// "depois" = constantes propostas no PLANO.md (ALT_TOPO 77, assinatura 114 x 77, respiro X 19, conteúdo em y = 120).
(function () {
  'use strict';
  const D = window.DADOS;
  const X0 = 24, X1 = 1576, Y1 = 876, ESPACO = 12;

  // ---------- geometria do cabeçalho ----------
  const CAB = {
    antes: { nome: 'antes', topoAlt: 64, conteudoY: 100, logo: [24, 28, 82, 56], traco: [118, 32, 1, 48],
             menuY: 34, segY: 24, limparY: 34 },
    depois: { nome: 'depois', topoAlt: 77, conteudoY: 120, logo: [24, 24, 114, 77], traco: [148, 30, 1, 66],
              desc: [159, 24, 124, 77], nomePagina: [300, 24, 196, 77], menuY: 40, segY: 30, limparY: 38 },
  };
  const X_RESPIRO = 0.2393 * 77;   // altura do A do wordmark, medida no PNG da extração vetorial (359 de 1500 px)
  const MENU = [['inicio', 'Início', 972, 112], ['vo', 'Visão Operacional', 1092, 196], ['sim', 'Simulação', 1296, 132], ['ajuda', 'Como usar', 1436, 140]];
  const NOMES = { inicio: 'Início', vo: 'Visão Operacional', sim: 'Simulação', ajuda: 'Como usar' };

  const estado = { pagina: 'vo', estado: 'depois', variante: 'A' };
  const fmt = (n) => n.toLocaleString('pt-BR', { maximumFractionDigits: 1 });
  const px = (r) => `left:${r[0]}px;top:${r[1]}px;width:${r[2]}px;height:${r[3]}px`;

  // item: {id, r:[x,y,w,h], tipo, cls, html, medir: rótulo}
  function cabecalho(c, pagina) {
    const it = [];
    if (c.nome === 'antes') {
      it.push({ id: 'logo', r: c.logo, tipo: 'Nativo · imagem', cls: 'assinatura', html: '<img src="img/antes-empresax-consortium-logo.png" alt="Marca EMPRESAX (recorte raster de hoje)">' });
      it.push({ id: 'traco', r: c.traco, tipo: '', cls: 'traco', html: '' });
      const sub = pagina === 'vo' ? 'Calibrações e estrutura de ativos' : 'Calibrações de balanças e pesos padrão';
      it.push({ id: 'titulo', r: [131, 24, pagina === 'vo' ? 372 : 520, 64], tipo: 'Nativo · caixa de texto', cls: 'titulo-antes',
                html: `<span class="produto">CENTRAL DE BALANÇAS</span><span class="sub">${sub}</span>` });
    } else {
      it.push({ id: 'logo', r: c.logo, tipo: 'Nativo · imagem', cls: 'assinatura',
                html: '<img src="img/empresax-assinatura-cor-456.png" alt="Assinatura EMPRESAX — voltar ao início">' });
      it.push({ id: 'traco', r: c.traco, tipo: '', cls: 'traco', html: '' });
      it.push({ id: 'desc', r: c.desc, tipo: 'Nativo · caixa de texto', cls: 'descritor', html: '<span>Central de</span><span>Balanças</span>' });
      if (pagina === 'vo') it.push({ id: 'nomePagina', r: c.nomePagina, tipo: 'Nativo · caixa de texto', cls: 'nome-pagina', html: 'Visão Operacional' });
    }
    if (pagina === 'vo') {
      [['Diretoria', 510, 200], ['Área', 722, 200], ['Vínculo dos pesos', 934, 220], ['Buscar TAG', 1166, 224]].forEach(([t, x, w], i) =>
        it.push({ id: 'seg' + i, r: [x, c.segY, w, 64], tipo: 'Nativo · segmentador', cls: 'seg',
                  html: `<div class="t">${t}</div><div class="c">${t === 'Buscar TAG' ? 'Pesquisar' : 'Todos'}</div>` }));
      it.push({ id: 'limpar', r: [1416, c.limparY, 160, 48], tipo: 'Nativo · botão', cls: 'botao-contorno', html: 'Limpar filtros' });
    } else {
      MENU.forEach(([p, rot, x, w]) => it.push({ id: 'menu-' + p, r: [x, c.menuY, w, 44], tipo: 'Nativo · botão', cls: 'botao-menu' + (p === pagina ? ' atual' : ''),
                                                 html: rot, nav: p }));
    }
    return it;
  }

  // ---------- Visão Operacional ----------
  const CARTOES = [
    { t: 'VENCIDAS', ic: '!', cor: 'var(--vencida)', ct: 'var(--vencida-texto)', b: D.balancas.vencidas, p: D.pesos.vencidas, iv: 'Antes de 27/10' },
    { t: 'ESTA SEMANA', ic: '◷', cor: 'var(--semana)', ct: 'var(--semana)', b: D.balancas.semana, p: D.pesos.semana, iv: 'De 27/10 a 01/11' },
    { t: 'ATÉ 30 DIAS', ic: '30', cor: 'var(--ate30)', ct: 'var(--semana)', b: D.balancas.ate30, p: D.pesos.ate30, iv: 'De 27/10 a 26/11' },
    { t: 'EM DIA', ic: '✓', cor: 'var(--emdia)', ct: 'var(--emdia-texto)', b: D.balancas.emDia, p: D.pesos.emDia, iv: 'Depois de 26/11' },
  ];
  function htmlCartoes(h, compacto) {
    const w = (1552 - 3 * 8) / 4;
    // normal (132 px): posições da spec cartoes-situacao.json; compacto (112 px): intervalo sobe para a linha do título
    const g = compacto ? { ti: 12, num: 38, rot: 80, div: [38, 98], iv: null } : { ti: 16, num: 46, rot: 88, div: [48, 104], iv: h - 26 };
    return CARTOES.map((c, i) => `
      <div class="kpi" style="left:${i * (w + 8)}px;width:${w}px">
        <div class="faixa" style="background:${c.cor}"></div>
        <div class="ic" style="top:${g.ti - 2}px;background:${c.cor}">${c.ic}</div>
        <div class="ti" style="top:${g.ti + 1}px;color:${c.ct}">${c.t}</div>
        ${compacto ? `<div class="intervalo" style="top:${g.ti + 2}px;right:14px">${c.iv}</div>` : ''}
        <div class="num" style="left:20px;top:${g.num}px;color:${c.ct}">${c.b}</div>
        <div class="rot" style="left:21px;top:${g.rot}px">de ${D.balancas.total} balanças</div>
        <div class="div" style="left:${w * 0.5 - 6}px;top:${g.div[0]}px;height:${g.div[1] - g.div[0]}px"></div>
        <div class="num" style="left:${w * 0.5 + 10}px;top:${g.num}px;color:${c.ct}">${c.p}</div>
        <div class="rot" style="left:${w * 0.5 + 11}px;top:${g.rot}px">de ${D.pesos.total} pesos</div>
        ${compacto ? '' : `<div class="intervalo" style="left:20px;top:${g.iv}px">${c.iv}</div>`}
      </div>`).join('');
  }
  function linhasArvore(h) {
    const linhas = [];
    D.arvore.forEach(([dir, q, areas]) => {
      linhas.push(`<span class="mais">−</span><span>${dir}</span><span class="q">${q} balanças</span>`);
      areas.forEach(([a, qa]) => linhas.push(`<span class="mais">+</span><span>${a}</span><span class="q">${qa} bal.</span>`));
    });
    const topo = 56, alt = 36, cabem = Math.floor((h - topo) / alt);
    const html = linhas.slice(0, cabem + 1).map((l, i) =>
      `<div class="linha ${l.includes('balanças<') ? 'dir' : 'area'}" style="top:${topo + i * alt}px;height:${alt}px">${l}</div>`).join('');
    return { html: `<div class="tit-visual">Ativos por diretoria e área</div>${html}<div class="cortada"></div>`, linhas: (h - topo) / alt };
  }
  function linhasLista(h, titulo, topo) {
    const alt = 48, n = Math.ceil((h - topo) / alt);
    let html = `<div class="tit-visual">${titulo}</div>`;
    for (let i = 0; i < n; i++) {
      html += `<div class="linha" style="top:${topo + i * alt}px;height:${alt}px">
        <div class="esboco" style="width:${120 + (i * 37) % 90}px"></div><div class="esboco" style="width:${70 + (i * 23) % 60}px;margin-left:auto"></div></div>`;
    }
    return { html: html + '<div class="cortada"></div>', linhas: (h - topo) / alt };
  }
  function vo(c, v) {
    const y0 = c.conteudoY, compacto = c.nome === 'depois' && v === 'B';
    const hC = compacto ? 112 : 132, yc = y0 + hC + ESPACO, alt = Y1 - yc;
    const yAg = yc + 8 + 56 + 8, yLi = yAg + 220 + 8, hLi = Y1 - 8 - yLi;
    const arv = linhasArvore(alt), lis = linhasLista(hLi, 'Lista de calibrações', 48);
    return {
      itens: [
        { id: 'cartoes', r: [X0, y0, 1552, hC], tipo: 'Deneb · cartoes-situacao.json', cls: '', html: htmlCartoes(hC, compacto), medir: 'cartões', medirEmbaixo: true },
        { id: 'arvore', r: [X0, yc, 770, alt], tipo: 'Deneb · arvore-ativos.json', cls: 'cartao-branco', html: arv.html, medir: 'árvore' },
        { id: 'bloco', r: [806, yc, 770, alt], tipo: 'Nativo · caixa de texto', cls: 'bloco-azul',
          html: '<div class="b1">Agenda e lista: filtradas pelo período</div><div class="b2">O período não altera os cartões nem a árvore.</div>' },
        { id: 'periodo', r: [1238, yc + 8, 330, 56], tipo: 'Nativo · segmentador', cls: 'seg', html: '<div class="t">Próxima calibração entre</div><div class="c">Todas as datas</div>' },
        { id: 'agenda', r: [814, yAg, 754, 220], tipo: 'Deneb · agenda-semanal.json', cls: 'cartao-branco',
          html: '<div class="tit-visual">Agenda por semana</div>' + agendaEsboco(), medir: 'agenda' },
        { id: 'lista', r: [814, yLi, 754, hLi], tipo: 'Deneb · proximas-calibracoes.json', cls: 'cartao-branco', html: lis.html, medir: 'lista' },
      ],
      internos: [['Visão Operacional', 'árvore: linhas de 36 px visíveis', arv.linhas], ['Visão Operacional', 'lista: linhas de 48 px visíveis', lis.linhas]],
    };
  }
  function agendaEsboco() {
    let s = '<div style="position:absolute;left:16px;right:16px;top:56px;bottom:40px;display:flex;align-items:flex-end;gap:12px">';
    for (let i = 0; i < 12; i++) s += `<div class="esboco" style="flex:1;height:${i === 0 ? 100 : 30 + ((i * 41) % 90)}%"></div>`;
    return s + '</div><div class="meta" style="position:absolute;left:16px;bottom:12px">Atrasadas · semanas ISO (esquema; altura fixa de 220 px)</div>';
  }

  // ---------- Início ----------
  function inicio(c, v) {
    const y0 = c.conteudoY, alt = Y1 - y0;
    const heroi = c.nome === 'depois' && v === 'B' ? 320 - (y0 - 100) : 320;
    const pY = heroi + 16, pA = 220, cY = pY + pA + 16, cA = alt - cY, bY = heroi - 84;
    const b = D.balancas, p = D.pesos, venc = b.vencidas + p.vencidas;
    const painel = (x, w, t, d, fr) => `
      <div class="painel" style="left:${x}px;top:${pY}px;width:${w}px;height:${pA}px">
        <div class="ti">${t}</div><div class="tot">${d.total} no total</div>
        <div class="pct">${Math.round(100 * d.emDia / d.total)}% <span>em dia</span></div>
        <div class="barra"><div style="flex:${d.vencidas};background:var(--vencida)"></div><div style="flex:${d.ate30};background:var(--ate30)"></div><div style="flex:${d.emDia};background:var(--emdia)"></div></div>
        <div class="leg"><span style="color:var(--vencida-texto)">${d.vencidas} vencidas</span><span style="color:var(--semana)">${d.ate30} até 30 dias</span><span style="color:var(--emdia-texto)">${d.emDia} em dia</span></div>
        <div class="sem" style="top:${pA - 34}px">${fr}</div>
      </div>`;
    const wP = (1552 - 16) / 2, wC = (1552 - 32) / 3;
    const cards = [['▮▮', 'Visão Operacional', 'Cartões de situação, árvore de ativos,<br>agenda por semana e lista de calibrações'],
                   ['HH', 'Simulação', 'Carga de HH das atividades no<br>horizonte que você escolher'],
                   ['?', 'Como usar', 'Cliques, filtros e busca por TAG<br>explicados em um minuto']];
    const html = `
      <div class="heroi" style="height:${heroi}px">
        <div class="sobre" style="top:40px">SITUAÇÃO EM ${D.referencia}</div>
        <div class="grande" style="top:66px">${venc} ativos vencidos</div>
        <div class="frase" style="top:${Math.min(146, bY - 72)}px">${b.vencidas} balanças · ${p.vencidas} pesos padrão precisam de calibração</div>
        <div class="frase2" style="top:${Math.min(182, bY - 36)}px">${b.ate30 + p.ate30} vencem nos próximos 30 dias · ${b.semana + p.semana} nesta semana</div>
        <div class="botao" style="top:${bY}px">Abrir Visão Operacional →</div>
        <div class="ilustra" style="top:40px;height:${heroi - 80}px">ilustração animada (Deneb)</div>
      </div>
      ${painel(0, wP, 'BALANÇAS', b, `Esta semana: ${b.semana} a calibrar até domingo`)}
      ${painel(wP + 16, wP, 'PESOS PADRÃO ATIVOS', p, `Esta semana: ${p.semana} a calibrar até domingo`)}
      ${cards.map(([ic, t, d], i) => `
        <div class="painel card-menu" style="left:${i * (wC + 16)}px;top:${cY}px;width:${wC}px;height:${cA}px">
          <div class="icone">${ic}</div><div class="ti">${t}</div><div class="de">${d}</div>
          <div class="ab" style="top:${cA - 40}px">Abrir →</div>
        </div>`).join('')}`;
    const itens = [{ id: 'home', r: [X0, y0, 1552, alt], tipo: 'Deneb · home.json', cls: '', html, medir: 'Início (Deneb)' },
                   { id: 'bHeroi', r: [X0 + 48, y0 + bY, 300, 52], tipo: 'Nativo · botão transparente', cls: '', html: '' }];
    cards.forEach((_, i) => itens.push({ id: 'bCard' + i, r: [X0 + i * (wC + 16), y0 + cY, wC, cA], tipo: 'Nativo · botão transparente', cls: '', html: '' }));
    return { itens, internos: [['Início', 'herói (heroAltura)', heroi], ['Início', 'painéis', pA], ['Início', 'cartões do menu (cartoesA)', cA]] };
  }

  // ---------- Simulação ----------
  function sim(c) {
    const y0 = c.conteudoY, yG = y0 + 64 + ESPACO, S = D.simulacao;
    const seg = (id, t, val, x, w, numero, extra) => ({ id, r: [x, y0, w, 64], tipo: 'Nativo · segmentador', cls: 'seg' + (numero ? ' numero' : '') + (extra || ''),
                                                       html: `<div class="t">${t}</div><div class="c">${val}</div>` });
    const hG = Y1 - yG, lis = linhasLista(Y1 - y0, 'Ocorrências', 48);
    // esquema: escala de 0 a 50 HH, capacidade de 40 HH/semana (1 técnico, 7 h seg–sex, 5 h sábado)
    const ph = hG - 132 - 64 - 48, esc = (hh) => hh / 50 * ph;
    const barras = [26, 14, 9, 21, 18, 33, 12, 24, 30, 15, 19, 11, 8].map((v) => `<div style="height:${esc(v)}px;background:var(--border-subtle)"></div>`).join('');
    return {
      itens: [
        seg('horizonte', 'Horizonte (sem.)', S.semanas, 24, 148, true),
        seg('periodoSim', 'Período (opcional)', 'de — até', 184, 240, false),
        { id: 'blocoCap', r: [436, y0, 428, 64], tipo: 'Nativo · caixa de texto', cls: 'bloco-azul', html: '' },
        seg('tec', 'Técnicos', 1, 440, 140, true, ' sem-fundo'), seg('hu', 'Horas seg–sex', 7, 580, 140, true), seg('hs', 'Horas sáb.', 5, 720, 140, true),
        seg('dirSim', 'Diretoria', 'Todas', 876, 128, false), seg('areaSim', 'Área', 'Todas', 1016, 128, false),
        { id: 'grafico', r: [X0, yG, 1120, hG], tipo: 'Deneb · simulacao.json', cls: '', medir: 'resumo + gráfico',
          html: `<div class="resumo">
                   <div><div class="n">${fmt(S.hh)}</div><div class="r">HH de demanda em ${S.semanas} semanas</div></div>
                   <div><div class="n">${fmt(S.capacidade)}</div><div class="r">HH de capacidade</div></div>
                   <div><div class="n">+${fmt(S.saldo)}</div><div class="r">HH de saldo</div></div>
                   <div><div class="n">${S.atrasadas}</div><div class="r">atrasadas (${fmt(S.hhAtrasadas)} HH)</div></div>
                   <div class="conclusao">✓ Cabe na capacidade</div></div>
                 <div class="grafico" style="top:132px">
                   <div class="tit-visual">Demanda × capacidade por semana</div>
                   <div class="barras" style="height:${ph}px">${barras}</div>
                   <div class="cap" style="bottom:${48 + esc(40)}px"><span>Capacidade 40 HH/sem.</span></div>
                   <div class="meta" style="position:absolute;left:64px;bottom:14px">Semanas ISO (barras em esquema)</div>
                 </div>` },
        { id: 'listaSim', r: [1156, y0, 420, Y1 - y0], tipo: 'Deneb · simulacao-lista.json', cls: 'cartao-branco', html: lis.html, medir: 'lista' },
      ],
      internos: [['Simulação', 'lista: linhas de 48 px visíveis', lis.linhas]],
    };
  }

  // ---------- Como usar ----------
  const AJUDA = [
    ['Cartões e árvore', [['Cartões de situação', 'Vencidas, Esta semana, Até 30 dias e Em dia. Clique num cartão para filtrar a página por essa situação; clique de novo para limpar.'],
                          ['Árvore de ativos', 'Diretoria › Área › Balança › Peso. Use + e − para abrir e fechar. Clique numa linha para filtrar a página; Ctrl ou Shift + clique seleciona vários itens.'],
                          ['(compartilhado)', 'Peso que as observações indicam para mais de uma balança: aparece sob cada uma delas e conta uma vez só nos totais.']]],
    ['Agenda, lista e período', [['Agenda por semana', 'Balanças e pesos pela semana da próxima calibração; a coluna Atrasadas reúne as vencidas.'],
                                 ['Lista de calibrações', 'Atrasadas no topo, depois pela data da próxima calibração.'],
                                 ['Próxima calibração entre', 'O período filtra só a agenda e a lista. Os cartões e a árvore mostram sempre a situação completa.']]],
    ['Filtros e dados', [['Diretoria, Área e Vínculo dos pesos', 'Segmentadores no topo da Visão Operacional.'],
                         ['Buscar TAG', 'Digite a TAG. A TAG de uma balança traz a balança e os pesos dela.'],
                         ['Limpar filtros', 'Volta a página ao estado inicial: segmentadores e cliques nos visuais.']]],
  ];
  function ajuda(c) {
    const y0 = c.conteudoY, w = (1552 - 32) / 3;
    return {
      itens: AJUDA.map(([t, it], i) => ({ id: 'col' + i, r: [X0 + i * (w + 16), y0, w, Y1 - y0], tipo: 'Nativo · caixa de texto', cls: 'cartao-branco coluna-ajuda',
                                          html: `<h3>${t}</h3>` + it.map(([n, e]) => `<b>${n}</b><p>${e}</p>`).join(''), medir: i === 0 ? 'colunas' : null })),
      internos: [],
    };
  }

  const PAGINAS = { vo: (c, v) => vo(c, v), inicio: (c, v) => inicio(c, v), sim: (c) => sim(c), ajuda: (c) => ajuda(c) };
  function layout(pagina, nomeEstado, variante) {
    const c = CAB[nomeEstado], corpo = PAGINAS[pagina](c, variante);
    return { c, cab: cabecalho(c, pagina), corpo };
  }

  // ---------- desenho ----------
  const palco = document.getElementById('palco');
  function desenha() {
    const { pagina, variante } = estado, L = layout(pagina, estado.estado, variante), A = layout(pagina, 'antes', variante);
    palco.classList.toggle('antes', estado.estado === 'antes');
    const altAntes = Object.fromEntries(A.corpo.itens.map((i) => [i.id, i.r[3]]));
    let html = '';
    [...L.cab, ...L.corpo.itens].forEach((i) => {
      html += `<div class="v ${i.cls}" style="${px(i.r)}"${i.tipo ? ` data-tipo="${i.tipo}"` : ''}${i.nav ? ` data-nav="${i.nav}" title="Ir para ${NOMES[i.nav]}"` : ''}>${i.html}</div>`;
      if (i.medir) {
        const d = i.r[3] - altAntes[i.id], depois = estado.estado === 'depois';
        const cls = depois ? (d < 0 ? ' perde' : ' ganha') : '';
        const txt = `${i.medir}: ${Math.round(i.r[3])} px` + (depois ? (d < 0 ? ` (${Math.round(d)})` : ' (igual)') : '');
        html += `<div class="medida${cls}" style="left:${i.r[0] + i.r[2] - 8}px;top:${i.r[1] + (i.medirEmbaixo ? i.r[3] - 10 : 8)}px;transform:translateX(-100%)">${txt}</div>`;
      }
    });
    const c = L.c, dTopo = c.topoAlt - 64, dY = c.conteudoY - 100;
    html += `<div class="medida${c.nome === 'depois' ? ' perde' : ''}" style="left:${pagina === 'vo' ? 1416 : 520}px;top:${pagina === 'vo' ? 4 : 4}px;${pagina === 'vo' ? 'transform:translateX(-100%)' : ''}">`
          + `cabeçalho ${c.topoAlt} px${c.nome === 'depois' ? ` (+${dTopo})` : ''} · conteúdo em y = ${c.conteudoY}${c.nome === 'depois' ? ` (+${dY})` : ''}</div>`;
    if (c.nome === 'depois') {
      const [x, y, w, h] = c.logo, X = X_RESPIRO;
      html += `<div class="respiro" style="left:${x - X}px;top:${y - X}px;width:${w + 2 * X}px;height:${h + 2 * X}px"><span>X = ${fmt(X)} px</span></div>`;
    }
    html += `<div class="selo-estado">${estado.estado === 'antes' ? 'ANTES (hoje)' : 'DEPOIS · variação ' + variante}</div>`;
    palco.innerHTML = html;
    palco.setAttribute('aria-label', `${NOMES[pagina]}, ${estado.estado === 'antes' ? 'antes' : 'depois, variação ' + variante}`);
    palco.querySelectorAll('[data-nav]').forEach((el) => el.addEventListener('click', () => muda({ pagina: el.dataset.nav })));
    marcaBotoes();
  }

  function marcaBotoes() {
    document.querySelectorAll('[data-pagina]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.pagina === estado.pagina));
    document.querySelectorAll('[data-estado]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.estado === estado.estado));
    document.querySelectorAll('[data-var]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.var === estado.variante));
    document.getElementById('alternar').setAttribute('aria-pressed', !!timer);
  }
  function muda(m) { Object.assign(estado, m); desenha(); }

  // ---------- tabela "quanto cada visual perde" ----------
  function tabela() {
    const linhas = [];
    const nomes = { vo: 'Visão Operacional', inicio: 'Início', sim: 'Simulação', ajuda: 'Como usar' };
    ['vo', 'inicio', 'sim', 'ajuda'].forEach((p) => {
      const L = { antes: layout(p, 'antes', 'A'), A: layout(p, 'depois', 'A'), B: layout(p, 'depois', 'B') };
      L.antes.corpo.itens.filter((i) => i.medir).forEach((i) => {
        const a = L.A.corpo.itens.find((j) => j.id === i.id), b = L.B.corpo.itens.find((j) => j.id === i.id);
        linhas.push([nomes[p], `${i.medir} (altura, px)`, i.r[3], a.r[3], b.r[3]]);
      });
      L.antes.corpo.internos.forEach(([pg, rot, v], k) => linhas.push([pg, rot, v, L.A.corpo.internos[k][2], L.B.corpo.internos[k][2]]));
    });
    const cel = (v, base) => {
      const d = v - base, n = Number.isInteger(v) ? v : fmt(Math.round(v * 10) / 10);
      if (Math.abs(d) < 0.05) return `<td class="n igual">${n} (igual)</td>`;
      const dd = Number.isInteger(d) ? d : fmt(Math.round(d * 10) / 10);
      return `<td class="n perde">${n} (${dd > 0 ? '+' : ''}${dd}${base ? `; ${fmt(Math.round(1000 * d / base) / 10)}%` : ''})</td>`;
    };
    document.getElementById('tabelaPerdas').innerHTML =
      '<thead><tr><th>Página</th><th>Visual</th><th>Hoje</th><th>A · tudo desce 20 px</th><th>B · o topo de cada página absorve</th></tr></thead><tbody>'
      + linhas.map(([pg, v, h, a, b]) => `<tr><td>${pg}</td><td>${v}</td><td class="n">${Number.isInteger(h) ? h : fmt(Math.round(h * 10) / 10)}</td>${cel(a, h)}${cel(b, h)}</tr>`).join('')
      + '</tbody>';
    document.getElementById('recomendacao').innerHTML =
      '<strong>Recomendação: A.</strong> Só muda constantes do gerador (nenhuma spec além da troca do azul). Cada visual principal perde 20 px de altura '
      + '(3% da árvore, 6% da lista: menos de meia linha). B preserva árvore, agenda e lista da Visão Operacional, mas encolhe os cartões em 15% '
      + '(132 → 112, com o intervalo de datas subindo para a linha do título) e exige reescrever as posições de <code>cartoes-situacao.json</code>. '
      + 'Na Simulação e no Como usar, A e B dão o mesmo resultado: a linha de controles já está no mínimo (64 px).';
  }

  // ---------- controles do protótipo ----------
  let timer = null;
  function alterna() {
    if (timer) { clearInterval(timer); timer = null; marcaBotoes(); return; }
    timer = setInterval(() => muda({ estado: estado.estado === 'antes' ? 'depois' : 'antes' }), 1500);
    marcaBotoes();
  }
  document.querySelectorAll('[data-pagina]').forEach((b) => b.addEventListener('click', () => muda({ pagina: b.dataset.pagina })));
  document.querySelectorAll('[data-estado]').forEach((b) => b.addEventListener('click', () => { if (timer) alterna(); muda({ estado: b.dataset.estado }); }));
  document.querySelectorAll('[data-var]').forEach((b) => b.addEventListener('click', () => muda({ variante: b.dataset.var, estado: 'depois' })));
  document.getElementById('alternar').addEventListener('click', alterna);
  document.addEventListener('keydown', (e) => { if (e.key === 'd' || e.key === 'D') muda({ estado: estado.estado === 'antes' ? 'depois' : 'antes' }); });
  const liga = (id, cls) => { const el = document.getElementById(id); const f = () => palco.classList.toggle(cls, id === 'medidas' ? !el.checked : el.checked); el.addEventListener('change', f); return [el, f]; };
  const ctl = { medidas: liga('medidas', 'sem-medidas'), respiro: liga('respiro', 'com-respiro'), tipos: liga('tipos', 'com-tipos') };

  // parâmetros: ?pagina=vo|inicio|sim|ajuda &estado=antes|depois &var=A|B &medidas=0 &respiro=1 &tipos=1 &captura=1
  const q = new URLSearchParams(location.search);
  if (q.get('pagina') in NOMES) estado.pagina = q.get('pagina');
  if (q.get('estado') in CAB) estado.estado = q.get('estado');
  if (['A', 'B'].includes(q.get('var'))) estado.variante = q.get('var');
  Object.entries(ctl).forEach(([k, [el, f]]) => { if (q.has(k)) el.checked = q.get(k) === '1'; f(); });
  if (q.get('captura') === '1') document.body.classList.add('captura');

  document.getElementById('notaDados').textContent =
    `Dados fictícios: ${D.arquivo} (cópia local de ${D.copia}), referência ${D.referencia}, só ativos manuteníveis. `
    + 'Cartões, árvore (diretorias e áreas), Início e o resumo da Simulação usam esses números; a agenda, as linhas da lista e as barras da Simulação são esquemas '
    + '(o que importa aqui é a altura de cada bloco). Tecla D alterna antes e depois.';

  // escala do palco (como "Ajustar à página")
  const externo = document.getElementById('palcoExterno');
  function escala() {
    const cap = document.body.classList.contains('captura');
    const barra = cap ? 0 : document.getElementById('barra').offsetHeight;
    const e = cap ? 1 : Math.max(0.3, Math.min((window.innerWidth - 24) / 1600, (window.innerHeight - barra - 24) / 900));
    palco.style.transform = `scale(${e})`;
    externo.style.width = 1600 * e + 'px';
    externo.style.height = 900 * e + 'px';
  }
  window.addEventListener('resize', escala);
  tabela();
  desenha();
  escala();
})();
