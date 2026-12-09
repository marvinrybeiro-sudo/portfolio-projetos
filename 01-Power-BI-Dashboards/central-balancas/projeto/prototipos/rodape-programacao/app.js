/* Protótipo "rodapé da Programação semanal" (Central de Balanças), 03/12/2026.
   Base: prototipos/dicas-wo/programacao/app.js (página aprovada em 02/12). Muda só o rodapé da grade e a marcação de
   feriados/pontes; linhas, colunas, barras e dicas das linhas são as de hoje.
   Dados: ocorrências do pbip-dual depois da regra da WO cancelada (6n), eAM de 02/12/2026, hoje = 03/12/2026 (gera_dados.py).
   Parâmetros: ?modo=atual | proposta (padrão) · ?texto=A (padrão) | B · ?k=<semana relativa a hoje> · ?visao=ideal
               ?captura=1 · ?dicaDia=<0..5> · ?dicaCab=<0..5> */
(function () {
  'use strict';
  const D = window.DADOS;
  const Q = new URLSearchParams(location.search);
  const estado = {
    modo: Q.get('modo') === 'atual' ? 'atual' : 'proposta',
    texto: Q.get('texto') === 'B' ? 'B' : 'A',
    visao: Q.get('visao') === 'ideal' ? 'ideal' : 'planejado',
    sel: Q.get('k') !== null ? Number(Q.get('k')) : null,
    get k() { return this.sel === null ? 0 : this.sel; },
    rolagem: 0,
  };
  const prop = () => estado.modo === 'proposta';

  const C = {
    azul: '#0057A5', titulo: '#123E60', texto: '#163247', sec: '#566978', borda: '#E3EBF0', bordaAzul: '#C5D8EA',
    bloco: '#E6EFF8', pagina: '#F3F7F9', grade: '#EEF2F5', campo: '#C9D5DD', atrasada: '#B83740', atencaoTexto: '#8A5A00',
  };
  const OPAC_SIM = 0.42;
  const RECURSO = 'CS-CALIB';

  // ---------- utilidades ----------
  const fmt = (v) => new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 }).format(v);
  const f2 = (n) => String(n).padStart(2, '0');
  const DIA = 86400000;
  const dn = (s) => { const [a, m, d] = s.split('-').map(Number); return Math.round(Date.UTC(a, m - 1, d) / DIA); };
  const dt = (n) => new Date(n * DIA);
  const dCurta = (n) => `${f2(dt(n).getUTCDate())}/${f2(dt(n).getUTCMonth() + 1)}`;
  const dLonga = (n) => `${dCurta(n)}/${dt(n).getUTCFullYear()}`;
  const dIso = (n) => `${dt(n).getUTCFullYear()}-${f2(dt(n).getUTCMonth() + 1)}-${f2(dt(n).getUTCDate())}`;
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

  // ---------- dados ----------
  const HOJE = dn(D.hoje), R0 = HOJE - ((wd(HOJE) + 6) % 7);          // segunda-feira da semana de hoje
  const ATIV = D.atividades;
  const OC = D.ocorrencias.map((o) => ({ ...o, a: ATIV[o.a], dn: dn(o.d), wo: o.wo !== undefined ? D.wos[o.wo] : null }));
  const semanaInicio = (k) => R0 + 7 * k;
  const K_MIN = -2, K_MAX = D.semanas - 1;

  // capacidade: 1 técnico × 7 h seg–sex, sábado 0 (padrão da página); feriado/ponte multiplica pelo fator do dia
  const CAP = { tecnicos: 1, horasUteis: 7, horasSabado: 0 };
  function feriado(n) {
    if (!prop()) return null;                                          // Atual: o modelo de hoje não conhece feriados
    const iso = dIso(n);
    return FERIADOS.porData.get(iso) || null;
  }
  const capBase = (n) => CAP.tecnicos * (wd(n) === 6 ? CAP.horasSabado : wd(n) === 0 ? 0 : CAP.horasUteis);
  const capDia = (n) => { const f = feriado(n); return capBase(n) * (f ? f.fator : 1); };

  function descCurta(a) {
    let s = (a.desc || '').replace(new RegExp(`\\s*${(a.ativo || '').replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\s*$`), '');
    const m = s.match(/^(\d+)D\s+(.*)$/);
    const per = m ? `${m[1]} d · ` : '';
    const resto = (m ? m[2] : s).split(' ').map((p) => (/\d/.test(p) ? p : p.toLowerCase())).join(' ');
    return per + resto.charAt(0).toLowerCase() + resto.slice(1);
  }
  const frase = (t) => (t ? t.charAt(0).toUpperCase() + t.slice(1).toLowerCase() : '—');

  function linhas(k) {
    const ini = semanaInicio(k), fim = ini + 6;
    const quer = estado.visao === 'ideal' ? 'I' : 'P';
    return OC.filter((o) => (o.vis === quer || o.vis === 'A') && o.dn >= ini && o.dn <= fim).map((o) => {
      const sim = estado.visao !== 'ideal' && o.vis === 'A';
      return { o, a: o.a, dn: o.dn, hh: o.hh, wo: o.wo ? o.wo.no : '', dep: o.wo ? (o.wo.dep || '') : '', sim, desc: descCurta(o.a) };
    }).sort((x, y) => x.dn - y.dn || x.a.ativo.localeCompare(y.a.ativo));
  }

  // ---------- grade ----------
  const grade = document.getElementById('grade');
  const dicaEl = document.getElementById('dica');
  const W = 1332, H = 668, CAB = 100, LIN = 40, RODA = 112, CORPO = H - CAB - RODA;
  const GEO = { ativo: 110, area: 314, rec: 422, desc: 506, fixo: 850 };
  const LD = Math.floor((W - GEO.fixo) / 6), XD0 = W - 6 * LD;
  const X = { wo: 0, ativo: GEO.ativo, area: GEO.area, rec: GEO.rec, desc: GEO.desc, data: XD0 - 66 };

  function desenha() {
    const k = estado.k, ini = semanaInicio(k), fim = ini + 5, iso = isoSemana(ini);
    const L = linhas(k);
    const dias = [0, 1, 2, 3, 4, 5].map((i) => {
      const n = ini + i, f = feriado(n);
      return { i, n, x: XD0 + i * LD, cap: capDia(n), base: capBase(n), f, tot: 0, hoje: n === HOJE };
    });
    L.forEach((l) => { const d = dias[l.dn - ini]; if (d) d.tot += l.hh; });
    const total = L.reduce((t, l) => t + l.hh, 0);
    const capSem = dias.reduce((t, d) => t + d.cap, 0);
    const folga = capSem - total, acimaSem = folga < -1e-9;
    const maxRol = Math.max(0, L.length * LIN - CORPO);
    estado.rolagem = Math.max(0, Math.min(maxRol, estado.rolagem));
    let s = '<defs><clipPath id="clipCorpo"><rect x="0" y="' + CAB + '" width="' + W + '" height="' + CORPO + '"/></clipPath></defs>';

    // fundo dos dias sem expediente (sábado, domingo e, na proposta, feriado/ponte) e de hoje
    dias.forEach((d) => {
      if (d.cap === 0) s += `<rect x="${d.x}" y="${CAB}" width="${LD}" height="${CORPO + (prop() ? 80 : 0)}" fill="${C.pagina}"/>`;
      if (d.hoje) s += `<rect x="${d.x}" y="${CAB - 56}" width="${LD}" height="${H - 32 - CAB + 56}" fill="${C.bloco}" opacity="0.7"/><rect x="${d.x}" y="${CAB - 56}" width="${LD}" height="4" fill="${C.azul}"/>`;
    });
    dias.forEach((d) => { s += `<line x1="${d.x}" y1="${CAB - 8}" x2="${d.x}" y2="${CAB + CORPO + 80}" stroke="${C.grade}" stroke-width="1"/>`; });
    s += `<line x1="${W - 1}" y1="${CAB - 8}" x2="${W - 1}" y2="${CAB + CORPO + 80}" stroke="${C.grade}"/>`;

    const DY = CAB - 56, emHoje = HOJE >= ini && HOJE <= ini + 6;
    const tit = `Semana ${iso.rotulo} · ${dLonga(ini)} a ${dLonga(fim)}`;
    s += txt(14, 24, tit, 20, C.titulo, { negrito: true });
    if (emHoje) s += txt(14 + largura(tit, 20, true) + 12, 25, 'semana de hoje', 16, C.sec);
    s += `<line x1="0" y1="${DY}" x2="${W}" y2="${DY}" stroke="${C.grade}"/>`;
    const doisWO = estado.visao !== 'ideal';
    [['WO', X.wo + 14], ['Número do ativo', X.ativo], ['Área', X.area], ['Recurso', X.rec], ['Descrição da atividade', X.desc], ['Data ▲', X.data]]
      .forEach(([t, x], i) => { s += txt(x, (i === 0 && doisWO ? 20 : 32) + DY, t, 16, C.titulo, { negrito: true }); });
    if (doisWO) s += txt(X.wo + 14, 42 + DY, 'depto.', 14, C.sec);
    // cabeçalho dos dias: na proposta, o feriado/ponte troca o nome do dia pelo rótulo curto (nome completo na dica)
    dias.forEach((d) => {
      const rot = d.f ? d.f.curto : d.hoje ? NOME_DIA[wd(d.n)] + ' · hoje' : NOME_DIA[wd(d.n)];
      s += txt(d.x + LD / 2, 20 + DY, rot, 14, C.sec, { alinha: 'middle', negrito: !!d.f, limite: LD - 6 });
      s += txt(d.x + LD / 2, 42 + DY, dCurta(d.n), 16, C.titulo, { alinha: 'middle', negrito: true });
      if (d.f) s += `<rect class="alvo-cab" x="${d.x}" y="${DY + 4}" width="${LD}" height="52" fill="transparent" data-dica="${esc(dicaFeriado(d))}"/>`;
    });
    s += `<line x1="0" y1="${CAB}" x2="${W}" y2="${CAB}" stroke="${C.bordaAzul}" stroke-width="1.5"/>`;

    // corpo
    if (!L.length) {
      const cx = Math.round(XD0 / 2), cy = CAB + 120;
      s += txt(cx, cy, `Nenhuma atividade programada na semana ${iso.rotulo} (${dCurta(ini)} a ${dCurta(fim)}).`, 20, C.titulo, { alinha: 'middle', negrito: true });
    } else {
      s += '<g clip-path="url(#clipCorpo)">';
      L.forEach((l, i) => {
        const y = CAB + i * LIN - estado.rolagem; if (y + LIN < CAB || y > CAB + CORPO) return;
        const dica = DicaWO.attr(DicaWO.proposta({ a: l.a, dn: l.dn, hh: l.hh, wo: l.o.wo, visao: estado.visao, coberta: l.o.vis === 'I', atrasoDias: 0, reagDe: null }));
        s += `<g class="lin" data-dica="${dica}"><rect class="fundo" x="0" y="${y}" width="${W}" height="${LIN}"/>`;
        s += `<line x1="0" y1="${y + LIN}" x2="${W}" y2="${y + LIN}" stroke="${C.grade}"/>`;
        const cy = y + LIN / 2, dep2 = !!l.dep;
        if (dep2) s += txt(X.wo + 14, y + 30, l.dep, 14, C.sec, { limite: X.ativo - 18 });
        s += l.wo ? txt(X.wo + 14, dep2 ? y + 14 : cy, l.wo, 16, C.texto) : txt(X.wo + 14, cy, estado.visao === 'ideal' ? '—' : 'a lançar', 16, C.sec);
        s += txt(X.ativo, cy, l.a.ativo, 16, C.texto, { limite: X.area - X.ativo - 10 });
        s += txt(X.area, cy, frase(l.a.area), 16, C.texto, { limite: X.rec - X.area - 10 });
        s += txt(X.rec, cy, RECURSO, 16, C.texto, { limite: X.desc - X.rec - 10 });
        s += txt(X.desc, cy, l.desc.charAt(0).toUpperCase() + l.desc.slice(1), 16, C.texto, { limite: X.data - X.desc - 14 });
        s += txt(X.data, cy, dCurta(l.dn), 16, C.texto);
        const d = dias[l.dn - ini];
        if (d) {
          const bx = d.x + 8, bw = LD - 16, by = y + 7, bh = LIN - 14;
          if (l.sim) s += `<rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="4" fill="${C.azul}" fill-opacity="${OPAC_SIM}" stroke="${C.azul}" stroke-width="1.5" stroke-dasharray="4 3"/>` + txt(bx + bw / 2, cy, fmt(l.hh), 16, C.titulo, { alinha: 'middle', negrito: true });
          else s += `<rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="4" fill="${C.azul}"/>` + txt(bx + bw / 2, cy, fmt(l.hh), 16, '#FFFFFF', { alinha: 'middle', negrito: true });
        }
        s += '</g>';
      });
      s += '</g>';
      if (maxRol > 0) {
        const th = Math.max(30, CORPO * CORPO / (L.length * LIN)), ty = CAB + (CORPO - th) * (estado.rolagem / maxRol);
        s += `<rect x="${W - 6}" y="${ty}" width="4" height="${th}" rx="2" fill="${C.bordaAzul}"/>`;
      }
    }

    // ---------- rodapé ----------
    const y0 = CAB + CORPO;
    const faltam = maxRol > 0 && estado.rolagem < maxRol - 1 ? Math.ceil((maxRol - estado.rolagem) / LIN) : 0;
    s += `<line x1="0" y1="${y0}" x2="${W}" y2="${y0}" stroke="${C.azul}" stroke-width="2"/>`;
    s += prop() ? rodapeProposta(dias, y0, total, capSem, folga, acimaSem, faltam) : rodapeAtual(dias, y0, total, capSem, folga, faltam);
    s += legenda(L, dias, y0 + 94);

    grade.innerHTML = s;
    window.__ultima = { k, L, total, capSem, dias };
    atualizaBarra();
  }

  function dicaFeriado(d) {
    const sem = d.f.fator === 0 ? 'sem expediente' : `meio expediente (${fmt(d.cap)} HH)`;
    return `${NOME_DIA[wd(d.n)]} ${dLonga(d.n)} · ${d.f.nome}\n${d.f.tipo === 'Ponte' ? 'Ponte: ' : d.f.tipo === 'Feriado' ? 'Feriado: ' : ''}${sem}`;
  }
  function dicaDia(d) {
    const cab = `${NOME_DIA[wd(d.n)]} ${dLonga(d.n)}${d.f ? ' · ' + d.f.nome : ''}`;
    const acima = d.tot > d.cap + 1e-9;
    const fim = acima ? `${fmt(d.tot - d.cap)} HH acima da capacidade` : d.cap ? `folga ${fmt(d.cap - d.tot)} HH` : 'sem expediente';
    return `${cab}\n${fmt(d.tot)} HH programadas · capacidade ${fmt(d.cap)} HH · ${fim}`;
  }
  // valor do dia (linha das HH): "—" sem serviço; ▲ quando passa da capacidade (inclusive serviço em feriado)
  function valoresDias(dias, y0) {
    let s = '';
    dias.forEach((d) => {
      const acima = d.tot > d.cap + 1e-9;
      s += `<g data-dica="${esc(prop() ? dicaDia(d) : dicaDiaAtual(d))}"><rect x="${d.x}" y="${y0 + 2}" width="${LD}" height="76" fill="transparent"/>`
        + txt(d.x + LD / 2, y0 + 20, d.tot ? fmt(d.tot) + (acima ? ' ▲' : '') : '—', 16, acima ? C.atencaoTexto : C.titulo, { alinha: 'middle', negrito: true }) + '</g>';
    });
    return s;
  }
  const dicaDiaAtual = (d) => `${NOME_DIA[wd(d.n)]} ${dLonga(d.n)}: ${fmt(d.tot)} HH de ${fmt(d.cap)} HH de capacidade${d.tot > d.cap ? ` (${fmt(d.tot - d.cap)} HH acima)` : d.cap ? ` (folga ${fmt(d.cap - d.tot)} HH)` : ' (sem expediente)'}`;

  // Atual = programacao-semanal.json de hoje (texto e capacidade sem feriados)
  function rodapeAtual(dias, y0, total, capSem, folga, faltam) {
    let s = '';
    const t1 = `Total de HH · semana ${fmt(total)} de ${fmt(capSem)}`;
    s += txt(14, y0 + 20, t1, 16, C.titulo, { negrito: true });
    s += txt(X.area, y0 + 20, folga >= 0 ? `folga ${fmt(folga)} HH` : `▲ ${fmt(-folga)} HH acima da capacidade`, 16, folga >= 0 ? C.sec : C.atencaoTexto, { negrito: folga < 0 });
    if (faltam) s += txt(X.data - 10, y0 + 20, `▼ mais ${faltam} ${faltam === 1 ? 'linha' : 'linhas'} (role)`, 14, C.sec, { alinha: 'end', negrito: true });
    s += valoresDias(dias, y0);
    s += `<line x1="0" y1="${y0 + 40}" x2="${W}" y2="${y0 + 40}" stroke="${C.grade}"/>`;
    s += txt(14, y0 + 60, `Capacidade do dia · semana ${fmt(capSem)} HH`, 14, C.sec);
    dias.forEach((d) => { s += txt(d.x + LD / 2, y0 + 60, fmt(d.cap), 14, C.sec, { alinha: 'middle' }); });
    return s;
  }

  // Proposta: duas linhas com rótulo à esquerda e o total da semana numa coluna alinhada antes dos dias
  function rodapeProposta(dias, y0, total, capSem, folga, acimaSem, faltam) {
    let s = '';
    const XT = XD0 - 14;                                               // coluna do total (alinhada à direita, junto do 1º dia)
    const resumo = acimaSem ? `${fmt(-folga)} HH acima da capacidade` : `folga ${fmt(folga)} HH`;
    const corRes = acimaSem ? C.atencaoTexto : C.sec;
    const regime = `${CAP.tecnicos} técnico × ${fmt(CAP.horasUteis)} h${CAP.horasSabado ? ` · sáb ${fmt(CAP.horasSabado)} h` : ''}`;
    if (estado.texto === 'A') {
      s += txt(14, y0 + 20, 'HH programadas', 16, C.titulo, { negrito: true });
      s += txt(X.area, y0 + 20, resumo, 16, corRes, { negrito: acimaSem });
      if (faltam) s += txt(XT - 96, y0 + 20, `▼ mais ${faltam} ${faltam === 1 ? 'linha' : 'linhas'} (role)`, 14, C.sec, { alinha: 'end', negrito: true });
      s += `<g data-dica="${esc(`Semana: ${fmt(total)} HH programadas · capacidade ${fmt(capSem)} HH · ${resumo}`)}"><rect x="${XT - 90}" y="${y0 + 2}" width="104" height="76" fill="transparent"/>`
        + txt(XT, y0 + 20, `${fmt(total)} HH${acimaSem ? ' ▲' : ''}`, 16, acimaSem ? C.atencaoTexto : C.titulo, { alinha: 'end', negrito: true })
        + txt(XT, y0 + 60, `${fmt(capSem)} HH`, 14, C.sec, { alinha: 'end' }) + '</g>';
      s += txt(14, y0 + 60, 'Capacidade', 14, C.sec, { negrito: true });
      s += txt(14 + largura('Capacidade', 14, true) + 8, y0 + 60, regime, 14, C.sec);
    } else {
      const t1 = `${fmt(total)} HH programadas de ${fmt(capSem)} HH de capacidade`;
      s += txt(14, y0 + 20, t1, 16, acimaSem ? C.atencaoTexto : C.titulo, { negrito: true });
      s += txt(14 + largura(t1, 16, true) + 12, y0 + 20, acimaSem ? `▲ ${fmt(-folga)} HH acima` : `folga ${fmt(folga)} HH`, 16, corRes, { negrito: acimaSem });
      if (faltam) s += txt(X.data - 10, y0 + 20, `▼ mais ${faltam} ${faltam === 1 ? 'linha' : 'linhas'} (role)`, 14, C.sec, { alinha: 'end', negrito: true });
      s += txt(14, y0 + 60, `Capacidade do dia (${regime})`, 14, C.sec);
    }
    s += valoresDias(dias, y0);
    s += `<line x1="0" y1="${y0 + 40}" x2="${W}" y2="${y0 + 40}" stroke="${C.grade}"/>`;
    dias.forEach((d) => { s += txt(d.x + LD / 2, y0 + 60, fmt(d.cap), 14, C.sec, { alinha: 'middle', negrito: !!(d.f && d.f.fator > 0) }); });
    return s;
  }

  function legenda(L, dias, yl) {
    let s = '', x = 14;
    const leg = estado.visao === 'ideal' ? [['grade', 'Prevista pelo plano do eAM']]
      : [['wo', 'WO lançada', (l) => !l.sim], ['sim', 'A lançar (sem WO ainda)', (l) => l.sim]].filter(([, , f]) => L.some(f));
    leg.forEach(([t, nome]) => {
      if (t === 'sim') s += `<rect x="${x}" y="${yl - 9}" width="26" height="18" rx="3" fill="${C.azul}" fill-opacity="${OPAC_SIM}" stroke="${C.azul}" stroke-width="1.5" stroke-dasharray="4 3"/>`;
      else s += `<rect x="${x}" y="${yl - 9}" width="26" height="18" rx="3" fill="${C.azul}"/>`;
      s += txt(x + 34, yl, nome, 14, C.sec);
      x += 34 + largura(nome, 14) + 24;
    });
    if (prop()) {
      // um item só para os dias sem expediente; feriado/ponte só entra no texto quando a semana tem um
      const temFer = dias.some((d) => d.f && d.f.fator === 0), temMeio = dias.some((d) => d.f && d.f.fator > 0);
      const nome = temFer ? 'Sem expediente: sábado, feriado ou ponte (nome na dica)' : 'Sem expediente (sábado)';
      s += `<rect x="${x}" y="${yl - 9}" width="26" height="18" rx="3" fill="${C.pagina}" stroke="${C.campo}"/>`;
      s += txt(x + 34, yl, nome, 14, C.sec);
      x += 34 + largura(nome, 14) + 24;
      if (temMeio) { const t = '½ dia = meio expediente'; s += txt(x, yl, t, 14, C.sec); x += largura(t, 14) + 24; }
      s += txt(x, yl, 'Número na barra = HH do serviço · ▲ = acima da capacidade', 14, C.sec);
    } else s += txt(x, yl, 'Número na barra = HH do serviço · ▲ = dia acima da capacidade', 14, C.sec);
    return s;
  }

  // ---------- segmentador de semana (nativo) + Hoje ----------
  const segSemana = document.getElementById('segSemana'), btnHoje = document.getElementById('btnHoje');
  const SEMANAS = []; for (let k = K_MIN; k <= K_MAX; k++) SEMANAS.push({ k, rotulo: isoSemana(semanaInicio(k)).rotulo });
  let busca = '';
  function desenhaSemana() {
    const aberta = segSemana.classList.contains('aberta');
    segSemana.innerHTML = `<button type="button" aria-haspopup="listbox" aria-expanded="${aberta}" aria-labelledby="rotSemana"><span>${estado.sel === null ? 'Todos' : isoSemana(semanaInicio(estado.sel)).rotulo}</span>`
      + '<svg width="12" height="8" viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1l5 5 5-5" fill="none" stroke="#566978" stroke-width="1.6"/></svg></button>'
      + (aberta ? `<div class="opcoes opcoes-semana"><input type="text" class="busca" placeholder="Pesquisar" aria-label="Pesquisar semana" value="${esc(busca)}"><div class="itens" role="listbox">`
        + SEMANAS.filter((x) => x.rotulo.toLowerCase().includes(busca.toLowerCase())).map((x) => `<label><input type="checkbox" data-k="${x.k}"${estado.sel === x.k ? ' checked' : ''}> ${x.rotulo}</label>`).join('') + '</div></div>' : '');
  }
  function escolhe(sel) { estado.sel = sel; estado.rolagem = 0; desenhaSemana(); desenha(); }
  segSemana.addEventListener('click', (ev) => {
    if (ev.target.closest('button')) { segSemana.classList.toggle('aberta'); busca = ''; desenhaSemana(); return; }
    const cx = ev.target.closest('input[data-k]'); if (!cx) return;
    const k = Number(cx.dataset.k); segSemana.classList.remove('aberta'); escolhe(estado.sel === k ? null : k);
  });
  segSemana.addEventListener('input', (ev) => { if (!ev.target.classList.contains('busca')) return; busca = ev.target.value; desenhaSemana(); const b = segSemana.querySelector('.busca'); b.focus(); b.setSelectionRange(busca.length, busca.length); });
  document.addEventListener('click', (ev) => { if (!ev.composedPath().includes(segSemana) && segSemana.classList.contains('aberta')) { segSemana.classList.remove('aberta'); desenhaSemana(); } });
  btnHoje.addEventListener('click', () => escolhe(null));
  document.querySelectorAll('.ctl-visao button').forEach((b) => b.addEventListener('click', () => {
    estado.visao = b.dataset.visao; estado.rolagem = 0; marcaVisao(); desenha();
  }));
  const marcaVisao = () => document.querySelectorAll('.ctl-visao button').forEach((x) => x.setAttribute('aria-checked', String(x.dataset.visao === estado.visao)));
  grade.addEventListener('wheel', (ev) => { if (window.__ultima.L.length * LIN > CORPO) { ev.preventDefault(); estado.rolagem += ev.deltaY; desenha(); } }, { passive: false });

  // ---------- barra do protótipo ----------
  const EXEMPLOS = [
    ['Conceição · 2026-S50', dn('2026-12-07')], ['Normal · 2026-S51', dn('2026-12-14')], ['Natal · 2026-S52', dn('2026-12-21')], ['Ano-Novo · 2026-S53', dn('2026-12-28')],
    ['Carnaval · 2027-S06', dn('2027-02-08')], ['Ponte · 2027-S26', dn('2027-06-28')],
  ];
  const exemplos = document.getElementById('exemplos');
  exemplos.innerHTML = EXEMPLOS.map(([t, n]) => `<button type="button" data-k="${(n - R0) / 7}">${t}</button>`).join('');
  exemplos.addEventListener('click', (ev) => { const b = ev.target.closest('button'); if (b) escolhe(Number(b.dataset.k)); });
  document.querySelectorAll('[data-modo]').forEach((b) => b.addEventListener('click', () => { estado.modo = b.dataset.modo; desenha(); }));
  document.querySelectorAll('[data-texto]').forEach((b) => b.addEventListener('click', () => { estado.texto = b.dataset.texto; estado.modo = 'proposta'; desenha(); }));
  function atualizaBarra() {
    document.querySelectorAll('[data-modo]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.modo === estado.modo)));
    document.querySelectorAll('[data-texto]').forEach((b) => { b.setAttribute('aria-pressed', String(prop() && b.dataset.texto === estado.texto)); b.disabled = !prop(); });
    exemplos.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(Number(b.dataset.k) === estado.k)));
  }

  // ---------- dica ----------
  const palco = document.getElementById('palco');
  function mostraDica(alvo, cx, cy) {
    const e = palco.getBoundingClientRect().width / 1600, r = palco.getBoundingClientRect();
    const obj = DicaWO.ler(alvo.getAttribute('data-dica'));
    if (obj) { dicaEl.innerHTML = DicaWO.html(obj); dicaEl.classList.add('kv'); } else { dicaEl.textContent = alvo.getAttribute('data-dica'); dicaEl.classList.remove('kv'); }
    dicaEl.hidden = false;
    let x = (cx - r.left) / e + 14, y = (cy - r.top) / e + 14;
    if (x + dicaEl.offsetWidth > 1590) x -= dicaEl.offsetWidth + 28; if (y + dicaEl.offsetHeight > 890) y -= dicaEl.offsetHeight + 28;
    dicaEl.style.left = x + 'px'; dicaEl.style.top = y + 'px';
  }
  palco.addEventListener('mousemove', (ev) => {
    const alvo = ev.target.closest && ev.target.closest('[data-dica]');
    if (!alvo) { dicaEl.hidden = true; return; }
    mostraDica(alvo, ev.clientX, ev.clientY);
  });
  palco.addEventListener('mouseleave', () => { dicaEl.hidden = true; });
  document.getElementById('mostrarVisuais').addEventListener('change', (ev) => palco.classList.toggle('mostrar-visuais', ev.target.checked));

  // ---------- escala ----------
  const externo = document.getElementById('palcoExterno');
  function escala() {
    const barra = document.querySelector('.barra-prototipo').offsetHeight;
    const e = Q.get('captura') ? 1 : Math.max(0.3, Math.min((window.innerWidth - 24) / 1600, (window.innerHeight - barra - 24) / 900));
    palco.style.transform = `scale(${e})`; externo.style.width = 1600 * e + 'px'; externo.style.height = 900 * e + 'px';
  }
  window.addEventListener('resize', escala);
  if (Q.get('captura')) document.body.classList.add('captura');
  escala(); marcaVisao(); desenhaSemana(); desenha();

  // capturas: abre a dica de um dia do rodapé (?dicaDia=i) ou do cabeçalho (?dicaCab=i)
  const di = Q.get('dicaDia'), dc = Q.get('dicaCab');
  if (di !== null || dc !== null) {
    setTimeout(() => {
      const d = window.__ultima.dias[Number(di !== null ? di : dc)];
      const alvo = [...grade.querySelectorAll('[data-dica]')].find((g) => {
        const b = g.getBoundingClientRect(), x = palco.getBoundingClientRect().left + 244 + d.x + LD / 2;
        return b.left <= x && b.right >= x && (di !== null ? b.top > palco.getBoundingClientRect().top + 208 + CAB + CORPO - 4 : b.bottom < palco.getBoundingClientRect().top + 208 + CAB + 2);
      });
      if (alvo) { const b = alvo.getBoundingClientRect(); mostraDica(alvo, b.left + b.width / 2, b.top + 18); }
    }, 300);
  }

  // ---------- conferência (notas do protótipo) ----------
  const conf = document.getElementById('conferencia');
  if (conf) {
    const lin = EXEMPLOS.map(([t, n]) => {
      const k = (n - R0) / 7;
      const somaV = (v) => OC.filter((o) => (o.vis === v || o.vis === 'A') && o.dn >= n && o.dn <= n + 6).reduce((a, o) => a + o.hh, 0);
      const salvo = estado.modo; estado.modo = 'proposta';
      const capP = [0, 1, 2, 3, 4, 5].reduce((a, i) => a + capDia(n + i), 0);
      estado.modo = salvo;
      return `<tr><td>${t}</td><td>${dCurta(n)} a ${dCurta(n + 5)}</td><td class="n">${fmt(somaV('I'))}</td><td class="n">${fmt(somaV('P'))}</td><td class="n">35</td><td class="n">${fmt(capP)}</td><td>${FERIADOS.LISTA.filter((f) => dn(f.d) >= n && dn(f.d) <= n + 5).map((f) => `${dCurta(dn(f.d))} ${f.nome}`).join('; ') || '—'}</td></tr>`;
    }).join('');
    conf.innerHTML = '<table><thead><tr><th>Exemplo</th><th>Dias</th><th class="n">HH Ideal</th><th class="n">HH Planejado</th><th class="n">Capacidade hoje</th><th class="n">Capacidade com feriados</th><th>Feriados e pontes (calendário)</th></tr></thead><tbody>' + lin + '</tbody></table>';
  }
})();
