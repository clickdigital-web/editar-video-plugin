"""Análise de ritmo de um vídeo ou música (fase 3 referências; fase 4 modo montagem).

Uso: python rodar.py ritmo <arquivo> [--limiar-cena 0.3] [--saida-dir pasta]
Mede:
  - cortes (detecção de cena): tempos, duração média/mediana dos planos, cortes por minuto
  - energia de áudio (RMS) e de movimento (diferença entre quadros) ao longo do tempo
    -> picos, trechos que "respiram" (método inspirado no onetake)
  - batida: BPM estimado e tempos das batidas (para alinhar cortes na montagem)
Saídas: <nome>.ritmo.json e <nome>.ritmo.png (gráfico com cortes, energia e batidas).
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from comum import garantir_utf8, info_midia, rodar, salvar_json  # noqa: E402

PASSO = 0.25  # resolução da curva de energia (s)


def cortes(arq: Path, limiar: float) -> list[float]:
    r = rodar(["ffmpeg", "-v", "info", "-i", str(arq), "-an", "-vf", f"select='gt(scene,{limiar})',showinfo",
               "-f", "null", "-"], check=False, timeout=1800)
    return [round(float(t), 3) for t in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def audio_mono(arq: Path, sr=11025) -> np.ndarray:
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                       capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768


def energia_audio(a: np.ndarray, sr=11025) -> np.ndarray:
    n = int(sr * PASSO)
    if len(a) < n:
        return np.zeros(0)
    q = len(a) // n
    return np.sqrt((a[: q * n].reshape(q, n) ** 2).mean(axis=1))


def energia_movimento(arq: Path) -> np.ndarray:
    fps = 1 / PASSO
    w, h = 64, 36
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-an", "-vf", f"fps={fps},scale={w}:{h},format=gray",
                        "-f", "rawvideo", "-"], capture_output=True)
    f = np.frombuffer(r.stdout, dtype=np.uint8)
    q = len(f) // (w * h)
    if q < 2:
        return np.zeros(0)
    f = f[: q * w * h].reshape(q, h, w).astype(np.float32)
    d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2)) / 255
    return np.concatenate([[0], d])


def batida(a: np.ndarray, sr=11025) -> dict:
    """BPM por autocorrelação do envelope de onsets (fluxo espectral simples)."""
    if len(a) < sr * 4:
        return {"bpm": None, "batidas": []}
    hop, nfft = 256, 1024
    q = (len(a) - nfft) // hop
    janela = np.hanning(nfft)
    frames = np.lib.stride_tricks.as_strided(a, shape=(q, nfft), strides=(a.strides[0] * hop, a.strides[0])) * janela
    esp = np.abs(np.fft.rfft(frames, axis=1))
    fluxo = np.maximum(np.diff(np.log1p(esp), axis=0), 0).sum(axis=1)
    fluxo = (fluxo - fluxo.mean()) / (fluxo.std() + 1e-9)
    fr = sr / hop
    ac = np.correlate(fluxo, fluxo, mode="full")[len(fluxo) - 1:]
    lag_min, lag_max = int(fr * 60 / 180), int(fr * 60 / 70)
    lag = lag_min + int(np.argmax(ac[lag_min:lag_max]))
    bpm = 60 * fr / lag
    # fase: melhor deslocamento dentro de um período
    fase = int(np.argmax([fluxo[o::lag].sum() for o in range(lag)]))
    bat = [round((fase + k * lag) / fr, 3) for k in range((len(fluxo) - fase) // lag + 1)]
    return {"bpm": round(bpm, 1), "batidas": bat}


def picos(curva: np.ndarray, k=6) -> list[float]:
    if not len(curva):
        return []
    idx = np.argsort(curva)[::-1]
    escolhidos = []
    for i in idx:
        if all(abs(i - j) * PASSO > 1.5 for j in escolhidos):
            escolhidos.append(int(i))
        if len(escolhidos) == k:
            break
    return sorted(round(i * PASSO, 2) for i in escolhidos)


def respiros(curva: np.ndarray, minimo=1.0) -> list[list[float]]:
    if not len(curva):
        return []
    baixo = curva < np.percentile(curva, 25)
    out, ini = [], None
    for i, b in enumerate(np.append(baixo, False)):
        if b and ini is None:
            ini = i
        elif not b and ini is not None:
            if (i - ini) * PASSO >= minimo:
                out.append([round(ini * PASSO, 2), round(i * PASSO, 2)])
            ini = None
    return out


def grafico(caminho: Path, dur, c, ea, em, bat):
    from PIL import Image, ImageDraw
    from folha_quadros import fonte
    f = fonte(15)
    W, H = 1400, 300
    img = Image.new("RGB", (W, H), (15, 15, 15))
    d = ImageDraw.Draw(img)

    def x(t):
        return int(t / max(dur, 0.01) * (W - 1))

    for t in bat:
        d.line([(x(t), 0), (x(t), 20)], fill=(80, 80, 200))
    for nome, curva, cor, base in (("áudio", ea, (90, 200, 120), 150), ("movimento", em, (230, 150, 60), 290)):
        if len(curva):
            m = curva.max() or 1
            pts = [(x(i * PASSO), base - int(v / m * 110)) for i, v in enumerate(curva)]
            d.line(pts, fill=cor, width=2)
            d.text((6, base - 125), nome, fill=cor, font=f)
    for t in c:
        d.line([(x(t), 20), (x(t), H)], fill=(220, 60, 60))
    d.text((W - 330, 4), "vermelho=cortes  azul=batidas (só valem p/ música)", fill=(200, 200, 200), font=f)
    img.save(caminho)


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivo")
    ap.add_argument("--limiar-cena", type=float, default=0.3)
    ap.add_argument("--saida-dir")
    a = ap.parse_args()
    arq = Path(a.arquivo)
    info = info_midia(arq)
    dur = info["duracao"]
    c = cortes(arq, a.limiar_cena) if info["tem_video"] else []
    bordas = [0.0, *c, dur]
    planos = np.diff(bordas) if len(bordas) > 1 else np.array([dur])
    aud = audio_mono(arq) if info["tem_audio"] else np.zeros(0)
    ea = energia_audio(aud)
    em = energia_movimento(arq) if info["tem_video"] else np.zeros(0)
    bt = batida(aud) if len(aud) else {"bpm": None, "batidas": []}
    comb = ea[: len(em)] / (ea.max() or 1) + em[: len(ea)] / (em.max() or 1) if len(ea) and len(em) else (ea if len(ea) else em)
    res = {
        "arquivo": str(arq), "duracao": dur, "orientacao": info.get("orientacao"),
        "cortes": c, "n_planos": len(planos),
        "plano_medio_s": round(float(planos.mean()), 2), "plano_mediano_s": round(float(np.median(planos)), 2),
        "cortes_por_minuto": round(len(c) / dur * 60, 1) if dur else 0,
        "bpm": bt["bpm"], "batidas": bt["batidas"],
        "picos_energia_s": picos(comb), "respiros_s": respiros(comb),
        "energia_passo_s": PASSO,
        "energia_audio": [round(float(v), 4) for v in ea], "energia_movimento": [round(float(v), 4) for v in em],
    }
    pasta = Path(a.saida_dir) if a.saida_dir else arq.parent.parent / "trabalho" / "ritmo"
    pasta.mkdir(parents=True, exist_ok=True)
    salvar_json(pasta / f"{arq.stem}.ritmo.json", res)
    grafico(pasta / f"{arq.stem}.ritmo.png", dur, c, ea, em, bt["batidas"])
    print(f"{arq.name}: {dur:.1f}s | {len(planos)} planos | plano médio {res['plano_medio_s']}s | "
          f"{res['cortes_por_minuto']} cortes/min | BPM {res['bpm']} | picos {res['picos_energia_s']}")
    print(f"OK: {pasta / (arq.stem + '.ritmo.json')}  e  .ritmo.png")


if __name__ == "__main__":
    main()
