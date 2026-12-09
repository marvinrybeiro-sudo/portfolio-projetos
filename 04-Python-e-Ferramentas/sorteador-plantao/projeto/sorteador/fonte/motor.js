/* Motor do sorteio de plantão: blocos, regras, sorteio balanceado, validação e sugestões.
   Não depende da tela: recebe dados e devolve resultados. */
const Motor = (() => {
  const DIA = 864e5;
  const dn = s => { const [y, m, d] = String(s).slice(0, 10).split('-').map(Number); return Math.round(Date.UTC(y, m - 1, d) / DIA); };
  const iso = n => new Date(n * DIA).toISOString().slice(0, 10);
  const dow = n => new Date(n * DIA).getUTCDay();
  const br = n => { const s = iso(n); return s.slice(8, 10) + '/' + s.slice(5, 7); };
  const brAno = n => { const s = iso(n); return s.slice(8, 10) + '/' + s.slice(5, 7) + '/' + s.slice(0, 4); };
  const SEMANA = ['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb'];

  /* Gerador aleatório com semente (mesma semente = mesmo sorteio) */
  function rng(seed) {
    let a = seed >>> 0;
    return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }

  /* ---------- Nomes ---------- */
  const norm = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/\s+/g, ' ').trim();
  function lev(a, b) {
    const m = a.length, n = b.length; const d = Array.from({ length: m + 1 }, (_, i) => [i]);
    for (let j = 1; j <= n; j++) d[0][j] = j;
    for (let i = 1; i <= m; i++) for (let j = 1; j <= n; j++)
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    return d[m][n];
  }
  /* Liga um nome de planilha a alguém da equipe: exato, apelido cadastrado ou erro de digitação (até 2 letras). */
  function casarNome(nome, equipe, apelidos) {
    const n = norm(nome); if (!n) return null;
    let p = equipe.find(e => norm(e.nome) === n); if (p) return { id: p.id, como: 'exato' };
    const ap = (apelidos || {})[n];
    if (ap !== undefined) return ap ? { id: ap, como: 'confirmado' } : null;
    const c = equipe.filter(e => { const x = norm(e.nome); return x[0] === n[0] && lev(x, n) <= 2; });
    if (c.length === 1) return { id: c[0].id, como: 'nome parecido' };
    return null;
  }

  /* ---------- Blocos (fins de semana + feriados + compensações emendados) ---------- */
  function montarBlocos(cfg, feriados) {
    const fmap = new Map();
    feriados.forEach(f => { if (!f.data) return; const k = dn(f.data); if (!fmap.has(k)) fmap.set(k, []); fmap.get(k).push(f); });
    const ini = dn(cfg.inicio), fim = dn(cfg.fim);
    const folga = n => dow(n) === 0 || dow(n) === 6 || fmap.has(n);
    const blocos = []; let n = ini;
    while (n <= fim) {
      if (!folga(n)) { n++; continue; }
      const a = n; while (folga(n + 1)) n++;
      const b = n; n++;
      const fers = []; for (let k = a; k <= b; k++) if (fmap.has(k)) fers.push(...fmap.get(k).map(f => ({ ...f, dn: k })));
      const dias = b - a + 1;
      const chaves = [...new Set(fers.map(f => f.chave).filter(Boolean))];
      const prolongado = fers.length > 0 && dias >= cfg.minDiasProlongado;
      blocos.push({
        id: iso(a), ini: a, fim: b, dias, feriados: fers, chaves, prolongado,
        temFeriado: fers.length > 0,
        diasFeriado: new Set(fers.map(f => f.dn)).size,
        vagas: dias >= cfg.diasParaDois ? 2 : 1,
        tipo: prolongado ? 'Feriado prolongado' : (fers.length ? 'Feriado' : 'Fim de semana'),
        rotulo: rotuloBloco(a, b),
        nomeFeriado: [...new Set(fers.filter(f => f.tipo !== 'Compensação').map(f => f.nome))].join(' + ') ||
          [...new Set(fers.map(f => f.nome))].join(' + ')
      });
    }
    return blocos;
  }
  function rotuloBloco(a, b) {
    const ds = []; for (let k = a; k <= b; k++) ds.push(iso(k).slice(8, 10));
    return ds.join('-');
  }

  /* ---------- Contexto: equipe ativa, férias, restrições de 2026 ---------- */
  function preparar(dados, cfg) {
    const blocos = montarBlocos(cfg, dados.feriados);
    const ini = dn(cfg.inicio);
    const fimPer = blocos.length ? blocos[blocos.length - 1].fim : dn(cfg.fim);
    const equipe = dados.equipe;
    const pessoas = equipe.filter(p => p.ativo).map(p => {
      const desde = p.desde ? Math.max(dn(p.desde), ini) : ini;
      const ate = p.ate ? Math.min(dn(p.ate), fimPer) : fimPer;
      return { ...p, desdeN: desde, ateN: ate, fer: [], fator: Math.max(0.05, (ate - desde + 1) / (fimPer - ini + 1)) };
    });
    const pmap = new Map(pessoas.map(p => [p.id, p]));
    // Férias: só os períodos que tocam o período da escala
    const feriasLig = ligarFerias(dados, equipe);
    feriasLig.forEach(f => {
      if (!f.pessoaId || !pmap.has(f.pessoaId) || !f.valido) return;
      const a = dn(f.ini), b = a + f.dias - 1;
      if (b < ini || a > fimPer) return;
      const lista = pmap.get(f.pessoaId).fer;
      if (!lista.some(x => x[0] === a && x[1] === b)) lista.push([a, b]);
    });
    // Histórico 2026
    const hist = { carnaval: new Set(), natal: new Set(), vermelho: new Map(), porChave: {}, previos: [], semId: [] };
    (dados.historico || []).forEach(h => {
      const ids = [];
      (h.trabalhou || []).forEach(t => {
        const m = casarNome(t.nome, equipe, dados.apelidos);
        const saiu = (dados.foraDoTime || []).some(n => norm(n) === norm(t.nome));
        if (m) ids.push(m.id); else if (!saiu && !hist.semId.includes(t.nome)) hist.semId.push(t.nome);
      });
      ids.forEach(id => {
        if (h.carnaval) hist.carnaval.add(id);
        if (h.natal) hist.natal.add(id);
        if (h.vermelho) {
          if (!hist.vermelho.has(id)) hist.vermelho.set(id, []);
          hist.vermelho.get(id).push(h.rotulo + (h.nome ? ' (' + h.nome + ')' : ''));
          if (h.chave) (hist.porChave[h.chave] = hist.porChave[h.chave] || new Set()).add(id);
        }
        const a = dn(h.ini), b = dn(h.fim);
        // plantões da escala anterior que tocam o período novo são refeitos pelo sorteio
        if (b >= ini - 70 && b < ini) hist.previos.push({ pessoaId: id, ini: a, fim: b, rotulo: h.rotulo });
      });
    });
    return { cfg, blocos, bmap: new Map(blocos.map(b => [b.id, b])), pessoas, pmap, hist, ini, fimPer, ferias: feriasLig };
  }

  function ligarFerias(dados, equipe) {
    return (dados.ferias || []).map(f => {
      const m = casarNome(f.nome, equipe, dados.apelidos);
      const ok = f.ini && /^\d{4}-\d{2}-\d{2}/.test(f.ini) && f.dias > 0;
      return { ...f, pessoaId: m ? m.id : null, como: m ? m.como : null, valido: !!ok };
    });
  }

  /* ---------- Regras ---------- */
  // nivel 9 = nunca pode; 2 = regra 3 (feriado prolongado em 2026); 1 = intervalo curto entre plantões
  function violacoesFixas(ctx, p, b) {
    const v = [];
    const { hist, cfg } = ctx;
    if (b.ini < p.desdeN) v.push({ cod: 'inicio', nivel: 9, txt: `${p.nome} só entra a partir de ${brAno(p.desdeN)}` });
    if (b.fim > p.ateN) v.push({ cod: 'fim', nivel: 9, txt: `${p.nome} só fica até ${brAno(p.ateN)}` });
    for (const [a, z] of p.fer) if (a <= b.fim && z >= b.ini) { v.push({ cod: 'ferias', nivel: 9, txt: `${p.nome} de férias de ${br(a)} a ${br(z)}` }); break; }
    if (b.chaves.includes('carnaval') && hist.carnaval.has(p.id)) v.push({ cod: 'carnaval', nivel: 9, txt: `${p.nome} ficou no Carnaval 2026` });
    if (b.chaves.includes('natal') && hist.natal.has(p.id)) v.push({ cod: 'natal', nivel: 9, txt: `${p.nome} ficou no Natal 2026` });
    if (cfg.modoRegra3 === 'qualquer') {
      if (b.prolongado && hist.vermelho.has(p.id)) v.push({ cod: 'regra3', nivel: 2, txt: `${p.nome} pegou feriado prolongado em 2026 (${hist.vermelho.get(p.id).join(', ')})` });
    } else {
      const k = b.chaves.find(k => hist.porChave[k] && hist.porChave[k].has(p.id));
      if (k) v.push({ cod: 'regra3', nivel: 2, txt: `${p.nome} pegou esse feriado em 2026` });
    }
    return v;
  }
  // distância em dias entre dois intervalos (0 = encostados/sobrepostos)
  const dist = (a1, b1, a2, b2) => (a2 > b1 ? a2 - b1 : (a1 > b2 ? a1 - b2 : 0));

  function violacoes(ctx, p, b, porPessoa, ignorarBloco) {
    const v = violacoesFixas(ctx, p, b);
    const lista = porPessoa.get(p.id) || [];
    for (const o of lista) {
      if (o.id === b.id) { if (o.id !== ignorarBloco) v.push({ cod: 'duplicado', nivel: 9, txt: `${p.nome} já está neste plantão` }); continue; }
      const d = dist(b.ini, b.fim, o.ini, o.fim);
      if (d < ctx.cfg.intervaloMin) v.push({ cod: 'intervalo', nivel: 1, txt: `${p.nome} tem outro plantão ${o.rotulo || br(o.ini)} (${d} dias de distância)` });
    }
    for (const o of ctx.hist.previos) {
      if (o.pessoaId !== p.id) continue;
      const d = dist(b.ini, b.fim, o.ini, o.fim);
      if (d < ctx.cfg.intervaloMin) v.push({ cod: 'intervalo', nivel: 1, txt: `${p.nome} fez plantão em ${brAno(o.ini)} na escala anterior (${d} dias)` });
    }
    return v;
  }

  function indexar(ctx, esc) {
    const por = new Map(ctx.pessoas.map(p => [p.id, []]));
    for (const b of ctx.blocos) (esc[b.id] || []).forEach(id => { if (id && por.has(id)) por.get(id).push(b); });
    return por;
  }

  /* ---------- Avaliação (quanto menor, melhor) ---------- */
  function estatisticas(ctx, esc) {
    const st = new Map(ctx.pessoas.map(p => [p.id, { qt: 0, dias: 0, prol: 0, fer: 0, diasFer: 0 }]));
    for (const b of ctx.blocos) (esc[b.id] || []).forEach(id => {
      const s = st.get(id); if (!s) return;
      s.qt++; s.dias += b.dias; s.diasFer += b.diasFeriado; if (b.prolongado) s.prol++; if (b.temFeriado) s.fer++;
    });
    return st;
  }
  function spread(vals) {
    if (!vals.length) return { var: 0, amp: 0 };
    const m = vals.reduce((a, b) => a + b, 0) / vals.length;
    return { var: vals.reduce((a, b) => a + (b - m) ** 2, 0) / vals.length, amp: Math.max(...vals) - Math.min(...vals) };
  }
  function avaliar(ctx, esc) {
    const por = indexar(ctx, esc);
    let pen = 0, vazias = 0, nv = { 9: 0, 2: 0, 1: 0 };
    for (const b of ctx.blocos) {
      (esc[b.id] || []).forEach(id => {
        if (!id) { vazias++; return; }
        const p = ctx.pmap.get(id); if (!p) { nv[9]++; return; }
        violacoes(ctx, p, b, por, b.id).forEach(x => nv[x.nivel]++);
      });
    }
    pen += vazias * 5000 + nv[9] * 5000 + nv[2] * 200 + nv[1] * 30;
    const st = estatisticas(ctx, esc);
    const P = ctx.pessoas;
    const dN = spread(P.map(p => st.get(p.id).dias / p.fator));
    const qN = spread(P.map(p => st.get(p.id).qt / p.fator));
    const fN = spread(P.map(p => st.get(p.id).diasFer / p.fator));
    pen += dN.var * 1.5 + dN.amp * 3 + qN.var * 8 + qN.amp * 6 + fN.var * 4 + fN.amp * 4;
    // espaçar bem os plantões de cada pessoa (ideal: >= 6 semanas)
    for (const [, lista] of por) {
      const s = lista.slice().sort((a, b) => a.ini - b.ini);
      for (let i = 1; i < s.length; i++) { const d = s[i].ini - s[i - 1].fim; if (d < 42) pen += (42 - d) / 42 * 2; }
    }
    return { total: pen, vazias, nv, dias: dN, qt: qN, diasFer: fN };
  }

  /* ---------- Sorteio ---------- */
  function rodadaGulosa(ctx, R) {
    const esc = {}; ctx.blocos.forEach(b => esc[b.id] = Array(b.vagas).fill(null));
    const por = new Map(ctx.pessoas.map(p => [p.id, []]));
    const st = new Map(ctx.pessoas.map(p => [p.id, { qt: 0, dias: 0, prol: 0, fer: 0, diasFer: 0 }]));
    // primeiro os blocos mais difíceis (feriados com menos gente apta), depois os fins de semana em ordem
    const aptos = b => ctx.pessoas.filter(p => !violacoesFixas(ctx, p, b).length).length / b.vagas;
    const esp = ctx.blocos.filter(b => b.temFeriado).map(b => ({ b, n: aptos(b) + R() * 0.5 })).sort((x, y) => x.n - y.n).map(x => x.b);
    const comuns = ctx.blocos.filter(b => !b.temFeriado);
    const ordem = [...esp, ...comuns];
    for (const b of ordem) {
      for (let i = 0; i < b.vagas; i++) {
        let melhor = null;
        for (const nivel of [0, 1, 2]) {
          for (const p of ctx.pessoas) {
            const v = violacoes(ctx, p, b, por);
            if (v.some(x => x.nivel === 9 || x.nivel > nivel)) continue;
            const s = st.get(p.id);
            let sc = ((s.dias + b.dias) / p.fator) * 1.0 + ((s.qt + 1) / p.fator) * 2.5;
            if (b.temFeriado) sc += ((s.diasFer + b.diasFeriado) / p.fator) * 2.5;
            let dmin = 999;
            for (const o of por.get(p.id)) dmin = Math.min(dmin, dist(b.ini, b.fim, o.ini, o.fim));
            for (const o of ctx.hist.previos) if (o.pessoaId === p.id) dmin = Math.min(dmin, dist(b.ini, b.fim, o.ini, o.fim));
            if (dmin < 70) sc += (70 - dmin) / 70 * 4;
            sc += R() * 2.5;
            if (!melhor || sc < melhor.sc) melhor = { p, sc };
          }
          if (melhor) break;
        }
        if (melhor) {
          esc[b.id][i] = melhor.p.id; por.get(melhor.p.id).push(b);
          const s = st.get(melhor.p.id); s.qt++; s.dias += b.dias; s.diasFer += b.diasFeriado; if (b.prolongado) s.prol++; if (b.temFeriado) s.fer++;
        }
      }
    }
    return esc;
  }

  // Melhoria local: move ou troca pessoas entre vagas enquanto o resultado fica melhor
  function melhorar(ctx, esc, R, passos) {
    let atual = avaliar(ctx, esc).total;
    const vagas = []; ctx.blocos.forEach(b => { for (let i = 0; i < b.vagas; i++) vagas.push([b.id, i]); });
    const P = ctx.pessoas;
    for (let k = 0; k < passos; k++) {
      const [b1, i1] = vagas[Math.floor(R() * vagas.length)];
      const antes1 = esc[b1][i1];
      if (R() < 0.5) {
        const q = P[Math.floor(R() * P.length)].id;
        if (q === antes1 || esc[b1].includes(q)) continue;
        esc[b1][i1] = q;
        const t = avaliar(ctx, esc).total;
        if (t <= atual) atual = t; else esc[b1][i1] = antes1;
      } else {
        const [b2, i2] = vagas[Math.floor(R() * vagas.length)];
        const antes2 = esc[b2][i2];
        if (b1 === b2 || antes1 === antes2) continue;
        if (esc[b2].includes(antes1) || esc[b1].includes(antes2)) continue;
        esc[b1][i1] = antes2; esc[b2][i2] = antes1;
        const t = avaliar(ctx, esc).total;
        if (t <= atual) atual = t; else { esc[b1][i1] = antes1; esc[b2][i2] = antes2; }
      }
    }
    return esc;
  }

  function sortear(dados, cfg, semente, aoProgresso) {
    const ctx = preparar(dados, cfg);
    const R = rng(semente);
    const rodadas = cfg.rodadas || 40;
    let cands = [];
    for (let r = 0; r < rodadas; r++) {
      const esc = rodadaGulosa(ctx, rng(Math.floor(R() * 2 ** 32)));
      cands.push({ esc, nota: avaliar(ctx, esc).total });
    }
    cands.sort((a, b) => a.nota - b.nota);
    cands = cands.slice(0, cfg.finalistas || 4);
    let melhor = null;
    cands.forEach((c, i) => {
      const esc = melhorar(ctx, c.esc, rng(Math.floor(R() * 2 ** 32)), cfg.passosMelhoria || 4000);
      const nota = avaliar(ctx, esc).total;
      if (!melhor || nota < melhor.nota) melhor = { esc, nota };
      if (aoProgresso) aoProgresso((i + 1) / cands.length);
    });
    return { ctx, escala: melhor.esc, avaliacao: avaliar(ctx, melhor.esc) };
  }

  /* ---------- Suplentes, validação e resumo ---------- */
  function suplentes(ctx, esc, b, n = 3) {
    const por = indexar(ctx, esc);
    const st = estatisticas(ctx, esc);
    const ja = new Set(esc[b.id] || []);
    return ctx.pessoas.filter(p => !ja.has(p.id))
      .map(p => ({ p, v: violacoes(ctx, p, b, por) }))
      .filter(x => !x.v.length)
      .sort((x, y) => (st.get(x.p.id).qt / x.p.fator - st.get(y.p.id).qt / y.p.fator) ||
        (st.get(x.p.id).dias / x.p.fator - st.get(y.p.id).dias / y.p.fator) || x.p.nome.localeCompare(y.p.nome))
      .slice(0, n).map(x => x.p);
  }
  function validar(ctx, esc) {
    const por = indexar(ctx, esc);
    const out = {};
    for (const b of ctx.blocos) {
      out[b.id] = (esc[b.id] || []).map(id => {
        if (!id) return [{ cod: 'vazio', nivel: 9, txt: 'Vaga sem plantonista' }];
        const p = ctx.pmap.get(id);
        if (!p) return [{ cod: 'fora', nivel: 9, txt: 'Pessoa fora da equipe ativa' }];
        return violacoes(ctx, p, b, por, b.id);
      });
    }
    return out;
  }
  function resumo(ctx, esc) {
    const st = estatisticas(ctx, esc), por = indexar(ctx, esc);
    return ctx.pessoas.map(p => ({
      p, ...st.get(p.id),
      blocos: (por.get(p.id) || []).slice().sort((a, b) => a.ini - b.ini),
      esperadoQt: null
    }));
  }

  return { dn, iso, br, brAno, dow, SEMANA, norm, casarNome, ligarFerias, montarBlocos, preparar, violacoes, violacoesFixas, indexar, avaliar, sortear, suplentes, validar, resumo, estatisticas, rng };
})();
if (typeof module !== 'undefined') module.exports = Motor;
