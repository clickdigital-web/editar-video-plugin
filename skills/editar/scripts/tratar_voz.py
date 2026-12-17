"""Tratamento da voz (roda sempre depois do cortar, fase 4): redução de ruído, presença e volume constante.

Uso: python rodar.py tratar_voz <vid-N/trabalho/cortado.mp4> [--nivel auto|leve|forte|desligado] [--fonte-atual]

- Mede o ruído de fundo nas micro pausas (janelas de 50 ms) e decide a intensidade:
  auto = "forte" se o ruído passar de LIMIAR_FORTE_DB, senão "leve" (áudio limpo não é castigado).
- Redução de ruído: DeepFilterNet3 (binário avulso que o preparar baixa) -> arnndn (modelo RNNoise embutido) -> afftdn.
- Depois: corte de graves (80 Hz), menos "embolado" (250 Hz), presença (4 kHz), de-esser, compressor leve e
  ganho fixo até -16 LUFS + limitador (sem AGC: as pausas não sobem). O loudness final (-14 LUFS) continua no exportar.
- O original fica em trabalho/cortado.sem-tratamento.mp4 (é sempre a fonte: rodar de novo não trata em dobro).
  Se o cortado.mp4 foi alterado depois do tratamento, o script para em vez de desfazer a alteração.
- Gera trabalho/audio/antes-depois.mp3 (5 s antes + 5 s depois) e trabalho/audio/tratamento.json.
O nível por cliente fica em <cliente>/marca/padrao.md › Áudio › "Tratamento da voz".
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import achar, garantir_utf8, info_midia, pasta_ambiente, rodar, salvar_json, sistema  # noqa: E402

NIVEIS = ("auto", "leve", "forte", "desligado")
LIMIAR_FORTE_DB = -55.0
MODELO_RNNOISE = Path(__file__).resolve().parent.parent / "modelos" / "rnnoise" / "voz.rnnn"
INTERVALO_MIN = 0.3
MARGEM = 0.05


def _rms_db(arquivo: Path, ini: float | None = None, dur: float | None = None) -> float:
    args = ["ffmpeg", "-v", "info", "-nostats"]
    if ini is not None:
        args += ["-ss", f"{ini:.3f}", "-t", f"{dur:.3f}"]
    args += ["-i", str(arquivo), "-vn", "-af", "astats=measure_perchannel=none", "-f", "null", "-"]
    r = rodar(args, check=False, timeout=600)
    m = re.findall(r"RMS level dB:\s*(-?[\d.]+|-inf)", r.stderr)
    return -120.0 if not m or m[-1] == "-inf" else float(m[-1])


def _intervalos(palavras: list[dict], duracao: float) -> list[tuple[float, float]]:
    bordas, t = [], 0.0
    for w in sorted(palavras, key=lambda w: w["inicio"]):
        if w["inicio"] - t >= INTERVALO_MIN + 2 * MARGEM:
            bordas.append((t + MARGEM, w["inicio"] - MARGEM))
        t = max(t, w["fim"])
    if duracao - t >= INTERVALO_MIN + 2 * MARGEM:
        bordas.append((t + MARGEM, duracao - MARGEM))
    return sorted(bordas, key=lambda b: b[1] - b[0], reverse=True)[:20]


def medir_ruido(audio: Path, palavras: list[dict] | None = None) -> float:
    """RMS (dBFS) do ruído de fundo: percentil 5 de janelas de 50 ms, ignorando silêncio digital (< -90 dB).

    Janelas curtas pegam as micro pausas entre sílabas — num vídeo já cortado quase não há pausas longas.
    `palavras` fica na assinatura por compatibilidade; a medição não depende da transcrição.
    """
    r = rodar(["ffmpeg", "-v", "info", "-nostats", "-i", str(audio), "-vn", "-af",
               "aresample=48000,aformat=channel_layouts=mono,asetnsamples=n=2400:p=0,"
               "astats=metadata=1:reset=1:measure_perchannel=none,"
               "ametadata=mode=print:key=lavfi.astats.Overall.RMS_level", "-f", "null", "-"], check=False, timeout=1800)
    vals = sorted(v for v in (float(x) for x in re.findall(r"Overall\.RMS_level=(-?[\d.]+)", r.stderr)) if v > -90)
    if not vals:
        return -120.0
    return round(vals[int(len(vals) * 0.05)], 1)


def escolher_nivel(ruido_db: float, pedido: str) -> str:
    if pedido not in NIVEIS:
        raise ValueError(f"Nível inválido: {pedido!r} (use {', '.join(NIVEIS)})")
    if pedido == "auto":
        return "forte" if ruido_db > LIMIAR_FORTE_DB else "leve"
    return pedido


def _tem_filtro(nome: str) -> bool:
    r = rodar(["ffmpeg", "-hide_banner", "-filters"], check=False)
    return re.search(rf"\s{nome}\s", r.stdout) is not None


def caminho_deepfilter() -> Path | None:
    """Binário avulso do DeepFilterNet (sem Python/torch): <ambiente>/bin/deep-filter[.exe] (preparar.py baixa) ou PATH."""
    local = pasta_ambiente() / "bin" / ("deep-filter.exe" if sistema() == "windows" else "deep-filter")
    if local.exists():
        return local
    no_path = achar("deep-filter")
    return Path(no_path) if no_path else None


_TENTOU_BAIXAR = False


def _baixar_deepfilter() -> None:
    """Instalações anteriores à 1.1.0 não têm o binário: baixa uma vez, na primeira vez que precisa."""
    global _TENTOU_BAIXAR
    if _TENTOU_BAIXAR:
        return
    _TENTOU_BAIXAR = True
    import preparar
    preparar.baixar_deepfilter()


def motor_disponivel() -> str:
    if not caminho_deepfilter():
        _baixar_deepfilter()
    if caminho_deepfilter():
        return "deepfilternet"
    if MODELO_RNNOISE.exists() and _tem_filtro("arnndn"):
        return "arnndn"
    return "afftdn"


def cadeia_pos(nivel: str) -> str:
    """Filtros depois da redução de ruído (valores calibrados ouvindo gravações reais)."""
    presenca, razao = (1.5, 2) if nivel == "leve" else (2.5, 3)
    return ("highpass=f=80,"
            "equalizer=f=250:t=q:w=1:g=-2,"
            f"equalizer=f=4000:t=q:w=1.2:g={presenca},"
            "deesser=i=0.4,"
            f"acompressor=threshold=-20dB:ratio={razao}:attack=10:release=120")


MOTORES = ("deepfilternet", "arnndn", "afftdn")
ALVO_FALA_LUFS = -16.0


def loudness_integrado(arquivo: Path) -> float | None:
    r = rodar(["ffmpeg", "-v", "info", "-nostats", "-i", str(arquivo), "-vn", "-af", "ebur128", "-f", "null", "-"],
              check=False, timeout=3600)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1]) if m else None


def normalizar_fala(wav_in: Path, wav_out: Path, alvo: float = ALVO_FALA_LUFS) -> float:
    """Ganho fixo até o alvo (sem AGC: as pausas não sobem) + limitador em -2 dBTP. Devolve o ganho em dB."""
    atual = loudness_integrado(wav_in)
    ganho = 0.0 if atual is None or atual < -70 else max(-20.0, min(30.0, alvo - atual))
    rodar(["ffmpeg", "-y", "-v", "error", "-i", str(wav_in), "-af",
           f"volume={ganho:.2f}dB,alimiter=limit=0.79:attack=5:release=50:level=disabled",
           "-c:a", "pcm_s16le", str(wav_out)], timeout=3600)
    return round(ganho, 2)


def reduzir_ruido(wav_in: Path, wav_out: Path, nivel: str, motor: str, ruido_db: float = -50.0) -> None:
    """Redução de ruído num WAV 48 kHz mono. Em "leve" a redução é limitada para não criar artefatos."""
    if motor == "deepfilternet":
        with tempfile.TemporaryDirectory() as saida:
            binario = caminho_deepfilter()
            if not binario:
                raise FileNotFoundError("deep-filter não encontrado")
            args = [str(binario), "-D", "-o", saida]  # -D: compensa o atraso (mantém a sincronia labial)
            if nivel == "leve":
                args += ["--atten-lim-db", "12"]
            rodar([*args, str(wav_in)], timeout=7200)
            shutil.move(str(Path(saida) / Path(wav_in).name), str(wav_out))
        return
    if motor == "arnndn":
        mix = 0.6 if nivel == "leve" else 1.0
        caminho = MODELO_RNNOISE.as_posix().replace(":", "\\:")  # C: no Windows precisa de escape
        # RNNoise atrasa 480 amostras (10 ms): descarta no início e completa no fim para manter a sincronia
        af = f"arnndn=m='{caminho}':mix={mix},atrim=start_sample=480,asetpts=PTS-STARTPTS,apad=pad_len=480"
    elif motor == "afftdn":
        nf = max(-80.0, min(-20.0, ruido_db))
        af = f"afftdn=nr={8 if nivel == 'leve' else 14}:nf={nf:.0f}"
    else:
        raise ValueError(f"Motor desconhecido: {motor}")
    rodar(["ffmpeg", "-y", "-v", "error", "-i", str(wav_in), "-af", af, "-c:a", "pcm_s16le", str(wav_out)],
          timeout=7200)


def _janela_antes_depois(palavras: list[dict] | None, duracao: float) -> float:
    """Início de 5 s em volta da maior pausa (fala + fundo, onde a diferença aparece); sem palavras, a 1/3 do vídeo."""
    gaps = _intervalos(palavras, duracao) if palavras else []
    ini = gaps[0][0] - 2.5 if gaps else duracao / 3
    return max(0.0, min(ini, duracao - 5))


def _sha256(arq: Path) -> str:
    h = hashlib.sha256()
    with open(arq, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def _copiar_atomico(origem: Path, destino: Path) -> None:
    temp = destino.with_name(f".{destino.name}.copiando")
    shutil.copy2(origem, temp)
    os.replace(temp, destino)


def tratar(video: Path, pedido: str = "auto", fonte_atual: bool = False) -> dict:
    """Trata a voz de `video` a partir do original guardado. `fonte_atual=True`: o `video` atual (sem tratamento,
    ex.: substituído por outro) vira o novo original."""
    video = Path(video).resolve()
    trab = video.parent
    pasta_audio = trab / "audio"
    pasta_audio.mkdir(parents=True, exist_ok=True)
    original = trab / f"{video.stem}.sem-tratamento{video.suffix}"
    rel = {"pedido": pedido, "fonte": original.name}
    relatorio = pasta_audio / "tratamento.json"
    if original.exists() and video.exists():
        anterior = json.loads(relatorio.read_text(encoding="utf-8")) if relatorio.exists() else {}
        saida = anterior.get("saida_sha256")
        if fonte_atual:
            _copiar_atomico(video, original)
        elif saida and saida != _sha256(video):
            raise ValueError(
                f"{video.name} foi alterado depois do tratamento (ex.: fim silenciado ou outro vídeo copiado). "
                f"Tratar de novo a partir de {original.name} desfaria a alteração. Faça a alteração em "
                f"{original.name} e rode de novo, ou use --fonte-atual se {video.name} é um vídeo novo sem tratamento.")
    if not info_midia(original if original.exists() else video)["tem_audio"]:
        rel.update(nivel="sem-audio", motor=None, ruido_db=None)
        salvar_json(pasta_audio / "tratamento.json", rel)
        print("Aviso: vídeo sem áudio — nada a tratar.")
        return rel
    if not original.exists():
        _copiar_atomico(video, original)
    pal_arq = trab / f"{video.stem}.palavras.json"
    palavras = json.loads(pal_arq.read_text(encoding="utf-8-sig")) if pal_arq.exists() else None
    ruido = medir_ruido(original, palavras)
    nivel = escolher_nivel(ruido, pedido)
    rel.update(nivel=nivel, ruido_db=ruido, motor=None)
    if nivel == "desligado":
        _copiar_atomico(original, video)
        (pasta_audio / "antes-depois.mp3").unlink(missing_ok=True)
        rel["saida_sha256"] = _sha256(video)
        salvar_json(relatorio, rel)
        return rel
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        bruto, limpo, polido, final = tmp / "voz.wav", tmp / "limpo.wav", tmp / "polido.wav", tmp / "final.wav"
        # async=1 segue os tempos do arquivo: o cortado.mp4 é feito de trechos AAC e cada um traz amostras de
        # "priming" que, emendadas, atrasariam a voz em relação à imagem (~200 ms num corte de 1 min).
        rodar(["ffmpeg", "-y", "-v", "error", "-i", str(original), "-vn", "-ac", "1",
               "-af", "aresample=48000:async=1:min_hard_comp=0.005:first_pts=0", "-c:a", "pcm_s16le", str(bruto)], timeout=3600)
        motor = motor_disponivel()
        for m in MOTORES[MOTORES.index(motor):]:
            try:
                reduzir_ruido(bruto, limpo, nivel, m, ruido)
                rel["motor"] = m
                break
            except Exception as e:  # noqa: BLE001 — cai para o próximo motor
                print(f"Aviso: {m} falhou ({str(e).splitlines()[0][:200]}); tentando o próximo.")
        if not rel["motor"]:
            raise RuntimeError("Nenhum motor de redução de ruído funcionou.")
        rodar(["ffmpeg", "-y", "-v", "error", "-i", str(limpo), "-af", cadeia_pos(nivel) + ",aresample=48000",
               "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", str(polido)], timeout=7200)
        rel["ganho_db"] = normalizar_fala(polido, final)
        temp = trab / f".{video.stem}.tratando{video.suffix}"
        rodar(["ffmpeg", "-y", "-v", "error", "-i", str(original), "-i", str(final), "-map", "0:v:0?", "-map", "1:a:0",
               "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(temp)],
              timeout=7200)
        os.replace(temp, video)
    dur = info_midia(video)["duracao"]
    ini = _janela_antes_depois(palavras, dur)
    janela = min(5.0, dur)
    fmt = "aformat=sample_rates=48000:channel_layouts=stereo"
    rodar(["ffmpeg", "-y", "-v", "error", "-ss", f"{ini:.3f}", "-t", f"{janela:.3f}", "-i", str(original),
           "-ss", f"{ini:.3f}", "-t", f"{janela:.3f}", "-i", str(video), "-filter_complex",
           f"[0:a]{fmt}[a];[1:a]{fmt}[b];[a][b]concat=n=2:v=0:a=1[s]", "-map", "[s]",
           "-c:a", "libmp3lame", "-b:a", "192k", str(pasta_audio / "antes-depois.mp3")], timeout=600)
    rel["antes_depois"] = "trabalho/audio/antes-depois.mp3"
    rel["saida_sha256"] = _sha256(video)
    salvar_json(relatorio, rel)
    return rel


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--nivel", default="auto", choices=NIVEIS)
    ap.add_argument("--fonte-atual", action="store_true",
                    help="o vídeo atual (sem tratamento, ex.: substituído) vira o novo original")
    a = ap.parse_args()
    try:
        rel = tratar(Path(a.video), a.nivel, a.fonte_atual)
    except ValueError as e:
        sys.exit(f"ERRO: {e}")
    print(json.dumps(rel, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
