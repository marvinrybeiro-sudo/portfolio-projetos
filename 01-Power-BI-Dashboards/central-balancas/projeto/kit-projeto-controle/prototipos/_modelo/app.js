// Protótipo: escala o palco 1600 × 900 para a janela e desenha um exemplo clicável (cartões que filtram).
// Reproduza só o que o Deneb/nativo consegue; registre no rodapé o que vira Deneb e o que vira nativo.
(function () {
  const palco = document.getElementById('palco');
  const area = palco.parentElement;

  function escalar() {
    const e = Math.min(area.clientWidth / 1600, area.clientHeight / 900);
    palco.style.setProperty('--escala', e);
  }
  window.addEventListener('resize', escalar);
  escalar();

  // Dados de demonstração vêm de dados.js (gerado a partir da cópia local; fora do Git).
  const dados = (window.DADOS && window.DADOS.cartoes) || [
    { id: 'vencida', titulo: 'Vencidas', numero: 0, cor: 'var(--status-critico)' },
    { id: 'semana', titulo: 'Esta semana', numero: 0, cor: 'var(--status-atencao)' },
    { id: 'ate_n', titulo: 'Até 30 dias', numero: 0, cor: 'var(--status-atencao)' },
    { id: 'em_dia', titulo: 'Em dia', numero: 0, cor: 'var(--status-ok)' },
  ];
  const raiz = document.getElementById('cartoes');
  let selecionado = null;

  function desenhar() {
    raiz.innerHTML = '';
    dados.forEach(d => {
      const el = document.createElement('div');
      el.className = 'cartao';
      el.setAttribute('role', 'button');
      el.setAttribute('tabindex', '0');
      el.setAttribute('aria-pressed', String(selecionado === d.id));
      el.innerHTML = `<div class="titulo">${d.titulo}</div><div class="numero" style="color:${d.cor}">${d.numero}</div><div class="detalhe">${d.detalhe || ''}</div>`;
      el.addEventListener('click', () => { selecionado = selecionado === d.id ? null : d.id; desenhar(); });  // 2º clique limpa
      raiz.appendChild(el);
    });
  }
  desenhar();
})();
