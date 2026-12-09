// Dados fictícios da cópia local da planilha de controle (CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx, gravada em 26/10/2026 16:05),
// referência 27/10/2026, só ativos manuteníveis. Contagem refeita com o script de referência do projeto
// (scratchpad simulacao/ref22.py adaptado para 27/10). No Power BI os números vêm das medidas; aqui só servem para dar
// conteúdo real aos blocos e ver o encaixe do cabeçalho novo.
window.DADOS = {
  arquivo: 'CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx',
  copia: '26/10/2026 16:05',
  referencia: '27/10/2026',
  balancas: { total: 60, vencidas: 8, semana: 0, ate30: 0, emDia: 52 },
  pesos: { total: 327, vencidas: 2, semana: 57, ate30: 57, emDia: 268 },
  // árvore: diretoria > área (balanças manuteníveis)
  arvore: [
    ['REDUÇÃO', 27, [['ELETRODOS', 15], ['LINGOTAMENTO', 10], ['ABC', 2]]],
    ['REFINARIA', 21, [['LABORATORIO', 13], ['CALCINAÇÃO', 4], ['MOAGEM', 4]]],
    ['PORTO', 8, [['PORTO', 6], ['RETROPORTO', 2]]],
    ['PAE', 4, [['AMBULATORIO', 2], ['PORTARIA', 2]]],
  ],
  // simulação, horizonte de 12 semanas, 1 técnico, 7 h seg–sex, 5 h sábado
  simulacao: { semanas: 12, fim: '18/01/2027', ocorrencias: 36, hh: 171.5, capacidade: 480, saldo: 308.5,
               atrasadas: 28, hhAtrasadas: 149.5, saldoComAtrasadas: 159 },
};
