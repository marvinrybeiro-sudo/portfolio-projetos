// Protótipo da árvore com rotas. Os 4 visuais são specs Vega de verdade (as mesmas funções que o Deneb oferece são
// imitadas aqui: pbiContainerWidth/Height, pbiCrossFilterApply/Clear, __selected__). Este arquivo faz só o papel do
// Power BI: calcula os dados de cada visual a partir das linhas da planilha e aplica os filtros.
// Parâmetros: ?exemplo=<id> &rotulo=texto &versao=atual &captura=1 (sem animação) &teste=1 (carrega teste.js)
(function () {
  'use strict';
  const D = window.DADOS;
  const parametros = new URLSearchParams(location.search);
  const CAPTURA = parametros.has('captura') || parametros.has('teste');
  const REF = D.referencia + 'T00:00:00';
  const dataRef = new Date(REF);
  const DIAS_ATE_DOMINGO = (7 - dataRef.getDay()) % 7;   // [Fim da Semana de Referência] - [Data de Referência]
  const ALTURA_LINHA = 36;

  const estado = {
    versao: parametros.get('versao') === 'atual' ? 'atual' : 'nova',
    rotulo: parametros.get('rotulo') === 'texto' ? 'texto' : 'codigo',
    diretoria: '', area: '', tag: null,
    selecao: { arvore: null, cartoes: null, agenda: null, lista: null },
  };
  const views = {};
  let alternadosAtual = '';

  // ---------- linhas e buscas ----------
  const linhas = () => (estado.versao === 'atual' ? D.linhas.map((l) => Object.assign({}, l, { Area: l.AreaPlanilha })) : D.linhas);

  const busca = new Map();
  function buscaAdd(tag, chave) { if (!tag) return; if (!busca.has(tag)) busca.set(tag, new Set()); busca.get(tag).add(chave); }
  D.linhas.forEach((l) => {
    if (l.TipoAtivo === 'Balança') { buscaAdd(l.Balanca, l.ChaveAtivo); return; }
    buscaAdd(l.Peso, l.ChaveAtivo);
    buscaAdd(l.Rota, l.ChaveAtivo);                                     // código da rota traz os pesos dela
    if (l.Balanca !== 'Sem vínculo') buscaAdd(l.Balanca, l.ChaveAtivo); // TAG da balança traz os pesos
    if (l.CompartilhadaTexto) l.CompartilhadaTexto.split(' e ').forEach((b) => buscaAdd(b, l.ChaveAtivo));
  });

  function passaSituacao(l, escolhidas) {
    if (!escolhidas) return true;
    return escolhidas.has(l.Situacao) || (escolhidas.has('Esta semana') && l.Dias !== null && l.Dias >= 0 && l.Dias <= DIAS_ATE_DOMINGO);
  }

  /** Linhas que chegam a um visual: um visual não filtra a si mesmo. */
  function contexto(visual) {
    const s = estado.selecao;
    return linhas().filter((l) => {
      if (estado.diretoria && l.Diretoria !== estado.diretoria) return false;
      if (estado.area && l.Area !== estado.area) return false;
      if (estado.tag && !estado.tag.has(l.ChaveAtivo)) return false;
      if (visual !== 'cartoes' && s.cartoes && !passaSituacao(l, s.cartoes.situacoes)) return false;
      if (visual !== 'arvore' && s.arvore && !s.arvore.chaves.has(l.ChaveAtivo)) return false;
      if (visual !== 'lista' && s.lista && !s.lista.chaves.has(l.ChaveAtivo)) return false;
      if (visual !== 'agenda' && s.agenda && !s.agenda.semanas.has(l.Semana)) return false;
      return true;
    });
  }

  const marcar = (linha, selecao, passa) => {
    if (selecao) linha.__selected__ = passa ? 'on' : 'off';
    return linha;
  };

  const DADOS_VISUAL = {
    arvore() {
      const sel = estado.selecao.arvore;
      return contexto('arvore').map((l) => marcar(Object.assign({ Ativos: 1 }, l), sel, sel && sel.chaves.has(l.ChaveAtivo)));
    },
    cartoes() {
      const ls = contexto('cartoes');
      const sel = estado.selecao.cartoes;
      const conta = (tipo, sit) => ls.filter((l) => l.TipoAtivo === tipo && passaSituacao(l, new Set([sit]))).length;
      const totalB = ls.filter((l) => l.TipoAtivo === 'Balança').length;
      const totalP = ls.length - totalB;
      return ['Vencida', 'Esta semana', 'Até 30 dias', 'Em dia'].map((sit, i) => marcar({
        Situacao: sit, Ordem: i + 1, Balancas: conta('Balança', sit), Pesos: conta('Peso', sit), TotalB: totalB, TotalP: totalP, Ref: REF,
      }, sel, sel && sel.situacoes.has(sit)));
    },
    agenda() {
      const sel = estado.selecao.agenda;
      const semanas = new Map();
      contexto('agenda').forEach((l) => {
        if (!l.Semana) return;
        if (!semanas.has(l.Semana)) semanas.set(l.Semana, { Semana: l.Semana, Ordem: l.Ordem, Balancas: 0, Pesos: 0, BalancasAtraso: 0, PesosAtraso: 0 });
        const s = semanas.get(l.Semana);
        const campo = (l.TipoAtivo === 'Balança' ? 'Balancas' : 'Pesos') + (l.Dias < 0 ? 'Atraso' : '');
        s[campo] += 1;
      });
      return [...semanas.values()].map((s) => marcar(s, sel, sel && sel.semanas.has(s.Semana)));
    },
    lista() {
      const sel = estado.selecao.lista;
      return contexto('lista').map((l) => marcar(Object.assign({ Ativos: 1 }, l), sel, sel && sel.chaves.has(l.ChaveAtivo)));
    },
  };

  // ---------- funções que o Deneb oferece ----------
  const indexof = (s, t) => String(s).indexOf(t);

  /** Mesma substituição do Deneb: _{campo}_ vira o valor do campo no item clicado e o resto é um filtro sobre o conjunto. */
  function filtroDeExpressao(expr, item) {
    const texto = expr.replace(/_\{(\w+)\}_/g, (_, campo) => JSON.stringify(item[campo]));
    // eslint-disable-next-line no-new-func
    return new Function('datum', 'indexof', 'return (' + texto + ');');
  }

  function aplicarSelecao(visual, evento, expr) {
    const item = evento.item.datum;
    const filtro = filtroDeExpressao(expr, item);
    const passa = (d) => filtro(d, indexof);
    const dados = DADOS_VISUAL[visual]();
    if (visual === 'cartoes') estado.selecao.cartoes = { situacoes: new Set(dados.filter(passa).map((d) => d.Situacao)) };
    else if (visual === 'agenda') estado.selecao.agenda = { semanas: new Set(dados.filter(passa).map((d) => d.Semana)) };
    else estado.selecao[visual] = { chaves: new Set(dados.filter(passa).map((d) => d.ChaveAtivo)), expr };
    atualizarDepois();
    return true;
  }
  function limparSelecao(visual) { estado.selecao[visual] = null; atualizarDepois(); return true; }

  ['arvore', 'cartoes', 'agenda', 'lista'].forEach((v) => {
    vega.expressionFunction('pbiApply_' + v, (evento, expr) => aplicarSelecao(v, evento, expr));
    vega.expressionFunction('pbiClear_' + v, () => limparSelecao(v));
  });

  // ---------- visuais ----------
  const CONFIG = {
    cartoes: { el: 'vCartoes', spec: () => window.SPECS.cartoes, borda: 0 },
    arvore: { el: 'vArvore', spec: () => (estado.versao === 'atual' ? window.SPECS.arvoreAtual : window.SPECS.arvoreNova), borda: 2 },
    agenda: { el: 'vAgenda', spec: () => window.SPECS.agenda, borda: 2 },
    lista: { el: 'vLista', spec: () => window.SPECS.lista, borda: 2 },
  };

  function montarSpec(nome) {
    const cfg = CONFIG[nome];
    const el = document.getElementById(cfg.el);
    const texto = JSON.stringify(cfg.spec())
      .replaceAll('pbiCrossFilterApply', 'pbiApply_' + nome)
      .replaceAll('pbiCrossFilterClear', 'pbiClear_' + nome);
    const spec = JSON.parse(texto);
    // Tamanho do contêiner sem a borda: no Deneb, são os sinais pbiContainerWidth/Height.
    spec.width = parseInt(el.style.width, 10) - cfg.borda;
    spec.height = parseInt(el.style.height, 10) - cfg.borda;
    if (CAPTURA) spec.signals.find((s) => s.name === 'duracaoEntrada').value = 0;
    return spec;
  }

  async function montar(nome) {
    if (views[nome]) views[nome].finalize();
    const el = document.getElementById(CONFIG[nome].el);
    el.innerHTML = '';
    const v = new vega.View(vega.parse(montarSpec(nome)), { renderer: 'svg', container: el, hover: true });
    v.tooltip(mostrarDica);
    v.insert('dataset', DADOS_VISUAL[nome]());
    if (nome === 'arvore') {
      if (estado.versao === 'nova') v.signal('rotuloRota', estado.rotulo);
      v.signal('alternados', alternadosAtual);
    }
    views[nome] = v;
    await v.runAsync();
  }

  let pendente = null;
  function atualizarDepois() {
    if (pendente) return;
    pendente = setTimeout(() => { pendente = null; atualizar(); }, 0);   // nunca dentro de uma execução do Vega
  }
  async function atualizar() {
    for (const nome of Object.keys(CONFIG)) {
      const dados = DADOS_VISUAL[nome]();
      views[nome].change('dataset', vega.changeset().remove(() => true).insert(dados));
      await views[nome].runAsync();
    }
    conferir();
  }

  // ---------- dica ----------
  const dica = document.getElementById('dica');
  function esc(t) { return String(t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }
  function preencherDica(valor) {
    dica.innerHTML = typeof valor === 'object'
      ? '<table>' + Object.entries(valor).map(([k, x]) => `<tr><td>${esc(k)}</td><td>${esc(x)}</td></tr>`).join('') + '</table>'
      : esc(valor);
    dica.hidden = false;
  }
  function posicionarDica(x, y) {
    const r = dica.getBoundingClientRect();
    dica.style.left = Math.min(x + 14, innerWidth - r.width - 8) + 'px';
    dica.style.top = Math.min(y + 14, innerHeight - r.height - 8) + 'px';
  }
  function mostrarDica(_handler, evento, _item, valor) {
    if (valor === null || valor === undefined || valor === '') { dica.hidden = true; return; }
    preencherDica(valor);
    posicionarDica(evento.clientX, evento.clientY);
  }

  // ---------- exemplos ----------
  const FALTA = []; // exemplos ligados a balanças que não existem nos dados fictícios ficam ocultos
  function chaveBalanca(tagParcial) {
    const b = D.linhas.find((l) => l.TipoAtivo === 'Balança' && l.Balanca.includes(tagParcial));
    if (!b) { FALTA.push(tagParcial.replace(/[()]/g, '')); return { idD: '?', idA: '?', idB: '?' }; }
    const idD = 'D>' + b.Diretoria;
    const idA = idD + '>' + b.Area;
    return { idD, idA, idB: idA + '>' + b.ChaveAtivo };
  }
  const idRota = (b, rota) => b.idB + '>R>' + rota;
  const diretorias = [...new Set(D.linhas.map((l) => l.Diretoria))];

  /** Fecha as outras diretorias (no nível 1, "alternado" = fechado; nos demais = aberto). */
  function abertos(diretoriaAberta, ids) {
    return diretorias.filter((d) => 'D>' + d !== diretoriaAberta).map((d) => '#D>' + d + '#').join('') + ids.map((i) => '#' + i + '#').join('');
  }

  const a1 = chaveBalanca('(A-1)');
  const a2 = chaveBalanca('(A-2)');
  const c13 = chaveBalanca('(C-13)');
  const c14 = chaveBalanca('(C-14)');
  const b17 = chaveBalanca('(B-17)');
  const b232 = chaveBalanca('Z05-BL-003');
  const a6a = chaveBalanca('(A6A)');
  const R051 = 'AR-LC20-INST-Z16-001';
  const R017 = 'AR-LC15-INST-Z17-001';
  const RB17 = 'AR-LC01-INST-Z01-001';
  const R232 = 'AR-LC11-INST-Z05-001';
  const RA6A = 'AR-LC19-INST-Z19-001';
  const idNaoVinc = 'D>REDUÇÃO>LINGOTAMENTO>NV';

  const EXEMPLOS = [
    { id: 'a1a2', rotulo: 'Compartilhada · A-1 e A-2',
      nota: 'A mesma rota aparece sob A-1 com 32 pesos e sob A-2 com 16 de 32. A A-2 tem ainda a rota própria. Passe o mouse numa linha de rota para ver a dica.',
      alternados: () => abertos(a1.idD, [a1.idA, a1.idB, a2.idB]), alvo: a1.idD },
    { id: 'mista', rotulo: 'Rota mista · pesos sob A-1',
      nota: 'Sob A-1, 16 pesos são só dela e 16 também da A-2. Só estes têm "compart.", ao lado da data.',
      alternados: () => abertos(a1.idD, [a1.idA, a1.idB, idRota(a1, R051)]), alvo: idRota(a1, R051), deslocamento: 15 * ALTURA_LINHA },
    { id: 'c13c14', rotulo: 'Compartilhada · C-13 e C-14',
      nota: 'Rota inteira nas duas balanças: 10 pesos sob cada uma, que contam uma vez no total da área. Sem marca em cada peso: a linha da rota já diz.',
      alternados: () => abertos(c13.idD, [c13.idA, c13.idB, idRota(c13, R017), c14.idB]), alvo: c13.idA },
    { id: 'b17', rotulo: 'Rota de 42 pesos · B-17',
      nota: 'A maior rota: 42 pesos vencidos, com a rolagem como hoje. A situação vem das calibrações dos pesos.',
      alternados: () => abertos(b17.idD, [b17.idA, b17.idB, idRota(b17, RB17)]), alvo: b17.idA },
    { id: 'umpeso', rotulo: 'Rota de 1 peso · Z05-BL-003',
      nota: 'Rota de 1 peso mantém o nível: balança, rota e peso. São 16 das 35 rotas.',
      alternados: () => abertos(b232.idD, [b232.idA, b232.idB, idRota(b232, R232)]), alvo: b232.idB, deslocamento: -2 * ALTURA_LINHA },
    { id: 'naovinc', rotulo: 'Não vinculados · LINGOTAMENTO',
      nota: 'Área › Pesos não vinculados › Rota › Peso: 13 rotas de 1 peso. Acima deles, balanças sem peso seguem com "sem pesos", sem expandir.',
      alternados: () => abertos('D>REDUÇÃO', ['D>REDUÇÃO>LINGOTAMENTO', idNaoVinc, idNaoVinc + '>R>AR-LC05-INST-Z21-001', idNaoVinc + '>R>AR-LC05-INST-Z21-009']), alvo: idNaoVinc, deslocamento: -3 * ALTURA_LINHA },
    { id: 'atrasada', rotulo: 'Rota atrasada, pesos em dia · A6A',
      nota: 'A rota está atrasada e os 24 pesos estão em dia (13 rotas assim). A linha segue as calibrações dos pesos; o serviço da rota fica na dica, como outra data.',
      alternados: () => abertos(a6a.idD, [a6a.idA, a6a.idB]), alvo: a6a.idA, dicaEm: idRota(a6a, RA6A) },
    { id: 'clique', rotulo: 'Clique numa rota · B-17',
      nota: 'Clicar na rota seleciona os 42 pesos: linha em azul, cartões, agenda e lista filtrados. Um novo clique limpa.',
      alternados: () => abertos(b17.idD, [b17.idA, b17.idB]), alvo: b17.idA, clicar: idRota(b17, RB17) },
    { id: 'inicial', rotulo: 'Como abre no Power BI',
      nota: 'Estado inicial, igual ao de hoje: diretorias abertas, áreas fechadas.', alternados: () => '', alvo: null },
  ].filter((e) => !FALTA.some((t) => e.rotulo.includes(t)));

  const itemLinha = (id) => {
    const corpo = views.arvore.scenegraph().root.items[0].items.find((m) => m.name === 'corpo').items[0];
    return corpo.items.find((m) => m.name === 'linha').items.find((i) => i.datum.id === id);
  };

  async function aplicarExemplo(id) {
    const ex = EXEMPLOS.find((e) => e.id === id) || EXEMPLOS.find((e) => e.id === 'inicial') || EXEMPLOS[0]; id = ex.id;
    document.querySelectorAll('#exemplos button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.exemplo === id));
    document.getElementById('notaExemplo').textContent = ex.nota;
    dica.hidden = true;
    estado.selecao.arvore = null;
    alternadosAtual = ex.alternados();
    await montar('arvore');
    await atualizar();
    const v = views.arvore;
    const alvo = ex.alvo ? v.data('nos').find((n) => n.id === ex.alvo) : null;
    v.signal('rolagem', alvo ? Math.max(0, alvo.y0 + (ex.deslocamento || 0)) : 0);
    await v.runAsync();
    if (estado.versao === 'atual') return;
    if (ex.dicaEm) {
      const n = v.data('nos').find((x) => x.id === ex.dicaEm);
      const it = itemLinha(ex.dicaEm);
      const r = document.getElementById('vArvore').getBoundingClientRect();
      const escala = r.width / 770;
      preencherDica(it.tooltip);
      posicionarDica(r.right - 6, r.top + (92 + n.y0 - v.signal('rolagem')) * escala - 14);   // ao lado da árvore, sem cobrir a linha
    }
    if (ex.clicar) {
      const it = itemLinha(ex.clicar);
      aplicarSelecao('arvore', { item: { datum: it.datum } }, it.datum.filtro);
      v.signal('noSelecionado', it.datum.id);
      await v.runAsync();
    }
  }

  // ---------- controles ----------
  function preencherFiltros() {
    const sel = document.getElementById('fDiretoria');
    const area = document.getElementById('fArea');
    [...new Set(D.linhas.map((l) => l.Diretoria))].sort().forEach((d) => sel.add(new Option(d, d)));
    [...new Set(D.linhas.map((l) => l.Area))].sort().forEach((a) => area.add(new Option(a, a)));
    document.getElementById('tags').innerHTML = [...busca.keys()].sort().map((t) => `<option value="${esc(t)}">`).join('');
    sel.addEventListener('change', () => { estado.diretoria = sel.value; atualizar(); });
    area.addEventListener('change', () => { estado.area = area.value; atualizar(); });
    const tag = document.getElementById('fTag');
    const buscar = () => {
      const achado = busca.get(tag.value.trim());
      const novo = achado || null;
      if (novo !== estado.tag) { estado.tag = novo; atualizar(); }
    };
    tag.addEventListener('input', buscar);
    document.getElementById('limpar').addEventListener('click', async () => {
      estado.diretoria = ''; estado.area = ''; estado.tag = null;
      estado.selecao = { arvore: null, cartoes: null, agenda: null, lista: null };
      sel.value = ''; area.value = ''; tag.value = '';
      const alternados = views.arvore.signal('alternados');
      alternadosAtual = alternados;
      for (const nome of Object.keys(CONFIG)) await montar(nome);   // zera os sinais internos de seleção
      conferir();
    });
  }

  function atualizarBotoes() {
    document.querySelectorAll('[data-rotulo]').forEach((b) => {
      b.setAttribute('aria-pressed', b.dataset.rotulo === estado.rotulo);
      b.disabled = estado.versao === 'atual';
    });
    document.querySelectorAll('[data-versao]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.versao === estado.versao));
  }

  function preencherBarra() {
    const caixa = document.getElementById('exemplos');
    EXEMPLOS.forEach((e) => {
      const b = document.createElement('button');
      b.type = 'button'; b.textContent = e.rotulo; b.dataset.exemplo = e.id;
      b.addEventListener('click', () => aplicarExemplo(e.id));
      caixa.appendChild(b);
    });
    document.querySelectorAll('[data-rotulo]').forEach((b) => b.addEventListener('click', async () => {
      estado.rotulo = b.dataset.rotulo;
      atualizarBotoes();
      views.arvore.signal('rotuloRota', estado.rotulo);
      await views.arvore.runAsync();
    }));
    document.querySelectorAll('[data-versao]').forEach((b) => b.addEventListener('click', async () => {
      estado.versao = b.dataset.versao;
      estado.selecao.arvore = null;
      atualizarBotoes();
      const pressionado = document.querySelector('#exemplos button[aria-pressed="true"]');
      await aplicarExemplo(pressionado ? pressionado.dataset.exemplo : 'inicial');
    }));
  }

  // ---------- conferência (somas de dentro da própria spec, ao vivo) ----------
  function conferir() {
    const v = views.arvore;
    const base = v.data('base');
    const nD = v.data('nD');
    const soma = (ls, campo) => ls.reduce((t, x) => t + (x[campo] || 0), 0);
    const sit = (tipo, s) => base.filter((x) => x.TipoAtivo === tipo && x.Situacao === s).length;
    const resumo = {
      balancas: soma(nD, 'nB'), pesos: soma(nD, 'nP'),
      situacaoBalancas: [sit('Balança', 'Vencida'), sit('Balança', 'Até 30 dias'), sit('Balança', 'Em dia')],
      situacaoPesos: [sit('Peso', 'Vencida'), sit('Peso', 'Até 30 dias'), sit('Peso', 'Em dia')],
      rotas: estado.versao === 'nova' ? new Set(v.data('nR').map((r) => r.rota)).size : null,
    };
    window.__conferencia = resumo;
    const c = D.conferencia;
    const filtrado = estado.diretoria || estado.area || estado.tag || Object.values(estado.selecao).some(Boolean);
    document.getElementById('conferencia').innerHTML =
      `<strong>Somas da árvore${filtrado ? ', com os filtros atuais' : ''}:</strong> ${resumo.balancas} balanças (${resumo.situacaoBalancas.join(' vencidas / ').replace(/ vencidas \/ (\d+) vencidas \/ /, ' vencidas / $1 até 30 dias / ')} em dia) · ` +
      `${resumo.pesos} pesos (${resumo.situacaoPesos.join(' vencidos / ').replace(/ vencidos \/ (\d+) vencidos \/ /, ' vencidos / $1 até 30 dias / ')} em dia)` +
      (resumo.rotas !== null ? ` · ${resumo.rotas} rotas, que não entram em nenhum total.` : '.') +
      ` <strong>Na planilha:</strong> ${c.balancas} balanças (${c.situacaoBalancas['Vencida']} / ${c.situacaoBalancas['Até 30 dias']} / ${c.situacaoBalancas['Em dia']}) · ${c.pesos} pesos (${c.situacaoPesos['Vencida']} / ${c.situacaoPesos['Até 30 dias']} / ${c.situacaoPesos['Em dia']}) · ${c.rotas} rotas.`;
    document.getElementById('fonte').textContent =
      `Dados: ${D.arquivo}, cópia local de ${D.modificado}, referência ${dataRef.toLocaleDateString('pt-BR')}, só Manutenível = 1.`;
  }

  // ---------- escala ----------
  function ajustar() {
    const barra = document.getElementById('barra').offsetHeight;
    const escala = Math.min((innerWidth - 16) / 1600, (innerHeight - barra - 16) / 900);
    const ext = document.getElementById('palcoExterno');
    ext.style.width = 1600 * escala + 'px';
    ext.style.height = 900 * escala + 'px';
    document.getElementById('palco').style.transform = `scale(${escala})`;
  }

  async function iniciar() {
    preencherBarra();
    preencherFiltros();
    atualizarBotoes();
    ajustar();
    addEventListener('resize', ajustar);
    for (const nome of Object.keys(CONFIG)) await montar(nome);
    await aplicarExemplo(parametros.get('exemplo') || 'a1a2');
    ajustar();
    window.__prototipo = { views, estado, D, aplicarExemplo, itemLinha, EXEMPLOS, conferir, atualizar };
    if (parametros.has('teste')) {
      const s = document.createElement('script');
      s.src = 'teste.js';
      document.body.appendChild(s);
    }
    document.body.dataset.pronto = '1';
  }
  iniciar().catch((e) => {
    document.body.insertAdjacentHTML('afterbegin', '<pre id="erro" style="color:#B83740;white-space:pre-wrap">' + esc(e && e.stack || e) + '</pre>');
    document.body.dataset.pronto = 'erro';
  });
})();
