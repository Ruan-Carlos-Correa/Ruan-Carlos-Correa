"""Cola as partes de saida/ e deixa em pronto/ as quatro imagens que o README usa."""
import shutil
import subprocess
from pathlib import Path

R = Path(__file__).parent
SAIDA, PRONTO = R / "saida", R / "pronto"
PRONTO.mkdir(exist_ok=True)
for tema in ("noite", "dia"):
    partes = sorted(SAIDA.glob(f"{tema}-*.mkv"), key=lambda f: int(f.stem.split("-")[1]))
    assert partes, f"nenhuma parte de {tema}"
    lista = SAIDA / f"{tema}.txt"
    lista.write_text("".join(f"file '{f.name}'\n" for f in partes), encoding="utf-8")
    avif = PRONTO / f"cidade-{tema}.avif"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", str(lista), "-c", "copy", "-loop", "0", str(avif)], check=True)
    shutil.copy(SAIDA / f"cidade-{tema}-parada.webp", PRONTO)
    tam = avif.stat().st_size
    assert tam > 50_000, f"{avif.name} saiu com {tam} bytes"
    print(avif.name, len(partes), "partes,", round(tam / 1e6, 1), "MB")
