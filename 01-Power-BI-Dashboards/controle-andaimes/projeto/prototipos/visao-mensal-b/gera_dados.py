"""Gera dados.js (window.DADOS) a partir de ../visao-mensal/dados.json, sem alterar nenhum número nem nome.
Chaves já no vocabulário novo (diretoria, area). Uso: python -I gera_dados.py"""
import json
from pathlib import Path
pasta = Path(__file__).resolve().parent
d = json.loads((pasta.parent / "visao-mensal" / "dados.json").read_text(encoding="utf-8"))
(pasta / "dados.js").write_text("// GERADO por gera_dados.py — não editar.\nwindow.DADOS = " + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
print("ok", (pasta / "dados.js").stat().st_size, d["meta"]["gerado_em"])
