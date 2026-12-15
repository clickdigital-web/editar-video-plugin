"""Busca e baixa efeitos sonoros do Freesound, registrando a licença (fase 6).

Uso: python rodar.py buscar_sons "<busca>" --vid vid-N [--n 5] [--licenca cc0|by|todas] [--max-dur 4] [--baixar ID,ID]
- Sem --baixar: lista resultados (id, nome, duração, licença, autor) para o Claude escolher.
- Com --baixar: baixa a prévia em alta qualidade (MP3) para vid-N/trabalho/sons/ e anota em vid-N/creditos.md.
Precisa FREESOUND_API_KEY no .env (grátis: https://freesound.org/apiv2/apply). Prévias HQ não exigem OAuth.
Antes do Freesound, prefira @remotion/sfx (sem chave) e a skill media-use do HyperFrames (fontes grátis).
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent))
from comum import carregar_env, garantir_utf8  # noqa: E402

API = "https://freesound.org/apiv2"
LIC = {"cc0": 'license:"Creative Commons 0"', "by": '(license:"Creative Commons 0" OR license:"Attribution")'}


def main():
    garantir_utf8()
    carregar_env()
    ap = argparse.ArgumentParser()
    ap.add_argument("busca")
    ap.add_argument("--vid", required=True)
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--licenca", default="by", choices=["cc0", "by", "todas"])
    ap.add_argument("--max-dur", type=float, default=6)
    ap.add_argument("--baixar")
    a = ap.parse_args()
    chave = os.environ.get("FREESOUND_API_KEY")
    if not chave:
        sys.exit("FREESOUND_API_KEY ausente no .env. Opcional: use @remotion/sfx ou media-use do HyperFrames, "
                 "ou peça ao usuário para criar a chave grátis em https://freesound.org/apiv2/apply")
    filtro = f"duration:[0 TO {a.max_dur}]" + (f" {LIC[a.licenca]}" if a.licenca in LIC else "")
    campos = "id,name,duration,license,username,previews,url"
    if a.baixar:
        destino = Path(a.vid) / "trabalho" / "sons"
        destino.mkdir(parents=True, exist_ok=True)
        creditos = Path(a.vid) / "creditos.md"
        for sid in a.baixar.split(","):
            s = requests.get(f"{API}/sounds/{sid.strip()}/", params={"token": chave, "fields": campos}, timeout=30).json()
            url = s["previews"]["preview-hq-mp3"]
            nome = f"fs{s['id']}_{''.join(c if c.isalnum() else '_' for c in s['name'])[:40]}.mp3"
            (destino / nome).write_bytes(requests.get(url, timeout=60).content)
            linha = f"- Som `{nome}`: \"{s['name']}\" por {s['username']} — {s['license']} — {s['url']}\n"
            if not creditos.exists():
                creditos.write_text("# Créditos e licenças\n\n", encoding="utf-8")
            with creditos.open("a", encoding="utf-8") as f:
                f.write(linha)
            print(f"OK: {destino / nome}")
        return
    r = requests.get(f"{API}/search/text/", params={"query": a.busca, "filter": filtro, "fields": campos,
                                                    "page_size": a.n, "sort": "rating_desc", "token": chave}, timeout=30)
    r.raise_for_status()
    for s in r.json().get("results", []):
        lic = s["license"].rsplit("/", 3)[-3] if "/" in s["license"] else s["license"]
        print(f"{s['id']:>8}  {s['duration']:5.2f}s  {lic:<10} {s['username']:<18} {s['name'][:50]}")
        print(f"          prévia: {s['previews']['preview-hq-mp3']}")


if __name__ == "__main__":
    main()
