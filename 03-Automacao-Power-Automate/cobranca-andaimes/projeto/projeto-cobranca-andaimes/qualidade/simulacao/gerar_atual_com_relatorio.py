"""Gera fluxos/atual-com-relatorio/ a partir do fluxo atual, SÓ com acréscimos (relatório de envio ao dono).
Uso: python -I qualidade/simulacao/gerar_atual_com_relatorio.py <raiz-do-projeto>
A única alteração em ação existente é o runAfter de Listar_linhas_presentes_em_uma_tabela, que passa a esperar a
inicialização das variáveis (Initialize variable precisa rodar antes de qualquer uso). Não toca na pasta original."""
import copy
import json
import pathlib
import sys

RAIZ = pathlib.Path(sys.argv[1])
ORIG = RAIZ / "fluxos" / "REFINARIA-02-COBRANCA-DE-ANDAIME-CONTRATADA"
NOVA = RAIZ / "fluxos" / "atual-com-relatorio"
TZ = "E. South America Standard Time"
DONO = "usuario@exemplo.com"
ENVIO = "Enviar_um_email_de_uma_caixa_de_correio_compartilhada_(V2)"

d = json.loads((ORIG / "definition.json").read_text(encoding="utf-8-sig"))
A = d["actions"]
interno = A["For_each_2"]["actions"]["For_each"]["actions"]
para_atual = interno[ENVIO]["inputs"]["parameters"]["emailMessage/To"]
assert para_atual.startswith("@{") and "}" in para_atual


def E(x):
    return f"replace(replace(replace(string({x}), '&', '&amp;'), '<', '&lt;'), '>', '&gt;')"


agora = f"convertFromUtc(utcNow(), '{TZ}', 'dd/MM/yyyy HH:mm')"
registro = {
    "area": "@items('For_each')?['AREA']",
    "para": para_atual,  # a mesma expressão do campo Para do envio: guarda os dois e-mails como saíram
    "linhas": "@length(body('Matriz_do_filtro'))",
    "horario": f"@{agora}",
}
# 1. variáveis (início)
novas_raiz = {
    "Iniciar_envios": {"type": "InitializeVariable", "runAfter": {},
                       "inputs": {"variables": [{"name": "envios", "type": "array", "value": []}]}},
    "Iniciar_linhas_enviadas": {"type": "InitializeVariable", "runAfter": {"Iniciar_envios": ["Succeeded"]},
                                "inputs": {"variables": [{"name": "linhas_enviadas", "type": "integer", "value": 0}]}},
}
A["Listar_linhas_presentes_em_uma_tabela"]["runAfter"] = {"Iniciar_linhas_enviadas": ["Succeeded"]}

# 2. dentro do laço interno, depois do envio
interno["Registrar_envio_ok"] = {"type": "AppendToArrayVariable", "runAfter": {ENVIO: ["Succeeded"]},
                                 "inputs": {"name": "envios", "value": dict(registro, status="Enviado", erro="")}}
interno["Somar_linhas_enviadas"] = {"type": "IncrementVariable", "runAfter": {"Registrar_envio_ok": ["Succeeded"]},
                                    "inputs": {"name": "linhas_enviadas", "value": "@length(body('Matriz_do_filtro'))"}}
interno["Registrar_envio_com_falha"] = {
    "type": "AppendToArrayVariable", "runAfter": {ENVIO: ["Failed", "TimedOut"]},
    "inputs": {"name": "envios", "value": dict(registro, status="Falhou", erro=(
        f"@take(if(equals(actions('{ENVIO}')?['error']?['message'], null), string(actions('{ENVIO}')?['outputs']?['body']), "
        f"string(actions('{ENVIO}')?['error']?['message'])), 300)"))}}
# ação neutra: única terminal da iteração, para a falha tratada não derrubar o laço (lição C1 da v2)
interno["Fim_do_envio"] = {"type": "Compose", "runAfter": {"Somar_linhas_enviadas": ["Succeeded", "Skipped"],
                                                          "Registrar_envio_com_falha": ["Succeeded", "Skipped"]},
                           "inputs": "@items('For_each')?['AREA']"}

# 3. relatório depois do For_each externo
TD = "border:1px solid #666;padding:5px"
TH = "border:1px solid #666;background:#E6E6E6;padding:5px;text-align:left"
mes = f"convertFromUtc(utcNow(), '{TZ}', 'MM/yyyy')"
n_ok = "length(body('Envios_com_sucesso'))"
n_f = "length(body('Envios_com_falha'))"
linha = ("@concat('<tr>', " + ", ".join(
    f"'<td style=\"{TD}{x[1]}\">', {x[0]}, '</td>'" for x in [
        (E("item()?['area']"), ""), (E("item()?['para']"), ""), ("string(item()?['linhas'])", ";text-align:right"),
        ("item()?['horario']", ""),
        (f"if(equals(item()?['status'], 'Falhou'), concat('<b>Falhou</b>: ', {E(chr(105)+'tem()?[' + chr(39) + 'erro' + chr(39) + ']')}), 'Enviado')", "")])
    + ", '</tr>')")
cab = "".join(f'<th style="{TH}">{t}</th>' for t in ("Área", "Para", "Linhas", "Horário", "Status"))
estado = "actions('For_each_2')?['status']"
corpo = (
    "@concat('<div style=\"font-family:Arial,sans-serif;color:#222\">', "
    "'<p style=\"font-size:15px;line-height:1.45;margin:0 0 6px\"><b>Relatório de envio da cobrança de andaimes — ', " + mes + ", '</b></p>', "
    "'<p style=\"font-size:13px;line-height:1.45;margin:0 0 8px;color:#444\">E-mails enviados: <b>', string(" + n_ok + "), "
    "'</b> · Linhas enviadas: <b>', string(variables('linhas_enviadas')), '</b> · Falhas: <b>', string(" + n_f + "), "
    "'</b> · Mês: ', " + mes + ", '</p>', "
    "if(equals(" + estado + ", 'Succeeded'), '', concat('<p style=\"font-size:13px;line-height:1.45;margin:0 0 8px;color:#A00\"><b>Atenção:</b> o laço de envio terminou como ', "
    "string(" + estado + "), '. Confira o histórico da execução: pode haver áreas sem tentativa de envio.</p>')), "
    "if(empty(variables('envios')), '<p style=\"font-size:13px\">Nenhum e-mail foi tentado nesta execução.</p>', "
    f"concat('<div style=\"overflow-x:auto\"><table style=\"border-collapse:collapse;width:100%;font-size:13px\"><tr>{cab}</tr>', "
    "join(body('Montar_linhas_do_relatorio'), ''), '</table></div>')), "
    "'<p style=\"font-size:12px;color:#555;margin:16px 0 0\">Áreas sem responsável na lista do SharePoint não geram e-mail e não aparecem na tabela. "
    "Link da execução: https://make.powerautomate.com/environments/', workflow()?['tags']?['environmentName'], '/flows/', workflow()?['name'], "
    "'/runs/', workflow()?['run']?['name'], '</p></div>')")
assunto = f"@concat('[Andaimes Contratada-C] Relatório de envio – ', {mes}, ': ', string({n_ok}), ' e-mails, ', string({n_f}), ' falhas')"
tudo = ["Succeeded", "Failed", "Skipped", "TimedOut"]
novas_fim = {
    "Envios_com_sucesso": {"type": "Query", "runAfter": {"For_each_2": tudo},
                           "inputs": {"from": "@variables('envios')", "where": "@equals(item()?['status'], 'Enviado')"}},
    "Envios_com_falha": {"type": "Query", "runAfter": {"Envios_com_sucesso": ["Succeeded"]},
                         "inputs": {"from": "@variables('envios')", "where": "@equals(item()?['status'], 'Falhou')"}},
    "Montar_linhas_do_relatorio": {"type": "Select", "runAfter": {"Envios_com_falha": ["Succeeded"]},
                                   "inputs": {"from": "@variables('envios')", "select": linha}},
    "Montar_relatorio": {"type": "Compose", "runAfter": {"Montar_linhas_do_relatorio": ["Succeeded"]}, "inputs": corpo},
    "Enviar_relatorio_ao_dono": {"type": "OpenApiConnection", "runAfter": {"Montar_relatorio": ["Succeeded"]}, "inputs": {
        "host": {"apiId": "/providers/Microsoft.PowerApps/apis/shared_office365", "connectionName": "shared_office365",
                 "operationId": "SendEmailV2"},
        "parameters": {"emailMessage/To": DONO, "emailMessage/Subject": assunto,
                       "emailMessage/Body": "@outputs('Montar_relatorio')", "emailMessage/Importance": "Normal"}}},
    "Houve_falha_no_envio": {"type": "If", "runAfter": {"Enviar_relatorio_ao_dono": ["Succeeded", "Failed", "TimedOut"]},
                             "expression": {"or": [{"greater": [f"@{n_f}", 0]},
                                                   {"not": {"equals": [f"@{estado}", "Succeeded"]}}]},
                             "actions": {"Encerrar_com_falha": {"type": "Terminate", "runAfter": {}, "inputs": {
                                 "runStatus": "Failed", "runError": {"code": "EnvioComFalha",
                                                                     "message": "Houve falha de envio: ver o relatório enviado ao dono."}}}}},
}
d["actions"] = {**novas_raiz, **A, **novas_fim}
(NOVA / "definition.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

# pacote: mesma estrutura e conexões; nome novo, importação como novo, alerta de falha ligado
pac = NOVA / "pacote"
man = json.loads((pac / "manifest.json").read_text(encoding="utf-8-sig"))
fid = "c2187eb4-5388-40f1-5f07-cf40532be37e"
nome = "[REFINARIA 02] COBRANÇA DE ANDAIME Contratada-C (com relatório)"
man["resources"][fid]["suggestedCreationType"] = "New"
man["resources"][fid]["details"]["displayName"] = nome
man["details"]["displayName"] = nome
(pac / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
arq = pac / "Microsoft.Flow" / "flows" / fid / "definition.json"
dp = json.loads(arq.read_text(encoding="utf-8-sig"))
dp["properties"]["displayName"] = nome
dp["properties"]["flowFailureAlertSubscribed"] = True
dp["properties"]["definition"] = d
arq.write_text(json.dumps(dp, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("gerado", NOVA)
