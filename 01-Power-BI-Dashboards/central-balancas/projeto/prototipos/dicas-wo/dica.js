/* Protótipo dicas-wo (02/12/2026): conteúdo da dica de cada linha (lista do Horizonte e grade da Programação semanal)
   e desenho da dica como o Power BI mostra a dica do Deneb: uma linha por chave (nome à esquerda, valor à direita),
   na ordem em que as chaves foram escritas no objeto do "tooltip" (o Deneb faz Object.entries; ver o rodapé).
   Usado pela página de apresentação (exemplos do rodapé) e pelas duas páginas (horizonte/ e programacao/). */
(function () {
  'use strict';
  const f2 = (n) => String(n).padStart(2, '0');
  const DIA = 86400000;
  const dt = (n) => new Date(n * DIA);
  const NOME_DIA = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'];
  const dCurta = (n) => `${f2(dt(n).getUTCDate())}/${f2(dt(n).getUTCMonth() + 1)}`;
  const dLonga = (n) => `${dCurta(n)}/${dt(n).getUTCFullYear()}`;
  const dn = (s) => { const [a, m, d] = s.split('-').map(Number); return Math.round(Date.UTC(a, m - 1, d) / DIA); };
  const num = (v) => new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 }).format(v);
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

  // status do eAM em português (só "Released" aparece nas 131 WOs não canceladas de 02/12; canceladas ficam fora das linhas)
  const STATUS = {
    'Released': 'liberada', 'Unreleased': 'não liberada', 'On Hold': 'em espera', 'Draft': 'rascunho',
    'Complete': 'concluída', 'Complete - No Charges': 'concluída sem custo', 'Closed': 'fechada',
    'Cancelled': 'cancelada', 'Cancelled By PM': 'cancelada pelo PM', 'Pending Close': 'aguardando fechamento',
  };
  const status = (s) => STATUS[s] || (s ? String(s).toLowerCase() : '');

  // "7 HH (1 pessoa × 7 h)": pessoas = Qtde Técnicos da Quasar; duração = HH da linha ÷ pessoas
  const hhTexto = (hh, pessoas) => {
    const p = pessoas > 0 ? pessoas : 1;
    return `${num(hh)} HH (${p} ${p === 1 ? 'pessoa' : 'pessoas'} × ${num(hh / p)} h)`;
  };
  const onde = (a) => {
    const partes = [a.local, a.area, a.dir !== a.area ? a.dir : null].filter((x) => x && String(x).trim());
    const t = partes.join(' · ');
    return t.length > 60 ? t.slice(0, 59) + '…' : t;
  };
  const plural = (n, um, varios) => `${n} ${n === 1 ? um : varios}`;

  /* Dica proposta de uma linha. l = {
       a: atividade (descL, per, ativo, local, area, dir, pessoas), dn: data da linha (dias desde 1970), hh,
       wo: {no, status, dep, ini, fim, fimData} ou null, visao: 'planejado' | 'ideal',
       coberta: (só linha sem WO) true quando a data já está coberta por WO = Atividade_Ocorrencia[Visao] = "Ideal",
       atrasoDias: > 0 quando atrasada, reagDe: dias (data do plano) quando a WO foi reagendada }
     Ordem: o que é e quando primeiro; o que já está no visual não se repete fora daqui. Linha vazia é omitida. */
  function proposta(l) {
    const a = l.a, d = {};
    const atraso = l.atrasoDias > 0 ? ` · atrasada há ${plural(l.atrasoDias, 'dia', 'dias')}` : '';
    if (l.wo) {
      d['WO'] = `${l.wo.no} · ${status(l.wo.status)}${atraso}${l.reagDe != null ? ` · reagendada (plano: ${dCurta(l.reagDe)})` : ''}`;
    } else if (l.visao === 'ideal' && l.coberta) {
      d['WO'] = `já lançada no eAM (veja na visão Planejado)${atraso}`;
    } else {
      d['WO'] = `ainda sem WO: falta lançar no eAM${atraso}`;
    }
    if (a.descL) d['Atividade'] = a.descL;
    d['Data'] = `${NOME_DIA[dt(l.dn).getUTCDay()]} ${dLonga(l.dn)} · a cada ${a.per} dias${l.wo ? '' : ' (plano do eAM)'}`;
    if (l.wo && l.wo.ini) {
      const fimOutroDia = l.wo.fimData && dn(l.wo.fimData) !== l.dn;
      if (l.wo.fim) {
        d['Início e fim'] = fimOutroDia ? `${l.wo.ini} de ${dCurta(l.dn)} às ${l.wo.fim} de ${dCurta(dn(l.wo.fimData))}` : `${l.wo.ini} às ${l.wo.fim}`;
      } else {                                          // sem Sched Completion: início + duração, e diz que é estimado
        const [h, m] = l.wo.ini.split(':').map(Number), dur = l.hh / (a.pessoas || 1), t = h * 60 + m + Math.round(dur * 60);
        d['Início e fim'] = `${l.wo.ini} às ${f2(Math.floor(t / 60) % 24)}:${f2(t % 60)} (fim estimado: início + ${num(dur)} h)`;
      }
    }
    d['HH'] = hhTexto(l.hh, a.pessoas);
    if (a.ativo) d['Asset Number'] = a.ativo;
    const o = onde(a); if (o) d['Onde'] = o;
    if (l.wo && l.wo.dep) d['Departamento da WO'] = l.wo.dep;
    return d;
  }

  // dica como o Power BI desenha (tabela nome × valor). titulo opcional só para a página de apresentação.
  function html(obj) {
    return '<table class="dica-pbi"><tbody>' + Object.entries(obj).map(([k, v]) => `<tr><th>${esc(k)}</th><td>${esc(v)}</td></tr>`).join('') + '</tbody></table>';
  }
  // marca usada em data-dica: "§" + JSON = dica chave–valor; texto puro = dica de texto (como já era)
  const attr = (obj) => esc('§' + JSON.stringify(obj));
  const ler = (s) => (s && s.charAt(0) === '§' ? JSON.parse(s.slice(1)) : null);

  // jargão → português simples (só nas dicas dos segmentos do gráfico do Horizonte)
  const JARGAO = [
    [/Próxima Execução da Quasar/g, 'próxima execução no eAM'], [/grade da Quasar/g, 'plano do eAM'], [/Grade da Quasar/g, 'Plano do eAM'],
    [/Sched Start/g, 'data programada'], [/Sched/g, 'data programada'], [/Quasar/g, 'eAM'],
  ];
  const jargao = (t) => JARGAO.reduce((s, [r, n]) => s.replace(r, n), String(t));

  window.DicaWO = { proposta, html, attr, ler, status, hhTexto, jargao, STATUS, JARGAO, dLonga, dCurta, NOME_DIA };
})();
