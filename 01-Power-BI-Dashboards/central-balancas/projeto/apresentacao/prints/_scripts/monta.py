"""Copia e numera as imagens em apresentacao/prints e gera inventario.json (usado pelo LEIA-ME e pelo contato.html)."""
import json, shutil, pathlib
from PIL import Image
AQUI = pathlib.Path(__file__).resolve().parent
S, DN, K = AQUI / "shots", AQUI / "deneb_png", pathlib.Path("C:/Users/usuario/Downloads/CentralBalancas/design-system-empresax/kit/miniaturas")
DEST = pathlib.Path("C:/Users/usuario/Downloads/CentralBalancas/apresentacao/prints")

R = "render Deneb com dados reais"
C = "composição (renders Deneb + nativos representados), não é print do Desktop"
P = "protótipo HTML aprovado"
PN = "protótipo HTML (aprovação não localizada nos arquivos)"
D = "diagrama"
DS = "design system"
# (slug, origem do arquivo, data, etapa, descrição, tipo, observação)
L = [
 ("00-linha-do-tempo", S / "d05.png", "19/10 a 23/11/2026", "todas", "Linha do tempo com os 9 marcos do projeto", D, ""),
 ("01-antes-planilhas-e-arquivos-soltos", S / "d01.png", "19/10/2026", "0 e 1", "O antes: planilha de controle, db_Balancas_Pesos e Assets alimentando um PBIX; visuais nativos previstos", D, "Redesenhado a partir do CLAUDE.md e do ADR-001; não existe print do relatório antigo nos arquivos."),
 ("02-arquitetura-fontes-ao-relatorio", S / "d02.png", "estado de 23/11/2026", "1 a 7", "Fluxo atual: planilha de controle e Orbit/eAM, Power Query, modelo, páginas Deneb e nativas, App pendente", D, ""),
 ("03-modelo-semantico-tabelas-e-relacoes", S / "d03.png", "estado de 23/11/2026", "2", "Tabelas e as 10 relações do modelo, lidas do relationships.tmdl", D, "Substitui o print do Modo Modelo do Desktop (ver LEIA-ME)."),
 ("04-arvore-de-ativos-render", DN / "arvore.png", "19/10/2026 (spike); estado atual", "4", "Árvore Diretoria › Área › Balança › Peso em Vega (Deneb), estado inicial, 2x de 770 × 612", R, "Dados: planilha de controle (cópia local de 19/11), referência 23/11/2026."),
 ("05-arvore-expandida-peso-compartilhado", DN / "arvore-expandida.png", "19/10/2026 (spike); estado atual", "4 e 6", "Árvore com REFINARIA › CALCINAÇÃO › A-1 aberta (pesos compartilhados com a A-2), 2x de 770 × 612", R, "Estado forçado pelo sinal `alternados`; no Desktop equivale a clicar nos +."),
 ("06-cartoes-de-situacao-render", DN / "cartoes.png", "19/10/2026", "5", "Quatro cartões clicáveis: Vencidas, Esta semana, Até 30 dias, Em dia; 2x de 1552 × 132", R, ""),
 ("07-cartoes-cartao-vencidas-selecionado", DN / "cartoes-vencidas.png", "20/10/2026", "6", "Estado selecionado do cartão (fundo escuro na cor do status), 2x de 1552 × 132", R, "Estado forçado pelo sinal `selecionada`."),
 ("08-agenda-semanal-render", DN / "agenda.png", "19/10/2026", "5 e 6", "Agenda por semana ISO com coluna Atrasadas e marcador '+N sem.'; 2x de 754 × 220", R, "O Desktop mostra rolagem lateral; o render é só o primeiro quadro."),
 ("09-lista-de-calibracoes-render", DN / "lista.png", "19/10/2026", "5 e 6", "Lista com atrasadas no topo e separador 'A VENCER'; 2x de 754 × 304", R, "Possível defeito visual: o selo 'A VENCER' encosta no texto da última linha atrasada (ver relatório)."),
 ("10-pagina-visao-operacional-composicao", S / "c-visao-operacional.png", "19/10 a 20/10/2026; estado de 23/11", "5, 6 e 6b", "Página Visão Operacional: renders Deneb nas posições do PBIP e segmentadores/botões nativos representados", C, "A página salva no PBIP não tem o menu do topo; segmentador 'Vínculo dos pesos' já foi retirado."),
 ("11-prototipo-simulacao-12-semanas", S / "p_sim_12.png", "21/10/2026", "6d", "Protótipo aprovado da Simulação: demanda × capacidade, 12 semanas (dados de 21/10)", P, "Dados do protótipo são da cópia local de 21/10; capacidade com sábado de 5 h (hoje o padrão é 0)."),
 ("12-prototipo-simulacao-52-semanas", S / "p_sim_52.png", "21/10/2026", "6d", "Mesmo protótipo com 52 semanas: semanas acima da capacidade marcadas com ▲", P, ""),
 ("13-prototipo-simulacao-periodo-e-passado", S / "p_sim_periodo.png", "22/10/2026", "6e", "Período 01/09 a 31/12: passado em cinza ('previsto, não executado') e linha 'hoje'", P, ""),
 ("14-prototipo-simulacao-semana-clicada", S / "p_sim_semana.png", "22/10/2026", "6e", "Semana clicada: resumo por dia contra a capacidade e atividades da semana", P, ""),
 ("15-prototipo-inicio-integradora", S / "p_home.png", "29/10/2026", "6c", "Protótipo aprovado da página Início: herói animado com balança integradora de correia", P, "O totalizador '12.480 t' da ilustração é ilustrativo, não vem do modelo."),
 ("16-inicio-render", DN / "home.png", "21/10 a 29/10/2026; estado de 23/11", "6c", "Spec home.json renderizada com os números de 23/11/2026, 2x de 1552 × 756", R, "Início mostra '3 ativos vencidos' com a cópia local de 19/11."),
 ("17-inicio-quadro-da-animacao", DN / "home-animando.png", "21/10/2026", "6c", "Quadro intermediário da entrada animada (700 ms de 1.200 ms)", R, "Quadro calculado fixando os sinais t0/t; não é gravação do Desktop."),
 ("18-pagina-inicio-composicao", S / "c-inicio.png", "estado de 23/11/2026", "6c", "Página Início: cabeçalho e menu representados + render Deneb do corpo", C, ""),
 ("19-pagina-como-usar-composicao", S / "c-como-usar.png", "21/10/2026", "6c", "Página Como usar: três colunas, textos lidos do PBIP", C, "O texto ainda cita 'Vínculo dos pesos', segmentador que saiu da Visão Operacional."),
 ("20-design-system-capa", S / "ds_capa.png", "23/10/2026", "design system", "Capa do documento do design system EMPRESAX v0.3", DS, "Captura do HTML local."),
 ("21-design-system-cores", S / "ds_cores.png", "23/10/2026", "design system", "Cores institucionais: azul #0057A5, branco e preto", DS, ""),
 ("22-design-system-tipografia", S / "ds_tipografia.png", "23/10/2026", "design system", "Tipografia: Helvetica, com Arial como substituta, e a escala", DS, ""),
 ("23-design-system-componentes", S / "ds_componentes.png", "23/10/2026", "design system", "Componentes (base shadcn/ui) e cabeçalho de relatório", DS, ""),
 ("24-design-system-decisoes-v03", S / "ds_dashboards.png", "23/10/2026", "design system", "Registro das 16 decisões do usuário de 23/10 aplicadas na v0.3", DS, "A âncora #dashboards do HTML abre a seção de decisões."),
 ("25-kit-powerpoint-capa", K / "slide-01.png", "23/10/2026", "design system", "Miniatura do modelo de apresentação (.potx) gerado pelo kit", DS, "Miniatura local de 640 × 360, não é do Figma."),
 ("26-kit-powerpoint-slide-3", K / "slide-03.png", "23/10/2026", "design system", "Outra miniatura do modelo de apresentação", DS, "Miniatura local de 640 × 360."),
 ("27-cabecalho-antes", S / "p_cab_vo_antes.png", "27/10/2026", "6f", "Protótipo do cabeçalho: ANTES (assinatura 82 × 56, topo de 64 px)", P, "Contém as anotações de medidas do protótipo."),
 ("28-cabecalho-depois-visao-operacional", S / "p_cab_vo_depois.png", "27/10/2026", "6f", "DEPOIS, variação A aprovada: assinatura 114 × 77, 'Central de / Balanças', conteúdo em y = 120", P, ""),
 ("29-cabecalho-depois-inicio", S / "p_cab_inicio_depois.png", "27/10/2026", "6f", "DEPOIS na página Início", P, ""),
 ("30-cabecalho-depois-simulacao", S / "p_cab_sim_depois.png", "27/10/2026", "6f", "DEPOIS na página Simulação (campos de 76 px)", P, ""),
 ("31-prototipo-arvore-como-hoje", S / "p_arvore_atual.png", "05/11/2026", "rotas", "Protótipo da árvore com a opção 'como abre no Power BI' (dados de 05/11)", PN, "Aprovação explícita não localizada (inventario.md)."),
 ("32-prototipo-arvore-com-rotas", S / "p_arvore_rotas_a1a2.png", "05/11/2026", "rotas", "Nova árvore Diretoria › Área › Balança › Rota › Peso, rota compartilhada A-1 e A-2", PN, "Ainda não está no PBIP."),
 ("33-prototipo-arvore-clique-na-rota", S / "p_arvore_rotas_clique.png", "05/11/2026", "rotas", "Clique numa rota seleciona os 42 pesos e filtra cartões, agenda e lista", PN, ""),
 ("34-novo-fluxo-eam-orbit", S / "d04.png", "23/11/2026", "6g", "Quasar e WOs do Orbit/eAM substituindo a aba ATIVIDADES; Ideal × Planejado", D, ""),
 ("35-simulacao-12-semanas-render", DN / "simulacao.png", "23/11/2026", "6g", "Simulação sobre o eAM: 12 semanas, 35 HH por semana, 2x de 1120 × 668", R, "Dados: replica Python do modelo sobre as bases do Orbit de 23/11 (visão Planejado)."),
 ("36-simulacao-52-semanas-render", DN / "simulacao-52.png", "23/11/2026", "6g", "Simulação com 52 semanas", R, ""),
 ("37-simulacao-semana-clicada-render", DN / "simulacao-semana.png", "23/11/2026", "6g", "Semana S51 selecionada (barra destacada), 2x", R, "Estado forçado pelo sinal `semanaInterna`."),
 ("38-simulacao-lista-semana-render", DN / "simulacao-lista-semana.png", "23/11/2026", "6g", "Lista de ocorrências com o resumo por dia da semana selecionada, 2x de 420 × 756", R, ""),
 ("39-pagina-simulacao-composicao-12", S / "c-simulacao-12.png", "23/11/2026", "6g", "Página Simulação: controles nativos representados + renders Deneb", C, ""),
 ("40-pagina-simulacao-composicao-semana", S / "c-simulacao-semana.png", "23/11/2026", "6g", "Página Simulação com semana clicada", C, ""),
]
if __name__ == "__main__":
    DEST.mkdir(parents=True, exist_ok=True)
    inv = []
    for slug, src, data, etapa, desc, tipo, obs in L:
        dst = DEST / f"{slug}.png"
        shutil.copyfile(src, dst)
        im = Image.open(dst)
        inv.append(dict(arquivo=dst.name, data=data, etapa=etapa, descricao=desc, origem=tipo, obs=obs, w=im.width, h=im.height))
    (AQUI / "inventario.json").write_text(json.dumps(inv, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(inv), "imagens")
