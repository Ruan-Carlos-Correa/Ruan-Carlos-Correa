"""Grava uma parte do giro da cidade.

python grava.py noite|dia [quadros] [parte] [partes]

Cada parte sai em saida/<tema>-<parte>.mkv; junta.py cola tudo em AVIF. Os quadros vão direto
para o ffmpeg, sem acumular na memória. Precisa de Chrome, ffmpeg, gh e `npm ci`.
"""
import base64
import functools
import http.server
import io
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

LOGIN = "Ruan-Carlos-Correa"
R = Path(__file__).parent
SAIDA = R / "saida"
tema = sys.argv[1]
N, parte, partes = (int(a) for a in (sys.argv[2:] + ["360", "0", "1"][len(sys.argv) - 2:]))
VW, VH, ESC, QPS = 846, 586, 2, 30  # 846 px é a largura do README; ESC 2 = nítido em tela de alta definição
W, H = VW * ESC, VH * ESC
COR = "#0d1117" if tema == "noite" else "#ffffff"
PLACA = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] if os.environ.get("CI") else ["--use-angle=d3d11", "--enable-gpu"]


def buscar():
    q = "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
    r = subprocess.run(["gh", "api", "graphql", "-f", f"query={q}", "-f", f"l={LOGIN}"], check=True, capture_output=True, text=True, encoding="utf-8")
    semanas = json.loads(r.stdout)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [[d["date"], d["contributionCount"]] for s in semanas for d in s["contributionDays"] if d["contributionCount"]]


class Quieto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def rampa(v, m=30 * ESC):
    k = min(1, max(0, v / m))
    return round(255 * k * k * (3 - 2 * k))


SAIDA.mkdir(exist_ok=True)
dias = buscar()
assert len(dias) > 20, f"só {len(dias)} dias com contribuição: algo errado na busca, melhor manter a cidade atual"
(R / "dias.json").write_text(json.dumps(dias), encoding="utf-8")
print(len(dias), "dias,", sum(n for _, n in dias), "contribuições", flush=True)

# as bordas somem no fundo do GitHub, para a imagem não ter moldura
mx, my = Image.new("L", (W, 1)), Image.new("L", (1, H))
mx.putdata([rampa(min(x, W - 1 - x)) for x in range(W)])
my.putdata([rampa(min(y, H - 1 - y)) for y in range(H)])
mascara = ImageChops.multiply(mx.resize((W, H)), my.resize((W, H)))
papel = Image.new("RGB", (W, H), COR)

srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quieto, directory=str(R)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
quadros = range(N * parte // partes, N * (parte + 1) // partes)
ff = subprocess.Popen(
    ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(QPS), "-i", "-",
     "-vf", "scale=out_color_matrix=bt709:out_range=pc,format=yuv420p10le", "-color_range", "pc", "-colorspace", "bt709",
     "-color_primaries", "bt709", "-color_trc", "iec61966-2-1", "-c:v", "libsvtav1", "-preset", "5", "-crf", "35", "-g", "999",
     str(SAIDA / f"{tema}-{parte}.mkv")], stdin=subprocess.PIPE)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--ignore-gpu-blocklist", *PLACA])
    pg = b.new_page(viewport=dict(width=VW, height=VH))
    pg.set_default_timeout(180000)
    pg.on("pageerror", lambda e: print("erro na cena:", e, flush=True))
    pg.goto(f"http://127.0.0.1:{srv.server_port}/cena.html?tema={tema}&pr={ESC * 1.5}")
    pg.wait_for_function("window.pronto")
    t0 = time.time()
    for i in quadros:
        d = pg.evaluate(f"(quadro({i / N}),document.querySelector('canvas').toDataURL('image/jpeg',.98))")
        im = Image.open(io.BytesIO(base64.b64decode(d.split(",")[1]))).convert("RGB").resize((W, H), Image.LANCZOS)
        im = Image.composite(ImageChops.screen(im, papel) if tema == "noite" else im, papel, mascara)
        if i == 0:
            im.save(SAIDA / f"cidade-{tema}-parada.webp", quality=92)
        ff.stdin.write(im.tobytes())
    print(tema, f"parte {parte + 1}/{partes}:", len(quadros), "quadros,", round((time.time() - t0) / len(quadros), 1), "s cada", flush=True)
    b.close()
ff.stdin.close()
assert ff.wait() == 0, "ffmpeg falhou"
