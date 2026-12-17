"""Aplica o edl.json (fase 4) e gera a trilha principal cortada + legendas remapeadas.

Uso: python rodar.py cortar <vid-N/trabalho/edl.json> [--preview]

Formato do edl.json:
{
  "formato": {"largura": 1080, "altura": 1920, "fps": 30, "ajuste": "preencher"},   # preencher = corta bordas; encaixar = barras
  "segmentos": [
    {"fonte": "bruto/take1.mp4", "inicio": 1.23, "fim": 4.56, "nota": "abertura"},
    ...
  ],
  "sobreposicoes": [ {"fonte": "bruto/broll.mp4", "inicio_fonte": 0, "no_tempo": 3.0, "duracao": 2.0} ],  # usado na fase 5
  "musica": {"fonte": "...", "inicio_fonte": 0}                                                            # usado na fase 6
}
Caminhos relativos são relativos à pasta vid-N (pai de trabalho/).

Regras (método video-use): fades de áudio de 30 ms em cada corte; recodifica cada segmento com
parâmetros idênticos e junta sem perdas. Saídas em trabalho/: cortado.mp4 (ou cortado_preview.mp4),
cortado.palavras.json (palavras no novo tempo, para legendas) e cortado.mapa.json (onde cada corte caiu).
Com fala, depois do corte final rode sempre `tratar_voz` (fase 4); este script apaga o tratamento do corte anterior.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import garantir_utf8, info_midia, ler_json, rodar, salvar_json  # noqa: E402

FADE = 0.03


def filtro_video(fmt: dict, preview: bool) -> str:
    w, h, fps = fmt.get("largura", 1080), fmt.get("altura", 1920), fmt.get("fps", 30)
    if preview:
        w, h = w // 2 - (w // 2) % 2, h // 2 - (h // 2) % 2
    if fmt.get("ajuste", "preencher") == "encaixar":
        esc = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black"
    else:
        esc = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
    return f"{esc},setsar=1,fps={fps},format=yuv420p"


def limpar_tratamento_antigo(trabalho: Path) -> None:
    """Corte novo = voz nova: o original guardado pelo tratar_voz e o relatório antigo deixam de valer."""
    for f in (trabalho / "cortado.sem-tratamento.mp4", trabalho / "audio" / "tratamento.json"):
        f.unlink(missing_ok=True)


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("edl")
    ap.add_argument("--preview", action="store_true", help="metade da resolução, rápido")
    a = ap.parse_args()
    edl_path = Path(a.edl).resolve()
    trabalho = edl_path.parent
    vid = trabalho.parent
    edl = ler_json(edl_path)
    fmt = edl.get("formato", {})
    vf = filtro_video(fmt, a.preview)
    crf = "28" if a.preview else "18"
    preset = "veryfast" if a.preview else "medium"

    palavras_out, mapa, t_novo = [], [], 0.0
    with tempfile.TemporaryDirectory() as tmp:
        partes = []
        for i, s in enumerate(edl["segmentos"]):
            fonte = (vid / s["fonte"]).resolve() if not Path(s["fonte"]).is_absolute() else Path(s["fonte"])
            ini, fim = float(s["inicio"]), float(s["fim"])
            dur = fim - ini
            if dur <= 0.05:
                continue
            info = info_midia(fonte)
            parte = Path(tmp) / f"p{i:04}.mp4"
            args = ["ffmpeg", "-y", "-v", "error", "-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", str(fonte)]
            if not info["tem_audio"]:
                args += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
            af = f"aresample=48000,afade=t=in:d={FADE},afade=t=out:st={max(dur - FADE, 0):.3f}:d={FADE}"
            args += ["-vf", vf, "-af", af, "-c:v", "libx264", "-preset", preset, "-crf", crf,
                     "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(parte)]
            if not info["tem_audio"]:
                args[args.index("-vf"):args.index("-vf")] = ["-map", "0:v:0", "-map", "1:a:0"]
            rodar(args, timeout=3600)
            partes.append(parte)
            # palavras remapeadas
            transc = vid / "trabalho" / "transcricao" / f"{fonte.stem}.palavras.json"
            if transc.exists():
                for w in json.loads(transc.read_text(encoding="utf-8-sig")):
                    if w["inicio"] >= ini - 0.02 and w["fim"] <= fim + 0.02:
                        palavras_out.append({**w, "inicio": round(w["inicio"] - ini + t_novo, 3),
                                             "fim": round(min(w["fim"], fim) - ini + t_novo, 3)})
            mapa.append({"segmento": i, "fonte": str(s["fonte"]), "fonte_inicio": ini, "fonte_fim": fim,
                         "novo_inicio": round(t_novo, 3), "novo_fim": round(t_novo + dur, 3), "nota": s.get("nota", "")})
            t_novo += dur
            print(f"  [{i + 1}/{len(edl['segmentos'])}] {fonte.name} {ini:.2f}-{fim:.2f} -> {mapa[-1]['novo_inicio']:.2f}", flush=True)
        lista = Path(tmp) / "lista.txt"
        lista.write_text("".join(f"file '{p.as_posix()}'\n" for p in partes), encoding="utf-8")
        nome = "cortado_preview.mp4" if a.preview else "cortado.mp4"
        rodar(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy",
               "-movflags", "+faststart", str(trabalho / nome)], timeout=3600)
    if not a.preview:
        limpar_tratamento_antigo(trabalho)
    salvar_json(trabalho / "cortado.palavras.json", palavras_out)
    salvar_json(trabalho / "cortado.mapa.json", {"duracao": round(t_novo, 3), "cortes": [m["novo_inicio"] for m in mapa[1:]],
                                                  "segmentos": mapa})
    print(f"OK: {trabalho / nome} ({t_novo:.2f}s, {len(mapa)} segmentos, {len(palavras_out)} palavras remapeadas)")


if __name__ == "__main__":
    main()
