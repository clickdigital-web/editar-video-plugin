"""Fase 0 — diagnóstico do ambiente do /editar-video.

Uso: python diagnostico.py [--json] [--rapido]
Verifica ferramentas, ambiente Python isolado, projeto Remotion, CLI do HyperFrames,
plugins do Claude Code e chaves opcionais. Para cada falta, sugere o comando de instalação
do sistema operacional atual (o Claude executa; o usuário só entra para contas/chaves).
Grava o resultado em <trabalho>/.editar-video/diagnostico.json.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import (achar, bin_venv, carregar_env, garantir_utf8, pasta_ambiente, pasta_trabalho,  # noqa: E402
                   python_venv, rodar, salvar_json, sistema)

SO = sistema()

INSTALAR = {
    "node": {"windows": "winget install -e --id OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements",
             "macos": "brew install node", "linux": "sudo apt-get install -y nodejs npm  # ou nvm, para Node 22+"},
    "ffmpeg": {"windows": "winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements",
               "macos": "brew install ffmpeg", "linux": "sudo apt-get install -y ffmpeg"},
    "git": {"windows": "winget install -e --id Git.Git --accept-source-agreements --accept-package-agreements",
            "macos": "xcode-select --install", "linux": "sudo apt-get install -y git"},
    "python": {"windows": "winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements",
               "macos": "brew install python@3.12", "linux": "sudo apt-get install -y python3 python3-venv"},
}

CHAVES = {
    "FREESOUND_API_KEY": "Efeitos sonoros extras do Freesound (opcional)",
    "ELEVENLABS_API_KEY": "Transcrição Scribe mais fiel a vícios de fala (opcional, pago; a narração usa o conector, não a chave)",
    "GEMINI_API_KEY": "Narração por IA, alternativa ao conector da ElevenLabs; e b-roll em colagem (opcional, pago por uso)",
}


def versao(cmd: list[str], padrao=r"(\d+\.\d+(\.\d+)?)") -> str | None:
    try:
        r = rodar(cmd, timeout=30, check=False)
        m = re.search(padrao, (r.stdout or "") + (r.stderr or ""))
        return m.group(1) if m else None
    except Exception:
        return None


def maior_ou_igual(v: str | None, minimo: tuple) -> bool:
    if not v:
        return False
    partes = tuple(int(x) for x in re.findall(r"\d+", v)[:len(minimo)])
    return partes >= minimo


def item(nome, ok, detalhe="", acao="", quem="claude", impede="", opcional=False):
    return {"nome": nome, "ok": bool(ok), "detalhe": detalhe, "acao": acao if not ok else "",
            "quem_resolve": quem if not ok else "", "impede": impede if not ok else "", "opcional": opcional}


def plugins_instalados() -> set[str]:
    """Plugins registrados pela CLI. O app desktop pode instalar plugins por outro caminho:
    a lista de skills disponível no contexto do Claude é a fonte final."""
    f = Path.home() / ".claude" / "plugins" / "installed_plugins.json"
    try:
        return {k.split("@")[0] for k in json.loads(f.read_text(encoding="utf-8-sig")).get("plugins", {})}
    except Exception:
        return set()


def skills_locais() -> set[str]:
    nomes = set()
    for base in (pasta_trabalho() / ".claude" / "skills", Path.home() / ".claude" / "skills"):
        if base.exists():
            nomes |= {p.name for p in base.iterdir() if p.is_dir()}
    return nomes


def diagnosticar(rapido=False) -> dict:
    itens = []
    amb = pasta_ambiente()

    v = versao([sys.executable, "--version"])
    itens.append(item("python", maior_ou_igual(v, (3, 10)), f"{v} ({sys.executable})", INSTALAR["python"][SO],
                      impede="todos os scripts"))

    node = achar("node")
    v = versao(["node", "--version"]) if node else None
    itens.append(item("node", maior_ou_igual(v, (22,)), f"{v or 'ausente'} (precisa 22+)", INSTALAR["node"][SO],
                      impede="Remotion e HyperFrames (motion, legendas, render)"))
    itens.append(item("npx", bool(achar("npx")), "", INSTALAR["node"][SO], impede="Remotion e HyperFrames"))

    for f in ("ffmpeg", "ffprobe"):
        ok = bool(achar(f))
        itens.append(item(f, ok, versao([f, "-version"], r"version (\S+)") or "ausente" if ok else "ausente",
                          INSTALAR["ffmpeg"][SO], impede="tudo (análise, corte, render, conferência)"))
    itens.append(item("git", bool(achar("git")), "", INSTALAR["git"][SO], impede="baixar skills automaticamente", opcional=True))

    # Ambiente Python isolado
    py = python_venv()
    itens.append(item("venv", py.exists(), str(py),
                      f'python "<SCRIPTS>/preparar.py"', impede="transcrição, análise de energia, sons"))
    if py.exists() and not rapido:
        r = rodar([str(py), "-c", "import faster_whisper, numpy, PIL, requests; print(faster_whisper.__version__)"],
                  check=False, timeout=120)
        itens.append(item("pacotes python", r.returncode == 0, (r.stdout or r.stderr).strip()[-200:],
                          'python "<SCRIPTS>/preparar.py"', impede="transcrição e análises"))
        itens.append(item("yt-dlp", bin_venv("yt-dlp").exists(), "", 'python "<SCRIPTS>/preparar.py"',
                          impede="baixar referências por link"))
    modelos = list((amb / "modelos").glob("**/models--*whisper*")) if (amb / "modelos").exists() else []
    itens.append(item("modelo whisper", bool(modelos), ", ".join(sorted({m.name for m in modelos})) or "nenhum baixado",
                      'python "<SCRIPTS>/preparar.py" --modelo small', impede="transcrição (baixa na 1ª vez, ~500 MB)"))

    df = amb / "bin" / ("deep-filter.exe" if SO == "windows" else "deep-filter")
    itens.append(item("deepfilternet", df.exists() or bool(achar("deep-filter")),
                      "redução de ruído da voz (sem ele o tratar_voz usa o filtro do ffmpeg)",
                      'python "<SCRIPTS>/preparar.py" --sem-modelo', impede="melhor qualidade na limpeza da voz",
                      opcional=True))

    # Remotion (projeto base) e HyperFrames (CLI)
    rem = amb / "remotion"
    itens.append(item("projeto remotion", (rem / "node_modules" / "remotion").exists(), str(rem),
                      'python "<SCRIPTS>/preparar_remotion.py"', impede="composição final (legendas, motion, render)"))
    hf_local = (amb / "node" / "node_modules" / "hyperframes").exists()
    hf_glob = bool(achar("hyperframes"))
    itens.append(item("hyperframes cli", hf_local or hf_glob, "local" if hf_local else ("global" if hf_glob else "ausente"),
                      'python "<SCRIPTS>/preparar.py" --hyperframes', impede="peças prontas do registry (vinhetas, transições)"))

    # Plugins / skills do Claude Code
    plugs, skl = plugins_instalados(), skills_locais()
    for nome, impede in (("remotion", "skills de boas práticas do Remotion"), ("hyperframes", "skills do HyperFrames e registry")):
        achou = nome in plugs or any(nome in s for s in skl)
        itens.append(item(f"skills {nome}", achou, "detectado" if achou else
                          "não detectado por arquivo — confira a lista de skills da sessão (app desktop instala por outro caminho)",
                          "Se também não estiver na lista de skills: PERGUNTAR plugin ou download automático (fases/0-diagnostico.md)",
                          quem="perguntar", impede=impede, opcional=True))

    # Conector da ElevenLabs: vive na conta do Claude, nenhum arquivo local mostra se está ligado
    itens.append(item("conector elevenlabs", False, "o script não enxerga conectores: confira as ferramentas da sessão",
                      "Ferramentas da ElevenLabs (creative_generate_speech) na sessão = ligado. Se não: PEDIR para conectar "
                      "(fases/0-diagnostico.md)", quem="conferir", impede="narração por IA com cota grátis", opcional=True))

    # Chaves opcionais
    env = carregar_env()
    for k, uso in CHAVES.items():
        itens.append(item(k, bool(env.get(k)), uso, "Só se o usuário quiser o recurso: ensinar a criar a chave (doc oficial)",
                          quem="usuario", opcional=True))

    obrig = [i for i in itens if not i["ok"] and not i["opcional"]]
    return {"quando": time.strftime("%Y-%m-%d %H:%M:%S"), "sistema": SO, "trabalho": str(pasta_trabalho()),
            "pronto": not obrig, "faltando": [i["nome"] for i in obrig], "itens": itens}


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true", help="imprime só o JSON")
    ap.add_argument("--rapido", action="store_true", help="pula a importação dos pacotes Python")
    a = ap.parse_args()
    d = diagnosticar(a.rapido)
    scripts = str(Path(__file__).parent).replace("\\", "/")
    for i in d["itens"]:
        i["acao"] = i["acao"].replace("<SCRIPTS>", scripts)
    salvar_json(pasta_ambiente() / "diagnostico.json", d)
    if a.json:
        print(json.dumps(d, ensure_ascii=False, indent=1))
        return
    print(f"Sistema: {d['sistema']} | Pasta de trabalho: {d['trabalho']}\n")
    for i in d["itens"]:
        marca = "OK " if i["ok"] else ("-- " if i["opcional"] else "XX ")
        print(f"{marca} {i['nome']:<20} {i['detalhe']}")
        if not i["ok"]:
            print(f"      -> {i['acao']}  [{i['quem_resolve']}]" + (f"  impede: {i['impede']}" if i['impede'] else ""))
    print("\nPRONTO" if d["pronto"] else f"\nFALTANDO: {', '.join(d['faltando'])}")


if __name__ == "__main__":
    main()
