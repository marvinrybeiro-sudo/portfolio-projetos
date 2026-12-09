"""Captura palcos 1600x900 dos protótipos HTML (cópias de trabalho; os originais não são tocados)."""
import shutil, subprocess, sys, pathlib, time
from PIL import Image
RAIZ = pathlib.Path("C:/Users/usuario/Downloads/CentralBalancas/prototipos")
AQUI = pathlib.Path(__file__).resolve().parent
EDGE = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
INJ = """<style>html,body{margin:0!important;padding:0!important;overflow:hidden!important;background:#fff!important}
.barra,.barra-prototipo,.rodape,body>header,body>footer,.notas,.ir-rodape{display:none!important}
.externo,.palco-externo{margin:0!important;width:1600px!important;height:900px!important;position:relative!important}
.palco{box-shadow:none!important}</style>
<script>(function(){function f(){var p=document.getElementById('palco')||document.querySelector('.palco');if(!p)return;p.style.transform='scale(1)';
var e=p.parentElement;if(e){e.style.width='1600px';e.style.height='900px';e.style.margin='0'}}
f();addEventListener('resize',f);setInterval(f,100);})();</script>"""

def prepara(nome):
    dst = AQUI / "proto" / nome
    if not dst.exists():
        shutil.copytree(RAIZ / nome, dst)
    html = (RAIZ / nome / "index.html").read_text(encoding="utf-8")
    (dst / "cap.html").write_text(html.replace("</body>", INJ + "</body>"), encoding="utf-8")
    return dst

def captura(nome, query, saida, espera=4000):
    saida = str(pathlib.Path(saida).resolve()); dst = prepara(nome)
    url = "file:///" + (dst / "cap.html").as_posix() + query
    cmd = [EDGE, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
           f"--user-data-dir={AQUI/'edgeprof'}", f"--virtual-time-budget={espera}", f"--screenshot={saida}",
           "--window-size=1600,900", url]
    subprocess.run(cmd, capture_output=True, timeout=120)
    im = Image.open(saida)
    ext = im.convert("L").getextrema()
    print(saida, im.size, "extrema", ext)

if __name__ == "__main__":
    nome, query, saida = sys.argv[1:4]
    captura(nome, query, saida)
