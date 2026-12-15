"""Prancha visual da marca para aprovação (fase 2): paleta, fontes e exemplo de legenda.

Uso: python rodar.py prancha_marca <marcas/cliente/brand.json> [--saida png]
Fontes: usa os arquivos em marcas/<cliente>/assets/fontes/ se existirem (nome do arquivo contendo o nome da fonte);
senão desenha com fonte do sistema e avisa.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import garantir_utf8, ler_json  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from folha_quadros import fonte as fonte_sistema  # noqa: E402


def hex_rgb(h: str):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def contraste(rgb):
    return (0, 0, 0) if (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) > 150 else (255, 255, 255)


def baixar_google_font(pasta: Path, nome: str, peso: int) -> None:
    """Baixa o TTF de uma Google Font para assets/fontes (só para a prancha; o Remotion carrega sozinho)."""
    import re
    import requests
    destino = pasta / "fontes" / f"{nome.replace(' ', '')}-{peso}.ttf"
    if destino.exists():
        return
    try:
        css = requests.get("https://fonts.googleapis.com/css2", params={"family": f"{nome}:wght@{peso}"},
                           headers={"User-Agent": "Mozilla/4.0"}, timeout=20).text  # UA antigo => links .ttf
        url = re.search(r"url\((https://[^)]+\.ttf)\)", css)
        if url:
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(requests.get(url.group(1), timeout=30).content)
    except Exception as e:
        print(f"AVISO: não baixei {nome}: {e}")


def converter_web_fonts(pasta: Path) -> None:
    """Sites costumam servir .woff/.woff2: o Pillow só lê TTF/OTF. Gera um .ttf ao lado (fontTools + brotli)."""
    for f in list(pasta.glob("**/*.woff2")) + list(pasta.glob("**/*.woff")):
        ttf = f.with_suffix(".ttf")
        if ttf.exists():
            continue
        try:
            from fontTools.ttLib import TTFont
            t = TTFont(str(f))
            t.flavor = None
            t.save(str(ttf))
        except Exception as e:
            print(f"AVISO: não converti {f.name} para TTF: {e}")


def carregar_fonte(pasta: Path, nome: str, tam: int, peso: int | None = None):
    alvo = nome.lower().replace(" ", "")
    for f in list(pasta.glob("**/*.ttf")) + list(pasta.glob("**/*.otf")):
        if alvo in f.stem.lower().replace(" ", "").replace("-", ""):
            fnt = ImageFont.truetype(str(f), tam)
            if peso:
                try:  # fonte variável: aplica o peso do brand.json
                    fnt.set_variation_by_axes([peso])
                except Exception:
                    pass
            return fnt, True
    return fonte_sistema(tam), False


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("brand")
    ap.add_argument("--saida")
    a = ap.parse_args()
    bpath = Path(a.brand)
    b = ler_json(bpath)
    cores = b.get("cores", {})
    fontes = b.get("fontes", {})
    assets = bpath.parent / "assets"
    converter_web_fonts(assets)
    for f in fontes.values():
        if isinstance(f, dict) and f.get("origem", "google") == "google" and f.get("familia"):
            baixar_google_font(assets, f["familia"], int(f.get("peso", 400)))
    W, H = 1400, 900
    img = Image.new("RGB", (W, H), hex_rgb(cores.get("fundo", "#111111")))
    d = ImageDraw.Draw(img)
    rot = fonte_sistema(20)
    d.text((40, 24), f"Marca: {b.get('nome', bpath.parent.name)}", font=fonte_sistema(34), fill=hex_rgb(cores.get("texto", "#ffffff")))
    x = 40
    for nome, h in cores.items():
        if not isinstance(h, str) or not h.startswith("#"):
            continue
        rgb = hex_rgb(h)
        d.rectangle([x, 90, x + 150, 240], fill=rgb, outline=(128, 128, 128))
        d.text((x + 8, 186), f"{nome}\n{h}", font=rot, fill=contraste(rgb))
        x += 165
    y = 280
    avisos = []
    for papel in ("titulo", "texto", "legenda"):
        f = fontes.get(papel)
        if not f:
            continue
        nome = f["familia"] if isinstance(f, dict) else f
        fnt, achou = carregar_fonte(assets, nome, 64 if papel == "titulo" else 40, f.get("peso") if isinstance(f, dict) else None)
        if not achou:
            avisos.append(f"fonte '{nome}' não encontrada em assets/fontes (desenhada com fonte do sistema)")
        d.text((40, y), f"{papel}: {nome}", font=rot, fill=hex_rgb(cores.get("texto", "#ffffff")))
        d.text((40, y + 28), "Edição com a cara da marca 123", font=fnt, fill=hex_rgb(cores.get("texto", "#ffffff")))
        y += 120
    leg = b.get("legenda", {})
    f_leg = fontes.get("legenda") or fontes.get("titulo") or ""
    fnt, _ = carregar_fonte(assets, f_leg.get("familia", "") if isinstance(f_leg, dict) else f_leg, 56,
                            f_leg.get("peso") if isinstance(f_leg, dict) else None)
    caixa = [40, y + 20, 900, y + 120]
    if leg.get("fundo"):
        d.rounded_rectangle(caixa, 18, fill=hex_rgb(leg["fundo"]))
    d.text((70, y + 40), "ESSA É A", font=fnt, fill=hex_rgb(leg.get("cor", cores.get("texto", "#ffffff"))))
    x_dest = 70 + d.textlength("ESSA É A ", font=fnt)
    if leg.get("destaque_fundo"):  # tarja atrás da palavra-chave
        w_dest = d.textlength("LEGENDA", font=fnt)
        d.rounded_rectangle([x_dest - 14, y + 34, x_dest + w_dest + 14, y + 110], 16, fill=hex_rgb(leg["destaque_fundo"]))
    d.text((x_dest, y + 40), "LEGENDA", font=fnt, fill=hex_rgb(leg.get("destaque", cores.get("destaque", "#ffcc00"))))
    logo = next((p for p in assets.glob("logo*.png")), None)
    if logo:
        lg = Image.open(logo).convert("RGBA")
        lg.thumbnail((300, 300))
        img.paste(lg, (W - lg.width - 40, H - lg.height - 40), lg)
    if avisos:
        d.text((40, H - 40), " · ".join(avisos)[:160], font=fonte_sistema(16), fill=(255, 120, 120))
    saida = Path(a.saida) if a.saida else bpath.parent / "prancha.png"
    img.save(saida)
    print(f"OK: {saida}")
    for av in avisos:
        print("AVISO:", av)


if __name__ == "__main__":
    main()
