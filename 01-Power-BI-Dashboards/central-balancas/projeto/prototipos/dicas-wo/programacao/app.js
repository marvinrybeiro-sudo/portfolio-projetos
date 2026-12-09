/* Protótipo da página Programação semanal (Central de Balanças), 25/11/2026.
   Dados: os mesmos do Horizonte (prototipos/simulacao-dual/dados.js: Quasar CS-CALIB + WOs do Orbit, extração 23/11/2026).
   As ocorrências por visão (Ideal / Planejado) e as atrasadas seguem exatamente a função monta() do Horizonte. */
(function () {
  'use strict';
  const D = window.DADOS;
  const Q = new URLSearchParams(location.search);
  // protótipo dicas-wo (02/12/2026): ?modo=atual = grade e dica como estão no PBIP (programacao-semanal.json de hoje);
  // padrão = proposta (decisão do usuário de 02/12): departamento dono da WO em cinza numa 2ª linha da célula da WO (coluna WO 96 → 110 px,
  // Área 114 → 108, Recurso 92 → 84; número do ativo, descrição e dias iguais) e dica rica por linha (window.DicaWO.proposta, ../dica.js)
  const PROPOSTA = Q.get('modo') !== 'atual';

  const C = {
    azul: '#0057A5', titulo: '#123E60', texto: '#163247', sec: '#566978', borda: '#E3EBF0', bordaAzul: '#C5D8EA',
    bloco: '#E6EFF8', pagina: '#F3F7F9', grade: '#EEF2F5', atrasada: '#B83740', atencaoTexto: '#8A5A00',
  };
  const OPAC_SIM = 0.42;
  const RECURSO = 'CS-CALIB';          // Recurso do eAM: sempre CS-CALIB nesta base (coluna entra por decisão de 25/11)

  // ---------- utilidades ----------
  const fmt = (v) => new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 }).format(v);
  const f2 = (n) => String(n).padStart(2, '0');
  const DIA = 86400000;
  const dn = (s) => { const [a, m, d] = s.split('-').map(Number); return Math.round(Date.UTC(a, m - 1, d) / DIA); };
  const dt = (n) => new Date(n * DIA);
  const dCurta = (n) => `${f2(dt(n).getUTCDate())}/${f2(dt(n).getUTCMonth() + 1)}`;
  const dLonga = (n) => `${dCurta(n)}/${dt(n).getUTCFullYear()}`;
  const NOME_DIA = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'];
  const wd = (n) => dt(n).getUTCDay();
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  function isoSemana(n) {
    const dow = (wd(n) + 6) % 7, quinta = n - dow + 3, ano = dt(quinta).getUTCFullYear();
    const jan4 = dn(`${ano}-01-04`), seg4 = jan4 - ((wd(jan4) + 6) % 7);
    const sem = Math.round((n - dow - seg4) / 7) + 1;
    return { ano, sem, rotulo: `${ano}-S${f2(sem)}` };
  }
  const regua = document.createElement('canvas').getContext('2d');
  const largura = (t, tam, neg) => { regua.font = `${neg ? 'bold ' : ''}${tam}px Arial`; return regua.measureText(t).width; };
  function corta(t, lim, tam, neg) {
    if (largura(t, tam, neg) <= lim) return t;
    let s = t; while (s.length && largura(s + '…', tam, neg) > lim) s = s.slice(0, -1);
    return s + '…';
  }
  function txt(x, y, t, tam, cor, o = {}) {
    const s = o.limite ? corta(t, o.limite, tam, o.negrito) : t;
    return `<text x="${x}" y="${y}" font-size="${tam}" fill="${cor}"${o.negrito ? ' font-weight="bold"' : ''}${o.alinha ? ` text-anchor="${o.alinha}"` : ''} dominant-baseline="central">${esc(s)}</text>`;
  }

  // ---------- dados e ocorrências (igual ao Horizonte) ----------
  const R0 = dn(D.referencia), NMAX = D.semanasMax, FIM = R0 + 7 * NMAX;
  const ATIV = D.atividades;
  const GRADE = ATIV.map((a) => D.grade[a.id].map(dn));
  ATIV.forEach((a) => { a.proxDn = dn(a.prox); });
  const WOS_BASE = D.wos.map((w) => ({ no: w.no, a: w.a, dn: dn(w.data), hh: w.hh, status: w.status, ciclo: w.ciclo, dep: w.dep || '', ini: w.ini, fim: w.fim, fimData: w.fimData }));
  const esperada = (w) => ATIV[w.a].proxDn + (w.ciclo - 1) * ATIV[w.a].per;
  const wk = (n) => Math.floor((n - R0) / 7);
  const CAP = { tecnicos: 1, horasUteis: 7, horasSabado: 0 };
  const capDia = (n) => CAP.tecnicos * (wd(n) === 6 ? CAP.horasSabado : wd(n) === 0 ? 0 : CAP.horasUteis);
  const capSemana = CAP.tecnicos * (5 * CAP.horasUteis + CAP.horasSabado);

  function monta(wos) {
    const porA = ATIV.map(() => []);
    wos.forEach((w) => porA[w.a].push(w));
    porA.forEach((l) => l.sort((x, y) => x.dn - y.dn));
    const ideal = [], plan = [], atrasP = [], atrasI = [], cobreA = {};
    ATIV.forEach((a) => {
      const ws = porA[a.id];
      GRADE[a.id].filter((g) => g >= R0).forEach((g) => ideal.push({ a, dn: g, k: wk(g), hh: a.hh, origem: 'grade' }));
      if (a.proxDn < R0) {
        const o = { a, dn: a.proxDn, k: wk(a.proxDn), hh: a.hh, origem: 'grade', atrasada: true, semWO: true };
        atrasI.push(o);
        if (!ws.some((w) => w.ciclo === 1)) atrasP.push(o);
      }
      if (!ws.length) {
        GRADE[a.id].filter((g) => g >= R0).forEach((g) => plan.push({ a, dn: g, k: wk(g), hh: a.hh, origem: 'sim', semWO: true }));
        return;
      }
      const cobre = Math.max(...ws.map((w) => Math.max(w.dn, esperada(w)))); cobreA[a.id] = cobre;
      ws.forEach((w) => {
        const o = { a, dn: w.dn, k: wk(w.dn), hh: w.hh, origem: 'wo', wo: w };
        if (w.dn < R0) { o.atrasada = true; atrasP.push(o); } else plan.push(o);
      });
      GRADE[a.id].filter((g) => g > cobre && g >= R0).forEach((g) => plan.push({ a, dn: g, k: wk(g), hh: a.hh, origem: 'sim' }));
    });
    return { ideal, plan, atrasP, atrasI, cobre: cobreA };
  }
  // exemplo FICTÍCIO: 6 WOs do 1º ciclo em dias úteis antes de hoje (atrasadas)
  function exemplo(base) {
    const w = base.map((x) => ({ ...x }));
    const prefer = [['balanca', 168, 7], ['balanca', 84, 7], ['rota', 336, 7], ['balanca', 168, 7], ['rota', 168, 3.5], ['balanca', 336, 1]];
    let dia = R0; const usados = new Set();
    prefer.forEach(([tp, per, hh], i) => {
      const x = w.find((y) => !usados.has(y) && y.ciclo === 1 && ATIV[y.a].tipo === tp && ATIV[y.a].per === per && y.hh === hh);
      if (!x) return;
      do { dia -= 1; } while (wd(dia) === 0 || wd(dia) === 6);
      if (i % 2) { do { dia -= 1; } while (wd(dia) === 0 || wd(dia) === 6); }
      x.dn = dia; usados.add(x);
    });
    return w;
  }

  // ---------- estado ----------
  const MODELO0 = monta(WOS_BASE);
  let MODELO = MODELO0;
  const primeiraK = Math.min(...MODELO0.plan.map((o) => o.k));       // primeira semana com atividade (hoje: S51)
  const estado = {
    visao: Q.get('visao') === 'ideal' ? 'ideal' : 'planejado', diretorias: new Set(), areas: new Set(),
    sel: Q.get('k') !== null ? Number(Q.get('k')) : null, get k() { return this.sel === null ? 0 : this.sel; }, rolagem: 0, demo: false,      // sem escolha no segmentador = semana de hoje (k = 0)
  };
  const K_MIN = -8, K_MAX = NMAX - 1;
  const passa = (a) => (!estado.diretorias.size || estado.diretorias.has(a.dir)) && (!estado.areas.size || estado.areas.has(a.area));
  const semanaInicio = (k) => R0 + 7 * k;

  // descrição na grade: sem o número do ativo no fim, em frase (palavras com número ficam como estão)
  function descCurta(a) {
    let s = a.desc.replace(new RegExp(`\\s*${a.ativo.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\s*$`), '');
    const m = s.match(/^(\d+)D\s+(.*)$/);
    const per = m ? `${m[1]} d · ` : '';
    const resto = (m ? m[2] : s).split(' ').map((p) => (/\d/.test(p) ? p : p.toLowerCase())).join(' ');
    return per + resto.charAt(0).toLowerCase() + resto.slice(1);
  }
  const frase = (t) => t.charAt(0).toUpperCase() + t.slice(1).toLowerCase();

  function linhas(k) {
    const base = estado.visao === 'ideal' ? MODELO.ideal : MODELO.plan;
    const atr = estado.visao === 'ideal' ? MODELO.atrasI : MODELO.atrasP;
    return base.concat(atr).filter((o) => o.k === k && passa(o.a)).map((o) => {
      const a = o.a;
      const situ = o.atrasada ? (o.origem === 'wo' ? 'Atrasada (WO)' : 'Atrasada (grade)')
        : estado.visao === 'ideal' ? 'Grade (Ideal)' : o.origem === 'wo' ? 'WO lançada' : 'A lançar';
      return { o, a, dn: o.dn, hh: o.hh, wo: o.origem === 'wo' ? o.wo.no : '', dep: o.origem === 'wo' ? o.wo.dep : '', situ, atrasada: !!o.atrasada, sim: o.origem === 'sim', desc: descCurta(a), descOriginal: a.desc };
    }).sort((x, y) => x.dn - y.dn || x.a.ativo.localeCompare(y.a.ativo));
  }
  function atrasadasFora(k) {
    const atr = (estado.visao === 'ideal' ? MODELO.atrasI : MODELO.atrasP).filter((o) => passa(o.a) && o.k !== k);
    return atr;
  }

  // ---------- grade (Deneb: um visual de 1552 × 668) ----------
  const grade = document.getElementById('grade');
  const dicaEl = document.getElementById('dica');
  // largura do visual = 1600 - lateral - 2 margens (expandida 1332, compacta 1480); colunas fixas + descrição elástica + 6 dias
  let W = 1332; const H = 668, CAB = 100, LIN = 40, RODA = 112, CORPO = H - CAB - RODA;      // 11 linhas inteiras visíveis
  const LARG = { wo: 96, ativo: 206, area: 114, rec: 92, data: 66, descMin: 280 };
  let X, XD0, LD;
  // mesmas posições da spec (sinais xAtivo, xArea, xRec, xDesc, ld). Proposta: o maior departamento (134G-MANUT, Arial 14) mede 90 px;
  // começa em x = 14 e termina em 104, 6 px antes do número do ativo (x = 110). Lingotamento (Arial 16) = 97 px cabe na Área de 108.
  const GEO = PROPOSTA ? { ativo: 110, area: 314, rec: 422, desc: 506, fixo: 570 + 280 } : { ativo: 96, area: 300, rec: 414, desc: 506, fixo: 570 + 280 };
  function geo() {
    LD = Math.floor((W - GEO.fixo) / 6);
    XD0 = W - 6 * LD;
    X = { wo: 0, ativo: GEO.ativo, area: GEO.area, rec: GEO.rec, desc: GEO.desc };
    X.data = XD0 - LARG.data;
  }
  geo();
  function defineLargura(w) {
    W = w; geo();
    grade.setAttribute('width', W); document.getElementById('gradeBox').style.width = W + 'px';
    desenha();
  }
  window.__defineLargura = defineLargura;

  function desenha() {
    const k = estado.k, ini = semanaInicio(k), fim = ini + 5, iso = isoSemana(ini);
    const L = linhas(k);
    const dias = [0, 1, 2, 3, 4, 5].map((i) => ({ i, n: ini + i, x: XD0 + i * LD, cap: capDia(ini + i), tot: 0, hoje: ini + i === R0 }));
    L.forEach((l) => { const d = dias[l.dn - ini]; if (d) d.tot += l.hh; });
    const total = L.reduce((t, l) => t + l.hh, 0), folga = capSemana - total;
    const maxRol = Math.max(0, L.length * LIN - CORPO);
    estado.rolagem = Math.max(0, Math.min(maxRol, estado.rolagem));
    let s = '<defs><clipPath id="clipCorpo"><rect x="0" y="' + CAB + '" width="' + W + '" height="' + CORPO + '"/></clipPath></defs>';

    // fundo dos dias: fim de semana (sem capacidade) e hoje
    dias.forEach((d) => {
      if (d.cap === 0) s += `<rect x="${d.x}" y="${CAB}" width="${LD}" height="${CORPO}" fill="${C.pagina}"/>`;
      if (d.hoje) s += `<rect x="${d.x}" y="${CAB - 56}" width="${LD}" height="${H - 32 - CAB + 56}" fill="${C.bloco}" opacity="0.7"/><rect x="${d.x}" y="${CAB - 56}" width="${LD}" height="4" fill="${C.azul}"/>`;
    });
    // guias verticais dos dias
    dias.forEach((d, i) => { s += `<line x1="${d.x}" y1="${CAB - 8}" x2="${d.x}" y2="${CAB + CORPO + 40}" stroke="${C.grade}" stroke-width="1"/>`; });
    s += `<line x1="${W - 1}" y1="${CAB - 8}" x2="${W - 1}" y2="${CAB + CORPO + 40}" stroke="${C.grade}"/>`;

    // título: semana e intervalo de datas (no Power BI vêm de [Início da Semana Ativa (Linha)])
    const DY = CAB - 56, emHoje = R0 >= ini && R0 <= ini + 6;
    s += txt(14, 24, `Semana ${iso.rotulo} · ${dLonga(ini)} a ${dLonga(fim)}`, 20, C.titulo, { negrito: true });
    if (emHoje) s += txt(14 + largura(`Semana ${iso.rotulo} · ${dLonga(ini)} a ${dLonga(fim)}`, 20, true) + 12, 25, 'semana de hoje', 16, C.sec);
    s += `<line x1="0" y1="${DY}" x2="${W}" y2="${DY}" stroke="${C.grade}"/>`;
    // cabeçalho
    const cab = [['WO', X.wo + 14], ['Número do ativo', X.ativo], ['Área', X.area], ['Recurso', X.rec], ['Descrição da atividade', X.desc], ['Data ▲', X.data]];
    const doisWO = PROPOSTA && estado.visao !== 'ideal';          // cabeçalho "WO / depto." (como os dias: 2 linhas)
    cab.forEach(([t, x], i) => {
      s += txt(x, (i === 0 && doisWO ? 20 : 32) + DY, t, 16, C.titulo, { negrito: true });
    });
    if (doisWO) s += txt(X.wo + 14, 42 + DY, 'depto.', 14, C.sec);
    s += `<rect x="${X.data - 6}" y="${12 + DY}" width="74" height="40" fill="transparent" data-dica="Ordenada da data mais antiga para a mais recente (fixa)."/>`;
    dias.forEach((d) => {
      s += txt(d.x + LD / 2, 20 + DY, d.hoje ? NOME_DIA[wd(d.n)] + ' · hoje' : NOME_DIA[wd(d.n)], 14, C.sec, { alinha: 'middle' });
      s += txt(d.x + LD / 2, 42 + DY, dCurta(d.n), 16, C.titulo, { alinha: 'middle', negrito: true });
    });
    s += `<line x1="0" y1="${CAB}" x2="${W}" y2="${CAB}" stroke="${C.bordaAzul}" stroke-width="1.5"/>`;

    // corpo
    if (!L.length) {
      const prox = (estado.visao === 'ideal' ? MODELO.ideal : MODELO.plan).concat(estado.visao === 'ideal' ? MODELO.atrasI : MODELO.atrasP)
        .filter((o) => passa(o.a) && o.k > k).sort((x, y) => x.k - y.k)[0];
      const cx = Math.round(XD0 / 2), cy = CAB + 120;
      s += txt(cx, cy, `Nenhuma atividade programada na semana ${iso.rotulo} (${dCurta(ini)} a ${dCurta(fim)}).`, 20, C.titulo, { alinha: 'middle', negrito: true });
      if (prox) {
        const rot = isoSemana(semanaInicio(prox.k)).rotulo;
        s += txt(cx, cy + 34, `Próxima semana com atividades, com a visão e os filtros atuais: ${rot}. Escolha-a em Semana ISO.`, 16, C.sec, { alinha: 'middle' });
      } else s += txt(cx, cy + 34, 'Nada programado depois desta semana com os filtros atuais.', 16, C.sec, { alinha: 'middle' });
    } else {
      s += '<g clip-path="url(#clipCorpo)">';
      L.forEach((l, i) => {
        const y = CAB + i * LIN - estado.rolagem; if (y + LIN < CAB || y > CAB + CORPO) return;
        const cor = l.atrasada ? C.atrasada : C.texto;
        // Atual = a dica de programacao-semanal.json de hoje. A chave "title" NÃO é especial no Deneb: o Power BI mostra uma linha "title".
        const dicaObj = PROPOSTA
          ? DicaWO.proposta({ a: l.a, dn: l.dn, hh: l.hh, wo: l.o.origem === 'wo' ? l.o.wo : null, visao: estado.visao,
            coberta: MODELO.cobre[l.a.id] !== undefined && l.dn <= MODELO.cobre[l.a.id], atrasoDias: l.atrasada ? R0 - l.dn : 0, reagDe: null })
          : {
            title: `${l.wo ? 'WO ' + l.wo : l.situ} · ${dLonga(l.dn)} · ${fmt(l.hh)} HH`, 'Número do ativo': l.a.ativo, 'TAG': l.a.tag,
            'Área': `${l.a.dir || '—'} · ${l.a.area || '—'}`, 'Descrição': l.descOriginal, 'Situação': l.situ, 'Status da WO': l.wo ? l.o.wo.status : 'sem WO',
          };
        const dica = DicaWO.attr(dicaObj);
        s += `<g class="lin" data-dica="${dica}" data-no="${l.wo}" data-origem="${l.o.origem}"><rect class="fundo" x="0" y="${y}" width="${W}" height="${LIN}"/>`;
        s += `<line x1="0" y1="${y + LIN}" x2="${W}" y2="${y + LIN}" stroke="${C.grade}"/>`;
        const cy = y + LIN / 2;
        const dep2 = PROPOSTA && l.dep;                              // 2ª linha da célula da WO
        if (dep2) s += txt(X.wo + 14, y + 30, l.dep, 14, C.sec, { limite: X.ativo - 18 });
        s += l.wo ? txt(X.wo + 14, dep2 ? y + 14 : cy, l.wo, 16, cor, { negrito: l.atrasada })
          : txt(X.wo + 14, cy, estado.visao === 'ideal' ? '—' : l.atrasada ? 'sem WO' : 'a lançar', 16, l.atrasada ? C.atrasada : C.sec, { negrito: l.atrasada });
        s += txt(X.ativo, cy, l.a.ativo, 16, cor, { limite: X.area - X.ativo - 10 });
        s += txt(X.area, cy, frase(l.a.area), 16, cor, { limite: X.rec - X.area - 10 });
        s += txt(X.rec, cy, RECURSO, 16, cor, { limite: X.desc - X.rec - 10 });
        s += txt(X.desc, cy, l.desc.charAt(0).toUpperCase() + l.desc.slice(1), 16, cor, { limite: X.data - X.desc - 14 });
        s += txt(X.data, cy, dCurta(l.dn), 16, cor, { negrito: l.atrasada });
        // barra no dia do serviço, HH dentro
        const d = dias[l.dn - ini];
        if (d) {
          const bx = d.x + 8, bw = LD - 16, by = y + 7, bh = LIN - 14;
          if (l.atrasada) s += `<rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="4" fill="${C.atrasada}"/>` + txt(bx + bw / 2, y + LIN / 2, fmt(l.hh), 16, '#FFFFFF', { alinha: 'middle', negrito: true });
          else if (l.sim) s += `<rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="4" fill="${C.azul}" fill-opacity="${OPAC_SIM}" stroke="${C.azul}" stroke-width="1.5" stroke-dasharray="4 3"/>` + txt(bx + bw / 2, y + LIN / 2, fmt(l.hh), 16, C.titulo, { alinha: 'middle', negrito: true });
          else s += `<rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="4" fill="${C.azul}"/>` + txt(bx + bw / 2, y + LIN / 2, fmt(l.hh), 16, '#FFFFFF', { alinha: 'middle', negrito: true });
        }
        s += '</g>';
      });
      s += '</g>';
      if (maxRol > 0) {            // indicador de rolagem
        const th = Math.max(30, CORPO * CORPO / (L.length * LIN)), ty = CAB + (CORPO - th) * (estado.rolagem / maxRol);
        s += `<rect x="${W - 6}" y="${ty}" width="4" height="${th}" rx="2" fill="${C.bordaAzul}"/>`;
        if (estado.rolagem < maxRol) s += txt(X.data - 10, CAB + CORPO - 12, `▼ mais ${L.length - Math.floor((estado.rolagem + CORPO) / LIN)} linhas (role)`, 14, C.sec, { alinha: 'end' });
      }
    }

    // rodapé: total por dia, capacidade, legenda
    const y0 = CAB + CORPO;
    s += `<line x1="0" y1="${y0}" x2="${W}" y2="${y0}" stroke="${C.azul}" stroke-width="2"/>`;
    const textoSem = `Total de HH · semana ${fmt(total)} de ${fmt(capSemana)}`;
    s += txt(14, y0 + 20, textoSem, 16, C.titulo, { negrito: true });
    const larg = largura(textoSem, 16, true);
    s += txt(14 + larg + 12, y0 + 20, folga >= 0 ? `folga ${fmt(folga)} HH` : `▲ ${fmt(-folga)} HH acima da capacidade`, 16, folga >= 0 ? C.sec : C.atencaoTexto, { negrito: folga < 0 });
    dias.forEach((d) => {
      const acima = d.tot > d.cap + 1e-9;
      const dica = `${NOME_DIA[wd(d.n)]} ${dLonga(d.n)}: ${fmt(d.tot)} HH de ${fmt(d.cap)} HH de capacidade${acima ? ` (${fmt(d.tot - d.cap)} HH acima)` : d.cap ? ` (folga ${fmt(d.cap - d.tot)} HH)` : ' (sem expediente)'}`;
      s += `<g data-dica="${esc(dica)}"><rect x="${d.x}" y="${y0 + 2}" width="${LD}" height="36" fill="transparent"/>`
        + txt(d.x + LD / 2, y0 + 20, d.tot ? fmt(d.tot) + (acima ? ' ▲' : '') : '—', 16, acima ? C.atencaoTexto : C.titulo, { alinha: 'middle', negrito: true }) + '</g>';
    });
    s += `<line x1="0" y1="${y0 + 40}" x2="${W}" y2="${y0 + 40}" stroke="${C.grade}"/>`;
    s += txt(14, y0 + 60, `Capacidade do dia (${CAP.tecnicos} técnico × ${CAP.horasUteis} h) · semana ${fmt(capSemana)} HH`, 14, C.sec);
    dias.forEach((d) => { s += txt(d.x + LD / 2, y0 + 60, fmt(d.cap), 14, C.sec, { alinha: 'middle' }); });
    // legenda
    const yl = y0 + 94;
    let x = 14;
    const leg = estado.visao === 'ideal' ? [['grade', 'Prevista pela grade da Quasar']] : [['wo', 'WO lançada', (l) => !l.sim && !l.atrasada], ['sim', 'A lançar (sem WO ainda)', (l) => l.sim]].filter(([, , f]) => L.some(f));
    if (L.some((l) => l.atrasada)) leg.push(['atr', 'Atrasada']);
    leg.forEach(([t, nome]) => {
      if (t === 'sim') s += `<rect x="${x}" y="${yl - 9}" width="26" height="18" rx="3" fill="${C.azul}" fill-opacity="${OPAC_SIM}" stroke="${C.azul}" stroke-width="1.5" stroke-dasharray="4 3"/>`;
      else s += `<rect x="${x}" y="${yl - 9}" width="26" height="18" rx="3" fill="${t === 'atr' ? C.atrasada : C.azul}"/>`;
      s += txt(x + 34, yl, nome, 14, C.sec);
      x += 34 + largura(nome, 14) + 24;
    });
    s += txt(x, yl, 'Número na barra = HH do serviço · ▲ = dia acima da capacidade', 14, C.sec);
    // aviso de atrasadas em outras semanas
    const fora = atrasadasFora(k);
    if (fora.length) {
      const hh = fora.reduce((t, o) => t + o.hh, 0), alvo = Math.min(...fora.map((o) => o.k));
      const t = `${fora.length} atrasada${fora.length > 1 ? 's' : ''} em outras semanas (${fmt(hh)} HH) · mais antiga: ${isoSemana(semanaInicio(alvo)).rotulo}`;
      s += txt(W - 14, yl, t, 14, C.atrasada, { alinha: 'end', negrito: true });
    }
    grade.innerHTML = s;
    atualizaControles(L, iso, ini, fim, total);
    window.__ultima = { k, L, total, dias };
  }

  // ---------- segmentador de semana (nativo, lista suspensa, Param_Semana[SemanaISO]) + botão Hoje ----------
  const segSemana = document.getElementById('segSemana'), btnHoje = document.getElementById('btnHoje');
  const SEMANAS = []; for (let k = K_MIN; k <= K_MAX; k++) SEMANAS.push({ k, rotulo: isoSemana(semanaInicio(k)).rotulo });
  let busca = '';
  function desenhaSemana() {
    const aberta = segSemana.classList.contains('aberta');
    segSemana.innerHTML = `<button type="button" aria-haspopup="listbox" aria-expanded="${aberta}" aria-labelledby="rotSemana"><span>${estado.sel === null ? 'Todos' : isoSemana(semanaInicio(estado.sel)).rotulo}</span>`
      + '<svg width="12" height="8" viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1l5 5 5-5" fill="none" stroke="#566978" stroke-width="1.6"/></svg></button>'
      + (aberta ? `<div class="opcoes opcoes-semana"><input type="text" class="busca" placeholder="Pesquisar" aria-label="Pesquisar semana" value="${esc(busca)}"><div class="itens" role="listbox">`
        + SEMANAS.filter((x) => x.rotulo.toLowerCase().includes(busca.toLowerCase())).map((x) => `<label><input type="checkbox" data-k="${x.k}"${estado.sel === x.k ? ' checked' : ''}> ${x.rotulo}</label>`).join('') + '</div></div>' : '');
    const marcado = segSemana.querySelector('input[data-k]:checked');
    if (marcado) segSemana.querySelector('.itens').scrollTop = marcado.closest('label').offsetTop - 100;
  }
  function escolhe(sel) { estado.sel = sel; estado.rolagem = 0; desenhaSemana(); desenha(); if (!painelExp.hidden) montaTabela(); }
  segSemana.addEventListener('click', (ev) => {
    if (ev.target.closest('button')) { segSemana.classList.toggle('aberta'); busca = ''; desenhaSemana(); return; }
    const cx = ev.target.closest('input[data-k]'); if (!cx) return;
    const k = Number(cx.dataset.k); segSemana.classList.remove('aberta'); escolhe(estado.sel === k ? null : k);   // clicar no marcado limpa, como no nativo
  });
  segSemana.addEventListener('input', (ev) => { if (!ev.target.classList.contains('busca')) return; busca = ev.target.value; desenhaSemana(); const b = segSemana.querySelector('.busca'); b.focus(); b.setSelectionRange(busca.length, busca.length); });
  document.addEventListener('click', (ev) => { if (!ev.composedPath().includes(segSemana) && segSemana.classList.contains('aberta')) { segSemana.classList.remove('aberta'); desenhaSemana(); } });
  btnHoje.addEventListener('click', () => escolhe(null));
  document.querySelectorAll('.alterna button').forEach((b) => b.addEventListener('click', () => {
    estado.visao = b.dataset.visao; estado.rolagem = 0;
    document.querySelectorAll('.alterna button').forEach((x) => x.setAttribute('aria-checked', String(x === b)));
    desenha();
  }));
  grade.addEventListener('wheel', (ev) => { if (window.__ultima.L.length * LIN > CORPO) { ev.preventDefault(); estado.rolagem += ev.deltaY; desenha(); } }, { passive: false });

  // segmentadores Diretoria / Área (mesma aparência do Horizonte)
  const diretorias = [...new Set(D.areas.map((a) => a.diretoria))];
  function suspensa(id, rotulo, valores, selecao, aoMudar) {
    const raiz = document.getElementById(id);
    const desenhaRaiz = () => {
      const texto = !selecao.size ? 'Todos' : selecao.size === 1 ? [...selecao][0] : 'Várias';
      const aberta = raiz.classList.contains('aberta');
      raiz.innerHTML = `<button type="button" aria-haspopup="listbox" aria-expanded="${aberta}" aria-labelledby="${rotulo}"><span>${esc(texto)}</span>`
        + '<svg width="12" height="8" viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1l5 5 5-5" fill="none" stroke="#566978" stroke-width="1.6"/></svg></button>'
        + (aberta ? `<div class="opcoes" role="listbox"><label class="tudo"><input type="checkbox" data-v="__tudo"${!selecao.size ? ' checked' : ''}> Selecionar tudo</label>`
          + valores().map((v) => `<label><input type="checkbox" data-v="${esc(v)}"${selecao.has(v) ? ' checked' : ''}> ${esc(v)}</label>`).join('') + '</div>' : '');
    };
    raiz.addEventListener('click', (ev) => {
      if (ev.target.closest('button')) { raiz.classList.toggle('aberta'); desenhaRaiz(); return; }
      const cx = ev.target.closest('input'); if (!cx) return;
      const v = cx.dataset.v;
      if (v === '__tudo') selecao.clear(); else if (selecao.has(v)) selecao.delete(v); else selecao.add(v);
      aoMudar(); desenhaRaiz();
    });
    document.addEventListener('click', (ev) => { if (!ev.composedPath().includes(raiz) && raiz.classList.contains('aberta')) { raiz.classList.remove('aberta'); desenhaRaiz(); } });
    return desenhaRaiz;
  }
  let desenhaArea;
  const desenhaDiretoria = suspensa('segDiretoria', 'rotDiretoria', () => diretorias, estado.diretorias, () => {
    const validas = new Set(D.areas.filter((a) => !estado.diretorias.size || estado.diretorias.has(a.diretoria)).map((a) => a.area));
    for (const a of [...estado.areas]) if (!validas.has(a)) estado.areas.delete(a);
    desenhaArea(); estado.rolagem = 0; desenha();
  });
  desenhaArea = suspensa('segArea', 'rotArea', () => D.areas.filter((a) => !estado.diretorias.size || estado.diretorias.has(a.diretoria)).map((a) => a.area),
    estado.areas, () => { estado.rolagem = 0; desenha(); });
  desenhaDiretoria(); desenhaArea();

  // texto dinâmico do que será exportado (no Power BI: medida de texto) e botão
  const COLS = ['WO', ...(PROPOSTA ? ['Departamento da WO'] : []), 'Número do ativo', 'Área', 'Diretoria', 'Recurso', 'Descrição', 'Data', 'Semana ISO', 'HH', 'Origem/situação'];
  const filtroTexto = () => {
    const f = [];
    f.push(estado.diretorias.size ? (estado.diretorias.size === 1 ? 'Diretoria ' + [...estado.diretorias][0] : estado.diretorias.size + ' diretorias') : 'todas as diretorias');
    f.push(estado.areas.size ? (estado.areas.size === 1 ? 'área ' + [...estado.areas][0] : estado.areas.size + ' áreas') : 'todas as áreas');
    return f.join(' · ');
  };
  const nVisao = () => (estado.visao === 'ideal' ? 'Ideal' : 'Planejado');
  function atualizaControles(L, iso, ini, fim, total) {
    document.getElementById('exportTexto').innerHTML = `<strong>Exportará:</strong> ${iso.rotulo} · ${nVisao()}<br>${filtroTexto()}<br>`
      + (L.length ? `${L.length} linha${L.length > 1 ? 's' : ''} · ${fmt(total)} HH` : 'nenhuma linha (nada a exportar)');
    if (!painelExp.hidden) montaTabela();
  }
  const csvCelula = (v) => `"${String(v).replace(/"/g, '""')}"`;
  function tabelaExport() {
    const ini = semanaInicio(estado.k), iso = isoSemana(ini).rotulo;
    return linhas(estado.k).map((l) => [l.wo, ...(PROPOSTA ? [l.dep] : []), l.a.ativo, frase(l.a.area), l.a.dir, RECURSO, l.descOriginal, dLonga(l.dn), iso, fmt(l.hh), l.situ]);
  }
  // exportação na mesma página: a tabela nativa troca de lugar com a grade (2 indicadores só de visibilidade)
  const painelExp = document.getElementById('painelExp'), gradeBox = document.getElementById('gradeBox');
  function montaTabela() {
    const t = tabelaExport();
    document.getElementById('tabelaExp').innerHTML = '<table><thead><tr>' + COLS.map((c) => `<th>${esc(c)}</th>`).join('') + '</tr></thead><tbody>'
      + t.map((r) => '<tr>' + r.map((v, i) => `<td class="${i === COLS.indexOf('HH') ? 'n' : i === COLS.indexOf('Descrição') ? 'd' : ''}">${esc(v)}</td>`).join('') + '</tr>').join('') + '</tbody></table>';
  }
  function alterna(tabela) {
    painelExp.hidden = !tabela; gradeBox.hidden = tabela;
    document.getElementById('btnExportar').hidden = tabela; document.getElementById('btnVoltar').hidden = !tabela;
    if (tabela) montaTabela();
  }
  document.getElementById('btnExportar').addEventListener('click', () => alterna(true));
  document.getElementById('btnVoltar').addEventListener('click', () => alterna(false));
  // clicar numa linha só a destaca: a semana vem do segmentador e não muda
  document.getElementById('tabelaExp').addEventListener('click', (ev) => {
    const tr = ev.target.closest('tbody tr'); if (!tr) return;
    const ja = tr.classList.contains('sel'); document.querySelectorAll('#tabelaExp tr.sel').forEach((x) => x.classList.remove('sel')); tr.classList.toggle('sel', !ja);
  });

  // dica (detalhe sob demanda)
  const palco = document.getElementById('palco');
  palco.addEventListener('mousemove', (ev) => {
    const alvo = ev.target.closest && ev.target.closest('[data-dica]');
    if (!alvo) { dicaEl.hidden = true; return; }
    const e = palco.getBoundingClientRect().width / 1600, r = palco.getBoundingClientRect();
    const obj = DicaWO.ler(alvo.getAttribute('data-dica'));
    if (obj) { dicaEl.innerHTML = DicaWO.html(obj); dicaEl.classList.add('kv'); } else { dicaEl.textContent = alvo.getAttribute('data-dica'); dicaEl.classList.remove('kv'); }
    dicaEl.hidden = false;
    let x = (ev.clientX - r.left) / e + 14, y = (ev.clientY - r.top) / e + 14;
    if (x + dicaEl.offsetWidth > 1590) x -= dicaEl.offsetWidth + 28; if (y + dicaEl.offsetHeight > 890) y -= dicaEl.offsetHeight + 28;
    dicaEl.style.left = x + 'px'; dicaEl.style.top = y + 'px';
  });
  palco.addEventListener('mouseleave', () => { dicaEl.hidden = true; });

  // notas e conferência
  document.getElementById('mostrarVisuais').addEventListener('change', (ev) => palco.classList.toggle('mostrar-visuais', ev.target.checked));
  document.getElementById('exemploWO').addEventListener('change', (ev) => {
    estado.demo = ev.target.checked; MODELO = monta(estado.demo ? exemplo(WOS_BASE) : WOS_BASE); estado.rolagem = 0;
    desenha();
  });
  document.getElementById('notaExtr').textContent = dLonga(dn(D.extracao));
  document.getElementById('notaDados').textContent = `Dados fictícios: relatórios do Orbit em basesorbit\\ (Quasar e WOs de ${dLonga(dn(D.extracao))}), ${ATIV.length} atividades CS-CALIB e ${WOS_BASE.length} WOs não canceladas; Área e Diretoria pelo controle local. Referência fixa em ${dLonga(R0)} (no Power BI: [Data de Referência]). Atividades de prototipos/simulacao-dual/dados.js; WOs, horários e departamento do relatório de WOs local (gera_dados.py).`;

  function soma(lista, n) { const l = lista.filter((o) => o.k >= 0 && o.k < n); return { n: l.length, hh: l.reduce((t, o) => t + o.hh, 0), wo: l.filter((o) => o.origem === 'wo'), sim: l.filter((o) => o.origem === 'sim') }; }
  const esperado = [[12, 'Ideal', 52, 271.5], [12, 'Planejado', 52, 271.5], [52, 'Ideal', 245, 1463], [52, 'Planejado', 245, 1463]];
  let conf = '<table><thead><tr><th>Horizonte</th><th>Visão</th><th class="n">Ocorrências</th><th class="n">HH</th><th>Referência 23/11</th><th>Resultado</th></tr></thead><tbody>';
  let todosOk = true;
  esperado.forEach(([n, v, eo, eh]) => {
    const r = soma(v === 'Ideal' ? MODELO0.ideal : MODELO0.plan, n), ok = r.n === eo && Math.abs(r.hh - eh) < 1e-6; todosOk = todosOk && ok;
    const extra = v === 'Planejado' ? ` (${r.wo.length} WO = ${fmt(r.wo.reduce((t, o) => t + o.hh, 0))} HH + ${r.sim.length} a lançar = ${fmt(r.sim.reduce((t, o) => t + o.hh, 0))} HH)` : '';
    conf += `<tr><td>${n} semanas</td><td>${v}</td><td class="n">${r.n}</td><td class="n">${fmt(r.hh)}${extra}</td><td>${eo} ocorrências · ${fmt(eh)} HH</td><td class="${ok ? 'ok' : 'ruim'}">${ok ? 'confere' : 'DIVERGE'}</td></tr>`;
  });
  const semanas = [51, 52, 53, 54, 55, 56].map((k) => k); // placeholder, substituído abaixo
  const esperaSem = [31.5, 29, 29, 31.5, 30.5, 31.5, 30.5, 29, 29, 29, 31.5];
  const primeiras = esperaSem.map((_, i) => primeiraK + i);
  const hhSem = primeiras.map((k) => MODELO0.plan.filter((o) => o.k === k).reduce((t, o) => t + o.hh, 0));
  const okSem = hhSem.every((v, i) => Math.abs(v - esperaSem[i]) < 1e-6); todosOk = todosOk && okSem;
  conf += `</tbody></table><p class="nota">Semana a semana (Planejado, 2026-S51 a 2027-S08): ${hhSem.map((v) => fmt(v)).join(' · ')} HH — referência 31,5 · 29 · 29 · 31,5 · 30,5 · 31,5 · 30,5 · 29 · 29 · 29 · 31,5: <strong class="${okSem ? 'ok' : 'ruim'}">${okSem ? 'confere' : 'DIVERGE'}</strong>. Atrasadas nos dados fictícios: ${MODELO0.atrasP.length} (Planejado) e ${MODELO0.atrasI.length} (Ideal).</p>`;
  document.getElementById('conferencia').innerHTML = conf;
  window.__confere = todosOk;

  // escala da página 1600 × 900 para a janela
  const externo = document.getElementById('palcoExterno');
  function escala() {
    const barra = document.querySelector('.barra-prototipo').offsetHeight;
    const e = Q.get('captura') ? 1 : Math.max(0.3, Math.min((window.innerWidth - 24) / 1600, (window.innerHeight - barra - 24) / 900));
    palco.style.transform = `scale(${e})`; externo.style.width = 1600 * e + 'px'; externo.style.height = 900 * e + 'px';
  }
  window.addEventListener('resize', escala); escala();

  // parâmetros de teste: ?visao=ideal&k=3&lista=1&linha=1&captura=1&exemplo=1&exportar=1&dir=PAE&area=PORTARIA
  if (Q.get('captura')) document.body.classList.add('captura');
  if (Q.get('dir')) estado.diretorias.add(Q.get('dir'));
  if (Q.get('area')) estado.areas.add(Q.get('area'));
  if (Q.get('exemplo')) { document.getElementById('exemploWO').checked = true; estado.demo = true; MODELO = monta(exemplo(WOS_BASE)); }
  if (estado.visao === 'ideal') document.querySelectorAll('.alterna button').forEach((x) => x.setAttribute('aria-checked', String(x.dataset.visao === 'ideal')));
  desenhaDiretoria(); desenhaArea();
  if (Q.get('lista')) segSemana.classList.add('aberta');
  desenhaSemana(); desenha();
  if (Q.get('exportar')) document.getElementById('btnExportar').click();
  if (Q.get('linha')) document.querySelectorAll('#tabelaExp tbody tr')[Number(Q.get('linha'))].click();
  // capturas (protótipo dicas-wo): ?dicaNo=<nº da WO> ou ?dica=alancar — abre a semana da linha e mostra a dica dela
  if (Q.get('dicaNo') || Q.get('dica')) {
    const alvoNo = Q.get('dicaNo');
    const base = (estado.visao === 'ideal' ? MODELO.ideal : MODELO.plan);
    const oc = base.find((o) => (alvoNo ? o.origem === 'wo' && o.wo.no === alvoNo : o.origem === 'sim' && o.a.tipo === 'balanca'));
    if (oc) {
      escolhe(oc.k);
      const idx = linhas(oc.k).findIndex((l) => l.o === oc);
      estado.rolagem = Math.max(0, idx * LIN - LIN * 4); desenha();
      setTimeout(() => {
        const alvo = [...document.querySelectorAll('#grade g.lin')].find((g) => (alvoNo ? g.dataset.no === alvoNo : DicaWO.ler(g.dataset.dica)['Asset Number'] === oc.a.ativo && g.dataset.origem === 'sim'));
        if (!alvo) return;
        const b = alvo.getBoundingClientRect();
        alvo.dispatchEvent(new MouseEvent('mousemove', { bubbles: true, clientX: b.left + 300, clientY: b.top + b.height / 2 }));
      }, 600);
    }
  }
})();
