"""Kit da marca: empacota ou importa a pasta <cliente>/marca/ (identidade, padrão, assets, efeitos).

Uso:
  python rodar.py kit_marca exportar <cliente>/marca [--saida arquivo.zip]
      -> <cliente>-marca-AAAA-MM-DD.zip na pasta do cliente (autocontido: brand.json, marca.md, padrao.md,
         prancha.png, assets/ com logo, fontes e áudios, efeitos/)
  python rodar.py kit_marca importar <arquivo.zip | pasta | URL git> [--cliente nome] [--substituir]
      -> <pasta de trabalho>/<cliente>/marca/ pronto para o /editar
  python rodar.py kit_marca conferir <cliente>/marca
      -> lista o que falta no kit (regra 9) e arquivos citados no brand.json que não existem
"""
from __future__ import annotations

import argparse
import datetime as dt
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import garantir_utf8, ler_json, pasta_trabalho  # noqa: E402

OBRIGATORIOS = ["brand.json", "marca.md", "padrao.md", "prancha.png"]
IGNORAR = {"__pycache__", ".DS_Store", "Thumbs.db"}


def conferir(marca: Path) -> list[str]:
    faltas = [f"falta {n}" for n in OBRIGATORIOS if not (marca / n).exists()]
    if (marca / "brand.json").exists():
        b = ler_json(marca / "brand.json")
        citados = [b.get("logo")] + [f.get("arquivo") for f in (b.get("fontes") or {}).values() if isinstance(f, dict)]
        for c in filter(None, citados):
            if not (marca / c).exists():
                faltas.append(f"brand.json cita {c}, que não existe no kit")
        for papel, f in (b.get("fontes") or {}).items():
            if isinstance(f, dict) and f.get("arquivo") and f.get("origem") != "local":
                faltas.append(f"fonte '{papel}' tem arquivo mas origem != local (o render não copia)")
    if (marca / "efeitos").exists() and not (marca / "efeitos" / "index.ts").exists():
        faltas.append("efeitos/ sem index.ts (os efeitos não serão registrados)")
    return faltas


def exportar(marca: Path, saida: Path | None) -> Path:
    marca = marca.resolve()
    cliente = marca.parent.name
    saida = saida or marca.parent / f"{cliente}-marca-{dt.date.today():%Y-%m-%d}.zip"
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(marca.rglob("*")):
            if f.is_file() and not (IGNORAR & set(f.parts)):
                z.write(f, Path(cliente) / "marca" / f.relative_to(marca))
    return saida


def achar_marca(raiz: Path) -> Path:
    """Dentro do que foi importado, acha a pasta que tem brand.json (raiz, marca/, <cliente>/marca/ ou marcas/<x>/)."""
    candidatos = sorted(raiz.rglob("brand.json"), key=lambda p: len(p.parts))
    if not candidatos:
        sys.exit("ERRO: não há brand.json no kit.")
    return candidatos[0].parent


def importar(origem: str, cliente: str | None, substituir: bool) -> Path:
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        p = Path(origem)
        if p.is_file() and p.suffix.lower() == ".zip":
            with zipfile.ZipFile(p) as z:
                for nome in z.namelist():  # nada fora da pasta temporária
                    if Path(nome).is_absolute() or ".." in Path(nome).parts:
                        sys.exit(f"ERRO: caminho inválido no zip: {nome}")
                z.extractall(tmp)
            raiz = tmp
        elif p.is_dir():
            raiz = p
        elif origem.startswith(("http://", "https://", "git@")):
            subprocess.run(["git", "clone", "--depth", "1", origem, str(tmp / "kit")], check=True)
            shutil.rmtree(tmp / "kit" / ".git", ignore_errors=True)
            raiz = tmp / "kit"
        else:
            sys.exit(f"ERRO: origem não encontrada: {origem}")
        marca = achar_marca(raiz)
        if not cliente:
            cliente = marca.parent.name if marca.name == "marca" else marca.name
            if cliente in ("", "kit", "marcas") or cliente.startswith("tmp"):
                cliente = ler_json(marca / "brand.json").get("nome", "cliente").lower().replace(" ", "-")
        destino = pasta_trabalho() / cliente / "marca"
        if destino.exists():
            if not substituir:
                sys.exit(f"ERRO: {destino} já existe. Use --substituir (o kit atual vai para marca.bak-<data>).")
            destino.rename(destino.with_name(f"marca.bak-{dt.datetime.now():%Y%m%d-%H%M%S}"))
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(marca, destino, ignore=shutil.ignore_patterns(*IGNORAR))
    return destino


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("exportar")
    e.add_argument("marca")
    e.add_argument("--saida")
    i = sub.add_parser("importar")
    i.add_argument("origem")
    i.add_argument("--cliente")
    i.add_argument("--substituir", action="store_true")
    c = sub.add_parser("conferir")
    c.add_argument("marca")
    a = ap.parse_args()
    if a.cmd == "exportar":
        marca = Path(a.marca)
        faltas = conferir(marca)
        for f in faltas:
            print(f"AVISO: {f}")
        print(f"OK: {exportar(marca, Path(a.saida) if a.saida else None)}")
    elif a.cmd == "importar":
        destino = importar(a.origem, a.cliente, a.substituir)
        for f in conferir(destino):
            print(f"AVISO: {f}")
        print(f"OK: {destino}")
    else:
        faltas = conferir(Path(a.marca))
        print("\n".join(f"FALTA: {f}" for f in faltas) or "OK: kit completo")


if __name__ == "__main__":
    main()
