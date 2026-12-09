// Modo apresentação das demos do portfólio.
// Esconde a faixa "Protótipo para aprovação" e as notas técnicas (feitas para quem aprovava o protótipo),
// mostra um atalho de volta ao portfólio e um cartão "O que testar".
// Liga com ?apresentacao na URL e continua ligado ao navegar entre as páginas da mesma aba.
(function () {
  var CHAVE = 'portfolioApresentacao';
  var q = new URLSearchParams(location.search);
  try {
    if (q.has('apresentacao')) sessionStorage.setItem(CHAVE, q.get('apresentacao') === '0' ? '0' : '1');
  } catch (e) {}
  var ligado;
  try { ligado = sessionStorage.getItem(CHAVE) === '1'; } catch (e) { ligado = q.has('apresentacao'); }

  var src = document.currentScript && document.currentScript.src;
  var raiz = src ? src.replace(/assets\/apresentacao\.js.*$/, '') : '/';

  var DICAS = [
    ['central-balancas/projeto/prototipos/home/', 'Central de Balanças · Início', ['Use o menu do topo para navegar entre as páginas do relatório.', 'Clique em "Abrir Visão Operacional" ou num dos cartões.']],
    ['prototipos/v3-programacao/', 'Central de Balanças · Programação semanal', ['Use as setas e o botão Hoje para mudar de semana.', 'Alterne entre Ideal e Planejado.', 'Filtre por Diretoria e Área.', 'Clique em Exportar para ver a tabela que seria exportada.']],
    ['prototipos/simulacao-dual/', 'Central de Balanças · Demanda × capacidade', ['Clique numa semana do gráfico para ver o resumo.', 'Alterne entre Ideal e Planejado.', 'Mude técnicos e horas por dia: a capacidade é recalculada.']],
    ['prototipos/visao-rotas/', 'Central de Balanças · Visão Operacional', ['Clique numa linha da árvore para filtrar a página.', 'Use + e − para abrir diretorias e áreas.', 'Passe o mouse numa coluna da agenda.', 'Busque uma TAG, por exemplo EQ-101-BAL-01.']],
    ['prototipos/certificados/', 'Central de Balanças · Certificados', ['Clique num cartão (Vencidas, Vence em breve, Em dia) para filtrar.', 'Clique no cabeçalho da tabela para ordenar.', 'Busque uma TAG ou filtre por Diretoria e Área.']],
    ['prototipos/atividades-eam/', 'Central de Balanças · Atividades eAM', ['Clique numa linha para ver as WOs da atividade.', 'Clique nos gráficos para filtrar a página (filtro cruzado).']],
    ['prototipos/simulacao/', 'Central de Balanças · Simulação', ['Mude os parâmetros e veja a carga semanal se recalcular.']],
    ['Central-Contratada-A/prototipos/visao-geral/', 'Central de Contratos · Visão geral', ['Passe o mouse num contrato para ver OC, vigência e acumulado.', 'Clique numa frente para abrir a análise dela.', 'Troque o fechamento no seletor do topo.']],
    ['Central-Contratada-A/prototipos/tanques-vasos/', 'Central de Contratos · Tanques e Vasos', ['Clique num item para destacá-lo na lista.', 'Filtre por área e troque o fechamento.']],
    ['Central-Contratada-A/prototipos/frentes/', 'Central de Contratos · Outras frentes', ['Use o menu do topo para trocar de frente.', 'Troque o fechamento no seletor do topo.']],
    ['dashboard-consumo-pintura/projeto/prototipos/visao-geral/', 'Consumo do Contrato de Pintura', ['Clique numa coluna para filtrar o mês.', 'Clique numa área para destacá-la.', 'Mude o período, a área ou busque uma TAG.']],
    ['controle-andaimes/projeto/prototipos/visao-mensal/', 'Controle de Andaimes', ['Troque de página: Visão Mensal, Permanência, Áreas e Documentação.', 'Clique num mês para filtrar a página.', 'Clique no nome de um grupo de cobrança para filtrar por ele.', 'Busque uma TAG.']],
    ['rotina-visao-geral/', 'Gerenciamento da Rotina', ['Passe o mouse numa célula para ver realizado e meta.', 'Clique numa pessoa ou área para filtrar.', 'Alterne entre Semana e Mês.']],
    ['escopo-kaizen-app-andaimes/mvp-html/', 'Cobrança de Andaimes · App do Kaizen', ['Escolha um perfil e clique em Entrar (o login é simulado).', 'Registre a decisão de desmontar ou manter cada andaime.', 'Nada é gravado fora deste navegador.']],
    ['prototipo-retirada-oleo-graxa', 'Controle de Materiais da Lubrificação', ['Protótipo visual estático: os filtros não respondem.', 'Passe o mouse nos gráficos para ver os valores.', 'Em vermelho: a TAG que destoa em volume e um registro de teste do formulário.']],
    ['Sorteador_Plantao', 'Sorteador de Plantão', ['Clique em "Sortear escala 2027".', 'Veja as abas Calendário, Resumo por pessoa e Regras.', 'Use Baixar Excel para exportar a escala.']],
    ['grafico_horizonte_v6', 'Balanceamento da Calibração', ['Cada barra é a carga de calibração de uma semana.', 'A linha tracejada é o teto de 35 HH: nenhuma semana passa dele.']],
    ['fluxograma-melhoria-antes-depois', 'Cobrança de Andaimes · Antes e depois', ['Compare as duas colunas: o fluxo de hoje e o fluxo com o relatório de envio.', 'Os blocos tracejados se repetem para cada área.']],
    ['fluxograma-fluxo-atual', 'Cobrança de Andaimes · Fluxo atual', ['Role para ver o fluxo completo e os pontos de falha marcados.']]
  ];
  var item = null;
  for (var i = 0; i < DICAS.length; i++) if (location.pathname.indexOf(DICAS[i][0]) !== -1) { item = DICAS[i]; break; }

  var CSS = [
    'html.modo-apresentacao body > header.barra-prototipo, html.modo-apresentacao body > header.barra,',
    'html.modo-apresentacao body > footer.rodape, html.modo-apresentacao body > footer#rodape,',
    'html.modo-apresentacao body > details.rodape { display: none !important; }',
    '.ap-barra{position:fixed;left:12px;bottom:12px;z-index:2147483000;display:flex;gap:4px;align-items:center;flex-wrap:wrap;',
    'background:#17202A;color:#fff;border-radius:999px;padding:5px;font:600 13px/1.2 "Segoe UI",system-ui,Arial,sans-serif;box-shadow:0 6px 20px rgba(0,0,0,.25)}',
    '.ap-barra a,.ap-barra button{font:inherit;color:#fff;text-decoration:none;background:transparent;border:0;cursor:pointer;padding:8px 12px;border-radius:999px}',
    '.ap-barra a:hover,.ap-barra button:hover{background:rgba(255,255,255,.14)}',
    '.ap-barra .ap-selo{padding:8px 12px;color:#9FC3EA;font-weight:600}',
    '.ap-dicas{position:fixed;right:12px;bottom:12px;z-index:2147483000;width:300px;max-width:calc(100vw - 24px);background:#fff;color:#17202A;',
    'border:1px solid #DDE3E8;border-top:4px solid #0057A5;border-radius:12px;box-shadow:0 10px 30px rgba(0,0,0,.18);',
    'font:14px/1.45 "Segoe UI",system-ui,Arial,sans-serif;padding:14px 16px 12px;animation:apEntra .45s ease}',
    '.ap-dicas h2{font-size:12px;font-weight:700;color:#0057A5;margin:0 0 2px;letter-spacing:0}',
    '.ap-dicas h3{font-size:15px;margin:0 0 8px;color:#17202A}',
    '.ap-dicas ol{margin:0;padding-left:20px}.ap-dicas li{margin:3px 0}',
    '.ap-dicas .ap-fechar{position:absolute;top:6px;right:6px;width:32px;height:32px;border:0;background:transparent;font-size:20px;color:#66727E;cursor:pointer;border-radius:8px}',
    '.ap-dicas .ap-fechar:hover{background:#F5F7F9}',
    '.ap-abrir{position:fixed;right:12px;bottom:12px;z-index:2147483000;border:0;background:#0057A5;color:#fff;font:600 13px "Segoe UI",system-ui,Arial,sans-serif;padding:10px 14px;border-radius:999px;cursor:pointer;box-shadow:0 6px 20px rgba(0,0,0,.25)}',
    '.ap-barra :focus-visible,.ap-dicas :focus-visible,.ap-abrir:focus-visible{outline:3px solid #9FC3EA;outline-offset:2px}',
    '@keyframes apEntra{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}',
    '@media (prefers-reduced-motion: reduce){.ap-dicas{animation:none}}',
    '@media print{.ap-barra,.ap-dicas,.ap-abrir{display:none!important}}'
  ].join('\n');
  var estilo = document.createElement('style');
  estilo.textContent = CSS;
  (document.head || document.documentElement).appendChild(estilo);
  if (ligado) document.documentElement.classList.add('modo-apresentacao');

  function avisarRedimensionar() { try { window.dispatchEvent(new Event('resize')); } catch (e) {} }

  function montar() {
    if (!ligado || document.querySelector('.ap-barra')) return;
    var barra = document.createElement('div');
    barra.className = 'ap-barra';
    barra.setAttribute('role', 'navigation');
    barra.setAttribute('aria-label', 'Portfólio');
    barra.innerHTML = '<a href="' + raiz + 'index.html#cases">← Portfólio</a><span class="ap-selo">Dados fictícios</span><button type="button" class="ap-notas">Ver notas técnicas</button>';
    document.body.appendChild(barra);
    barra.querySelector('.ap-notas').addEventListener('click', function () {
      try { sessionStorage.setItem(CHAVE, '0'); } catch (e) {}
      ligado = false;
      document.documentElement.classList.remove('modo-apresentacao');
      barra.remove();
      var d = document.querySelector('.ap-dicas, .ap-abrir'); if (d) d.remove();
      avisarRedimensionar();
      window.scrollTo(0, 0);
    });
    if (!item) return;
    var abrir = document.createElement('button');
    abrir.type = 'button'; abrir.className = 'ap-abrir'; abrir.textContent = 'O que testar?';
    var card = document.createElement('div');
    card.className = 'ap-dicas'; card.setAttribute('role', 'note');
    var lis = item[2].map(function (t) { var li = document.createElement('li'); li.textContent = t; return li.outerHTML; }).join('');
    card.innerHTML = '<button type="button" class="ap-fechar" aria-label="Fechar dicas">×</button><h2>O que testar</h2><h3></h3><ol>' + lis + '</ol>';
    card.querySelector('h3').textContent = item[1];
    var pequeno = window.innerWidth < 700;
    document.body.appendChild(pequeno ? abrir : card);
    card.querySelector('.ap-fechar').addEventListener('click', function () { card.replaceWith(abrir); abrir.focus(); });
    abrir.addEventListener('click', function () { abrir.replaceWith(card); card.querySelector('.ap-fechar').focus(); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { montar(); avisarRedimensionar(); });
  else { montar(); avisarRedimensionar(); }
  window.addEventListener('load', avisarRedimensionar);
})();
