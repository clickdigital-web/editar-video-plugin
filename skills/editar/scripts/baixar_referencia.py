"""Baixa vídeos de referência por link com yt-dlp, sem navegador e sem login (fase 3).

Uso: python rodar.py baixar_referencia <url|id> [<url|id>...] --destino vid-N/referencias
- Funciona sem login: TikTok, YouTube (inclusive Shorts) e anúncios da Biblioteca de Anúncios da Meta
  (link `facebook.com/ads/library/?id=...` ou só o número do anúncio).
- Instagram quase sempre pede login: o script avisa (PEDE_LOGIN) e o agente segue a fase 3
  (Biblioteca de Anúncios da Meta, outra plataforma ou arquivo enviado pelo usuário). Nunca abrir navegador para logar.
- Salva MP4 H.264 até 1080p e anota a origem em <destino>/fontes.md.
- Avançado (opcional): --cookies-do-navegador chrome|edge|firefox, se o usuário quiser usar a própria sessão.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import bin_venv, garantir_utf8  # noqa: E402

BIBLIOTECA_META = "https://www.facebook.com/ads/library/?id="


def normalizar(entrada: str) -> str:
    """Número sozinho = id de anúncio da Biblioteca de Anúncios da Meta."""
    e = entrada.strip()
    if re.fullmatch(r"\d{8,20}", e):
        return BIBLIOTECA_META + e
    return e


def classificar_falha(url: str, erro: str) -> tuple[str, str]:
    """Traduz o erro do yt-dlp num código e numa orientação para o agente."""
    e = erro.lower()
    if "instagram.com" in url and ("login" in e or "cookies" in e or "empty media" in e or "not granting access" in e
                                   or "unable to extract" in e):
        return ("PEDE_LOGIN", "Instagram pediu login. Não abra navegador: procure o mesmo criativo na Biblioteca de "
                "Anúncios da Meta, use TikTok/YouTube do mesmo perfil ou peça o arquivo ao usuário (fase 3.1).")
    if "facebook.com/ads/library" in url and "no video formats" in e:
        return ("SEM_VIDEO", "Esse anúncio é imagem/carrossel, não vídeo. Use outro anúncio da busca.")
    if "private" in e or "login" in e or "sign in" in e or "cookies" in e:
        return ("PEDE_LOGIN", "Conteúdo privado ou restrito. Use outra referência ou peça o arquivo ao usuário.")
    if "unsupported url" in e:
        return ("NAO_SUPORTADO", "Site não suportado. Peça o arquivo ao usuário ou procure o vídeo em outra plataforma.")
    return ("FALHOU", erro.strip()[-800:])


def ja_anotado(fontes: Path, url: str) -> bool:
    return fontes.exists() and f"← {url}\n" in fontes.read_text(encoding="utf-8")


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--destino", required=True)
    ap.add_argument("--cookies-do-navegador", help=argparse.SUPPRESS)
    a = ap.parse_args()
    destino = Path(a.destino)
    destino.mkdir(parents=True, exist_ok=True)
    fontes = destino / "fontes.md"
    ytdlp = bin_venv("yt-dlp")
    exe = [str(ytdlp)] if ytdlp.exists() else [sys.executable, "-m", "yt_dlp"]
    falhas = 0
    for bruto in a.urls:
        url = normalizar(bruto)
        args = exe + ["--encoding", "utf-8", "--no-playlist", "--merge-output-format", "mp4", "-S", "vcodec:h264,res:1080,acodec:m4a",
                      "-o", str(destino / "%(extractor_key)s_%(id)s.%(ext)s"), "--print", "after_move:filepath"]
        if a.cookies_do_navegador:
            args += ["--cookies-from-browser", a.cookies_do_navegador]
        r = subprocess.run(args + [url], capture_output=True, text=True, encoding="utf-8", errors="replace")
        linhas = r.stdout.strip().splitlines()
        if r.returncode != 0 or not linhas:
            codigo, orientacao = classificar_falha(url, r.stderr)
            print(f"{codigo} {url}\n  {orientacao}")
            falhas += 1
            continue
        arq = linhas[-1]
        if not ja_anotado(fontes, url):
            with fontes.open("a", encoding="utf-8") as f:
                f.write(f"- `{Path(arq).name}` ← {url}\n")
        print(f"OK: {arq}")
    if falhas == len(a.urls):
        sys.exit(1)


if __name__ == "__main__":
    main()
