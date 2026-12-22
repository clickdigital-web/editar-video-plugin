"""Autoconferência do render (fase 7) — método video-use.

Uso: python rodar.py conferir <video> [--mapa trabalho/cortado.mapa.json] [--alvo-lufs -14]
Gera:
  - folha de quadros em ±1,5 s de cada corte (pulos de imagem, olhos fechados, cortes no meio de gesto)
  - folha geral do vídeo (legendas dentro da área segura? cores da marca?)
  - loudness integrado (LUFS), pico verdadeiro e faixa de loudness via ebur128
  - checagem de formato (resolução, fps, duração, codecs)
  - voz tratada (trabalho/audio/tratamento.json do tratar_voz)
Relatório: <video>.conferencia.json. Quem julga as imagens é o Claude (olhando as folhas).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import garantir_utf8, info_midia, ler_json, rodar, salvar_json  # noqa: E402
from narrar import narracao_atual  # noqa: E402


def aviso_tratamento(v: Path) -> str | None:
    """Vídeo com fala dentro de vid-N/trabalho/: a voz precisa ter passado pelo tratar_voz (fase 4)."""
    trab = next((p for p in (Path(v).parent, *Path(v).parents) if p.name == "trabalho"), None)
    if trab is None or (trab / "audio" / "tratamento.json").exists():
        return None
    if narracao_atual(trab):
        return None  # narração por IA (narrar): não há gravação para tratar
    pal = trab / "cortado.palavras.json"
    if not pal.exists() or not json.loads(pal.read_text(encoding="utf-8-sig") or "[]"):
        return None  # montagem sem fala: não há voz para tratar
    return "Voz sem tratamento — rode tratar_voz em trabalho/cortado.mp4 e renderize de novo"


def loudness(v: Path) -> dict:
    r = rodar(["ffmpeg", "-v", "info", "-nostats", "-i", str(v), "-af", "ebur128=peak=true", "-f", "null", "-"],
              check=False, timeout=1800)
    resumo = r.stderr[r.stderr.rfind("Summary:"):]

    def pega(rotulo):
        m = re.search(rotulo + r":\s+(-?[\d.]+|-inf)", resumo)
        return float(m.group(1)) if m and m.group(1) != "-inf" else None
    return {"lufs_integrado": pega(r"I"), "lra": pega(r"LRA"), "pico_verdadeiro_dbtp": pega(r"Peak")}


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--mapa")
    ap.add_argument("--alvo-lufs", type=float, default=-14.0)
    a = ap.parse_args()
    v = Path(a.video).resolve()
    info = info_midia(v)
    scripts = Path(__file__).parent
    pasta = v.parent / "conferencia"
    pasta.mkdir(exist_ok=True)
    rel = {"video": str(v), "formato": info, "problemas": []}

    mapa = Path(a.mapa) if a.mapa else None
    if mapa is None:
        for cand in (v.parent / "cortado.mapa.json", v.parent.parent / "trabalho" / "cortado.mapa.json"):
            if cand.exists():
                mapa = cand
                break
    cortes = ler_json(mapa)["cortes"] if mapa and mapa.exists() else []
    if cortes:
        tempos = []
        for c in cortes:
            tempos += [max(c - 1.5, 0), max(c - 0.1, 0), min(c + 0.1, info["duracao"] - 0.05), min(c + 1.5, info["duracao"] - 0.05)]
        subprocess.run([sys.executable, str(scripts / "folha_quadros.py"), str(v), "--tempos", ",".join(f"{t:.2f}" for t in tempos),
                        "--colunas", "4", "--largura", "240", "--saida", str(pasta / "cortes.jpg")], check=True)
        rel["folha_cortes"] = str(pasta / "cortes.jpg")
        rel["nota_cortes"] = "Cada linha = 1 corte: -1.5s, -0.1s, +0.1s, +1.5s"
    subprocess.run([sys.executable, str(scripts / "folha_quadros.py"), str(v), "--n", "16", "--colunas", "4",
                    "--largura", "270", "--saida", str(pasta / "geral.jpg")], check=True)
    rel["folha_geral"] = str(pasta / "geral.jpg")

    if info["tem_audio"]:
        if aviso := aviso_tratamento(v):
            rel["problemas"].append(aviso)
        lu = loudness(v)
        rel["loudness"] = lu
        if lu["lufs_integrado"] is not None and abs(lu["lufs_integrado"] - a.alvo_lufs) > 1.0:
            rel["problemas"].append(f"Loudness {lu['lufs_integrado']} LUFS (alvo {a.alvo_lufs}) — exportar.py normaliza")
        if lu["pico_verdadeiro_dbtp"] is not None and lu["pico_verdadeiro_dbtp"] > -1.0:
            rel["problemas"].append(f"Pico verdadeiro {lu['pico_verdadeiro_dbtp']} dBTP (> -1) — risco de distorção")
    else:
        rel["problemas"].append("Vídeo sem áudio")
    if info.get("orientacao") == "vertical" and (info["largura"], info["altura"]) != (1080, 1920):
        rel["problemas"].append(f"Resolução {info['largura']}x{info['altura']} (esperado 1080x1920 para Reels)")
    salvar_json(v.with_suffix(".conferencia.json"), rel)
    print(f"Formato: {info['largura']}x{info['altura']} {info['fps']}fps {info['duracao']}s")
    if "loudness" in rel:
        print(f"Loudness: {rel['loudness']}")
    print("Problemas: " + ("; ".join(rel["problemas"]) or "nenhum automático"))
    print(f"Olhe as folhas: {pasta}")


if __name__ == "__main__":
    main()
