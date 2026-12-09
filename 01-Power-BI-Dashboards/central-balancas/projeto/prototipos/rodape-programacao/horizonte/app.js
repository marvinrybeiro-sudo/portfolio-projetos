/* Protótipo da página Horizonte de Atividades com a dualidade "Ideal × Planejado" (Central de Balanças), 23/11/2026.
   Fonte: eAM (Quasar CS-CALIB, 95 atividades; WOs do Orbit). Regras dadas pelo usuário (23/11/2026):
   Grade da Quasar = último serviço + k × Intervalo (k ≥ 1). A Quasar ainda não traz o último serviço (nenhuma WO concluída):
   ele é ESTIMADO como Próxima Execução − Intervalo, o que dá Próxima + k × Intervalo, k ≥ 0. Quando a Quasar trouxer a data real, ela vale.
   Ideal     = a grade da Quasar. A WO nunca recalcula a grade.
   Planejado = as WOs do eAM como estão (data Sched e HH da WO) + a parte da grade que cai DEPOIS da última Sched de cada atividade,
               em tom esmaecido e rotulada "a lançar" (comparação só por data, sem casamento; PROPOSTA a confirmar pelo usuário).
               WO cancelada no meio da série deixa buraco: alerta, não correção.
   Capacidade = 35 HH/semana (1 técnico × 7 h seg–sex). O atendimento semanal são 7 HH/semana (Quasar), Diretoria e Área REFINARIA:
   nada é preenchido até 35; o protótipo mostra a FOLGA (capacidade − demanda) para o usuário decidir quais WOs editar.
   Regras de 23/11/2026 (2ª rodada): cobertura de WO = MIN(1, HH com WO ÷ previsto); data esperada da WO = Próxima Execução + (Cycle Id − 1) × Intervalo,
   e (regra por DATA, 3ª rodada de 23/11/2026) WO aberta é "reagendada" quando a Sched não cai numa data da grade da PRÓPRIA atividade
   (grade = último serviço estimado + k × Intervalo; fora se (Sched − último) < Intervalo ou MOD(Sched − último, Intervalo) ≠ 0): alerta, nada é corrigido.
   "Atrasada" (coluna própria à esquerda do gráfico e linha no resumo, fora das semanas e da demanda, conta uma vez): no Planejado, WO aberta com Sched antes de hoje
   OU Próxima Execução da Quasar vencida sem WO; no Ideal, só a Próxima Execução da Quasar vencida (a WO não entra). A coluna só aparece com N > 0. */
(function () {
  'use strict';
  const D = window.DADOS;
  const Q = new URLSearchParams(location.search);
  // protótipo dicas-wo (02/12/2026): ?modo=atual = lista e dicas como estão no PBIP (400 px; dica da linha = simulacao-lista.json de hoje);
  // padrão = proposta: lista com 420 px e o departamento dono da WO em cinza ao lado do selo (proposta depto-wo de 01/12),
  // dica rica por linha (window.DicaWO.proposta, ../dica.js) e, no gráfico, a dica do segmento sem jargão ("plano do eAM").
  // protótipo rodape-programacao (03/12/2026): as dicas e a lista de 02/12 já estão geradas (PROPOSTA fixa);
  // FER = proposta de hoje: capacidade com feriados e pontes do calendário EMPRESAX (Dim_Feriado). ?modo=atual = spec de hoje (35/semana).
  const PROPOSTA = true;
  const FER = Q.get('modo') !== 'atual';
  const DURACAO = 600;
  const SEM_ANIMACAO = Q.get('sem_anim') === '1' || window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---------- tokens do design system EMPRESAX ----------
  const C = {
    azul: '#0057A5', titulo: '#123E60', texto: '#163247', sec: '#566978', borda: '#E3EBF0', bordaAzul: '#C5D8EA',
    bloco: '#E6EFF8', pagina: '#F3F7F9', grade: '#EEF2F5',
    vencida: '#D84A52', vencidaTexto: '#B83740', emDia: '#239874', emDiaTexto: '#17694F', atencaoTexto: '#8A5A00',
  };
  // Periodicidade = sequencial azul (serie-seq-1…4). Ordem de empilhar: 336 (base, mais escuro) › 168 › 84 › 7 (topo, mais claro).
  // "linha" = contorno (a série clara #A9C6E8 tem 1,76:1 sobre branco: o contorno #5590CC, 3,36:1, garante o limite do elemento).
  const PER = {
    336: { cor: '#092340', linha: '#092340', nome: 'Anual', curto: '336 d' },
    168: { cor: '#0057A5', linha: '#0057A5', nome: 'Semestral', curto: '168 d' },
    84: { cor: '#5590CC', linha: '#5590CC', nome: 'Trimestral', curto: '84 d' },
    7: { cor: '#A9C6E8', linha: '#5590CC', nome: 'Semanal', curto: '7 d' },
  };
  const ORDEM = [336, 168, 84, 7];
  const OPAC_SIM = 0.42;     // ocorrência "a lançar" (grade da Quasar sem WO): mesmo tom, esmaecido, com contorno tracejado

  // ---------- utilidades ----------
  const ease = (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
  const fmt = (v) => new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 }).format(v);
  const int = (v) => new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 }).format(Math.round(v));
  const sinal = (v) => (Math.round(v) > 0 ? '+' : Math.round(v) < 0 ? '−' : '') + int(Math.abs(v));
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
    return { ano, sem, rotulo: 'S' + f2(sem) };
  }
  const regua = document.createElement('canvas').getContext('2d');
  const largura = (texto, tam, negrito) => { regua.font = `${negrito ? 'bold ' : ''}${tam}px Arial`; return regua.measureText(texto).width; };
  function corta(texto, limite, tam, negrito) {
    if (largura(texto, tam, negrito) <= limite) return texto;
    let t = texto;
    while (t.length && largura(t + '…', tam, negrito) > limite) t = t.slice(0, -1);
    return t + '…';
  }
  function txt(x, y, texto, tam, cor, o = {}) {
    const t = o.limite ? corta(texto, o.limite, tam, o.negrito) : texto;
    return `<text x="${x}" y="${y}" font-size="${tam}" fill="${cor}"${o.negrito ? ' font-weight="bold"' : ''}`
      + `${o.alinha ? ` text-anchor="${o.alinha}"` : ''}${o.base ? ` dominant-baseline="${o.base}"` : ''}`
      + `${o.op !== undefined ? ` opacity="${o.op}"` : ''}${o.dica ? ` data-dica="${esc(o.dica)}" class="ajuda"` : ''}`
      + `>${esc(t)}</text>`;
  }

  // ---------- dados ----------
  const R0 = dn(D.referencia), NMAX = D.semanasMax, FIM = R0 + 7 * NMAX;
  const HOJE = dn(D.hoje || D.referencia);                 // [Data de Referência]; R0 = segunda-feira da semana dela
  const COBRE_CANC = D.cobreCancel || {};                  // regra da WO cancelada (6n): a cancelada também cobre a data da grade
  const ATIV = D.atividades;
  const GRADE = ATIV.map((a) => D.grade[a.id].map(dn));
  ATIV.forEach((a) => { a.proxDn = dn(a.prox); });
  let WOS_BASE = D.wos.map((w) => ({ no: w.no, a: w.a, dn: dn(w.data), hh: w.hh, status: w.status, ciclo: w.ciclo, dep: w.dep || '', ini: w.ini, fim: w.fim, fimData: w.fimData }));
  // exemplo FICTÍCIO (?proxvencida=1): uma balança sem WO com a Próxima Execução da Quasar já vencida (nos dados fictícios: 0)
  if (Q.get('proxvencida')) {
    const cand = ATIV.filter((a) => a.tipo === 'balanca' && a.per === 168 && a.hh === 7);
    const alvo = cand.find((a) => !WOS_BASE.some((w) => w.a === a.id)) || cand[0];
    WOS_BASE = WOS_BASE.filter((w) => w.a !== alvo.id);
    alvo.proxDn = R0 - 4;
    GRADE[alvo.id] = []; for (let g = alvo.proxDn; g < FIM; g += alvo.per) GRADE[alvo.id].push(g);
  }
  const esperada = (w) => ATIV[w.a].proxDn + (w.ciclo - 1) * ATIV[w.a].per;   // data esperada do ciclo: só para saber até onde a série já está coberta por WO
  // regra de reagendada (por DATA): fora da grade da própria atividade; último serviço estimado = Próxima − Intervalo
  const foraDaGrade = (a, d) => { const s = d - (a.proxDn - a.per); return s < a.per || s % a.per !== 0; };
  const dataGrade = (a, d) => a.proxDn + Math.max(0, Math.ceil((d - a.proxDn) / a.per - 0.5)) * a.per;   // data da grade mais próxima (empate: a anterior)
  const wk = (n) => Math.floor((n - R0) / 7);
  const SEMANAL = ATIV.find((a) => a.tipo === 'semanal');
  const TIPO = { balanca: 'Balança', rota: 'Rota de pesos', semanal: 'Atendimento semanal' };

  // ocorrências por modo (no modelo: consulta Power Query; aqui, o mesmo cálculo). origem: grade (Ideal) · wo · sim = "a lançar"
  // atrasP / atrasI = atrasadas do Planejado / do Ideal (fora das semanas e da demanda; contam uma vez):
  //   WO aberta com Sched antes da referência (só Planejado) · Próxima Execução da Quasar vencida sem WO (Planejado) ou vencida (Ideal)
  function monta(wos) {
    const porA = ATIV.map(() => []);
    wos.forEach((w) => porA[w.a].push(w));
    porA.forEach((l) => l.sort((x, y) => x.dn - y.dn));
    const ideal = [], plan = [], atrasP = [], atrasI = [];
    const al = { semWO: [], hhDiv: [], buracos: [], reagend: [] };
    const ate = {}, cobre = {};
    ATIV.forEach((a) => {
      const ws = porA[a.id];
      GRADE[a.id].filter((g) => g >= HOJE).forEach((g) => ideal.push({ a, dn: g, k: wk(g), hh: a.hh, origem: 'grade' }));
      if (a.proxDn < HOJE) {                  // Próxima Execução da Quasar vencida: atrasada uma vez; no Planejado só se não houver WO do 1º ciclo
        const o = { a, dn: a.proxDn, k: -1, hh: a.hh, origem: 'grade', atrasada: true, semWO: true };
        atrasI.push(o);
        if (!ws.some((w) => w.ciclo === 1)) atrasP.push(o);
      }
      if (!ws.length) {                     // sem WO: o Planejado cai na grade da Quasar e avisa
        al.semWO.push(a);
        GRADE[a.id].filter((g) => g >= HOJE && !(COBRE_CANC[a.id] && g <= dn(COBRE_CANC[a.id]))).forEach((g) => plan.push({ a, dn: g, k: wk(g), hh: a.hh, origem: 'sim', semWO: true }));
        return;
      }
      ate[a.id] = ws[ws.length - 1].dn;                                   // última Sched (informativo)
      cobre[a.id] = Math.max(...ws.map((w) => Math.max(w.dn, esperada(w))), COBRE_CANC[a.id] ? dn(COBRE_CANC[a.id]) : -Infinity);   // até aqui a série já está coberta por WO
      ws.forEach((w) => {
        const o = { a, dn: w.dn, k: wk(w.dn), hh: w.hh, origem: 'wo', wo: w };
        o.esperada = dataGrade(a, w.dn); o.desvio = foraDaGrade(a, w.dn) ? w.dn - o.esperada : 0;   // desvio ≠ 0 ⇔ WO reagendada
        if (w.dn < HOJE) { o.atrasada = true; atrasP.push(o); } else plan.push(o);
        if (o.desvio !== 0) al.reagend.push({ a, w, esperada: o.esperada, desvio: o.desvio });
        if (Math.abs(w.hh - a.hh) > 1e-9) al.hhDiv.push({ a, w });
      });
      const porCiclo = [...ws].sort((x, y) => x.ciclo - y.ciclo);          // buraco = ciclo(s) que faltam na série
      porCiclo.forEach((w, i) => {
        if (i > 0 && w.ciclo - porCiclo[i - 1].ciclo > 1) al.buracos.push({ a, de: porCiclo[i - 1].dn, ate: w.dn, faltam: w.ciclo - porCiclo[i - 1].ciclo - 1 });
      });
      GRADE[a.id].filter((g) => g > cobre[a.id] && g >= HOJE).forEach((g) => plan.push({ a, dn: g, k: wk(g), hh: a.hh, origem: 'sim' }));   // só por data
    });
    const ord = (x, y) => x.dn - y.dn || x.a.tag.localeCompare(y.a.tag);
    atrasP.sort(ord); atrasI.sort(ord);
    return { ideal, plan, atrasP, atrasI, al, ate, cobre };
  }
  // exemplo FICTÍCIO (opção das notas): mostra como o Planejado reage quando alguém mexe nas WOs
  function exemplo(base) {
    const w = base.map((x) => ({ ...x }));
    const mexida = new Set();
    const m0 = monta(w), soma = new Map();
    m0.plan.forEach((o) => soma.set(o.k, (soma.get(o.k) || 0) + o.hh));
    const kPico = [...soma.entries()].filter(([k]) => k >= 4).sort((a, b) => b[1] - a[1] || a[0] - b[0])[0][0];
    const ultimas = new Map();
    w.forEach((x) => { ultimas.set(x.a, Math.max(ultimas.get(x.a) || 0, x.dn)); });
    const cand = w.filter((x) => ATIV[x.a].tipo !== 'semanal' && x.hh >= 7 && x.dn < ultimas.get(x.a) && wk(x.dn) >= 2 && wk(x.dn) < kPico)
      .sort((p, q) => p.dn - q.dn).slice(0, 3);
    cand.forEach((x) => { x.dn = R0 + 7 * kPico + 2; mexida.add(x); });       // 3 WOs puxadas para a mesma quarta-feira (reagendadas)
    const sem = w.filter((x) => x.a === SEMANAL.id).sort((p, q) => p.dn - q.dn);
    const iBur = w.indexOf(sem[2]); if (iBur >= 0) w.splice(iBur, 1);          // WO cancelada no meio da série semanal (ciclo 3)
    const rota = ATIV.find((a) => a.tipo === 'rota' && w.some((x) => x.a === a.id));
    for (let i = w.length - 1; i >= 0; i--) if (w[i].a === rota.id) w.splice(i, 1);   // uma rota sem nenhuma WO
    const b84 = ATIV.find((a) => a.tipo === 'balanca' && a.per === 84 && a.hh === 7 && w.some((x) => x.a === a.id));
    const wb84 = w.find((x) => x.a === b84.id); wb84.hh = 10.5; mexida.add(wb84);   // WO com HH diferente da Quasar
    // WOs abertas com Sched antes de hoje (atrasadas): o 1º ciclo de atividades variadas, em dias úteis anteriores à referência
    const natr = Math.max(0, Math.min(14, Number(Q.get('natr')) || 6));
    const prefer = [['balanca', 168, 7], ['balanca', 84, 7], ['rota', 336, 7], ['balanca', 168, 7], ['rota', 168, 3.5], ['balanca', 336, 1],
      ['balanca', 84, 7], ['rota', 336, 7], ['balanca', 168, 7], ['balanca', 84, 7], ['rota', 336, 7], ['balanca', 168, 7], ['balanca', 84, 7], ['rota', 336, 7]];
    let dia = R0;
    const diaUtilAnterior = () => { do { dia -= 1; } while (wd(dia) === 0 || wd(dia) === 6); return dia; };
    for (let i = 0; i < natr; i++) {
      const [tp, per, hh] = prefer[i];
      const x = w.find((y) => !mexida.has(y) && y.ciclo === 1 && ATIV[y.a].tipo === tp && ATIV[y.a].per === per && y.hh === hh);
      if (!x) continue;
      diaUtilAnterior(); if (i % 2) diaUtilAnterior();
      x.dn = dia; mexida.add(x);
    }
    return w;
  }

  // ---------- estado ----------
  const estado = {
    visao: Q.get('visao') === 'ideal' ? 'ideal' : 'planejado', semanas: 12, tecnicos: 1, horasUteis: 7, horasSabado: 0,
    de: null, ate: null, diretorias: new Set(), areas: new Set(), semanaSel: null, demo: false, rolagem: 0, inicio: 0,
  };
  let MODELO = monta(WOS_BASE);
  const passa = (a) => (!estado.diretorias.size || estado.diretorias.has(a.dir)) && (!estado.areas.size || estado.areas.has(a.area));
  const capNom = (n) => estado.tecnicos * (wd(n) === 6 ? estado.horasSabado : wd(n) === 0 ? 0 : estado.horasUteis);
  const isoDia = (n) => `${dt(n).getUTCFullYear()}-${f2(dt(n).getUTCMonth() + 1)}-${f2(dt(n).getUTCDate())}`;
  const feriado = (n) => (FER ? FERIADOS.porData.get(isoDia(n)) || null : null);
  const capDia = (n) => { const f = feriado(n); return capNom(n) * (f ? f.fator : 1); };
  const capSemana = () => estado.tecnicos * (5 * estado.horasUteis + estado.horasSabado);
  // janela em dias, como o modelo: [Início da Análise] = hoje (ou início do período, nunca antes de hoje) até hoje + 7N − 1 (ou fim do período);
  // as barras são semanas ISO, a 1ª e a última podem ser parciais (capacidade só dos dias dentro da janela)
  function janela() {
    let dIni = HOJE, dFim = HOJE + 7 * estado.semanas - 1;
    if (estado.de !== null || estado.ate !== null) {
      dIni = Math.max(HOJE, estado.de !== null ? estado.de : HOJE);
      dFim = Math.min(FIM - 1, Math.max(dIni, estado.ate !== null ? estado.ate : FIM - 1));
    }
    return { k0: wk(dIni), k1: Math.min(NMAX - 1, wk(dFim)), dIni, dFim };
  }

  function calcula() {
    const { k0, k1, dIni, dFim } = janela(), n = k1 - k0 + 1, cap = capSemana();
    const ocs = (estado.visao === 'ideal' ? MODELO.ideal : MODELO.plan).filter((o) => o.dn >= dIni && o.dn <= dFim && passa(o.a));
    const semanas = [];
    for (let k = k0; k <= k1; k++) {
      const inicio = R0 + 7 * k;
      // Atual (spec de hoje): 35 por semana, fixo. Proposta: soma da capacidade de cada dia da semana dentro da janela (× fator do feriado)
      let capS = cap, capN = cap; const fer = [];
      if (FER) {
        capS = 0; capN = 0;
        for (let d = Math.max(inicio, dIni); d <= Math.min(inicio + 6, dFim); d++) {
          capS += capDia(d); capN += capNom(d);
          const f = feriado(d); if (f) fer.push({ d, f });
        }
      }
      semanas.push(Object.assign({ k, i: k - k0, inicio, total: 0, cap: capS, capN, fer, partes: {}, ocs: [] }, isoSemana(inicio)));
    }
    const porK = new Map(semanas.map((s) => [s.k, s]));
    for (const o of ocs) {
      const s = porK.get(o.k);
      const p = (s.partes[o.a.per] = s.partes[o.a.per] || { wo: 0, sim: 0 });
      p[o.origem === 'sim' ? 'sim' : 'wo'] += o.hh;
      s.total += o.hh; s.ocs.push(o);
    }
    semanas.forEach((s) => { s.folga = s.cap - s.total; s.acima = s.total > s.cap + 1e-9; });
    const acima = semanas.filter((s) => s.acima);
    const maior = acima.reduce((m, s) => (!m || s.total - s.cap > m.total - m.cap ? s : m), null);
    const pico = semanas.reduce((m, s) => (!m || s.total > m.total ? s : m), null);
    const demanda = semanas.reduce((t, s) => t + s.total, 0);
    const capacidade = semanas.reduce((t, s) => t + s.cap, 0), capacidadeNom = semanas.reduce((t, s) => t + s.capN, 0);
    const ferJan = semanas.flatMap((s) => s.fer);
    // atrasadas (os dois modos): estoque de hoje, não depende do horizonte nem do período; fora da demanda das semanas
    const atr = (estado.visao === 'planejado' ? MODELO.atrasP : MODELO.atrasI).filter((o) => passa(o.a));
    const partesAtr = {};
    atr.forEach((o) => { const q = (partesAtr[o.a.per] = partesAtr[o.a.per] || { wo: 0, sim: 0 }); q.wo += o.hh; });
    const hhAtr = atr.reduce((t, o) => t + o.hh, 0);
    // cobertura de WO = MIN(1, HH das WOs na janela ÷ HH previstos pela grade na janela) (igual ao modelo: o previsto é a grade inteira da janela;
    // por isso a cobertura cai quando uma WO vira atrasada, já que ela sai da janela)
    const previsto = MODELO.ideal.filter((o) => o.dn >= dIni && o.dn <= dFim && passa(o.a)).reduce((t, o) => t + o.hh, 0);
    const hhWO = MODELO.plan.filter((o) => o.origem === 'wo' && o.dn >= dIni && o.dn <= dFim && passa(o.a)).reduce((t, o) => t + o.hh, 0);
    const comWO = MODELO.plan.filter((o) => o.origem === 'wo' && passa(o.a));
    const datas = ATIV.filter((a) => passa(a) && MODELO.ate[a.id]).map((a) => MODELO.ate[a.id]);
    const al = {
      semWO: MODELO.al.semWO.filter(passa), hhDiv: MODELO.al.hhDiv.filter((x) => passa(x.a)), buracos: MODELO.al.buracos.filter((x) => passa(x.a)),
      reagend: MODELO.al.reagend.filter((x) => passa(x.a)),
    };
    const planoIni = Math.min(...ATIV.map((a) => GRADE[a.id][0]));
    return { k0, k1, n, cap, ocs, semanas, acima, maior, pico, demanda, capacidade, capacidadeNom, ferJan, previsto, hhWO, cobertura: previsto ? Math.min(1, hhWO / previsto) : 0, atr, partesAtr, hhAtr,
      woMin: datas.length ? Math.min(...datas) : null, woMax: datas.length ? Math.max(...datas) : null, nWO: comWO.length, al, planoIni,
      ini: dIni, fim: dFim };
  }

  // ---------- peças de desenho ----------
  // segmento empilhado: WO / Ideal = sólido; a lançar = mesmo tom claro + contorno tracejado
  function segmento(per, origem, x, w, yTopo, yBase, extra) {
    const P = PER[per] || PER[84], h = Math.max(0, yBase - yTopo);
    if (h <= 0.2) return '';
    const sim = origem === 'sim';
    const fino = w < 9;
    const estilo = sim
      ? `fill="${P.cor}" fill-opacity="${OPAC_SIM}" stroke="${P.linha}" stroke-width="1.5" stroke-dasharray="${fino ? '3 2' : '4 3'}"`
      : `fill="${P.cor}" stroke="${per === 7 ? P.linha : '#FFFFFF'}" stroke-width="${per === 7 ? 1.5 : 1}"`;
    return `<rect x="${x}" y="${yTopo}" width="${w}" height="${h}" ${estilo} ${extra || ''}/>`;
  }
  function pilha(partes, x, w, y, p, extra, dicaSeg) {
    let acc = 0, s = '';
    for (const per of ORDEM) {
      const pp = partes[per];
      if (!pp) continue;
      for (const origem of ['wo', 'sim']) {
        const v = pp[origem];
        if (v > 0) { s += segmento(per, origem, x, w, y((acc + v) * p), y(acc * p), [extra, dicaSeg ? dicaSeg(per, origem, v) : ''].filter(Boolean).join(' ')); acc += v; }
      }
    }
    return s;
  }
  const textoPartes = (partes) => ORDEM.filter((p) => partes[p]).map((p) => {
    const q = partes[p], wo = q.wo, sm = q.sim;
    return `${PER[p].nome} (${PER[p].curto}): ${fmt(wo + sm)} HH` + (estado.visao === 'planejado' ? ` (WO ${fmt(wo)} · a lançar ${fmt(sm)})` : '');
  }).join('\n');

  // ---------- visual principal (simulacao.json): resumo + demanda × capacidade ----------
  const G = { W: 1120, H: 668, resumoA: 112, eixoL: 64, margemD: 124, atrW: 88 };
  G.painelY = G.resumoA + 12; G.painelA = G.H - G.painelY;
  G.plotX = G.eixoL; G.plotY = G.painelY + 112; G.plotW = G.W - G.eixoL - G.margemD; G.plotH = 352;
  const plural = (n, um, varios) => `${n} ${n === 1 ? um : varios}`;
  const lista8 = (itens, sep = '; ') => itens.slice(0, 7).join(sep) + (itens.length > 7 ? `${sep}… e mais ${itens.length - 7}` : '');
  // unidade das atrasadas: "WOs" quando todas são WO abertas; senão "ocorrências" (Próxima Execução da Quasar vencida sem WO)
  const nAtr = (l, longo) => (l.every((o) => o.origem === 'wo') ? plural(l.length, 'WO', 'WOs') : longo ? plural(l.length, 'ocorrência', 'ocorrências') : `${l.length} ocorr.`);
  const defAtr = () => (estado.visao === 'planejado'
    ? `WO aberta com Sched antes de ${dLonga(R0)}, ou Próxima Execução da Quasar já vencida sem WO`
    : `Próxima Execução da Quasar antes de ${dLonga(R0)} (a WO não entra no Ideal)`);
  const mais = (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v);

  function desenhaGrafico(c, entrada) {
    const pE = ease(entrada / DURACAO), n = c.semanas.length;
    const temAtr = c.atr.length > 0, atrW = temAtr ? G.atrW : 0;     // coluna "Atrasadas" à esquerda: só quando houver
    const px = G.plotX + atrW, pw = G.plotW - atrW, sx0 = px + 8;
    const banda = (pw - 8) / n, barraW = Math.max(3, Math.min(56, banda * 0.7));
    const passoRot = Math.max(1, Math.ceil(48 / banda));
    const maxV = Math.max(1, c.cap, ...c.semanas.map((s) => s.total));      // a escala é só das semanas: as atrasadas ficam fora dela
    const passoY = maxV > 60 ? 20 : 10;
    const yTopo = Math.ceil(maxV * 1.12 / passoY) * passoY;
    const y = (v) => G.plotY + G.plotH - (v / yTopo) * G.plotH;
    const plan = estado.visao === 'planejado', cabe = c.acima.length === 0, vazio = c.demanda === 0;
    const folgaTot = FER ? c.capacidade - c.demanda : Math.round(c.capacidade) - Math.round(c.demanda);
    const pR = ease(entrada / (DURACAO * 0.7));
    let s = `<rect x="0" y="0" width="${G.W}" height="${G.H}" fill="transparent" data-acao="limpar"/>`;

    // resumo: conclusão (3 linhas) + linha de atrasadas (só se houver) + 4 números
    const titulo = vazio ? 'Sem atividades no período' : cabe ? 'Cabe na capacidade' : `${c.acima.length} ${c.acima.length === 1 ? 'semana' : 'semanas'} acima da capacidade`;
    const linha2 = vazio ? 'O eAM só tem atividades a partir de ' + dLonga(c.planoIni)
      : cabe ? `Pico de ${fmt(c.pico.total)} HH na ${c.pico.rotulo} (limite ${fmt(c.pico.cap)})`
        : `Maior excesso: +${fmt(c.maior.total - c.maior.cap)} HH na ${c.maior.rotulo} (${dCurta(c.maior.inicio)})`;
    const linha3 = `${plan ? 'Planejado' : 'Ideal'} · ${dLonga(c.ini)} a ${dLonga(c.fim)}`;
    const dica3 = plan ? 'Planejado: WOs do eAM + o que falta lançar (grade da Quasar depois da última WO).' : 'Ideal: grade da Quasar, sem olhar as WOs.';
    s += `<g opacity="${pR}" transform="translate(0 ${(1 - pR) * 10})">`
      + `<rect x="0.5" y="0.5" width="${G.W - 1}" height="${G.resumoA - 1}" rx="6" fill="#FFFFFF" stroke="${C.borda}"/>`
      + `<circle cx="38" cy="36" r="14" fill="${vazio ? C.sec : cabe ? C.emDia : C.vencida}"/>`
      + txt(38, 37, vazio ? 'i' : cabe ? '✓' : '!', 16, '#FFFFFF', { negrito: true, alinha: 'middle', base: 'middle' })
      + txt(64, 42, titulo, 20, C.titulo, { negrito: true, limite: 316 })
      + txt(64, 64, linha2, 14, C.sec, { limite: 316 })
      + txt(64, 84, linha3, 14, C.sec, { limite: 316, dica: dica3 });
    if (temAtr) {
      const semAtr = c.cap > 0 ? c.hhAtr / c.cap : 0;
      s += txt(64, 103, `Atrasadas: ${nAtr(c.atr, true)} · ${fmt(c.hhAtr)} HH`, 14, C.vencidaTexto,
        { negrito: true, limite: 316, dica: `Atrasadas: ${defAtr()}: ${fmt(c.hhAtr)} HH ≈ ${fmt(Math.round(semAtr * 10) / 10)} semana(s) de capacidade.\nFicam fora das semanas e fora da demanda (não contam duas vezes). Não dependem do horizonte nem do período.` });
    }
    const sem0 = (v) => (vazio ? '—' : v);
    const numeros = [
      ['DEMANDA (HH)', sem0(FER ? fmt(Math.round(c.demanda * pR * 2) / 2) : int(c.demanda * pR)), vazio ? '' : `média ${fmt(c.demanda / c.n)} por semana`, C.texto,
        `Demanda: ${fmt(c.demanda)} HH em ${c.ocs.length} ocorrências, ${c.n} semana(s), de ${dLonga(c.ini)} a ${dLonga(c.fim)}.\nInclui o atendimento semanal (7 HH por semana, REFINARIA, como na Quasar).${temAtr ? '\nNão inclui as atrasadas (coluna e linha próprias).' : ''}`],
      FER ? ['CAPACIDADE (HH)', fmt(Math.round(c.capacidade * pR * 2) / 2), c.capacidadeNom > c.capacidade ? `−${fmt(c.capacidadeNom - c.capacidade)} de feriados` : `${fmt(c.cap)} por semana`, C.texto,
        `Capacidade: ${fmt(c.capacidade)} HH = ${fmt(c.capacidadeNom)} HH (${estado.tecnicos} × ${fmt(estado.horasUteis)} h seg–sex + ${fmt(estado.horasSabado)} h sáb)`
        + (c.ferJan.length ? ` − ${fmt(c.capacidadeNom - c.capacidade)} HH de feriados e pontes do calendário EMPRESAX:\n` + c.ferJan.map((x) => `${NOME_DIA[wd(x.d)]} ${dCurta(x.d)} ${x.f.nome}${x.f.fator ? ' (meio expediente)' : x.f.tipo === 'Ponte' ? ' (ponte)' : ''}`).join('\n') : ' · sem feriados nesta janela.')]
      : ['CAPACIDADE (HH)', int(c.capacidade * pR), `${fmt(c.cap)} por semana`, C.texto,
        `Capacidade: ${fmt(c.capacidade)} HH (${estado.tecnicos} × ${fmt(estado.horasUteis)} h seg–sex + ${fmt(estado.horasSabado)} h sáb por semana; sem feriados).`],
      ['FOLGA (HH)', sem0(FER ? (folgaTot > 0 ? '+' : folgaTot < 0 ? '−' : '') + fmt(Math.round(Math.abs(folgaTot) * pR * 2) / 2) : sinal(folgaTot * pR)), vazio ? '' : folgaTot >= 0 ? 'livre até a capacidade' : 'acima da capacidade', folgaTot >= 0 ? C.emDiaTexto : C.vencidaTexto,
        `Folga = capacidade − demanda: ${fmt(c.capacidade - c.demanda)} HH${FER ? ' (capacidade já sem feriados e pontes)' : ''}.\nÉ o que o usuário usa para decidir quais WOs editar no eAM. Nada é preenchido nem sugerido.`],
      ['COBERTURA DE WO', `${Math.round(c.cobertura * 100 * pR)}%`, `${fmt(Math.min(c.hhWO, c.previsto))} de ${fmt(c.previsto)} HH`, C.texto,
        `WOs do eAM cobrem ${fmt(c.hhWO)} de ${fmt(c.previsto)} HH previstos pela grade da Quasar nesta janela.\nLimitada a 100% (MIN(1, HH com WO ÷ previsto)).\nO resto ainda precisa de WO (o Cut Off do formulário é por atividade).`],
    ];
    const x0n = 400, ln = (G.W - x0n - 16) / 4;
    numeros.forEach(([rot, val, sub, cor, dica], i) => {
      const x = x0n + i * ln;
      s += `<line x1="${x}" x2="${x}" y1="20" y2="${G.resumoA - 20}" stroke="${C.borda}"/>`
        + txt(x + 20, 34, rot, 14, C.titulo, { negrito: true })
        + txt(x + 20, 78, val, 40, vazio && i !== 1 ? C.sec : cor, { negrito: true })
        + txt(x + 20, 98, sub, 14, C.sec, { limite: ln - 24, dica });
    });
    s += '</g>';

    // painel do gráfico: título, subtítulo e legenda
    s += `<g opacity="${pE}"><rect x="0.5" y="${G.painelY + 0.5}" width="${G.W - 1}" height="${G.painelA - 1}" rx="6" fill="#FFFFFF" stroke="${C.borda}"/>`
      + txt(20, G.painelY + 32, 'Demanda × capacidade por semana', 20, C.titulo, { negrito: true })
      + txt(20, G.painelY + 58, 'HH por periodicidade · clique numa semana para ver o resumo', 14, C.sec, { limite: 400 });
    let lx = 20;
    const ly = G.painelY + 84;
    const chip = (rotulo, amostra, dica) => {
      const w = 22 + largura(rotulo, 14);
      const r = amostra(lx, ly) + txt(lx + 22, ly + 12, rotulo, 14, C.texto, { dica });
      lx += w + 18;
      return r;
    };
    ORDEM.forEach((per) => {
      const P = PER[per];
      s += chip(`${P.nome} · ${P.curto}`, (x, yy) => `<rect x="${x}" y="${yy}" width="14" height="14" fill="${P.cor}" stroke="${P.linha}" stroke-width="1.5"/>`,
        per === 7 ? 'Atendimento semanal (administrativo, REFINARIA): 7 HH por semana, como na Quasar. Não é preenchido até a capacidade.' : null);
    });
    lx += 8;
    if (plan) {
      s += chip('WO do eAM', (x, yy) => `<rect x="${x}" y="${yy}" width="14" height="14" fill="${C.azul}"/>`);
      s += chip('A lançar (sem WO)', (x, yy) => `<rect x="${x}" y="${yy}" width="14" height="14" fill="${C.azul}" fill-opacity="${OPAC_SIM}" stroke="${C.azul}" stroke-width="1.5" stroke-dasharray="3 2"/>`,
        'Parte da grade da Quasar que cai depois da última WO da atividade (a data esperada do ciclo também conta): ainda sem WO. Comparação só por data.');
    }
    s += chip('Folga até a capacidade', (x, yy) => `<rect x="${x}" y="${yy}" width="14" height="14" fill="#FFFFFF" stroke="${C.bordaAzul}" stroke-width="1.5"/>`);
    for (let v = 0; v <= yTopo + passoY / 2; v += passoY) {
      s += `<line x1="${G.plotX}" x2="${G.plotX + G.plotW}" y1="${y(v)}" y2="${y(v)}" stroke="${v === 0 ? C.bordaAzul : C.grade}"/>`
        + txt(G.plotX - 10, y(v) + 5, fmt(v), 14, C.sec, { alinha: 'end' });
    }
    s += '</g>';

    // coluna "Atrasadas" (estoque de hoje): fora da escala semanal; se passar do topo, é cortada com marca de quebra
    const algumaSel = estado.semanaSel !== null;
    if (temAtr) {
      const x = G.plotX + 4, w = G.atrW - 12, cx = x + w / 2, bw = 44, sel = estado.semanaSel === 'atr';
      const p = ease(entrada / DURACAO), op = algumaSel && !sel ? 0.45 : 1;
      const yCap = G.plotY + 28, ya = (v) => Math.max(yCap, y(v));
      const estoura = y(c.hhAtr) < yCap;
      const porPer = ORDEM.filter((q) => c.partesAtr[q]).map((q) => `${PER[q].nome} (${PER[q].curto}): ${fmt(c.partesAtr[q].wo)} HH`).join('\n');
      const dicaA = `Atrasadas: ${nAtr(c.atr, true)}\n${defAtr()}\n${fmt(c.hhAtr)} HH ≈ ${fmt(Math.round(c.hhAtr / (c.cap || 1) * 10) / 10)} semana(s) de capacidade\n${porPer}\n`
        + `Fora da escala das semanas e da demanda.${estoura ? '\nA coluna está cortada: o valor real é o do rótulo.' : ''}\n${sel ? 'Clique de novo para limpar.' : 'Clique para ver as atrasadas na lista.'}`;
      s += `<line x1="${G.plotX + G.atrW - 3}" x2="${G.plotX + G.atrW - 3}" y1="${G.plotY}" y2="${G.plotY + G.plotH}" stroke="${C.bordaAzul}" stroke-width="1.5" stroke-dasharray="3 3" opacity="${pE}"/>`
        + `<rect x="${x}" y="${G.plotY}" width="${w}" height="${G.plotH}" rx="2" class="clicavel alvo" fill="${sel ? C.bloco : 'transparent'}" stroke="${sel ? C.azul : 'transparent'}" stroke-width="1.5" data-acao="semana" data-k="atr" data-dica="${esc(dicaA)}"/>`
        + `<g class="clicavel" data-acao="semana" data-k="atr" data-dica="${esc(dicaA)}" opacity="${op}">${pilha(c.partesAtr, cx - bw / 2, bw, ya, p)}`;
      if (estoura && p > 0.98) {                                                // marca de quebra: faixa branca inclinada entre duas linhas
        const yb = yCap + 14, x1 = cx - bw / 2 - 5, x2 = cx + bw / 2 + 5;
        s += `<polygon points="${x1},${yb + 4} ${x2},${yb - 4} ${x2},${yb + 3} ${x1},${yb + 11}" fill="#FFFFFF"/>`
          + `<line x1="${x1}" y1="${yb + 4}" x2="${x2}" y2="${yb - 4}" stroke="${C.sec}" stroke-width="1.5"/><line x1="${x1}" y1="${yb + 11}" x2="${x2}" y2="${yb + 3}" stroke="${C.sec}" stroke-width="1.5"/>`;
      }
      s += `</g>` + txt(cx, ya(c.hhAtr * p) - 8, `${fmt(c.hhAtr)} HH`, 14, C.vencidaTexto, { negrito: true, alinha: 'middle', op: p })
        + txt(cx, G.plotY + G.plotH + 22, 'Atrasadas', 14, C.vencidaTexto, { negrito: true, alinha: 'middle', op: pE })
        + txt(cx, G.plotY + G.plotH + 40, nAtr(c.atr), 14, C.sec, { alinha: 'middle', op: pE });
    }

    // semanas: alvo clicável, folga (fantasma até a capacidade), pilha por periodicidade, excesso
    for (const sm of c.semanas) {
      const x = sx0 + sm.i * banda, bx = x + (banda - barraW) / 2;
      const sel = estado.semanaSel === sm.k;
      const p = ease((entrada - Math.min(sm.i, 30) * 15) / DURACAO);
      const op = algumaSel && !sel ? 0.45 : 1;
      const cab = `${sm.ano}-${sm.rotulo} (${dCurta(sm.inicio)} a ${dCurta(sm.inicio + 6)})`;
      const fl = sm.total === 0 ? 'Sem atividades nesta semana (o eAM só tem atividades a partir de ' + dLonga(c.planoIni) + ')'
        : sm.acima ? `ACIMA da capacidade: ${fmt(sm.total)} de ${fmt(sm.cap)} HH (+${fmt(sm.total - sm.cap)})`
          : `${fmt(sm.total)} de ${fmt(sm.cap)} HH · folga de ${fmt(sm.folga)} HH`;
      const fl2 = sm.fer.length ? `Capacidade ${fmt(sm.cap)} de ${fmt(sm.capN)} HH: ` + sm.fer.map((x) => `${NOME_DIA[wd(x.d)]} ${dCurta(x.d)} ${x.f.nome}${x.f.fator ? ' (meio expediente)' : x.f.tipo === 'Ponte' ? ' (ponte)' : ''}`).join(' · ')
        : FER && sm.capN < capSemana() ? `Capacidade ${fmt(sm.cap)} HH (semana parcial: só os dias dentro do horizonte)` : '';
      const dica = `${cab}\n${fl}\n${fl2}\n${textoPartes(sm.partes)}\n${sel ? 'Clique de novo para limpar.' : 'Clique para ver o resumo da semana.'}`.replace(/\n\n/g, '\n');
      s += `<rect x="${x}" y="${G.plotY}" width="${banda}" height="${G.plotH}" rx="2" class="clicavel alvo"`
        + ` fill="${sel ? C.bloco : 'transparent'}" stroke="${sel ? C.azul : 'transparent'}" stroke-width="1.5"`
        + ` data-acao="semana" data-k="${sm.k}" data-dica="${esc(dica)}"/>`;
      const alvo = `class="clicavel" data-acao="semana" data-k="${sm.k}" data-dica="${esc(dica)}" opacity="${op}"`;
      if (sm.total > 0 && !sm.acima) {                      // folga: o espaço livre até a capacidade
        const yt = y(sm.cap * p), yb = y(sm.total * p);
        s += `<rect x="${bx}" y="${yt}" width="${barraW}" height="${Math.max(0, yb - yt)}" fill="#FFFFFF" fill-opacity="0.01" stroke="${C.bordaAzul}" stroke-width="1.5" ${alvo}/>`;
        if (banda >= 34 && yb - yt >= 20) s += txt(x + banda / 2, yt + 16, fmt(sm.folga), 14, C.sec, { alinha: 'middle', op: p });
      }
      // dica do segmento = a do simulacao.json (Semana, Periodicidade, HH, Origem, Filtro); a proposta só troca o jargão
      const dicaSeg = (per, origem, v) => `data-dica="${DicaWO.attr({
        'Semana': `${sm.rotulo} (${dCurta(sm.inicio)} a ${dCurta(sm.inicio + 6)})`,
        'Periodicidade': `${PER[per].nome} · ${PER[per].curto}`,
        'HH': `${fmt(v)} HH`,
        'Origem': plan ? (origem === 'sim' ? 'a lançar (sem WO)' : 'WO do eAM') : (PROPOSTA ? 'plano do eAM' : 'grade da Quasar'),
        'Filtro': sel ? 'clique de novo para limpar' : 'clique para ver o resumo da semana',
      })}"`;
      s += `<g ${alvo}>${pilha(sm.partes, bx, barraW, y, p, null, dicaSeg)}</g>`;
      if (sm.acima) s += txt(x + banda / 2, y(sm.total * p) - 8, `▲ +${fmt(sm.total - sm.cap)}`, 14, C.vencidaTexto, { negrito: true, alinha: 'middle', op: p });
      if (sm.i % passoRot === 0) {
        s += txt(x + banda / 2, G.plotY + G.plotH + 22, sm.rotulo, 14, sm.acima ? C.vencidaTexto : sel ? C.azul : C.texto, { negrito: true, alinha: 'middle', op: pE })
          + txt(x + banda / 2, G.plotY + G.plotH + 40, dCurta(sm.inicio), 14, C.sec, { alinha: 'middle', op: pE });
      }
    }
    // linha de capacidade (só sobre as semanas)
    if (!FER) {
      const yC = y(c.cap);
      s += `<g opacity="${pE}"><line x1="${px}" x2="${G.plotX + G.plotW}" y1="${yC}" y2="${yC}" stroke="${C.titulo}" stroke-width="2" stroke-dasharray="6 4"/>`
        + txt(G.plotX + G.plotW + 10, yC - 2, 'Capacidade', 14, C.titulo, { negrito: true })
        + txt(G.plotX + G.plotW + 10, yC + 16, `${fmt(c.cap)} HH/sem.`, 14, C.titulo) + '</g>';
    } else {
      // degraus: um patamar por semana (capacidade da semana, já sem feriados/pontes e só com os dias dentro da janela)
      let d = '';
      c.semanas.forEach((sm, i) => { const x1 = sx0 + sm.i * banda, x2 = x1 + banda, yy = y(sm.cap); d += `${i ? 'L' : 'M'}${i ? x1 : px},${yy}L${x2},${yy}`; });
      const ult = c.semanas[c.semanas.length - 1], yU = y(ult.cap);
      d += `L${G.plotX + G.plotW},${yU}`;
      s += `<g opacity="${pE}"><path d="${d}" fill="none" stroke="${C.titulo}" stroke-width="2" stroke-dasharray="6 4"/>`;
      // valor do patamar só onde ele foge do nominal (feriado/ponte ou semana parcial), quando há espaço
      if (banda >= 30) c.semanas.forEach((sm) => {
        if (sm.cap >= capSemana() - 1e-9) return;
        const x = sx0 + sm.i * banda;
        s += txt(x + banda / 2, y(Math.max(sm.cap, sm.total)) - (sm.acima ? 26 : 8), fmt(sm.cap), 14, C.titulo, { alinha: 'middle', negrito: true });
      });
      s += txt(G.plotX + G.plotW + 10, yU - 2, 'Capacidade', 14, C.titulo, { negrito: true })
        + txt(G.plotX + G.plotW + 10, yU + 16, 'menos feriados', 14, C.titulo) + '</g>';
    }
    // semanas antes do início do plano no eAM
    const vazias = c.semanas.filter((sm) => sm.total === 0 && sm.inicio + 6 < c.planoIni).length;
    if (vazias >= 2 && vazias * banda >= 190) {
      s += txt(sx0 + 6, G.plotY + 18, corta(`Início do plano: ${dLonga(c.planoIni)}`, vazias * banda - 12, 14), 14, C.sec, { op: pE });
    }
    // rodapé do painel: onde as WOs acabam
    const yr = G.H - 16;
    const rodape = plan
      ? (c.woMin ? `WOs do eAM de ${dLonga(c.woMin)} a ${dLonga(c.woMax)}, conforme a atividade; depois, grade “a lançar”` : 'Nenhuma WO do eAM com estes filtros')
        + ' · último serviço estimado (Próxima − Intervalo) até a Quasar trazer a data real'
      : 'Grade da Quasar · último serviço estimado (Próxima − Intervalo) até a Quasar trazer a data real' + (FER ? '' : ' · capacidade sem feriados');
    s += `<g opacity="${pE}">` + txt(20, yr, rodape, 14, C.sec, { limite: G.W - 40 });
    // selo âmbar de alertas: uma linha por alerta, à direita do título (cada linha tem a sua dica)
    const av = [];
    if (c.al.semWO.length) av.push([plural(c.al.semWO.length, 'atividade sem WO', 'atividades sem WO'),
      'Sem WO: ' + lista8(c.al.semWO.map((a) => a.tag)) + ' (todo o Planejado delas é “a lançar”)']);
    if (c.al.hhDiv.length) av.push([plural(c.al.hhDiv.length, 'WO com HH diferente da Quasar', 'WOs com HH diferente da Quasar'),
      'HH da WO ≠ HH da Quasar: ' + lista8(c.al.hhDiv.map((x) => `${x.a.tag} (WO ${x.w.no}: ${fmt(x.w.hh)} × ${fmt(x.a.hh)})`))]);
    if (c.al.buracos.length) av.push([plural(c.al.buracos.length, 'buraco na série de WOs', 'buracos na série de WOs'),
      'Falta WO (ciclo) entre ' + lista8(c.al.buracos.map((x) => `${dCurta(x.de)} e ${dCurta(x.ate)} (${x.a.tag}, ${plural(x.faltam, 'ciclo', 'ciclos')})`)) + ' · só avisado, nada é corrigido']);
    if (c.al.reagend.length) av.push([plural(c.al.reagend.length, 'WO reagendada', 'WOs reagendadas'),
      'WO aberta com Sched fora da grade da própria atividade (grade = último serviço estimado + k × Intervalo; fora se Sched − último < Intervalo ou não múltiplo do Intervalo):\n'
      + lista8([...c.al.reagend].sort((x, y) => (x.w.dn < R0) - (y.w.dn < R0) || x.w.dn - y.w.dn).map((x) => `${x.a.tag} (WO ${x.w.no} em ${dCurta(x.w.dn)}; grade ${dCurta(x.esperada)})`), '\n') + '\nSó avisado: a grade da Quasar não muda.']);
    if (av.length) {
      const maxW = Math.max(...av.map((x) => largura(x[0], 14))), xa = G.W - 20 - maxW, y0 = G.painelY + 22;
      s += `<circle cx="${xa - 16}" cy="${y0 - 5}" r="8" fill="${C.atencaoTexto}"/>` + txt(xa - 16, y0 - 4, '!', 14, '#FFFFFF', { negrito: true, alinha: 'middle', base: 'middle' });
      av.forEach(([t, d], i) => { s += txt(xa, y0 + i * 18, t, 14, C.atencaoTexto, { dica: d }); });
    }
    s += '</g>';
    if (c.demanda === 0) s += txt(sx0 + pw / 2, G.plotY + G.plotH / 2, 'Nenhuma atividade prevista nesta janela', 16, C.sec, { alinha: 'middle', op: pE });
    document.getElementById('grafico').innerHTML = s;
  }

  // ---------- lista (simulacao-lista.json) ----------
  const L = { W: PROPOSTA ? 420 : 400, H: 668, topo: 72, linha: 52, passo: 25 };
  { const sv = document.getElementById('lista'), cx = sv.parentElement;
    sv.setAttribute('width', L.W); cx.style.width = L.W + 'px'; cx.style.left = (1576 - L.W) + 'px'; }
  const NOMES_DIA = ['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom'];
  // resumo da semana clicada (padrão aprovado em 21/10, adaptado: sem passado, mostra a FOLGA, sem preencher nada)
  function resumoSemana(sm, c, entrada) {
    const p = ease(entrada / DURACAO), cap = sm.cap, cabe = !sm.acima;
    const dias = [];
    for (let i = 0; i < 7; i++) {
      const d = sm.inicio + i, partes = {};
      let dem = 0;
      sm.ocs.filter((o) => o.dn === d).forEach((o) => {
        const q = (partes[o.a.per] = partes[o.a.per] || { wo: 0, sim: 0 });
        q[o.origem === 'sim' ? 'sim' : 'wo'] += o.hh; dem += o.hh;
      });
      const cd = capDia(d);
      if (i < 5 || cd > 0 || dem > 0) dias.push({ i, d, cap: cd, dem, partes, fora: Math.max(0, dem - cd) });
    }
    const diasAcima = dias.filter((x) => x.fora > 1e-9);
    const W = L.W, x0 = 16, larg = W - 32, y0 = L.topo, altura = 248;
    const icone = (cx, cy, ok) => `<circle cx="${cx}" cy="${cy}" r="10" fill="${ok ? C.emDia : C.vencida}"/>`
      + txt(cx, cy + 1, ok ? '✓' : '!', 14, '#FFFFFF', { negrito: true, alinha: 'middle', base: 'middle' });
    const frase = cabe ? `${fmt(sm.total)} de ${fmt(cap)} HH · folga de ${fmt(sm.folga)}` : `${fmt(sm.total)} de ${fmt(cap)} HH · passa ${fmt(sm.total - cap)}`;
    let s = `<rect x="0" y="${y0}" width="${W}" height="${altura}" fill="${C.pagina}"/>`
      + icone(x0 + 10, y0 + 26, cabe) + txt(x0 + 28, y0 + 32, frase, 16, C.titulo, { negrito: true, limite: larg - 28 });
    const topoG = y0 + 82, altG = 86, base = topoG + altG;
    const maxV = Math.max(1, ...dias.map((x) => Math.max(x.dem, x.cap)));
    const yv = (v) => base - (v / (maxV * 1.12)) * altG;
    const banda = larg / dias.length, bw = Math.min(40, banda * 0.62);
    dias.forEach((x, k) => {
      const bx = x0 + k * banda, cx = bx + banda / 2;
      if (x.dem > 0) s += pilha(x.partes, cx - bw / 2, bw, yv, p);
      if (x.cap > 0) s += `<line x1="${bx + 6}" x2="${bx + banda - 6}" y1="${yv(x.cap)}" y2="${yv(x.cap)}" stroke="${C.titulo}" stroke-width="2" stroke-dasharray="4 3"/>`;
      if (x.dem > 0) s += txt(cx, yv(Math.max(x.dem, x.cap) * p) - 6, x.fora > 0 ? `▲ ${fmt(x.dem)}` : fmt(x.dem), 14, x.fora > 0 ? C.vencidaTexto : C.texto, { negrito: true, alinha: 'middle' });
      const fd = feriado(x.d);
      s += txt(cx, base + 20, fd ? fd.curto : NOMES_DIA[x.i], 14, x.fora > 0 ? C.vencidaTexto : fd ? C.sec : C.texto, { negrito: true, alinha: 'middle', limite: banda - 4 })
        + txt(cx, base + 38, f2(dt(x.d).getUTCDate()), 14, C.sec, { alinha: 'middle' });
    });
    s += `<line x1="${x0}" x2="${x0 + larg}" y1="${base}" y2="${base}" stroke="${C.bordaAzul}"/>`
      + txt(x0, y0 + 54, `HH por dia · tracejado = capacidade do dia (${fmt(estado.tecnicos * estado.horasUteis)} HH)`, 14, C.sec, { limite: larg });
    // só a situação e a ação; a decisão de quais WOs editar é do usuário
    const folgaDias = dias.reduce((t, x) => t + Math.max(0, x.cap - x.dem), 0);
    const acao = !cabe ? [`${fmt(sm.total - cap)} HH acima da capacidade da semana`, C.vencidaTexto]
      : diasAcima.length ? [`Há ${diasAcima.length === 1 ? 'um dia' : diasAcima.length + ' dias'} acima do dia; folga de ${fmt(folgaDias)} HH nos outros`, C.atencaoTexto]
        : [`Todos os dias dentro da capacidade · folga de ${fmt(sm.folga)} HH`, C.emDiaTexto];
    s += txt(x0, y0 + altura - 14, acao[0], 14, acao[1], { negrito: true, limite: larg })
      + `<line x1="0" x2="${W}" y1="${y0 + altura - 0.5}" y2="${y0 + altura - 0.5}" stroke="${C.borda}"/>`;
    return { svg: `<g opacity="${p}">${s}</g>`, altura };
  }

  function desenhaLista(c, entrada) {
    const plan = estado.visao === 'planejado';
    let semanas = c.semanas.filter((s) => s.ocs.length);
    const soAtr = estado.semanaSel === 'atr';                                  // clique na coluna "Atrasadas": só elas na lista
    const mostraAtr = c.atr.length > 0 && (estado.semanaSel === null || soAtr);
    let filtro = `${c.n} ${c.n === 1 ? 'semana' : 'semanas'} · ${c.ocs.length} ocorrências` + (mostraAtr ? ` · ${c.atr.length} atrasadas` : '');
    let sm = null;
    if (soAtr) { semanas = []; filtro = 'Atrasadas · clique de novo para limpar'; }
    else if (estado.semanaSel !== null) {
      sm = c.semanas.find((x) => x.k === estado.semanaSel) || null;
      semanas = sm ? semanas.filter((x) => x.k === estado.semanaSel) : semanas;
      if (sm) filtro = `Semana ${sm.rotulo} (${dCurta(sm.inicio)} a ${dCurta(sm.inicio + 6)}) · clique de novo para limpar`;
    }
    const resumo = sm && sm.ocs.length ? resumoSemana(sm, c, entrada) : { svg: '', altura: 0 };
    const topo = L.topo + resumo.altura;
    const itens = [];
    if (mostraAtr) {                                                            // atrasadas no topo, antes das semanas (sempre vermelhas)
      itens.push({ t: 'atr' });
      c.atr.forEach((o) => itens.push({ t: 'oc', o }));
    }
    semanas.forEach((s) => {
      itens.push({ t: 'sem', s });
      [...s.ocs].sort((a, b) => a.dn - b.dn || a.a.tag.localeCompare(b.a.tag)).forEach((o) => itens.push({ t: 'oc', o }));
    });
    const slots = itens.length;
    const rolMax = Math.max(0, slots * L.linha - (L.H - topo) + 6);
    estado.rolagem = Math.min(Math.max(0, estado.rolagem), rolMax);
    const pE = ease(entrada / DURACAO), durL = Math.max(1, DURACAO - 12 * L.passo);
    let s = `<g opacity="${pE}">`
      + txt(16, 30, 'Ocorrências', 20, C.titulo, { negrito: true })
      + txt(16, 54, filtro, 14, estado.semanaSel !== null ? C.azul : C.sec, { limite: L.W - 32 })
      + `<line x1="0" x2="${L.W}" y1="${L.topo - 0.5}" y2="${L.topo - 0.5}" stroke="${C.borda}"/>`
      + (slots === 0 ? txt(L.W / 2, L.topo + 60, 'Nenhuma ocorrência com estes filtros', 16, C.sec, { alinha: 'middle' }) : '')
      + '</g>' + resumo.svg;
    s += `<clipPath id="corteLista"><rect x="0" y="${topo}" width="${L.W}" height="${L.H - topo}"/></clipPath><g clip-path="url(#corteLista)">`;
    itens.forEach((it, slot) => {
      const yy = topo + slot * L.linha - estado.rolagem;
      if (yy > L.H || yy + L.linha < topo) return;
      const p = ease((entrada - Math.min(slot, 12) * L.passo) / durL), dy = (1 - p) * 8;
      if (it.t === 'atr') {
        const dicaH = `Atrasadas: ${defAtr()}. Ficam fora das semanas e da demanda (não contam duas vezes).`;
        s += txt(16, yy + 32, `ATRASADAS · ${nAtr(c.atr, true)} · ${fmt(c.hhAtr)} HH`, 14, C.vencidaTexto, { negrito: true, op: pE, limite: L.W - 32, dica: dicaH })
          + `<line x1="16" x2="${L.W - 16}" y1="${yy + 42}" y2="${yy + 42}" stroke="${C.vencidaTexto}" stroke-width="1.5" opacity="${pE}"/>`;
        return;
      }
      if (it.t === 'sem') {
        const sm2 = it.s, cor = sm2.acima ? C.vencidaTexto : C.azul;
        const resto = sm2.acima ? `▲ +${fmt(sm2.total - sm2.cap)} HH` : `folga ${fmt(sm2.folga)} HH`;
        s += txt(16, yy + 32, `${sm2.rotulo} · ${dCurta(sm2.inicio)} a ${dCurta(sm2.inicio + 6)} · ${fmt(sm2.total)} HH`, 14, cor, { negrito: true, op: pE, limite: 270 })
          + txt(L.W - 16, yy + 32, resto, 14, cor, { negrito: true, op: pE, alinha: 'end' })
          + `<line x1="16" x2="${L.W - 16}" y1="${yy + 42}" y2="${yy + 42}" stroke="${cor}" stroke-width="1.5" opacity="${pE}"/>`;
        return;
      }
      const o = it.o, a = o.a, P = PER[a.per] || PER[84];
      const nome = a.tipo === 'balanca' ? a.tag : a.nome;
      const atrasoD = R0 - o.dn, reag = o.origem === 'wo' && o.desvio !== 0;
      // mesma regra da spec: selo = nº × 7,6 + 14; departamento estimado em 8,9 px por caractere (Arial 14; o maior real, 134G-MANUT, mede 88,8 px)
      const seloW = o.origem === 'wo' ? o.wo.no.length * 7.6 + 14 : 0;
      const depW = PROPOSTA && plan && o.origem === 'wo' && o.wo.dep ? Math.min(100, o.wo.dep.length * 8.9) : 0;
      const limEsq = depW ? L.W - 32 - seloW - 6 - depW - 10 : 200;
      // dica da linha. Atual = simulacao-lista.json de hoje (chaves TAG, Asset Number, Data, Periodicidade, HH, Diretoria · Área, Situação);
      // proposta = DicaWO.proposta (../dica.js). Visão Ideal: "coberta" = data até a cobertura por WO (= Atividade_Ocorrencia[Visao] "Ideal").
      const PERN = { 336: 'Anual · 336 d', 168: 'Semestral · 168 d', 84: 'Trimestral · 84 d', 7: 'Semanal · 7 d' };
      const dicaObj = PROPOSTA
        ? DicaWO.proposta({ a, dn: o.dn, hh: o.hh, wo: plan && o.origem === 'wo' ? o.wo : null, visao: estado.visao,
          coberta: MODELO.cobre[a.id] !== undefined && o.dn <= MODELO.cobre[a.id], atrasoDias: o.atrasada ? atrasoD : 0, reagDe: reag ? o.esperada : null })
        : {
          'TAG': a.tag, 'Asset Number': a.ativo,
          'Data': dLonga(o.dn) + (o.origem === 'wo' ? ` (Sched Start da WO ${o.wo.no})` : ' (grade da Quasar)'),
          'Periodicidade': PERN[a.per] || `${a.per} d`, 'HH': `${fmt(o.hh)} HH`,
          'Diretoria · Área': `${a.dir || '—'} · ${a.area || '—'}`,
          'Situação': o.atrasada ? `ATRASADA há ${atrasoD} dia(s)` + (o.origem === 'wo' ? ' (WO aberta com Sched vencida)' : ' (Próxima Execução da Quasar vencida, sem WO)')
            : reag ? `REAGENDADA: fora da grade da atividade; grade em ${dCurta(o.esperada)}`
              : plan ? (o.origem === 'wo' ? `WO do eAM ${o.wo.no}` : 'a lançar: grade da Quasar sem WO') : 'grade da Quasar',
        };
      const dica = DicaWO.attr(dicaObj);
      s += `<g opacity="${p}" transform="translate(0 ${dy})">`
        + `<rect x="0" y="${yy}" width="${L.W}" height="${L.linha}" fill="#FFFFFF" class="ajuda" data-dica="${dica}" data-tipo="${a.tipo}" data-origem="${o.origem}" data-no="${o.origem === 'wo' ? o.wo.no : ''}"/>`
        + `<rect x="0" y="${yy + 8}" width="3" height="${L.linha - 16}" fill="${P.cor}" stroke="${P.linha}" stroke-width="${a.per === 7 ? 1 : 0}"/>`
        + txt(16, yy + 22, nome, 16, C.texto, { negrito: true, limite: L.W - 130 })
        + (o.atrasada ? txt(16, yy + 42, `${dCurta(o.dn)} · há ${plural(atrasoD, 'dia', 'dias')} · ${a.dir || 'sem diretoria'}`, 14, C.vencidaTexto, { limite: 200 })
          : reag ? txt(16, yy + 42, `${PROPOSTA ? '' : NOME_DIA[wd(o.dn)] + ' '}${dCurta(o.dn)} · reagendada de ${dCurta(o.esperada)}`, 14, C.atencaoTexto, { negrito: true, limite: limEsq })
            : txt(16, yy + 42, `${NOME_DIA[wd(o.dn)]} ${dCurta(o.dn)} · ${P.curto} · ${a.dir || 'sem diretoria'}`, 14, C.sec, { limite: plan ? limEsq : 300 }))
        + txt(L.W - 16, yy + 22, `${fmt(o.hh)} HH`, 16, C.texto, { negrito: true, alinha: 'end' });
      if (plan) {
        if (o.origem === 'wo') {
          const rot = o.wo.no, w = seloW;      // selo só com o número (spec desde 25/11)
          s += `<rect x="${L.W - 16 - w}" y="${yy + 29}" width="${w}" height="20" rx="2" fill="${C.azul}"/>` + txt(L.W - 16 - w / 2, yy + 44, rot, 14, '#FFFFFF', { negrito: true, alinha: 'middle' });
          if (depW) s += txt(L.W - 16 - w - 6, yy + 44, o.wo.dep, 14, C.sec, { alinha: 'end', limite: 100 });
        } else {
          const rotB = o.atrasada ? 'sem WO' : 'a lançar', w = largura(rotB, 14, true) + 14;
          s += `<rect x="${L.W - 16 - w + 0.75}" y="${yy + 29.75}" width="${w - 1.5}" height="18.5" rx="2" fill="${C.bloco}" stroke="${C.azul}" stroke-width="1.5" stroke-dasharray="3 2"/>`
            + txt(L.W - 16 - w / 2, yy + 44, rotB, 14, C.titulo, { negrito: true, alinha: 'middle' });
        }
      }
      s += `<line x1="16" x2="${L.W - 16}" y1="${yy + L.linha - 0.5}" y2="${yy + L.linha - 0.5}" stroke="${C.grade}"/></g>`;
    });
    s += '</g>';
    if (rolMax > 0) {
      const trilho = L.H - topo - 8, barra = Math.max(18, trilho * (L.H - topo) / Math.max(1, slots * L.linha + 6));
      s += `<rect x="${L.W - 6}" y="${topo + 4}" width="3" height="${trilho}" rx="2" fill="${C.borda}"/>`
        + `<rect x="${L.W - 6}" y="${topo + 4 + (estado.rolagem / rolMax) * (trilho - barra)}" width="3" height="${barra}" rx="2" fill="${C.azul}"/>`;
    }
    const svg = document.getElementById('lista');
    svg.innerHTML = s; svg.dataset.rolMax = rolMax;
  }

  // ---------- quadro e animação ----------
  let calculo = calcula(), animando = false;
  const entradaAgora = () => (SEM_ANIMACAO ? 1e9 : performance.now() - estado.inicio);
  function desenha() { const e = entradaAgora(); desenhaGrafico(calculo, e); desenhaLista(calculo, e); return e; }
  function anima() {
    if (animando) return;
    animando = true;
    (function quadro() { if (desenha() < DURACAO + 30 * 15 + 80) requestAnimationFrame(quadro); else animando = false; })();
  }
  function recalcula() { calculo = calcula(); if (!animando) desenha(); }
  function reinicia() { estado.inicio = performance.now(); estado.rolagem = 0; anima(); }

  // ---------- interação ----------
  document.getElementById('grafico').addEventListener('click', (ev) => {
    const alvo = ev.target.closest('[data-acao]');
    if (alvo && alvo.dataset.acao === 'semana') { const k = alvo.dataset.k === 'atr' ? 'atr' : Number(alvo.dataset.k); estado.semanaSel = estado.semanaSel === k ? null : k; } else estado.semanaSel = null;
    estado.rolagem = 0; recalcula();
  });
  document.getElementById('lista').addEventListener('wheel', (ev) => {
    ev.preventDefault();
    estado.rolagem = Math.min(Math.max(0, estado.rolagem + ev.deltaY), Number(ev.currentTarget.dataset.rolMax || 0));
    if (!animando) desenhaLista(calculo, entradaAgora());
  }, { passive: false });

  const palco = document.getElementById('palco'), dica = document.getElementById('dica');
  let hoverAlvo = null;
  palco.addEventListener('mousemove', (ev) => {
    const alvo = ev.target.closest('[data-dica]');
    const semana = ev.target.closest('[data-acao="semana"]');
    const k = semana ? semana.dataset.k : null;
    if (k !== hoverAlvo) {
      hoverAlvo = k;
      palco.querySelectorAll('rect.alvo').forEach((r) => { if (r.dataset.k !== String(estado.semanaSel)) r.setAttribute('fill', r.dataset.k === k ? C.pagina : 'transparent'); });
    }
    if (!alvo || !alvo.dataset.dica) { dica.hidden = true; return; }
    const r = palco.getBoundingClientRect(), fator = r.width / 1600;
    const obj = DicaWO.ler(alvo.dataset.dica);
    if (obj) { dica.innerHTML = DicaWO.html(obj); dica.classList.add('kv'); } else { dica.textContent = alvo.dataset.dica; dica.classList.remove('kv'); }
    dica.hidden = false;
    let x = (ev.clientX - r.left) / fator + 14, yy = (ev.clientY - r.top) / fator + 14;
    if (x + dica.offsetWidth > 1590) x -= dica.offsetWidth + 28;
    if (yy + dica.offsetHeight > 890) yy -= dica.offsetHeight + 28;
    dica.style.left = x + 'px'; dica.style.top = yy + 'px';
  });
  palco.addEventListener('mouseleave', () => { dica.hidden = true; });

  // ---------- controles ----------
  const avisoEl = document.getElementById('avisoCampo');
  let avisoTimer = null;
  function avisoCampo(el, msg) {
    const pr = palco.getBoundingClientRect(), r = el.getBoundingClientRect(), fator = pr.width / 1600;
    el.classList.add('invalido'); avisoEl.textContent = msg; avisoEl.hidden = false;
    avisoEl.style.left = Math.max(8, (r.left - pr.left) / fator) + 'px'; avisoEl.style.top = ((r.bottom - pr.top) / fator + 4) + 'px';
    clearTimeout(avisoTimer);
    avisoTimer = setTimeout(() => { avisoEl.hidden = true; el.classList.remove('invalido'); }, 3200);
  }
  const num = (el) => Number(String(el.value).replace(',', '.'));
  function campoNumero(id, campo, min, max, passo, regra) {
    const el = document.getElementById(id);
    const corrige = () => {
      let v = num(el), msg = '';
      if (el.value.trim() === '' || !Number.isFinite(v)) { v = estado[campo]; msg = `Digite um número (${regra})`; }
      else if (v < min || v > max) { v = Math.min(max, Math.max(min, v)); msg = `Fora do intervalo: ${regra}`; }
      else if (Math.abs(v / passo - Math.round(v / passo)) > 1e-9) { v = Math.round(v / passo) * passo; msg = `Arredondado: ${regra}`; }
      v = Math.min(max, Math.max(min, Math.round(v / passo) * passo));
      el.value = String(v).replace('.', ',');
      if (msg) avisoCampo(el, msg);
      if (v !== estado[campo]) { estado[campo] = v; estado.semanaSel = null; recalcula(); }
    };
    el.addEventListener('change', corrige);
    el.addEventListener('keydown', (ev) => { if (ev.key === 'Enter') { ev.preventDefault(); corrige(); el.blur(); } });
    return el;
  }
  const caixa = campoNumero('horizonteNumero', 'semanas', 1, 52, 1, 'inteiro de 1 a 52');
  campoNumero('tecnicos', 'tecnicos', 1, 10, 1, 'inteiro de 1 a 10');
  campoNumero('horasUteis', 'horasUteis', 0, 12, 0.5, 'de 0 a 12, de 0,5 em 0,5');
  campoNumero('horasSabado', 'horasSabado', 0, 12, 0.5, 'de 0 a 12, de 0,5 em 0,5');

  // alternador Ideal × Planejado (no Power BI: segmentador de 2 valores em tabela desconectada)
  const botoesVisao = [...document.querySelectorAll('[data-visao]')];
  function mudaVisao(v) {
    estado.visao = v;
    botoesVisao.forEach((b) => b.setAttribute('aria-checked', String(b.dataset.visao === v)));
    estado.semanaSel = null; recalcula();
  }
  botoesVisao.forEach((b) => b.addEventListener('click', () => mudaVisao(b.dataset.visao)));

  // período: substitui o horizonte; só futuro (semanas ISO inteiras)
  const deEl = document.getElementById('deData'), ateEl = document.getElementById('ateData'), limpaEl = document.getElementById('limpaPeriodo');
  const iso = (n) => `${dt(n).getUTCFullYear()}-${f2(dt(n).getUTCMonth() + 1)}-${f2(dt(n).getUTCDate())}`;
  for (const el of [deEl, ateEl]) { el.min = iso(R0); el.max = iso(FIM - 1); }
  function atualizaPeriodo() {
    const ativo = estado.de !== null || estado.ate !== null;
    limpaEl.hidden = !ativo; caixa.disabled = ativo;
    document.getElementById('ctlHorizonte').classList.toggle('inativo', ativo);
  }
  function lePeriodo(el, campo) {
    let d = el.value ? dn(el.value) : null;
    if (d !== null && (d < R0 || d > FIM - 1)) { d = d < R0 ? R0 : FIM - 1; el.value = iso(d); avisoCampo(el, `Só futuro: ${dLonga(R0)} a ${dLonga(FIM - 1)}`); }
    const outro = campo === 'de' ? estado.ate : estado.de;
    if (d !== null && outro !== null && (campo === 'de' ? d > outro : d < outro)) {
      el.value = estado[campo] !== null ? iso(estado[campo]) : ''; avisoCampo(el, 'A data inicial não pode passar da final'); return;
    }
    estado[campo] = d; estado.semanaSel = null; atualizaPeriodo(); recalcula();
  }
  deEl.addEventListener('change', () => lePeriodo(deEl, 'de'));
  ateEl.addEventListener('change', () => lePeriodo(ateEl, 'ate'));
  limpaEl.addEventListener('click', () => { deEl.value = ateEl.value = ''; estado.de = estado.ate = null; estado.semanaSel = null; atualizaPeriodo(); recalcula(); });

  // Diretoria e Área (sem seleção = todas)
  const diretorias = [...new Set(D.areas.map((a) => a.diretoria))].sort();
  function suspensa(id, rotulo, valores, selecao, aoMudar) {
    const raiz = document.getElementById(id);
    const desenhaRaiz = () => {
      const texto = !selecao.size ? 'Todas' : selecao.size === 1 ? [...selecao][0] : 'Várias';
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
    desenhaArea(); estado.semanaSel = null; recalcula();
  });
  desenhaArea = suspensa('segArea', 'rotArea', () => D.areas.filter((a) => !estado.diretorias.size || estado.diretorias.has(a.diretoria)).map((a) => a.area),
    estado.areas, () => { estado.semanaSel = null; recalcula(); });
  desenhaDiretoria(); desenhaArea();

  // menu (botões nativos de navegação; assinatura volta para a Início)
  const MENU = [['Início', 840, 112], ['Visão Operacional', 960, 196], ['Horizonte de Atividades', 1164, 264], ['Como usar', 1436, 140]];
  const menu = document.getElementById('menu');
  menu.innerHTML = MENU.map(([r, x, w]) => `<a href="#" style="left:${x}px;width:${w}px"${r === 'Horizonte de Atividades' ? ' aria-current="page"' : ''} title="No Power BI: vai para a página ${r}">${r}</a>`).join('');
  menu.addEventListener('click', (ev) => ev.preventDefault());
  document.querySelector('.logo-link').addEventListener('click', (ev) => ev.preventDefault());

  // notas do protótipo (fora da página)
  document.getElementById('mostrarVisuais').addEventListener('change', (ev) => palco.classList.toggle('mostrar-visuais', ev.target.checked));
  document.getElementById('exemploWO').addEventListener('change', (ev) => {
    estado.demo = ev.target.checked; MODELO = monta(estado.demo ? exemplo(WOS_BASE) : WOS_BASE); estado.semanaSel = null; recalcula();
  });
  document.getElementById('reverAnimacao').addEventListener('click', reinicia);
  document.getElementById('carimbo').innerHTML = `Dados do eAM de<br>${dLonga(dn(D.extracao))}`;
  document.getElementById('notaDados').textContent =
    `Dados fictícios: relatórios do Orbit em basesorbit\\ (Quasar, WOs e Activities Routing de ${dLonga(dn(D.extracao))}), ${ATIV.length} atividades CS-CALIB (${ATIV.filter((a) => a.tipo === 'balanca').length} balanças, `
    + `${ATIV.filter((a) => a.tipo === 'rota').length} rotas de pesos, 1 atendimento semanal) e ${WOS_BASE.length} WOs não canceladas; Diretoria e Área pela planilha de controle (rotas: área dos pesos). `
    + `Referência fixa em ${dLonga(R0)} (no Power BI: [Data de Referência]). Atualizar: python -I prototipos/simulacao-dual/gera_dados.py`;

  const externo = document.getElementById('palcoExterno');
  function escala() {
    const barra = document.querySelector('.barra-prototipo').offsetHeight;
    const e = Q.get('captura') ? 1 : Math.max(0.3, Math.min((window.innerWidth - 24) / 1600, (window.innerHeight - barra - 24) / 900));
    palco.style.transform = `scale(${e})`; externo.style.width = 1600 * e + 'px'; externo.style.height = 900 * e + 'px';
  }
  window.addEventListener('resize', escala); escala();

  // parâmetros de teste: ?visao=ideal&proxvencida=1&semanas=52&semana=8|atr&exemplo=1&natr=14&dir=REFINARIA&area=REFINARIA&sem_anim=1&captura=1&hover=8&teste=1
  if (Q.get('captura')) document.body.classList.add('captura');
  if (Q.get('exemplo')) { document.getElementById('exemploWO').checked = true; estado.demo = true; MODELO = monta(exemplo(WOS_BASE)); }
  if (Q.get('visao')) mudaVisao(estado.visao);
  if (Q.get('semanas')) { caixa.value = Q.get('semanas'); caixa.dispatchEvent(new Event('change')); }
  if (Q.get('dir')) { estado.diretorias.add(Q.get('dir')); desenhaDiretoria(); }
  if (Q.get('area')) { estado.areas.add(Q.get('area')); desenhaArea(); }
  if (Q.get('de')) { deEl.value = Q.get('de'); lePeriodo(deEl, 'de'); }
  if (Q.get('ate')) { ateEl.value = Q.get('ate'); lePeriodo(ateEl, 'ate'); }
  if (Q.get('semana')) estado.semanaSel = Q.get('semana') === 'atr' ? 'atr' : Number(Q.get('semana'));
  // capturas (protótipo dicas-wo): ?dicaNo=<nº da WO> ou ?dica=alancar|ideal — seleciona a semana da linha e mostra a dica dela
  if (Q.get('dicaNo') || Q.get('dica')) {
    const c0 = calcula(), alvoNo = Q.get('dicaNo'), tipo = Q.get('dica');
    const oc = c0.ocs.find((o) => (alvoNo ? o.origem === 'wo' && o.wo.no === alvoNo
      : tipo === 'alancar' ? o.origem === 'sim' && o.a.tipo === 'balanca' : o.a.tipo === 'balanca' && o.a.local));
    if (oc) {
      estado.semanaSel = oc.k;
      setTimeout(() => {
        const sel = alvoNo ? `#lista rect.ajuda[data-no="${alvoNo}"]` : `#lista rect.ajuda[data-origem="${oc.origem}"]`;
        const cands = [...document.querySelectorAll(sel)];
        const alvo = cands.find((r) => DicaWO.ler(r.dataset.dica)['Asset Number'] === oc.a.ativo || DicaWO.ler(r.dataset.dica)['TAG'] === oc.a.tag) || cands[0];
        if (!alvo) return;
        const b = alvo.getBoundingClientRect();
        alvo.dispatchEvent(new MouseEvent('mousemove', { bubbles: true, clientX: b.left + 40, clientY: b.top + b.height / 2 }));
      }, 1400);
    }
  }
  if (Q.get('hoverSeg')) {                   // dica de um segmento do gráfico (semana k = hoverSeg)
    setTimeout(() => {
      const alvo = palco.querySelector(`g[data-k="${Q.get('hoverSeg')}"] rect[data-dica]`); if (!alvo) return;
      const b = alvo.getBoundingClientRect();
      alvo.dispatchEvent(new MouseEvent('mousemove', { bubbles: true, clientX: b.left + b.width / 2, clientY: b.top + b.height / 2 }));
    }, 1400);
  }
  if (Q.get('hover')) {
    setTimeout(() => {
      const alvo = Q.get('hover') === 'reag' ? palco.querySelector('text[data-dica^="WO aberta com Sched fora"]') : palco.querySelector(`rect.alvo[data-k="${Q.get('hover')}"]`); if (!alvo) return;
      const b = alvo.getBoundingClientRect();
      alvo.dispatchEvent(new MouseEvent('mousemove', { bubbles: true, clientX: b.left + b.width / 2, clientY: b.top + b.height * 0.5 }));
    }, 1400);
  }
  if (Q.get('teste')) {                       // grava os números de referência para conferir com gera_dados.py
    const out = [];
    const salva = { v: estado.visao, s: estado.semanas };
    for (const sem of [12, 26, 52]) for (const v of ['ideal', 'planejado']) {
      estado.visao = v; estado.semanas = sem; const c = calcula();
      out.push({ semanas: sem, visao: v, ocorr: c.ocs.length, demanda: c.demanda, capacidade: c.capacidade, folga: c.capacidade - c.demanda, acima: c.acima.length, quaisAcima: c.acima.map((x) => x.ano + '-' + x.rotulo), caps: c.semanas.map((x) => x.rotulo + ':' + x.cap),
        pico: [c.pico.total, c.pico.k], previsto: c.previsto, hhWO: c.hhWO, cobertura: Math.round(c.cobertura * 1000) / 1000, atrasadas: c.atr.length, hhAtr: c.hhAtr,
        reagend: c.al.reagend.length, buracos: c.al.buracos.length, semWO: c.al.semWO.length });
    }
    estado.visao = salva.v; estado.semanas = salva.s;
    const pre = document.createElement('pre'); pre.id = 'teste'; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
    if (Q.get('teste') === 'tela') document.body.innerHTML = '<pre style="font:14px monospace;white-space:pre-wrap;padding:8px">' + out.filter((r) => r.semanas !== 26).map((r) => [r.semanas, r.visao, r.ocorr, 'dem ' + r.demanda, 'cap ' + r.capacidade, 'folga ' + r.folga, 'acima ' + r.acima, r.quaisAcima.join(' '), r.semanas === 12 ? r.caps.join(' ') : ''].join(' | ')).join(String.fromCharCode(10)) + '</pre>';
  }
  calculo = calcula();
  reinicia();
})();
