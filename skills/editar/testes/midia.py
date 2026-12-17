"""Mídia sintética para os testes (gerada com ffmpeg lavfi numa pasta temporária)."""
from __future__ import annotations

import subprocess
from pathlib import Path

FALAS = [(0.0, 2.0), (3.0, 5.0), (6.0, 8.0), (9.0, 11.0)]


def _ff(args: list[str]) -> None:
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args], check=True)


def fala_sintetica(destino: Path, dur: float = 12, ruido_amp: float = 0.003,
                   com_video: bool = True) -> tuple[Path, list[dict]]:
    """"Falas" (seno 220 Hz, amplitude 0.3) nos trechos de FALAS sobre ruído branco de amplitude ruido_amp."""
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    falas = [(i, f) for i, f in FALAS if f <= dur]
    cond = "+".join(f"between(t,{i},{f})" for i, f in falas) or "0"
    tom = f"aevalsrc='0.3*sin(2*PI*220*t)*gt({cond},0)':s=48000:d={dur}"
    entradas = ["-f", "lavfi", "-i", tom]
    if ruido_amp > 0:
        entradas += ["-f", "lavfi", "-i", f"anoisesrc=a={ruido_amp}:c=white:r=48000:d={dur}"]
        filtro = ["-filter_complex", "[0:a][1:a]amix=inputs=2:normalize=0:duration=first[a]", "-map", "[a]"]
    else:
        filtro = ["-map", "0:a"]
    if com_video:
        n = len(entradas) // 4
        entradas += ["-f", "lavfi", "-i", f"color=c=gray:s=320x240:r=30:d={dur}"]
        _ff([*entradas, *filtro, "-map", f"{n}:v", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-shortest", str(destino)])
    else:
        _ff([*entradas, *filtro, str(destino)])
    palavras = [{"palavra": f"fala{k}", "inicio": i, "fim": f} for k, (i, f) in enumerate(falas)]
    return destino, palavras


def video_sem_audio(destino: Path, dur: float = 5) -> Path:
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    _ff(["-f", "lavfi", "-i", f"color=c=gray:s=320x240:r=30:d={dur}", "-c:v", "libx264", "-preset", "ultrafast",
         "-pix_fmt", "yuv420p", str(destino)])
    return destino


def trilha_sintetica(destino: Path, dur: float = 30) -> Path:
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    _ff(["-f", "lavfi", "-i", f"sine=f=440:r=48000:d={dur}", "-c:a", "libmp3lame", "-b:a", "128k", str(destino)])
    return destino
