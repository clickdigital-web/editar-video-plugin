"""Tratamento da voz (roda sempre depois do cortar, fase 4): redução de ruído, presença e volume constante.

Uso: python rodar.py tratar_voz <vid-N/trabalho/cortado.mp4> [--nivel auto|leve|forte|desligado]

- Mede o ruído de fundo nos intervalos entre palavras (cortado.palavras.json) e decide a intensidade:
  auto = "forte" se o ruído passar de LIMIAR_FORTE_DB, senão "leve" (áudio limpo não é castigado).
- Redução de ruído: DeepFilterNet3 (se instalado no ambiente) -> arnndn (modelo RNNoise embutido) -> afftdn.
- Depois: corte de graves (80 Hz), menos "embolado" (250 Hz), presença (4 kHz), de-esser, compressor leve e
  fala normalizada a -16 LUFS antes da mixagem. O loudness final (-14 LUFS) continua no exportar.
- O original fica em trabalho/cortado.sem-tratamento.mp4 (é sempre a fonte: rodar de novo não trata em dobro).
- Gera trabalho/audio/antes-depois.mp3 (5 s antes + 5 s depois) e trabalho/audio/tratamento.json.
O nível por cliente fica em <cliente>/marca/padrao.md › Áudio › "Tratamento da voz".
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import statistics
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import bin_venv, garantir_utf8, info_midia, rodar, salvar_json  # noqa: E402

NIVEIS = ("auto", "leve", "forte", "desligado")
LIMIAR_FORTE_DB = -55.0
MODELO_RNNOISE = Path(__file__).resolve().parent.parent / "modelos" / "rnnoise" / "voz.rnnn"
INTERVALO_MIN = 0.3
MARGEM = 0.05


def _rms_db(arquivo: Path, ini: float | None = None, dur: float | None = None) -> float:
    args = ["ffmpeg", "-v", "info", "-nostats"]
    if ini is not None:
        args += ["-ss", f"{ini:.3f}", "-t", f"{dur:.3f}"]
    args += ["-i", str(arquivo), "-vn", "-af", "astats=measure_perchannel=none", "-f", "null", "-"]
    r = rodar(args, check=False, timeout=600)
    m = re.findall(r"RMS level dB:\s*(-?[\d.]+|-inf)", r.stderr)
    return -120.0 if not m or m[-1] == "-inf" else float(m[-1])


def _intervalos(palavras: list[dict], duracao: float) -> list[tuple[float, float]]:
    bordas, t = [], 0.0
    for w in sorted(palavras, key=lambda w: w["inicio"]):
        if w["inicio"] - t >= INTERVALO_MIN + 2 * MARGEM:
            bordas.append((t + MARGEM, w["inicio"] - MARGEM))
        t = max(t, w["fim"])
    if duracao - t >= INTERVALO_MIN + 2 * MARGEM:
        bordas.append((t + MARGEM, duracao - MARGEM))
    return sorted(bordas, key=lambda b: b[1] - b[0], reverse=True)[:20]


def medir_ruido(audio: Path, palavras: list[dict] | None) -> float:
    """RMS (dBFS) do ruído de fundo: mediana dos intervalos sem fala; sem palavras, percentil 10 de janelas de 0,5 s."""
    audio = Path(audio)
    if palavras:
        gaps = _intervalos(palavras, info_midia(audio)["duracao"])
        if gaps:
            return round(statistics.median(_rms_db(audio, a, b - a) for a, b in gaps), 1)
    r = rodar(["ffmpeg", "-v", "info", "-nostats", "-i", str(audio), "-vn", "-af",
               "aresample=48000,asetnsamples=n=24000:p=0,astats=metadata=1:reset=1:measure_perchannel=none,"
               "ametadata=mode=print:key=lavfi.astats.Overall.RMS_level", "-f", "null", "-"], check=False, timeout=1800)
    vals = sorted(-120.0 if v == "-inf" else float(v)
                  for v in re.findall(r"Overall\.RMS_level=(-?[\d.]+|-inf)", r.stderr))
    if not vals:
        return -120.0
    return round(vals[int(len(vals) * 0.1)], 1)


def escolher_nivel(ruido_db: float, pedido: str) -> str:
    if pedido not in NIVEIS:
        raise ValueError(f"Nível inválido: {pedido!r} (use {', '.join(NIVEIS)})")
    if pedido == "auto":
        return "forte" if ruido_db > LIMIAR_FORTE_DB else "leve"
    return pedido


def _tem_filtro(nome: str) -> bool:
    r = rodar(["ffmpeg", "-hide_banner", "-filters"], check=False)
    return re.search(rf"\s{nome}\s", r.stdout) is not None


def motor_disponivel() -> str:
    if bin_venv("deepFilter").exists():
        return "deepfilternet"
    if MODELO_RNNOISE.exists() and _tem_filtro("arnndn"):
        return "arnndn"
    return "afftdn"


def cadeia_pos(nivel: str) -> str:
    """Filtros depois da redução de ruído (valores calibrados ouvindo gravações reais)."""
    presenca, razao = (1.5, 2) if nivel == "leve" else (2.5, 3)
    return ("highpass=f=80,"
            "equalizer=f=250:t=q:w=1:g=-2,"
            f"equalizer=f=4000:t=q:w=1.2:g={presenca},"
            "deesser=i=0.4,"
            f"acompressor=threshold=-20dB:ratio={razao}:attack=10:release=120:makeup=2,"
            "loudnorm=I=-16:TP=-2:LRA=9")


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--nivel", default="auto", choices=NIVEIS)
    a = ap.parse_args()
    print(json.dumps(tratar(Path(a.video), a.nivel), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
