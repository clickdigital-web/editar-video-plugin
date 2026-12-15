"""Baixa vídeos de referência por link (Instagram, YouTube, TikTok...) com yt-dlp (fase 3).

Uso: python rodar.py baixar_referencia <url> [<url>...] --destino vid-N/referencias [--cookies-do-navegador chrome]
- Salva como MP4 H.264 até 1080p, com a URL de origem anotada em <destino>/fontes.md.
- Instagram/TikTok às vezes exigem login: use --cookies-do-navegador (chrome, edge, firefox) com o usuário logado.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import bin_venv, garantir_utf8  # noqa: E402


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--destino", required=True)
    ap.add_argument("--cookies-do-navegador")
    a = ap.parse_args()
    destino = Path(a.destino)
    destino.mkdir(parents=True, exist_ok=True)
    ytdlp = bin_venv("yt-dlp")
    exe = [str(ytdlp)] if ytdlp.exists() else [sys.executable, "-m", "yt_dlp"]
    for url in a.urls:
        args = exe + ["--no-playlist", "--merge-output-format", "mp4", "-S", "vcodec:h264,res:1080,acodec:m4a",
                      "-o", str(destino / "%(extractor)s_%(id)s.%(ext)s"), "--print", "after_move:filepath"]
        if a.cookies_do_navegador:
            args += ["--cookies-from-browser", a.cookies_do_navegador]
        r = subprocess.run(args + [url], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            print(f"FALHOU {url}\n{r.stderr[-1200:]}")
            continue
        arq = r.stdout.strip().splitlines()[-1]
        with (destino / "fontes.md").open("a", encoding="utf-8") as f:
            f.write(f"- `{Path(arq).name}` ← {url}\n")
        print(f"OK: {arq}")


if __name__ == "__main__":
    main()
