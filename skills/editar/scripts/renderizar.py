"""Monta as props e renderiza a composição "Edicao" no Remotion (fases 5–7).

Uso: python rodar.py renderizar <cliente>/vid-N [--marca <cliente>/marca] [--preview] [--completo] [--bloco 2] [--estudio]
(--marca padrão: a pasta marca/ ao lado do vídeo. Efeitos do cliente em <marca>/efeitos/ são copiados para src/efeitos/ a cada render.)

Lê:
  vid-N/trabalho/cortado.mp4 (+ cortado.palavras.json)     — saída do cortar.py
  vid-N/trabalho/edicao.json                                — plano de motion/sons/música escrito pelo Claude:
     {"legenda": true,
      "elementos": [{"tipo":"titulo","inicio":0.2,"duracao":2.5,"texto":"...","subtexto":"..."},
                    {"tipo":"zoom","inicio":5,"duracao":1.5,"intensidade":1.12},
                    {"tipo":"insert","inicio":8,"duracao":2,"arquivo":"trabalho/broll/x.mp4","inicioFonte":3},
                    {"tipo":"custom","componente":"GlitchTexto","inicio":..,"duracao":..,"props":{...}}],
      "sons": [{"arquivo":"trabalho/sons/whoosh.mp3","inicio":4.9,"volume":0.7},
               {"arquivo":"remotion-sfx:whoosh","inicio":2.0}],
      "musica": {"arquivo":"trabalho/musica/x.mp3","volume":0.35,"volumeSobFala":0.08,"inicioFonte":0},
      "duracaoExtra": 2.4,              # segundos depois do fim do vídeo (encerramento só com música, sem sobra de gravação)
      "legendaDestaques": [1, 6, 17],   # índices (em cortado.palavras.json) das palavras-chave da legenda
      "legendaRemover": [31]}           # índices de palavras que não aparecem na legenda (o áudio não muda)
  <cliente>/marca/brand.json (+ assets/)
Caminhos de arquivos são relativos a vid-N (ou à marca, para assets/). São copiados para public/ do projeto Remotion.
Saída: vid-N/trabalho/render.mp4 (ou render_preview.mp4). --estudio abre o Remotion Studio para ajuste visual.

Render em blocos com cache (blocos.py): o vídeo é renderizado em blocos de --bloco segundos guardados em
trabalho/blocos/ (ou blocos_preview/). Num ajuste, só os blocos afetados são renderizados de novo; o resto é
reaproveitado e tudo é juntado sem recodificar. O áudio sai inteiro, à parte, e só é refeito quando muda.
--completo ignora o cache e renderiza todos os blocos.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import garantir_utf8, info_midia, ler_json, pasta_ambiente, salvar_json, sistema  # noqa: E402
import blocos  # noqa: E402
from escolher_sons import conferir_escolha  # noqa: E402

SFX_CDN = "https://remotion.media/{}.wav"  # nomes em kebab-case: https://www.remotion.dev/docs/sfx/ (ex.: whoosh, page-turn)


def copiar(origem: Path, public: Path, prefixo: str) -> str:
    destino = public / prefixo / origem.name
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.stat().st_mtime < origem.stat().st_mtime or destino.stat().st_size != origem.stat().st_size:
        shutil.copy2(origem, destino)
    return f"{prefixo}/{origem.name}"


def fala(palavras: list[dict], juntar=0.6) -> list[list[float]]:
    out = []
    for w in palavras:
        if out and w["inicio"] - out[-1][1] <= juntar:
            out[-1][1] = w["fim"]
        else:
            out.append([w["inicio"], w["fim"]])
    return [[round(a, 2), round(b, 2)] for a, b in out]


def sincronizar_efeitos(proj: Path, marca_dir: Path) -> None:
    """src/efeitos/ passa a ter só os efeitos do cliente deste render (de <marca>/efeitos/), ou o índice vazio do modelo."""
    import shutil
    efe = proj / "src" / "efeitos"
    if efe.exists():
        shutil.rmtree(efe)
    do_cliente = marca_dir / "efeitos"
    if (do_cliente / "index.ts").exists():
        shutil.copytree(do_cliente, efe)
        print(f"Efeitos do cliente: {', '.join(sorted(f.stem for f in do_cliente.glob('*.ts*') if f.stem != 'index'))}")
    else:
        efe.mkdir(parents=True)
        shutil.copy2(Path(__file__).resolve().parent.parent / "modelos" / "remotion" / "src" / "efeitos" / "index.ts", efe / "index.ts")


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    ap.add_argument("--marca", help="pasta da marca (padrão: <cliente>/marca ao lado do vídeo)")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--estudio", action="store_true")
    ap.add_argument("--completo", action="store_true", help="ignora o cache de blocos e renderiza tudo")
    ap.add_argument("--bloco", type=float, default=2.0, help="tamanho do bloco em segundos (padrão 2)")
    a = ap.parse_args()
    vid = Path(a.vid).resolve()
    marca_dir = Path(a.marca).resolve() if a.marca else vid.parent / "marca"
    if not (marca_dir / "brand.json").exists():
        sys.exit(f"ERRO: não achei {marca_dir / 'brand.json'} (use --marca <cliente>/marca)")
    trab = vid / "trabalho"
    proj = pasta_ambiente() / "remotion"
    # garante projeto instalado e modelo sincronizado (rápido quando já existe)
    subprocess.run([sys.executable, str(Path(__file__).parent / "preparar_remotion.py")], check=True)
    sincronizar_efeitos(proj, marca_dir)
    public = proj / "public"
    prefixo = f"{vid.parent.name}/{vid.name}"  # cliente/vid-N: clientes diferentes não colidem em public/

    video = trab / "cortado.mp4"
    info = info_midia(video)
    plano = ler_json(trab / "edicao.json") if (trab / "edicao.json").exists() else {}
    if not a.preview and not a.estudio and (erro := conferir_escolha(vid, plano)):
        sys.exit(f"ERRO: {erro}")  # fase 6: sem render final sem a escolha de sons do usuário
    marca = ler_json(marca_dir / "brand.json")
    if marca.get("logo"):
        marca["logo"] = copiar(marca_dir / marca["logo"], public, f"{prefixo}/marca")
    for papel, f in (marca.get("fontes") or {}).items():
        if isinstance(f, dict) and f.get("origem") == "local" and f.get("arquivo"):
            f["arquivo"] = copiar(marca_dir / f["arquivo"], public, f"{prefixo}/marca")
    pal_arq = trab / "cortado.palavras.json"
    palavras = json.loads(pal_arq.read_text(encoding="utf-8-sig")) if pal_arq.exists() else []
    destaques = set(plano.get("legendaDestaques", []))
    remover = set(plano.get("legendaRemover", []))
    extra = float(plano.get("duracaoExtra", 0) or 0)

    elementos = []
    for e in plano.get("elementos", []):
        e = dict(e)
        if e.get("arquivo"):
            p = Path(e["arquivo"])
            e["arquivo"] = copiar(p if p.is_absolute() else vid / p, public, f"{prefixo}/midia")
        elementos.append(e)
    sons = []
    for s in plano.get("sons", []):
        s = dict(s)
        if s["arquivo"].startswith("remotion-sfx:"):
            s["arquivo"] = SFX_CDN.format(s["arquivo"].split(":", 1)[1])
            sons.append({**s, "remoto": True})
            continue
        p = Path(s["arquivo"])
        s["arquivo"] = copiar(p if p.is_absolute() else vid / p, public, f"{prefixo}/sons")
        sons.append(s)
    musica = plano.get("musica")
    if musica:
        p = Path(musica["arquivo"])
        musica = {"volume": 0.35, "volumeSobFala": 0.08, **musica,
                  "arquivo": copiar(p if p.is_absolute() else vid / p, public, f"{prefixo}/musica")}

    props = {
        "video": copiar(video, public, prefixo),
        "largura": info["largura"], "altura": info["altura"], "fps": round(info["fps"]) or 30,
        "duracaoSegundos": info["duracao"] + extra,
        "duracaoVideo": info["duracao"],
        "marca": marca,
        "palavras": [{"texto": w["palavra"], "inicioMs": round(w["inicio"] * 1000), "fimMs": round(w["fim"] * 1000),
                      **({"destaque": True} if i in destaques else {})}
                     for i, w in enumerate(palavras) if not w.get("evento") and i not in remover],
        "legendaAtiva": plano.get("legenda", True),
        "elementos": elementos, "sons": sons, "musica": musica,
        "falaIntervalos": fala(palavras),
    }
    props_arq = salvar_json(trab / "edicao.props.json", props)
    npx = "npx.cmd" if sistema() == "windows" else "npx"
    if a.estudio:
        print(f"Abrindo Remotion Studio (props: {props_arq}). Feche com Ctrl+C.")
        subprocess.run([npx, "remotion", "studio", f"--props={props_arq}"], cwd=proj)
        return
    saida = trab / ("render_preview.mp4" if a.preview else "render.mp4")
    blocos.renderizar(props_arq, props, proj, public, prefixo, video, saida, a.preview, a.completo, a.bloco)


if __name__ == "__main__":
    main()
