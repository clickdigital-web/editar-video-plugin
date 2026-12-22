"""Narração gerada por IA para vídeos sem gravação de voz (motion, anúncio animado). Guia: fases/narracao.md

Uso (roteiro em vid-N/trabalho/voz/roteiro.txt; número e sigla escritos como se fala):
  python rodar.py narrar vid-N --adicionar "<link ou arquivo de áudio>" --nome "Everton" [--fonte ElevenLabs] [--licenca "..."]
      -> guarda uma opção de voz (o áudio que o conector da ElevenLabs gerou, ou uma gravação do usuário)
  python rodar.py narrar vid-N --vozes-gemini                      -> lista as vozes em português do Gemini
  python rodar.py narrar vid-N --gemini "voz1,voz2" [--estilo "..."]  -> gera uma opção por voz (GEMINI_API_KEY no .env; pago por uso)
  python rodar.py narrar vid-N --pagina                            -> trabalho/voz/escolha.html para o usuário ouvir
  python rodar.py narrar vid-N --usar "Voz 2" [--respiro 2.5] [--formato 1080x1920] [--substituir]
      -> cortado.mp4 (fundo liso + narração), cortado.palavras.json (tempo de cada palavra), escolha.json e créditos
"""
from __future__ import annotations

import argparse
import base64
import difflib
import html
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import EXT_AUDIO, carregar_env, garantir_utf8, info_midia, ler_json, rodar, salvar_json  # noqa: E402

API = "https://generativelanguage.googleapis.com/v1beta/"
MODELO = "gemini-3.8-flash-tts"
ESTILO = ("natural Brazilian Portuguese, like a real person talking to a friend in an Instagram Reel; conversational, "
          "warm, slightly fast pace; never announcer-like")
LICENCAS = {
    "elevenlabs": "ElevenLabs: no plano grátis, sem uso comercial e com crédito obrigatório; nos planos pagos, uso comercial liberado",
    "gemini": "Gemini API (Google): confira os termos atuais de uso",
}
SEM_LICENCA = "Licença não informada: confira antes de publicar"
INICIO = 0.12  # respiro antes da primeira palavra


def pasta_voz(vid: Path) -> Path:
    p = Path(vid) / "trabalho" / "voz"
    p.mkdir(parents=True, exist_ok=True)
    return p


def ler_roteiro(vid: Path) -> str:
    f = pasta_voz(vid) / "roteiro.txt"
    texto = " ".join(f.read_text(encoding="utf-8-sig").split()) if f.exists() else ""
    if not texto:
        raise ValueError(f"Escreva o roteiro aprovado em {f}")
    return texto


def opcoes(vid: Path) -> list[dict]:
    f = pasta_voz(vid) / "opcoes.json"
    lista = ler_json(f) if f.exists() else []
    for i, o in enumerate(lista, 1):
        o["rotulo"] = f"Voz {i}"
    return lista


def adicionar(vid: Path, dados: bytes, ext: str, nome: str, fonte: str, licenca: str | None = None) -> dict:
    lista = opcoes(vid)
    base = re.sub(r"[^a-z0-9]+", "-", _norm(f"{fonte} {nome}")).strip("-") or "voz"
    usados = {Path(o["arquivo"]).stem for o in lista}
    unico, n = base, 2
    while unico in usados:
        unico, n = f"{base}-{n}", n + 1
    arq = pasta_voz(vid) / f"{unico}{ext}"
    arq.write_bytes(dados)
    try:
        if not info_midia(arq)["tem_audio"]:
            raise RuntimeError("sem áudio")
    except RuntimeError:
        arq.unlink()
        raise ValueError("O link ou arquivo não é um áudio válido (link expirado? pegue um novo no conector)")
    item = {"nome": nome, "fonte": fonte, "arquivo": f"trabalho/voz/{arq.name}",
            "licenca": licenca or LICENCAS.get(_norm(fonte), SEM_LICENCA)}
    salvar_json(pasta_voz(vid) / "opcoes.json", lista + [item])
    return opcoes(vid)[-1]


def baixar(origem: str) -> tuple[bytes, str]:
    if not re.match(r"https?://", origem):
        p = Path(origem)
        if p.suffix.lower() not in EXT_AUDIO or not p.is_file():
            raise ValueError(f"Não achei um arquivo de áudio em {origem}")
        return p.read_bytes(), p.suffix.lower()
    if not origem.startswith("https://"):
        raise ValueError("Use um link https")
    req = urllib.request.Request(origem, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            dados = r.read()
    except urllib.error.URLError as e:
        raise ValueError(f"Não consegui baixar o áudio ({getattr(e, 'code', None) or e.reason}): peça um link novo ao conector")
    ext = Path(origem.split("?", 1)[0]).suffix.lower()
    return dados, ext if ext in EXT_AUDIO else ".mp3"


def _gemini(caminho: str, corpo: dict | None = None) -> dict:
    chave = carregar_env().get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not chave:
        raise ValueError("GEMINI_API_KEY ausente no .env da pasta de trabalho. Crie em https://aistudio.google.com/apikey "
                         "(ou use o conector da ElevenLabs)")
    req = urllib.request.Request(API + caminho, data=json.dumps(corpo).encode() if corpo else None,
                                 headers={"x-goog-api-key": chave, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise ValueError(f"Gemini respondeu {e.code}: " + e.read().decode(errors="replace")[:500].replace(chave, "***"))
    except urllib.error.URLError as e:
        raise ValueError(f"Sem resposta do Gemini: {e.reason}")


def vozes_gemini() -> list[dict]:
    achadas, pagina = [], ""
    while True:
        r = _gemini("voices?page_size=100" + (f"&page_token={pagina}" if pagina else ""))
        achadas += [v for v in r.get("voices", []) if re.search(r"pt[-_]?BR|Brazil", json.dumps(v), re.I)]
        pagina = r.get("next_page_token") or r.get("nextPageToken")
        if not pagina:
            return achadas


def gerar_gemini(texto: str, voz: str, estilo: str) -> bytes:
    r = _gemini("interactions", {
        "model": MODELO,
        "input": [{"type": "user_input", "content": [
            {"type": "text", "text": texto, "annotations": [{"type": "speech_metadata", "style": estilo}]}]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": voz}]}})
    audios = [c for s in r.get("steps", []) if s.get("type") == "model_output"
              for c in s.get("content", []) if c.get("type") == "audio"]
    if not audios:
        raise ValueError(f"O Gemini não devolveu áudio para a voz {voz}")
    return base64.b64decode(audios[-1]["data"])


def gerar_pagina(vid: Path) -> Path:
    lista = opcoes(vid)
    if not lista:
        raise ValueError("Nenhuma opção de voz ainda: use --adicionar ou --gemini")
    e = html.escape
    cartoes = "".join(
        f'<section><b>{e(o["rotulo"])}</b> {e(o["nome"])} <small>{e(o["fonte"])}</small>'
        f'<audio controls preload="none" src="{e(Path(o["arquivo"]).name)}"></audio><small>{e(o["licenca"])}</small></section>'
        for o in lista)
    vid = Path(vid).resolve()
    saida = pasta_voz(vid) / "escolha.html"
    saida.write_text(f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Escolha a voz — {e(vid.parent.name)} / {e(vid.name)}</title><style>
body{{margin:0 auto;max-width:720px;padding:32px 20px;font:16px/1.5 system-ui,sans-serif;background:#f6f5f2;color:#1d1d1b}}
h1{{font-size:24px;margin:0 0 4px}}section{{background:#fff;border:1px solid #e3e1db;border-radius:10px;padding:16px;margin:12px 0}}
audio{{display:block;width:100%;margin:10px 0}}small{{color:#6b6a66}}</style></head><body>
<h1>Escolha a voz</h1><p>Ouça as opções e responda no chat com o número, por exemplo “Voz 2”.</p>{cartoes}
<script>document.addEventListener('play',e=>document.querySelectorAll('audio').forEach(a=>a!==e.target&&a.pause()),true)</script>
</body></html>""", encoding="utf-8")
    return saida


def _norm(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower().strip()


def alinhar(texto: str, ouvidas: list[dict]) -> tuple[list[dict], float]:
    """Palavras do roteiro com o tempo do que foi ouvido. Onde a transcrição difere ("3 mil" x "três mil"), divide o
    intervalo pelo tamanho das palavras. Devolve também a fração de palavras que bateu."""
    limpar = lambda s: re.sub(r"\W", "", _norm(s))  # noqa: E731
    roteiro = [p for p in texto.split() if limpar(p)]
    ouvidas = [w for w in ouvidas if limpar(w["palavra"])]
    if not roteiro or not ouvidas:
        raise ValueError("Não ouvi fala no áudio escolhido")
    tempos: list = [None] * len(roteiro)
    iguais = 0
    blocos = difflib.SequenceMatcher(None, [limpar(p) for p in roteiro], [limpar(w["palavra"]) for w in ouvidas],
                                     autojunk=False).get_opcodes()
    for tipo, i1, i2, j1, j2 in blocos:
        if tipo == "equal":
            iguais += i2 - i1
            for i, j in zip(range(i1, i2), range(j1, j2)):
                tempos[i] = (ouvidas[j]["inicio"], ouvidas[j]["fim"])
        elif i2 > i1:
            ini = ouvidas[j1]["inicio"] if j2 > j1 else (ouvidas[j1 - 1]["fim"] if j1 else 0.0)
            fim = ouvidas[j2 - 1]["fim"] if j2 > j1 else (ouvidas[j1]["inicio"] if j1 < len(ouvidas) else ini)
            total, t = sum(len(p) for p in roteiro[i1:i2]), ini
            for i in range(i1, i2):
                prox = t + (fim - ini) * len(roteiro[i]) / total
                tempos[i], t = (t, prox), prox
    return ([{"palavra": p, "inicio": round(a, 3), "fim": round(b, 3)} for p, (a, b) in zip(roteiro, tempos)],
            iguais / len(roteiro))


def usar(vid: Path, escolha: str, respiro: float = 2.5, formato: str = "1080x1920", substituir: bool = False,
         ouvir=None) -> dict:
    vid = Path(vid).resolve()
    if not re.fullmatch(r"\d+x\d+", formato):
        raise ValueError("Formato no padrão LARGURAxALTURA, ex.: 1080x1920")
    lista = opcoes(vid)
    alvo = _norm(escolha).replace(" ", "")
    item = next((o for o in lista if alvo in (_norm(o["rotulo"]).replace(" ", ""), o["rotulo"].split()[-1],
                                             _norm(o["nome"]).replace(" ", ""))), None)
    if item is None:
        raise ValueError(f"Não achei {escolha!r}. Opções: " + ", ".join(f"{o['rotulo']} ({o['nome']})" for o in lista))
    trab, reg = vid / "trabalho", pasta_voz(vid) / "escolha.json"
    cortado = trab / "cortado.mp4"
    if cortado.exists() and not narracao_atual(trab) and not substituir:
        raise ValueError("Já existe um cortado.mp4 que não veio da narração. Use --substituir se for para trocar")
    texto = ler_roteiro(vid)
    if ouvir is None:
        from transcrever import whisper
        # o roteiro como contexto faz o Whisper escrever "três mil" como no texto, e o tempo sai medido, não estimado
        ouvir = lambda arq: whisper(arq, "pt", "small", texto)  # noqa: E731
    fonte = vid / item["arquivo"]
    palavras, igual = alinhar(texto, ouvir(fonte))
    for w in palavras:
        w["inicio"], w["fim"] = round(w["inicio"] + INICIO, 3), round(w["fim"] + INICIO, 3)
    dur = round(max(palavras[-1]["fim"], info_midia(fonte)["duracao"] + INICIO) + respiro, 2)
    rodar(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=black:s={formato}:r=30:d={dur}", "-i", str(fonte),
           "-af", f"adelay={int(INICIO * 1000)}:all=1,highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=7,apad",
           "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-t", str(dur), str(cortado)])
    # restos de um tratamento de voz anterior fariam o tratar_voz recuperar o vídeo antigo
    for velho in (trab / "cortado.sem-tratamento.mp4", trab / "audio" / "tratamento.json"):
        velho.unlink(missing_ok=True)
    salvar_json(trab / "cortado.palavras.json", palavras)
    dados = {**item, "duracao": dur, "palavrasIguais": round(igual, 3), "bytes": cortado.stat().st_size}
    salvar_json(reg, dados)
    cred = vid / "creditos.md"
    linhas = cred.read_text(encoding="utf-8-sig").splitlines() if cred.exists() else ["# Créditos e licenças", ""]
    linhas = [x for x in linhas if not x.startswith("- Narração:")]
    linhas.append(f"- Narração: voz de IA \"{item['nome']}\" ({item['fonte']}) — {item['licenca']}")
    cred.write_text("\n".join(linhas) + "\n", encoding="utf-8", newline="\n")
    return dados


def narracao_atual(trab: Path) -> bool:
    """O cortado.mp4 de agora é o que o narrar gerou? (voz de IA não passa pelo tratar_voz)"""
    reg, cortado = Path(trab) / "voz" / "escolha.json", Path(trab) / "cortado.mp4"
    return reg.exists() and cortado.exists() and ler_json(reg).get("bytes") == cortado.stat().st_size


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vid")
    acao = ap.add_mutually_exclusive_group(required=True)
    acao.add_argument("--adicionar", metavar="LINK_OU_ARQUIVO")
    acao.add_argument("--vozes-gemini", action="store_true")
    acao.add_argument("--gemini", metavar="VOZES")
    acao.add_argument("--pagina", action="store_true")
    acao.add_argument("--usar", metavar="VOZ")
    ap.add_argument("--nome")
    ap.add_argument("--fonte", default="ElevenLabs")
    ap.add_argument("--licenca")
    ap.add_argument("--estilo", default=ESTILO)
    ap.add_argument("--respiro", type=float, default=2.5, help="segundos depois da última palavra (tela final)")
    ap.add_argument("--formato", default="1080x1920")
    ap.add_argument("--substituir", action="store_true")
    a = ap.parse_args()
    vid = Path(a.vid)
    try:
        if a.adicionar:
            dados, ext = baixar(a.adicionar)
            o = adicionar(vid, dados, ext, a.nome or "voz", a.fonte, a.licenca)
            print(f"OK: {o['rotulo']} = {o['nome']} ({o['arquivo']})\nLicença: {o['licenca']}")
        elif a.vozes_gemini:
            for v in vozes_gemini():
                print(json.dumps(v, ensure_ascii=False)[:400])
        elif a.gemini:
            texto = ler_roteiro(vid)
            for voz in filter(None, (v.strip() for v in a.gemini.split(","))):
                o = adicionar(vid, gerar_gemini(texto, voz, a.estilo), ".wav", voz, "Gemini", a.licenca)
                print(f"OK: {o['rotulo']} = {voz}", flush=True)
        elif a.pagina:
            print(f"OK: {gerar_pagina(vid)}")
        else:
            d = usar(vid, a.usar, a.respiro, a.formato, a.substituir)
            print(f"OK: {d['nome']} em cortado.mp4 ({d['duracao']} s). Licença: {d['licenca']}")
            if d["palavrasIguais"] < 0.85:
                print(f"AVISO: só {d['palavrasIguais']:.0%} do roteiro foi reconhecido no áudio; confira se a voz leu tudo.")
    except ValueError as e:
        sys.exit(f"ERRO: {e}")


if __name__ == "__main__":
    main()
