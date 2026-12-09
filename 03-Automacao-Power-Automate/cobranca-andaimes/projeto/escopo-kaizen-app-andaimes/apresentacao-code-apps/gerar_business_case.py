"""Gera Business-Case-Code-Apps.pptx (A3, design system EMPRESAX), só com a biblioteca padrão.

    python -I "<pasta>\\escopo-kaizen-app-andaimes\\apresentacao-code-apps\\gerar_business_case.py"

Reaproveita as funções de ../apresentacao/gerar_apresentacao.py (que por sua vez importa
design-system-empresax/kit/gerar_kit.py), sem alterar nenhum dos dois.
Fontes: ESCOPO.md v0.2 e Microsoft Learn (Power Apps code apps), consultado em 10/11/2026.
"""
import io
import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "apresentacao"))
import gerar_apresentacao as A  # noqa: E402

from gerar_apresentacao import (P, R, Slide, status, cartao, circulo_num, K, g, X0, CW, BY, FIM,  # noqa: E402
                                AZUL, BRANCO, K5, K80, K60, AZUL10, RUIM, ATENCAO, BOM, NEUTRO)

SAIDA = AQUI / "Business-Case-Code-Apps.pptx"
CONSULTA = "consultado em 10/11/2026"
U_OVER = "learn.microsoft.com/power-apps/developer/code-apps/overview"
U_DATA = "learn.microsoft.com/power-apps/developer/code-apps/how-to/connect-to-data"
FONTE = f"Fonte: Microsoft Learn, Power Apps code apps ({CONSULTA})."
S = []


def tit_ok(s, t):
    s.titulo(t)
    S.append(s)


# 1 Capa
s = Slide("Capa", notas="Business case no formato A3: vale construir o app de cobrança de andaimes como Power Apps "
          "code app? Dono do processo: Marvin Teixeira. Base: ESCOPO.md v0.2 e Microsoft Learn, " + CONSULTA + ".")
s.ph([P("Business case A3 · Kaizen de andaimes")], "body", 13, quarter=True)
s.ph([P("App de andaimes como Power Apps code app: vale a pena?")], "ctrTitle")
s.ph([P("Code apps exigem licença Premium; a decisão é entre controle do código e licença básica")], "subTitle", 1)
s.ph([P("Marvin Teixeira, dono do processo · 10/11/2026")], "body", 14, quarter=True)
S.append(s)

# 2 A3 em um slide
s = Slide("Só título", notas="Visão do A3 inteiro. Ponto central: a documentação oficial diz que quem usa um code app "
          "precisa de Power Apps Premium (ou pagamento por uso, App Pass ou atribuição automática de licença Premium). "
          "O dono decidiu licença básica. Por isso a recomendação é começar em canvas e manter o code app como opção. " + FONTE)
blocos = [("Contexto", "~600 linhas por mês decididas por e-mail e planilha copiada à mão"),
          ("Problema", "26% das linhas sem responsável; decisão sem rastreio"),
          ("Objetivo", "100% das decisões rastreadas; ≥ 90% decididas até o dia 16 no 2º ciclo"),
          ("Análise", "Code app exige Premium para cada usuário; canvas roda com licença básica"),
          ("Proposta", "MVP em canvas + listas do SharePoint; code app só com Premium aprovado"),
          ("Plano", "Kaizen, piloto em 30 dias, produção em 60, revisão em 90"),
          ("Indicadores", "% decidido até o dia 16, horas manuais, linhas sem responsável")]
gx = 0.2
w = (CW - 3 * gx) / 4
h = (FIM - BY - gx) / 2
for i, (c, t) in enumerate(blocos):
    x = X0 + (i % 4) * (w + gx)
    y = BY + (i // 4) * (h + gx)
    rec = c in ("Análise", "Proposta")
    s.forma(c, x, y, w, h, fill=BRANCO if rec else K5, linha=(2.0, AZUL) if rec else None,
            paras=[P(R(c, 18, True, AZUL), bullet=False), P(R(t, 16), bullet=False, antes=6)], ins=(0.15, 0.12, 0.15, 0.1))
x = X0 + 3 * (w + gx)
s.forma("Decisão", x, BY + h + gx, w, h, fill=AZUL,
        paras=[P(R("Decisão pedida", 18, True, BRANCO), bullet=False),
               P(R("Aprovar canvas no MVP e decidir se há orçamento Premium para code app", 16, False, BRANCO), bullet=False, antes=6)],
        ins=(0.15, 0.12, 0.15, 0.1))
tit_ok(s, "A3: o app resolve o problema, mas code app exige Premium e o dono escolheu licença básica")

# 3 Contexto e problema
s = Slide("Indicadores (3 cartões)", notas="Números do ESCOPO.md: cerca de 600 linhas por mês (618 em 08/2026); 26% sem "
          "responsável (160 de 618); 8 áreas usadas fora da lista de responsáveis. Hoje a resposta é por e-mail e não há registro.")
for i, (rot, val, ctx, st) in enumerate([
        ("Linhas por mês", "~600", "618 no fechamento de 08/2026", ("▲", "Triagem manual", RUIM)),
        ("Sem responsável", "26%", "160 de 618 linhas (08/2026)", ("▲", "Cobrança não chega", RUIM)),
        ("Áreas sem cadastro", "8", "fora da lista de responsáveis", ("□", "Cadastro incompleto", ATENCAO))]):
    b = 20 + i * 4
    s.ph([P(rot)], "body", b, quarter=True)
    s.ph([P(val)], "body", b + 1, quarter=True)
    s.ph([P(ctx)], "body", b + 2, quarter=True)
    s.ph([P(status(*st))], "body", b + 3, quarter=True)
s.ph([P("As respostas ficam no e-mail: não se sabe quem decidiu, quando nem por quê. Fonte: ESCOPO.md v0.2, extrato de 08/2026.")],
     "body", 40, quarter=True)
tit_ok(s, "Todo mês, cerca de 600 andaimes precisam de decisão, e 26% das linhas não têm responsável")

# 4 Objetivo e metas
s = Slide("Tabela", notas="Metas do ESCOPO.md, seção 8. Onde não há linha de base, mede-se na semana 0 do Kaizen.")
s0 = [status("○", "Medir na semana 0", NEUTRO)]
s.tabela("Metas", X0, g.BY, [4.6, 3.2, 4.533], [
    ["Indicador", "Linha de base", "Meta proposta"],
    ["Andaimes com decisão registrada até o dia 16", s0, [R("≥ 90% no 2º ciclo do app", 14, True)]],
    ["Linhas sem responsável", [status("▲", "26% (08/2026)", RUIM)], [R("0% antes do piloto", 14, True)]],
    ["Andaimes mantidos sem justificativa", s0, [R("0%", 14, True)]],
    ["Horas de trabalho manual por mês", s0, "Reduzir (meta no Kaizen)"],
    ["Tempo entre notificação e decisão", s0, "A definir no Kaizen"]],
    alturas=[0.42] + [0.55] * 5, ph_idx=13, descr="Indicadores, linha de base e meta")
s.ph([P("Fonte: ESCOPO.md v0.2, seção 8. A plataforma escolhida não muda as metas.")], "body", 14, quarter=True)
tit_ok(s, "O objetivo é decisão rastreável para 100% dos andaimes, seja qual for a plataforma")

# 5 O que é um code app
s = Slide("Duas colunas", notas="Segundo o Microsoft Learn, code apps permitem criar apps web em código (React, Vue e "
          "outros) numa IDE como o VS Code, rodar localmente e publicar na Power Platform, com autenticação Microsoft "
          "Entra, acesso a mais de 1.500 conectores e respeito às políticas da plataforma, como DLP e Conditional Access. "
          "Para o projeto, o atrativo é usar o design system EMPRESAX (tokens e tema shadcn) e versionar e testar o código. " + FONTE)
s.ph([P(R("O que é (Microsoft Learn)", 18, True, AZUL), bullet=False),
      P(R("App web em código (React, Vue e outros), feito no VS Code e publicado na Power Platform", 16)),
      P(R("Entrada com Microsoft Entra; mais de 1.500 conectores chamados do código", 16)),
      P(R("Segue as políticas da plataforma: DLP, limites de compartilhamento, Conditional Access", 16))], None, 1)
s.ph([P(R("Por que considerar", 18, True, AZUL), bullet=False),
      P(R("Controle total da tela e da lógica", 16)),
      P(R("Design system EMPRESAX direto: tokens e tema shadcn já existem", 16)),
      P(R("Versionamento em Git e testes automatizados", 16)),
      P(R("O protótipo HTML já feito pode virar a base", 16))], None, 2)
tit_ok(s, "Code app dá controle total do código e da marca, mas é um app web feito por desenvolvedor")

# 6 Comparação
s = Slide("Tabela", notas="Comparação das três alternativas. Licença: code app exige Premium por usuário (Microsoft Learn); "
          "canvas com SharePoint usa conectores padrão e roda com licença básica do Microsoft 365, como prevê o ESCOPO.md. "
          "O preço Premium é a cotar. " + FONTE)
Bm = lambda t: [status("●", t, BOM)]      # noqa: E731
At = lambda t: [status("□", t, ATENCAO)]  # noqa: E731
Ru = lambda t: [status("▲", t, RUIM)]     # noqa: E731
s.tabela("Alternativas", X0, g.BY, [2.4, 3.3, 3.3, 3.333], [
    ["Critério", "(a) Code app + Premium", "(b) Canvas + SharePoint", "(c) Híbrido: canvas, depois code"],
    ["Licença do usuário", Ru("Premium para cada um"), Bm("Básica do Microsoft 365"), Bm("Básica; Premium só ao migrar")],
    ["Esforço do MVP", At("Alto: código e build"), Bm("Médio"), Bm("Médio, depois alto")],
    ["Manutenção", At("Exige desenvolvedor"), Bm("Maker com Power Fx"), At("Duas fases")],
    ["Experiência", Bm("Total controle e marca"), At("Limitada aos controles"), Bm("Melhora na 2ª fase")],
    ["Segurança e DLP", At("Mesma regra; limites próprios"), Bm("Padrão conhecido"), Bm("Padrão conhecido")],
    ["Dependência de pessoa", Ru("Alta: quem programa"), At("Média: dono do app"), At("Média, depois alta")]],
    alturas=[0.45] + [0.58] * 6, ph_idx=13, descr="Comparação entre code app, canvas e caminho híbrido")
s.ph([P("Custo Premium por usuário: a cotar. " + FONTE)], "body", 14, quarter=True)
tit_ok(s, "Com licença básica, o canvas vence; o code app só compensa se houver orçamento Premium")

# 7 Viabilidade técnica
s = Slide("Só título", notas="Arquitetura igual para as duas plataformas: planilha da Contratada-C na pasta do SharePoint, importação, "
          "listas do SharePoint como fonte e fluxos do Power Automate já existentes para notificação. O Microsoft Learn diz "
          "que todos os conectores são suportados em code apps, exceto Excel Online (Business) e Excel Online (OneDrive). "
          "Isso impede ler a planilha da Contratada-C direto do code app: a importação fica num fluxo. Ferramentas: IDE, Node.js LTS, "
          "npm, Git e Power Apps CLI; os comandos citados na documentação são 'pa app init', 'pa app add data-source' e "
          "'pa app push'. O pedido citava 'pac code': a TI deve confirmar o nome atual da ferramenta. " + FONTE)
et = [("Planilha da Contratada-C", "Pasta do SharePoint", K80), ("Fluxo de importação", "Power Automate lê o Excel", AZUL),
      ("Listas do SharePoint", "Fonte do app", AZUL), ("App", "Canvas ou code app", AZUL), ("Fluxos existentes", "Notificação e lista à Contratada-C", AZUL)]
gap = 0.32
w = (CW - 4 * gap) / 5
for i, (c, t, cor) in enumerate(et):
    x = X0 + i * (w + gap)
    s.forma(c, x, BY, w, 1.3, fill=K5, linha=(1.5, cor),
            paras=[P(R(c, 16, True, cor), bullet=False), P(R(t, 14), bullet=False, antes=3)], ins=(0.12, 0.1, 0.1, 0.08))
    if i < 4:
        s.seta(f"Seta {i}", x + w + 0.04, BY + 0.65, x + w + gap - 0.04, BY + 0.65, cor=K60, pt=2.0)
s.texto("Pontos", X0, BY + 1.55, CW, 3.0, [
    P(R("Conectores: ", 16, True), R("SharePoint e Office 365 Users são suportados; o Excel Online não é, então a importação "
                                    "fica num fluxo. Outlook: a confirmar com a TI (documentação diz 'todos, exceto Excel').", 16), bullet=True),
    P(R("Ferramentas: ", 16, True), R("IDE, Node.js LTS, npm, Git e Power Apps CLI (comandos pa app init, add data-source, push).", 16),
      bullet=True, antes=8),
    P(R("Ambiente: ", 16, True), R("o administrador liga a opção Enable code apps no centro de administração. "
                                   "Managed Environment: a confirmar com a TI.", 16), bullet=True, antes=8),
    P(R("Limitações: ", 16, True), R("sem restrição por IP (usar Conditional Access), sem Git integration da plataforma, "
                                     "sem Power Apps para Windows e sem formulário do SharePoint.", 16), bullet=True, antes=8),
    P(R("Base pronta: ", 16, True), R("o protótipo HTML e o tema shadcn EMPRESAX podem ser reaproveitados.", 16), bullet=True, antes=8)])
tit_ok(s, "Tecnicamente é viável: a mesma base de SharePoint serve ao canvas e ao code app")

# 8 Custos e benefícios
s = Slide("Comparação", notas="Benefícios iguais nas duas plataformas; o custo muda na licença. Horas manuais e custo de "
          "aluguel evitado: a medir na semana 0. Preço do Premium: a cotar com a TI ou o fornecedor de licenças.")
s.ph([P(R("● ", None, True, BOM["texto"]), R("Benefícios"))], "body", 1)
s.ph([P(R(t, 16), antes=5) for t in ["Fim da cópia manual e das respostas por e-mail",
      "Horas manuais evitadas: a medir na semana 0", "Decisão rastreável: quem, quando e por quê",
      "Menos dias de aluguel de andaime ocioso: a medir com PC&S", "Painel de pendências por área"]], None, 2)
s.ph([P(R("□ ", None, True, ATENCAO["texto"]), R("Custos"))], "body", 3)
s.ph([P(R(t, 16), antes=5) for t in ["Canvas: licença básica que os gerentes já têm",
      "Code app: Premium para cada gerente, a cotar", "Horas de desenvolvimento: a estimar no Kaizen (dia 3)",
      "Manutenção do código: desenvolvedor com React e TypeScript", "Ambientes de teste e produção"]], None, 4)
tit_ok(s, "Os benefícios são os mesmos nas duas plataformas; o custo extra do code app é a licença Premium")

# 9 Riscos
s = Slide("Tabela", notas="Riscos específicos da plataforma, além dos do ESCOPO.md. " + FONTE)
s.tabela("Riscos", X0, g.BY, [4.2, 1.6, 6.533], [
    ["Risco", "Nível", "Como reduzir"],
    ["Licença Premium não aprovada para todos os gerentes", [status("▲", "Alto", RUIM)], "MVP em canvas com licença básica"],
    ["Status da plataforma e mudanças na ferramenta", [status("□", "Médio", ATENCAO)], "Confirmar status com a TI; fixar versões"],
    ["Pessoa única: só o Marvin conhece o código", [status("▲", "Alto", RUIM)], "Coproprietário, repositório Git e roteiro escrito"],
    ["Política de TI bloqueia instalação ou npm", [status("□", "Médio", ATENCAO)], "Pedir liberação antes do Kaizen (slide 10)"],
    ["DLP não permite a combinação de conectores", [status("□", "Médio", ATENCAO)], "TI valida SharePoint, Office 365 Users e Outlook"],
    ["Sem restrição por IP nos arquivos do app", [status("○", "Baixo", NEUTRO)], "Conditional Access por local, se exigido"]],
    alturas=[0.42] + [0.55] * 6, ph_idx=13, descr="Riscos da plataforma e mitigação")
s.ph([P("Níveis: avaliação deste business case, a validar no Kaizen. " + FONTE)], "body", 14, quarter=True)
tit_ok(s, "O maior risco do code app é a licença; os demais se reduzem com pedidos antecipados à TI")

# 10 Requisitos de acesso
s = Slide("Só título", notas="Lista para o dono pedir acesso. Prioridade A = antes do Kaizen; B = antes do piloto; "
          "C = antes da produção. Itens marcados 'só code app' não são necessários no canvas.")
lin = [["Item", "Para quê", "A quem pedir", "Prioridade"],
       ["Ambiente de desenvolvimento com code apps habilitado", "Criar e testar o app", "Admin Power Platform", "A"],
       ["Papel Environment Maker", "Criar apps e fluxos", "Admin Power Platform", "A"],
       ["Premium ou Developer Plan (só code app)", "Rodar code app", "TI / licenças", "A"],
       ["Node.js LTS, Git, VS Code e Power Apps CLI na máquina", "Desenvolver (só code app)", "TI / suporte", "A"],
       ["Acesso ao npm registry ou proxy corporativo", "Baixar pacotes (só code app)", "TI / rede", "A"],
       ["Site do SharePoint com permissão de criar listas", "Fonte do app", "Admin SharePoint", "A"],
       ["DLP com SharePoint, Office 365 Users e Outlook", "Conectores juntos", "Admin Power Platform", "A"],
       ["Conta de serviço para as conexões", "Fluxos sem pessoa única", "TI / identidade", "B"],
       ["Repositório Git privado (Azure DevOps ou GitHub)", "Versionar o código", "TI / DevOps", "B"],
       ["Ambientes de teste e produção, com Pipelines", "ALM", "Admin Power Platform", "C"],
       ["Aprovação para usar a marca EMPRESAX", "Design do app", "Comunicação EMPRESAX", "B"]]
s.tabela("Requisitos de acesso", X0, BY - 0.05, [5.6, 2.75, 2.65, 1.333], lin, alturas=[0.36] + [0.385] * 11, sz=14,
         descr="Requisitos de acesso: item, finalidade, responsável e prioridade")
tit_ok(s, "Para começar, o dono precisa de onze acessos; sete deles antes do Kaizen")

# 11 Plano
s = Slide("Só título", notas="Plano ligado ao Kaizen do ESCOPO.md. O code app entra só se o Premium for aprovado.")
fases = [("Kaizen", "Semana do evento", "Protótipo canvas com dados fictícios; decisão sobre Premium"),
         ("Piloto · 30 dias", "Canvas + SharePoint", "Primeira importação real; gerentes do piloto; fluxo v2 em paralelo"),
         ("MVP · 60 dias", "Todas as áreas", "Canvas em produção; fluxo manda só a notificação"),
         ("Escala · 90 dias", "Revisão", "Indicadores × linha de base; avaliar migrar para code app")]
w = (CW - 3 * 0.35) / 4
for i, (f, sub, t) in enumerate(fases):
    x = X0 + i * (w + 0.35)
    s.forma(f, x, BY, w, 0.6, fill=AZUL, paras=[P(R(f, 18, True, BRANCO), algn="ctr", bullet=False)], anchor="ctr")
    s.forma(f + " texto", x, BY + 0.6, w, 2.6, fill=K5,
            paras=[P(R(sub, 16, True, K80), bullet=False), P(R(t, 16), bullet=False, antes=6)], ins=(0.15, 0.12, 0.15, 0.1))
    if i < 3:
        s.seta(f"Seta {i}", x + w + 0.04, BY + 0.3, x + w + 0.31, BY + 0.3, cor=K60, pt=2.0)
s.forma("Condição", X0, BY + 3.5, CW, 0.75, fill=AZUL10, anchor="ctr", ins=(0.2, 0.03, 0.2, 0.03),
        paras=[P(R("Condição: ", 16, True), R("o code app só entra no plano se a licença Premium for aprovada para todos os usuários.", 16))])
tit_ok(s, "Começamos em canvas no Kaizen e revisamos o code app aos 90 dias")

# 12 Decisão
s = Slide("Só título", notas="Decisão pedida: aprovar o MVP em canvas com licença básica e listas do SharePoint, e dizer se "
          "há orçamento para Premium. Se houver, o code app vira a segunda fase.")
op = [("1", "Aprovar o MVP em canvas com licença básica e listas do SharePoint", ("●", "Recomendado", BOM)),
      ("2", "Decidir se há orçamento Premium para todos os gerentes (preço a cotar)", ("□", "Decisão da gestão", ATENCAO)),
      ("3", "Liberar os acessos de prioridade A antes do Kaizen", ("□", "Pedido à TI", ATENCAO))]
for i, (n, t, st) in enumerate(op):
    y = BY + 0.2 + i * 1.3
    s.forma(f"Linha {n}", X0, y, CW, 1.1, fill=K5, decorativo=True)
    circulo_num(s, n, X0 + 0.25, y + 0.33)
    s.texto(f"Texto {n}", X0 + 0.95, y, 8.4, 1.1, [P(R(t, 20, True))], anchor="ctr")
    s.texto(f"Status {n}", X0 + 9.6, y, CW - 9.8, 1.1, [P(status(*st, sz=16))], anchor="ctr")
tit_ok(s, "Recomendação: MVP em canvas agora; code app só com Premium aprovado")

# 13 Referências
s = Slide("Título e conteúdo", notas="Todas as páginas foram consultadas em 10/11/2026.")
s.ph([P(R("Microsoft Learn: Power Apps code apps, visão geral, pré-requisitos, licença e limitações", 16, True)),
      P(R(U_OVER + " (página de 23/09/2026; " + CONSULTA + ")", 14), nivel=1),
      P(R("Microsoft Learn: conectar o code app a dados, conectores suportados e CLI", 16, True), antes=10),
      P(R(U_DATA + " (página de 02/10/2026; " + CONSULTA + ")", 14), nivel=1),
      P(R("ESCOPO.md v0.2, 09/11/2026: números, metas, riscos e plano do Kaizen", 16, True), antes=10),
      P(R("A confirmar com a TI: status (preview ou GA), Managed Environment, Outlook e nome atual da CLI", 16, True), antes=10)],
     None, 1)
tit_ok(s, "Fontes: documentação oficial da Microsoft e o escopo do Kaizen")

# 14 Encerramento
s = Slide("Encerramento", notas="Abrir para perguntas.")
s.ph([P("Obrigado")], "title")
s.ph([P("Marvin Teixeira · dono do processo e administrador do app")], "body", 1)
S.append(s)

if __name__ == "__main__":
    A.SLIDES = S
    dados = A.montar()
    A.conferir(dados)
    partes = {}
    with zipfile.ZipFile(io.BytesIO(dados)) as z:
        for n in z.namelist():
            partes[n] = z.read(n)
    partes["docProps/core.xml"] = partes["docProps/core.xml"].replace(
        "Escopo do Kaizen: app de cobrança e liberação de andaimes".encode(), "Business case A3: app de andaimes como code app".encode())
    SAIDA.write_bytes(K.empacotar(partes, A.DATA_ZIP))
    print(SAIDA, len(S), "slides")
