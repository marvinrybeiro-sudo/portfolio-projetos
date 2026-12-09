/* Tela do sorteador: estado, abas, edição, exportação e importação do Excel. */
(() => {
  const M = Motor, X = Xlsx;
  const CHAVE = 'sorteador-plantao-pcs-2027:v1';
  const clone = o => JSON.parse(JSON.stringify(o));
  const h = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const $ = s => document.querySelector(s);

  /* ---------- Estado (guardado no navegador) ---------- */
  let E;
  try { E = JSON.parse(localStorage.getItem(CHAVE)); } catch (e) { E = null; }
  if (!E || !E.dados || E.dados.versao !== DADOS_PADRAO.versao) E = { dados: clone(DADOS_PADRAO), escala: null, original: null, semente: null, geradoEm: null, aval: null };
  let aba = 'escala', filtro = 'todos', destaque = '';
  const salvar = () => { try { localStorage.setItem(CHAVE, JSON.stringify(E)); } catch (e) { } };
  const cfg = () => E.dados.cfg;
  let _ctx = null, _ctxChave = '';
  function ctx() {
    const k = JSON.stringify([E.dados.equipe, E.dados.feriados, E.dados.ferias, E.dados.apelidos, E.dados.cfg]);
    if (k !== _ctxChave) { _ctx = M.preparar(E.dados, cfg()); _ctxChave = k; }
    return _ctx;
  }
  // Garante uma posição na escala para cada bloco do calendário atual
  function escalaAjustada() {
    if (!E.escala) return null;
    const c = ctx(), esc = {};
    c.blocos.forEach(b => {
      const a = (E.escala[b.id] || []).slice();
      while (a.length < b.vagas) a.push(null);
      esc[b.id] = a;
    });
    return esc;
  }
  function toast(msg, ms = 3200) { const t = $('#toast'); t.textContent = msg; t.classList.add('on'); clearTimeout(t._t); t._t = setTimeout(() => t.classList.remove('on'), ms); }
  function carregando(on, txt) { $('#carregando').classList.toggle('on', on); if (txt) $('#carregandoTxt').textContent = txt; }

  /* ---------- Sorteio ---------- */
  function sortear(semente) {
    carregando(true, 'Sorteando e balanceando a escala…');
    setTimeout(() => {
      try {
        const s = semente ?? Math.floor(Math.random() * 900000) + 100000;
        const r = M.sortear(E.dados, cfg(), s);
        E.escala = r.escala; E.original = clone(r.escala); E.semente = s; E.geradoEm = new Date().toISOString();
        salvar(); aba = 'escala'; render();
        const a = r.avaliacao;
        toast(a.vazias || a.nv[9] ? 'Sorteio feito, mas há vagas que nenhuma regra permite preencher. Veja os alertas.' : `Sorteio ${s} pronto e balanceado.`);
      } catch (e) { console.error(e); toast('Erro no sorteio: ' + e.message, 6000); }
      carregando(false);
    }, 30);
  }

  /* ---------- Render geral ---------- */
  function render() {
    document.querySelectorAll('#abas button').forEach(b => b.classList.toggle('ativa', b.dataset.aba === aba));
    const app = $('#app');
    const y = window.scrollY;
    app.innerHTML = ({ escala: vEscala, painel: vPainel, resumo: vResumo, equipe: vEquipe, calendario: vCalendario, regras: vRegras })[aba]();
    window.scrollTo(0, y);
  }

  /* ---------- Aba Escala ---------- */
  function vEscala() {
    const c = ctx(), esc = escalaAjustada();
    if (!esc) return `<div class="cartao vazio">
      <h2>Escala de plantão ${cfg().ano}</h2>
      <p>O sorteio monta ${c.blocos.length} plantões (todos os fins de semana e feriados de ${M.brAno(c.blocos[0].ini)} a ${M.brAno(c.blocos[c.blocos.length - 1].fim)}), respeita férias e as regras de 2026 e equilibra plantões, dias e dias de feriado entre ${c.pessoas.length} pessoas.</p>
      <p class="pequeno">Antes de sortear, confira as abas <b>Equipe e férias</b>, <b>Calendário</b> e <b>Regras</b>.</p>
      <button class="btn primario grande" data-acao="sortear">Sortear escala ${cfg().ano}</button>
    </div>`;
    const val = M.validar(c, esc), st = M.estatisticas(c, esc), av = M.avaliar(c, esc);
    let nAlertas = 0, nGraves = 0;
    Object.values(val).forEach(vs => vs.forEach(v => { if (v.length) nAlertas++; if (v.some(x => x.nivel === 9)) nGraves++; }));
    const P = c.pessoas;
    const ano = P.filter(p => p.fator > 0.9), parcial = P.filter(p => p.fator <= 0.9);
    const faixa = (lista, k) => { if (!lista.length) return '–'; const v = lista.map(p => st.get(p.id)[k]); const a = Math.min(...v), b = Math.max(...v); return a === b ? `${a}` : `${a} a ${b}`; };
    const alterados = contarAlteracoes(esc);
    let html = `<div class="cartao no-print"><div class="linha">
      <div><h2>Escala ${cfg().ano}</h2><div class="muted pequeno">Sorteio nº <b>${h(E.semente ?? 'importado')}</b>${E.geradoEm ? ' · ' + new Date(E.geradoEm).toLocaleString('pt-BR') : ''}${alterados ? ` · <span class="selo ok">${alterados} troca(s) manual(is)</span>` : ''}</div></div>
      <span class="espaco"></span>
      <label class="campo">Nº do sorteio<input type="number" id="inSemente" value="${h(E.semente ?? '')}" style="width:120px"></label>
      <button class="btn" data-acao="repetir" title="Refaz o sorteio com este número: o resultado é sempre o mesmo">Refazer com este nº</button>
      <button class="btn primario" data-acao="sortear">Sortear de novo</button>
      ${alterados ? '<button class="btn" data-acao="desfazer">Desfazer trocas</button>' : ''}
    </div></div>
    <div class="kpis">
      <div class="kpi"><div class="rot">Plantões no ano</div><div class="val">${c.blocos.length}</div><div class="ref muted">${c.blocos.reduce((s, b) => s + b.vagas, 0)} vagas · ${c.blocos.filter(b => b.vagas > 1).length} com 2 pessoas</div></div>
      <div class="kpi"><div class="rot">Plantões por pessoa</div><div class="val">${faixa(ano, 'qt')}</div><div class="ref muted">ano inteiro${parcial.length ? ` · ${faixa(parcial, 'qt')} no 2º semestre` : ''}</div></div>
      <div class="kpi"><div class="rot">Dias de plantão por pessoa</div><div class="val">${faixa(ano, 'dias')}</div><div class="ref muted">ano inteiro${parcial.length ? ` · ${faixa(parcial, 'dias')} no 2º sem.` : ''}</div></div>
      <div class="kpi"><div class="rot">Dias de feriado por pessoa</div><div class="val">${faixa(ano, 'diasFer')}</div><div class="ref muted">feriados + compensações${parcial.length ? ` · ${faixa(parcial, 'diasFer')} no 2º sem.` : ''}</div></div>
      <div class="kpi"><div class="rot">Alertas</div><div class="val" style="color:${nAlertas ? 'var(--status-vencida-texto)' : 'var(--status-em-dia-texto)'}">${nAlertas}</div><div class="ref">${nAlertas ? `<span class="selo alerta">${nGraves} grave(s)</span>` : '<span class="selo ok">todas as regras atendidas</span>'}</div></div>
    </div>
    <div class="cartao">
      <div class="linha" style="margin-bottom:10px"><h3>Plantões</h3><span class="espaco"></span>
        <div class="filtros no-print">${[['todos', 'Todos'], ['feriados', 'Só feriados'], ['alertas', 'Com alerta']].map(([k, t]) => `<button data-filtro="${k}" class="${filtro === k ? 'ativo' : ''}">${t}</button>`).join('')}</div></div>
      <div class="tabela-rolagem"><table><thead><tr><th>Datas</th><th class="num">Dias</th><th>Tipo</th><th>Plantonista(s)</th><th>Próximos sugeridos</th><th>Alertas</th></tr></thead><tbody>`;
    let mes = -1;
    const MESES = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'];
    const ordenadas = P.slice().sort((a, b) => a.nome.localeCompare(b.nome));
    const por = M.indexar(c, esc);
    for (const b of c.blocos) {
      const vs = val[b.id]; const tem = vs.some(v => v.length);
      if (filtro === 'feriados' && !b.temFeriado) continue;
      if (filtro === 'alertas' && !tem) continue;
      const m = +M.iso(b.ini).slice(5, 7) - 1;
      if (m !== mes) { mes = m; html += `<tr class="mes"><td colspan="6">${MESES[m]}</td></tr>`; }
      const selo = b.prolongado ? `<span class="selo prol">Feriado prolongado</span>` : b.temFeriado ? `<span class="selo fer">Feriado</span>` : `<span class="selo fds">Fim de semana</span>`;
      const vagas = esc[b.id].map((id, i) => {
        const orig = (E.original && E.original[b.id] || [])[i];
        const ruim = vs[i] && vs[i].some(x => x.nivel === 9);
        const opts = ['<option value="">— vazio —</option>'].concat(ordenadas.map(p => {
          const v = M.violacoes(c, p, b, por, b.id).filter(x => !(x.cod === 'duplicado' && p.id === id));
          const s = st.get(p.id);
          const marca = v.some(x => x.nivel === 9) ? ' ⛔' : v.length ? ' ⚠' : '';
          return `<option value="${h(p.id)}" ${p.id === id ? 'selected' : ''}>${h(p.nome)} (${s.qt})${marca}</option>`;
        }));
        return `<select class="vaga ${orig !== undefined && orig !== id ? 'alterada' : ''} ${ruim ? 'ruim' : ''}" data-bloco="${b.id}" data-i="${i}" title="${orig && orig !== id ? 'Antes: ' + h(nomeDe(orig)) : ''}">${opts.join('')}</select>`;
      }).join('<div style="height:4px"></div>');
      const sup = M.suplentes(c, esc, b, 3);
      const al = vs.flat();
      html += `<tr class="${tem ? 'com-alerta' : ''} ${b.prolongado ? 'prolongado' : b.temFeriado ? 'feriado' : ''}">
        <td><b>${M.SEMANA[M.dow(b.ini)]} ${M.br(b.ini)}</b>${b.dias > 1 ? ` a ${M.SEMANA[M.dow(b.fim)]} ${M.br(b.fim)}` : ''}${b.nomeFeriado ? `<div class="pequeno muted">${h(b.nomeFeriado)}</div>` : ''}</td>
        <td class="num">${b.dias}</td><td>${selo}</td><td>${vagas}</td>
        <td class="sup">${sup.length ? sup.map(p => `<b>${h(p.nome)}</b>`).join(', ') : '–'}</td>
        <td>${al.length ? `<ul class="alertas">${al.map(x => `<li class="n${x.nivel}">${h(x.txt)}</li>`).join('')}</ul>` : '<span class="selo ok">OK</span>'}</td></tr>`;
    }
    html += `</tbody></table></div>
      <p class="pequeno muted no-print">⛔ = regra que não pode ser quebrada (férias, Carnaval/Natal, início no 2º semestre). ⚠ = pode, mas fica pior (feriado prolongado em 2026 ou plantões próximos demais). O número entre parênteses é quantos plantões a pessoa já tem. "Próximos sugeridos" = quem melhor assume se alguém precisar trocar.</p></div>`;
    return html;
  }
  const nomeDe = id => (E.dados.equipe.find(p => p.id === id) || { nome: id }).nome;
  function contarAlteracoes(esc) {
    if (!E.original) return 0; let n = 0;
    Object.keys(esc).forEach(k => (esc[k] || []).forEach((id, i) => { const o = (E.original[k] || [])[i]; if ((o || null) !== (id || null)) n++; }));
    return n;
  }

  /* ---------- Aba Calendário visual (horizonte do ano) ---------- */
  function nomesCurtos(pessoas) {
    const prim = p => p.nome.split(' ')[0];
    const conta = {}; pessoas.forEach(p => conta[prim(p)] = (conta[prim(p)] || 0) + 1);
    return new Map(pessoas.map(p => { const t = p.nome.split(' '); return [p.id, conta[prim(p)] > 1 ? `${t[0]} ${t[t.length - 1][0]}.` : t[0]]; }));
  }
  function vPainel() {
    const c = ctx(), esc = escalaAjustada();
    if (!esc) return `<div class="cartao vazio"><h2>Ainda não há escala</h2><p>Faça o sorteio na aba Escala para ver o calendário.</p><button class="btn primario grande" data-acao="sortear">Sortear escala ${cfg().ano}</button></div>`;
    const curto = nomesCurtos(c.pessoas);
    const nm = id => curto.get(id) || nomeDe(id).split(' ')[0];
    const dia = new Map();
    c.blocos.forEach(b => { for (let k = b.ini; k <= b.fim; k++) dia.set(k, { b, ids: (esc[b.id] || []).filter(Boolean) }); });
    const fer = new Map(); E.dados.feriados.forEach(f => { if (f.data) fer.set(M.dn(f.data), f); });
    const ini0 = c.blocos[0].ini, fimN = c.blocos[c.blocos.length - 1].fim;
    const prim = M.dn(M.iso(ini0).slice(0, 8) + '01');
    const prev = new Map(); c.hist.previos.forEach(o => { for (let k = o.ini; k <= o.fim; k++) if (k >= prim && !dia.has(k)) prev.set(k, [...(prev.get(k) || []), o.pessoaId]); });
    const P = destaque && c.pmap.get(destaque);
    const ehFerias = k => P && P.fer.some(([a, z]) => k >= a && k <= z);
    const MESES = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'];
    const st = M.estatisticas(c, esc);
    let html = `<div class="cartao no-print"><div class="linha"><h2>Calendário ${cfg().ano}</h2><span class="muted pequeno">Clique num nome para destacar os plantões e as férias da pessoa.</span></div>
      <div class="chips" style="margin-top:10px">${c.pessoas.slice().sort((a, b) => a.nome.localeCompare(b.nome)).map(p => `<button class="pessoa ${destaque === p.id ? 'ativo' : ''}" data-destaque="${h(p.id)}">${h(p.nome)} <span>${st.get(p.id).qt}</span></button>`).join('')}</div>
      ${P ? (() => { const r = M.resumo(c, esc).find(x => x.p.id === P.id); return `<div class="nota" style="margin-bottom:0"><b>${h(P.nome)}</b>: ${r.qt} plantões · ${r.dias} dias · ${r.diasFer} dias de feriado · ${r.blocos.map(b => M.br(b.ini) + (b.dias > 1 ? '–' + M.br(b.fim) : '')).join(', ')}${P.fer.length ? ` · férias: ${P.fer.map(([a, z]) => M.br(a) + ' a ' + M.br(z)).join(', ')}` : ''}</div>`; })() : ''}
      </div>
      <div class="legenda pequeno"><span><i class="dia plantao"></i>Fim de semana</span><span><i class="dia fer"></i>Feriado</span><span><i class="dia prol"></i>Feriado prolongado</span><span><i class="dia prev"></i>Escala 2026</span>${P ? '<span><i class="dia dest"></i>' + h(P.nome.split(' ')[0]) + '</span><span><i class="dia ferias"></i>Férias</span>' : ''}<span>● feriado ou compensação</span></div>
      <div class="meses">`;
    let m0 = prim;
    while (m0 <= fimN) {
      const iso0 = M.iso(m0), ano = +iso0.slice(0, 4), mes = +iso0.slice(5, 7);
      const prox = M.dn(mes === 12 ? `${ano + 1}-01-01` : `${ano}-${String(mes + 1).padStart(2, '0')}-01`);
      html += `<div class="mesc"><h3>${MESES[mes - 1]} ${ano}</h3><div class="semana">${['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom'].map(d => `<div class="cab">${d}</div>`).join('')}`;
      for (let i = 0; i < (M.dow(m0) + 6) % 7; i++) html += '<div></div>';
      for (let k = m0; k < prox; k++) {
        const d = dia.get(k), f = fer.get(k), pv = prev.get(k);
        let cls = 'util', quem = '', tit = M.SEMANA[M.dow(k)] + ' ' + M.brAno(k);
        if (d) {
          cls = d.b.prolongado ? 'prol' : d.b.temFeriado ? 'fer' : 'plantao';
          quem = d.ids.map(nm).join('<br>') || '<i>vago</i>';
          tit += ' · ' + (d.ids.map(nomeDe).join(' e ') || 'vago') + (d.b.nomeFeriado ? ' · ' + d.b.nomeFeriado : '');
          if (P) cls += d.ids.includes(P.id) ? ' dest' : ' apagado';
        } else if (pv) { cls = 'prev'; quem = pv.map(nm).join('<br>'); tit += ' · ' + pv.map(nomeDe).join(' e ') + ' (escala 2026)'; if (P) cls += pv.includes(P.id) ? ' dest' : ' apagado'; }
        else if (f) { tit += ' · ' + f.nome; }
        if (f && !tit.includes(f.nome)) tit += ' · ' + f.nome;
        if (ehFerias(k) && !(d && d.ids.includes(P.id))) cls += ' ferias';
        html += `<div class="dia ${cls}" title="${h(tit)}"><span class="n">${+M.iso(k).slice(8, 10)}${f ? ' ●' : ''}</span><span class="quem">${quem}</span></div>`;
      }
      html += '</div></div>';
      m0 = prox;
    }
    return html + '</div>';
  }

  /* ---------- Aba Resumo ---------- */
  function vResumo() {
    const c = ctx(), esc = escalaAjustada();
    if (!esc) return `<div class="cartao vazio"><h2>Ainda não há escala</h2><p>Faça o sorteio na aba Escala.</p></div>`;
    const rs = M.resumo(c, esc).sort((a, b) => (a.p.seq || 99) - (b.p.seq || 99));
    const maxD = Math.max(1, ...rs.map(r => r.dias));
    return `<div class="cartao"><h2>Resumo por pessoa</h2>
      <p class="muted pequeno">Quem entra no 2º semestre tem a meta proporcional (metade). Dias de feriado = feriados e compensações dentro do plantão.</p>
      <div class="tabela-rolagem"><table><thead><tr><th>Nome</th><th>Função</th><th>Disponível</th><th class="num">Plantões</th><th class="num">Dias</th><th></th><th class="num">Dias de feriado</th><th class="num">Prolongados</th><th>Datas</th><th>Férias consideradas</th></tr></thead><tbody>
      ${rs.map(r => `<tr><td><b>${h(r.p.nome)}</b></td><td>${h(r.p.funcao)}</td>
        <td class="pequeno">${r.p.fator < 0.99 ? 'a partir de ' + M.brAno(r.p.desdeN) : 'ano todo'}</td>
        <td class="num">${r.qt}</td><td class="num">${r.dias}</td>
        <td><div class="barra"><span style="width:${r.dias / maxD * 100}%"></span></div></td>
        <td class="num">${r.diasFer}</td><td class="num">${r.prol}</td>
        <td><div class="chips">${r.blocos.map(b => `<span class="chip ${b.prolongado ? 'prol' : b.temFeriado ? 'fer' : ''}" title="${h(b.nomeFeriado)}">${M.br(b.ini)}${b.dias > 1 ? '–' + M.br(b.fim) : ''}</span>`).join('')}</div></td>
        <td class="pequeno">${r.p.fer.length ? r.p.fer.map(([a, z]) => `${M.br(a)} a ${M.br(z)}`).join('<br>') : '<span class="muted">nenhuma</span>'}</td></tr>`).join('')}
      </tbody></table></div></div>`;
  }

  /* ---------- Aba Equipe e férias ---------- */
  function vEquipe() {
    const d = E.dados, c = ctx();
    const lig = M.ligarFerias(d, d.equipe);
    const ini = M.dn(cfg().inicio), fim = c.fimPer;
    return `<div class="cartao"><div class="linha"><h2>Equipe do plantão</h2><span class="espaco"></span><button class="btn pequeno" data-acao="addPessoa">+ Adicionar pessoa</button></div>
      <p class="muted pequeno">Desmarque quem não entra no plantão de ${cfg().ano}. "Entra a partir de" vale para quem só começa depois (regras 5 e 6).</p>
      <table><thead><tr><th>No plantão</th><th>Seq</th><th>Nome</th><th>Função</th><th>Entra a partir de</th><th>Sai em</th><th></th></tr></thead><tbody>
      ${d.equipe.map((p, i) => `<tr>
        <td><input type="checkbox" data-eq="${i}" data-campo="ativo" ${p.ativo ? 'checked' : ''}></td>
        <td><input type="number" data-eq="${i}" data-campo="seq" value="${h(p.seq ?? '')}" style="width:60px"></td>
        <td><input type="text" data-eq="${i}" data-campo="nome" value="${h(p.nome)}"></td>
        <td><input type="text" data-eq="${i}" data-campo="funcao" value="${h(p.funcao)}"></td>
        <td><input type="date" data-eq="${i}" data-campo="desde" value="${h(p.desde || '')}"></td>
        <td><input type="date" data-eq="${i}" data-campo="ate" value="${h(p.ate || '')}"></td>
        <td><button class="btn pequeno perigo" data-acao="delPessoa" data-i="${i}">Remover</button></td></tr>`).join('')}
      </tbody></table></div>
      <div class="cartao"><div class="linha"><h2>Férias ${cfg().ano}</h2><span class="espaco"></span><button class="btn pequeno" data-acao="carregarFerias">Carregar planilha de férias</button></div>
      <p class="muted pequeno">Vindo de "Controle de férias PC&amp;S ${cfg().ano}.xlsx". Linhas repetidas já foram juntadas. Se um nome não bater com a equipe, escolha a pessoa em "É quem no plantão".</p>
      <table><thead><tr><th>Nome na planilha</th><th>É quem no plantão</th><th>Saída</th><th class="num">Dias</th><th>Retorno</th><th>Situação</th></tr></thead><tbody>
      ${lig.map((f, i) => {
        let sit;
        if (!f.valido) sit = '<span class="selo fds">sem data</span>';
        else { const a = M.dn(f.ini), z = a + f.dias - 1; sit = (z < ini || a > fim) ? '<span class="selo aviso">fora de ' + cfg().ano + ' — ignorada</span>' : f.pessoaId ? '<span class="selo ok">considerada</span>' : '<span class="selo fds">não está no plantão</span>'; }
        const conf = f.como && f.como !== 'exato' && f.como !== 'confirmado' ? ` <span class="selo aviso" title="Ligado por ${h(f.como)}">confira</span>` : '';
        return `<tr><td>${h(f.nome)}</td>
        <td><select data-apelido="${h(M.norm(f.nome))}"><option value="">— não está no plantão —</option>${d.equipe.map(p => `<option value="${h(p.id)}" ${p.id === f.pessoaId ? 'selected' : ''}>${h(p.nome)}</option>`).join('')}</select>${conf}</td>
        <td>${f.valido ? M.brAno(M.dn(f.ini)) : '–'}</td><td class="num">${f.dias || '–'}</td><td>${f.valido ? M.brAno(M.dn(f.ini) + f.dias) : '–'}</td><td>${sit}</td></tr>`;
      }).join('')}
      </tbody></table>
      ${(() => { const sem = c.pessoas.filter(p => !lig.some(f => f.pessoaId === p.id && f.valido)); return sem.length ? `<div class="nota aviso">Sem férias cadastradas para ${cfg().ano}: ${sem.map(p => h(p.nome)).join(', ')}. O sorteio considera que estão disponíveis o ano todo.</div>` : ''; })()}
      </div>`;
  }

  /* ---------- Aba Calendário ---------- */
  function vCalendario() {
    const d = E.dados, c = ctx();
    return `<div class="cartao"><div class="linha"><h2>Feriados e compensações</h2><span class="espaco"></span><button class="btn pequeno" data-acao="addFeriado">+ Adicionar data</button></div>
      <p class="muted pequeno">Do Calendário EMPRESAX ${cfg().ano}. A "chave" liga o mesmo feriado entre anos (regras 1 a 3): use a mesma chave em todas as datas do feriado (ex.: carnaval). Compensação = dia de folga emendado ao feriado.</p>
      <table><thead><tr><th>Data</th><th>Dia</th><th>Tipo</th><th>Motivo</th><th>Chave</th><th></th></tr></thead><tbody>
      ${d.feriados.map((f, i) => `<tr>
        <td><input type="date" data-fer="${i}" data-campo="data" value="${h(f.data)}"></td>
        <td class="muted">${f.data ? M.SEMANA[M.dow(M.dn(f.data))] : ''}</td>
        <td><select data-fer="${i}" data-campo="tipo">${['Feriado', 'Compensação'].map(t => `<option ${t === f.tipo ? 'selected' : ''}>${t}</option>`).join('')}</select></td>
        <td><input type="text" data-fer="${i}" data-campo="nome" value="${h(f.nome)}" style="width:100%"></td>
        <td><input type="text" data-fer="${i}" data-campo="chave" value="${h(f.chave || '')}" style="width:120px"></td>
        <td><button class="btn pequeno perigo" data-acao="delFeriado" data-i="${i}">Remover</button></td></tr>`).join('')}
      </tbody></table></div>
      <div class="cartao"><h2>Plantões que o calendário gera</h2>
      <p class="muted pequeno">Fins de semana emendados com feriados e compensações. ${c.blocos.length} plantões, ${c.blocos.filter(b => b.temFeriado).length} com feriado.</p>
      <div class="chips">${c.blocos.filter(b => b.temFeriado).map(b => `<span class="chip ${b.prolongado ? 'prol' : 'fer'}">${M.br(b.ini)}${b.dias > 1 ? '–' + M.br(b.fim) : ''} · ${b.dias}d · ${b.vagas}p · ${h(b.nomeFeriado)}</span>`).join('')}</div></div>`;
  }

  /* ---------- Aba Regras ---------- */
  function vRegras() {
    const c = ctx(), k = cfg(), H = c.hist;
    const nomes = set => [...set].map(nomeDe).sort().join(', ') || '–';
    return `<div class="cartao"><h2>Regras aplicadas no sorteio</h2>
      <ol class="regras">
        <li>Plantão em <b>todos os fins de semana e feriados</b>, de <input type="date" data-cfg="inicio" value="${k.inicio}"> até <input type="date" data-cfg="fim" value="${k.fim}"> (feriados e compensações emendados ao fim de semana formam um plantão só).</li>
        <li>Quem ficou no <b>Carnaval 2026</b> não fica no Carnaval ${k.ano}: <span class="muted">${nomes(H.carnaval)}</span>.</li>
        <li>Quem ficou no <b>Natal 2026</b> não fica no Natal ${k.ano}: <span class="muted">${nomes(H.natal)}</span>.</li>
        <li>Quem pegou feriado nas <b>datas vermelhas de 2026</b>
          <select data-cfg="modoRegra3"><option value="qualquer" ${k.modoRegra3 === 'qualquer' ? 'selected' : ''}>não pega nenhum feriado prolongado em ${k.ano}</option><option value="mesmo" ${k.modoRegra3 === 'mesmo' ? 'selected' : ''}>não repete o mesmo feriado em ${k.ano}</option></select>:
          <span class="muted">${[...H.vermelho.keys()].map(nomeDe).sort().join(', ')}</span>.
          <div class="pequeno muted">Feriado prolongado = feriado ou compensação emendado ao fim de semana, com <input type="number" data-cfg="minDiasProlongado" value="${k.minDiasProlongado}" style="width:56px"> dias ou mais. Se não houver ninguém livre, o sorteio quebra esta regra e avisa.</div></li>
        <li>Plantão de até ${k.diasParaDois - 1} dias: 1 pessoa. A partir de <input type="number" data-cfg="diasParaDois" value="${k.diasParaDois}" style="width:56px"> dias: 2 pessoas.</li>
        <li>Helena e Otávio só a partir do 2º semestre (data em "Equipe e férias").${(E.dados.foraDoTime || []).length ? ` Saíram do time: ${E.dados.foraDoTime.map(h).join(', ')}.` : ''}</li>
        <li>O sistema sugere os <b>próximos</b> para cada plantão (coluna "Próximos sugeridos"), pela ordem de quem tem menos plantões e está livre.</li>
        <li>Ninguém cai em plantão durante as <b>férias</b>.</li>
        <li><b>Equilíbrio:</b> igualar plantões, dias de plantão e dias de feriado por pessoa (proporcional para quem entra no 2º semestre) e espaçar os plantões de cada um. Intervalo mínimo entre plantões da mesma pessoa: <input type="number" data-cfg="intervaloMin" value="${k.intervaloMin}" style="width:56px"> dias.</li>
      </ol>
      <div class="nota">Como funciona: o sorteio faz ${k.rodadas} rodadas, preenchendo primeiro os feriados (com menos gente apta) e depois os fins de semana. Fica com as ${k.finalistas} melhores e, em cada uma, testa ${k.passosMelhoria.toLocaleString('pt-BR')} trocas entre pessoas, mantendo só as que deixam a escala mais equilibrada sem quebrar regras. O número do sorteio garante o mesmo resultado se refeito.</div>
      ${H.semId.length ? `<div class="nota aviso">Nomes da escala 2026 que não estão na equipe: ${H.semId.map(h).join(', ')}.</div>` : ''}
      </div>
      <div class="cartao"><h2>Folgas (regras da escala 2026)</h2><ol class="regras">
        <li>Plantão de dois e/ou três dias: direito a um dia de folga.</li><li>Plantão a partir de quatro dias: dois dias de folga.</li>
        <li>A folga deve ser compensada na semana seguinte ao plantão. Se o plantonista optar por não tirar, a folga é perdida.</li>
        <li>Se a folga não puder ser tirada na semana (recusada pela liderança), o plantonista escolhe uma data dentro do mês do plantão, combinando com a liderança.</li>
        <li>Fica vetada a folga em dias anteriores ou posteriores aos feriados prolongados.</li></ol></div>
      <div class="cartao no-print"><h3>Dados</h3><p class="muted pequeno">Tudo o que você muda aqui fica salvo neste navegador.</p>
        <button class="btn perigo" data-acao="restaurar">Voltar aos dados originais das planilhas</button></div>`;
  }

  /* ---------- Exportar Excel ---------- */
  function exportar(soBlob) {
    const c = ctx(), esc = escalaAjustada();
    if (!esc) { toast('Faça o sorteio antes de baixar o Excel.'); return; }
    const S = X.S, k = cfg(), val = M.validar(c, esc), st = M.estatisticas(c, esc);
    const equipe = E.dados.equipe.slice().sort((a, b) => (a.seq || 99) - (b.seq || 99));
    const B = c.blocos, C0 = 5, nB = B.length, CT = C0 + nB; // colunas de total
    const L = X.colLetra;

    // Aba 1: quadro igual ao de 2026
    const a = X.novaAba(`Plantão ${k.ano}`);
    a.largura(1, 1, 2); a.largura(2, 2, 5); a.largura(3, 3, 24); a.largura(4, 4, 15); a.largura(C0, CT - 1, 4.3); a.largura(CT, CT + 2, 9);
    a.set(2, 2, `LISTA DE PLANTÃO PC&S - ${k.ano}`, S.titulo); for (let cc = 3; cc <= CT + 2; cc++) a.set(2, cc, '', S.titulo); a.mesclar(2, 2, 2, CT + 2); a.alturas[2] = 26;
    ['Seq', 'Nomes', 'Função'].forEach((t, i) => { a.set(3, 2 + i, t, S.cab); a.set(4, 2 + i, '', S.cab); a.mesclar(3, 2 + i, 4, 2 + i); });
    const MES = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'];
    let ini = 0;
    for (let i = 0; i <= nB; i++) {
      const m = i < nB ? M.iso(B[i].ini).slice(0, 7) : null;
      if (i === nB || (i > 0 && m !== M.iso(B[ini].ini).slice(0, 7))) {
        const mm = +M.iso(B[ini].ini).slice(5, 7) - 1;
        a.set(3, C0 + ini, MES[mm], S.mes); for (let j = ini + 1; j < i; j++) a.set(3, C0 + j, '', S.mes);
        if (i - 1 > ini) a.mesclar(3, C0 + ini, 3, C0 + i - 1);
        ini = i;
      }
    }
    B.forEach((b, i) => {
      a.set(4, C0 + i, b.rotulo, b.prolongado ? S.rotProl : b.temFeriado ? S.rotFer : S.rot);
      a.set(5, C0 + i, b.dias, S.rotDias);
      a.set(6, C0 + i, b.diasFeriado, S.codigo);
      a.set(7, C0 + i, b.id, S.codigo);
    });
    a.alturas[4] = 62;
    a.set(5, 3, 'dias do plantão', S.codigo); a.set(6, 3, '#diasferiado', S.codigo); a.set(7, 3, '#códigos', S.codigo);
    a.ocultas.add(6); a.ocultas.add(7);
    ['Plantões', 'Dias', 'Dias feriado'].forEach((t, i) => { a.set(3, CT + i, t, S.cab); a.set(4, CT + i, '', S.cab); a.mesclar(3, CT + i, 4, CT + i); });
    const R0 = 8; let r = R0;
    const cIni = L(C0), cFim = L(CT - 1);
    equipe.forEach(p => {
      const pc = c.pmap.get(p.id);
      a.set(r, 2, p.seq ?? '', S.x); a.set(r, 3, p.nome + (p.ativo ? '' : ' (fora do plantão)'), S.nome);
      a.set(r, 4, (p.funcao || '') + (pc && pc.fator < 0.99 ? ` · a partir de ${M.br(pc.desdeN)}` : ''), S.nome);
      B.forEach((b, i) => {
        const agora = (esc[b.id] || []).includes(p.id);
        const antes = E.original && (E.original[b.id] || []).includes(p.id);
        a.set(r, C0 + i, agora ? 'x' : '', agora ? (E.original && !antes ? S.xTroca : S.x) : (antes ? S.saiu : S.vazio));
      });
      const s = st.get(p.id) || { qt: 0, dias: 0, diasFer: 0 };
      a.set(r, CT, s.qt, S.total, `COUNTA(${cIni}${r}:${cFim}${r})`);
      a.set(r, CT + 1, s.dias, S.total, `SUMPRODUCT(--(${cIni}${r}:${cFim}${r}<>""),${cIni}$5:${cFim}$5)`);
      a.set(r, CT + 2, s.diasFer, S.total, `SUMPRODUCT(--(${cIni}${r}:${cFim}${r}<>""),${cIni}$6:${cFim}$6)`);
      r++;
    });
    const rF = r - 1;
    a.set(r, 3, 'Pessoas no plantão', S.cab); a.set(r, 4, '', S.cab);
    B.forEach((b, i) => a.set(r, C0 + i, (esc[b.id] || []).filter(Boolean).length, S.total, `COUNTA(${L(C0 + i)}${R0}:${L(C0 + i)}${rF})`));
    r++;
    a.set(r, 3, 'Vagas', S.cab); a.set(r, 4, '', S.cab); B.forEach((b, i) => a.set(r, C0 + i, b.vagas, S.rotDias));
    r += 2;
    [['Legenda: x = plantonista · x em verde = entrou por troca · célula vermelha = saiu por troca · rótulo vermelho = feriado prolongado · rótulo bege = feriado.'],
    [`Sorteio nº ${E.semente ?? '—'} · gerado em ${new Date().toLocaleString('pt-BR')} pelo Sorteador de Plantão PC&S. Para trocar: apague o x de quem sai (pinte a célula de vermelho), escreva x em quem entra (pinte de verde) e importe no sorteador para conferir as regras.`],
    ['REGRAS:'], ['1. Plantão de dois e/ou três dias: direito a um dia de folga.'], ['2. Plantão a partir de quatro dias: dois dias de folga.'],
    ['3. A folga obrigatoriamente deve ser compensada na semana subsequente ao plantão. Caso o plantonista OPTE por não tirar, a folga será perdida.'],
    ['4. Caso a folga não puder ser compensada na semana (o folguista quis tirar a folga, mas foi recusada pela liderança imediata), o mesmo terá direito a escolher uma data dentro do mês do plantão (acordando com sua liderança imediata).'],
    ['5. Fica vetada a folga em dias anteriores ou posteriores aos dias de feriado prolongado.']].forEach(([t]) => { a.set(r, 2, t, t === 'REGRAS:' ? S.cab : S.nota); r++; });
    a.congelar = [R0, C0];

    // Aba 2: escala por data
    const b2 = X.novaAba('Escala por data');
    const cab2 = ['Início', 'Fim', 'Dias', 'Tipo', 'Feriado / compensação', 'Plantonista 1', 'Plantonista 2', 'Próximos sugeridos', 'Alertas'];
    [12, 12, 6, 18, 34, 22, 22, 40, 60].forEach((w, i) => b2.largura(i + 1, i + 1, w));
    cab2.forEach((t, i) => b2.set(1, i + 1, t, S.cab)); b2.congelar = [2, 1];
    B.forEach((b, i) => {
      const rr = i + 2, ps = (esc[b.id] || []);
      const al = val[b.id].flat().map(v => v.txt).join(' | ');
      b2.set(rr, 1, `${M.SEMANA[M.dow(b.ini)]} ${M.brAno(b.ini)}`, S.texto); b2.set(rr, 2, `${M.SEMANA[M.dow(b.fim)]} ${M.brAno(b.fim)}`, S.texto);
      b2.set(rr, 3, b.dias, S.texto); b2.set(rr, 4, b.tipo, b.prolongado ? S.alerta : S.texto); b2.set(rr, 5, b.nomeFeriado || '', S.texto);
      b2.set(rr, 6, ps[0] ? nomeDe(ps[0]) : '', S.textoNeg); b2.set(rr, 7, b.vagas > 1 ? (ps[1] ? nomeDe(ps[1]) : '') : '—', S.textoNeg);
      b2.set(rr, 8, M.suplentes(c, esc, b, 3).map(p => p.nome).join(', '), S.texto);
      b2.set(rr, 9, al || 'OK', al ? S.alerta : S.ok);
    });

    // Aba 3: resumo por pessoa
    const b3 = X.novaAba('Resumo por pessoa');
    const cab3 = ['Nome', 'Função', 'Disponível', 'Plantões', 'Dias', 'Dias de feriado', 'Prolongados', 'Datas', 'Férias consideradas'];
    [24, 16, 16, 10, 8, 12, 12, 60, 30].forEach((w, i) => b3.largura(i + 1, i + 1, w));
    cab3.forEach((t, i) => b3.set(1, i + 1, t, S.cab)); b3.congelar = [2, 2];
    M.resumo(c, esc).sort((x, y) => (x.p.seq || 99) - (y.p.seq || 99)).forEach((rs, i) => {
      const rr = i + 2;
      b3.set(rr, 1, rs.p.nome, S.textoNeg); b3.set(rr, 2, rs.p.funcao || '', S.texto);
      b3.set(rr, 3, rs.p.fator < 0.99 ? 'a partir de ' + M.brAno(rs.p.desdeN) : 'ano todo', S.texto);
      b3.set(rr, 4, rs.qt, S.total); b3.set(rr, 5, rs.dias, S.total); b3.set(rr, 6, rs.diasFer, S.total); b3.set(rr, 7, rs.prol, S.total);
      b3.set(rr, 8, rs.blocos.map(b => M.br(b.ini) + (b.dias > 1 ? '–' + M.br(b.fim) : '') + (b.temFeriado ? ' (' + (b.nomeFeriado || 'feriado') + ')' : '')).join('; '), S.texto);
      b3.set(rr, 9, rs.p.fer.map(([x, z]) => `${M.br(x)} a ${M.br(z)}`).join('; ') || 'nenhuma', S.texto);
    });

    // Aba 4: regras e sorteio
    const b4 = X.novaAba('Regras e sorteio'); b4.largura(1, 1, 110);
    const H = c.hist; const nm = s => [...s].map(nomeDe).sort().join(', ');
    [[`Sorteio nº ${E.semente ?? '—'}`, S.cab], [`Período: ${M.brAno(B[0].ini)} a ${M.brAno(B[nB - 1].fim)} · ${nB} plantões · ${B.reduce((s, b) => s + b.vagas, 0)} vagas`, S.texto],
    ['1. Todos os fins de semana e feriados (feriados e compensações emendados ao fim de semana formam um plantão só).', S.texto],
    [`2. Carnaval 2026 não repete no Carnaval ${k.ano}: ${nm(H.carnaval)}`, S.texto], [`3. Natal 2026 não repete no Natal ${k.ano}: ${nm(H.natal)}`, S.texto],
    [`4. Datas vermelhas de 2026 (${k.modoRegra3 === 'qualquer' ? 'não pegam feriado prolongado em ' + k.ano : 'não repetem o mesmo feriado'}): ${[...H.vermelho.keys()].map(nomeDe).sort().join(', ')}`, S.texto],
    [`5. Até ${k.diasParaDois - 1} dias: 1 pessoa; a partir de ${k.diasParaDois} dias: 2 pessoas.`, S.texto],
    ['6. Helena e Otávio só a partir do 2º semestre.', S.texto], ['7. "Próximos sugeridos" = quem melhor assume em caso de troca.', S.texto],
    ['8. Ninguém em plantão durante as férias.', S.texto],
    [`9. Equilíbrio de plantões, dias e dias de feriado (proporcional ao tempo na escala); intervalo mínimo de ${k.intervaloMin} dias entre plantões da mesma pessoa.`, S.texto]
    ].forEach(([t, s], i) => b4.set(i + 1, 1, t, s));

    const blob = X.gerar([a, b2, b3, b4]);
    if (soBlob === true) return blob;
    const url = URL.createObjectURL(blob); const ln = document.createElement('a');
    ln.href = url; ln.download = `Equipe plantão PC&S ${k.ano}.xlsx`; document.body.appendChild(ln); ln.click(); ln.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
    toast('Excel baixado.');
  }

  /* ---------- Importar Excel editado ---------- */
  async function importarPlano(arq) {
    try {
      const abas = await X.ler(arq), c = ctx();
      let folha = null, rc = 0;
      for (const s of abas) { for (let r = 1; r <= Math.min(s.maxR, 30); r++) if (String(s.get(r, 3).v || '').trim() === '#códigos') { folha = s; rc = r; break; } if (folha) break; }
      if (!folha) { toast('Não achei a escala nesta planilha. Use um Excel baixado por este sorteador.', 6000); return; }
      const colB = {}; for (let cc = 4; cc <= folha.maxC; cc++) { const v = folha.get(rc, cc).v; if (v && /^\d{4}-\d{2}-\d{2}$/.test(String(v))) colB[cc] = String(v); }
      const esc = {}, orig = {}; let desconhecidos = [], foraCal = 0;
      Object.values(colB).forEach(id => { if (!c.bmap.has(id)) foraCal++; esc[id] = []; orig[id] = []; });
      for (let r = rc + 1; r <= folha.maxR; r++) {
        const nome = folha.get(r, 3).v; if (!nome || /^(pessoas no|vagas|legenda|regras)/i.test(String(nome))) continue;
        const m = M.casarNome(String(nome).replace(/\s*\(fora do plantão\)$/, ''), E.dados.equipe, E.dados.apelidos);
        let algum = false;
        for (const [cc, id] of Object.entries(colB)) {
          const cel = folha.get(r, +cc); const marcado = cel.v !== null && String(cel.v).trim() !== '';
          const verm = /FF0000$/.test(cel.fill), verde = /00B050$/.test(cel.fill);
          if (!marcado && !verm) continue;
          algum = true; if (!m) continue;
          if (marcado) esc[id].push(m.id);
          if ((marcado && !verde) || (!marcado && verm)) orig[id].push(m.id);
        }
        if (algum && !m) desconhecidos.push(nome);
      }
      E.escala = esc; E.original = orig; E.semente = E.semente ?? null; E.geradoEm = new Date().toISOString();
      salvar(); aba = 'escala'; render();
      const v = M.validar(ctx(), escalaAjustada()); const n = Object.values(v).flat().filter(x => x.length).length;
      toast(`Escala importada. ${n ? n + ' vaga(s) com alerta — veja a coluna Alertas.' : 'Todas as regras atendidas.'}${desconhecidos.length ? ' Nomes não reconhecidos: ' + desconhecidos.join(', ') : ''}${foraCal ? ' ' + foraCal + ' coluna(s) fora do calendário atual.' : ''}`, 8000);
    } catch (e) { console.error(e); toast('Não consegui ler o arquivo: ' + e.message, 6000); }
  }
  async function importarFerias(arq) {
    try {
      const abas = await X.ler(arq); const s = abas[0];
      let hr = 0, cn = 0, cs = 0, cd = 0, cc = 0;
      for (let r = 1; r <= Math.min(15, s.maxR) && !hr; r++) for (let c = 1; c <= Math.min(20, s.maxC); c++) {
        const v = M.norm(s.get(r, c).v); if (v === 'nome') { hr = r; cn = c; }
      }
      if (!hr) throw new Error('não achei a coluna "Nome"');
      for (let c = 1; c <= Math.min(30, s.maxC); c++) { const v = M.norm(s.get(hr, c).v); if (v.startsWith('saida')) cs = c; if (v === 'dias') cd = c; if (v === 'cargo') cc = c; }
      if (!cs || !cd) throw new Error('não achei as colunas "Saída" e "Dias"');
      const out = [], vistos = new Set(); let nome = null, cargo = null;
      for (let r = hr + 1; r <= s.maxR; r++) {
        const n = s.get(r, cn).v; if (n && String(n).trim()) { nome = String(n).trim(); cargo = cc ? s.get(r, cc).v : null; }
        if (!nome) continue;
        const ini = X.paraData(s.get(r, cs).v), dias = Number(s.get(r, cd).v);
        if (ini && dias > 0) { const k = nome + ini + dias; if (vistos.has(k)) continue; vistos.add(k); out.push({ nome, cargo, ini, dias }); }
        else if (n) out.push({ nome, cargo, ini: null, dias: 0 });
      }
      E.dados.ferias = out; salvar(); render();
      toast(`${out.filter(f => f.ini).length} períodos de férias carregados. Confira os nomes e sorteie de novo.`, 6000);
    } catch (e) { console.error(e); toast('Não consegui ler as férias: ' + e.message, 6000); }
  }

  /* ---------- Eventos ---------- */
  document.addEventListener('click', ev => {
    const t = ev.target.closest('[data-acao],[data-aba],[data-filtro],[data-destaque]'); if (!t) return;
    if (t.dataset.aba) { aba = t.dataset.aba; render(); window.scrollTo(0, 0); return; }
    if (t.dataset.filtro) { filtro = t.dataset.filtro; render(); return; }
    if (t.dataset.destaque !== undefined) { destaque = destaque === t.dataset.destaque ? '' : t.dataset.destaque; render(); return; }
    const d = E.dados;
    switch (t.dataset.acao) {
      case 'sortear': sortear(); break;
      case 'repetir': { const v = parseInt($('#inSemente').value, 10); if (v > 0) sortear(v); else toast('Digite o número do sorteio.'); break; }
      case 'desfazer': if (confirm('Desfazer todas as trocas manuais e voltar ao resultado do sorteio?')) { E.escala = clone(E.original); salvar(); render(); } break;
      case 'addPessoa': d.equipe.push({ id: 'p' + Date.now(), seq: (Math.max(0, ...d.equipe.map(p => p.seq || 0)) + 1), nome: 'Novo nome', funcao: '', ativo: true, desde: null, ate: null }); salvar(); render(); break;
      case 'delPessoa': if (confirm('Remover ' + d.equipe[+t.dataset.i].nome + ' da equipe?')) { d.equipe.splice(+t.dataset.i, 1); salvar(); render(); } break;
      case 'addFeriado': d.feriados.push({ data: '', tipo: 'Feriado', nome: '', chave: '' }); salvar(); render(); break;
      case 'delFeriado': d.feriados.splice(+t.dataset.i, 1); salvar(); render(); break;
      case 'carregarFerias': $('#arqFerias').click(); break;
      case 'restaurar': if (confirm('Voltar equipe, férias, calendário e regras aos dados originais? A escala sorteada é mantida.')) { const esc = E.escala, o = E.original, s = E.semente, g = E.geradoEm; E = { dados: clone(DADOS_PADRAO), escala: esc, original: o, semente: s, geradoEm: g }; salvar(); render(); } break;
    }
  });
  document.addEventListener('change', ev => {
    const t = ev.target, d = E.dados;
    if (t.matches('select.vaga')) {
      const b = t.dataset.bloco, i = +t.dataset.i; const esc = escalaAjustada();
      esc[b][i] = t.value || null; E.escala = esc; salvar(); render(); return;
    }
    if (t.dataset.eq !== undefined) {
      const p = d.equipe[+t.dataset.eq], k = t.dataset.campo;
      p[k] = t.type === 'checkbox' ? t.checked : t.type === 'number' ? (t.value === '' ? null : +t.value) : (t.value || null);
      if (k === 'nome' && !p.nome) p.nome = 'Sem nome';
      salvar(); render(); return;
    }
    if (t.dataset.fer !== undefined) { d.feriados[+t.dataset.fer][t.dataset.campo] = t.value; d.feriados.sort((a, b) => String(a.data).localeCompare(String(b.data))); salvar(); render(); return; }
    if (t.dataset.apelido !== undefined) { d.apelidos = d.apelidos || {}; d.apelidos[t.dataset.apelido] = t.value || ''; salvar(); render(); return; }
    if (t.dataset.cfg) { const k = t.dataset.cfg; d.cfg[k] = t.type === 'number' ? +t.value : t.value; salvar(); render(); toast('Regra alterada. Sorteie de novo para aplicar no resultado.'); }
  });
  $('#btExportar').onclick = () => exportar();
  $('#btImprimir').onclick = () => { if (aba !== 'escala' && aba !== 'painel') { aba = 'escala'; render(); } setTimeout(() => window.print(), 50); };
  $('#btImportar').onclick = () => $('#arqPlano').click();
  $('#arqPlano').onchange = e => { if (e.target.files[0]) importarPlano(e.target.files[0]); e.target.value = ''; };
  $('#arqFerias').onchange = e => { if (e.target.files[0]) importarFerias(e.target.files[0]); e.target.value = ''; };

  window.__teste = { E: () => E, sortear, exportar, importarPlano, ctx, M, render: a => { aba = a; render(); } };
  render();
})();
