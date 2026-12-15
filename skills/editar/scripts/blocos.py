"""Render em blocos com cache (usado pelo renderizar.py).

A linha do tempo é dividida em blocos (padrão 2 s). Cada bloco ganha uma impressão digital com tudo o que pode
aparecer nele: quadros do cortado.mp4 naquele intervalo, elementos que o tocam, palavras da legenda do grupo em
que ele cai (a legenda agrupa por tempo e recomeça a cada pausa), e o que vale para o vídeo todo (código das
peças e efeitos, marca, formato, qualidade). Só os blocos cuja impressão mudou são renderizados de novo; o áudio
é renderizado inteiro e à parte, só quando muda. No fim, ffmpeg junta os blocos sem recodificar e põe o áudio.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

from comum import rodar, salvar_json

PAUSA_LEGENDA = 0.45  # s — mesma quebra por silêncio do Legendas.tsx (breakOnSilenceAfterMilliseconds 450)


def _h(obj) -> str:
    return hashlib.sha1(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _ident(p: Path) -> str | None:
    try:
        st = p.stat()
    except OSError:
        return None
    return f"{st.st_size}:{st.st_mtime_ns}"


def hash_codigo(proj: Path) -> str:
    """Código das peças, efeitos do cliente e versão do Remotion."""
    h = hashlib.sha1()
    for f in sorted((proj / "src").rglob("*")):
        if f.is_file():
            h.update(str(f.relative_to(proj)).replace("\\", "/").encode())
            h.update(f.read_bytes())
    for f in (proj / "package.json", proj / "render-blocos.mjs"):
        if f.exists():
            h.update(f.read_bytes())
    return h.hexdigest()


def quadros_video(video: Path, cache: Path) -> list[str]:
    """md5 de cada quadro do cortado.mp4 (guardado enquanto o arquivo não mudar)."""
    arq = cache / "cortado.quadros.json"
    ident = _ident(video)
    if arq.exists():
        d = json.loads(arq.read_text(encoding="utf-8"))
        if d.get("ident") == ident:
            return d["md5"]
    t = time.time()
    r = rodar(["ffmpeg", "-v", "error", "-i", str(video), "-an", "-f", "framemd5", "-"], timeout=3600)
    md5 = [ln.rsplit(",", 1)[1].strip() for ln in r.stdout.splitlines() if ln and not ln.startswith("#")]
    salvar_json(arq, {"ident": ident, "md5": md5})
    print(f"Impressão dos quadros do cortado.mp4: {len(md5)} quadros em {time.time() - t:.0f}s", flush=True)
    return md5


def _palavras_do_bloco(palavras: list[dict], t0: float, t1: float) -> list[dict]:
    """Palavras do grupo de legenda que aparece no bloco: estende até a pausa anterior e a seguinte."""
    n = len(palavras)
    if not n:
        return []
    ini = next((i for i, w in enumerate(palavras) if w["fimMs"] / 1000 >= t0), n)
    fim = max((i for i, w in enumerate(palavras) if w["inicioMs"] / 1000 <= t1), default=-1)
    if ini >= n or fim < 0 or fim < ini:
        # nenhuma palavra no bloco: as vizinhas ainda decidem se uma página fica na tela
        ini, fim = max(0, min(ini, n - 1)), max(0, min(fim, n - 1))
        ini, fim = min(ini, fim), max(ini, fim)
    while ini > 0 and palavras[ini]["inicioMs"] - palavras[ini - 1]["fimMs"] < PAUSA_LEGENDA * 1000:
        ini -= 1
    while fim + 1 < n and palavras[fim + 1]["inicioMs"] - palavras[fim]["fimMs"] < PAUSA_LEGENDA * 1000:
        fim += 1
    return [{"primeira": ini == 0}, *palavras[ini:fim + 1]]


def planejar(props: dict, proj: Path, public: Path, video: Path, cache: Path, bloco_s: float, qualidade: dict) -> dict:
    """Lista de blocos com impressão digital + impressão do áudio."""
    fps = int(props["fps"])
    total = max(1, round(props["duracaoSegundos"] * fps))
    tam = max(1, round(bloco_s * fps))
    codigo = hash_codigo(proj)
    marca = props["marca"]
    arquivos_marca = {k: _ident(public / v) for k, v in _caminhos_marca(marca).items()}
    glob = _h({"codigo": codigo, "marca": marca, "arquivos_marca": arquivos_marca, "w": props["largura"],
               "h": props["altura"], "fps": fps, "legendaAtiva": props["legendaAtiva"], **qualidade})
    md5 = quadros_video(video, cache)
    fim_video = round((props.get("duracaoVideo") or props["duracaoSegundos"]) * fps)
    elementos = [{**e, "_arquivo": _ident(public / e["arquivo"]) if e.get("arquivo") else None} for e in props["elementos"]]
    blocos = []
    for f0 in range(0, total, tam):
        f1 = min(total, f0 + tam)
        els = [e for e in elementos
               if e["inicio"] * fps - 1 <= f1 and (e["inicio"] + e["duracao"]) * fps + 1 >= f0]
        dados = {"glob": glob, "f": [f0, f1], "quadros": md5[f0:min(f1, fim_video)], "elementos": els,
                 "palavras": _palavras_do_bloco(props["palavras"], f0 / fps, f1 / fps) if props["legendaAtiva"] else [],
                 "fim_video": fim_video if f0 <= fim_video <= f1 else None}
        blocos.append({"ini": f0, "fim": f1, "hash": _h(dados)[:16]})
    sons = [{**s, "_arquivo": None if s.get("remoto") else _ident(public / s["arquivo"])} for s in props["sons"]]
    musica = props.get("musica")
    if musica:
        musica = {**musica, "_arquivo": _ident(public / musica["arquivo"])}
    audio = _h({"codigo": codigo, "video": _ident(video), "sons": sons, "musica": musica, "fala": props["falaIntervalos"],
                "dur": props["duracaoSegundos"], "durVideo": props.get("duracaoVideo"), "fps": fps,
                "elementos": elementos})[:16]
    return {"fps": fps, "total": total, "blocos": blocos, "audio": audio}


def _caminhos_marca(marca: dict) -> dict:
    out = {}
    if marca.get("logo"):
        out["logo"] = marca["logo"]
    for papel, f in (marca.get("fontes") or {}).items():
        if isinstance(f, dict) and f.get("arquivo"):
            out[f"fonte:{papel}"] = f["arquivo"]
    return out


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v)


def _espelhar_public(public: Path, prefixo: str, props: dict, destino: Path) -> None:
    """public/ só deste vídeo (o bundle copia a pasta inteira): a pasta do vídeo + qualquer arquivo de public/
    citado nas props (ex.: um "video" escrito à mão nas props de uma peça). Links físicos, sem duplicar arquivos."""
    if destino.exists():
        shutil.rmtree(destino)
    origem = public / prefixo
    arquivos = {f.relative_to(public) for f in origem.rglob("*") if f.is_file()}
    for s in _strings(props):
        if s and not s.startswith("http") and len(s) < 400:
            try:
                f = (public / s).resolve()
                if f.is_file() and public.resolve() in f.parents:
                    arquivos.add(f.relative_to(public.resolve()))
            except (OSError, ValueError):
                pass
    for rel in arquivos:
        alvo = destino / rel
        alvo.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(public / rel, alvo)
        except OSError:
            shutil.copy2(public / rel, alvo)


def renderizar(props_arq: Path, props: dict, proj: Path, public: Path, prefixo: str, video: Path, saida: Path,
               preview: bool, completo: bool, bloco_s: float) -> None:
    cache = saida.parent / ("blocos_preview" if preview else "blocos")
    cache.mkdir(exist_ok=True)
    qualidade = {"crf": 28 if preview else 16, "scale": 0.5 if preview else 1}
    plano = planejar(props, proj, public, video, cache, bloco_s, qualidade)
    for b in plano["blocos"]:
        b["saida"] = str(cache / f"b-{b['ini']:06d}-{b['hash']}.mp4")
    # WAV: o .aac solto não guarda o atraso do codificador (priming) e o som sairia ~43 ms atrasado
    audio = cache / f"audio-{plano['audio']}.wav"
    sujos = [b for b in plano["blocos"] if completo or not Path(b["saida"]).exists()]
    refazer_audio = completo or not audio.exists()
    n, fps = len(plano["blocos"]), plano["fps"]
    print(f"Blocos: {n} de {bloco_s:g}s — {len(sujos)} a renderizar ({sum(b['fim'] - b['ini'] for b in sujos) / fps:.1f}s), "
          f"{n - len(sujos)} reaproveitados; áudio {'a renderizar' if refazer_audio else 'reaproveitado'}", flush=True)
    if sujos or refazer_audio:
        pub = proj / ".public-render"
        _espelhar_public(public, prefixo, props, pub)
        tarefa = salvar_json(cache / "tarefa.json", {
            "props": str(props_arq), "publicDir": str(pub), **qualidade,
            "blocos": [{"ini": b["ini"], "fim": b["fim"], "saida": b["saida"]} for b in sujos],
            "audio": str(audio) if refazer_audio else None})
        subprocess.run(["node", "render-blocos.mjs", str(tarefa)], cwd=proj, check=True)
    lista = cache / "lista.txt"
    lista.write_text("".join(f"file '{Path(b['saida']).name}'\n" for b in plano["blocos"]), encoding="utf-8")
    rodar(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lista), "-i", str(audio),
           "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart",
           str(saida)], timeout=1800)
    usados = {Path(b["saida"]).name for b in plano["blocos"]} | {audio.name}
    for f in cache.glob("*"):
        if f.suffix in {".mp4", ".aac", ".wav"} and f.name not in usados:
            f.unlink()
    print(f"OK: {saida} ({plano['total']} quadros)")
