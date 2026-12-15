"""Inventário do material (fases 1 e 4): metadados de cada arquivo + proporção de silêncio.

Uso: python rodar.py inventario <pasta|arquivo> [--saida arquivo.json]
A classificação final fala/apoio/misto é feita pelo Claude depois da transcrição
(arquivo com muitas palavras de boa confiança = fala). Aqui vai só a pista "silencio_pct".
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import garantir_utf8, info_midia, listar_midias, rodar, salvar_json  # noqa: E402


def silencio(arquivo: Path, duracao: float, limiar="-35dB", minimo=0.4) -> float:
    r = rodar(["ffmpeg", "-v", "info", "-i", str(arquivo), "-vn", "-af", f"silencedetect=n={limiar}:d={minimo}",
               "-f", "null", "-"], check=False, timeout=900)
    total = sum(float(x) for x in re.findall(r"silence_duration: ([\d.]+)", r.stderr))
    return round(100 * total / duracao, 1) if duracao else 0.0


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("--saida")
    a = ap.parse_args()
    itens = []
    for arq in listar_midias(a.entrada, ("video", "audio", "imagem")):
        try:
            i = info_midia(arq)
        except Exception as e:  # imagem ou arquivo estranho
            i = {"arquivo": str(arq), "erro": str(e)[:200]}
        if i.get("tem_audio"):
            i["silencio_pct"] = silencio(arq, i["duracao"])
        itens.append(i)
        print(f"{Path(i['arquivo']).name:<45} {i.get('duracao', 0):>7.2f}s  {i.get('largura', '-')}x{i.get('altura', '-')}"
              f"  {i.get('fps', '-')}fps  audio={'sim' if i.get('tem_audio') else 'não'}  silêncio={i.get('silencio_pct', '-')}%")
    saida = Path(a.saida) if a.saida else (Path(a.entrada) if Path(a.entrada).is_dir() else Path(a.entrada).parent).parent / "trabalho" / "inventario.json"
    salvar_json(saida, itens)
    print(f"\nOK: {saida}")


if __name__ == "__main__":
    main()
