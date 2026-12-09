/* Protótipo da página Simulação (Central de Balanças): a demanda de HH cabe na capacidade do técnico no horizonte?
   Os desenhos seguem o que a spec Deneb vai fazer; os cálculos seguem as medidas DAX (e a DAX proposta da capacidade). */
(function () {
  'use strict';

  const D = window.DADOS;
  const DURACAO = 600;                      // DURACAO_ENTRADA do gerador
  const SEM_ANIMACAO = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Tokens do design system EMPRESAX
  const C = {
    azul: '#0057A5', titulo: '#123E60', texto: '#163247', sec: '#566978', borda: '#E3EBF0', bordaAzul: '#C5D8EA',
    bloco: '#E6EFF8', pagina: '#F3F7F9', grade: '#EEF2F5',
    vencida: '#D84A52', vencidaTexto: '#B83740', emDia: '#239874', emDiaTexto: '#17694F', atencaoTexto: '#8A5A00',
  };
  // Modo RESERVADO "empilhar por área" (decisão futura): paleta PROVISÓRIA = esquema tableau10 do Vega, a mesma da spec.
  // Fora do design system: antes de ligar, protótipo + paleta validada (~12 áreas; avaliar agrupar as menores em "Outras").
  const PROVISORIA = ['#4c78a8', '#f58518', '#e45756', '#72b7b2', '#54a24b', '#eeca3b', '#b279a2', '#ff9da6', '#9d755d', '#bab0ac'];
  const AREAS = [...new Set(D.areas.map((a) => a.area))].sort();
  const corDir = (a) => PROVISORIA[Math.max(0, AREAS.indexOf(a)) % PROVISORIA.length];
  const posDir = (a) => AREAS.indexOf(a);

  // ---------- utilidades ----------
  const ease = (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
  const fmt = (v) => new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 }).format(v);
  const int = (v) => new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 }).format(Math.round(v));
  const sinal = (v) => (Math.round(v) > 0 ? '+' : Math.round(v) < 0 ? '−' : '') + int(Math.abs(v));
  const dois = (n) => String(n).padStart(2, '0');
  const dataCurta = (d) => `${dois(d.getDate())}/${dois(d.getMonth() + 1)}`;
  const dataLonga = (d) => `${dataCurta(d)}/${d.getFullYear()}`;
  const SEMANA = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'];
  const lerData = (s) => { const [a, m, d] = s.split('-').map(Number); return new Date(a, m - 1, d, 12); };
  const somaDias = (d, n) => new Date(d.getFullYear(), d.getMonth(), d.getDate() + n, 12);
  const diaN = (d) => Math.round(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000);
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const segunda = (d) => somaDias(d, -((d.getDay() + 6) % 7));
  function semanaISO(d) {
    const quinta = somaDias(d, 3 - ((d.getDay() + 6) % 7));
    const ano = quinta.getFullYear();
    const sem = Math.round((diaN(segunda(d)) - diaN(segunda(new Date(ano, 0, 4, 12)))) / 7) + 1;
    return { ano, sem, ordem: ano * 100 + sem, rotulo: 'S' + dois(sem) };
  }
  const regua = document.createElement('canvas').getContext('2d');
  const largura = (texto, tam, negrito) => { regua.font = `${negrito ? 'bold ' : ''}${tam}px Arial`; return regua.measureText(texto).width; };
  function corta(texto, limite, tam, negrito) {      // "limit" do Vega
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

  // ---------- modelo: ocorrências (Atividade_Ocorrencia) ----------
  // k = 0: Próx. Serviço da planilha; k > 0: repetições pela periodicidade; k < 0: ocorrências PASSADAS projetadas para trás
  // pela mesma cadência (k = -1 coincide com Data Último Serviço, registrada na planilha; k <= -2 é inferido).
  // Nada disso é execução confirmada: a planilha só guarda o último serviço de cada atividade.
  const REF = lerData(D.referencia);
  const LIMITE = somaDias(REF, 371);
  const HIST = somaDias(REF, -365);        // histórico: até 1 ano para trás (limite da tabela de datas do controle de período)
  const ocorrencias = [];
  for (const a of D.atividades.filter((x) => x.proximo)) {
    const prox = lerData(a.proximo), per = a.periodo || 0;
    const kMax = per > 0 ? Math.floor((diaN(LIMITE) - diaN(prox)) / per) : 0;
    const kMin = per > 0 ? -Math.floor((diaN(prox) - diaN(HIST)) / per) : 0;
    for (let k = kMin; k <= Math.max(kMax, 0); k++) {
      const data = somaDias(prox, k * per);
      ocorrencias.push({ a, k, data, dia: diaN(data), iso: semanaISO(data) });
    }
  }
  // conferência da aba ATIVIDADES (ignora filtros)
  const divergentes = D.atividades.filter((a) => a.diretoria && a.diretoria !== a.diretoriaAba);
  const semBalanca = D.atividades.filter((a) => !a.area);
  let aviso = '';
  if (divergentes.length) aviso = `${divergentes.length} atividade${divergentes.length > 1 ? 's' : ''} com Diretoria diferente da área — corrigir na aba ATIVIDADES`;
  if (semBalanca.length) aviso += (aviso ? ' · ' : '') + `${semBalanca.length} sem balança correspondente`;
  const avisoTags = divergentes.map((a) => `${a.tag} (aba ${a.diretoriaAba}, área ${a.diretoria})`).sort().join('; ');

  // ---------- estado ----------
  const estado = {
    semanas: 12, tecnicos: 1, horasUteis: 7, horasSabado: 5, de: null, ate: null, modoPeriodo: 'opcional',
    diretorias: new Set(), areas: new Set(), semanaSel: null, porArea: false, variante: 'dias', rolagem: 0, inicio: 0,
  };
  const passa = (a) => (!estado.diretorias.size || estado.diretorias.has(a.diretoria)) && (!estado.areas.size || estado.areas.has(a.area));
  // capacidade de um dia: seg–sex = horas úteis, sáb = horas de sábado, dom = 0 (feriados não considerados)
  const capDia = (d) => estado.tecnicos * (d.getDay() === 6 ? estado.horasSabado : d.getDay() === 0 ? 0 : estado.horasUteis);
  const capSemanaCheia = () => estado.tecnicos * (5 * estado.horasUteis + estado.horasSabado);
  // Janela de análise: o período (de/até) substitui o horizonte quando preenchido; sem período vale o horizonte a partir da referência.
  function janela() {
    const ini = estado.de || REF;
    const fim = estado.ate || somaDias(ini, 7 * estado.semanas - 1);
    return { ini, fim };
  }

  function calcula() {
    const { ini, fim } = janela();
    const ref = diaN(REF), a0 = diaN(ini), f = diaN(fim);
    const f0 = Math.max(ref, a0);                         // início da parte FUTURA da janela
    const filtradas = ocorrencias.filter((o) => passa(o.a));
    const noH = filtradas.filter((o) => o.dia >= f0 && o.dia <= f);
    // passado = ocorrências anteriores à Próx. Serviço (k < 0) dentro da janela e antes da referência
    const pas = filtradas.filter((o) => o.k < 0 && o.dia >= a0 && o.dia < ref && o.dia <= f);
    const atr = filtradas.filter((o) => o.k === 0 && o.dia < ref);    // estoque de hoje: não depende da janela
    const seg0 = segunda(ini);
    const n = Math.max(1, Math.round((diaN(segunda(fim)) - diaN(seg0)) / 7) + 1);
    const semanas = [];
    let diasFut = 0;
    for (let k = 0; k < n; k++) {
      const inicio = somaDias(seg0, 7 * k);
      let cap = 0, dias = 0, capPas = 0, diasPas = 0;
      for (let i = 0; i < 7; i++) {
        const d = somaDias(inicio, i), dn = diaN(d);
        if (dn >= f0 && dn <= f) { cap += capDia(d); dias += 1; }
        else if (dn >= a0 && dn < ref && dn <= f) { capPas += capDia(d); diasPas += 1; }
      }
      diasFut += dias;
      semanas.push(Object.assign({ k, inicio, cap, dias, capPas, diasPas, passada: dias === 0, total: 0, totalPas: 0, partes: {}, porDir: {} }, semanaISO(inicio)));
    }
    const porOrdem = new Map(semanas.map((s) => [s.ordem, s]));
    for (const o of noH) {
      const s = porOrdem.get(o.iso.ordem);
      const d = o.a.diretoria || 'Sem diretoria';
      s.porDir[d] = (s.porDir[d] || 0) + o.a.hh;
      const ar = o.a.area || 'Sem área';
      s.partes[ar] = (s.partes[ar] || 0) + o.a.hh;
      s.total += o.a.hh;
    }
    for (const o of pas) porOrdem.get(o.iso.ordem).totalPas += o.a.hh;
    const acima = semanas.filter((s) => s.dias > 0 && s.total > s.cap + 1e-9);
    const maior = acima.reduce((m, s) => (!m || s.total - s.cap > m.total - m.cap ? s : m), null);
    const demanda = noH.reduce((t, o) => t + o.a.hh, 0);
    const capacidade = semanas.reduce((t, s) => t + s.cap, 0);
    const hhAtraso = atr.reduce((t, o) => t + o.a.hh, 0);
    const totalPas = pas.reduce((t, o) => t + o.a.hh, 0);
    return { ini, fim, noH, pas, atr, semanas, acima, maior, demanda, capacidade, hhAtraso, totalPas, diasFut,
      futuroVazio: diasFut === 0, temPassado: semanas.some((s) => s.diasPas > 0),
      presentes: new Set(noH.map((o) => o.a.area || 'Sem área')) };
  }

  // ---------- visual principal (simulacao.json): resumo + demanda × capacidade ----------
  const G = { W: 1120, H: 700, resumoA: 112, eixoL: 64, margemD: 112 };
  G.painelY = G.resumoA + 12; G.painelA = G.H - G.painelY;
  G.plotX = G.eixoL; G.plotY = G.painelY + 84; G.plotW = G.W - G.eixoL - G.margemD;
  G.plotH = G.painelA - 84 - 50 - 30; G.semX0 = G.plotX + 8;
  const CINZA = '#7D8D99';                 // token status-no-date: usado só para o PASSADO (previsto, não executado)

  function desenhaGrafico(c, entrada) {
    const pE = ease(entrada / DURACAO);
    const n = c.semanas.length;
    const banda = (G.plotW - 8) / n;
    const barraW = Math.max(2, Math.min(56, banda * 0.7));
    const passoRot = Math.max(1, Math.ceil(48 / banda));
    const maxV = Math.max(1, ...c.semanas.map((s) => Math.max(s.total, s.cap, s.totalPas, s.capPas)));
    const mag = Math.pow(10, Math.floor(Math.log10(maxV / 4)));
    const r = maxV / 4 / mag;
    const passoY = (r <= 1 ? 1 : r <= 2 ? 2 : r <= 5 ? 5 : 10) * mag;
    const yTopo = Math.ceil(maxV * 1.12 / passoY) * passoY;
    const y = (v) => G.plotY + G.plotH - (v / yTopo) * G.plotH;
    const tecTxt = estado.tecnicos === 1 ? 'do técnico' : `dos ${estado.tecnicos} técnicos`;
    const cabe = c.acima.length === 0;
    // números inteiros no resumo; o saldo sai dos valores arredondados para a conta fechar na tela
    const saldo = Math.round(c.capacidade) - Math.round(c.demanda);
    const semanasTecnico = capSemanaCheia() > 0 ? c.hhAtraso / capSemanaCheia() : 0;
    const semFut = c.diasFut / 7;
    let s = `<rect x="0" y="0" width="${G.W}" height="${G.H}" fill="transparent" data-acao="limpar"/>`;

    // resumo: conclusão + 4 números. A conclusão e o saldo valem só para a parte FUTURA da janela.
    const pR = ease(entrada / (DURACAO * 0.7));
    const titulo = c.futuroVazio ? 'Período inteiro no passado'
      : cabe ? 'Cabe na capacidade' : `${c.acima.length} ${c.acima.length === 1 ? 'semana' : 'semanas'} acima da capacidade`;
    const linha2 = c.futuroVazio ? 'Sem demanda futura para comparar com a capacidade'
      : cabe ? 'Nenhuma semana acima da capacidade'
        : `Maior excesso: +${fmt(c.maior.total - c.maior.cap)} HH na ${c.maior.rotulo} (${dataCurta(c.maior.inicio)})`;
    s += `<g opacity="${pR}" transform="translate(0 ${(1 - pR) * 10})">`
      + `<rect x="0.5" y="0.5" width="${G.W - 1}" height="${G.resumoA - 1}" rx="8" fill="#FFFFFF" stroke="${C.borda}"/>`
      + `<circle cx="38" cy="36" r="14" fill="${c.futuroVazio ? C.sec : cabe ? C.emDia : C.vencida}"/>`
      + txt(38, 37, c.futuroVazio ? 'i' : cabe ? '✓' : '!', 16, '#FFFFFF', { negrito: true, alinha: 'middle', base: 'middle' })
      + txt(64, 42, titulo, 20, C.titulo, { negrito: true, limite: 316 })
      + txt(64, 64, linha2, 14, C.sec, { limite: 316 })
      + txt(64, 84, `${dataLonga(c.ini)} a ${dataLonga(c.fim)}`, 14, C.sec)
      + (c.temPassado ? txt(64, 103, `Passado: ${fmt(c.totalPas)} HH previstos, não executados`, 14, C.sec, { limite: 316,
        dica: 'Ocorrências anteriores à Próx. Serviço projetadas para trás pela periodicidade. Não é execução confirmada: a planilha só registra o último serviço de cada atividade.' }) : '');
    const sem0 = (v) => (c.futuroVazio ? '—' : v);
    const numeros = [
      ['DEMANDA (HH)', sem0(int(c.demanda * pR)), c.futuroVazio ? '' : `média ${fmt(c.demanda / Math.max(1, semFut))} por sem.`, C.texto],
      ['CAPACIDADE (HH)', sem0(int(c.capacidade * pR)), c.futuroVazio ? '' : `${fmt(capSemanaCheia())} por semana`, C.texto],
      ['SALDO (HH)', sem0(sinal(saldo * pR)), c.futuroVazio ? '' : `com atrasadas: ${sinal(saldo - Math.round(c.hhAtraso))}`, saldo >= 0 ? C.emDiaTexto : C.vencidaTexto],
      ['ATRASADAS (HH)', int(c.hhAtraso * pR), `≈ ${fmt(Math.round(semanasTecnico * 10) / 10)} sem. ${estado.tecnicos === 1 ? 'do técnico' : 'da equipe'}`, c.hhAtraso > 0 ? C.vencidaTexto : C.texto],
    ];
    const x0n = 400, ln = (G.W - x0n - 16) / 4;
    numeros.forEach(([rot, val, sub, cor], i) => {
      const x = x0n + i * ln;
      s += `<line x1="${x}" x2="${x}" y1="20" y2="${G.resumoA - 20}" stroke="${C.borda}"/>`
        + txt(x + 20, 34, rot, 14, C.titulo, { negrito: true })
        + txt(x + 20, 78, val, 40, c.futuroVazio && i < 3 ? C.sec : cor, { negrito: true })
        + txt(x + 20, 98, sub, 14, C.sec, { limite: ln - 24, dica: [
          `Demanda: ${fmt(c.demanda)} HH em ${c.noH.length} ocorrências (de hoje até ${dataLonga(c.fim)})`,
          `Capacidade: ${fmt(c.capacidade)} HH (${estado.tecnicos} × ${fmt(estado.horasUteis)} h seg–sex + ${fmt(estado.horasSabado)} h sáb; 1ª e última semana só com os dias da janela; sem feriados)`,
          `Saldo: ${fmt(c.capacidade - c.demanda)} HH; com as atrasadas: ${fmt(c.capacidade - c.demanda - c.hhAtraso)} HH`,
          `${c.atr.length} atividades com o Próx. Serviço antes de ${dataLonga(REF)}: ${fmt(c.hhAtraso)} HH ÷ ${fmt(capSemanaCheia())} HH por semana (não depende do período)`][i] });
    });
    s += '</g>';

    // painel do gráfico
    s += `<g opacity="${pE}">`
      + `<rect x="0.5" y="${G.painelY + 0.5}" width="${G.W - 1}" height="${G.painelA - 1}" rx="8" fill="#FFFFFF" stroke="${C.borda}"/>`
      + txt(20, G.painelY + 32, 'Demanda × capacidade por semana', 20, C.titulo, { negrito: true })
      + txt(20, G.painelY + 58, 'HH previstos das atividades · clique numa semana para ver o resumo', 14, C.sec);
    if (estado.porArea) {
      const leg = [...c.presentes].sort((a, b) => posDir(a) - posDir(b));
      let x = G.W - 20;
      for (const d of [...leg].reverse()) {
        const w = 22 + largura(d, 14) + 16;
        x -= w;
        s += `<rect x="${x}" y="${G.painelY + 20}" width="14" height="14" rx="3" fill="${corDir(d)}"/>` + txt(x + 20, G.painelY + 32, d, 14, C.texto);
      }
    }
    for (let v = 0; v <= yTopo + passoY / 2; v += passoY) {
      s += `<line x1="${G.plotX}" x2="${G.plotX + G.plotW}" y1="${y(v)}" y2="${y(v)}" stroke="${v === 0 ? C.bordaAzul : C.grade}"/>`
        + txt(G.plotX - 10, y(v) + 5, fmt(v), 14, C.sec, { alinha: 'end' });
    }
    s += '</g>';

    // semanas: alvo clicável, barra (até a capacidade) e excesso; semanas passadas em cinza
    const algumaSel = estado.semanaSel !== null;
    for (const sm of c.semanas) {
      const x = G.semX0 + sm.k * banda, bx = x + (banda - barraW) / 2;
      const sel = estado.semanaSel === sm.ordem;
      const p = ease((entrada - Math.min(sm.k, 30) * 15) / DURACAO);
      const op = algumaSel && !sel ? 0.45 : 1;
      const partes = Object.keys(sm.partes).sort((a, b) => posDir(a) - posDir(b));
      const cab = `${sm.ano}-${sm.rotulo} (${dataCurta(sm.inicio)} a ${dataCurta(somaDias(sm.inicio, 6))})`;
      let dica;
      if (sm.passada) dica = `${cab}: ${fmt(sm.totalPas)} HH\nPASSADO · previsto pela periodicidade, não é execução confirmada\n${sel ? 'Clique de novo para limpar.' : 'Clique para ver o resumo da semana.'}`;
      else if (estado.variante !== 'nenhum') dica = `${cab}: ${fmt(sm.total)} HH\n` + (sm.diasPas ? `Dias antes de hoje: ${fmt(sm.totalPas)} HH previstos (passado)\n` : '')
        + (sel ? 'Clique de novo para limpar.' : 'Clique para ver o resumo da semana.');
      else dica = cab;
      s += `<rect x="${x}" y="${G.plotY}" width="${banda}" height="${G.plotH}" rx="4" class="clicavel alvo"`
        + ` fill="${sel ? C.bloco : 'transparent'}" stroke="${sel ? C.azul : 'transparent'}" stroke-width="1.5"`
        + ` data-acao="semana" data-ordem="${sm.ordem}" data-dica="${esc(dica)}"/>`;
      const alvo = `class="clicavel" data-acao="semana" data-ordem="${sm.ordem}" data-dica="${esc(dica)}" opacity="${op}"`;
      if (sm.passada) {
        if (sm.totalPas > 0) s += `<rect x="${bx}" y="${y(sm.totalPas * p)}" width="${barraW}" height="${Math.max(0, y(0) - y(sm.totalPas * p))}" fill="${CINZA}" ${alvo}/>`;
      } else if (estado.porArea) {
        let acc = 0;
        for (const d of partes) {
          const top = y((acc + sm.partes[d]) * p), base = y(acc * p);
          s += `<rect x="${bx}" y="${top}" width="${barraW}" height="${Math.max(0, base - top)}" fill="${corDir(d)}" stroke="#FFFFFF" stroke-width="${barraW > 6 ? 1 : 0}" ${alvo}/>`;
          acc += sm.partes[d];
        }
      } else if (sm.total > 0) {
        const dentro = Math.min(sm.total, sm.cap), fora = sm.total - dentro;
        const t1 = y(dentro * p), b1 = y(0);
        s += `<rect x="${bx}" y="${t1}" width="${barraW}" height="${Math.max(0, b1 - t1)}" fill="${C.azul}" ${alvo}/>`;
        if (fora > 0) {
          const t2 = y(sm.total * p);
          s += `<rect x="${bx}" y="${t2}" width="${barraW}" height="${Math.max(0, t1 - t2)}" fill="${C.vencida}" stroke="#FFFFFF" stroke-width="1" ${alvo}/>`;
        }
      }
      if (!sm.passada && sm.total > sm.cap) {
        s += txt(x + banda / 2, y(sm.total * p) - 8, `▲ +${fmt(sm.total - sm.cap)}`, 14, C.vencidaTexto, { negrito: true, alinha: 'middle', op: p });
      }
      if (sm.k % passoRot === 0) {
        s += txt(x + banda / 2, G.plotY + G.plotH + 22, sm.rotulo, 14, sel ? C.azul : sm.passada ? C.sec : C.texto, { negrito: true, alinha: 'middle', op: pE })
          + txt(x + banda / 2, G.plotY + G.plotH + 40, dataCurta(sm.inicio), 14, C.sec, { alinha: 'middle', op: pE });
      }
    }
    // linha de capacidade em degraus (semanas parciais incluídas) com rótulo direto; no passado, mais fraca e sem excesso
    let futuro = '', passado = '';
    c.semanas.forEach((sm) => {
      const x = G.semX0 + sm.k * banda;
      if (sm.dias > 0) futuro += `${futuro ? 'L' : 'M'}${x},${y(sm.cap)} L${x + banda},${y(sm.cap)} `;
      else if (sm.diasPas > 0) passado += `M${x},${y(sm.capPas)} L${x + banda},${y(sm.capPas)} `;
    });
    const yRot = y(capSemanaCheia());
    s += `<g opacity="${pE}">`
      + (passado ? `<path d="${passado}" fill="none" stroke="${CINZA}" stroke-width="1.5" stroke-dasharray="3 3"/>` : '')
      + (futuro ? `<path d="${futuro}" fill="none" stroke="${C.titulo}" stroke-width="2" stroke-dasharray="6 4"/>` : '')
      + (c.futuroVazio ? '' : txt(G.plotX + G.plotW + 10, yRot - 2, 'Capacidade', 14, C.titulo, { negrito: true })
        + txt(G.plotX + G.plotW + 10, yRot + 16, `${fmt(capSemanaCheia())} HH/sem.`, 14, C.titulo))
      + '</g>';
    // passado: marca "hoje" e etiqueta (previsto pela periodicidade, não execução)
    if (c.temPassado) {
      const seg0 = diaN(segunda(c.ini));
      const xHoje = c.futuroVazio ? G.semX0 + n * banda : G.semX0 + ((diaN(REF) - seg0) / 7) * banda;
      s += `<g opacity="${pE}">`
        + (c.futuroVazio ? '' : `<line x1="${xHoje}" x2="${xHoje}" y1="${G.plotY - 4}" y2="${G.plotY + G.plotH}" stroke="${C.sec}" stroke-width="1.5" stroke-dasharray="2 3"/>`
          + txt(xHoje + 6, G.plotY + 8, `hoje ${dataCurta(REF)}`, 14, C.sec, { negrito: true }))
        + txt(G.semX0 + 4, G.plotY + 8, 'PASSADO · previsto, não executado', 14, C.sec,
          { negrito: true, limite: Math.max(60, xHoje - G.semX0 - 12) })
        + '</g>';
    }

    // rodapé do painel: referência, ressalva e aviso de conferência (discretos)
    const yr = G.H - 16;
    s += `<g opacity="${pE}">` + txt(20, yr, `Referência ${dataLonga(REF)} · capacidade sem feriados`, 14, C.sec);
    if (aviso) {
      const xa = G.W - 20 - largura(aviso, 14);
      s += `<circle cx="${xa - 14}" cy="${yr - 5}" r="8" fill="${C.atencaoTexto}"/>`
        + txt(xa - 14, yr - 4, '!', 14, '#FFFFFF', { negrito: true, alinha: 'middle', base: 'middle' })
        + txt(G.W - 20, yr, aviso, 14, C.atencaoTexto, { alinha: 'end', dica: avisoTags ? 'Corrigir na aba ATIVIDADES: ' + avisoTags : aviso });
    }
    s += '</g>';
    if (c.demanda === 0 && c.totalPas === 0) {
      s += txt(G.semX0 + G.plotW / 2, G.plotY + G.plotH / 2, 'Nenhuma atividade prevista no período escolhido', 16, C.sec, { alinha: 'middle', op: pE });
    }
    document.getElementById('grafico').innerHTML = s;
  }

  // ---------- lista (simulacao-lista.json) ----------
  const L = { W: 420, H: 776, topo: 72, linha: 52, passo: 25 };
  const NOMES_DIA = ['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom'];
  // Resumo da semana clicada (opção A aprovada em 21/10/2026): carga por dia contra a capacidade do dia.
  // No Power BI fica dentro do mesmo Deneb da lista. Dias antes de hoje: barra cinza (previsto), sem capacidade.
  function resumoSemana(sm, noH, pas, entrada) {
    const p = ease(entrada / DURACAO);
    const c = calculo, ref = diaN(REF), a0 = diaN(c.ini), f = diaN(c.fim), f0 = Math.max(ref, a0);
    const dias = [];
    for (let i = 0; i < 7; i++) {
      const d = somaDias(sm.inicio, i), n = diaN(d);
      const fut = n >= f0 && n <= f, pasD = n >= a0 && n < ref && n <= f;
      const cap = fut ? capDia(d) : 0;
      const dem = fut ? noH.filter((o) => o.dia === n).reduce((t, o) => t + o.a.hh, 0) : 0;
      const pdem = pasD ? pas.filter((o) => o.dia === n).reduce((t, o) => t + o.a.hh, 0) : 0;
      if (i < 6 || dem > 0 || pdem > 0) dias.push({ i, d, fut, pasD, cap, dem, pdem, fora: Math.max(0, dem - cap) });
    }
    const passada = sm.passada;
    const total = sm.total, cap = sm.cap, cabe = total <= cap + 1e-9;
    const diasAcima = dias.filter((x) => x.fora > 1e-9);
    const folga = dias.reduce((t, x) => t + Math.max(0, x.cap - x.dem), 0);
    const W = L.W, x0 = 16, larg = W - 32, y0 = L.topo, altura = 248;
    const icone = (cx, cy, ok, r = 10, neutro = false) => `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${neutro ? C.sec : ok ? C.emDia : C.vencida}"/>`
      + txt(cx, cy + 1, neutro ? 'i' : ok ? '✓' : '!', 14, '#FFFFFF', { negrito: true, alinha: 'middle', base: 'middle' });
    const frase = passada ? `${fmt(sm.totalPas)} HH previstos · semana passada`
      : cabe ? `${fmt(total)} de ${fmt(cap)} HH · sobram ${fmt(cap - total)}` : `${fmt(total)} de ${fmt(cap)} HH · passa ${fmt(total - cap)}`;
    let s = `<rect x="0" y="${y0}" width="${W}" height="${altura}" fill="${C.pagina}"/>`
      + icone(x0 + 10, y0 + 26, cabe, 10, passada) + txt(x0 + 28, y0 + 32, frase, 16, C.titulo, { negrito: true, limite: larg - 28 });
    const topoG = y0 + 82, altG = 86, base = topoG + altG;
    const maxV = Math.max(1, ...dias.map((x) => Math.max(x.dem, x.cap, x.pdem)));
    const yv = (v) => base - (v / (maxV * 1.12)) * altG;
    const banda = larg / dias.length, bw = Math.min(40, banda * 0.62);
    dias.forEach((x, k) => {
      const bx = x0 + k * banda, cx = bx + banda / 2;
      if (!x.fut && !x.pasD) {
        s += `<rect x="${bx + 4}" y="${topoG}" width="${banda - 8}" height="${altG}" rx="4" fill="${C.borda}"/>` + txt(cx, base - 8, 'fora', 14, C.sec, { alinha: 'middle' });
      } else if (x.pasD) {
        if (x.pdem > 0) s += `<rect x="${cx - bw / 2}" y="${yv(x.pdem * p)}" width="${bw}" height="${base - yv(x.pdem * p)}" fill="${CINZA}"/>`
          + txt(cx, yv(x.pdem * p) - 6, fmt(x.pdem), 14, C.sec, { negrito: true, alinha: 'middle' });
        else s += txt(cx, base - 8, 'passado', 14, C.sec, { alinha: 'middle' });
      } else {
        const dentro = Math.min(x.dem, x.cap);
        if (dentro > 0) s += `<rect x="${cx - bw / 2}" y="${yv(dentro * p)}" width="${bw}" height="${base - yv(dentro * p)}" fill="${C.azul}"/>`;
        if (x.fora > 0) s += `<rect x="${cx - bw / 2}" y="${yv(x.dem * p)}" width="${bw}" height="${yv(dentro * p) - yv(x.dem * p)}" fill="${C.vencida}" stroke="#FFFFFF"/>`;
        if (x.cap > 0) s += `<line x1="${bx + 6}" x2="${bx + banda - 6}" y1="${yv(x.cap)}" y2="${yv(x.cap)}" stroke="${C.titulo}" stroke-width="2" stroke-dasharray="4 3"/>`;
        if (x.dem > 0) s += txt(cx, yv(Math.max(x.dem, x.cap) * p) - 6, x.fora > 0 ? `▲ ${fmt(x.dem)}` : fmt(x.dem), 14, x.fora > 0 ? C.vencidaTexto : C.texto, { negrito: true, alinha: 'middle' });
      }
      s += txt(cx, base + 20, NOMES_DIA[x.i], 14, x.fora > 0 ? C.vencidaTexto : x.fut || x.pasD ? C.texto : C.sec, { negrito: true, alinha: 'middle' })
        + txt(cx, base + 38, dois(x.d.getDate()), 14, C.sec, { alinha: 'middle' });
    });
    s += `<line x1="${x0}" x2="${x0 + larg}" y1="${base}" y2="${base}" stroke="${C.bordaAzul}"/>`
      + txt(x0, y0 + 54, passada ? 'HH por dia · cinza = previsto pela periodicidade'
        : `HH por dia · capacidade tracejada: ${fmt(estado.tecnicos * estado.horasUteis)} seg–sex, ${fmt(estado.tecnicos * estado.horasSabado)} sáb`, 14, C.sec, { limite: larg });
    // os dias acima já aparecem em vermelho no gráfico: a frase diz só a ação
    const acao = passada ? ['Previsto pela periodicidade; não é execução', C.sec]
      : !cabe ? [`Mover ${fmt(total - cap)} HH para outra semana e redistribuir os dias`, C.vencidaTexto]
        : diasAcima.length ? [`Remanejar na semana: folga de ${fmt(folga)} HH nos outros dias`, C.atencaoTexto]
          : ['Todos os dias dentro da capacidade', C.emDiaTexto];
    s += txt(x0, y0 + altura - 14, acao[0], 14, acao[1], { negrito: true, limite: larg })
      + `<line x1="0" x2="${W}" y1="${y0 + altura - 0.5}" y2="${y0 + altura - 0.5}" stroke="${C.borda}"/>`;
    return { svg: `<g opacity="${p}">${s}</g>`, altura };
  }

  function desenhaLista(c, entrada) {
    let atr = c.atr, noH = c.noH, pas = c.pas;
    let filtro = 'Todas as semanas do período';
    let sm = null;
    if (estado.semanaSel !== null) {
      sm = c.semanas.find((x) => x.ordem === estado.semanaSel) || null;
      noH = noH.filter((o) => o.iso.ordem === estado.semanaSel);
      pas = pas.filter((o) => o.iso.ordem === estado.semanaSel);
      atr = [];
      if (sm) filtro = `Semana ${sm.rotulo} (${dataCurta(sm.inicio)} a ${dataCurta(somaDias(sm.inicio, 6))}) · clique de novo para limpar`;
    }
    const resumo = sm && estado.variante !== 'nenhum' && (noH.length || pas.length) ? resumoSemana(sm, noH, pas, entrada) : { svg: '', altura: 0 };
    const topo = L.topo + resumo.altura;
    const ordena = (a, b) => a.dia - b.dia || a.a.tag.localeCompare(b.a.tag);
    atr = [...atr].sort(ordena); noH = [...noH].sort(ordena); pas = [...pas].sort(ordena);
    const nA = atr.length, nH = noH.length, nP = pas.length;
    const offH = nA ? nA + 1 : 0, offP = offH + (nH ? nH + 1 : 0);
    const slots = nA + nH + nP + (nA ? 1 : 0) + (nH ? 1 : 0) + (nP ? 1 : 0);
    const rolMax = Math.max(0, slots * L.linha - (L.H - topo) + 6);
    estado.rolagem = Math.min(Math.max(0, estado.rolagem), rolMax);
    const pE = ease(entrada / DURACAO);
    const durL = Math.max(1, DURACAO - 12 * L.passo);
    let s = `<g opacity="${pE}">`
      + txt(16, 30, 'Ocorrências', 20, C.titulo, { negrito: true })
      + txt(16, 54, filtro, 14, estado.semanaSel !== null ? C.azul : C.sec, { limite: L.W - 32 })
      + `<line x1="0" x2="${L.W}" y1="${L.topo - 0.5}" y2="${L.topo - 0.5}" stroke="${C.borda}"/>`
      + (slots === 0 ? txt(L.W / 2, L.topo + 60, 'Nenhuma ocorrência com estes filtros', 16, C.sec, { alinha: 'middle' }) : '')
      + '</g>' + resumo.svg;
    s += `<clipPath id="corteLista"><rect x="0" y="${topo}" width="${L.W}" height="${L.H - topo}"/></clipPath><g clip-path="url(#corteLista)">`;
    const secao = (slot, titulo, cor) => {
      const yy = topo + slot * L.linha - estado.rolagem;
      return txt(16, yy + 32, titulo, 14, cor, { negrito: true, op: pE, limite: L.W - 32 })
        + `<line x1="16" x2="${L.W - 16}" y1="${yy + 42}" y2="${yy + 42}" stroke="${cor}" stroke-width="1.5" opacity="${pE}"/>`;
    };
    if (nA) s += secao(0, `ATRASADAS (${nA})`, C.vencidaTexto);
    if (nH) s += secao(offH, sm ? `ATIVIDADES DA SEMANA (${nH})` : `NO HORIZONTE (${nH})`, C.azul);
    if (nP) s += secao(offP, `PASSADO · PREVISTO PELA PERIODICIDADE (${nP})`, C.sec);
    const linha = (o, slot, tipo) => {
      const yy = topo + slot * L.linha - estado.rolagem;
      if (yy > L.H || yy + L.linha < topo) return '';
      const p = ease((entrada - Math.min(slot, 12) * L.passo) / durL), dy = (1 - p) * 8;
      const a = o.a, dias = o.dia - diaN(REF);
      const nota = tipo === 'p' ? `\n${o.k === -1 ? 'Último serviço registrado na planilha' : 'Inferido pela periodicidade (não é execução confirmada)'}` : '';
      const dica = `TAG: ${a.tag}\nAsset Number: ${a.asset}\nData: ${dataLonga(o.data)}\nÁrea: ${a.area || '—'} · Diretoria: ${a.diretoria || '—'}`
        + (a.diretoria && a.diretoria !== a.diretoriaAba ? ` (na aba ATIVIDADES: ${a.diretoriaAba})` : '')
        + `\n${a.recurso || '—'} · ${a.pessoas ?? '—'} pessoa(s) × ${fmt(a.duracao || 0)} h = ${fmt(a.hh)} HH` + nota;
      const sub = `${SEMANA[o.data.getDay()]} ${dataLonga(o.data)} · ${a.diretoria || 'sem diretoria'}${a.area && a.area !== a.diretoria ? ' · ' + a.area : ''}`;
      const dir = tipo !== 'h' ? `há ${Math.abs(dias)} ${Math.abs(dias) === 1 ? 'dia' : 'dias'}` : dias === 0 ? 'hoje' : `em ${dias} ${dias === 1 ? 'dia' : 'dias'}`;
      return `<g opacity="${p}" transform="translate(0 ${dy})">`
        + `<rect x="0" y="${yy}" width="${L.W}" height="${L.linha}" fill="#FFFFFF" class="ajuda" data-dica="${esc(dica)}"/>`
        + `<rect x="0" y="${yy + 8}" width="3" height="${L.linha - 16}" fill="${tipo === 'a' ? C.vencida : tipo === 'p' ? CINZA : C.bordaAzul}"/>`
        + txt(16, yy + 22, a.tag, 16, tipo === 'p' ? C.sec : C.texto, { negrito: true, limite: L.W - 130 })
        + txt(16, yy + 42, sub, 14, C.sec, { limite: L.W - 128 })
        + txt(L.W - 16, yy + 22, `${fmt(a.hh)} HH`, 16, tipo === 'p' ? C.sec : C.texto, { negrito: true, alinha: 'end' })
        + txt(L.W - 16, yy + 42, dir, 14, tipo === 'a' ? C.vencidaTexto : C.sec, { alinha: 'end' })
        + `<line x1="16" x2="${L.W - 16}" y1="${yy + L.linha - 0.5}" y2="${yy + L.linha - 0.5}" stroke="${C.grade}"/>`
        + '</g>';
    };
    atr.forEach((o, i) => { s += linha(o, i + 1, 'a'); });
    noH.forEach((o, i) => { s += linha(o, i + 1 + offH, 'h'); });
    pas.forEach((o, i) => { s += linha(o, i + 1 + offP, 'p'); });
    s += '</g>';
    if (rolMax > 0) {
      const trilho = L.H - topo - 8;
      const barra = Math.max(18, trilho * (L.H - topo) / Math.max(1, slots * L.linha + 6));
      s += `<rect x="${L.W - 6}" y="${topo + 4}" width="3" height="${trilho}" rx="2" fill="${C.borda}"/>`
        + `<rect x="${L.W - 6}" y="${topo + 4 + (estado.rolagem / rolMax) * (trilho - barra)}" width="3" height="${barra}" rx="2" fill="${C.azul}"/>`;
    }
    const svg = document.getElementById('lista');
    svg.innerHTML = s;
    svg.dataset.rolMax = rolMax;
  }

  // ---------- quadro e animação ----------
  let calculo = calcula();
  let animando = false;
  const entradaAgora = () => (SEM_ANIMACAO ? 1e9 : performance.now() - estado.inicio);
  function desenha() { const e = entradaAgora(); desenhaGrafico(calculo, e); desenhaLista(calculo, e); return e; }
  function anima() {
    if (animando) return;
    animando = true;
    (function quadro() {
      if (desenha() < DURACAO + 30 * 15 + 80) requestAnimationFrame(quadro); else animando = false;
    })();
  }
  function recalcula() {
    calculo = calcula();
    if (!animando) desenha();
  }
  function reinicia() { estado.inicio = performance.now(); estado.rolagem = 0; anima(); }

  // ---------- interação ----------
  document.getElementById('grafico').addEventListener('click', (ev) => {
    const alvo = ev.target.closest('[data-acao]');
    if (alvo && alvo.dataset.acao === 'semana') {
      const ordem = Number(alvo.dataset.ordem);
      estado.semanaSel = estado.semanaSel === ordem ? null : ordem;
    } else {
      estado.semanaSel = null;
    }
    estado.rolagem = 0;
    recalcula();
  });
  document.getElementById('lista').addEventListener('wheel', (ev) => {
    ev.preventDefault();
    estado.rolagem = Math.min(Math.max(0, estado.rolagem + ev.deltaY), Number(ev.currentTarget.dataset.rolMax || 0));
    if (!animando) desenhaLista(calculo, entradaAgora());
  }, { passive: false });

  const palco = document.getElementById('palco');
  const dica = document.getElementById('dica');
  let hoverAlvo = null;
  palco.addEventListener('mousemove', (ev) => {
    const alvo = ev.target.closest('[data-dica]');
    // realce ao passar o mouse na semana (como o "hover" da spec)
    const semana = ev.target.closest('[data-acao="semana"]');
    const ordem = semana ? semana.dataset.ordem : null;
    if (ordem !== hoverAlvo) {
      hoverAlvo = ordem;
      palco.querySelectorAll('rect.alvo').forEach((r) => {
        if (r.dataset.ordem && Number(r.dataset.ordem) !== estado.semanaSel) r.setAttribute('fill', r.dataset.ordem === ordem ? C.pagina : 'transparent');
      });
    }
    if (!alvo) { dica.hidden = true; return; }
    const r = palco.getBoundingClientRect(), fator = r.width / 1600;
    dica.textContent = alvo.dataset.dica;
    dica.hidden = false;
    let x = (ev.clientX - r.left) / fator + 14, yy = (ev.clientY - r.top) / fator + 14;
    if (x + dica.offsetWidth > 1590) x -= dica.offsetWidth + 28;
    if (yy + dica.offsetHeight > 890) yy -= dica.offsetHeight + 28;
    dica.style.left = x + 'px'; dica.style.top = yy + 'px';
  });
  palco.addEventListener('mouseleave', () => { dica.hidden = true; });

  // ---------- parâmetros e período: só campos de digitar (sem controle deslizante) ----------
  // No Power BI: segmentadores de valor único com altura de 64 px (título + caixa; o controle deslizante só aparece com ~100 px)
  // e segmentador de data no modo Entre (Between) para o período.
  const avisoEl = document.getElementById('avisoCampo');
  let avisoTimer = null;
  function avisoCampo(el, msg) {
    const pr = palco.getBoundingClientRect(), r = el.getBoundingClientRect(), fator = pr.width / 1600;
    el.classList.add('invalido');
    avisoEl.textContent = msg; avisoEl.hidden = false;
    avisoEl.style.left = Math.max(8, (r.left - pr.left) / fator) + 'px';
    avisoEl.style.top = ((r.bottom - pr.top) / fator + 4) + 'px';
    clearTimeout(avisoTimer);
    avisoTimer = setTimeout(() => { avisoEl.hidden = true; el.classList.remove('invalido'); }, 3200);
  }
  const num = (el) => Number(String(el.value).replace(',', '.'));
  const fmtNum = (v) => String(v).replace('.', ',');
  // valida número: vazio/texto → valor anterior; fora do intervalo → limite; fora do passo → arredonda
  function campoNumero(id, campo, min, max, passo, regra) {
    const el = document.getElementById(id);
    const corrige = () => {
      let v = num(el), msg = '';
      if (el.value.trim() === '' || !Number.isFinite(v)) { v = estado[campo]; msg = `Digite um número (${regra})`; }
      else if (v < min || v > max) { v = Math.min(max, Math.max(min, v)); msg = `Fora do intervalo: ${regra}`; }
      else if (Math.abs(v / passo - Math.round(v / passo)) > 1e-9) { v = Math.round(v / passo) * passo; msg = `Arredondado: ${regra}`; }
      v = Math.min(max, Math.max(min, Math.round(v / passo) * passo));
      el.value = fmtNum(v);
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
  function mudaHorizonte(v) { caixa.value = v; caixa.dispatchEvent(new Event('change')); }

  // período (de/até): substitui o horizonte; vazio = vale o horizonte. Limites = tabela de datas do controle (1 ano atrás … 371 dias à frente)
  const deEl = document.getElementById('deData'), ateEl = document.getElementById('ateData'), limpaEl = document.getElementById('limpaPeriodo');
  const iso = (d) => `${d.getFullYear()}-${dois(d.getMonth() + 1)}-${dois(d.getDate())}`;
  for (const el of [deEl, ateEl]) { el.min = iso(HIST); el.max = iso(LIMITE); }
  function atualizaPeriodo() {
    const ativo = !!(estado.de || estado.ate);
    limpaEl.hidden = !ativo || estado.modoPeriodo === 'so';
    caixa.disabled = ativo;
    document.getElementById('ctlHorizonte').classList.toggle('inativo', ativo);
    document.getElementById('ctlHorizonte').title = ativo ? 'Ignorado enquanto houver período' : '';
  }
  function lePeriodo(el, campo) {
    let d = el.value ? lerData(el.value) : null;
    if (d && (diaN(d) < diaN(HIST) || diaN(d) > diaN(LIMITE))) {
      d = diaN(d) < diaN(HIST) ? HIST : LIMITE;
      el.value = iso(d); avisoCampo(el, `Fora do alcance: ${dataLonga(HIST)} a ${dataLonga(LIMITE)}`);
    }
    const outro = campo === 'de' ? estado.ate : estado.de;
    if (d && outro && (campo === 'de' ? diaN(d) > diaN(outro) : diaN(d) < diaN(outro))) {
      el.value = estado[campo] ? iso(estado[campo]) : '';
      avisoCampo(el, 'A data inicial não pode passar da final');
      return;
    }
    estado[campo] = d; estado.semanaSel = null;
    atualizaPeriodo(); recalcula();
  }
  deEl.addEventListener('change', () => lePeriodo(deEl, 'de'));
  ateEl.addEventListener('change', () => lePeriodo(ateEl, 'ate'));
  limpaEl.addEventListener('click', () => { deEl.value = ateEl.value = ''; estado.de = estado.ate = null; estado.semanaSel = null; atualizaPeriodo(); recalcula(); });
  function modoPeriodo(m) {
    estado.modoPeriodo = m;
    palco.classList.toggle('periodo-so', m === 'so');
    if (m === 'so' && !estado.de && !estado.ate) {   // "só período": começa preenchido com hoje até o fim do horizonte padrão
      estado.de = REF; estado.ate = somaDias(REF, 7 * 12 - 1);
      deEl.value = iso(estado.de); ateEl.value = iso(estado.ate);
    }
    if (m === 'opcional' && estado.de && estado.ate && diaN(estado.de) === diaN(REF) && diaN(estado.ate) === diaN(somaDias(REF, 83))) {
      estado.de = estado.ate = null; deEl.value = ateEl.value = '';
    }
    estado.semanaSel = null;
    atualizaPeriodo(); recalcula();
  }
  document.querySelectorAll('input[name="periodo"]').forEach((r) => r.addEventListener('change', () => modoPeriodo(r.value)));

  // segmentadores suspensos (Diretoria e Área); sem seleção = todas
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
      const cx = ev.target.closest('input');
      if (!cx) return;
      const v = cx.dataset.v;
      if (v === '__tudo') selecao.clear(); else if (selecao.has(v)) selecao.delete(v); else selecao.add(v);
      aoMudar(); desenhaRaiz();
    });
    document.addEventListener('click', (ev) => {
      if (!ev.composedPath().includes(raiz) && raiz.classList.contains('aberta')) { raiz.classList.remove('aberta'); desenhaRaiz(); }
    });
    return desenhaRaiz;
  }
  let desenhaArea;
  const desenhaDiretoria = suspensa('segDiretoria', 'rotDiretoria', () => diretorias, estado.diretorias, () => {
    const validas = new Set(D.areas.filter((a) => !estado.diretorias.size || estado.diretorias.has(a.diretoria)).map((a) => a.area));
    for (const a of [...estado.areas]) if (!validas.has(a)) estado.areas.delete(a);
    desenhaArea(); estado.semanaSel = null; recalcula();
  });
  desenhaArea = suspensa('segArea', 'rotArea',
    () => D.areas.filter((a) => !estado.diretorias.size || estado.diretorias.has(a.diretoria)).map((a) => a.area),
    estado.areas, () => { estado.semanaSel = null; recalcula(); });
  desenhaDiretoria(); desenhaArea();

  // menu (botões nativos de navegação)
  const MENU = [['Início', 112], ['Visão Operacional', 196], ['Simulação', 132], ['Como usar', 140]];
  const menu = document.getElementById('menu');
  menu.innerHTML = MENU.map(([r, w]) =>
    `<a href="#" style="width:${w}px"${r === 'Simulação' ? ' aria-current="page"' : ''} title="No Power BI: vai para a página ${r}">${r}</a>`).join('');
  menu.addEventListener('click', (ev) => ev.preventDefault());
  document.querySelector('.logo-link').addEventListener('click', (ev) => ev.preventDefault());

  // notas do protótipo (fora da página)
  document.getElementById('mostrarVisuais').addEventListener('change', (ev) => palco.classList.toggle('mostrar-visuais', ev.target.checked));
  document.getElementById('porArea').addEventListener('change', (ev) => { estado.porArea = ev.target.checked; recalcula(); });
  document.getElementById('reverAnimacao').addEventListener('click', reinicia);
  document.getElementById('notaDados').textContent =
    `Dados fictícios: ${D.arquivo} (cópia local de ${D.modificado}), ${D.atividades.length} atividades de balanças; `
    + `referência fixa em ${dataLonga(REF)} (no Power BI: [Data de Referência] = hoje). Atualizar: python -I prototipos/simulacao/gera_dados.py`;

  // escala do palco
  const externo = document.getElementById('palcoExterno');
  function escala() {
    const barra = document.querySelector('.barra-prototipo').offsetHeight;
    const e = Math.max(0.3, Math.min((window.innerWidth - 24) / 1600, (window.innerHeight - barra - 24) / 900));
    palco.style.transform = `scale(${e})`;
    externo.style.width = 1600 * e + 'px';
    externo.style.height = 900 * e + 'px';
  }
  window.addEventListener('resize', escala);
  document.getElementById('notas').addEventListener('toggle', escala);
  escala();

  // parâmetros de teste: ?semanas=52&semana=202648&tecnicos=1
  const q = new URLSearchParams(location.search);
  if (q.get('semanas')) mudaHorizonte(q.get('semanas'));
  if (q.get('periodo') === 'so') { const r = document.querySelector('input[name="periodo"][value="so"]'); r.checked = true; modoPeriodo('so'); }
  if (q.get('de')) { deEl.value = q.get('de'); lePeriodo(deEl, 'de'); }
  if (q.get('ate')) { ateEl.value = q.get('ate'); lePeriodo(ateEl, 'ate'); }
  if (q.get('tecnicos')) { document.getElementById('tecnicos').value = q.get('tecnicos'); document.getElementById('tecnicos').dispatchEvent(new Event('change')); }
  if (q.get('area')) { estado.porArea = true; document.getElementById('porArea').checked = true; }
  if (q.get('semana')) estado.semanaSel = Number(q.get('semana'));
  if (q.get('variante')) { estado.variante = q.get('variante'); const r = document.querySelector(`input[name="variante"][value="${estado.variante}"]`); if (r) r.checked = true; }
  if (q.get('hover')) {
    setTimeout(() => {
      const alvo = palco.querySelector(`rect.alvo[data-ordem="${q.get('hover')}"]`);
      if (!alvo) return;
      const b = alvo.getBoundingClientRect();
      alvo.dispatchEvent(new MouseEvent('mousemove', { bubbles: true, clientX: b.left + b.width / 2, clientY: b.top + b.height * 0.6 }));
    }, 1600);
  }
  // teste automático da validação dos campos: ?valida=1 grava o resultado em #resultadoValida
  if (q.get('valida')) {
    const out = [];
    const tenta = (id, texto) => {
      const el = document.getElementById(id); el.value = texto; el.dispatchEvent(new Event('change'));
      out.push(`${id}: "${texto}" -> ${el.value}`);
    };
    tenta('horizonteNumero', '99'); tenta('horizonteNumero', '0'); tenta('horizonteNumero', '3,7'); tenta('horizonteNumero', 'abc'); tenta('horizonteNumero', '');
    tenta('tecnicos', '11'); tenta('tecnicos', '2,5'); tenta('horasUteis', '7,3'); tenta('horasUteis', '13'); tenta('horasUteis', '-1'); tenta('horasSabado', '5.25');
    deEl.value = '2026-12-01'; lePeriodo(deEl, 'de'); ateEl.value = '2026-11-01'; lePeriodo(ateEl, 'ate'); out.push(`de=${deEl.value} ate="${ateEl.value}" (data final antes da inicial é recusada)`);
    ateEl.value = '2030-01-01'; lePeriodo(ateEl, 'ate'); out.push(`ate fora do alcance -> ${ateEl.value}`);
    const pre = document.createElement('pre'); pre.id = 'resultadoValida'; pre.style.cssText = 'position:fixed;top:40px;left:10px;z-index:99;background:#fff;color:#163247;font:14px Arial;padding:8px;border:1px solid #C5D8EA;'; pre.textContent = out.join('\n'); document.body.appendChild(pre);
  }
  calculo = calcula();
  reinicia();
})();
