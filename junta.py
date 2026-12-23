"""Cola as partes de saida/ e deixa em pronto/ as quatro imagens que o README usa."""
import shutil
import subprocess
from pathlib import Path

R = Path(__file__).parent
SAIDA, PRONTO = R / "saida", R / "pronto"
LIMITE = 9_500_000  # acima de 10 MB o GitHub serve o arquivo como genérico, e não como imagem
PRONTO.mkdir(exist_ok=True)
for tema in ("noite", "dia"):
    partes = sorted(SAIDA.glob(f"{tema}-*.mkv"), key=lambda f: int(f.stem.split("-")[1]))
    assert partes, f"nenhuma parte de {tema}"
    lista = SAIDA / f"{tema}.txt"
    lista.write_text("".join(f"file '{f.name}'\n" for f in partes), encoding="utf-8")
    avif = PRONTO / f"cidade-{tema}.avif"
    # primeiro só cola; se passar do limite, comprime cada vez mais
    for crf in (None, 40, 46, 52):
        codec = ["-c", "copy"] if crf is None else ["-c:v", "libsvtav1", "-preset", "6", "-crf", str(crf), "-g", "999"]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", str(lista), *codec, "-loop", "0", str(avif)], check=True)
        tam = avif.stat().st_size
        print(avif.name, len(partes), "partes,", round(tam / 1e6, 1), "MB", f"(crf {crf})" if crf else "", flush=True)
        if tam < LIMITE:
            break
    assert 50_000 < tam < LIMITE, f"{avif.name} saiu com {tam} bytes"
    shutil.copy(SAIDA / f"cidade-{tema}-parada.webp", PRONTO)
