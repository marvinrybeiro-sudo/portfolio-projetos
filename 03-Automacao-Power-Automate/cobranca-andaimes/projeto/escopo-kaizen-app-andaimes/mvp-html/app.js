/* Protótipo do app de cobrança de andaimes (MVP em HTML, Kaizen).
   Tudo em memória, com dados fictícios. Só o perfil escolhido vai para o localStorage.
   Navegação por hash: #tela=<tela>&papel=<papel>[&id=AND-0001][&...parâmetros de demonstração]
   Telas: entrada, meus, detalhe, sr, painel, importar, contratada, sobre
   Papéis: jr, jr2, jr3, sr, sr2, coord, admin */
(function () {
  'use strict';

  // ---------------------------------------------------------------- erros visíveis
  window.addEventListener('error', function (ev) {
    var d = document.createElement('div');
    d.className = 'erro-js'; d.id = 'erro-js';
    d.textContent = 'Erro de JavaScript: ' + ev.message + ' (linha ' + ev.lineno + ')';
    document.body.insertBefore(d, document.body.firstChild);
    document.body.setAttribute('data-erro', '1');
  });

  // ---------------------------------------------------------------- utilitários
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function pad(n, t) { return String(n).padStart(t || 2, '0'); }
  // datas como texto 'AAAA-MM-DD' ou 'AAAA-MM-DDTHH:MM' (hora local, sem fuso)
  function dt(s) { var p = s.split(/[-T:]/).map(Number); return new Date(p[0], p[1] - 1, p[2], p[3] || 0, p[4] || 0); }
  function iso(d, comHora) {
    var s = d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
    return comHora ? s + 'T' + pad(d.getHours()) + ':' + pad(d.getMinutes()) : s;
  }
  function fData(s) { if (!s) return '—'; var d = dt(s); return pad(d.getDate()) + '/' + pad(d.getMonth() + 1) + '/' + d.getFullYear(); }
  function fDataHora(s) { var d = dt(s); return fData(s) + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes()); }
  function diasEntre(a, b) { return Math.round((dt(b.slice(0, 10)) - dt(a.slice(0, 10))) / 86400000); }
  var moeda = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });
  var num2 = new Intl.NumberFormat('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  function pct(a, b) { return b ? Math.round(100 * a / b) : 0; }
  function iniciais(nome) { return nome.split(' ').filter(function (p) { return /[A-Za-z]/.test(p[0]); }).map(function (p) { return p[0]; }).join('').slice(0, 2).toUpperCase() + (/\d+$/.exec(nome) || [''])[0]; }

  function rng(seed) {
    return function () {
      seed |= 0; seed = seed + 0x6D2B79F5 | 0;
      var t = Math.imul(seed ^ seed >>> 15, 1 | seed);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }

  // ---------------------------------------------------------------- cadastro fictício
  var PERFIS = {
    jr:    { nome: 'Gerente Jr 1', tipo: 'jr', papel: 'Gerente jr', areas: ['ÁREA A', 'ÁREA B'], desc: 'ÁREA A e ÁREA B' },
    jr2:   { nome: 'Gerente Jr 2', tipo: 'jr', papel: 'Gerente jr', areas: ['ÁREA C'], desc: 'ÁREA C' },
    jr3:   { nome: 'Gerente Jr 3', tipo: 'jr', papel: 'Gerente jr', areas: ['ÁREA D'], desc: 'ÁREA D' },
    sr:    { nome: 'Gerente Sr 1', tipo: 'sr', papel: 'Gerente sr', areas: ['ÁREA A', 'ÁREA B', 'ÁREA C'], desc: 'Vê as áreas do Gerente Jr 1 e do Gerente Jr 2 (A, B e C)' },
    sr2:   { nome: 'Gerente Sr 2', tipo: 'sr', papel: 'Gerente sr', areas: ['ÁREA D'], desc: 'Vê a área do Gerente Jr 3 (D)' },
    coord: { nome: 'Coordenação 1', tipo: 'coord', papel: 'Coordenação de contratos', areas: [], desc: 'Acompanha todas as áreas e as pendências de cadastro' },
    admin: { nome: 'Dono do app', tipo: 'admin', papel: 'Administrador', areas: [], desc: 'Importa a planilha da Contratada-C e administra o cadastro' }
  };
  var ORDEM_PERFIS = ['jr', 'jr2', 'jr3', 'sr', 'sr2', 'coord', 'admin'];
  var AREAS = [
    { area: 'ÁREA A', dir: 'DIRETORIA 1', jr: 'Gerente Jr 1', sr: 'Gerente Sr 1' },
    { area: 'ÁREA B', dir: 'DIRETORIA 1', jr: 'Gerente Jr 1', sr: 'Gerente Sr 1' },
    { area: 'ÁREA C', dir: 'DIRETORIA 1', jr: 'Gerente Jr 2', sr: 'Gerente Sr 1' },
    { area: 'ÁREA D', dir: 'DIRETORIA 2', jr: 'Gerente Jr 3', sr: 'Gerente Sr 2' },
    { area: 'ÁREA E', dir: 'DIRETORIA 2', jr: null, sr: null }
  ];
  function areaInfo(a) { return AREAS.filter(function (x) { return x.area === a; })[0]; }
  var CLASSES = ['HR NORMAL', 'HR EXTRA', 'PER.NOTURNO EX', 'RECOBRANÇA'];   // cobradas (R03); FIXO e HH ficam fora
  var PRECO = { 'HR NORMAL': 10.00, 'HR EXTRA': 13.50, 'PER.NOTURNO EX': 15.00, 'RECOBRANÇA': 8.00 }; // fictício
  var TIPOS = ['TORRE', 'BANCADA', 'GUARDA CORPO', 'PASSARELA', 'BALANÇO'];
  var DESCRICOES = [
    'Andaime para inspeção de tubulação', 'Acesso para troca de válvula', 'Pintura de estrutura metálica',
    'Manutenção de calha e cobertura', 'Acesso a painel elétrico elevado', 'Reparo de isolamento térmico',
    'Inspeção de duto de exaustão', 'Troca de lâmpadas em altura', 'Apoio à caldeiraria'
  ];
  var JUSTIFICATIVAS = [
    'Serviço de manutenção ainda em andamento; desmontar depois da parada.',
    'Aguardando a inspeção final da caldeiraria.',
    'Pintura prevista para a próxima quinzena usa o mesmo acesso.',
    'Equipe de elétrica ainda precisa do acesso ao painel.'
  ];

  var FECH = { ref: '10/2026', inicio: '2026-10-01', fim: '2026-10-31', prazo: '2026-11-16', arquivo: 'CONTRATADA_ANDAIMES_2026-10.xlsx' };

  // ---------------------------------------------------------------- dados do fechamento (52 linhas)
  function gerarLinhas(comDecisoes) {
    var R = rng(20261016);
    var dist = [];
    [['ÁREA A', 12], ['ÁREA B', 10], ['ÁREA C', 11], ['ÁREA D', 10], ['ÁREA E', 9]].forEach(function (p) { for (var k = 0; k < p[1]; k++) dist.push(p[0]); });
    for (var i = dist.length - 1; i > 0; i--) { var j = Math.floor(R() * (i + 1)); var t = dist[i]; dist[i] = dist[j]; dist[j] = t; }
    var linhas = dist.map(function (area, k) {
      var n = k + 1, r = R();
      var classe = r < 0.6 ? 'HR NORMAL' : r < 0.8 ? 'HR EXTRA' : r < 0.9 ? 'PER.NOTURNO EX' : 'RECOBRANÇA';
      var inicio = dt('2026-03-02'), dias = Math.floor(R() * 235);
      if (classe === 'RECOBRANÇA') dias = Math.floor(R() * 120);
      var mont = new Date(inicio.getTime() + dias * 86400000);
      var metr = Math.round((12 + R() * 168) * 2) / 2;
      var info = areaInfo(area);
      return {
        id: 'AND-' + pad(n, 4),               // TAG fictícia (no app real, o ID é o da lista)
        tag: 'AND-' + pad(n, 4),
        idKw: 'CTC-2026-' + pad(120 + n, 5),
        os: pad(4100 + n * 37, 6) + '.EX',
        tipo: TIPOS[Math.floor(R() * TIPOS.length)],
        classe: classe,
        montagem: iso(mont),
        solicitante: 'Solicitante ' + pad(1 + Math.floor(R() * 12)),
        descricao: DESCRICOES[Math.floor(R() * DESCRICOES.length)],
        metragem: metr,
        preco: PRECO[classe],
        valor: Math.round(metr * PRECO[classe] * 100) / 100,
        area: area, dir: info.dir,
        status: 'Montado', triagem: 'Enviar',
        decisoes: []
      };
    });
    if (comDecisoes) semearDecisoes(linhas);
    return linhas;
  }

  function semearDecisoes(linhas) {
    var quantos = { 'ÁREA A': 5, 'ÁREA B': 3, 'ÁREA C': 8, 'ÁREA D': 2 };
    var relogio = dt('2026-11-10T08:05');
    var c = 0;
    Object.keys(quantos).forEach(function (area) {
      var info = areaInfo(area);
      var doArea = linhas.filter(function (l) { return l.area === area; }).slice(0, quantos[area]);
      doArea.forEach(function (l, k) {
        relogio = new Date(relogio.getTime() + (12 + (c * 7) % 25) * 60000); c++;
        var manter = (k % 3 === 2);
        var dec = { tipo: manter ? 'Mantido' : 'Liberado', autor: info.jr, papel: 'jr', quando: iso(relogio, true), origem: 'app' };
        if (manter) { dec.justificativa = JUSTIFICATIVAS[c % JUSTIFICATIVAS.length]; dec.novaData = '2026-12-' + pad(4 + (c * 5) % 24); }
        l.decisoes.push(dec);
        // regra em validação (Q14 b): o sr alterou duas decisões do jr
        if ((area === 'ÁREA A' && k === 0) || (area === 'ÁREA C' && k === 2)) {
          var q = dt(area === 'ÁREA A' ? '2026-11-11T08:40' : '2026-11-11T09:15');
          if (dec.tipo === 'Liberado') {
            l.decisoes.push({ tipo: 'Mantido', autor: info.sr, papel: 'sr', quando: iso(q, true), origem: 'app', anterior: 'Liberado',
              justificativa: 'Mesmo andaime atende a parada da área vizinha; manter até o fim da parada.', novaData: '2026-11-30' });
          } else {
            l.decisoes.push({ tipo: 'Liberado', autor: info.sr, papel: 'sr', quando: iso(q, true), origem: 'app', anterior: 'Mantido' });
          }
        }
      });
    });
  }

  // ---------------------------------------------------------------- estado
  var S;
  function estadoInicial() {
    return {
      papel: null,
      hoje: '2026-11-11T10:00',
      linhas: gerarLinhas(true),
      fechamentos: [
        { ref: '09/2026', em: '2026-10-09T08:20', por: 'Dono do app', arquivo: 'CONTRATADA_ANDAIMES_2026-09.xlsx', linhas: 49, pendencias: 3, status: 'Encerrado' },
        { ref: '10/2026', em: '2026-11-09T08:05', por: 'Dono do app', arquivo: 'CONTRATADA_ANDAIMES_2026-10.xlsx', linhas: 52, pendencias: 5, status: 'Em decisão' }
      ],
      filtros: {},
      sel: {},
      lembretes: [],
      envioKw: null,
      relatorio: null
    };
  }
  S = estadoInicial();
  function fechamentoAberto() { return S.fechamentos.some(function (f) { return f.ref === FECH.ref; }); }
  function aposPrazo() { return S.hoje.slice(0, 10) > FECH.prazo; }
  function diasPrazo() { return diasEntre(S.hoje, FECH.prazo); }
  function textoPrazo() {
    var d = diasPrazo();
    if (d > 1) return 'Faltam ' + d + ' dias para 16/11';
    if (d === 1) return 'Falta 1 dia para 16/11';
    if (d === 0) return 'O prazo termina hoje (16/11)';
    return 'Prazo encerrado em 16/11';
  }
  function proximoHorario() { // relógio simulado: cada gravação avança 1 minuto
    var d = dt(S.hoje); d = new Date(d.getTime() + 60000); S.hoje = iso(d, true); return S.hoje;
  }

  // decisão vigente: a última do histórico; sem decisão depois do prazo, vale a regra contratual (liberado)
  function vigente(l) {
    if (l.decisoes.length) return l.decisoes[l.decisoes.length - 1];
    if (aposPrazo()) return { tipo: 'Liberado', autor: 'Regra do prazo', papel: 'prazo', quando: '2026-11-17T00:00', origem: 'prazo' };
    return null;
  }
  function statusDe(l) { var v = vigente(l); return v ? v.tipo : 'Pendente'; }
  function semResponsavel(l) { var a = areaInfo(l.area); return !a || !a.jr; }

  function perfil() { return PERFIS[S.papel]; }
  function linhasDoPerfil() {
    var p = perfil(); if (!p) return [];
    if (p.tipo === 'jr' || p.tipo === 'sr') return S.linhas.filter(function (l) { return p.areas.indexOf(l.area) >= 0; });
    return S.linhas.slice();
  }
  function podeDecidir(l) {
    var p = perfil(); if (!p || aposPrazo()) return false;
    if (p.tipo !== 'jr' && p.tipo !== 'sr') return false;
    if (p.tipo === 'jr' && bloqueadoPeloSr(l)) return false;
    return p.areas.indexOf(l.area) >= 0;
  }
  // Q14 (b), em validação: depois que o sr altera, o jr não sobrescreve
  function bloqueadoPeloSr(l) { var v = vigente(l); return !!(v && v.papel === 'sr'); }

  function registrarDecisao(ids, tipo, just, novaData) {
    var p = perfil(), quando = proximoHorario(), n = 0;
    ids.forEach(function (id) {
      var l = S.linhas.filter(function (x) { return x.id === id; })[0];
      if (!l || !podeDecidir(l)) return;
      var ant = vigente(l);
      var dec = { tipo: tipo, autor: p.nome, papel: p.tipo, quando: quando, origem: 'app' };
      if (ant) dec.anterior = ant.tipo;
      if (tipo === 'Mantido') { dec.justificativa = just; dec.novaData = novaData; }
      l.decisoes.push(dec); n++;
    });
    S.sel = {};
    return { n: n, quando: quando };
  }

  // ---------------------------------------------------------------- preferências (localStorage opcional)
  function lerPapelSalvo() { try { return localStorage.getItem('andaimes-mvp-papel'); } catch (e) { return null; } }
  function salvarPapel(p) { try { if (p) localStorage.setItem('andaimes-mvp-papel', p); else localStorage.removeItem('andaimes-mvp-papel'); } catch (e) { /* sem armazenamento */ } }

  // ---------------------------------------------------------------- navegação
  var MENU = {
    jr:    [['meus', 'Meus andaimes', 'lista']],
    sr:    [['sr', 'Minhas áreas', 'camadas']],
    coord: [['painel', 'Painel', 'grafico'], ['contratada', 'Lista para a Contratada-C', 'envio']],
    admin: [['importar', 'Importar planilha', 'upload'], ['painel', 'Painel', 'grafico'], ['contratada', 'Lista para a Contratada-C', 'envio']]
  };
  function menuDe(p) { return (MENU[p.tipo] || []).concat([['sobre', 'Sobre o protótipo', 'info']]); }
  function telaInicial(p) { return menuDe(p)[0][0]; }

  var ICONES = {
    lista: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
    camadas: '<path d="m12 2 9 5-9 5-9-5 9-5z"/><path d="m3 12 9 5 9-5"/><path d="m3 17 9 5 9-5"/>',
    grafico: '<path d="M3 3v18h18"/><path d="M7 16v-5M12 16V8M17 16v-9"/>',
    envio: '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/>',
    upload: '<path d="M12 21V9"/><path d="m7 14 5-5 5 5"/><path d="M5 3h14"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5h.01"/>',
    voltar: '<path d="m15 18-6-6 6-6"/>',
    check: '<path d="m5 12 5 5L20 7"/>',
    pausa: '<rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/>',
    sino: '<path d="M6 8a6 6 0 1 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>'
  };
  function ico(n) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ICONES[n] + '</svg>'; }

  function lerHash() {
    var o = {};
    location.hash.replace(/^#/, '').split('&').forEach(function (par) {
      if (!par) return; var i = par.indexOf('=');
      var k = decodeURIComponent(i < 0 ? par : par.slice(0, i)), v = i < 0 ? '1' : decodeURIComponent(par.slice(i + 1));
      o[k] = v;
    });
    return o;
  }
  function link(tela, extra) {
    var h = '#tela=' + tela + (S.papel ? '&papel=' + S.papel : '');
    Object.keys(extra || {}).forEach(function (k) { h += '&' + k + '=' + encodeURIComponent(extra[k]); });
    return h;
  }
  function ir(tela, extra) { var h = link(tela, extra); if (location.hash === h) render(); else location.hash = h; }

  var toastTimer;
  function aviso(msg) {
    var t = $('#toast'); t.textContent = msg; t.classList.add('visivel');
    clearTimeout(toastTimer); toastTimer = setTimeout(function () { t.classList.remove('visivel'); }, 6000);
  }

  // ---------------------------------------------------------------- componentes
  function selo(status, l) {
    var v = l ? vigente(l) : null;
    if (status === 'Pendente') return '<span class="selo selo--pendente">Pendente</span>';
    if (status === 'Liberado') return '<span class="selo selo--liberado">' + (v && v.origem === 'prazo' ? 'Liberado pelo prazo' : 'Liberado') + '</span>';
    if (status === 'Mantido') return '<span class="selo selo--mantido">Mantido</span>';
    return '<span class="selo selo--neutro">' + esc(status) + '</span>';
  }
  var SELO_VALIDACAO = '<span class="selo selo--validacao">Regra em validação no Kaizen</span>';
  function papelTxt(p) { return p === 'jr' ? 'gerente jr' : p === 'sr' ? 'gerente sr' : p === 'prazo' ? 'regra do prazo' : p; }

  function kpiPrazo() {
    var d = diasPrazo();
    return '<div class="kpi kpi--prazo"><div class="t">Prazo de decisão</div><div class="v">' + esc(textoPrazo()) + '</div>' +
      '<div class="d">' + (d >= 0 ? 'Sem decisão até 16/11, vale a regra do contrato: liberado' : 'Pendentes passaram a liberados pela regra do contrato') + '</div></div>';
  }
  function contar(ls) {
    var c = { total: ls.length, Pendente: 0, Liberado: 0, Mantido: 0 };
    ls.forEach(function (l) { c[statusDe(l)]++; });
    c.decididos = c.Liberado + c.Mantido; return c;
  }

  function filtrar(ls) {
    var f = S.filtros;
    var b = (f.busca || '').trim().toUpperCase();
    return ls.filter(function (l) {
      if (f.area && l.area !== f.area) return false;
      if (f.status && statusDe(l) !== f.status) return false;
      if (f.classe && l.classe !== f.classe) return false;
      if (b && l.tag.toUpperCase().indexOf(b) < 0 && l.os.toUpperCase().indexOf(b) < 0) return false;
      return true;
    });
  }

  function opcoes(lista, atual, todos) {
    return '<option value="">' + esc(todos) + '</option>' + lista.map(function (v) {
      return '<option value="' + esc(v) + '"' + (v === atual ? ' selected' : '') + '>' + esc(v) + '</option>';
    }).join('');
  }
  function blocoFiltros(areas) {
    var f = S.filtros;
    return '<form class="filtros" id="filtros" role="search" onsubmit="return false">' +
      '<div class="campo campo-busca"><label class="rotulo-campo" for="f-busca">Buscar por TAG ou N° OS</label>' +
      '<input class="entrada" id="f-busca" type="search" placeholder="Ex.: AND-0012 ou 004544.EX" value="' + esc(f.busca || '') + '"></div>' +
      (areas.length > 1 ? '<div class="campo"><label class="rotulo-campo" for="f-area">Área</label><select class="entrada" id="f-area">' + opcoes(areas, f.area, 'Todas as áreas') + '</select></div>' : '') +
      '<div class="campo"><label class="rotulo-campo" for="f-status">Decisão</label><select class="entrada" id="f-status">' + opcoes(['Pendente', 'Liberado', 'Mantido'], f.status, 'Todas') + '</select></div>' +
      '<div class="campo"><label class="rotulo-campo" for="f-classe">Classificação</label><select class="entrada" id="f-classe">' + opcoes(CLASSES, f.classe, 'Todas') + '</select></div>' +
      '<div class="campo acao-filtro"><button type="button" class="btn btn--contorno" id="f-limpar">Limpar filtros</button></div>' +
      '</form>';
  }

  // tabela de andaimes (vira cartões no celular)
  function tabelaAndaimes(ls, o) {
    o = o || {};
    if (!ls.length) return '<div class="tabela-caixa"><p class="vazio">Nenhum andaime com estes filtros.</p></div>';
    var podeSel = o.selecionavel && !aposPrazo();
    var todosSel = podeSel && ls.every(function (l) { return S.sel[l.id]; });
    var h = '<div class="tabela-caixa"><table class="tab"><thead><tr>' +
      (podeSel ? '<th class="c-sel"><label class="check"><input type="checkbox" data-sel-todos="' + esc(ls.map(function (l) { return l.id; }).join(',')) + '"' + (todosSel ? ' checked' : '') + '><span class="vh">Selecionar todos desta lista</span></label></th>' : '') +
      '<th>TAG</th><th>N° OS</th>' + (o.area ? '<th>Área</th>' : '') + '<th>Tipo</th><th>Classificação</th><th>Montagem</th><th class="n">Vigência</th><th class="n">Valor</th><th>Decisão</th>' +
      (o.decisor ? '<th>Decidido por</th>' : '') + '<th><span class="vh">Ação</span></th></tr></thead><tbody>';
    ls.forEach(function (l) {
      var v = vigente(l), st = statusDe(l), sel = !!S.sel[l.id];
      h += '<tr' + (sel ? ' class="selecionada"' : '') + '>' +
        (podeSel ? '<td class="c-sel"><label class="check"><input type="checkbox" data-sel="' + l.id + '"' + (sel ? ' checked' : '') + '><span class="vh">Selecionar ' + l.tag + '</span></label></td>' : '') +
        '<td class="c-tag"><a class="tag" href="' + link('detalhe', { id: l.id }) + '">' + l.tag + '</a></td>' +
        '<td data-rotulo="N° OS" class="mono">' + l.os + '</td>' +
        (o.area ? '<td data-rotulo="Área">' + l.area + '</td>' : '') +
        '<td data-rotulo="Tipo">' + l.tipo + '</td>' +
        '<td data-rotulo="Classificação">' + l.classe + '</td>' +
        '<td data-rotulo="Montagem">' + fData(l.montagem) + '</td>' +
        '<td data-rotulo="Vigência" class="n">' + vigencia(l) + ' dias</td>' +
        '<td data-rotulo="Valor" class="n">' + moeda.format(l.valor) + '</td>' +
        '<td class="c-status">' + selo(st, l) + '</td>' +
        (o.decisor ? '<td data-rotulo="Decidido por">' + (v ? esc(v.autor) + (v.papel === 'sr' && v.anterior ? ' <span class="selo selo--papel">alterou o jr</span>' : '') : '—') + '</td>' : '') +
        '<td class="c-acao"><a class="btn btn--contorno btn--peq" href="' + link('detalhe', { id: l.id }) + '">Abrir<span class="vh"> ' + l.tag + '</span></a></td>' +
        '</tr>';
    });
    return h + '</tbody></table></div>';
  }
  function botaoSelPend(ls) {
    var pend = ls.filter(function (l) { return statusDe(l) === 'Pendente' && podeDecidir(l); });
    if (!pend.length) return '';
    return '<button type="button" class="btn btn--link btn-sel-pend" data-sel-pend="' + pend.map(function (l) { return l.id; }).join(',') + '">Selecionar os ' + pend.length + ' pendentes</button>';
  }
  function vigencia(l) { return diasEntre(l.montagem, FECH.fim) + 1; }

  function barraLote() {
    var ids = Object.keys(S.sel).filter(function (k) { return S.sel[k]; });
    if (!ids.length || aposPrazo()) return '';
    return '<div class="barra-lote" role="region" aria-label="Decisão em lote">' +
      '<span><b>' + ids.length + '</b> ' + (ids.length === 1 ? 'andaime selecionado' : 'andaimes selecionados') + '</span>' +
      '<div class="acoes">' +
      '<button type="button" class="btn btn--sucesso" id="lote-liberar">' + ico('check') + 'Liberar desmontagem (' + ids.length + ')</button>' +
      '<button type="button" class="btn btn--contorno" id="lote-manter">Manter (' + ids.length + ')</button>' +
      '<button type="button" class="btn btn--contorno" id="lote-limpar">Limpar seleção</button>' +
      '</div></div>';
  }

  function semFechamento() {
    return '<div class="alerta alerta--aviso"><b>Nenhum fechamento aberto</b><p>O fechamento ' + FECH.ref + ' ainda não foi importado. O dono do app importa a planilha da Contratada-C no dia 09; depois disso os andaimes aparecem aqui.</p></div>';
  }

  // ---------------------------------------------------------------- telas
  var TELAS = {};

  TELAS.entrada = function () {
    var atual = S.papel || lerPapelSalvo() || 'jr';
    var h = '<div class="entrada-tela"><div class="cartao">' +
      '<div class="ms-simulado"><span class="ms-quadrado" aria-hidden="true"><i></i><i></i><i></i><i></i></span><div><b>Entrar com a conta Microsoft 365</b><div class="nota">Simulação do login. Nenhuma conta real é usada e não há senha.</div></div></div>' +
      '<h1>Entrar como</h1><p class="nota mt" style="margin-top:6px">No app real, o perfil vem da conta corporativa e do cadastro de áreas e responsáveis. Aqui você escolhe para ver cada visão.</p>' +
      '<form id="form-entrada" onsubmit="return false"><fieldset class="perfis"><legend class="vh">Perfil</legend>';
    ORDEM_PERFIS.forEach(function (k) {
      var p = PERFIS[k];
      h += '<label class="perfil"><input type="radio" name="perfil" value="' + k + '"' + (k === atual ? ' checked' : '') + '>' +
        '<span class="avatar" aria-hidden="true">' + iniciais(p.nome) + '</span>' +
        '<span><b>' + p.nome + ' · ' + p.papel + '</b><span class="desc">' + p.desc + '</span></span></label>';
    });
    h += '</fieldset><button class="btn" type="submit" id="btn-entrar">Entrar</button></form></div>' +
      '<p class="nota mt">Dados fictícios: 5 áreas (ÁREA A a ÁREA E), ' + S.linhas.length + ' andaimes no fechamento ' + FECH.ref + ' e gerentes com nomes genéricos.</p></div>';
    return h;
  };

  TELAS.meus = function () {
    var p = perfil();
    if (!fechamentoAberto()) return cabTela('Meus andaimes', 'Fechamento ' + FECH.ref) + semFechamento();
    var meus = linhasDoPerfil(), c = contar(meus), vis = filtrar(meus);
    var h = cabTela('Meus andaimes', 'Fechamento ' + FECH.ref + ' · ' + p.areas.join(' e ') + ' · prazo de decisão 16/11/2026');
    if (aposPrazo()) h += '<div class="alerta alerta--aviso"><b>Prazo encerrado</b><p>As decisões estão fechadas. Os andaimes sem decisão foram liberados pela regra do contrato e entraram na lista enviada à Contratada-C.</p></div>';
    h += '<div class="kpis">' +
      '<div class="kpi kpi--pendente"><div class="t">Pendentes</div><div class="v">' + c.Pendente + ' <small>de ' + c.total + '</small></div><div class="d">Precisam da sua decisão</div></div>' +
      kpiPrazo() +
      '<div class="kpi kpi--liberado"><div class="t">Liberados</div><div class="v">' + c.Liberado + '</div><div class="d">Vão para a lista da Contratada-C</div></div>' +
      '<div class="kpi kpi--mantido"><div class="t">Mantidos</div><div class="v">' + c.Mantido + '</div><div class="d">Com justificativa e nova data</div></div>' +
      '</div>';
    h += blocoFiltros(p.areas);
    p.areas.forEach(function (a) {
      if (S.filtros.area && S.filtros.area !== a) return;
      var doArea = vis.filter(function (l) { return l.area === a; });
      var ca = contar(meus.filter(function (l) { return l.area === a; }));
      h += '<section class="grupo" aria-labelledby="g-' + a.slice(-1) + '"><div class="grupo-cab"><h2 id="g-' + a.slice(-1) + '">' + a + '</h2>' +
        '<span class="nota">' + ca.total + ' andaimes · ' + ca.Pendente + ' pendentes' + (doArea.length !== ca.total ? ' · ' + doArea.length + ' com estes filtros' : '') + '</span>' + botaoSelPend(doArea) + '</div>' +
        tabelaAndaimes(doArea, { selecionavel: true }) + '</section>';
    });
    return h + barraLote();
  };

  TELAS.sr = function () {
    var p = perfil();
    if (!fechamentoAberto()) return cabTela('Minhas áreas', 'Fechamento ' + FECH.ref) + semFechamento();
    var meus = linhasDoPerfil(), c = contar(meus), vis = filtrar(meus);
    var alteradas = meus.filter(function (l) { var v = vigente(l); return v && v.papel === 'sr'; }).length;
    var h = cabTela('Minhas áreas', 'Fechamento ' + FECH.ref + ' · ' + p.areas.join(', ') + ' · decisões dos gerentes jr');
    h += '<div class="alerta alerta--validacao">' + SELO_VALIDACAO + '<p style="margin-top:6px"><b>Q14, recomendação (b):</b> o gerente jr decide; o gerente sr vê todas as áreas dele e pode alterar a decisão até 16/11. A decisão anterior continua no histórico e o jr é avisado. A regra ainda depende da decisão do Kaizen.</p></div>';
    h += '<div class="kpis">' +
      '<div class="kpi kpi--pendente"><div class="t">Pendentes</div><div class="v">' + c.Pendente + ' <small>de ' + c.total + '</small></div><div class="d">Ainda sem decisão do jr</div></div>' +
      kpiPrazo() +
      '<div class="kpi kpi--liberado"><div class="t">Decididos</div><div class="v">' + c.decididos + ' <small>' + pct(c.decididos, c.total) + '%</small></div><div class="d">' + c.Liberado + ' liberados · ' + c.Mantido + ' mantidos</div></div>' +
      '<div class="kpi kpi--mantido"><div class="t">Alterados por você</div><div class="v">' + alteradas + '</div><div class="d">Decisões do jr revisadas</div></div>' +
      '</div>';
    h += '<div class="areas-grade">';
    p.areas.forEach(function (a) {
      var ca = contar(meus.filter(function (l) { return l.area === a; })), info = areaInfo(a);
      h += '<div class="area-cartao"><b>' + a + '</b><span class="nota">Gerente jr: ' + esc(info.jr || 'sem cadastro') + '</span>' +
        '<div class="pct"><div class="progresso" role="img" aria-label="' + pct(ca.decididos, ca.total) + '% decidido"><span style="width:' + pct(ca.decididos, ca.total) + '%"></span></div><b>' + pct(ca.decididos, ca.total) + '%</b></div>' +
        '<div class="linha"><span>' + ca.decididos + ' de ' + ca.total + ' decididos</span><span>' + ca.Pendente + ' pendentes</span></div></div>';
    });
    h += '</div>';
    h += blocoFiltros(p.areas);
    p.areas.forEach(function (a) {
      if (S.filtros.area && S.filtros.area !== a) return;
      var doArea = vis.filter(function (l) { return l.area === a; });
      h += '<section class="grupo"><div class="grupo-cab"><h2>' + a + '</h2><span class="nota">Gerente jr: ' + esc(areaInfo(a).jr) + ' · ' + doArea.length + ' andaimes</span>' + botaoSelPend(doArea) + '</div>' +
        tabelaAndaimes(doArea, { selecionavel: true, decisor: true }) + '</section>';
    });
    return h + barraLote();
  };

  TELAS.detalhe = function (q) {
    var l = S.linhas.filter(function (x) { return x.id === q.id; })[0];
    var p = perfil();
    var voltar = telaInicial(p) === 'importar' ? 'painel' : telaInicial(p);
    if (p.tipo === 'jr' && l) voltar = 'meus';
    if (p.tipo === 'sr' && l) voltar = 'sr';
    var nomeVoltar = { meus: 'Meus andaimes', sr: 'Minhas áreas', painel: 'Painel', contratada: 'Lista para a Contratada-C' }[q.de || voltar] || 'Início';
    var trilha = '<nav class="trilha" aria-label="Trilha"><a href="' + link(q.de || voltar) + '">' + ico('voltar').replace('<svg', '<svg width="14" height="14" style="vertical-align:-2px"') + ' Voltar para ' + nomeVoltar + '</a></nav>';
    if (!l) return trilha + '<div class="alerta alerta--erro"><b>Andaime não encontrado</b><p>Confira o endereço. Exemplo: #tela=detalhe&amp;papel=jr&amp;id=AND-0025.</p></div>';
    if ((p.tipo === 'jr' || p.tipo === 'sr') && p.areas.indexOf(l.area) < 0) {
      return trilha + '<div class="alerta alerta--erro"><b>Este andaime não é da sua área</b><p>' + l.tag + ' é da ' + l.area + '. No app real, o filtro da tela não é segurança: a restrição vem da permissão no SharePoint (Q13).</p></div>';
    }
    var v = vigente(l), st = statusDe(l), info = areaInfo(l.area);
    var h = trilha + '<div class="tela-cab"><div><h1>' + l.tag + ' ' + selo(st, l) + '</h1><p class="sub">' + l.area + ' · ' + esc(l.descricao) + '</p></div></div>';
    h += '<div class="detalhe-andaime">';
    h += '<section class="cartao d-dados" aria-labelledby="h-dados"><h2 id="h-dados">Dados da linha (planilha da Contratada-C)</h2><dl class="dados">' +
      dd('TAG', l.tag) + dd('N° OS', l.os) + dd('ID ANDAIME', l.idKw) +
      dd('Tipo de andaime', l.tipo) + dd('Classificação', l.classe) + dd('Status na Contratada-C', l.status) +
      dd('Data de montagem', fData(l.montagem)) + dd('Vigência', vigencia(l) + ' dias até 31/10') + dd('Solicitante', l.solicitante) +
      dd('Metragem', num2.format(l.metragem) + ' ml') + dd('Preço', moeda.format(l.preco) + '/ml') + dd('Valor no mês', '<b>' + moeda.format(l.valor) + '</b>') +
      dd('Área', l.area + ' · ' + l.dir) + dd('Responsáveis', esc(info.jr || 'sem gerente jr') + ' / ' + esc(info.sr || 'sem gerente sr')) + dd('Fechamento', FECH.ref) +
      '<div class="largo"><dt>Descrição</dt><dd>' + esc(l.descricao) + '</dd></div></dl></section>';

    // decisão
    h += '<section class="cartao d-dec" aria-labelledby="h-dec"><h2 id="h-dec">Decisão</h2>';
    h += '<div class="decisao-atual">Decisão atual: ' + selo(st, l) + (v ? '<span class="nota">por ' + esc(v.autor) + ' (' + papelTxt(v.papel) + ') em ' + fDataHora(v.quando) + '</span>' : '<span class="nota">' + esc(textoPrazo()) + '</span>') + '</div>';
    if (v && v.tipo === 'Mantido') h += '<p class="mb"><b>Justificativa:</b> ' + esc(v.justificativa) + '<br><b>Nova data prevista:</b> ' + fData(v.novaData) + '</p>';
    if (podeDecidir(l)) {
      var srAltera = p.tipo === 'sr' && v && v.papel === 'jr';
      if (p.tipo === 'sr') h += '<div class="alerta alerta--validacao">' + SELO_VALIDACAO + '<p style="margin-top:6px">' + (srAltera ? 'Você pode alterar a decisão do ' + esc(v.autor) + ' até 16/11. A decisão dele continua no histórico e ele recebe um aviso.' : 'Como gerente sr, você também pode decidir os itens das áreas dos seus jr até 16/11.') + '</p></div>';
      var rotLib = v ? (v.tipo === 'Liberado' ? null : 'Alterar para liberar desmontagem') : 'Liberar desmontagem';
      var rotMan = v ? (v.tipo === 'Mantido' ? 'Alterar justificativa ou data' : 'Alterar para manter') : 'Manter andaime';
      h += '<div class="acoes">' +
        (rotLib ? '<button type="button" class="btn btn--sucesso" id="d-liberar">' + ico('check') + rotLib + '</button>' : '') +
        '<button type="button" class="btn btn--contorno" id="d-manter" aria-expanded="false" aria-controls="form-manter">' + rotMan + '</button></div>';
      var hojeD = S.hoje.slice(0, 10);
      h += '<form class="form-manter" id="form-manter" hidden novalidate onsubmit="return false">' +
        '<p class="nota">Manter exige justificativa e nova data prevista de desmontagem (F04).</p>' +
        '<div class="campo"><label class="rotulo-campo" for="m-just">Justificativa (obrigatória)</label>' +
        '<textarea class="entrada" id="m-just" rows="3" aria-describedby="m-just-ajuda m-just-erro">' + (v && v.tipo === 'Mantido' ? esc(v.justificativa) : '') + '</textarea>' +
        '<p class="ajuda" id="m-just-ajuda">Diga por que o andaime ainda é necessário. Mínimo de 15 caracteres.</p><p class="erro" id="m-just-erro" hidden></p></div>' +
        '<div class="campo" style="max-width:260px"><label class="rotulo-campo" for="m-data">Nova data prevista (obrigatória)</label>' +
        '<input class="entrada" type="date" id="m-data" min="' + iso(new Date(dt(hojeD).getTime() + 86400000)) + '" value="' + (v && v.tipo === 'Mantido' ? v.novaData : '') + '" aria-describedby="m-data-erro"><p class="erro" id="m-data-erro" hidden></p></div>' +
        '<div class="acoes"><button type="button" class="btn" id="m-salvar">Salvar decisão de manter</button><button type="button" class="btn btn--contorno" id="m-cancelar">Cancelar</button></div></form>';
    } else if (!aposPrazo() && p.tipo === 'jr' && bloqueadoPeloSr(l)) {
      h += '<div class="alerta alerta--validacao">' + SELO_VALIDACAO + '<p style="margin-top:6px">O ' + esc(v.autor) + ' alterou a sua decisão. Pela recomendação (b) da Q14, a decisão do gerente sr prevalece; para mudar, fale com ele até 16/11.</p></div>';
    } else if (aposPrazo()) {
      h += '<p class="nota">O prazo terminou em 16/11/2026. As decisões estão fechadas.</p>';
    } else if (p.tipo === 'coord' || p.tipo === 'admin') {
      h += '<p class="nota">Somente leitura. Quem decide são o gerente jr e o gerente sr da área.</p>';
    }
    h += '</section>';

    // histórico
    h += '<section class="cartao d-hist" aria-labelledby="h-hist"><h2 id="h-hist">Histórico de decisões</h2>';
    var hist = l.decisoes.slice();
    if (!l.decisoes.length && aposPrazo()) hist.push(v);
    if (!hist.length) h += '<p class="nota">Ainda não há decisões. Nenhuma decisão é apagada: cada alteração entra como um registro novo.</p>';
    else {
      h += '<ol class="historico">';
      hist.slice().reverse().forEach(function (d) {
        h += '<li><div class="quando">' + fDataHora(d.quando) + '</div>' +
          '<div class="oque"><b>' + esc(d.autor) + '</b><span class="selo selo--papel">' + papelTxt(d.papel) + '</span>' + selo(d.tipo, d.origem === 'prazo' ? l : null) + '</div>' +
          (d.anterior ? '<div class="anterior">Alterou de ' + d.anterior + ' para ' + d.tipo + '</div>' : '') +
          (d.tipo === 'Mantido' ? '<div class="just">“' + esc(d.justificativa) + '”<br><span class="nota">Nova data prevista: ' + fData(d.novaData) + '</span></div>' : '') +
          (d.origem === 'prazo' ? '<div class="anterior">Sem decisão até 16/11: liberado pela regra do contrato.</div>' : '') +
          '</li>';
      });
      h += '</ol>';
    }
    h += '<p class="nota mt">O histórico guarda quem, quando, o quê e o papel (jr ou sr). O usuário não consegue excluir uma decisão (N04).</p></section></div>';
    return h;
  };
  function dd(t, v) { return '<div><dt>' + t + '</dt><dd>' + v + '</dd></div>'; }

  TELAS.painel = function () {
    if (!fechamentoAberto()) return cabTela('Painel da coordenação', 'Fechamento ' + FECH.ref) + semFechamento();
    var ls = S.linhas, c = contar(ls), sem = ls.filter(semResponsavel);
    var h = cabTela('Painel da coordenação', 'Fechamento ' + FECH.ref + ' · situação em ' + fDataHora(S.hoje),
      aposPrazo() ? '' : '<button type="button" class="btn" id="btn-lembrar">' + ico('sino') + 'Lembrar gerentes</button>');
    h += '<div class="kpis">' +
      '<div class="kpi"><div class="t">Andaimes no fechamento</div><div class="v">' + c.total + '</div><div class="d">Todos marcados para análise (triagem)</div></div>' +
      '<div class="kpi kpi--liberado"><div class="t">Decididos</div><div class="v">' + c.decididos + ' <small>' + pct(c.decididos, c.total) + '%</small></div><div class="d">' + c.Liberado + ' liberados · ' + c.Mantido + ' mantidos</div></div>' +
      '<div class="kpi kpi--pendente"><div class="t">Pendentes</div><div class="v">' + c.Pendente + '</div><div class="d">' + esc(textoPrazo()) + '</div></div>' +
      '<div class="kpi kpi--alerta"><div class="t">Sem responsável</div><div class="v">' + sem.length + ' <small>' + pct(sem.length, c.total) + '%</small></div><div class="d">Cadastro de área faltando</div></div>' +
      '</div>';
    if (S.lembretes.length) {
      h += '<div class="alerta alerta--sucesso"><b>Lembrete simulado registrado</b><p>Nenhum e-mail foi enviado. No app real, o fluxo manda a notificação com link para cada gerente com pendências.</p><ul class="lista-simples mt" style="margin-top:8px">' +
        S.lembretes.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul></div>';
    }
    // por área
    h += '<section class="bloco" aria-labelledby="h-areas"><div class="grupo-cab"><h2 id="h-areas">Andamento por área</h2></div><div class="tabela-caixa"><table class="tab"><thead><tr><th>Área</th><th>Gerente jr</th><th>Gerente sr</th><th class="n">Total</th><th class="n">Decididos</th><th class="n">Pendentes</th><th>Percentual decidido</th></tr></thead><tbody>';
    AREAS.forEach(function (a) {
      var ca = contar(ls.filter(function (l) { return l.area === a.area; })), pc = pct(ca.decididos, ca.total);
      h += '<tr><td class="c-tag"><b>' + a.area + '</b></td>' +
        '<td data-rotulo="Gerente jr">' + (a.jr ? esc(a.jr) : '<span class="selo selo--erro">Sem cadastro</span>') + '</td>' +
        '<td data-rotulo="Gerente sr">' + (a.sr ? esc(a.sr) : '<span class="selo selo--erro">Sem cadastro</span>') + '</td>' +
        '<td data-rotulo="Total" class="n">' + ca.total + '</td><td data-rotulo="Decididos" class="n">' + ca.decididos + '</td><td data-rotulo="Pendentes" class="n">' + ca.Pendente + '</td>' +
        '<td data-rotulo="Percentual decidido"><div class="pct"><div class="progresso" aria-hidden="true"><span style="width:' + pc + '%"></span></div><b>' + pc + '%</b></div></td></tr>';
    });
    h += '</tbody><tfoot><tr><td class="c-tag">Total</td><td data-rotulo="">&nbsp;</td><td data-rotulo="">&nbsp;</td><td data-rotulo="Total" class="n">' + c.total + '</td><td data-rotulo="Decididos" class="n">' + c.decididos + '</td><td data-rotulo="Pendentes" class="n">' + c.Pendente + '</td><td data-rotulo="Percentual decidido"><b>' + pct(c.decididos, c.total) + '%</b></td></tr></tfoot></table></div></section>';

    // sem responsável
    h += '<section class="bloco mt" aria-labelledby="h-sem"><div class="grupo-cab"><h2 id="h-sem">Linhas sem responsável</h2><span class="nota">' + sem.length + ' linhas não chegam a ninguém até o cadastro ser corrigido (R04)</span></div>';
    h += '<div class="alerta alerta--erro"><b>ÁREA E sem gerente jr e sem gerente sr</b><p>Peça ao dono do app para cadastrar os responsáveis da ÁREA E (F11). As linhas continuam aqui; elas não somem.</p></div>';
    h += '<div class="tabela-caixa"><table class="tab"><thead><tr><th>TAG</th><th>N° OS</th><th>Área</th><th>Classificação</th><th class="n">Valor</th><th>Motivo</th><th><span class="vh">Ação</span></th></tr></thead><tbody>';
    sem.forEach(function (l) {
      h += '<tr><td class="c-tag"><a class="tag" href="' + link('detalhe', { id: l.id, de: 'painel' }) + '">' + l.tag + '</a></td><td data-rotulo="N° OS" class="mono">' + l.os + '</td><td data-rotulo="Área">' + l.area + '</td><td data-rotulo="Classificação">' + l.classe + '</td><td data-rotulo="Valor" class="n">' + moeda.format(l.valor) + '</td>' +
        '<td class="c-status"><span class="selo selo--erro">Cadastro faltando</span></td><td class="c-acao"><a class="btn btn--contorno btn--peq" href="' + link('detalhe', { id: l.id, de: 'painel' }) + '">Abrir<span class="vh"> ' + l.tag + '</span></a></td></tr>';
    });
    h += '</tbody></table></div></section>';

    // mantidos
    var mant = ls.filter(function (l) { return statusDe(l) === 'Mantido'; });
    h += '<section class="bloco mt" aria-labelledby="h-mant"><div class="grupo-cab"><h2 id="h-mant">Mantidos e justificativas</h2><span class="nota">' + mant.length + ' andaimes</span></div>';
    if (!mant.length) h += '<div class="tabela-caixa"><p class="vazio">Nenhum andaime mantido até agora.</p></div>';
    else {
      h += '<div class="tabela-caixa"><table class="tab"><thead><tr><th>TAG</th><th>Área</th><th>Decidido por</th><th>Nova data</th><th>Justificativa</th></tr></thead><tbody>';
      mant.forEach(function (l) {
        var v = vigente(l);
        h += '<tr><td class="c-tag"><a class="tag" href="' + link('detalhe', { id: l.id, de: 'painel' }) + '">' + l.tag + '</a></td><td data-rotulo="Área">' + l.area + '</td><td data-rotulo="Decidido por">' + esc(v.autor) + ' (' + papelTxt(v.papel) + ')</td><td data-rotulo="Nova data">' + fData(v.novaData) + '</td><td data-rotulo="Justificativa" class="c-texto">' + esc(v.justificativa) + '</td></tr>';
      });
      h += '</tbody></table></div>';
    }
    return h + '</section>';
  };

  TELAS.contratada = function () {
    if (!fechamentoAberto()) return cabTela('Lista para a Contratada-C', 'Fechamento ' + FECH.ref) + semFechamento();
    var lib = S.linhas.filter(function (l) { return statusDe(l) === 'Liberado'; });
    var c = contar(S.linhas);
    var h = cabTela('Lista para a Contratada-C', 'Andaimes liberados para desmontagem · fechamento ' + FECH.ref,
      '<div class="acoes"><button type="button" class="btn" id="btn-csv">' + ico('envio') + 'Exportar CSV</button><button type="button" class="btn btn--contorno" id="btn-enviar-contratada"' + (aposPrazo() ? '' : ' disabled') + '>Enviar à Contratada-C</button></div>');
    if (aposPrazo()) h += '<div class="alerta alerta--sucesso"><b>Lista final</b><p>O prazo terminou. A lista inclui os andaimes liberados pelos gerentes e os ' + S.linhas.filter(function (l) { var v = vigente(l); return v && v.origem === 'prazo'; }).length + ' liberados pela regra do prazo. A Contratada-C recebe por e-mail ou arquivo; ela não acessa o app.</p></div>';
    else h += '<div class="alerta alerta--aviso"><b>Prévia parcial</b><p>Até 16/11 a lista muda conforme os gerentes decidem. A lista final sai depois do prazo e inclui os pendentes, liberados pela regra do contrato. ' + c.Pendente + ' andaimes ainda estão pendentes.</p></div>';
    if (S.envioKw) h += '<div class="alerta alerta--sucesso"><b>Envio simulado</b><p>' + esc(S.envioKw) + '</p></div>';
    h += '<div class="kpis"><div class="kpi kpi--liberado"><div class="t">Liberados</div><div class="v">' + lib.length + ' <small>de ' + c.total + '</small></div><div class="d">Entram na lista da Contratada-C</div></div>' +
      '<div class="kpi kpi--mantido"><div class="t">Mantidos</div><div class="v">' + c.Mantido + '</div><div class="d">Ficam fora da lista</div></div>' +
      '<div class="kpi kpi--pendente"><div class="t">Pendentes</div><div class="v">' + c.Pendente + '</div><div class="d">' + esc(textoPrazo()) + '</div></div>' +
      '<div class="kpi"><div class="t">Metragem liberada</div><div class="v">' + num2.format(lib.reduce(function (s, l) { return s + l.metragem; }, 0)) + ' <small>ml</small></div><div class="d">' + moeda.format(lib.reduce(function (s, l) { return s + l.valor; }, 0)) + ' no mês</div></div></div>';
    if (!lib.length) return h + '<div class="tabela-caixa"><p class="vazio">Nenhum andaime liberado ainda.</p></div>';
    h += '<div class="tabela-caixa"><table class="tab"><thead><tr><th>ID ANDAIME</th><th>TAG</th><th>N° OS</th><th>Área</th><th>Tipo</th><th class="n">Metragem</th><th>Liberado em</th><th>Por</th></tr></thead><tbody>';
    lib.forEach(function (l) {
      var v = vigente(l);
      h += '<tr><td class="c-tag mono">' + l.idKw + '</td><td data-rotulo="TAG"><a href="' + link('detalhe', { id: l.id, de: 'contratada' }) + '">' + l.tag + '</a></td><td data-rotulo="N° OS" class="mono">' + l.os + '</td><td data-rotulo="Área">' + l.area + '</td><td data-rotulo="Tipo">' + l.tipo + '</td>' +
        '<td data-rotulo="Metragem" class="n">' + num2.format(l.metragem) + ' ml</td><td data-rotulo="Liberado em">' + fDataHora(v.quando) + '</td><td data-rotulo="Por">' + (v.origem === 'prazo' ? 'Regra do prazo' : esc(v.autor) + ' (' + papelTxt(v.papel) + ')') + '</td></tr>';
    });
    return h + '</tbody></table></div>';
  };

  function exportarCsv() {
    var lib = S.linhas.filter(function (l) { return statusDe(l) === 'Liberado'; });
    var cab = ['FECHAMENTO', 'ID ANDAIME', 'TAG', 'N° OS', 'AREA', 'TIPO DE ANDAIME', 'METRAGEM (ml)', 'DECISAO', 'DECIDIDO EM', 'ORIGEM'];
    var linhas = [cab.join(';')].concat(lib.map(function (l) {
      var v = vigente(l);
      return ['01/10/2026', l.idKw, l.tag, l.os, l.area, l.tipo, num2.format(l.metragem), 'LIBERADO PARA DESMONTAGEM', fDataHora(v.quando), v.origem === 'prazo' ? 'PRAZO' : 'APP'].join(';');
    }));
    var blob = new Blob(['﻿' + linhas.join('\r\n')], { type: 'text/csv;charset=utf-8' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = 'KW_LIBERADOS_2026-10' + (aposPrazo() ? '' : '_PREVIA') + '.csv';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
    aviso('CSV gerado com ' + lib.length + ' andaimes liberados (dados fictícios).');
  }

  // ---------------------------------------------------------------- importação
  var EXEMPLOS = {
    '1': { arquivo: 'CONTRATADA_ANDAIMES_2026-10.xlsx', titulo: 'Exemplo 1: planilha no layout, com pendências', linhasArq: 57, fechamento: '01/10/2026' },
    '2': { arquivo: 'CONTRATADA_ANDAIMES_2026-10.xlsx', titulo: 'Exemplo 2: planilha fora do layout', linhasArq: 55, fechamento: '01/10/2026 (varia)' }
  };
  function analisar(ex) {
    var dup = fechamentoAberto();
    var esperado = (function () { var d = dt(S.hoje); d = new Date(d.getFullYear(), d.getMonth() - 1, 1); return pad(d.getMonth() + 1) + '/' + d.getFullYear(); })();
    var r = { ex: ex, arquivo: EXEMPLOS[ex].arquivo, esperado: esperado, linhasArq: EXEMPLOS[ex].linhasArq };
    var ok = function (t) { return { ok: true, t: t }; }, falha = function (t) { return { ok: false, t: t }; };
    if (ex === '1') {
      r.estrutura = [
        ok('Aba DADOS encontrada, com o cabeçalho na linha 1'),
        ok('17 colunas com os nomes exatos e na ordem do layout v1.0'),
        ok('FECHAMENTO é o dia 1 e é igual em todas as linhas (01/10/2026)'),
        esperado === '10/2026' ? ok('Fechamento esperado: 10/2026 (mês anterior ao da entrega)') : falha('Fechamento 10/2026 diferente do esperado (' + esperado + ')'),
        ok('Nome do arquivo bate com o FECHAMENTO'),
        ok('ID ANDAIME único no arquivo'),
        ok('Sem fórmulas, células mescladas ou linha de totais'),
        dup ? falha('O fechamento 10/2026 já foi importado em 09/11/2026 08:05 por Dono do app') : ok('Fechamento 10/2026 ainda não importado')
      ];
      r.pendentes = [
        [14, 'CTC-2026-00134', 'AND-0062', 'CLASSIFICAÇÃO "HORA NORMAL" fora da lista. Use HR NORMAL'],
        [23, 'CTC-2026-00143', 'AND-0063', 'AREA "ÁREA F" não cadastrada para a DIRETORIA 2'],
        [31, 'CTC-2026-00151', 'AND-0064', 'VALOR R$ 189,44 diferente de METRAGEM × PREÇO (R$ 185,93)'],
        [40, 'CTC-2026-00160', 'AND-0065', 'DATA DE MONTAGEM digitada como texto ("15-set")'],
        [47, 'CTC-2026-00167', 'AND-0066', 'STATUS Desmontado sem DATA DESMONTAGEM REAL']
      ];
      r.avisos = [
        [8, 'CTC-2026-00128', 'AND-0008', 'Espaço no fim da TAG (removido na importação)'],
        [19, 'CTC-2026-00139', 'AND-0019', 'PREÇO R$ 5,18/ml diferente do contrato para HR EXTRA (R$ 5,00/ml)'],
        [35, 'CTC-2026-00155', 'AND-0035', 'ID novo para uma TAG que já tem outro andaime montado']
      ];
    } else {
      r.estrutura = [
        ok('Aba DADOS encontrada, com o cabeçalho na linha 1'),
        falha('Coluna 10 renomeada: "ÁREA" no lugar de "AREA"'),
        falha('FECHAMENTO varia entre as linhas: 01/10/2026 em 54 linhas e 01/09/2026 na linha 44'),
        ok('Nome do arquivo bate com o FECHAMENTO'),
        falha('ID ANDAIME repetido: CTC-2026-00131 nas linhas 12 e 29'),
        ok('Sem fórmulas, células mescladas ou linha de totais'),
        dup ? falha('O fechamento 10/2026 já foi importado em 09/11/2026 08:05 por Dono do app') : ok('Fechamento 10/2026 ainda não importado')
      ];
      r.pendentes = []; r.avisos = [];
    }
    r.rejeitado = r.estrutura.some(function (c) { return !c.ok; });
    r.validas = r.linhasArq - r.pendentes.length;
    return r;
  }

  TELAS.importar = function () {
    var h = cabTela('Importar planilha da Contratada-C', 'Fechamento esperado: 10/2026 · data simulada ' + fDataHora(S.hoje));
    if (!S.relatorio) h += '<div class="passos mb">' +
      '<div class="kpi"><div class="t">1. A Contratada-C salva</div><div class="d">A planilha no layout fixo, na pasta do SharePoint, até o dia 09.</div></div>' +
      '<div class="kpi"><div class="t">2. O dono do app valida</div><div class="d">Colunas, listas, área cadastrada, fechamento esperado e ID único.</div></div>' +
      '<div class="kpi"><div class="t">3. Confirma a importação</div><div class="d">As linhas válidas entram; as pendentes vão para o relatório.</div></div></div>';
    h += '<section class="cartao" aria-labelledby="h-arq"><h2 id="h-arq">Escolher o arquivo</h2>' +
      '<p class="nota mb">Simulação: nenhum arquivo é lido. No app real, o arquivo vem da pasta do SharePoint definida pela empresa.</p>' +
      '<div class="exemplos">';
    ['1', '2'].forEach(function (k) {
      var e = EXEMPLOS[k];
      h += '<div class="arquivo-exemplo"><b>' + e.titulo + '</b><span class="nome">' + e.arquivo + ' · ' + e.linhasArq + ' linhas</span>' +
        '<div><button type="button" class="btn ' + (k === '1' ? '' : 'btn--contorno') + '" data-exemplo="' + k + '">Usar arquivo de exemplo ' + k + '</button></div></div>';
    });
    h += '</div></section>';

    var r = S.relatorio;
    if (r) {
      h += '<section class="cartao" aria-labelledby="h-rel" id="relatorio"><h2 id="h-rel">Relatório de validação</h2>';
      h += '<p class="nota mb">Arquivo <span class="mono">' + r.arquivo + '</span> · ' + r.linhasArq + ' linhas · validado em ' + fDataHora(S.hoje) + '</p>';
      if (r.importado) {
        h += '<div class="alerta alerta--sucesso"><b>Fechamento 10/2026 importado</b><p>' + r.validas + ' linhas entraram e estão com os gerentes. ' + r.pendentes.length + ' linhas pendentes ficaram no relatório para a coordenação corrigir ou devolver à Contratada-C.</p></div>';
      } else if (r.rejeitado) {
        var soDup = r.estrutura.filter(function (c) { return !c.ok; }).length === 1 && fechamentoAberto() && r.ex === '1';
        h += '<div class="alerta alerta--erro"><b>' + (soDup ? 'Importação bloqueada: fechamento já importado' : 'Arquivo rejeitado inteiro') + '</b><p>' +
          (soDup ? 'Cada fechamento é importado uma única vez (F17). Substituir exige ação explícita do administrador, que fica registrada.' : 'Nada foi importado. O arquivo volta para a Contratada-C com os motivos abaixo.') + '</p></div>';
      } else {
        h += '<div class="alerta alerta--aviso"><b>Pode importar, com pendências</b><p>' + r.validas + ' linhas válidas entram (' + r.avisos.length + ' com aviso). ' + r.pendentes.length + ' linhas ficam pendentes e não entram até serem corrigidas.</p></div>';
      }
      h += '<h3 class="mb">Estrutura do arquivo <span class="nota">(se falhar, rejeita o arquivo inteiro)</span></h3><ul class="checagens mb">' +
        r.estrutura.map(function (c) { return '<li>' + (c.ok ? '<span class="selo selo--liberado">OK</span>' : '<span class="selo selo--erro">Rejeita</span>') + '<span>' + esc(c.t) + '</span></li>'; }).join('') + '</ul>';
      if (r.ex === '2') {
        h += '<p class="nota">As linhas não foram analisadas porque a estrutura do arquivo está fora do layout.</p>';
      } else {
        h += tabRel('Linhas pendentes', 'não entram até serem corrigidas', r.pendentes, 'Pendente', 'selo--erro');
        h += tabRel('Linhas com aviso', 'entram e são reportadas', r.avisos, 'Aviso', 'selo--pendente');
      }
      h += '<div class="acoes mt">';
      if (!r.importado) {
        h += '<button type="button" class="btn" id="btn-confirmar"' + (r.rejeitado ? ' disabled' : '') + '>Confirmar importação de ' + r.validas + ' linhas</button>';
        if (r.rejeitado && r.ex === '1') h += '<button type="button" class="btn btn--contorno" disabled title="Fora deste protótipo">Substituir o fechamento 10/2026</button>';
      }
      h += '</div>';
      if (r.rejeitado && r.ex === '1' && fechamentoAberto()) {
        h += '<p class="nota mt">Para ver a importação funcionando, volte a simulação para o dia 09/11, antes da importação: <button type="button" class="btn btn--link" id="btn-dia09">Simular o dia 09/11 antes da importação</button></p>';
      }
      h += '</section>';
    }

    h += '<section class="bloco mt" aria-labelledby="h-fech"><div class="grupo-cab"><h2 id="h-fech">Fechamentos importados</h2></div><div class="tabela-caixa"><table class="tab"><thead><tr><th>Fechamento</th><th>Importado em</th><th>Por</th><th>Arquivo</th><th class="n">Linhas</th><th class="n">Pendências</th><th>Situação</th></tr></thead><tbody>';
    S.fechamentos.slice().reverse().forEach(function (f) {
      h += '<tr><td class="c-tag"><b>' + f.ref + '</b></td><td data-rotulo="Importado em">' + fDataHora(f.em) + '</td><td data-rotulo="Por">' + esc(f.por) + '</td><td data-rotulo="Arquivo" class="mono">' + f.arquivo + '</td><td data-rotulo="Linhas" class="n">' + f.linhas + '</td><td data-rotulo="Pendências" class="n">' + f.pendencias + '</td>' +
        '<td class="c-status">' + (f.status === 'Encerrado' ? '<span class="selo selo--neutro">Encerrado</span>' : '<span class="selo selo--mantido">' + f.status + '</span>') + '</td></tr>';
    });
    if (!S.fechamentos.length) h += '<tr><td colspan="7" class="vazio">Nenhum fechamento.</td></tr>';
    return h + '</tbody></table></div></section>';
  };
  function tabRel(titulo, sub, lista, rot, cls) {
    var h = '<h3 class="mb mt">' + titulo + ' (' + lista.length + ') <span class="nota">' + sub + '</span></h3>';
    if (!lista.length) return h + '<p class="nota">Nenhuma.</p>';
    h += '<div class="tabela-caixa"><table class="tab"><thead><tr><th>Linha</th><th>ID ANDAIME</th><th>TAG</th><th>Problema</th></tr></thead><tbody>';
    lista.forEach(function (x) {
      h += '<tr><td class="c-tag"><b>Linha ' + x[0] + '</b></td><td data-rotulo="ID ANDAIME" class="mono">' + x[1] + '</td><td data-rotulo="TAG">' + x[2] + '</td><td data-rotulo="Problema" class="c-texto"><span class="selo ' + cls + '">' + rot + '</span> ' + esc(x[3]) + '</td></tr>';
    });
    return h + '</tbody></table></div>';
  }
  function voltarDia09() {
    S.linhas = []; S.sel = {}; S.lembretes = []; S.envioKw = null;
    S.fechamentos = S.fechamentos.filter(function (f) { return f.ref !== FECH.ref; });
    S.fechamentos.forEach(function (f) { f.status = 'Encerrado'; });
    S.hoje = '2026-11-09T08:00';
  }

  TELAS.sobre = function () {
    var h = cabTela('Sobre o protótipo', 'MVP em HTML para o Kaizen validar a experiência antes da construção em Power Apps');
    h += '<div class="detalhe-grade"><div>';
    h += '<section class="cartao"><h2>O que é simulado</h2><ul class="lista-simples">' +
      '<li><b>Login:</b> o seletor “Entrar como” substitui a conta Microsoft 365 (F01).</li>' +
      '<li><b>Dados:</b> ' + (S.linhas.length || 52) + ' andaimes fictícios do fechamento ' + FECH.ref + ', 5 áreas e gerentes com nomes genéricos. Nada vem da planilha real.</li>' +
      '<li><b>Gravação:</b> tudo fica na memória da página. Recarregar a página volta ao início. Só o perfil escolhido fica salvo neste navegador.</li>' +
      '<li><b>Importação:</b> nenhum arquivo é lido; os dois exemplos têm relatórios prontos, conforme o LAYOUT.md.</li>' +
      '<li><b>Notificações e lembretes:</b> não enviam e-mail; só registram a ação na tela.</li>' +
      '<li><b>Exportar CSV:</b> gera um arquivo de verdade, com os dados fictícios.</li>' +
      '<li><b>Segurança:</b> o filtro por área é só de tela. No app real, a restrição vem da permissão no SharePoint (Q13, N01).</li>' +
      '<li><b>Fora do protótipo:</b> triagem da coordenação (todas as linhas já estão marcadas para análise), cadastro de áreas e responsáveis (F11), delegação (F14) e substituição de um fechamento já importado.</li>' +
      '</ul></section>';
    h += '<section class="cartao"><h2>Regras em validação no Kaizen</h2><ul class="lista-simples">' +
      '<li>' + SELO_VALIDACAO + ' <b>Q14 (b):</b> o jr decide; o sr vê as áreas dele e pode alterar até 16/11, com histórico e aviso ao jr.</li>' +
      '<li><b>Q12:</b> listas do SharePoint como fonte do app; o Excel da Contratada-C só como entrada.</li>' +
      '<li><b>Q13:</b> opção de segurança (recomendação: dados visíveis entre gerentes, gravação controlada).</li>' +
      '<li><b>Q6:</b> andaime mantido volta no próximo fechamento com o histórico visível.</li>' +
      '<li><b>Prazo:</b> sem decisão até 16/11, vale a regra do contrato (liberado).</li>' +
      '</ul><p class="nota mt">Documentos: <a href="../ESCOPO.md">ESCOPO.md (v0.2)</a> · <a href="../layout-planilha-contratada/LAYOUT.md">LAYOUT.md da planilha da Contratada-C</a></p></section>';
    h += '</div><aside>';
    h += '<section class="cartao"><h2>Controles da simulação</h2>' +
      '<p class="nota mb">Data simulada: <b>' + fDataHora(S.hoje) + '</b> · ' + esc(textoPrazo()) + '</p>' +
      '<div class="acoes">' +
      '<button type="button" class="btn btn--contorno" data-data="11">Simular 11/11, dentro do prazo</button>' +
      '<button type="button" class="btn btn--contorno" data-data="17">Simular 17/11, depois do prazo</button>' +
      '<button type="button" class="btn btn--contorno" id="btn-reiniciar">Reiniciar a simulação</button>' +
      '</div></section>';
    h += '<section class="cartao"><h2>Endereços diretos</h2><p class="nota mb">Para abrir uma tela já no perfil certo:</p><ul class="lista-simples mono" style="font-size:.8125rem">' +
      ['#tela=entrada', '#tela=meus&papel=jr', '#tela=detalhe&papel=jr&id=AND-0025', '#tela=sr&papel=sr', '#tela=painel&papel=coord', '#tela=importar&papel=admin&exemplo=1', '#tela=contratada&papel=admin', '#tela=sobre&papel=jr']
        .map(function (x) { return '<li><a href="' + x + '">' + esc(x) + '</a></li>'; }).join('') +
      '</ul><p class="nota mt">Extras: <span class="mono">data=17</span> (depois do prazo), <span class="mono">sel=3</span> (seleciona 3 pendentes), <span class="mono">acao=manter</span> e <span class="mono">erro=1</span> (no detalhe), <span class="mono">inicio=1</span> (dia 09, antes da importação), <span class="mono">lembrar=1</span> (no painel). Papéis: jr, jr2, jr3, sr, sr2, coord, admin.</p></section>';
    return h + '</aside></div>';
  };

  function cabTela(titulo, sub, direita) {
    return '<div class="tela-cab"><div><h1>' + titulo + '</h1>' + (sub ? '<p class="sub">' + sub + '</p>' : '') + '</div>' + (direita || '') + '</div>';
  }

  // ---------------------------------------------------------------- renderização
  var telaAtual = null;
  function render() {
    var q = lerHash();
    if (q.papel && PERFIS[q.papel] && q.papel !== S.papel) { S.papel = q.papel; S.filtros = {}; S.sel = {}; salvarPapel(S.papel); }
    var tela = q.tela || (S.papel ? telaInicial(perfil()) : 'entrada');
    if (!S.papel) tela = 'entrada';
    if (tela !== 'entrada' && tela !== 'detalhe' && !TELAS[tela]) tela = telaInicial(perfil());
    if (tela !== 'entrada' && tela !== 'detalhe') {
      var permitidas = menuDe(perfil()).map(function (m) { return m[0]; });
      if (permitidas.indexOf(tela) < 0) { aviso('A tela pedida não está disponível para ' + perfil().nome + '. Abrimos a tela inicial do perfil.'); tela = telaInicial(perfil()); }
    }
    if (tela !== telaAtual) { S.filtros = {}; }

    // cabeçalho
    var u = $('#usuario');
    if (S.papel && tela !== 'entrada') {
      var p = perfil();
      u.innerHTML = '<div class="quem"><b>' + p.nome + '</b><span>' + p.papel + (p.areas.length ? ' · ' + p.areas.join(', ') : '') + '</span></div>' +
        '<span class="avatar" aria-hidden="true">' + iniciais(p.nome) + '</span>' +
        '<a class="btn btn--contorno btn--peq" href="#tela=entrada">Trocar perfil</a>';
    } else u.innerHTML = '<span class="nota">Não conectado</span>';

    // navegação
    var nav = $('#nav'), lay = $('#layout');
    if (S.papel && tela !== 'entrada') {
      lay.classList.remove('sem-nav');
      var ativo = tela === 'detalhe' ? (q.de || ({ jr: 'meus', sr: 'sr' }[perfil().tipo] || 'painel')) : tela;
      nav.innerHTML = '<ul>' + menuDe(perfil()).map(function (m) {
        return '<li><a href="' + link(m[0]) + '"' + (m[0] === ativo ? ' aria-current="page"' : '') + '>' + ico(m[2]) + '<span>' + m[1] + '</span></a></li>';
      }).join('') + '</ul><p class="nav-rodape">Fechamento ' + FECH.ref + '<br>' + esc(textoPrazo()) + '<br>Data simulada: ' + fData(S.hoje) + '</p>';
    } else { lay.classList.add('sem-nav'); nav.innerHTML = ''; }

    var main = $('#conteudo');
    main.innerHTML = '<div class="conteudo-max">' + TELAS[tela](q) + '</div>';
    document.title = ({ entrada: 'Entrar', meus: 'Meus andaimes', sr: 'Minhas áreas', detalhe: q.id || 'Detalhe', painel: 'Painel', importar: 'Importar planilha', contratada: 'Lista para a Contratada-C', sobre: 'Sobre o protótipo' }[tela]) + ' · Cobrança de Andaimes';
    if (tela !== telaAtual) { window.scrollTo(0, 0); if (telaAtual !== null) main.focus({ preventScroll: true }); }
    telaAtual = tela;
    ligar(tela, q);
    document.body.setAttribute('data-tela', tela);
  }

  // re-render mantendo o foco no campo que o usuário estava usando
  function rerender() {
    var ativo = document.activeElement, id = ativo && ativo.id, pos = ativo && ativo.selectionStart;
    var dsel = ativo && ativo.getAttribute && ativo.getAttribute('data-sel');
    render();
    var el = id ? document.getElementById(id) : dsel ? $('[data-sel="' + dsel + '"]') : null;
    if (el) { el.focus({ preventScroll: true }); if (pos != null && el.setSelectionRange) try { el.setSelectionRange(pos, pos); } catch (e) { /* ignore */ } }
  }

  // ---------------------------------------------------------------- eventos de cada tela
  function ligar(tela, q) {
    if (tela === 'entrada') {
      $('#form-entrada').addEventListener('submit', function () {
        var v = ($('input[name=perfil]:checked') || {}).value || 'jr';
        S.papel = v; salvarPapel(v); S.filtros = {}; S.sel = {}; telaAtual = null;
        ir(telaInicial(PERFIS[v]));
      });
      return;
    }
    // filtros
    var fb = $('#f-busca');
    if (fb) {
      fb.addEventListener('input', function () { S.filtros.busca = fb.value; rerender(); });
      ['area', 'status', 'classe'].forEach(function (k) {
        var el = $('#f-' + k); if (el) el.addEventListener('change', function () { S.filtros[k] = el.value; rerender(); });
      });
      $('#f-limpar').addEventListener('click', function () { S.filtros = {}; rerender(); });
    }
    // seleção
    $$('[data-sel]').forEach(function (cb) {
      cb.addEventListener('change', function () { S.sel[cb.getAttribute('data-sel')] = cb.checked; if (!cb.checked) delete S.sel[cb.getAttribute('data-sel')]; rerender(); });
    });
    $$('[data-sel-todos]').forEach(function (cb) {
      cb.addEventListener('change', function () {
        cb.getAttribute('data-sel-todos').split(',').forEach(function (id) { if (cb.checked) S.sel[id] = true; else delete S.sel[id]; });
        render();
      });
    });
    $$('[data-sel-pend]').forEach(function (b) {
      b.addEventListener('click', function () { b.getAttribute('data-sel-pend').split(',').forEach(function (id) { S.sel[id] = true; }); render(); var l = $('#lote-liberar'); if (l) l.focus(); });
    });
    var bl = $('#lote-liberar');
    if (bl) {
      bl.addEventListener('click', function () {
        var r = registrarDecisao(Object.keys(S.sel), 'Liberado');
        render(); aviso(r.n + (r.n === 1 ? ' decisão gravada' : ' decisões gravadas') + ': Liberado, por ' + perfil().nome + ' em ' + fDataHora(r.quando) + '.');
      });
      $('#lote-limpar').addEventListener('click', function () { S.sel = {}; render(); });
      $('#lote-manter').addEventListener('click', abrirLoteManter);
    }
    if (tela === 'detalhe') ligarDetalhe(q);
    if (tela === 'painel') {
      var bt = $('#btn-lembrar');
      if (bt) bt.addEventListener('click', lembrar);
    }
    if (tela === 'contratada') {
      $('#btn-csv').addEventListener('click', exportarCsv);
      $('#btn-enviar-contratada').addEventListener('click', function () {
        S.envioKw = 'Lista final com ' + S.linhas.filter(function (l) { return statusDe(l) === 'Liberado'; }).length + ' andaimes registrada para envio à Contratada-C em ' + fDataHora(S.hoje) + '. Nenhum e-mail foi enviado.';
        render();
      });
    }
    if (tela === 'importar') {
      $$('[data-exemplo]').forEach(function (b) {
        b.addEventListener('click', function () { S.relatorio = analisar(b.getAttribute('data-exemplo')); render(); var r = $('#relatorio'); if (r) r.scrollIntoView(); });
      });
      var bc = $('#btn-confirmar');
      if (bc) bc.addEventListener('click', function () {
        var r = S.relatorio;
        S.hoje = proximoHorario();
        S.linhas = gerarLinhas(false);
        S.fechamentos.push({ ref: FECH.ref, em: S.hoje, por: perfil().nome, arquivo: r.arquivo, linhas: r.validas, pendencias: r.pendentes.length, status: 'Em decisão' });
        r.importado = true; render(); aviso('Fechamento 10/2026 importado: ' + r.validas + ' linhas. Os gerentes já podem decidir.');
      });
      var b9 = $('#btn-dia09');
      if (b9) b9.addEventListener('click', function () { voltarDia09(); S.relatorio = analisar(S.relatorio.ex); render(); aviso('Simulação no dia 09/11, antes da importação do fechamento 10/2026.'); });
    }
    if (tela === 'sobre') {
      $$('[data-data]').forEach(function (b) {
        b.addEventListener('click', function () { S.hoje = b.getAttribute('data-data') === '17' ? '2026-11-17T09:00' : '2026-11-11T10:00'; S.sel = {}; render(); aviso('Data simulada: ' + fDataHora(S.hoje) + '.'); });
      });
      $('#btn-reiniciar').addEventListener('click', function () { var p = S.papel; S = estadoInicial(); S.papel = p; render(); aviso('Simulação reiniciada com os dados iniciais.'); });
    }
  }

  function lembrar() {
    var porGerente = {};
    S.linhas.forEach(function (l) {
      if (statusDe(l) !== 'Pendente') return; var a = areaInfo(l.area); if (!a.jr) return;
      porGerente[a.jr] = (porGerente[a.jr] || 0) + 1; porGerente[a.sr + ' (cópia)'] = (porGerente[a.sr + ' (cópia)'] || 0) + 1;
    });
    var quando = proximoHorario();
    S.lembretes = Object.keys(porGerente).sort().map(function (g) { return g + ': ' + porGerente[g] + ' pendentes · ' + fDataHora(quando); });
    render(); aviso('Lembrete simulado para ' + S.lembretes.length + ' gerentes. Nenhum e-mail foi enviado.');
  }

  function validarManter(just, data, eJust, eData) {
    var ok = true, hoje = S.hoje.slice(0, 10);
    function marca(campo, erro, msg) {
      campo.setAttribute('aria-invalid', msg ? 'true' : 'false');
      erro.hidden = !msg; erro.textContent = msg || '';
      if (msg && ok) campo.focus();
      if (msg) ok = false;
    }
    var t = just.value.trim();
    marca(just, eJust, !t ? 'Escreva a justificativa para manter o andaime.' : t.length < 15 ? 'A justificativa precisa ter pelo menos 15 caracteres.' : '');
    var d = data.value;
    marca(data, eData, !d ? 'Informe a nova data prevista de desmontagem.' : d <= hoje ? 'A nova data precisa ser depois de hoje (' + fData(hoje) + ').' : d > '2027-12-31' ? 'Use uma data até 31/12/2027.' : '');
    return ok;
  }

  function ligarDetalhe(q) {
    var bl = $('#d-liberar'), bm = $('#d-manter'), f = $('#form-manter');
    if (bl) bl.addEventListener('click', function () {
      var r = registrarDecisao([q.id], 'Liberado'); render();
      aviso('Decisão gravada: Liberado, por ' + perfil().nome + ' em ' + fDataHora(r.quando) + '.' + (perfil().tipo === 'sr' ? ' O gerente jr será avisado.' : ''));
    });
    if (bm && f) {
      bm.addEventListener('click', function () { f.hidden = !f.hidden; bm.setAttribute('aria-expanded', String(!f.hidden)); if (!f.hidden) $('#m-just').focus(); });
      $('#m-cancelar').addEventListener('click', function () { f.hidden = true; bm.setAttribute('aria-expanded', 'false'); bm.focus(); });
      $('#m-salvar').addEventListener('click', function () {
        if (!validarManter($('#m-just'), $('#m-data'), $('#m-just-erro'), $('#m-data-erro'))) return;
        var r = registrarDecisao([q.id], 'Mantido', $('#m-just').value.trim(), $('#m-data').value); render();
        aviso('Decisão gravada: Mantido até ' + fData(vigente(S.linhas.filter(function (l) { return l.id === q.id; })[0]).novaData) + ', por ' + perfil().nome + ' em ' + fDataHora(r.quando) + '.');
      });
    }
  }

  function abrirLoteManter() {
    var dlg = $('#dlg-manter'), n = Object.keys(S.sel).length;
    $('#dlg-manter-desc').textContent = n + (n === 1 ? ' andaime selecionado' : ' andaimes selecionados') + '. A mesma justificativa e a mesma data valem para todos. Cada andaime ganha seu registro no histórico.';
    ['lote-just', 'lote-data'].forEach(function (id) { $('#' + id).value = ''; $('#' + id).removeAttribute('aria-invalid'); $('#' + id + '-erro').hidden = true; });
    $('#lote-data').min = iso(new Date(dt(S.hoje.slice(0, 10)).getTime() + 86400000));
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
    $('#lote-just').focus();
  }
  function ligarDialogo() {
    var dlg = $('#dlg-manter');
    $('#lote-cancelar').addEventListener('click', function () { dlg.close(); });
    $('#lote-salvar').addEventListener('click', function () {
      if (!validarManter($('#lote-just'), $('#lote-data'), $('#lote-just-erro'), $('#lote-data-erro'))) return;
      var r = registrarDecisao(Object.keys(S.sel), 'Mantido', $('#lote-just').value.trim(), $('#lote-data').value);
      dlg.close(); render(); aviso(r.n + (r.n === 1 ? ' decisão gravada' : ' decisões gravadas') + ': Mantido, por ' + perfil().nome + ' em ' + fDataHora(r.quando) + '.');
    });
  }

  // ---------------------------------------------------------------- parâmetros de demonstração (capturas)
  function aplicarDemo() {
    var q = lerHash();
    if (q.inicio === '1') voltarDia09();
    if (q.data === '17') S.hoje = '2026-11-17T09:00';
    if (q.papel && PERFIS[q.papel]) { S.papel = q.papel; salvarPapel(q.papel); }
    if (q.exemplo && EXEMPLOS[q.exemplo] && S.papel === 'admin') S.relatorio = analisar(q.exemplo);
    if (q.sel && S.papel) {
      var n = parseInt(q.sel, 10) || 0;
      linhasDoPerfil().filter(function (l) { return statusDe(l) === 'Pendente'; }).slice(0, n).forEach(function (l) { S.sel[l.id] = true; });
    }
    if (q.lembrar === '1' && S.papel) setTimeout(lembrar, 0);
  }

  // ---------------------------------------------------------------- início
  function posDemo() {
    var q0 = lerHash();
    if (q0.tela === 'detalhe' && q0.acao === 'manter') {
      var b = $('#d-manter'); if (b) b.click();
      if (q0.erro === '1') { var s = $('#m-salvar'); if (s) { $('#m-just').value = 'Ainda uso'; s.click(); } }
    }
    if (q0.lote === 'manter' && $('#lote-manter')) $('#lote-manter').click();
  }
  var DEMO = ['inicio', 'data', 'exemplo', 'sel', 'lembrar', 'acao', 'lote'];
  function temDemo() { var q = lerHash(); return DEMO.some(function (k) { return k in q; }); }

  ligarDialogo();
  aplicarDemo();
  render();
  posDemo();
  window.addEventListener('hashchange', function () {
    if (temDemo()) { aplicarDemo(); render(); posDemo(); } else render();
  });
  document.body.setAttribute('data-render', 'ok'); document.body.setAttribute('data-largura', window.innerWidth + 'x' + document.documentElement.scrollWidth);
})();
