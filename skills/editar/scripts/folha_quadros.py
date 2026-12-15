"""Folha de quadros (contact sheet) com tempos — o jeito do Claude "ver" um vídeo sem assistir inteiro.

Uso: python rodar.py folha_quadros <video> [--inicio S] [--fim S] [--n 12] [--colunas 4]
                                    [--tempos 1.2,3.4,...] [--palavras arq.palavras.json] [--onda] [--saida png]
- Sem --tempos: n quadros espaçados entre início e fim.
- --palavras: escreve sob cada quadro as palavras ditas perto daquele instante.
- --onda: adiciona a forma de onda do trecho embaixo (estilo timeline do video-use).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import garantir_utf8, info_midia, rodar  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402


def fonte(tam=18):
    for nome in ("arial.ttf", "DejaVuSans.ttf", "Helvetica.ttc", "/System/Library/Fonts/Helvetica.ttc",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf"):
        try:
            return ImageFont.truetype(nome, tam)
        except Exception:
            continue
    return ImageFont.load_default()


def quadro(video: Path, t: float, largura: int, destino: Path) -> Image.Image:
    rodar(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1",
           "-vf", f"scale={largura}:-2", str(destino)])
    return Image.open(destino).convert("RGB")


def onda(video: Path, ini: float, fim: float, w: int, h: int) -> Image.Image:
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini), "-to", str(fim), "-i", str(video), "-vn", "-ac", "1",
                        "-ar", "8000", "-f", "s16le", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768
    img = Image.new("RGB", (w, h), (20, 20, 20))
    d = ImageDraw.Draw(img)
    if len(a):
        blocos = np.array_split(np.abs(a), w)
        for x, b in enumerate(blocos):
            v = float(b.max()) if len(b) else 0
            d.line([(x, h / 2 - v * h / 2), (x, h / 2 + v * h / 2)], fill=(90, 200, 120))
    return img


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--inicio", type=float, default=0)
    ap.add_argument("--fim", type=float)
    ap.add_argument("--n", type=int, default=12)
    ap.add_argument("--colunas", type=int, default=4)
    ap.add_argument("--largura", type=int, default=320)
    ap.add_argument("--tempos")
    ap.add_argument("--palavras")
    ap.add_argument("--onda", action="store_true")
    ap.add_argument("--saida")
    a = ap.parse_args()
    v = Path(a.video)
    info = info_midia(v)
    fim = a.fim or info["duracao"]
    if a.tempos:
        tempos = [float(x) for x in a.tempos.split(",") if x.strip()]
    else:
        passo = (fim - a.inicio) / a.n
        tempos = [a.inicio + passo * (i + 0.5) for i in range(a.n)]
    palavras = json.loads(Path(a.palavras).read_text(encoding="utf-8-sig")) if a.palavras else []
    f, fp = fonte(18), fonte(15)
    with tempfile.TemporaryDirectory() as tmp:
        imgs = [quadro(v, t, a.largura, Path(tmp) / f"q{i}.jpg") for i, t in enumerate(tempos)]
    qw, qh = imgs[0].size
    rot = 26 + (40 if palavras else 0)
    cols = min(a.colunas, len(imgs))
    linhas = -(-len(imgs) // cols)
    W, H = cols * qw, linhas * (qh + rot)
    altura_onda = 90 if a.onda else 0
    folha = Image.new("RGB", (W, H + altura_onda), (12, 12, 12))
    d = ImageDraw.Draw(folha)
    for i, (img, t) in enumerate(zip(imgs, tempos)):
        x, y = (i % cols) * qw, (i // cols) * (qh + rot)
        folha.paste(img, (x, y))
        d.text((x + 6, y + qh + 3), f"#{i + 1}  {t:.2f}s", font=f, fill=(255, 220, 0))
        if palavras:
            perto = [w["palavra"] for w in palavras if t - 0.8 <= w["inicio"] <= t + 0.8][:7]
            d.text((x + 6, y + qh + 26), " ".join(perto)[:48], font=fp, fill=(220, 220, 220))
    if a.onda:
        folha.paste(onda(v, a.inicio, fim, W, altura_onda), (0, H))
    saida = Path(a.saida) if a.saida else v.parent.parent / "trabalho" / "quadros" / f"{v.stem}_{a.inicio:.0f}-{fim:.0f}.jpg"
    saida.parent.mkdir(parents=True, exist_ok=True)
    folha.save(saida, quality=85)
    print(f"OK: {saida}")


if __name__ == "__main__":
    main()
