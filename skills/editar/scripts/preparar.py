"""Instala sozinho o que o /editar-video precisa na pasta de trabalho (idempotente).

Uso: python preparar.py [--modelo small] [--sem-modelo] [--hyperframes] [--atualizar]
- cria <trabalho>/.editar-video/venv e instala requirements.txt (faster-whisper, yt-dlp, numpy, Pillow, requests)
- baixa o modelo do Whisper para <trabalho>/.editar-video/modelos
- baixa o DeepFilterNet (binário avulso, sem Python/torch) para <trabalho>/.editar-video/bin — redução de ruído
  do tratar_voz; se falhar, o tratar_voz usa o filtro do ffmpeg
- --hyperframes: instala a CLI do HyperFrames localmente em <trabalho>/.editar-video/node
"""
from __future__ import annotations

import argparse
import hashlib
import platform
import stat
import subprocess
import urllib.request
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


DEEPFILTER_VERSAO = "0.5.6"
DEEPFILTER_ALVOS = {("windows", "x86_64"): "x86_64-pc-windows-msvc.exe",
                    ("macos", "arm64"): "aarch64-apple-darwin", ("macos", "x86_64"): "x86_64-apple-darwin",
                    ("linux", "x86_64"): "x86_64-unknown-linux-musl", ("linux", "arm64"): "aarch64-unknown-linux-gnu"}


# SHA-256 conferido do binário baixado (o GitHub não publica o hash desta versão). Sem hash conhecido, só avisa.
DEEPFILTER_SHA256 = {"x86_64-pc-windows-msvc.exe": "75e11fa16445f560cb6b021521ddb89e89270d13b83089705d98776f58fd7915"}


def url_deepfilter(so: str, maquina: str) -> str | None:
    arq = {"amd64": "x86_64", "x86_64": "x86_64", "arm64": "arm64", "aarch64": "arm64"}.get(maquina.lower())
    alvo = DEEPFILTER_ALVOS.get((so, arq))
    if not alvo:
        return None
    return (f"https://github.com/Rikorose/DeepFilterNet/releases/download/v{DEEPFILTER_VERSAO}/"
            f"deep-filter-{DEEPFILTER_VERSAO}-{alvo}")


def baixar_deepfilter():
    destino = pasta_ambiente() / "bin" / ("deep-filter.exe" if sistema() == "windows" else "deep-filter")
    if destino.exists():
        return
    url = url_deepfilter(sistema(), platform.machine())
    if not url:
        print(f"Aviso: DeepFilterNet sem binário para {sistema()}/{platform.machine()} (tratar_voz usa o ffmpeg).")
        return
    passo("Baixando DeepFilterNet (redução de ruído da voz, ~30 MB, só na primeira vez)")
    destino.parent.mkdir(parents=True, exist_ok=True)
    temp = destino.with_suffix(".baixando")
    try:
        urllib.request.urlretrieve(url, temp)
        esperado = DEEPFILTER_SHA256.get(url.rsplit(f"{DEEPFILTER_VERSAO}-", 1)[-1])
        if esperado and hashlib.sha256(temp.read_bytes()).hexdigest() != esperado:
            raise ValueError("arquivo baixado não confere com o SHA-256 esperado")
        if not esperado:
            print("Aviso: sem SHA-256 de referência para este sistema; binário usado como veio do GitHub.")
        temp.chmod(temp.stat().st_mode | stat.S_IEXEC)
        temp.replace(destino)
    except Exception as e:  # noqa: BLE001 — opcional: nunca trava o preparo
        print(f"Aviso: DeepFilterNet não baixado ({e}); tratar_voz usa o filtro do ffmpeg.")
    finally:
        temp.unlink(missing_ok=True)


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
    baixar_deepfilter()
    if a.hyperframes:
        preparar_hyperframes()
    passo("Pronto. Rode diagnostico.py para conferir.")


if __name__ == "__main__":
    main()
