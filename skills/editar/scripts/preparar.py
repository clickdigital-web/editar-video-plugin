"""Instala sozinho o que o /editar-video precisa na pasta de trabalho (idempotente).

Uso: python preparar.py [--modelo small] [--sem-modelo] [--hyperframes] [--atualizar]
- cria <trabalho>/.editar-video/venv e instala requirements.txt (faster-whisper, yt-dlp, numpy, Pillow, requests)
- baixa o modelo do Whisper para <trabalho>/.editar-video/modelos
- --hyperframes: instala a CLI do HyperFrames localmente em <trabalho>/.editar-video/node
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import venv
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import achar, garantir_utf8, pasta_ambiente, python_venv, sistema  # noqa: E402

REQ = Path(__file__).parent.parent / "requirements.txt"


def passo(msg):
    print(f"==> {msg}", flush=True)


def run(args, **kw):
    print("   $", " ".join(map(str, args)), flush=True)
    subprocess.run(args, check=True, **kw)


def preparar_python(atualizar=False):
    py = python_venv()
    if not py.exists():
        passo("Criando ambiente Python isolado")
        venv.EnvBuilder(with_pip=True).create(py.parent.parent)
    passo("Instalando pacotes Python")
    run([str(py), "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", str(REQ)])
    # yt-dlp muda o tempo todo para acompanhar os sites: sempre na última versão
    run([str(py), "-m", "pip", "install", "-q", "--disable-pip-version-check", "-U", "yt-dlp"])
    return py


def baixar_modelo(py: Path, modelo: str):
    destino = pasta_ambiente() / "modelos"
    passo(f"Baixando modelo Whisper '{modelo}' (só na primeira vez)")
    codigo = ("import sys; from faster_whisper import WhisperModel; "
              "WhisperModel(sys.argv[1], device='cpu', compute_type='int8', download_root=sys.argv[2]); print('modelo ok')")
    run([str(py), "-c", codigo, modelo, str(destino)])


def preparar_hyperframes():
    if not achar("npm"):
        print("!! npm ausente: instale o Node 22+ primeiro (veja diagnostico.py)")
        return
    pasta = pasta_ambiente() / "node"
    pasta.mkdir(exist_ok=True)
    if not (pasta / "package.json").exists():
        (pasta / "package.json").write_text('{"name":"editar-video-node","private":true}', encoding="utf-8")
    passo("Instalando CLI do HyperFrames localmente")
    npm = "npm.cmd" if sistema() == "windows" else "npm"
    run([npm, "install", "--no-audit", "--no-fund", "hyperframes@latest", "gsap"], cwd=pasta)


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", default="small", help="tiny, base, small, medium, large-v3 (padrão: small)")
    ap.add_argument("--sem-modelo", action="store_true")
    ap.add_argument("--hyperframes", action="store_true")
    ap.add_argument("--atualizar", action="store_true")
    a = ap.parse_args()
    py = preparar_python(a.atualizar)
    if not a.sem_modelo:
        baixar_modelo(py, a.modelo)
    if a.hyperframes:
        preparar_hyperframes()
    passo("Pronto. Rode diagnostico.py para conferir.")


if __name__ == "__main__":
    main()
