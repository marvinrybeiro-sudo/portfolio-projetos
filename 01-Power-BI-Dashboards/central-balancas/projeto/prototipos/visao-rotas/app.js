// Protótipo "rota do peso na Visão Operacional". Os 4 visuais são specs Vega de verdade (as funções que o Deneb oferece
// são imitadas: pbiContainerWidth/Height, pbiCrossFilterApply/Clear, __selected__). Este arquivo faz só o papel do
// Power BI: calcula os dados de cada visual a partir das linhas da planilha e aplica os filtros.
// Parâmetros: ?exemplo=<id> &versao=atual &captura=1 (sem animação)
(function () {
  'use strict';
  const D = window.DADOS;
  const parametros = new URLSearchParams(location.search);
  const CAPTURA = parametros.has('captura');
  const REF = D.referencia + 'T00:00:00';
  const dataRef = new Date(REF);
  const DIAS_ATE_DOMINGO = (7 - dataRef.getDay()) % 7;   // [Fim da Semana de Referência] - [Data de Referência]
  const ALTURA_LINHA_ARVORE = 36;

  const estado = {
    versao: parametros.get('versao') === 'atual' ? 'atual' : 'proposta',
    diretoria: '', area: '', tag: null, semRota: null,
    selecao: { arvore: null, cartoes: null, agenda: null, lista: null },
  };
  const views = {};
  let alternadosAtual = '';

  // ---------- linhas e buscas ----------
  const linhas = () => (estado.semRota
    ? D.linhas.map((l) => (l.ChaveAtivo === estado.semRota ? Object.assign({}, l, { Rota: null, RotaTexto: null, RotaServicoTexto: null }) : l))
    : D.linhas);

  const busca = new Map();
  function buscaAdd(tag, chave) { if (!tag) return; if (!busca.has(tag)) busca.set(tag, new Set()); busca.get(tag).add(chave); }
  D.linhas.forEach((l) => {     // igual a Busca_Tag: TAG da balança traz a balança e os pesos dela
    if (l.TipoAtivo === 'Balança') { buscaAdd(l.Balanca, l.ChaveAtivo); return; }
    buscaAdd(l.Peso, l.ChaveAtivo);
    if (l.Balanca !== 'Sem vínculo') buscaAdd(l.Balanca, l.ChaveAtivo);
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
      const rotasAtraso = new Set();
      const ls = contexto('agenda');
      ls.forEach((l) => {
        if (!l.Semana) return;
        if (!semanas.has(l.Semana)) {
          semanas.set(l.Semana, { Semana: l.Semana, Ordem: l.Ordem, Balancas: 0, Pesos: 0, BalancasAtraso: 0, PesosAtraso: 0, rotas: new Set() });
        }
        const s = semanas.get(l.Semana);
        const atraso = l.Dias < 0;
        s[(l.TipoAtivo === 'Balança' ? 'Balancas' : 'Pesos') + (atraso ? 'Atraso' : '')] += 1;
        if (l.TipoAtivo === 'Peso' && l.Rota) (atraso ? rotasAtraso : s.rotas).add(l.Rota);
      });
      // [Rotas na Agenda] por semana; [Rotas Atrasadas na Agenda] = total, sem o filtro da semana (igual em todas as linhas).
      return [...semanas.values()].map((s) => {
        const linha = { Semana: s.Semana, Ordem: s.Ordem, Balancas: s.Balancas, Pesos: s.Pesos, BalancasAtraso: s.BalancasAtraso,
          PesosAtraso: s.PesosAtraso, Rotas: s.rotas.size, RotasAtraso: rotasAtraso.size };
        return marcar(linha, sel, sel && sel.semanas.has(s.Semana));
      });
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
  const proposta = () => estado.versao === 'proposta';
  const CONFIG = {
    cartoes: { el: 'vCartoes', spec: () => window.SPECS.cartoes, borda: 0 },
    arvore: { el: 'vArvore', spec: () => (proposta() ? window.SPECS.arvore : window.SPECS.arvoreAtual), borda: 2 },
    agenda: { el: 'vAgenda', spec: () => (proposta() ? window.SPECS.agenda : window.SPECS.agendaAtual), borda: 2 },
    lista: { el: 'vLista', spec: () => (proposta() ? window.SPECS.lista : window.SPECS.listaAtual), borda: 2 },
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
    if (nome === 'arvore') v.signal('alternados', alternadosAtual);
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
      views[nome].change('dataset', vega.changeset().remove(() => true).insert(DADOS_VISUAL[nome]()));
      await views[nome].runAsync();
    }
    conferir();
  }

  // ---------- dica (no Power BI, a dica padrão do relatório: lista chave–valor) ----------
  const dica = document.getElementById('dica');
  function esc(t) { return String(t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }
  function preencherDica(valor) {
    dica.innerHTML = typeof valor === 'object'
      ? '<table>' + Object.entries(valor).map(([k, x]) =>
        `<tr${/^(Rota|Próx\. execução da rota|Sem balança|O que fazer)$/.test(k) && proposta() ? ' class="novo"' : ''}><td>${esc(k)}</td><td>${esc(x)}</td></tr>`).join('') + '</table>'
      : esc(valor);
    dica.hidden = false;
  }
  function posicionarDica(x, y) {
    const r = dica.getBoundingClientRect();
    dica.style.left = Math.max(8, Math.min(x + 14, innerWidth - r.width - 8)) + 'px';
    dica.style.top = Math.max(8, Math.min(y + 14, innerHeight - r.height - 8)) + 'px';
  }
  function mostrarDica(_handler, evento, _item, valor) {
    if (valor === null || valor === undefined || valor === '') { dica.hidden = true; return; }
    preencherDica(valor);
    posicionarDica(evento.clientX, evento.clientY);
  }

  // ---------- localizar itens desenhados (para os exemplos) ----------
  function itens(view, nomeMarca) {
    const achados = [];
    (function andar(no) {
      if (!no) return;
      if (no.marktype && no.name === nomeMarca) achados.push(...no.items);
      (no.items || []).forEach((i) => (i.items || []).forEach(andar));
    }(view.scenegraph().root));
    return achados;
  }
  /** Posição do item na tela (soma as origens dos grupos). */
  function naTela(nome, item) {
    let x = item.x || 0;
    let y = item.y || 0;
    let g = item.mark.group;
    while (g) { x += g.x || 0; y += g.y || 0; g = g.mark && g.mark.group; }
    const el = document.getElementById(CONFIG[nome].el);
    const r = el.getBoundingClientRect();
    const escala = r.width / parseInt(el.style.width, 10);
    return { x: r.left + x * escala, y: r.top + y * escala, direita: r.right, escala };
  }
  function dicaEm(nome, item, aDireita) {
    preencherDica(item.tooltip);
    const p = naTela(nome, item);
    const r = dica.getBoundingClientRect();
    if (aDireita) posicionarDica(p.direita - 4, p.y - 14);
    else posicionarDica(p.x - r.width - 30, p.y - 14);
  }

  // ---------- exemplos ----------
  const FALTA = []; // exemplos ligados a balanças que não existem nos dados fictícios ficam ocultos
  function balanca(parcial) {
    const b = D.linhas.find((l) => l.TipoAtivo === 'Balança' && l.Balanca.includes(parcial));
    if (!b) { FALTA.push(parcial.replace(/[()]/g, '')); return { b: { ChaveAtivo: '?' }, idD: '?', idA: '?', idB: '?' }; }
    const idD = 'D>' + b.Diretoria;
    const idA = idD + '>' + b.Area;
    return { b, idD, idA, idB: idA + '>' + b.ChaveAtivo };
  }
  const diretorias = [...new Set(D.linhas.map((l) => l.Diretoria))];
  /** Fecha as outras diretorias (no nível 1, "alternado" = fechado; nos demais = aberto). */
  function abertos(diretoriaAberta, ids) {
    return diretorias.filter((d) => 'D>' + d !== diretoriaAberta).map((d) => '#D>' + d + '#').join('') + ids.map((i) => '#' + i + '#').join('');
  }
  const b17 = balanca('(B-17)');
  const a1 = balanca('(A-1)');
  const c13 = balanca('(C-13)');
  const pesoSemRota = D.linhas.find((l) => l.TipoAtivo === 'Peso' && l.Balanca.includes('(B-18)'));
  const pesoCompart = D.linhas.find((l) => l.TipoAtivo === 'Peso' && l.CompartilhadaTexto && l.CompartilhadaTexto.includes('(A-1)'));
  const semBalanca = D.linhas.find((l) => l.TipoAtivo === 'Peso' && l.ChaveBalanca && l.ChaveBalanca.indexOf('SV-') === 0 && !l.Compartilhada);
  const nv = semBalanca && { idD: 'D>' + semBalanca.Diretoria, idA: 'D>' + semBalanca.Diretoria + '>' + semBalanca.Area };

  const EXEMPLOS = [
    { id: 'arvore', rotulo: 'Dica do peso na árvore · B-17',
      nota: 'A árvore não muda: Diretoria › Área › Balança › Peso. A rota entra só na dica do peso (as duas últimas linhas, em destaque aqui).',
      arvore: () => abertos(b17.idD, [b17.idA, b17.idB]), rolarAte: b17.idB, dicaArvore: (d) => d.nivel === 4 && d.ChaveBalanca === b17.b.ChaveAtivo },
    { id: 'lista', rotulo: 'Lista · pesos da B-17',
      nota: 'Clique na balança B-17 na árvore: a lista mostra os 42 pesos, cada um com "balança • rota AR-...". A dica traz o rótulo da rota e a próxima execução no eAM.',
      arvore: () => abertos(b17.idD, [b17.idA]), rolarAte: b17.idA, clicar: b17.idB, dicaLista: 0 },
    { id: 'compart', rotulo: 'Peso compartilhado · A-1 e A-2',
      nota: 'Peso sem Parent Asset, indicado nas observações para A-1 e A-2: a linha fica "A-1 e A-2 • rota AR-...". A rota é a da A-1 (32 pesos, 16 deles também da A-2).',
      arvore: () => abertos(a1.idD, [a1.idA]), rolarAte: a1.idA, tag: pesoCompart && pesoCompart.Peso, dicaLista: 0 },
    { id: 'sembalanca', rotulo: 'Pesos sem balança · aviso',
      nota: 'Pedido de 01/12: os pesos sem balança (Parent Asset vazio, sem indicação nas observações; hoje 13 no LINGOTAMENTO) seguem no nó "Pesos não vinculados", que ganha o selo âmbar contornado "CORRIGIR NO eAM". A dica lista as TAGs e a ação. Compartilhados (A-1/A-2, C-13/C-14) seguem sob cada balança, sem aviso.',
      arvore: () => (nv ? abertos(nv.idD, [nv.idA]) : ''), rolarAte: nv && nv.idA, dicaArvore: (d) => d.noGrupo },
    { id: 'agenda', rotulo: 'Dica da agenda · pesos por rota',
      nota: 'A coluna da semana diz quantas rotas (serviços) estão por trás dos pesos: "24 em 1 rota" é um serviço só.',
      arvore: () => '', dicaAgenda: true },
    { id: 'semrota', rotulo: 'Peso sem rota (simulado)',
      nota: 'Hoje os 326 pesos ativos têm rota. Aqui a rota de 1 peso da B-18 foi apagada só para mostrar o caso: "sem rota" em cinza, sem cor de status.',
      arvore: () => abertos(c13.idD, []), semRota: pesoSemRota && pesoSemRota.ChaveAtivo, tag: pesoSemRota && pesoSemRota.Peso, dicaLista: 0 },
    { id: 'inicial', rotulo: 'Como abre no Power BI',
      nota: 'Estado inicial, igual ao de hoje: diretorias abertas, áreas fechadas. Passe o mouse num peso (árvore ou lista) ou numa coluna da agenda.', arvore: () => '' },
  ].filter((e) => !FALTA.some((t) => e.rotulo.includes(t)));

  async function aplicarExemplo(id) {
    const ex = EXEMPLOS.find((e) => e.id === id) || EXEMPLOS.find((e) => e.id === 'inicial') || EXEMPLOS[0]; id = ex.id;
    document.querySelectorAll('#exemplos button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.exemplo === id));
    document.getElementById('notaExemplo').textContent = ex.nota;
    dica.hidden = true;
    estado.diretoria = ''; estado.area = '';
    estado.selecao = { arvore: null, cartoes: null, agenda: null, lista: null };
    estado.semRota = ex.semRota || null;
    estado.tag = ex.tag ? busca.get(ex.tag) : null;
    document.getElementById('fTag').value = ex.tag || '';
    document.getElementById('fDiretoria').value = '';
    document.getElementById('fArea').value = '';
    alternadosAtual = ex.arvore();
    for (const nome of Object.keys(CONFIG)) await montar(nome);
    const v = views.arvore;
    const alvo = ex.rolarAte ? v.data('nos').find((n) => n.id === ex.rolarAte) : null;
    v.signal('rolagem', alvo ? Math.max(0, alvo.y0 - ALTURA_LINHA_ARVORE) : 0);
    await v.runAsync();
    if (ex.clicar) {
      const it = itens(v, 'linha').find((i) => i.datum.id === ex.clicar);
      aplicarSelecao('arvore', { item: { datum: it.datum } }, it.datum.filtro);
      v.signal('noSelecionado', it.datum.id);
      await v.runAsync();
      await atualizar();
    }
    conferir();
    if (ex.dicaArvore) {
      const it = itens(v, 'linha').find((i) => ex.dicaArvore(i.datum));
      if (it) dicaEm('arvore', it, true);
    }
    if (ex.dicaLista !== undefined) {
      const ls = itens(views.lista, 'linha').filter((i) => i.datum.TipoAtivo === 'Peso').sort((a, b) => a.datum.linhaN - b.datum.linhaN);
      if (ls[ex.dicaLista]) dicaEm('lista', ls[ex.dicaLista], false);
    }
    if (ex.dicaAgenda) {
      const caixa = document.getElementById('vAgenda').getBoundingClientRect();
      const visivel = (i) => { const p = naTela('agenda', i); return p.x > caixa.left && p.x < caixa.right - 60; };
      const fx = itens(views.agenda, 'faixa').filter((i) => !i.datum.ehAtraso && i.datum.Pesos > 0 && visivel(i));
      const it = fx.sort((a, b) => b.datum.Pesos - a.datum.Pesos)[0];
      if (it) dicaEm('agenda', it, false);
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
    tag.addEventListener('input', () => {
      const novo = busca.get(tag.value.trim()) || null;
      if (novo !== estado.tag) { estado.tag = novo; atualizar(); }
    });
    document.getElementById('limpar').addEventListener('click', async () => {
      estado.diretoria = ''; estado.area = ''; estado.tag = null;
      estado.selecao = { arvore: null, cartoes: null, agenda: null, lista: null };
      sel.value = ''; area.value = ''; tag.value = '';
      if (views.arvore) alternadosAtual = views.arvore.signal('alternados');
      for (const nome of Object.keys(CONFIG)) await montar(nome);   // zera os sinais internos de seleção
      conferir();
    });
  }

  function atualizarBotoes() {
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
    document.querySelectorAll('[data-versao]').forEach((b) => b.addEventListener('click', async () => {
      estado.versao = b.dataset.versao;
      atualizarBotoes();
      const pressionado = document.querySelector('#exemplos button[aria-pressed="true"]');
      await aplicarExemplo(pressionado ? pressionado.dataset.exemplo : 'inicial');
    }));
  }

  // ---------- conferência ----------
  function conferir() {
    const c = D.conferencia;
    const ls = linhas();
    const pesos = ls.filter((l) => l.TipoAtivo === 'Peso');
    const comRota = pesos.filter((l) => l.Rota).length;
    const rotas = new Set(pesos.filter((l) => l.Rota).map((l) => l.Rota)).size;
    window.__conferencia = { pesos: pesos.length, comRota, semRota: pesos.length - comRota, rotas };
    document.getElementById('conferencia').innerHTML =
      `<strong>Pesos ativos:</strong> ${pesos.length} · <strong>com rota:</strong> ${comRota} · <strong>sem rota:</strong> ${pesos.length - comRota}` +
      (estado.semRota ? ' (1 simulado pelo exemplo)' : '') + ` · <strong>rotas:</strong> ${rotas} (todas no eAM: ${c.rotasNoEam} atividades AR- da CS-CALIB; ` +
      `${c.rotasUmPeso} com 1 peso; maior ${c.maiorRota[0]} com ${c.maiorRota[1]}; intervalo 336 dias em ${c.intervalos['336'] || 0}, 168 em ${c.intervalos['168'] || 0}).` +
      ` <strong>Balanças:</strong> ${c.balancas} (${c.situacaoBalancas['Vencida']} vencidas / ${c.situacaoBalancas['Até 30 dias']} até 30 dias / ${c.situacaoBalancas['Em dia']} em dia)` +
      ` · <strong>pesos:</strong> ${c.situacaoPesos['Vencida']} / ${c.situacaoPesos['Até 30 dias']} / ${c.situacaoPesos['Em dia']}` +
      ` · vínculo: ${c.vinculo['Vinculado']} vinculados, ${c.vinculo['Indicado nas observações']} pelas observações, ${c.vinculo['Não vinculado']} sem vínculo.`;
    document.getElementById('fonte').textContent =
      `Dados: ${D.arquivo} (cópia local de ${D.modificado}) e ${D.quasar} (${D.quasarModificado}); referência ${dataRef.toLocaleDateString('pt-BR')}; ` +
      'só Manutenível = 1; prazo do peso = última calibração + 730 dias (validade do certificado, como no modelo).';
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
    await aplicarExemplo(parametros.get('exemplo') || 'arvore');
    ajustar();
    window.__prototipo = { views, estado, D, aplicarExemplo, itens, EXEMPLOS };
    document.body.dataset.pronto = '1';
  }
  iniciar().catch((e) => {
    document.body.insertAdjacentHTML('afterbegin', '<pre id="erro" style="color:#B83740;white-space:pre-wrap">' + esc(e && e.stack || e) + '</pre>');
    document.body.dataset.pronto = 'erro';
  });
}());
