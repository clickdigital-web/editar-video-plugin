"""Procura referências sozinho, sem login e sem navegador (fase 3.2).

Uso:
  python rodar.py buscar_referencias --termo "harmonização facial antes e depois" --destino vid-N/referencias
  python rodar.py buscar_referencias --tiktok @perfil --youtube @canal --destino vid-N/referencias
  python rodar.py buscar_referencias --locais <cliente> --destino vid-N/referencias

Fontes:
  --termo     busca no YouTube (vídeos de até --max-duracao s, Shorts incluídos), ordenados por visualizações.
  --tiktok    vídeos recentes de perfis do TikTok (@perfil ou link do perfil).
  --youtube   Shorts recentes de canais do YouTube (@canal ou link).
  --locais    referências já baixadas em outros vídeos do cliente (<cliente>/vid-*/referencias/).
Anúncios da Meta (Instagram/Facebook) não passam por aqui: o agente busca no conector da Meta
(ads_library_search) e baixa com `baixar_referencia <id do anúncio>`.

Grava os candidatos em <destino>/candidatos.md. Para baixar os escolhidos: `baixar_referencia <url...>`.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import bin_venv, garantir_utf8  # noqa: E402

CAMPOS = "%(url)s\t%(title)s\t%(duration)s\t%(view_count)s\t%(uploader)s"


def _num(v: str) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def ler_saida(texto: str, fonte: str) -> list[dict]:
    """Converte a saída do yt-dlp (uma linha por vídeo, separada por tab) em candidatos."""
    itens = []
    for linha in texto.splitlines():
        partes = linha.split("\t")
        if len(partes) < 5 or not partes[0].startswith("http"):
            continue
        url, titulo, dur, views, autor = partes[:5]
        itens.append({"fonte": fonte, "url": url, "titulo": titulo.strip() if titulo != "NA" else "",
                      "duracao": _num(dur), "views": _num(views), "autor": "" if autor == "NA" else autor})
    return itens


def filtrar(itens: list[dict], max_duracao: float, n: int) -> list[dict]:
    """Tira vídeos longos (sem duração conhecida passa), tira repetidos e ordena por visualizações."""
    vistos, saida = set(), []
    for i in itens:
        if i["url"] in vistos or (i["duracao"] is not None and i["duracao"] > max_duracao):
            continue
        vistos.add(i["url"])
        saida.append(i)
    saida.sort(key=lambda i: -(i["views"] or 0))
    return saida[:n]


def alvo_tiktok(p: str) -> str:
    return p if p.startswith("http") else f"https://www.tiktok.com/@{p.lstrip('@')}"


def alvo_youtube(p: str) -> str:
    if p.startswith("http"):
        return p.rstrip("/") + ("" if p.rstrip("/").endswith("/shorts") else "/shorts")
    return f"https://www.youtube.com/@{p.lstrip('@')}/shorts"


def listar(exe: list[str], alvo: str, quantos: int) -> tuple[str, str]:
    r = subprocess.run(exe + ["--encoding", "utf-8", "--flat-playlist", "--playlist-end", str(quantos),
                              "--print", CAMPOS, alvo],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout, r.stderr


def locais(cliente: Path, destino: Path) -> list[dict]:
    itens = []
    for ref in sorted(cliente.glob("vid-*/referencias")):
        if ref.resolve() == destino.resolve():
            continue
        origem = {}
        f = ref / "fontes.md"
        if f.exists():
            for m in re.finditer(r"- `([^`]+)` ← (\S+)", f.read_text(encoding="utf-8")):
                origem[m.group(1)] = m.group(2)
        for v in sorted(ref.glob("*.mp4")):
            itens.append({"fonte": f"local ({ref.parent.name})", "url": str(v), "titulo": v.name,
                          "duracao": None, "views": None, "autor": origem.get(v.name, "")})
    return itens


def _cel(t: str) -> str:
    return " ".join(t.replace("|", "/").split())


def alvo_busca(termo: str) -> str:
    """Busca do YouTube com o filtro "menos de 4 minutos"; o corte fino (--max-duracao) é feito depois."""
    from urllib.parse import quote_plus
    return f"https://www.youtube.com/results?search_query={quote_plus(termo)}&sp=EgIYAQ%3D%3D"


def tabela(itens: list[dict]) -> str:
    linhas = ["| # | fonte | título | dur. | views | autor/origem | link/arquivo |", "|---|---|---|---|---|---|---|"]
    for k, i in enumerate(itens, 1):
        dur = f"{i['duracao']:.0f}s" if i["duracao"] else ""
        views = f"{i['views']:,.0f}".replace(",", ".") if i["views"] else ""
        titulo, autor = (_cel(i["titulo"])[:70], _cel(i["autor"]))
        linhas.append(f"| {k} | {i['fonte']} | {titulo} | {dur} | {views} | {autor} | {i['url']} |")
    return "\n".join(linhas) + "\n"


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("--termo", action="append", default=[])
    ap.add_argument("--tiktok", action="append", default=[])
    ap.add_argument("--youtube", action="append", default=[])
    ap.add_argument("--locais", help="pasta do cliente")
    ap.add_argument("--destino", required=True)
    ap.add_argument("--n", type=int, default=8, help="candidatos por fonte")
    ap.add_argument("--max-duracao", type=float, default=90)
    a = ap.parse_args()
    if not (a.termo or a.tiktok or a.youtube or a.locais):
        ap.error("informe ao menos uma fonte: --termo, --tiktok, --youtube ou --locais")
    destino = Path(a.destino)
    destino.mkdir(parents=True, exist_ok=True)
    ytdlp = bin_venv("yt-dlp")
    exe = [str(ytdlp)] if ytdlp.exists() else [sys.executable, "-m", "yt_dlp"]

    blocos = []
    buscas = ([(f"YouTube Shorts: {t}", alvo_busca(t), "youtube") for t in a.termo]
              + [(f"TikTok {p}", alvo_tiktok(p), "tiktok") for p in a.tiktok]
              + [(f"YouTube {p}", alvo_youtube(p), "youtube") for p in a.youtube])
    for titulo, alvo, fonte in buscas:
        out, err = listar(exe, alvo, a.n * 5 if "search_query" in alvo else a.n * 2)
        itens = filtrar(ler_saida(out, fonte), a.max_duracao, a.n)
        if not itens:
            erro = (err.strip().splitlines() or ["sem resultados"])[-1]
            print(f"SEM_RESULTADO {titulo}: {erro[:300]}")
            continue
        print(f"{titulo}: {len(itens)} candidatos")
        blocos.append(f"## {titulo}\n\n{tabela(itens)}")
    if a.locais:
        itens = locais(Path(a.locais), destino)
        print(f"Locais: {len(itens)} referências já baixadas")
        if itens:
            blocos.append(f"## Já baixadas para este cliente\n\n{tabela(itens)}")
    if not blocos:
        sys.exit("Nenhum candidato encontrado.")
    saida = destino / "candidatos.md"
    saida.write_text("# Candidatos a referência\n\n> Escolha 3–5, baixe com `baixar_referencia` e analise com "
                     "`ritmo` e `folha_quadros`.\n\n" + "\n".join(blocos), encoding="utf-8")
    print(f"Lista: {saida}")


if __name__ == "__main__":
    main()
