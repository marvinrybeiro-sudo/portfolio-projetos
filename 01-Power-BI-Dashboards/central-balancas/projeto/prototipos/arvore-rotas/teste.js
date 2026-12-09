// Autoteste do protótipo: index.html?teste=1 (só o protótipo; não vai para o Power BI).
// Cliques e rolagem são eventos de verdade nos elementos SVG do Vega. Resultado no console e em window.__teste.
(async function () {
  'use strict';
  const P = window.__prototipo;
  const D = P.D;
  const res = [];
  const espera = (ms) => new Promise((r) => setTimeout(r, ms || 80));
  const ok = (nome, obtido, esperado) => {
    const passou = JSON.stringify(obtido) === JSON.stringify(esperado);
    res.push({ nome, passou, obtido });
    console.log((passou ? 'OK   ' : 'FALHA ') + nome + ' = ' + JSON.stringify(obtido) + (passou ? '' : ' (esperado ' + JSON.stringify(esperado) + ')'));
  };
  const info = (nome, valor) => console.log('INFO ' + nome + ' = ' + JSON.stringify(valor));
  const arvore = () => P.views.arvore;
  const nos = () => arvore().data('nos');
  const corpo = () => arvore().scenegraph().root.items[0].items.find((m) => m.name === 'corpo').items[0];
  const marca = (nome) => corpo().items.find((m) => m.name === nome);
  const svgDe = (nomeMarca, id) => marca(nomeMarca).items.find((i) => i.datum.id === id)._svg;
  const clicar = async (nomeMarca, id) => {
    svgDe(nomeMarca, id).dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, clientX: 300, clientY: 500 }));
    await espera();
    await arvore().runAsync();
  };
  const abrirTudo = async () => {
    const v = arvore();
    const ids = [...v.data('nA'), ...v.data('nB'), ...v.data('nNV'), ...v.data('nR')].map((n) => n.id);
    v.signal('alternados', ids.map((i) => '#' + i + '#').join(''));
    await v.runAsync();
  };
  const fechar = async () => { arvore().signal('alternados', ''); arvore().signal('rolagem', 0); await arvore().runAsync(); };
  const cartoes = () => P.views.cartoes.data('dataset').map((c) => [c.Situacao, c.Balancas, c.Pesos]);
  const porNivel = () => nos().reduce((a, n) => { a[n.nivel] = (a[n.nivel] || 0) + 1; return a; }, {});

  // ---------- totais ----------
  await P.aplicarExemplo('inicial');
  const c = window.__conferencia;
  ok('balanças nas diretorias', c.balancas, 60);
  ok('pesos nas diretorias', c.pesos, 326);
  ok('situação das balanças (venc/30/dia)', c.situacaoBalancas, [7, 0, 53]);
  ok('situação dos pesos (venc/30/dia)', c.situacaoPesos, [59, 0, 267]);
  ok('rotas distintas', c.rotas, 35);
  ok('estado inicial: 4 diretorias + áreas, sem balança aberta', Object.keys(porNivel()), ['1', '2']);

  // ---------- tudo aberto ----------
  await abrirTudo();
  const niveis = porNivel();
  info('linhas por nível, tudo aberto', niveis);
  const pesos = nos().filter((n) => n.nivel === 5);
  const rotas = nos().filter((n) => n.nivel === 4);
  ok('pesos únicos na árvore', new Set(pesos.map((n) => n.ChaveAtivo)).size, 326);
  ok('linhas de peso (300 + 2 × 26 compartilhados)', pesos.length, 352);
  ok('linhas de rota (35 + 2 repetidas)', rotas.length, 37);
  ok('soma dos pesos das linhas de rota', rotas.reduce((t, r) => t + r.nP, 0), 352);
  ok('balanças visíveis', nos().filter((n) => n.nivel === 3 && !n.noGrupo).length, 60);
  ok('balanças "sem pesos"', nos().filter((n) => n.nivel === 3 && n.direita === 'sem pesos').length, 37);
  ok('nós Pesos não vinculados', nos().filter((n) => n.noGrupo).map((n) => [n.area, n.nP]), [['LINGOTAMENTO', 13]]);
  ok('rotas com 1 peso (16 das 35)', new Set(rotas.filter((r) => r.nTotalRota === 1).map((r) => r.rota)).size, 16);
  const orfaos = nos().filter((n) => n.nivel >= 4 && !nos().some((p) => p.id === n.idB));
  ok('linhas sem balança/grupo pai', orfaos.length, 0);
  const rotaDe = (idB, rota) => rotas.find((r) => r.id === idB + '>R>' + rota);
  const achaIdB = (t) => nos().find((n) => n.nivel === 3 && n.rotulo.includes(t)).id;
  const rA1 = rotaDe(achaIdB('(A-1)'), 'AR-LC20-INST-Z16-001');
  const rA2 = rotaDe(achaIdB('(A-2)'), 'AR-LC20-INST-Z16-001');
  ok('rota compartilhada sob A-1', [rA1.nP, rA1.nComp, rA1.nTotalRota, rA1.direita], [32, 16, 32, '32 pesos']);
  ok('rota compartilhada sob A-2', [rA2.nP, rA2.nComp, rA2.nTotalRota, rA2.direita], [16, 16, 32, '16 de 32 pesos']);
  ok('marca "compart." só sob A-1', pesos.filter((n) => n.marcaComp).length, 16);
  const rB17 = rotaDe(achaIdB('(B-17)'), 'AR-LC01-INST-Z01-001');
  ok('rota de 42 pesos', [rB17.nP, rB17.nV, rB17.RotaProxTexto, rB17.RotaAtrasoDias > 0], [42, 42, '02/10/2025', true]);
  const refinaria = arvore().data('nA').find((a) => a.area === 'RETROPORTO');
  info('área RETROPORTO (com os 10 pesos das C-13/C-14)', [refinaria.nB, refinaria.nP]);
  const unicas = new Map();
  rotas.forEach((r) => { if (r.RotaAtrasoDias > 0) unicas.set(r.rota, r.nV); });
  ok('rotas atrasadas com pesos em dia', [...unicas.values()].filter((v) => v === 0).length, 13);

  // ---------- corte e sobreposição, em todas as linhas abertas, nos dois rótulos ----------
  const ctx = document.createElement('canvas').getContext('2d');
  const mede = (t, peso, px) => { ctx.font = `${peso} ${px}px Arial`; return ctx.measureText(t).width; };
  const largura = arvore().signal('width');
  const xBarra = arvore().signal('xBarra');
  const auditar = (rotulo) => {
    let cortadas = [], sobrepostas = [], maior = 0;
    nos().forEach((n) => {
      const xTexto = n.x0 + 56;
      const limite = Math.max(40, xBarra - n.x0 - 56 - 8);
      const normal = mede(n.rotulo, n.nivel <= 2 || n.noGrupo ? 'bold' : 'normal', 16);
      const negrito = mede(n.rotulo, 'bold', 16);
      maior = Math.max(maior, normal);
      if (Math.max(normal, negrito) > limite) cortadas.push([n.rotulo, Math.round(negrito), limite]);
      const direita = mede(n.direita, 'normal', 14);
      if (direita > 190) cortadas.push(['direita', n.direita, Math.round(direita)]);
      const iniDireita = largura - 16 - direita;
      const fimSelo = xBarra + 104;
      const agregada = n.nivel <= 2 || n.noGrupo || n.nivel === 4;
      const fimBarra = agregada ? xBarra + 100 + 8 + (n.nV > 0 ? mede(n.nV + ' venc.', 'bold', 14) : 0) : fimSelo;
      if (fimBarra > iniDireita - 4) sobrepostas.push([n.rotulo, Math.round(fimBarra), Math.round(iniDireita)]);
    });
    info('rótulo ' + rotulo + ': maior texto (px) / largura do visual / xBarra', [Math.round(maior), largura, xBarra]);
    ok('rótulo ' + rotulo + ': textos cortados', cortadas.slice(0, 6), []);
    ok('rótulo ' + rotulo + ': colunas sobrepostas', sobrepostas.slice(0, 6), []);
  };
  auditar('código');
  arvore().signal('rotuloRota', 'texto');
  await arvore().runAsync();
  auditar('texto');
  info('rótulos em texto', [...new Set(nos().filter((n) => n.nivel === 4).map((n) => n.rotulo))].slice(0, 8));
  arvore().signal('rotuloRota', 'codigo');
  await arvore().runAsync();

  // ---------- tamanhos de fonte: nada abaixo de 14 px em nenhum visual ----------
  const fontes = new Set();
  document.querySelectorAll('#palco svg text').forEach((t) => fontes.add(parseFloat(t.style.fontSize || t.getAttribute('font-size'))));
  ok('menor fonte nos visuais ≥ 14 px', Math.min(...[...fontes].filter((x) => x)) >= 14, true);
  info('tamanhos de fonte', [...fontes].sort((a, b) => a - b));

  // ---------- expandir e recolher com clique de verdade ----------
  await fechar();
  const areaRetro = nos().find((n) => n.nivel === 2 && n.area === 'RETROPORTO');
  await clicar('botao', areaRetro.id);
  const bal17 = nos().find((n) => n.nivel === 3 && n.rotulo.includes('(B-17)'));
  ok('+ na área mostra balanças', !!bal17, true);
  await clicar('botao', bal17.id);
  const linhaRota = nos().find((n) => n.nivel === 4 && n.idB === bal17.id);
  ok('+ na balança mostra a rota', linhaRota && linhaRota.rota, 'AR-LC01-INST-Z01-001');
  await clicar('botao', linhaRota.id);
  ok('+ na rota mostra os pesos', nos().filter((n) => n.nivel === 5 && n.idR === linhaRota.id).length, 42);
  ok('peso sem botão de expandir', marca('botao').items.find((i) => i.datum.nivel === 5).width, 0);
  await P.views.arvore.runAsync();

  // ---------- rolagem com evento de roda ----------
  const antes = arvore().signal('rolagem');
  svgDe('linha', linhaRota.id).dispatchEvent(new WheelEvent('wheel', { bubbles: true, cancelable: true, deltaY: 360, clientX: 300, clientY: 500 }));
  await espera();
  await arvore().runAsync();
  ok('roda desce 360 px', arvore().signal('rolagem') - antes, 360);
  ok('rolagem máxima calculada', arvore().signal('rolagemMax') > 0, true);
  arvore().signal('rolagem', 0);
  await arvore().runAsync();

  // ---------- clique na rota: filtro cruzado ----------
  await clicar('linha', linhaRota.id);
  ok('rota selecionada: 42 pesos', P.estado.selecao.arvore.chaves.size, 42);
  ok('cartões filtrados', cartoes(), [['Vencida', 0, 42], ['Esta semana', 0, 0], ['Até 30 dias', 0, 0], ['Em dia', 0, 0]]);
  ok('lista filtrada', P.views.lista.data('dataset').length, 42);
  ok('linha da rota marcada', nos().find((n) => n.id === linhaRota.id).sel, true);
  ok('balança não fica marcada', nos().find((n) => n.id === bal17.id).sel, false);
  ok('pesos da rota marcados', nos().filter((n) => n.nivel === 5 && n.sel).length, 42);
  ok('totais da árvore seguem completos', window.__conferencia.pesos, 326);
  await clicar('linha', linhaRota.id);
  ok('2º clique limpa', P.estado.selecao.arvore, null);
  ok('cartões voltam', cartoes()[0], ['Vencida', 7, 59]);

  // ---------- clique na rota compartilhada: só os pesos daquela balança ----------
  await P.aplicarExemplo('a1a2');
  const idA1 = nos().find((n) => n.nivel === 3 && n.rotulo.includes('(A-1)')).id;
  const idA2 = nos().find((n) => n.nivel === 3 && n.rotulo.includes('(A-2)')).id;
  await clicar('linha', idA2 + '>R>AR-LC20-INST-Z16-001');
  ok('compartilhada sob A-2 seleciona 16', P.estado.selecao.arvore.chaves.size, 16);
  ok('sob A-1 a rota não fica marcada (16 de 32)', nos().find((n) => n.id === idA1 + '>R>AR-LC20-INST-Z16-001').sel, false);
  await clicar('linha', idA2 + '>R>AR-LC20-INST-Z16-001');
  await clicar('linha', idA1 + '>R>AR-LC20-INST-Z16-001');
  ok('compartilhada sob A-1 seleciona 32', P.estado.selecao.arvore.chaves.size, 32);
  ok('sob A-2 a rota fica marcada (16 de 16)', nos().find((n) => n.id === idA2 + '>R>AR-LC20-INST-Z16-001').sel, true);
  await clicar('linha', idA1 + '>R>AR-LC20-INST-Z16-001');

  // ---------- dica com evento de ponteiro de verdade ----------
  const elDica = document.getElementById('dica');
  ['pointermove', 'mousemove'].forEach((tipo) => {
    const Ev = tipo === 'pointermove' ? PointerEvent : MouseEvent;
    svgDe('linha', idA2 + '>R>AR-LC20-INST-Z16-001').dispatchEvent(new Ev(tipo, { bubbles: true, clientX: 300, clientY: 500 }));
  });
  await espera();
  ok('dica da rota aparece ao passar o ponteiro', !elDica.hidden && elDica.textContent.includes('Serviço da rota (outra data)') && elDica.textContent.includes('16 de 32'), true);
  elDica.hidden = true;

  // ---------- clique na balança: mesmo comportamento de hoje ----------
  await clicar('linha', idA2);
  ok('clique na balança A-2: ela + 16 próprios + 16 compartilhados', P.estado.selecao.arvore.chaves.size, 33);
  await clicar('linha', idA2);

  // ---------- rota de não vinculados ----------
  await P.aplicarExemplo('naovinc');
  const idRotaNv = 'D>REDUÇÃO>LINGOTAMENTO>NV>R>AR-LC05-INST-Z21-001';
  await clicar('linha', idRotaNv);
  ok('rota de 1 peso não vinculado seleciona 1', P.estado.selecao.arvore.chaves.size, 1);
  await clicar('linha', idRotaNv);

  // ---------- busca por código de rota (segmentador nativo) ----------
  const buscar = async (t) => {
    const campo = document.getElementById('fTag');
    campo.value = t;
    campo.dispatchEvent(new Event('input', { bubbles: true }));
    await espera(150);
    await arvore().runAsync();
  };
  await fechar();
  await buscar('AR-LC15-INST-Z17-001');
  ok('busca rota 100% compartilhada: 10 pesos', window.__conferencia.pesos, 10);
  await abrirTudo();
  ok('busca: rota sob C-13 e C-14, mesmo com as balanças fora do filtro',
    nos().filter((n) => n.nivel === 4).map((n) => [n.balancaLugar, n.nP]), [['Z17-BL-011 (C-13)', 10], ['Z17-BL-012 (C-14)', 10]]);
  ok('busca: balança fora do filtro fica sem selo', nos().filter((n) => n.nivel === 3).map((n) => n.comSelo), [false, false]);
  await buscar('AR-LC20-INST-Z16-001');
  await abrirTudo();
  ok('busca rota mista: 32 pesos', window.__conferencia.pesos, 32);
  ok('busca rota mista: sob A-1 e A-2', nos().filter((n) => n.nivel === 4).map((n) => [n.balancaLugar, n.nP, n.nTotalRota]),
    [['Z16-BL-011 (A-1)', 32, 32], ['Z16-BL-021 (A-2)', 16, 32]]);
  await buscar('Z16-BL-021 (A-2)');
  await abrirTudo();
  info('busca TAG de balança A-2: pesos no contexto (sem contar compartilhados 2×)', window.__conferencia.pesos);
  await buscar('');
  ok('busca limpa', window.__conferencia.pesos, 326);

  // ---------- cartão Vencidas filtra a árvore ----------
  await fechar();
  const cartaoItem = () => {
    const raiz = P.views.cartoes.scenegraph().root.items[0];
    const acha = (g) => {
      for (const m of g.items || []) {
        if (m.items && m.items[0] && m.items[0].datum && m.items[0].datum.Situacao === 'Vencida' && m.interactive !== false && m.marktype === 'rect') return m.items[0];
        for (const it of m.items || []) { if (it.items) { const a = acha(it); if (a) return a; } }
      }
      return null;
    };
    return acha(raiz);
  };
  cartaoItem()._svg.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true }));
  await espera(150);
  await P.views.cartoes.runAsync();
  ok('cartão Vencidas: árvore com 7 balanças e 59 pesos', [window.__conferencia.balancas, window.__conferencia.pesos], [7, 59]);
  await abrirTudo();
  ok('cartão Vencidas: rotas com peso vencido', new Set(nos().filter((n) => n.nivel === 4).map((n) => n.rota)).size, 4);
  info('cartão Vencidas: rotas', nos().filter((n) => n.nivel === 4).map((n) => [n.rota, n.nP, n.nV]));
  document.getElementById('limpar').click();
  await espera(300);
  ok('Limpar filtros', [window.__conferencia.balancas, window.__conferencia.pesos], [60, 326]);

  // ---------- árvore atual (para comparar) ----------
  P.estado.versao = 'atual';
  await P.aplicarExemplo('inicial');
  ok('árvore atual: totais', [window.__conferencia.balancas, window.__conferencia.pesos], [60, 326]);
  const areaAtual = (a) => { const x = arvore().data('nA').find((n) => n.area === a); return [x.nB, x.nP]; };
  info('árvore atual: PORTO e RETROPORTO (bal., pesos)', [areaAtual('PORTO'), areaAtual('RETROPORTO')]);
  await buscar('SCAL-LC15-Z17-BL-13P1');
  arvore().signal('alternados', arvore().data('nA').map((n) => '#' + n.id + '#').join(''));
  await arvore().runAsync();
  info('árvore atual, busca de 1 peso compartilhado: pesos no total / linhas de peso', [window.__conferencia.pesos, nos().filter((n) => n.nivel === 4).length]);
  await buscar('');
  P.estado.versao = 'nova';
  await P.aplicarExemplo('inicial');

  const falhas = res.filter((r) => !r.passou).length;
  console.log(`RESUMO ${res.length - falhas} de ${res.length} passaram`);
  window.__teste = res;
})().catch((e) => console.log('ERRO no teste: ' + (e && e.stack || e)));
