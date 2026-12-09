import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cap_proto as c
L = [
 ("home", "#final", "shots/p_home.png"),
 ("arvore-rotas", "?versao=atual&exemplo=inicial", "shots/p_arvore_atual.png"),
 ("arvore-rotas", "?versao=nova&exemplo=a1a2", "shots/p_arvore_rotas_a1a2.png"),
 ("arvore-rotas", "?versao=nova&exemplo=clique", "shots/p_arvore_rotas_clique.png"),
 ("simulacao", "", "shots/p_sim_12.png"),
 ("simulacao", "?semanas=52", "shots/p_sim_52.png"),
 ("simulacao", "?semanas=12&semana=202648", "shots/p_sim_semana.png"),
 ("simulacao", "?de=2026-09-01&ate=2026-12-31", "shots/p_sim_periodo.png"),
 ("cabecalho", "?pagina=vo&estado=antes&captura=1", "shots/p_cab_vo_antes.png"),
 ("cabecalho", "?pagina=vo&estado=depois&var=A&captura=1", "shots/p_cab_vo_depois.png"),
 ("cabecalho", "?pagina=inicio&estado=depois&var=A&captura=1", "shots/p_cab_inicio_depois.png"),
 ("cabecalho", "?pagina=sim&estado=depois&var=A&captura=1", "shots/p_cab_sim_depois.png"),
]
for a in L: c.captura(*a)
