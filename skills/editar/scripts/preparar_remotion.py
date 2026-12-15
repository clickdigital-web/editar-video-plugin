"""Cria (uma vez) o projeto Remotion da pasta de trabalho e aplica o modelo do /editar-video.

Uso: python preparar_remotion.py [--forcar-modelo]
- <trabalho>/.editar-video/remotion: scaffold oficial em branco (create-video --blank) + pacotes
  @remotion/captions, @remotion/media, @remotion/google-fonts, @remotion/fonts, @remotion/sfx
- copia modelos/remotion/src por cima (Root, Edicao, Legendas, Elementos, pecas/ prontas, efeitos/) e render-blocos.mjs
- src/efeitos/ é reescrito pelo renderizar a cada render com os efeitos do cliente (<cliente>/marca/efeitos/)
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import achar, garantir_utf8, pasta_ambiente, sistema  # noqa: E402

MODELO = Path(__file__).parent.parent / "modelos" / "remotion"
PACOTES = ["@remotion/captions", "@remotion/media", "@remotion/google-fonts", "@remotion/fonts", "@remotion/sfx"]


def npx():
    return "npx.cmd" if sistema() == "windows" else "npx"


def run(args, cwd=None):
    print("   $", " ".join(args), flush=True)
    subprocess.run(args, cwd=cwd, check=True)


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("--forcar-modelo", action="store_true")
    a = ap.parse_args()
    if not achar("node"):
        sys.exit("Node ausente. Rode diagnostico.py e instale o Node 22+ primeiro.")
    amb = pasta_ambiente()
    proj = amb / "remotion"
    if not (proj / "package.json").exists():
        print("==> Criando projeto Remotion (scaffold oficial em branco)")
        run([npx(), "--yes", "create-video@latest", "--yes", "--blank", "remotion"], cwd=amb)
    if not (proj / "node_modules" / "remotion").exists():
        print("==> Instalando dependências")
        run(["npm.cmd" if sistema() == "windows" else "npm", "install", "--no-audit", "--no-fund"], cwd=proj)
    faltando = [p for p in PACOTES if not (proj / "node_modules" / Path(p)).exists()]
    if faltando:
        print("==> Adicionando pacotes do Remotion (mesma versão do projeto)")
        run([npx(), "remotion", "add", *faltando], cwd=proj)
    print("==> Aplicando modelo /editar-video")
    src = proj / "src"
    for f in (MODELO / "src").rglob("*"):
        if f.is_dir():
            continue
        destino = src / f.relative_to(MODELO / "src")
        if destino.exists() and "efeitos" in destino.parts and not a.forcar_modelo:
            continue
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, destino)
    for f in MODELO.glob("*.mjs"):  # render-blocos.mjs (render em blocos com cache)
        shutil.copy2(f, proj / f.name)
    for velho in ("Composition.tsx", "MyComposition.tsx"):
        (src / velho).unlink(missing_ok=True)
    (proj / "public").mkdir(exist_ok=True)
    print(f"OK: {proj}")


if __name__ == "__main__":
    main()
