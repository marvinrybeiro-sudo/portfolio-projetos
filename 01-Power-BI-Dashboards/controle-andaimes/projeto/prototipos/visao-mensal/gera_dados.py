"""Gera dados.js (window.DADOS) a partir de dados.json, sem alterar nenhum número.

dados.json vem da réplica das regras (qualidade/scripts/replica_v2.py).
Embute os dados em JS porque fetch() de arquivo local falha em file://.
Uso: python -I gera_dados.py   (rodar nesta pasta ou passar o caminho da pasta)
"""
import json
import sys
from pathlib import Path

pasta = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
origem = pasta / "dados.json"
destino = pasta / "dados.js"

dados = json.loads(origem.read_text(encoding="utf-8"))
corpo = json.dumps(dados, ensure_ascii=False, separators=(",", ":"))
destino.write_text(
    "// GERADO por gera_dados.py a partir de dados.json — não editar à mão.\n"
    "// Dados FICTÍCIOS (dados-ficticios/gerar_dados_ficticios.py).\n"
    f"window.DADOS = {corpo};\n",
    encoding="utf-8",
)
print(f"{destino.name}: {destino.stat().st_size:,} bytes; gerado_em da réplica = {dados['meta']['gerado_em']}")
