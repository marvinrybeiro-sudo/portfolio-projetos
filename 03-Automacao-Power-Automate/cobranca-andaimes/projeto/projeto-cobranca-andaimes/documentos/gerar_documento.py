"""Gera Melhoria-Relatorio-de-Envio.docx no padrão EMPRESAX, só com a biblioteca padrão (e o Pillow usado pelo kit).

    python -I "<pasta>\\projeto-cobranca-andaimes\\documentos\\gerar_documento.py"

Reaproveita Documento(tk).pacote() de design-system-empresax/kit/gerar_kit.py (estilos, tema, cabeçalho com a
assinatura e rodapé do EMPRESAX-documento.dotx), sem alterar o kit; só troca o corpo e as propriedades.
Fontes: fluxos/atual-com-relatorio/DOC.md, previas/relatorio-envio/previa.html,
fluxos/REFINARIA-02-COBRANCA-DE-ANDAIME-CONTRATADA/DOC.md e diagnostico-fluxo-atual/revisao.md.
"""
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
KIT = AQUI.parents[1] / "design-system-empresax" / "kit"
sys.path.insert(0, str(KIT))
import gerar_kit as K  # noqa: E402

SAIDA = AQUI / "Melhoria-Relatorio-de-Envio.docx"
tk = K.Tokens()
D = K.Documento(tk)
p, r = D.p, D.r


def lista(itens):
    return "".join(p(t, "ListBullet") for t in itens)


def tab(linhas, larg):
    """Tabela no estilo Tabela EMPRESAX, texto à esquerda, cabeçalho repetido."""
    tab_id = tk.raiz["meio"]["word"]["estilo"]["tabela"]["$extensions"]["word"]["id"]
    cols = [int(D.util_tw * x) for x in larg]
    corpo = ""
    for i, linha in enumerate(linhas):
        tr = "<w:tr>" + ("<w:trPr><w:tblHeader/></w:trPr>" if i == 0 else "")
        for j, txt in enumerate(linha):
            tr += f'<w:tc><w:tcPr><w:tcW w:w="{cols[j]}" w:type="dxa"/></w:tcPr>{p(r(txt, b=(j == 0 and i > 0)))}</w:tc>'
        corpo += tr + "</w:tr>"
    return (f'<w:tbl><w:tblPr><w:tblStyle w:val="{tab_id}"/><w:tblW w:w="5000" w:type="pct"/>'
            '<w:tblLook w:val="0620" w:firstRow="1" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" w:noHBand="1" w:noVBand="1"/>'
            f'</w:tblPr><w:tblGrid>{"".join(f"<w:gridCol w:w=\"{c}\"/>" for c in cols)}</w:tblGrid>{corpo}</w:tbl>')


corpo = "".join([
    p("Cobrança de andaimes: relatório de envio no fluxo atual", "Title"),
    p("O que muda para a coordenação e a gestão, antes e depois da melhoria", "Subtitle"),
    p("Coordenação de contratos · dono do processo: Marvin Teixeira · 10/11/2026 · versão 1", "EmpresaXNota"),

    p("1. Resumo", "Heading1"),
    p("Todo mês, o fluxo de cobrança envia um e-mail por área aos gerentes com os andaimes a decidir. Hoje ninguém "
      "fica sabendo o que foi enviado, para quem, nem se algum envio falhou. A melhoria acrescenta um registro de cada "
      "envio e um relatório ao dono do processo no fim da execução; se algo falhar, a execução aparece como falha no "
      "histórico. Os e-mails aos gerentes continuam exatamente iguais."),

    p("2. Como o fluxo funciona hoje", "Heading1"),
    p("Uma vez por mês, no dia 10, o fluxo começa sozinho.", "ListBullet"),
    p("Lê a planilha de controle de andaimes no Excel.", "ListBullet"),
    p("Separa as linhas por área.", "ListBullet"),
    p("Para cada área, busca o gerente responsável na lista do SharePoint.", "ListBullet"),
    p("Envia ao gerente, pela caixa compartilhada, um e-mail com a tabela dos andaimes da área.", "ListBullet"),

    p("3. O problema", "Heading1"),
    p("Ninguém sabe o que foi enviado nem para quem: o fluxo não guarda registro dos envios.", "ListBullet"),
    p("Uma falha passa despercebida: o fluxo não trata erro e o aviso automático de falha está desligado.", "ListBullet"),
    p("Área sem responsável no SharePoint não gera e-mail, e nada avisa.", "ListBullet"),
    p("Conferir exige abrir o histórico da execução ou perguntar aos gerentes.", "ListBullet"),
    p("Na revisão técnica do fluxo (0 erros, 14 avisos), a falta de tratamento de erro e de registro de envio "
      "aparece entre os avisos principais.", "EmpresaXNota"),

    p("4. A melhoria", "Heading1"),
    p("Registro de cada envio: área, destinatários, número de linhas, horário e status (enviado ou falhou, com a "
      "mensagem curta do erro).", "ListBullet"),
    p("Relatório ao dono no fim: um e-mail para Marvin Teixeira com o total de e-mails, linhas e falhas, e a tabela "
      "por área.", "ListBullet"),
    p("Falha visível: o relatório sai mesmo com falha, e depois a execução termina como falha no histórico; o aviso "
      "automático de falha do Power Automate é ligado.", "ListBullet"),
    p("Tecnicamente são só acréscimos: 13 ações novas e 1 ajuste de ordem numa ação existente.", "ListBullet"),

    p("5. Antes e depois", "Heading1"),
    p("Tabela 1 — Comparação do fluxo atual com e sem o relatório de envio", "Caption"),
    tab([("Aspecto", "Antes", "Depois"),
         ("Rastreio", "Nenhum registro do que foi enviado", "Cada envio registrado: área, para quem, linhas, horário"),
         ("Falhas", "Um envio falho pode derrubar ou passar sem aviso", "Falha registrada; os demais envios continuam"),
         ("Alerta", "Aviso de falha desligado", "Relatório ao dono e execução marcada como falha"),
         ("Esforço de conferência", "Abrir o histórico ou perguntar aos gerentes", "Ler um e-mail com a tabela"),
         ("E-mails aos gerentes", "Um por área", "Iguais: mesmo Para, Cc, assunto e corpo"),
         ("Estrutura do fluxo", "Original", "Só acréscimos; leitura e laços sem mudança")],
        [0.24, 0.36, 0.40]),

    p("6. Exemplo do relatório", "Heading1"),
    p("Dados fictícios, como na prévia do relatório (aguardando aprovação do dono). Assunto: [Andaimes Contratada-C] Relatório de envio – 11/2026: "
      "2 e-mails, 1 falhas.", "EmpresaXNota"),
    p("Tabela 2 — Relatório de envio, caso com uma falha (exemplo)", "Caption"),
    tab([("Área", "Para", "Linhas", "Horário", "Status"),
         ("ÁREA A", "gerente sr 1 ; gerente jr 1", "2", "10/11/2026 08:31", "● Enviado"),
         ("ÁREA B", "gerente sr 2 ; gerente jr 2", "1", "10/11/2026 08:31", "▲ Falhou: mensagem curta do Outlook"),
         ("ÁREA C", "gerente sr 3 ; gerente jr 3", "3", "10/11/2026 08:32", "● Enviado")],
        [0.14, 0.30, 0.10, 0.20, 0.26]),
    p("Resumo do topo: e-mails enviados 2 · linhas enviadas 5 · falhas 1 · mês 11/2026. Se nada for tentado, o "
      "relatório diz “Nenhum e-mail foi tentado nesta execução.”"),

    p("7. O que não muda", "Heading1"),
    lista(["O dia e o horário do disparo.", "A leitura da planilha do Excel e da lista de responsáveis do SharePoint.",
           "Quem recebe e o que recebe: destinatários, cópia, assunto e corpo dos e-mails aos gerentes.",
           "A caixa compartilhada usada no envio aos gerentes.",
           "As regras de negócio: áreas sem responsável continuam sem e-mail (agora ficam visíveis pela ausência)."]),

    p("8. Como aplicar", "Heading1"),
    p("Opção A — importar como fluxo novo", "Heading2"),
    lista(["Importar o pacote preparado e escolher “Criar como novo”, nunca “Atualizar”.",
           "Ligar as três conexões existentes: Excel, SharePoint e Outlook.",
           "Testar com o fluxo novo desligado ou com a cópia alterada."]),
    p("Opção B — aplicar à mão no fluxo existente", "Heading2"),
    lista(["Fazer backup do fluxo atual.", "Acrescentar as ações novas conforme o roteiro técnico (DOC.md do fluxo).",
           "Ligar o aviso de falha nos detalhes do fluxo e conferir com a ferramenta de comparação."]),
    p("Cuidado: não deixe o fluxo antigo e o novo ligados ao mesmo tempo. Os gerentes receberiam tudo em dobro. "
      "Desligue o antigo antes de ligar o novo.", "EmpresaXAviso"),

    p("9. O que validar no primeiro envio", "Heading1"),
    lista(["O relatório chega ao dono depois dos e-mails aos gerentes.",
           "Data e hora do relatório no horário de Brasília.",
           "Uma falha forçada aparece no relatório e a execução termina como falha.",
           "Os e-mails aos gerentes saem iguais aos do mês anterior.",
           "O link da execução no relatório abre o histórico."]),

    p("10. Próximos passos", "Heading1"),
    lista(["Aprovar a prévia e escolher a opção A ou B.", "Rodar o primeiro envio com acompanhamento e validar a lista do item 9.",
           "Seguir para a versão 2 do fluxo, a evolução já em construção: envio só do que a coordenação marcou, sem "
           "duplicar, e aviso de problemas de cadastro."]),
])

partes = K.Documento.pacote(D, modelo=False)
doc = partes["word/document.xml"]
i, j = doc.index("<w:body>") + len("<w:body>"), doc.index("<w:sectPr>")
partes["word/document.xml"] = doc[:i] + corpo + doc[j:]
partes["word/_rels/document.xml.rels"] = re.sub(r'<Relationship Id="rIdLink"[^>]*/>', "", partes["word/_rels/document.xml.rels"])
partes["docProps/core.xml"] = K.core_xml(tk, "Melhoria do fluxo de cobrança: relatório de envio",
                                         "Antes e depois do relatório de envio no fluxo atual de cobrança de andaimes.")
SAIDA.write_bytes(K.empacotar(partes, (2026, 11, 10, 12, 0, 0)))
print(SAIDA)
