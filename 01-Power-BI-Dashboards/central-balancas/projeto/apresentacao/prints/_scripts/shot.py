import subprocess, pathlib, sys
from PIL import Image
AQUI = pathlib.Path(__file__).resolve().parent
EDGE = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
def shot(html, png, w=1600, h=900, dsf=1, espera=1500):
    png = str(pathlib.Path(png).resolve()); html = pathlib.Path(html).resolve()
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--hide-scrollbars", f"--force-device-scale-factor={dsf}",
                    f"--user-data-dir={AQUI/'edgeprof'}", f"--virtual-time-budget={espera}", f"--screenshot={png}",
                    f"--window-size={w},{h}", "file:///" + html.as_posix()], capture_output=True, timeout=120)
    im = Image.open(png); print(pathlib.Path(png).name, im.size, im.convert("L").getextrema())
if __name__ == "__main__":
    shot(sys.argv[1], sys.argv[2])
