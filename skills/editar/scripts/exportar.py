"""Exportação final (fase 8): normaliza loudness (2 passadas) e grava H.264/AAC pronto para redes.

Uso: python rodar.py exportar <render.mp4> <vid-N/exportacao/final.mp4> [--lufs -14] [--pico -1.5]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import garantir_utf8, info_midia, rodar  # noqa: E402


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("saida")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--pico", type=float, default=-1.5)  # margem: o AAC sobe ~0,5 dB
    a = ap.parse_args()
    ent, sai = Path(a.entrada), Path(a.saida)
    sai.parent.mkdir(parents=True, exist_ok=True)
    info = info_midia(ent)
    base = ["ffmpeg", "-y", "-v", "info", "-i", str(ent)]
    video = ["-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart"]
    if info["tem_audio"]:
        alvo = f"I={a.lufs}:TP={a.pico}:LRA=11"
        r = rodar(base + ["-af", f"loudnorm={alvo}:print_format=json", "-f", "null", "-"], check=False, timeout=3600)
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr)
        med = json.loads(m.group(0)) if m else None
        af = (f"loudnorm={alvo}:measured_I={med['input_i']}:measured_TP={med['input_tp']}:measured_LRA={med['input_lra']}"
              f":measured_thresh={med['input_thresh']}:offset={med['target_offset']}:linear=true") if med else f"loudnorm={alvo}"
        rodar(["ffmpeg", "-y", "-v", "error", "-i", str(ent), "-af", af + ",aresample=48000", *video,
               "-c:a", "aac", "-b:a", "256k", "-ar", "48000", str(sai)], timeout=7200)
    else:
        rodar(["ffmpeg", "-y", "-v", "error", "-i", str(ent), *video, str(sai)], timeout=7200)
    print(f"OK: {sai}")


if __name__ == "__main__":
    main()
