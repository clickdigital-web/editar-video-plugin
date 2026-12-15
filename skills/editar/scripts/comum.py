"""Funções compartilhadas pelos scripts do /editar-video (somente biblioteca padrão)."""
from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

PASTA_AMBIENTE = ".editar-video"
EXT_VIDEO = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi", ".mts"}
EXT_AUDIO = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus"}
EXT_IMAGEM = {".jpg", ".jpeg", ".png", ".webp", ".heic"}


def sistema() -> str:
    s = platform.system().lower()
    return {"windows": "windows", "darwin": "macos"}.get(s, "linux")


def pasta_trabalho() -> Path:
    """Pasta de trabalho do usuário: a variável EDITAR_VIDEO_TRABALHO; senão a primeira pasta, subindo a partir
    do diretório atual, que já tem o ambiente (.editar-video/) — assim a sessão pode estar aberta na pasta do
    cliente ou do vídeo —; senão o diretório atual."""
    if os.environ.get("EDITAR_VIDEO_TRABALHO"):
        return Path(os.environ["EDITAR_VIDEO_TRABALHO"]).resolve()
    atual = Path(os.getcwd()).resolve()
    for p in (atual, *atual.parents):
        if (p / PASTA_AMBIENTE).is_dir():
            return p
    return atual


def pasta_ambiente() -> Path:
    p = pasta_trabalho() / PASTA_AMBIENTE
    p.mkdir(parents=True, exist_ok=True)
    return p


def python_venv() -> Path:
    v = pasta_ambiente() / "venv"
    return v / ("Scripts/python.exe" if sistema() == "windows" else "bin/python")


def bin_venv(nome: str) -> Path:
    v = pasta_ambiente() / "venv"
    if sistema() == "windows":
        return v / "Scripts" / f"{nome}.exe"
    return v / "bin" / nome


def achar(cmd: str) -> str | None:
    return shutil.which(cmd)


def rodar(args: list[str], timeout: int = 600, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if check and r.returncode != 0:
        raise RuntimeError(f"Falhou ({r.returncode}): {' '.join(map(str, args))}\n{r.stderr[-2000:]}")
    return r


def ffprobe(arquivo: str | Path) -> dict:
    r = rodar(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(arquivo)])
    return json.loads(r.stdout)


def info_midia(arquivo: str | Path) -> dict:
    """Resumo útil: duração, resolução (já corrigida pela rotação), fps, áudio."""
    d = ffprobe(arquivo)
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    a = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), None)
    dur = float(d.get("format", {}).get("duration") or 0)
    out = {"arquivo": str(arquivo), "duracao": round(dur, 3), "tem_video": v is not None, "tem_audio": a is not None}
    if v:
        w, h = int(v.get("width", 0)), int(v.get("height", 0))
        rot = 0
        for sd in v.get("side_data_list", []) or []:
            if "rotation" in sd:
                rot = int(float(sd["rotation"]))
        rot = int(v.get("tags", {}).get("rotate", rot) or 0)
        if abs(rot) % 180 == 90:
            w, h = h, w
        num, _, den = (v.get("avg_frame_rate") or v.get("r_frame_rate") or "30/1").partition("/")
        fps = float(num) / float(den or 1) if float(den or 1) else 30.0
        out.update({"largura": w, "altura": h, "fps": round(fps, 3), "codec_video": v.get("codec_name"),
                    "orientacao": "vertical" if h > w else ("horizontal" if w > h else "quadrado")})
    if a:
        out.update({"codec_audio": a.get("codec_name"), "taxa_audio": int(a.get("sample_rate", 0) or 0),
                    "canais": a.get("channels")})
    return out


def listar_midias(pasta: str | Path, tipos=("video", "audio")) -> list[Path]:
    exts = set()
    if "video" in tipos:
        exts |= EXT_VIDEO
    if "audio" in tipos:
        exts |= EXT_AUDIO
    if "imagem" in tipos:
        exts |= EXT_IMAGEM
    p = Path(pasta)
    if p.is_file():
        return [p]
    return sorted(f for f in p.rglob("*") if f.suffix.lower() in exts and f.is_file())


def salvar_json(caminho: str | Path, dados) -> Path:
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    return caminho


def ler_json(caminho: str | Path):
    return json.loads(Path(caminho).read_text(encoding="utf-8-sig"))


def carregar_env() -> dict:
    """Lê o .env da pasta de trabalho (sem dependências) e devolve as chaves; também põe em os.environ."""
    env = {}
    f = pasta_trabalho() / ".env"
    if f.exists():
        for linha in f.read_text(encoding="utf-8-sig").splitlines():
            linha = linha.strip()
            if not linha or linha.startswith("#") or "=" not in linha:
                continue
            k, _, v = linha.partition("=")
            env[k.strip()] = v.strip().strip('"').strip("'")
    for k, v in env.items():
        os.environ.setdefault(k, v)
    return env


def tc(seg: float) -> str:
    """Segundos -> 00:00:00.000"""
    h, r = divmod(max(seg, 0), 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02}:{int(m):02}:{s:06.3f}"


def garantir_utf8():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
