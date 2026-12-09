// Protótipo da Início com a ilustração da balança integradora de correia.
// As fórmulas da ilustração espelham deneb/ilustracao-balanca.json (sinais secs, vel, cx, yb, beltY).
const NS = 'http://www.w3.org/2000/svg';
const palco = document.getElementById('palco'), externo = document.getElementById('externo');
const $ = id => document.getElementById(id);

function div(cls, css, html) {
  const d = document.createElement('div'); d.className = cls; Object.assign(d.style, css);
  if (html) d.innerHTML = html; palco.appendChild(d); return d;
}
function ajusta() {
  const e = Math.min(innerWidth / 1600, (innerHeight - 260) / 900, 1.6);
  palco.style.transform = `scale(${e})`; externo.style.width = 1600 * e + 'px'; externo.style.height = 900 * e + 'px';
}
addEventListener('resize', ajusta);

// ---- topo (nativo) ----
div('v tipo-nativo', { left: '24px', top: '20px', width: '114px', height: '77px' }, '<img src="empresax-assinatura-cor-456.png" alt="Assinatura EMPRESAX" style="width:100%;height:100%;object-fit:contain">');
div('v traco', { left: '150px', top: '25px', width: '1px', height: '66px' });
div('v descritor', { left: '159px', top: '20px', width: '124px', height: '77px' }, 'Central de<br>Balanças');
const menu = [['Início', 96, 1], ['Visão Operacional', 170, 0], ['Simulação', 112, 0], ['Como usar', 112, 0]];
let mx = 1576 - menu.reduce((s, m) => s + m[1], 0) - 8 * 3;
for (const [r, l, at] of menu) { div('v tipo-nativo menu-b' + (at ? ' at' : ''), { left: mx + 'px', top: '36px', width: l + 'px', height: '44px' }, r); mx += l + 8; }
div('etq', { left: '24px', top: '0' }, 'Nativo: assinatura, traço, descritor, menu');
div('etq', { left: '24px', top: '100px' }, 'Deneb: herói + ilustração + painéis + cartões (1 visual)');

// ---- corpo da Início: um só visual Deneb (x 24, y 120, 1552 x 756) ----
const corpo = div('v tipo-deneb', { left: '24px', top: '120px', width: '1552px', height: '756px' });
const svg = document.createElementNS(NS, 'svg');
svg.setAttribute('width', 1552); svg.setAttribute('height', 756); svg.setAttribute('viewBox', '0 0 1552 756');
corpo.appendChild(svg);

function el(tag, attrs, parent) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  (parent || svg).appendChild(e); return e;
}
const G = parent => el('g', {}, parent);
const R = (parent, x, y, w, h, fill, r = 0, o = {}) => el('rect', Object.assign({ x, y, width: w, height: h, fill, rx: r }, o), parent);
const T = (parent, x, y, s, size, fill, o = {}) => {
  const t = el('text', { x, y, 'font-size': size, fill, 'font-weight': o.b === false ? 'normal' : 'bold', 'text-anchor': o.a || 'start', 'dominant-baseline': 'middle' }, parent);
  t.textContent = s; return t;
};

// referência de 29/10/2026 (60 balanças, 326 pesos ativos)
const D = { vB: 7, vP: 2, a30B: 0, a30P: 57, sem: 57, tB: 60, tP: 326, eB: 53, eP: 267 };
const pt = n => Math.round(n).toLocaleString('pt-BR');
const pt1 = n => n.toLocaleString('pt-BR', { minimumFractionDigits: 1, maximumFractionDigits: 1 });

// ---- herói ----
const HA = 320;
const gHero = G(svg);
R(gHero, 0, 0, 1552, HA, '#0057A5', 10);
T(gHero, 48, 56, 'SITUAÇÃO EM 29/10/2026', 14, '#CFE0F1');
const tNum = T(gHero, 46, 130, '', 56, '#FFFFFF');
const tL1 = T(gHero, 48, 172, '', 16, '#FFFFFF', { b: false });
const tL2 = T(gHero, 48, 204, '', 16, '#CFE0F1', { b: false });
{ const gBt = G(gHero); gBt.setAttribute('data-pagina', 'Visão Operacional');
R(gBt, 48, 236, 300, 52, '#FFFFFF', 6);
T(gBt, 198, 262, 'Abrir Visão Operacional  →', 16, '#0057A5', { a: 'middle' }); }

// ---- ilustração: balança integradora de correia ----
const cx = 1552 - 300, yb = HA - 40, beltY = yb - 110, vel = 48;
const ill = G(gHero);
R(ill, cx - 180, yb, 360, 3, '#FFFFFF', 0, { opacity: .32 });
el('path', { d: `M${cx - 185},${beltY - 128}L${cx - 105},${beltY - 128}L${cx - 125},${beltY - 38}L${cx - 165},${beltY - 38}Z`, fill: 'rgba(255,255,255,0.18)', stroke: '#FFFFFF', 'stroke-width': 2, 'stroke-linejoin': 'round' }, ill);
const queda = [-6, 5, -2, 7].map(dx => ({ dx, n: el('circle', { r: 3.6, fill: '#FFFFFF' }, ill) }));
for (const dx of [-150, -90]) R(ill, cx + dx - 1, beltY + 22, 2, yb - beltY - 22, '#FFFFFF', 0, { opacity: .55 });
for (const dx of [-150, -90, 30, 90, 150]) el('circle', { cx: cx + dx, cy: beltY + 16, r: 6.9, fill: '#FFFFFF', opacity: .9 }, ill);
for (const dx of [-50, -12]) R(ill, cx + dx - 2, beltY + 30, 4, yb - beltY - 30, '#FFFFFF', 0, { opacity: .55 });
R(ill, cx - 180, beltY, 360, 10, '#FFFFFF', 5, { opacity: .95 });
const trav = Array.from({ length: 12 }, () => R(ill, 0, beltY + 1, 3, 8, '#0057A5', 0, { opacity: .55 }));
const monte = el('path', { fill: '#FFFFFF', opacity: .88 }, ill);
R(ill, cx - 62, beltY + 11, 64, 6, '#CFE0F1', 2);
const celulas = [-56, -18].map(dx => R(ill, cx + dx, beltY + 17, 12, 14, '#FFFFFF', 2));
const fio = [[cx - 30, beltY + 31, cx - 30, yb - 36], [cx - 30, yb - 36, cx + 16, yb - 36]].map(([x1, y1, x2, y2]) =>
  el('line', { x1, y1, x2, y2, stroke: '#CFE0F1', 'stroke-width': 2, 'stroke-dasharray': '6 6' }, ill));
T(ill, cx - 30, yb + 20, 'célula de carga', 14, '#CFE0F1', { a: 'middle', b: false });
R(ill, cx + 16, yb - 76, 164, 70, '#00315E', 4);
T(ill, cx + 30, yb - 58, 'TOTAL ACUMULADO', 14, '#CFE0F1');
const tTotal = T(ill, cx + 30, yb - 30, '', 20, '#FFFFFF');

function quadroIlustracao(secs) {
  queda.forEach((q, k) => {
    const p = (secs * 2.5 + k / 4) % 1;
    q.n.setAttribute('cx', cx - 145 + q.dx); q.n.setAttribute('cy', beltY - 36 + 24 * p); q.n.setAttribute('opacity', 1 - p ** 3);
  });
  trav.forEach((n, k) => n.setAttribute('x', cx - 180 + ((k * 30 + vel * secs) % 360)));
  let d = '';
  for (let i = 0; i <= 360; i += 4) {
    const env = Math.min(1, i / 24) * Math.min(1, (360 - i) / 40);
    const h = env * (16 + 10 * Math.sin((i - vel * secs) * 2 * Math.PI / 120));
    d += (i ? 'L' : 'M') + (cx - 180 + i) + ',' + (beltY - h);
  }
  monte.setAttribute('d', d + `L${cx + 180},${beltY}L${cx - 180},${beltY}Z`);
  const pisca = .7 + .3 * Math.sin(secs * 2 * Math.PI * 1.2);
  celulas.forEach(c => c.setAttribute('opacity', pisca));
  fio.forEach(f => f.setAttribute('stroke-dashoffset', -secs * 40));
  tTotal.textContent = pt1(12480 + 1.8 * secs) + ' t';
}

// ---- painéis (balanças | pesos) ----
const gPan = G(svg);
function painel(x, titulo, tot, v, a30, em) {
  const w = 768, y = 336, h = 220, g = G(gPan);
  R(g, x, y, w, h, '#FFFFFF', 6, { stroke: '#E3EBF0' });
  T(g, x + 24, y + 36, titulo, 20, '#123E60');
  T(g, x + 24, y + 84, Math.round(100 * em / tot) + '% em dia', 40, '#17694F');
  T(g, x + 24, y + 124, `${pt(tot)} ativos no total`, 16, '#566978', { b: false });
  const bx = x + 24, bw = w - 48, by = y + 150; let cur = bx;
  [[v, '#D84A52'], [a30, '#C2820F'], [em, '#239874']].forEach(([n, c]) => {
    const lw = bw * n / tot; if (n) { R(g, cur, by, lw, 16, c); cur += lw; }
  });
  T(g, bx, by + 40, `${pt(v)} vencidas`, 14, '#B83740');
  T(g, bx + 200, by + 40, `${pt(a30)} em até 30 dias`, 14, '#8A5A00');
  T(g, bx + 440, by + 40, `${pt(em)} em dia`, 14, '#17694F');
}
painel(0, 'Balanças', D.tB, D.vB, D.a30B, D.eB);
painel(784, 'Pesos padrão', D.tP, D.vP, D.a30P, D.eP);

// ---- cartões do menu ----
const gCar = G(svg);
[['Visão Operacional', 'Situação por área, agenda e próximas calibrações'], ['Simulação', 'A demanda de HH cabe na capacidade?'], ['Como usar', 'Filtros, cartões e dicas em 1 minuto']].forEach(([n, d], i) => {
  const w = (1552 - 2 * 16) / 3, x = i * (w + 16), y = 572, h = 184, g = G(gCar);
  g.setAttribute('data-pagina', n);
  R(g, x, y, w, h, '#FFFFFF', 6, { stroke: '#E3EBF0' });
  T(g, x + 24, y + 44, n, 20, '#123E60');
  T(g, x + 24, y + 84, d, 16, '#566978', { b: false });
  T(g, x + 24, y + h - 36, 'Abrir  →', 16, '#0057A5');
});

// ---- tempo e entrada (espelha t0/t/duracaoEntrada do Vega) ----
let t0 = performance.now();
const ease = p => 1 - Math.pow(1 - Math.max(0, Math.min(1, p)), 3);
function desenha(now) {
  const animar = $('animar').checked, dur = $('entrada').checked ? 1200 : 0;
  const ms = now - t0, entrada = dur > 0 ? ms : 1e9;
  const pH = dur ? ease(entrada / (dur * .5)) : 1, pN = dur ? ease((entrada - dur * .1) / (dur * .8)) : 1, pP = dur ? ease((entrada - dur * .25) / (dur * .6)) : 1;
  gHero.setAttribute('opacity', pH); gHero.setAttribute('transform', `translate(0 ${(1 - pH) * 12})`);
  gPan.setAttribute('opacity', pP); gCar.setAttribute('opacity', pP);
  tNum.textContent = pt((D.vB + D.vP) * pN) + ' ativos vencidos';
  tL1.textContent = `${pt(D.vB * pN)} balanças · ${pt(D.vP * pN)} pesos padrão precisam de calibração`;
  tL2.textContent = `${pt((D.a30B + D.a30P) * pN)} vencem nos próximos 30 dias · ${pt(D.sem * pN)} nesta semana`;
  quadroIlustracao(animar ? ms / 1000 : 0);
}
(function laco(now) { desenha(now); requestAnimationFrame(laco); })(t0);
$('rever').onclick = () => { t0 = performance.now(); };
$('tipos').onchange = e => document.body.classList.toggle('mostrar-tipos', e.target.checked);
if (location.hash === '#final') $('entrada').checked = false;  // captura de tela sem esperar a entrada
ajusta();
