"""Testes das ferramentas (stdlib, dados fictícios).  python -I ferramentas/testes/test_ferramentas.py"""
import copy
import io
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
import zipfile

AQUI = pathlib.Path(__file__).resolve().parent
FERR = AQUI.parent
KIT = FERR.parent
sys.path.insert(0, str(FERR))
import contrato as ct  # noqa: E402
import flow_core as fc  # noqa: E402
import flowdiff  # noqa: E402
import flowdoc  # noqa: E402
import flowlint  # noqa: E402
import pacote  # noqa: E402
import sanitizar  # noqa: E402

RUIM = AQUI / "exemplos" / "fluxo-ruim.json"
BOM = AQUI / "exemplos" / "fluxo-bom.json"


def ids(achados):
    return {a.id for a in achados}


def rodar(script, entrada):
    return subprocess.run([sys.executable, "-I", str(FERR / script)], input=json.dumps(entrada),
                          capture_output=True, text=True, encoding="utf-8")


def xlsx_minimo(caminho, abas):
    """Grava um .xlsx mínimo com texto inline e números."""
    def celula(col, lin, v):
        ref = f"{chr(65 + col)}{lin}"
        if v is None:
            return ""
        if isinstance(v, (int, float)):
            return f'<c r="{ref}"><v>{v}</v></c>'
        t = str(v).replace("&", "&amp;").replace("<", "&lt;")
        return f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{t}</t></is></c>'
    with zipfile.ZipFile(caminho, "w") as z:
        folhas, rels = "", ""
        for i, (nome, linhas) in enumerate(abas.items(), 1):
            folhas += f'<sheet name="{nome}" sheetId="{i}" r:id="rId{i}"/>'
            rels += f'<Relationship Id="rId{i}" Type="x" Target="worksheets/s{i}.xml"/>'
            corpo = "".join(f'<row r="{n}">' + "".join(celula(c, n, v) for c, v in enumerate(l)) + "</row>" for n, l in enumerate(linhas, 1))
            z.writestr(f"xl/worksheets/s{i}.xml", f'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>{corpo}</sheetData></worksheet>')
        z.writestr("xl/workbook.xml", f'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>{folhas}</sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{rels}</Relationships>')


def pacote_de(pasta, bruto, contas=("conta@empresa.example",)):
    fid = "11111111-1111-1111-1111-111111111111"
    base = pathlib.Path(pasta)
    d = base / "Microsoft.Flow" / "flows" / fid
    d.mkdir(parents=True)
    (d / "definition.json").write_text(json.dumps(bruto), encoding="utf-8")
    (d / "connectionsMap.json").write_text(json.dumps({k: "x" for k in bruto["properties"]["connectionReferences"]}), encoding="utf-8")
    (d / "apisMap.json").write_text("{}", encoding="utf-8")
    (base / "Microsoft.Flow" / "flows" / "manifest.json").write_text(json.dumps({"flowAssets": {"assetPaths": [fid]}}), encoding="utf-8")
    recursos = {f"c{i}": {"type": "Microsoft.PowerApps/apis/connections", "details": {"displayName": c}} for i, c in enumerate(contas)}
    (base / "manifest.json").write_text(json.dumps({"schema": "1.0", "resources": recursos}), encoding="utf-8")
    return base


class Lint(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ruim = flowlint.revisar(fc.carregar(RUIM))
        cls.bom = flowlint.revisar(fc.carregar(BOM))

    def test_detecta_cada_problema_do_exemplo_ruim(self):
        esperadas = {"PA002", "PA003", "PA004", "PA007", "PA101", "PA102", "PA103", "PA104", "PA105", "PA106", "PA107",
                     "PA108", "PA109", "PA110", "PA111", "PA112", "PA113", "PA117", "PA201", "PA202", "PA203", "PA204",
                     "PA207", "PA301", "PA303", "PA304"}
        self.assertEqual(esperadas - ids(self.ruim), set())

    def test_exemplo_bom_nao_tem_erro_nem_aviso(self):
        problemas = [(a.id, a.local, a.mensagem) for a in self.bom if a.nivel in ("ERRO", "AVISO")]
        self.assertEqual(problemas, [])

    def test_relatorio_nao_expoe_endereco_nem_segredo(self):
        texto = flowlint.relatorio_md(fc.carregar(RUIM), self.ruim)
        self.assertNotIn("pessoa@empresa.example", texto)
        self.assertNotIn("abcdefghijklmnopqrstuvwxyz123456", texto)
        self.assertIn("empresa.example", texto)

    def test_envio_em_lacos_aninhados_aparece_uma_vez(self):
        self.assertEqual(len([a for a in self.ruim if a.id == "PA105"]), 1)

    def test_config_desliga_e_muda_nivel(self):
        r = flowlint.revisar(fc.carregar(RUIM), {"desligar": ["PA301"], "niveis": {"PA111": "AVISO"}})
        self.assertNotIn("PA301", ids(r))
        self.assertEqual(next(a for a in r if a.id == "PA111").nivel, "AVISO")

    def test_dominios_internos_apontam_externos(self):
        r = flowlint.revisar(fc.carregar(RUIM), {"dominios_internos": ["empresa.example"]})
        self.assertIn("1 endereço", next(a for a in r if a.id == "PA209").mensagem)

    def _def(self, acoes, **extra):
        d = {"parameters": {"$authentication": {}, "$connections": {}}, "triggers": {"t": {"type": "Request"}}, "actions": acoes}
        d.update(extra)
        return fc.Fluxo("x", d, {}, {}, {}, "x")

    def test_ciclo(self):
        r = flowlint.revisar(self._def({"a": {"type": "Compose", "runAfter": {"b": ["Succeeded"]}}, "b": {"type": "Compose", "runAfter": {"a": ["Succeeded"]}}}))
        self.assertIn("PA005", ids(r))

    def test_sem_gatilho_e_sem_parametros(self):
        r = flowlint.revisar(fc.Fluxo("x", {"triggers": {}, "actions": {}}, {}, {}, {}, "x"))
        self.assertTrue({"PA001", "PA008"} <= ids(r))

    def test_limites(self):
        muitas = {f"a{i}": {"type": "Compose", "runAfter": {}} for i in range(501)}
        self.assertIn("PA006", ids(flowlint.revisar(self._def(muitas))))
        longo = {"a": {"type": "Compose", "runAfter": {}, "inputs": "@" + "x" * 8200}}
        self.assertIn("PA006", ids(flowlint.revisar(self._def(longo))))
        nome = {"n" * 81: {"type": "Compose", "runAfter": {}}}
        self.assertIn("PA006", ids(flowlint.revisar(self._def(nome))))

    def test_parametro_nao_declarado(self):
        r = flowlint.revisar(self._def({"a": {"type": "Compose", "runAfter": {}, "inputs": "@parameters('nao_existe')"}}))
        self.assertIn("PA009", ids(r))

    def test_destinatario_de_parametro_nao_e_dado_da_fonte(self):
        envio = {"type": "OpenApiConnection", "runAfter": {}, "inputs": {
            "host": {"apiId": "/providers/Microsoft.PowerApps/apis/shared_office365", "connectionName": "c", "operationId": "SendEmailV2"},
            "parameters": {"emailMessage/To": "@parameters('$connections')"}}}
        self.assertNotIn("PA117", ids(flowlint.revisar(self._def({"a": envio}))))
        envio["inputs"]["parameters"]["emailMessage/To"] = "@{outputs('b')}"
        self.assertIn("PA117", ids(flowlint.revisar(self._def({"a": envio, "b": {"type": "Compose", "runAfter": {}}}))))

    def test_catch_sem_terminate(self):
        r = flowlint.revisar(self._def({"Try": {"type": "Scope", "runAfter": {}, "actions": {}},
                                        "Catch": {"type": "Compose", "runAfter": {"Try": ["Failed"]}, "inputs": "x"}}))
        self.assertIn("PA115", ids(r))
        self.assertNotIn("PA101", ids(r))

    def test_saida_de_escopo_irmao_com_dependencia_nao_avisa(self):
        r = flowlint.revisar(self._def({
            "Ler": {"type": "Compose", "runAfter": {}, "inputs": "x"},
            "Laco": {"type": "Foreach", "runAfter": {"Ler": ["Succeeded"]}, "foreach": "@outputs('Ler')", "actions": {
                "Usa": {"type": "Compose", "runAfter": {}, "inputs": "@concat(outputs('Ler'), items('Laco'))"}}}}))
        self.assertNotIn("PA007", ids(r))
        self.assertNotIn("PA003", ids(r))

    def test_regras_tem_fonte_e_correcao(self):
        for rid, (nivel, titulo, correcao, fonte) in flowlint.REGRAS.items():
            self.assertIn(nivel, ("ERRO", "AVISO", "INFO"), rid)
            self.assertTrue(titulo and correcao, rid)
            self.assertIn(fonte, flowlint.FONTE, rid)


class Padroes(unittest.TestCase):
    def test_cada_padrao_tem_estrutura_valida(self):
        arquivos = sorted((KIT / "padroes").glob("*.json"))
        self.assertGreaterEqual(len(arquivos), 7)
        for arq in arquivos:
            with self.subTest(arq.name):
                dados = json.loads(arq.read_text(encoding="utf-8"))
                self.assertTrue(dados.get("_leia"))
                defin = {"parameters": {"$authentication": {}, "$connections": {}}, "triggers": {"t": {"type": "Request"}}, "actions": dados["actions"]}
                erros = [a for a in flowlint.revisar(fc.Fluxo(arq.stem, defin, {}, {}, {}, str(arq))) if a.nivel == "ERRO"]
                self.assertEqual(erros, [])


class Leitura(unittest.TestCase):
    def test_definicao_pura_e_pacote(self):
        bruto = json.loads(BOM.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as t:
            pura = pathlib.Path(t) / "d.json"
            pura.write_text(json.dumps(bruto["properties"]["definition"]), encoding="utf-8")
            self.assertTrue(fc.carregar(pura).acoes)
            base = pacote_de(pathlib.Path(t) / "p", bruto)
            self.assertEqual(fc.carregar(base).nome, bruto["properties"]["displayName"])

    def test_definicao_usa_contexto_do_pacote_vizinho(self):
        bruto = json.loads(BOM.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as t:
            pasta = pathlib.Path(t) / "fluxos" / "x"
            pacote_de(pasta / "pacote", bruto)
            definicao = copy.deepcopy(bruto["properties"]["definition"])
            definicao["actions"]["Conexao_inexistente"] = {
                "type": "OpenApiConnection", "runAfter": {},
                "inputs": {"host": {"apiId": "/providers/Microsoft.PowerApps/apis/shared_x", "connectionName": "shared_x", "operationId": "GetX"}}}
            arq = pasta / "definition.json"
            arq.write_text(json.dumps(definicao), encoding="utf-8")
            fluxo = fc.carregar(arq)
            self.assertEqual(fluxo.nome, bruto["properties"]["displayName"])
            self.assertTrue(fluxo.manifesto)
            self.assertIn("PA004", ids(flowlint.revisar(fluxo)))
            r = rodar("gancho_lint.py", {"tool_input": {"file_path": str(arq)}})
            self.assertEqual(r.returncode, 2)
            self.assertIn("PA004", r.stderr)
            # A pasta do fluxo no projeto (definição + pacote/) é um fluxo só: o de trabalho.
            da_pasta = fc.carregar(pasta)
            self.assertIn("Conexao_inexistente", da_pasta.definicao["actions"])
            self.assertEqual(da_pasta.nome, bruto["properties"]["displayName"])

    def test_entrada_invalida(self):
        with tempfile.TemporaryDirectory() as t:
            ruim = pathlib.Path(t) / "x.json"
            ruim.write_text("{não é json", encoding="utf-8")
            with self.assertRaises(fc.ErroFluxo):
                fc.carregar(ruim)
            with self.assertRaises(fc.ErroFluxo):
                fc.carregar(pathlib.Path(t) / "nao-existe.json")

    def test_decodifica_nome_sharepoint(self):
        self.assertEqual(fc.decodificar_nome_sp("E_x002d_MAIL_x0020_GR"), "E-MAIL GR")


class Pacote(unittest.TestCase):
    def test_ida_e_volta_preserva_o_significado(self):
        bruto = json.loads(BOM.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as t:
            base = pacote_de(pathlib.Path(t) / "p", bruto)
            saida, _ = pacote.montar(base, pathlib.Path(t) / "s.zip")
            nomes = zipfile.ZipFile(saida).namelist()
            self.assertTrue(all("\\" not in n for n in nomes))
            r = flowdiff.comparar(fc.carregar(base), fc.carregar(saida))
            self.assertFalse(flowdiff.tem_diferenca(r))
            pasta = pacote.extrair(saida, pathlib.Path(t) / "e")
            self.assertTrue((pasta / "manifest.json").is_file())

    def test_recusa_sobrescrever_e_erro_de_revisao(self):
        bruto = json.loads(BOM.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as t:
            base = pacote_de(pathlib.Path(t) / "p", bruto)
            existente = pathlib.Path(t) / "s.zip"
            existente.write_bytes(b"x")
            with self.assertRaises(fc.ErroFluxo):
                pacote.montar(base, existente)
            ruim = copy.deepcopy(bruto["properties"]["definition"])
            ruim["actions"]["Quebrada"] = {"type": "Compose", "runAfter": {}, "inputs": "@body('Nao_existe')"}
            arq = pathlib.Path(t) / "nova.json"
            arq.write_text(json.dumps(ruim), encoding="utf-8")
            with self.assertRaises(fc.ErroFluxo):
                pacote.montar(base, pathlib.Path(t) / "n.zip", arq)
            self.assertFalse((pathlib.Path(t) / "n.zip").exists())
            pacote.montar(base, pathlib.Path(t) / "f.zip", arq, forcar=True)

    def test_recusa_conexao_sem_mapa(self):
        bruto = json.loads(BOM.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as t:
            base = pacote_de(pathlib.Path(t) / "p", bruto)
            d = next(base.glob("Microsoft.Flow/flows/*/connectionsMap.json"))
            d.write_text(json.dumps({"shared_office365": "x"}), encoding="utf-8")
            with self.assertRaises(fc.ErroFluxo) as e:
                pacote.montar(base, pathlib.Path(t) / "c.zip")
            self.assertIn("shared_excelonlinebusiness", str(e.exception))

    def test_extrair_bloqueia_caminho_inseguro(self):
        with tempfile.TemporaryDirectory() as t:
            z = pathlib.Path(t) / "mal.zip"
            with zipfile.ZipFile(z, "w") as f:
                f.writestr("../fora.txt", "x")
            with self.assertRaises(fc.ErroFluxo):
                pacote.extrair(z, pathlib.Path(t) / "d")
            self.assertFalse((pathlib.Path(t) / "fora.txt").exists())


class Sanitizar(unittest.TestCase):
    def test_remove_dados_e_mantem_json_e_significado(self):
        bruto = json.loads(RUIM.read_text(encoding="utf-8"))
        bruto["properties"]["definition"]["actions"]["Selecionar"]["metadata"] = {
            "/PASTA/Dados.xlsx": "01ABCDEFGHIJKLMNOPQRSTUVWXYZ012345", "id": "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"}
        with tempfile.TemporaryDirectory() as t:
            base = pacote_de(pathlib.Path(t) / "p", bruto)
            s, _ = sanitizar.sanitizar(base, pathlib.Path(t) / "limpo", ["Fictício"])
            limpo = next((pathlib.Path(t) / "limpo").rglob("definition.json"))
            texto = limpo.read_text(encoding="utf-8")
            json.loads(texto)
            for dado in ("pessoa@empresa.example", "01ABCDEFGH", "aaaaaaaa-bbbb", "Dados.xlsx"):
                self.assertNotIn(dado, texto)
            self.assertEqual(sanitizar.verificar(pathlib.Path(t) / "limpo")[0], {})
            antes, depois = fc.carregar(base), fc.carregar(limpo)
            self.assertEqual({n.nome for n in fc.percorrer(antes.acoes)}, {n.nome for n in fc.percorrer(depois.acoes)})

    def test_mesmo_valor_mesma_troca(self):
        s = sanitizar.Sanitizador()
        self.assertEqual(s.limpar("usuario@exemplo.com usuario@exemplo.com"), "<EMAIL_1> <EMAIL_1>")

    def test_recusa_saida_com_conteudo(self):
        with tempfile.TemporaryDirectory() as t:
            saida = pathlib.Path(t) / "s"
            saida.mkdir()
            (saida / "x").write_text("x")
            with self.assertRaises(fc.ErroFluxo):
                sanitizar.sanitizar(RUIM, saida)


class Doc(unittest.TestCase):
    def test_documento_sem_dados_e_com_diagrama(self):
        texto = flowdoc.documentar(fc.carregar(RUIM))
        self.assertIn("```mermaid", texto)
        self.assertNotIn("pessoa@empresa.example", texto)
        self.assertIn("VALOR", texto)

    def test_diagrama_estavel(self):
        f = fc.carregar(RUIM)
        self.assertEqual(flowdoc.diagrama(f), flowdoc.diagrama(f))

    def test_if_gera_ramos(self):
        self.assertIn('"sim"', flowdoc.diagrama(fc.carregar(BOM)))


class Diff(unittest.TestCase):
    def test_ignora_metadados_detecta_mudanca(self):
        a = fc.carregar(BOM)
        b = copy.deepcopy(a)
        no = b.acoes["Tratar_falha"]
        no["metadata"] = {"operationMetadataId": "novo"}
        self.assertFalse(flowdiff.tem_diferenca(flowdiff.comparar(a, b)))
        no["runAfter"]["Executar_processo"] = ["Failed"]
        b.acoes["Nova"] = {"type": "Compose"}
        r = flowdiff.comparar(a, b)
        self.assertIn("Tratar_falha", r["alteradas"])
        self.assertEqual(r["adicionadas"], ["Nova"])


class Contrato(unittest.TestCase):
    CONTRATO = {"fontes": {
        "Dados": {"aba": "Dados", "chave": "TAG", "colunas": {
            "TAG": {"tipo": "texto"}, "AREA": {"tipo": "texto"}, "VALOR": {"tipo": "numero"}, "DATA": {"tipo": "data"}}},
        "Resp": {"aba": "Resp", "colunas": {"AREA": {"tipo": "texto"}, "EMAIL": {"tipo": "email"}}}},
        "cobertura": [{"de": {"fonte": "Dados", "coluna": "AREA"}, "em": {"fonte": "Resp", "coluna": "AREA"}}]}

    def _verifica(self, dados, resp):
        with tempfile.TemporaryDirectory() as t:
            x = pathlib.Path(t) / "p.xlsx"
            xlsx_minimo(x, {"Dados": dados, "Resp": resp})
            return ct.verificar(self.CONTRATO, x)[0]

    def test_ok(self):
        r = self._verifica([["TAG", "AREA", "VALOR", "DATA"], ["T1", "A", 10.5, 46000]], [["AREA", "EMAIL"], ["A", "a@empresa.example"]])
        self.assertEqual(r, [])

    def test_acha_problemas_reais(self):
        r = self._verifica(
            [["TAG", "AREA", "VALOR", "DATA"], ["T1", "A", "abc", 46000], ["T1", "B ", None, "ontem"], ["T3", "C", 1, 46000], ["T4", "D", 1, 46000]],
            [["AREA", "EMAIL"], ["A", "invalido"], ["B", "b@empresa.example"], ["D", "d1@empresa.example"], ["D", "d2@empresa.example"]])
        texto = " ".join(m for _, _, m in r)
        self.assertIn("fora do tipo numero", texto)
        self.assertIn("vazio", texto)
        self.assertIn("fora do tipo data", texto)
        self.assertIn("fora do tipo email", texto)
        self.assertIn("Chave 'TAG' repetida", texto)
        self.assertIn("espaço nas bordas", texto)
        self.assertIn("ninguém receberia", texto)
        self.assertIn("envio duplicado", texto)

    def test_coluna_renomeada_bloqueia(self):
        r = self._verifica([["TAG", "AREA NOVA", "VALOR", "DATA"], ["T1", "A", 1, 46000]], [["AREA", "EMAIL"], ["A", "a@empresa.example"]])
        self.assertTrue(any(n == "BLOQUEIA" and "'AREA'" in m for n, _, m in r))

    def test_extrai_colunas_por_origem(self):
        c = ct.extrair_colunas(fc.carregar(RUIM))
        self.assertIn("VALOR", c["Listar_linhas_presentes_em_uma_tabela"])
        self.assertIn("EMAIL", c["Get_items"])

    def test_esqueleto(self):
        e = ct.esqueleto(fc.carregar(RUIM))
        self.assertTrue(e["fontes"]["Get_items"]["colunas"]["EMAIL"]["obrigatoria"])


class Ganchos(unittest.TestCase):
    def _evento(self, caminho):
        return {"tool_name": "Write", "tool_input": {"file_path": str(caminho)}}

    def test_lint_bloqueia_erro_e_ignora_outros(self):
        with tempfile.TemporaryDirectory() as t:
            d = pathlib.Path(t) / "fluxos" / "x"
            d.mkdir(parents=True)
            alvo = d / "definition.json"
            alvo.write_text(RUIM.read_text(encoding="utf-8"), encoding="utf-8")
            r = rodar("gancho_lint.py", self._evento(alvo))
            self.assertEqual(r.returncode, 2)
            self.assertIn("PA003", r.stderr)
            alvo.write_text(BOM.read_text(encoding="utf-8"), encoding="utf-8")
            self.assertEqual(rodar("gancho_lint.py", self._evento(alvo)).returncode, 0)
            self.assertEqual(rodar("gancho_lint.py", self._evento(pathlib.Path(t) / "outro.json")).returncode, 0)

    def test_guarda_pede_confirmacao_exceto_em_leitura(self):
        for nome in ("mcp__flowagent__update_flow", "mcp__plugin_power-automate_flowagent__delete_flow", "mcp__flowagent__desconhecida"):
            saida = json.loads(rodar("gancho_guarda.py", {"tool_name": nome}).stdout)
            self.assertEqual(saida["hookSpecificOutput"]["permissionDecision"], "ask", nome)
        for nome in ("mcp__flowagent__list_environments", "mcp__flowagent__validate_flow", "mcp__flowagent__get_flow"):
            self.assertEqual(rodar("gancho_guarda.py", {"tool_name": nome}).stdout.strip(), "", nome)


if __name__ == "__main__":
    unittest.main()
