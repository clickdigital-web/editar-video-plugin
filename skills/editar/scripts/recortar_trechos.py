"""Recorta o fundo (pessoa com alfa) só nos trechos do vídeo que usam recorte, em vez do vídeo inteiro (fase 5).

Uso: python rodar.py recortar_trechos <cliente>/vid-N [--margem 0.5] [--qualidade best] [--simular]

Lê vid-N/trabalho/edicao.json e vid-N/trabalho/cortado.mp4. Um elemento precisa de recorte quando é
{"tipo":"custom"} com componente TelaDividida ou CartelaFrase (ou qualquer elemento com "recorte": true);
"recorte": false desliga. TelaDividida com props.layout "bloco" não usa recorte. Para cada um:
  1. calcula a janela [inicio - margem, fim + 1 quadro] no tempo do cortado.mp4 (trechos próximos viram um só);
  2. extrai essa janela quadro a quadro (filtro trim por número de quadro, sem -c copy, que cai no keyframe);
  3. roda `hyperframes remove-background` só nela -> trabalho/recortes/recorte-<hash>.webm;
  4. grava no elemento "arquivo" (o webm) e "recorteInicio" (segundo do cortado.mp4 em que o webm começa).
As peças usam trimBefore = (inicio - recorteInicio) * fps, então a margem antes fica fora da tela.

O nome do webm vem do hash dos quadros da janela: se o corte mudar, só os trechos cujo conteúdo mudou são
recortados de novo; os outros são reaproveitados na hora. Rode de novo sempre que regerar o edicao.json.
--simular: só mostra as janelas e quanto do vídeo seria recortado, sem processar.
"""
from __future__ import annotations

import argparse
import hashlib
import math
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import achar, garantir_utf8, info_midia, ler_json, pasta_ambiente, rodar, salvar_json, sistema  # noqa: E402

PECAS_COM_RECORTE = {"TelaDividida", "CartelaFrase"}


def precisa_recorte(e: dict) -> bool:
    if "recorte" in e:
        return bool(e["recorte"])
    if (e.get("props") or {}).get("layout") == "bloco":  # TelaDividida em bloco: vídeo condensado, sem recorte
        return False
    return e.get("tipo") == "custom" and e.get("componente") in PECAS_COM_RECORTE


def comando_hyperframes() -> list[str]:
    local = pasta_ambiente() / "node" / "node_modules" / ".bin" / ("hyperframes.cmd" if sistema() == "windows" else "hyperframes")
    if local.exists():
        return [str(local)]
    if achar("hyperframes"):
        return ["hyperframes"]
    return ["npx.cmd" if sistema() == "windows" else "npx", "--yes", "hyperframes"]


def janelas(elems: list[tuple[int, dict]], fps: int, total_quadros: int, margem: float) -> list[dict]:
    """Janelas em quadros [ini, fim) por elemento; janelas que se tocam (ou ficam a menos de 2 margens) viram uma."""
    m = round(margem * fps)
    brutas = []
    for i, e in elems:
        ini = max(0, math.floor(float(e["inicio"]) * fps) - m)
        fim = min(total_quadros, math.ceil((float(e["inicio"]) + float(e["duracao"])) * fps) + 1)
        if fim > ini:
            brutas.append({"ini": ini, "fim": fim, "elementos": [i]})
    brutas.sort(key=lambda j: j["ini"])
    out: list[dict] = []
    for j in brutas:
        if out and j["ini"] <= out[-1]["fim"] + 2 * m:
            out[-1]["fim"] = max(out[-1]["fim"], j["fim"])
            out[-1]["elementos"] += j["elementos"]
        else:
            out.append(j)
    return out


def filtro_trim(j: dict) -> str:
    return f"trim=start_frame={j['ini']}:end_frame={j['fim']},setpts=PTS-STARTPTS"


def hash_janela(video: Path, j: dict) -> str:
    """Hash dos quadros decodificados da janela: muda só se o conteúdo do trecho mudar."""
    r = rodar(["ffmpeg", "-v", "error", "-i", str(video), "-vf", filtro_trim(j), "-an", "-f", "md5", "-"], timeout=900)
    return hashlib.sha1(r.stdout.strip().encode()).hexdigest()[:12]


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    ap.add_argument("--margem", type=float, default=0.5, help="segundos recortados antes de cada trecho (padrão 0.5)")
    ap.add_argument("--qualidade", default="best", choices=["fast", "balanced", "best"])
    ap.add_argument("--simular", action="store_true")
    a = ap.parse_args()
    vid = Path(a.vid).resolve()
    trab = vid / "trabalho"
    plano_arq = trab / "edicao.json"
    video = trab / "cortado.mp4"
    for p in (plano_arq, video):
        if not p.exists():
            sys.exit(f"ERRO: não achei {p}")
    plano = ler_json(plano_arq)
    info = info_midia(video)
    fps = round(info["fps"]) or 30
    total = round(info["duracao"] * fps)
    elementos = plano.get("elementos", [])
    alvo = [(i, e) for i, e in enumerate(elementos) if precisa_recorte(e)]
    if not alvo:
        print("Nenhum elemento com recorte no edicao.json: nada a fazer.")
        return
    js = janelas(alvo, fps, total, a.margem)
    soma = sum(j["fim"] - j["ini"] for j in js)
    print(f"{len(alvo)} elemento(s) com recorte em {len(js)} trecho(s): {soma / fps:.1f}s de {total / fps:.1f}s "
          f"({100 * soma / max(1, total):.0f}% do vídeo)")
    for j in js:
        print(f"  {j['ini'] / fps:7.2f}s – {j['fim'] / fps:7.2f}s  elementos {j['elementos']}")
    if a.simular:
        return

    pasta = trab / "recortes"
    pasta.mkdir(exist_ok=True)
    hf = comando_hyperframes()
    with tempfile.TemporaryDirectory() as tmp:
        for n, j in enumerate(js, 1):
            h = hash_janela(video, j)
            saida = pasta / f"recorte-{h}.webm"
            if saida.exists() and saida.stat().st_size > 0:
                print(f"[{n}/{len(js)}] reaproveitado: {saida.name}")
            else:
                trecho = Path(tmp) / f"trecho-{n}.mp4"
                rodar(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", f"{filtro_trim(j)},fps={fps}", "-an",
                       "-c:v", "libx264", "-crf", "10", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(trecho)], timeout=900)
                print(f"[{n}/{len(js)}] recortando {(j['fim'] - j['ini']) / fps:.1f}s -> {saida.name}", flush=True)
                t0 = time.time()
                parcial = pasta / f"recorte-{h}.parcial.webm"
                r = subprocess.run([*hf, "remove-background", str(trecho), "-o", str(parcial), "--quality", a.qualidade])
                if r.returncode != 0 or not parcial.exists():
                    sys.exit(f"ERRO: remove-background falhou no trecho {n} (código {r.returncode}). "
                             "Confira o comando atual na skill media-use.")
                parcial.replace(saida)
                print(f"      ok em {time.time() - t0:.0f}s", flush=True)
            q = round(info_midia(saida)["duracao"] * fps)
            if q < j["fim"] - j["ini"] - 1:
                print(f"!! {saida.name} tem {q} quadros, esperava {j['fim'] - j['ini']}: confira o fim do trecho.")
            for i in j["elementos"]:
                elementos[i]["arquivo"] = f"trabalho/recortes/{saida.name}"
                elementos[i]["recorteInicio"] = round(j["ini"] / fps, 4)

    salvar_json(plano_arq, plano)
    usados = {e.get("arquivo") for e in elementos}
    sobras = [p.name for p in pasta.glob("recorte-*.webm") if f"trabalho/recortes/{p.name}" not in usados and ".parcial" not in p.name]
    print(f"OK: {plano_arq} atualizado ({len(alvo)} elemento(s)).")
    if sobras:
        print(f"Recortes antigos sem uso em {pasta} (podem ser apagados no fim): {', '.join(sorted(sobras))}")


if __name__ == "__main__":
    main()
