"""Gera os dados FICTÍCIOS do projeto Aprovação de Hora Extra de Contratadas (portfólio público).

Nada aqui é real: contratadas (Contratada-A, -B...), pessoas, e-mails (domínio exemplo.com), áreas e IDs são inventados.
A ESTRUTURA é a das exportações originais (mesmas colunas, mesmas abas e tabelas do Excel, mesmo formato de CSV) e os
dados reproduzem, em pequena escala, os defeitos encontrados no diagnóstico (e-mail da contratada '0', '-' ou com '<br>',
contratada/área ausente dos cadastros, status gravado errado pelo bug 'Finalizado', aprovações forçadas, espaços).

Uso (semente fixa):  python -I gerar_dados_ficticios.py      # grava em ../db_lists, ../db_forms e ../correcao_listas
"""
import csv
import datetime as dt
import random
from pathlib import Path

from openpyxl import Workbook
from openpyxl.worksheet.table import Table, TableStyleInfo

RAIZ = Path(__file__).resolve().parent.parent
rnd = random.Random(20261124)
NBSP = "\xa0"
ACEITE = ('Aceite termos:"Consolidação das Leis do Trabalho | DECRETO-LEI N° 5.452, DE 01 DE MAIO DE 1943"- "Art. 61 - '
          'Ocorrendo necessidade imperiosa, poderá a duração do trabalho exceder do limite legal ou...')

CONTRATADAS = [  # nome no Forms, e-mail cadastrado na Planilha1 (com os defeitos que o diagnóstico encontrou)
    ("Contratada-A HIDROJATO", "extra@contratada-a.exemplo.com"),
    ("Contratada-A PPU", "0"),                                                      # e-mail '0'
    ("Contratada-B", "operacao@contratada-b.exemplo.com; plantao@contratada-b.exemplo.com"),   # espaço após ';'
    ("Contratada-C ANDAIME", "andaime@contratada-c.exemplo.com<br>"),               # <br> colado
    ("Contratada-C ISOLAMENTO", "isolamento@contratada-c.exemplo.com"),
    ("Contratada-D", "-"),                                                          # e-mail '-'
    ("Contratada-E LIMPEZA", "limpeza@contratada-e.exemplo.com;limpeza@contratada-e.exemplo.com"),   # duplicado
    ("Contratada-F", "rh@contratada-f.exemplo.com"),                                 # domínio digitado errado
    ("Contratada-G", "contato@contratada-g.exemplo.com"),
]
FORA_DA_PLANILHA1 = "Contratada-C DO BRASIL"      # opção antiga que continua no Forms e saiu do cadastro

AREAS = [  # DIRETORIA, coluna de departamento do Forms, ÁREA, gerente jr, gerente sr
    ("REFINARIA", "Seu Departamento Refinaria Porto", "PRECIPITAÇÃO A", "gerente.jr01@exemplo.com", "gerente.sr01@exemplo.com"),
    ("REFINARIA", "Seu Departamento Refinaria Porto", "DIGESTÃO PROCESSO", "gerente.jr02@exemplo.com", "gerente.sr01@exemplo.com"),
    ("REFINARIA", "Seu Departamento Refinaria Porto", "UTILIDADES OPERAÇÃO", "gerente.jr03@exemplo.com ", "gerente.sr02@exemplo.com"),
    ("REFINARIA", "Seu Departamento Refinaria Porto", "CALCINAÇÃO MANUTENÇÃO", "gerente.jr04@exemplo.com", "gerente.sr02@exemplo.com.br"),
    ("PORTO", "Seu Departamento Porto", "CC: 0101 - MANUTENÇÃO", "gerente.jr05@exemplo.com", "gerente.sr03@exemplo.com"),
    ("PORTO", "Seu Departamento Porto", "CC: 0101 - PCM", "gerente.jr06@exemplo.com", "gerente.sr03@exemplo.com"),
    ("PORTO", "Seu Departamento Porto", "CC: 0303 - RETROPORTO OPERAÇÃO", "gerente.jr07@exemplo.com", "gerente.sr03@exemplo.com"),
    ("REDUÇÃO", "Seu Departamento Redução", "ELETRODOS", "gerente.jr08@exemplo.com", "gerente.sr04@exemplo.com"),
    ("REDUÇÃO", "Seu Departamento Redução", "LINGOTAMENTO", "gerente.jr09@exemplo.com", "gerente.sr04@exemplo.com"),
    ("PAE", "Seu Departamento Refinaria Porto", "ALMOXARIFADO", "gerente.jr10@exemplo.com", "gerente.sr05@exemplo.com"),
]
AREA_FORA_DA_RED = ("REFINARIA", "Seu Departamento Refinaria Porto", "PRECIPITAÇÃO")   # nome genérico antigo

NOMES = ["Ana Souza", "Bruno Lima", "Carla Mendes", "Daniel Rocha", "Eduardo Santos", "Fernanda Costa", "Gustavo Arantes",
         "Helena Dias", "Igor Martins", "Juliana Ramos", "Kleber Nunes", "Larissa Pinto", "Murilo Tavares", "Natalia Freire"]
COLABORADORES = ["Pedro Araujo", "Quiteria Melo", "Renato Barros", "Silvia Rezende", "Tomas Aguiar", "Ursula Fontes",
                 "Valter Siqueira", "Wesley Pacheco", "Xavier Lacerda", "Yasmin Torres"]
PCS = ["coordenacao.pcs01@exemplo.com", "coordenacao.pcs02@exemplo.com", "coordenacao.pcs03@exemplo.com"]
ADMIN = ("Admin Lista", "admin.lista@exemplo.com")
CAUSAS = ["ATIVIDADE   PROGRAMADA", "MANUTENÇÃO CORRETIVA/EMERGÊNCIA", "ATIVIDADE NÃO PROGRAMADA",
          "IMPACTO DEVIDO OUTRAS ATIVIDADES", "DEMORA NA EXECUÇÃO DA ATIVIDADE", ""]
HORAS = ["02:00", "02:00", "08:00", "08:00 (Folga do colaborador)", "01:30", "02:00 (Equipamento extra)", "12:00 (Equipamento extra)"]
ATIV = ["Limpeza de linha com caminhão hidrojato", "Conclusão de montagem de andaime", "Isolamento térmico de tubulação",
        "Apoio à parada de manutenção", "Inspeção de equipamento após falha", "Recolhimento de material após serviço"]

CAB_CSV = ["Título", "ID DA SOLICTAÇÃO", "Hora de Subimissão", "Hora_da_Execucao", "Email", "Nome",
           "Hora da última modificação", "Informe seu nome e Sobrenome", "Informe o email da Superintendência" + NBSP,
           "Data da Execução do Serviço", "DIRETORIA", "Seu Departamento Redução", "Seu Departamento Refinaria Porto",
           "Seu Departamento Porto", "Nome do colaborador:" + NBSP,
           "Escreva uma breve descrição do trabalho que será realizado.",
           "Informe a previsão da quantidade de horas extras que será executada.", "Previsão de Minutos",
           "Escreva as funções e as quantidades que executarão a hora extra.",
           "Qual será o centro de custos que será debitado os valores desta solicitação?",
           "De quem é a responsabilidade de transporte das pessoas (casa vs fábrica ou o inverso)?",
           "O transporte vai ser qual?", "Nome e sobrenome da pessoa que vai pedir o transporte.", ACEITE,
           "EMAIL GERENTE JR AREA", "EMAIL GERENTE SR AREA", "EMAIL DA CONTRATADA", "ID DO COLABORADOR",
           "SEMANAL(NORMAL OU PLANTÃO)", "APROVADO GERENTE JR ", "APROVADO GR SR", "APROVADO PC&S", "MAIOR 24", "ID",
           "Criado", "CAUSA DE HE", "TOTAL DE HORAS (ESTOURO DE HORAS)", "Criado por", "Modificado por"]


def email_de(nome):
    return nome.lower().replace(" ", ".") + "@exemplo.com"


def solicitacoes(n=160):
    out = []
    base = dt.datetime(2026, 1, 5, 8, 0)
    for i in range(n):
        sub = base + dt.timedelta(hours=int(i * 7.5) + rnd.randint(0, 5), minutes=rnd.randint(0, 59))
        if rnd.random() < 0.06:
            emp, mail_ctr = FORA_DA_PLANILHA1, "0"
        else:
            emp, mail_ctr = rnd.choice(CONTRATADAS)
        if rnd.random() < 0.05:
            dire, col_dep, area, jr, sr = AREA_FORA_DA_RED + ("0", "0")
        else:
            dire, col_dep, area, jr, sr = rnd.choice(AREAS)
        sol = rnd.choice(NOMES)
        # máquina de estados (coluna ID DO COLABORADOR) com as proporções aproximadas do diagnóstico
        r = rnd.random()
        if i >= n - 6:                                  # mais recentes: ainda em rota
            est, a_jr, a_sr, a_pcs = ("", "EM ROTA ", "EM ROTA", "EM ROTA") if i % 2 else ("ETAPA-GER SR", "Approve", "EM ROTA", "EM ROTA")
        elif r < 0.62:                                  # bug 'Finalizado': aprovado pelo PC&S, gravado como reprovado
            est, a_jr, a_sr, a_pcs = "REPROVADO ETAPA-COORD CONTRATOS", "Approve", "Approve", "Approve"
        elif r < 0.68:
            est, a_jr, a_sr, a_pcs = "REPROVADO ETAPA-COORD CONTRATOS", "Approve", "Approve", "Reject"
        elif r < 0.74:
            est, a_jr, a_sr, a_pcs = "REPROVADO ETAPA-GER JR", "Reject", "EM ROTA", "EM ROTA"
        elif r < 0.78:
            est, a_jr, a_sr, a_pcs = "REPROVADO ETAPA-GER SR", "Approve", "Reject", "EM ROTA"
        elif r < 0.88:
            est, a_jr, a_sr, a_pcs = "REJEICAO FORCADA", "Approve", "EM ROTA", "EM ROTA"
        elif r < 0.92:
            est, a_jr, a_sr, a_pcs = "APROVACAOFORCADA", "Approve", "Approve", "EM ROTA"
        else:
            est, a_jr, a_sr, a_pcs = "0", "Approve", "Approve", "Approve"      # carga em lote
        ex = (sub + dt.timedelta(days=rnd.randint(0, 3))).date()
        transp = rnd.choice(["EmpresaX", "Contratada", "Contratada", "0", "Home Office"])
        criado_por = ADMIN[0] if est == "0" else sol
        out.append({
            "Título": emp, "ID DA SOLICTAÇÃO": str(1001 + i), "Hora de Subimissão": sub.strftime("%d/%m/%Y %H:%M"),
            "Hora_da_Execucao": "", "Email": email_de(sol), "Nome": sol, "Hora da última modificação": "",
            "Informe seu nome e Sobrenome": sol, "Informe o email da Superintendência" + NBSP: sr,
            "Data da Execução do Serviço": ex.isoformat(), "DIRETORIA": dire,
            "Seu Departamento Redução": area if col_dep.endswith("Redução") else "",
            "Seu Departamento Refinaria Porto": area if col_dep.endswith("Refinaria Porto") else "",
            "Seu Departamento Porto": area if col_dep.endswith(" Porto") and not col_dep.endswith("Refinaria Porto") else "",
            "Nome do colaborador:" + NBSP: rnd.choice(COLABORADORES),
            "Escreva uma breve descrição do trabalho que será realizado.": rnd.choice(ATIV),
            "Informe a previsão da quantidade de horas extras que será executada.": rnd.choice(HORAS),
            "Previsão de Minutos": "",
            "Escreva as funções e as quantidades que executarão a hora extra.": "Ajudante;%d;\nEncarregado;1;" % rnd.randint(1, 4),
            "Qual será o centro de custos que será debitado os valores desta solicitação?": "0%d" % rnd.choice([1010, 2020, 3030, 4040]),
            "De quem é a responsabilidade de transporte das pessoas (casa vs fábrica ou o inverso)?": transp,
            "O transporte vai ser qual?": rnd.choice(["Taxi", "Transporte de Plantão EmpresaX"]) if transp == "EmpresaX" else "",
            "Nome e sobrenome da pessoa que vai pedir o transporte.": sol if transp == "EmpresaX" else "",
            ACEITE: "Ciente", "EMAIL GERENTE JR AREA": jr, "EMAIL GERENTE SR AREA": sr, "EMAIL DA CONTRATADA": mail_ctr,
            "ID DO COLABORADOR": est, "SEMANAL(NORMAL OU PLANTÃO)": rnd.choice(["Seg-Sexta", "Seg-Sexta", "Seg-Sexta", "Plantão"]),
            "APROVADO GERENTE JR ": a_jr, "APROVADO GR SR": a_sr, "APROVADO PC&S": a_pcs,
            "MAIOR 24": str(rnd.choice([0, 0, 0, -1, 1, 2])), "ID": str(501 + i),
            "Criado": (sub + dt.timedelta(minutes=1)).strftime("%d/%m/%Y %H:%M"), "CAUSA DE HE": rnd.choice(CAUSAS),
            "TOTAL DE HORAS (ESTOURO DE HORAS)": rnd.choice(["0", "0", "", "2"]), "Criado por": criado_por,
            "Modificado por": ADMIN[0] if est in ("REJEICAO FORCADA", "APROVACAOFORCADA", "0") else "Conta do Fluxo",
        })
    return out


def gravar_csv(caminho, cab, linhas, sep=","):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=sep, quoting=csv.QUOTE_ALL if sep == "," else csv.QUOTE_MINIMAL)
        w.writerow(cab)
        for l in linhas:
            w.writerow([l.get(c, "") for c in cab] if isinstance(l, dict) else l)


def gravar_xlsx(caminho, aba, nome_tabela, cab, linhas, extra_inicio=None):
    wb = Workbook(); ws = wb.active
    if extra_inicio:
        ws.title = extra_inicio[0]
        for r in extra_inicio[1]: ws.append(r)
        ws = wb.create_sheet(aba)
    else:
        ws.title = aba
    ws.append(cab)
    for l in linhas: ws.append(l)
    t = Table(displayName=nome_tabela, ref="A1:%s%d" % (ws.cell(1, len(cab)).column_letter, 1 + len(linhas)))
    t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(t)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    wb.save(caminho)


def main():
    S = solicitacoes()
    gravar_csv(RAIZ / "db_lists" / "Controle de Hora Extra de Contratadas.csv", CAB_CSV, S)

    # exportações .xlsx da mesma lista (cabeçalhos da exportação do SharePoint: Empresa, Created, Created By...)
    ren = {"Título": "Empresa", "APROVADO GR SR": "APROVADO GR JR", "Criado": "Created", "Criado por": "Created By",
           "Modificado por": "Modified By"}
    cab_x = [ren.get(c, c) for c in CAB_CSV] + ["Item Type", "Path"]
    lin_x = [[l[c] for c in CAB_CSV] + ["Item", "sites/TIMEPLAN/Lists/Controle de Hora Extra de Contratadas"] for l in S]
    gravar_xlsx(RAIZ / "db_lists" / "Controle de Hora Extra de Contratadas.xlsx", "query (1)", "Tabela_query__1", cab_x, lin_x)
    ordem = cab_x[:36] + ["Item Type", "Path"] + cab_x[36:39]           # na exportação do Forms a ordem muda no fim
    idx = {c: i for i, c in enumerate(cab_x)}
    lin_f = [[l[idx[c]] for c in ordem] for l in lin_x[:-6]]               # a exportação do Forms é anterior às 6 últimas
    gravar_xlsx(RAIZ / "db_forms" / "Solicitações de HE.xlsx", "query", "Tabela_query", ordem, lin_f,
                extra_inicio=("Planilha2", [["Empresa", "(Vários itens)"], [], ["Contagem de Escreva uma breve descrição do trabalho que será realizado."], [len(lin_f)]]))

    # cadastros (como exportados do SharePoint) e as versões corrigidas
    p1 = [[str(i), n, m, "", str(i)] for i, (n, m) in enumerate(CONTRATADAS, 2)]
    gravar_csv(RAIZ / "db_lists" / "Planilha1.csv", ["Identificação", "Selecionar sua resposta", "E-MAIL", "feedback", "_OldID"], p1)
    red = [[d, a, jr, sr, "", str(i)] for i, (d, _, a, jr, sr) in enumerate(AREAS, 1)]
    gravar_csv(RAIZ / "db_lists" / "RED.csv", ["DIRETORIA", "AREA", "E-MAIL GR JR", "E- MAIL GR SR", "GERENTE EXECUTIVO", "ID"], red)

    def limpa(m):
        if m in ("0", "-"): return ""
        m = m.replace("<br>", "").replace(".exempl.com", ".exemplo.com").replace(".com.br", ".com")
        return ";".join(dict.fromkeys(x.strip() for x in m.split(";") if x.strip()))
    p1_limpa = [[i, n, limpa(m), "", i] for i, n, m, _, _ in p1]
    p1_limpa.append([str(len(p1) + 2), FORA_DA_PLANILHA1, "andaime@contratada-c.exemplo.com", "", ""])
    gravar_csv(RAIZ / "correcao_listas" / "Planilha1_100_Limpa_E_Completa.csv",
               ["Identificação", "Selecionar sua resposta", "E-MAIL", "feedback", "_OldID"], p1_limpa, sep=";")
    red_limpa = [[d, a, limpa(jr), limpa(sr), "", i] for d, a, jr, sr, _, i in red]
    red_limpa.append(["REFINARIA", "PRECIPITAÇÃO", "gerente.jr01@exemplo.com", "gerente.sr01@exemplo.com", "", str(len(red) + 1)])
    gravar_csv(RAIZ / "correcao_listas" / "RED_100_Limpa_E_Completa.csv",
               ["DIRETORIA", "AREA", "E-MAIL GR JR", "E- MAIL GR SR", "GERENTE EXECUTIVO", "ID"], red_limpa, sep=";")
    usos = sum(1 for l in S if l["Título"] == FORA_DA_PLANILHA1)
    gravar_csv(RAIZ / "correcao_listas" / "1_Linhas_Para_Adicionar_Na_Planilha1.csv",
               ["Selecionar sua resposta", "E-MAIL", "Motivo / Prioridade"],
               [[FORA_DA_PLANILHA1, "andaime@contratada-c.exemplo.com", "CRÍTICA (%d usos no Forms; saiu do cadastro)" % usos]], sep=";")
    usos = sum(1 for l in S if l["Seu Departamento Refinaria Porto"] == "PRECIPITAÇÃO")
    gravar_csv(RAIZ / "correcao_listas" / "2_Linhas_Para_Adicionar_Na_RED.csv",
               ["DIRETORIA", "AREA", "E-MAIL GR JR", "E- MAIL GR SR", "Motivo / Prioridade"],
               [["REFINARIA", "PRECIPITAÇÃO", "gerente.jr01@exemplo.com", "gerente.sr01@exemplo.com",
                 "CRÍTICA (%d usos no Forms; nome genérico removido da RED)" % usos]], sep=";")
    print("solicitações: %d · contratadas: %d · áreas: %d" % (len(S), len(CONTRATADAS), len(AREAS)))


if __name__ == "__main__":
    main()
