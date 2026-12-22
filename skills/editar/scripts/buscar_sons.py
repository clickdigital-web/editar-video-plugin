"""Busca e baixa trilhas e efeitos da Mixkit (padrão, sem chave) ou efeitos do Freesound, registrando a licença (fase 6).

Uso: python rodar.py buscar_sons "<busca>" --vid vid-N [--fonte mixkit|freesound] [--tipo efeito|musica] [--n 6] [--baixar ID,ID]
     (só Freesound: [--licenca cc0|by|todas] [--max-dur 6])
- Sem --baixar: lista resultados (id, nome, duração, licença, autor) para o Claude escolher.
- Com --baixar: baixa para vid-N/trabalho/sons/ (ou musica/) e anota em vid-N/creditos.md. Repita a mesma busca.
Mixkit: busque em inglês, uma ou duas palavras (efeito: whoosh, click, impact, cash; música: happy, chill, corporate, pop).
Freesound: precisa FREESOUND_API_KEY no .env (grátis: https://freesound.org/apiv2/apply). Prévias HQ não exigem OAuth.
"""
from __future__ import annotations

import argparse
import html
import os
import re
import sys
import unicodedata
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent))
from comum import carregar_env, garantir_utf8  # noqa: E402

API = "https://freesound.org/apiv2"
LIC = {"cc0": 'license:"Creative Commons 0"', "by": '(license:"Creative Commons 0" OR license:"Attribution")'}
MIXKIT = "https://mixkit.co"
CAMINHOS = {"efeito": ["free-sound-effects/{}/"],
            "musica": ["free-stock-music/mood/{}/", "free-stock-music/{}/", "free-stock-music/tag/{}/"]}
LIC_MIXKIT = {"efeito": "Mixkit Sound Effects Free License", "musica": "Mixkit Stock Music Free License (online; não vale para TV e rádio)"}


def _slug(texto: str) -> str:
    s = "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def ler_mixkit(pagina: str, url: str, tipo: str) -> list[dict]:
    """Itens da página de resultados da Mixkit (cada cartão tem o player com o link do áudio e o título)."""
    itens = []
    for bloco in pagina.split('data-test-id="audio-player"')[1:]:
        audio = re.search(r'preview-url-value="(https://assets\.mixkit\.co/[^"]+\.(?:mp3|wav))"', bloco)
        ident = re.search(r'item-id-value="(\d+)"', bloco)
        titulo = re.search(r'item-grid-card__title">\s*(.*?)\s*</h2>', bloco, re.S)
        if not (audio and ident and titulo):
            continue
        autor = re.search(r'music-preview__author">\s*by\s+(.*?)\s*</p>', bloco, re.S)
        dur = re.search(r'data-test-id="duration">\s*([\d:]+)', bloco)
        limpo = lambda m: html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()  # noqa: E731
        itens.append({"id": ident.group(1), "nome": limpo(titulo), "autor": limpo(autor) if autor else "Mixkit",
                      "duracao": dur.group(1) if dur else "?", "audio": audio.group(1), "origem": url,
                      "licenca": LIC_MIXKIT[tipo]})
    return itens


def buscar_mixkit(busca: str, tipo: str) -> list[dict]:
    achados: dict[str, dict] = {}
    for caminho in CAMINHOS[tipo]:
        r = requests.get(f"{MIXKIT}/{caminho.format(_slug(busca))}", headers={"User-Agent": "Mozilla/5.0"}, timeout=40)
        if r.status_code == 404:
            continue
        r.raise_for_status()
        for i in ler_mixkit(r.text, r.url, tipo):
            achados.setdefault(i["id"], i)
        if len(achados) >= 6:
            break
    return list(achados.values())


def guardar(vid: Path, tipo: str, prefixo: str, s: dict) -> Path:
    destino = Path(vid) / "trabalho" / ("musica" if tipo == "musica" else "sons")
    destino.mkdir(parents=True, exist_ok=True)
    arq = destino / f"{prefixo}{s['id']}_{_slug(s['nome'])[:40]}{Path(s['audio']).suffix or '.mp3'}"
    r = requests.get(s["audio"], headers={"User-Agent": "Mozilla/5.0"}, timeout=120)
    r.raise_for_status()
    arq.write_bytes(r.content)
    creditos = Path(vid) / "creditos.md"
    texto = creditos.read_text(encoding="utf-8-sig") if creditos.exists() else "# Créditos e licenças\n\n"
    if f"`{arq.name}`" not in texto:
        rotulo = "Trilha" if tipo == "musica" else "Som"
        texto = texto.rstrip("\n") + ("\n\n" if texto.count("\n") < 3 else "\n")
        texto += f"- {rotulo} `{arq.name}`: \"{s['nome']}\" por {s['autor']} — {s['licenca']} — {s['origem']}\n"
        creditos.write_text(texto, encoding="utf-8", newline="\n")
    return arq


def mixkit(a) -> None:
    itens = buscar_mixkit(a.busca, a.tipo)
    if not itens:
        sys.exit(f"Nada na Mixkit para {a.busca!r}. Tente outra palavra em inglês, mais simples.")
    if a.baixar:
        por_id = {i["id"]: i for i in itens}
        for sid in (x.strip() for x in a.baixar.split(",")):
            if sid not in por_id:
                sys.exit(f"ID {sid} não está nos resultados de {a.busca!r}: use a mesma busca e o mesmo --tipo da lista.")
            print(f"OK: {guardar(a.vid, a.tipo, 'mk', por_id[sid])}")
        return
    for i in itens[:a.n]:
        print(f"{i['id']:>8}  {i['duracao']:>5}  {i['autor']:<20} {i['nome'][:50]}")
        print(f"          prévia: {i['audio']}")
    print(f"Licença: {LIC_MIXKIT[a.tipo]}")


def freesound(a) -> None:
    chave = os.environ.get("FREESOUND_API_KEY")
    if not chave:
        sys.exit("FREESOUND_API_KEY ausente no .env. Opcional: use a Mixkit (--fonte mixkit, sem chave), "
                 "ou peça ao usuário para criar a chave grátis em https://freesound.org/apiv2/apply")
    filtro = f"duration:[0 TO {a.max_dur}]" + (f" {LIC[a.licenca]}" if a.licenca in LIC else "")
    campos = "id,name,duration,license,username,previews,url"
    if a.baixar:
        for sid in a.baixar.split(","):
            r = requests.get(f"{API}/sounds/{sid.strip()}/", params={"token": chave, "fields": campos}, timeout=30)
            r.raise_for_status()
            s = r.json()
            print("OK: " + str(guardar(a.vid, "efeito", "fs", {
                "id": s["id"], "nome": s["name"], "autor": s["username"], "licenca": s["license"], "origem": s["url"],
                "audio": s["previews"]["preview-hq-mp3"]})))
        return
    r = requests.get(f"{API}/search/text/", params={"query": a.busca, "filter": filtro, "fields": campos,
                                                    "page_size": a.n, "sort": "rating_desc", "token": chave}, timeout=30)
    r.raise_for_status()
    for s in r.json().get("results", []):
        lic = s["license"].rsplit("/", 3)[-3] if "/" in s["license"] else s["license"]
        print(f"{s['id']:>8}  {s['duration']:5.2f}s  {lic:<10} {s['username']:<18} {s['name'][:50]}")
        print(f"          prévia: {s['previews']['preview-hq-mp3']}")


def main():
    garantir_utf8()
    carregar_env()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("busca")
    ap.add_argument("--vid", required=True)
    ap.add_argument("--fonte", default="mixkit", choices=["mixkit", "freesound"])
    ap.add_argument("--tipo", default="efeito", choices=["efeito", "musica"])
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--licenca", default="by", choices=["cc0", "by", "todas"])
    ap.add_argument("--max-dur", type=float, default=6)
    ap.add_argument("--baixar")
    a = ap.parse_args()
    if a.fonte == "freesound" and a.tipo == "musica":
        ap.error("o Freesound aqui é só para efeitos; para música use --fonte mixkit")
    (mixkit if a.fonte == "mixkit" else freesound)(a)


if __name__ == "__main__":
    main()
