"""Transcrição palavra a palavra (fase 4, modo fala). Rodar via: python rodar.py transcrever <arquivo|pasta> [opções]

Motores:
  whisper (padrão, local e grátis) — faster-whisper com prompt que preserva vícios de fala
  scribe  (opcional, pago)         — ElevenLabs Scribe; mais fiel a "ãh", "né", risadas. Precisa ELEVENLABS_API_KEY no .env

Saídas em <saida> (padrão: <pasta do vídeo>/../trabalho/transcricao):
  <nome>.palavras.json  [{"palavra","inicio","fim","prob"}]
  <nome>.srt            frases
  transcricao.md        texto compacto com tempos por frase e pausas marcadas (o que o Claude lê para decidir cortes)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import carregar_env, garantir_utf8, info_midia, listar_midias, pasta_ambiente, rodar, salvar_json, tc  # noqa: E402

PROMPT_VICIOS = {
    "pt": "Ãh, então, tipo, né? É... hum, assim, sabe? Eu, eu acho que... ah, ok. Hã, beleza.",
    "en": "Um, uh, so, like, you know? I, I think... hmm, okay. Uh, right.",
    "es": "Eh, este, o sea, ¿no? Bueno... mm, pues, ¿sabes? Eh, vale.",
}
VICIOS = {"ãh", "ah", "eh", "éh", "hum", "hm", "hmm", "hã", "uh", "um", "tipo", "né", "então", "assim", "sabe"}


def extrair_audio(arquivo: Path, destino: Path) -> Path:
    destino.parent.mkdir(parents=True, exist_ok=True)
    rodar(["ffmpeg", "-y", "-v", "error", "-i", str(arquivo), "-vn", "-ac", "1", "-ar", "16000", str(destino)])
    return destino


def whisper(arquivo: Path, idioma: str, modelo: str, contexto: str | None = None) -> list[dict]:
    import subprocess
    import numpy as np
    from faster_whisper import WhisperModel
    # decodifica com o ffmpeg do sistema (evita incompatibilidades do PyAV entre versões)
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arquivo), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768
    m = WhisperModel(modelo, device="cpu", compute_type="int8", download_root=str(pasta_ambiente() / "modelos"))
    segs, _ = m.transcribe(audio, language=idioma, word_timestamps=True, vad_filter=False,
                           initial_prompt=contexto or PROMPT_VICIOS.get(idioma), condition_on_previous_text=False)
    out = []
    for s in segs:
        for w in s.words or []:
            out.append({"palavra": w.word.strip(), "inicio": round(w.start, 3), "fim": round(w.end, 3),
                        "prob": round(w.probability, 3)})
        print(f"[{s.start:7.2f}] {s.text.strip()}", flush=True)
    return out


def scribe(arquivo: Path, idioma: str) -> list[dict]:
    import requests
    chave = os.environ.get("ELEVENLABS_API_KEY")
    if not chave:
        sys.exit("ELEVENLABS_API_KEY ausente no .env (motor scribe é opcional; use --motor whisper)")
    with open(arquivo, "rb") as f:
        r = requests.post("https://api.elevenlabs.io/v1/speech-to-text", headers={"xi-api-key": chave},
                          data={"model_id": os.environ.get("SCRIBE_MODELO", "scribe_v1"), "language_code": idioma,
                                "tag_audio_events": "true", "timestamps_granularity": "word"},
                          files={"file": (arquivo.name, f)}, timeout=900)
    r.raise_for_status()
    out = []
    for w in r.json().get("words", []):
        if w.get("type") == "spacing":
            continue
        txt = w.get("text", "").strip()
        if txt:
            out.append({"palavra": txt, "inicio": round(w["start"], 3), "fim": round(w["end"], 3),
                        "prob": None, "evento": w.get("type") == "audio_event"})
    return out


def srt(palavras: list[dict], max_palavras=8, pausa=0.6) -> str:
    blocos, atual = [], []
    for w in palavras:
        if atual and (len(atual) >= max_palavras or w["inicio"] - atual[-1]["fim"] > pausa):
            blocos.append(atual)
            atual = []
        atual.append(w)
    if atual:
        blocos.append(atual)

    def t(s):
        return tc(s).replace(".", ",")
    return "\n".join(f"{i}\n{t(b[0]['inicio'])} --> {t(b[-1]['fim'])}\n{' '.join(w['palavra'] for w in b)}\n"
                     for i, b in enumerate(blocos, 1))


def compactar(nome: str, palavras: list[dict], duracao: float, pausa_min=0.4) -> str:
    """Frases com [inicio-fim], pausas >= pausa_min viram marcadores (pontos de corte seguros), vícios marcados com *."""
    linhas = [f"## {nome}  (duração {duracao:.2f}s, {len(palavras)} palavras)"]
    frase, ini = [], None
    anterior_fim = 0.0
    for w in palavras:
        gap = w["inicio"] - anterior_fim
        if gap >= pausa_min:
            if frase:
                linhas.append(f"[{ini:07.2f}-{anterior_fim:07.2f}] {' '.join(frase)}")
                frase = []
            linhas.append(f"   ~ pausa {gap:.2f}s [{anterior_fim:07.2f}-{w['inicio']:07.2f}]")
        if not frase:
            ini = w["inicio"]
        p = w["palavra"]
        limpo = p.lower().strip(".,!?…;:")
        frase.append(f"*{p}*" if limpo in VICIOS or w.get("evento") else p)
        anterior_fim = w["fim"]
        if p.endswith((".", "?", "!")) and len(frase) > 3:
            linhas.append(f"[{ini:07.2f}-{anterior_fim:07.2f}] {' '.join(frase)}")
            frase = []
    if frase:
        linhas.append(f"[{ini:07.2f}-{anterior_fim:07.2f}] {' '.join(frase)}")
    if duracao - anterior_fim >= pausa_min:
        linhas.append(f"   ~ pausa final {duracao - anterior_fim:.2f}s")
    return "\n".join(linhas)


def main():
    garantir_utf8()
    carregar_env()
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("--motor", choices=["whisper", "scribe"], default="whisper")
    ap.add_argument("--idioma", default="pt")
    ap.add_argument("--modelo", default="small")
    ap.add_argument("--saida")
    a = ap.parse_args()
    arquivos = listar_midias(a.entrada)
    if not arquivos:
        sys.exit("Nenhum vídeo/áudio encontrado.")
    base = Path(a.entrada) if Path(a.entrada).is_dir() else Path(a.entrada).parent
    saida = Path(a.saida) if a.saida else base.parent / "trabalho" / "transcricao"
    md = ["# Transcrição compacta", "Legenda: [início-fim] em segundos · ~ pausa (ponto de corte seguro) · *vício/evento*", ""]
    for arq in arquivos:
        info = info_midia(arq)
        if not info["tem_audio"]:
            md.append(f"## {arq.name}  (sem áudio — usar modo montagem)\n")
            continue
        cache = saida / f"{arq.stem}.palavras.json"
        if cache.exists():
            palavras = json.loads(cache.read_text(encoding="utf-8-sig"))
            print(f"(cache) {arq.name}")
        else:
            wav = extrair_audio(arq, saida / f"{arq.stem}.16k.wav")
            palavras = whisper(wav, a.idioma, a.modelo) if a.motor == "whisper" else scribe(wav, a.idioma)
            salvar_json(cache, palavras)
            (saida / f"{arq.stem}.srt").write_text(srt(palavras), encoding="utf-8")
            wav.unlink(missing_ok=True)
        md.append(compactar(arq.name, palavras, info["duracao"]))
        md.append("")
    (saida / "transcricao.md").write_text("\n".join(md), encoding="utf-8")
    print(f"\nOK: {saida / 'transcricao.md'}")


if __name__ == "__main__":
    main()
