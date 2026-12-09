/* Calendário EMPRESAX do modelo (Dim_Feriado do pbip-dual, 03/12/2026; lista = _backup/2026-12-03-feriados/preparado/feriados.py,
   copiada em 03/12/2026). Mesmo formato de [Feriados da Semana Ativa]: data | fator | Tipo | Descrição.
   Tipo = Feriado | Ponte | Meio expediente. Fator = fração do expediente que sobra (0 ou 0,5).
   Rótulo do cabeçalho (curto), calculado na spec a partir do Tipo e da Descrição, sem coluna nova:
     Ponte → "ponte" · Meio expediente → "½ dia" · Feriado → a Descrição se couber em 80 px (Arial 14 negrito), senão "feriado". */
(function () {
  'use strict';
  const LISTA = [
    ['2026-12-07', 0.0, 'Ponte', 'Compensação de N. Sra. da Conceição'],
    ['2026-12-08', 0.0, 'Feriado', 'Nossa Senhora da Conceição'],
    ['2026-12-24', 0.0, 'Ponte', 'Véspera de Natal'],
    ['2026-12-25', 0.0, 'Feriado', 'Natal'],
    ['2026-12-31', 0.0, 'Ponte', 'Véspera de Ano-Novo'],
    ['2027-01-01', 0.0, 'Feriado', 'Ano-Novo - Confraternização Universal'],
    ['2027-02-08', 0.0, 'Ponte', 'Compensação do Carnaval'],
    ['2027-02-09', 0.0, 'Ponte', 'Compensação do Carnaval'],
    ['2027-02-10', 0.0, 'Ponte', 'Quarta-feira de Cinzas'],
    ['2027-03-08', 0.0, 'Feriado', 'Dia Internacional da Mulher'],
    ['2027-03-26', 0.0, 'Feriado', 'Sexta-feira Santa'],
    ['2027-04-21', 0.0, 'Feriado', 'Tiradentes'],
    ['2027-05-01', 0.0, 'Feriado', 'Dia do Trabalho'],
    ['2027-05-27', 0.0, 'Feriado', 'Corpus Christi'],
    ['2027-05-28', 0.0, 'Ponte', 'Compensação de Corpus Christi'],
    ['2027-06-28', 0.0, 'Ponte', 'Compensação de São Pedro'],
    ['2027-06-29', 0.0, 'Feriado', 'São Pedro'],
    ['2027-07-28', 0.0, 'Feriado', 'Adesão do Maranhão à Independência'],
    ['2027-09-06', 0.0, 'Ponte', 'Compensação da Independência do Brasil'],
    ['2027-09-07', 0.0, 'Feriado', 'Independência do Brasil'],
    ['2027-09-08', 0.0, 'Feriado', 'Aniversário de São Luís'],
    ['2027-10-11', 0.0, 'Ponte', 'Compensação de N. Sra. Aparecida'],
    ['2027-10-12', 0.0, 'Feriado', 'N. Sra. Aparecida'],
    ['2027-11-01', 0.0, 'Ponte', 'Compensação de Finados'],
    ['2027-11-02', 0.0, 'Feriado', 'Finados'],
    ['2027-11-15', 0.0, 'Feriado', 'Proclamação da República'],
    ['2027-11-20', 0.0, 'Feriado', 'Consciência Negra'],
    ['2027-12-08', 0.0, 'Feriado', 'N. Sra. da Conceição'],
    ['2027-12-24', 0.0, 'Ponte', 'Compensação de Natal'],
    ['2027-12-25', 0.0, 'Feriado', 'Natal'],
    ['2027-12-31', 0.0, 'Ponte', 'Compensação de Ano-Novo'],
  ].map(([d, fator, tipo, nome]) => ({ d, fator, tipo, nome }));
  const regua = document.createElement('canvas').getContext('2d');
  regua.font = 'bold 14px Arial';
  LISTA.forEach((f) => {
    f.curto = f.tipo === 'Ponte' ? 'ponte' : f.tipo === 'Meio expediente' ? '½ dia' : regua.measureText(f.nome).width <= 74 ? f.nome : 'feriado';
  });
  const porData = new Map(LISTA.map((f) => [f.d, f]));
  window.FERIADOS = { LISTA, porData };
})();
