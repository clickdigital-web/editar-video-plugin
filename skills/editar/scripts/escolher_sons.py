"""Escolha de trilha e efeitos pelo usuário (fase 6, todo vídeo, antes do render).

Uso:
  python rodar.py escolher_sons vid-N
      -> lê vid-N/trabalho/sons/candidatos.json e gera vid-N/trabalho/sons/escolha.html (abra no painel do navegador)
  python rodar.py escolher_sons vid-N --registrar "Trilha 2, Whoosh B, Pop A"
      -> grava trabalho/sons/escolha.json e anota em creditos.md, projeto.md e no padrao.md do cliente

candidatos.json (escrito pelo Claude a partir das fontes da fase 6):
{"trilhas": [{"arquivo": "trabalho/musica/a.mp3", "nome": "...", "licenca": "...", "origem": "...", "autor": "...",
              "inicioFonte": 2.4, "bpm": 118}],
 "efeitos": [{"categoria": "Whoosh", "arquivo": "trabalho/sons/whoosh.mp3", "nome": "...", "licenca": "...",
              "origem": "...", "autor": "..."}]}
"licenca" é informativa: aparece na página e em creditos.md; sem ela o item entra com um aviso.
Rótulos: "Trilha 1..N"; efeitos "<Categoria> A/B/C" por categoria, na ordem do arquivo.
Histórico do cliente: <cliente>/marca/padrao.md, seção "## Áudio", linhas "- Usados: a.mp3, b.mp3" e "- Não quer: c.mp3".
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import shutil
import string
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import garantir_utf8, info_midia, ler_json, rodar, salvar_json  # noqa: E402

DUR_PREVIA = 15.0
VOLUME_SOB_FALA = 0.08
DUR_TRILHA_PURA = 30.0
SEM_LICENCA = "Licença não informada: confira antes de publicar"


def ler_candidatos(vid: Path) -> dict:
    vid = Path(vid)
    dados = ler_json(vid / "trabalho" / "sons" / "candidatos.json")
    trilhas, efeitos = list(dados.get("trilhas", [])), list(dados.get("efeitos", []))
    for item in trilhas + efeitos:
        nome = item.get("nome") or item.get("arquivo")
        if not item.get("arquivo") or not (vid / item["arquivo"]).exists():
            raise ValueError(f"Arquivo não encontrado para {nome!r}: {item.get('arquivo')}")
        if not str(item.get("licenca", "")).strip():
            item["licenca"] = SEM_LICENCA  # avisa na página e nos créditos, não bloqueia (regra 4)
    for i, t in enumerate(trilhas, 1):
        t["rotulo"] = f"Trilha {i}"
    contagem: dict[str, int] = {}
    nomes_cat: dict[str, str] = {}  # "POP"/"Pop" e "Transição"/"Transicao" viram a mesma categoria
    for e in efeitos:
        cat = str(e.get("categoria") or "Efeito").strip()
        cat = nomes_cat.setdefault(_norm(cat), cat)
        e["categoria"] = cat
        n = contagem.get(cat, 0)
        contagem[cat] = n + 1
        e["rotulo"] = f"{cat} {string.ascii_uppercase[n]}"
    return {"trilhas": trilhas, "efeitos": efeitos, "volumeSobFala": float(dados.get("volumeSobFala", VOLUME_SOB_FALA))}


def _secao_audio(texto: str) -> list[str]:
    linhas, dentro = [], False
    for linha in texto.splitlines():
        if linha.startswith("## "):
            dentro = _norm(linha[3:]) == "audio"
            continue
        if dentro:
            linhas.append(linha)
    return linhas


def _lista(valor: str) -> set[str]:
    return {Path(x.strip().strip("`")).name.lower() for x in valor.split(",") if x.strip().strip("`")}


def historico(padrao_md: Path) -> dict:
    h = {"usados": set(), "vetados": set()}
    if not Path(padrao_md).exists():
        return h
    for linha in _secao_audio(Path(padrao_md).read_text(encoding="utf-8-sig")):
        chave, _, valor = linha.partition(":")
        chave = _norm(chave).lstrip("- ").strip()
        if chave == "usados":
            h["usados"] |= _lista(valor)
        elif chave == "nao quer":
            h["vetados"] |= _lista(valor)
    return h


def _padrao_do_cliente(vid: Path) -> Path:
    return Path(vid).resolve().parent / "marca" / "padrao.md"


def _inicio_fala(cortado: Path) -> float:
    pal = cortado.with_name(f"{cortado.stem}.palavras.json")
    if pal.exists():
        palavras = json.loads(pal.read_text(encoding="utf-8-sig"))
        if palavras:
            return max(0.0, float(palavras[0]["inicio"]) - 0.2)
    return 0.0


def previa_sob_fala(cortado: Path, trilha: Path, inicio_fonte: float, saida: Path,
                    dur: float = DUR_PREVIA, volume: float = VOLUME_SOB_FALA) -> Path:
    """Trecho da fala real com a trilha no volume que ela terá sob a fala (encurta se o vídeo for mais curto)."""
    ini = _inicio_fala(Path(cortado))
    dur = max(1.0, min(dur, info_midia(cortado)["duracao"] - ini))
    saida = Path(saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    rodar(["ffmpeg", "-y", "-v", "error", "-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", str(cortado),
           "-ss", f"{float(inicio_fonte or 0):.3f}", "-i", str(trilha), "-filter_complex",
           f"[1:a]volume={volume}[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[s]", "-map", "[s]",
           "-c:a", "libmp3lame", "-b:a", "160k", str(saida)], timeout=600)
    return saida


def _trecho(arquivo: Path, inicio: float, dur: float, saida: Path) -> Path:
    rodar(["ffmpeg", "-y", "-v", "error", "-ss", f"{inicio:.3f}", "-t", f"{dur:.3f}", "-i", str(arquivo),
           "-vn", "-c:a", "libmp3lame", "-b:a", "160k", str(saida)], timeout=600)
    return saida


def _selo(arquivo: str, hist: dict) -> str:
    nome = Path(arquivo).name.lower()
    if nome in hist["vetados"]:
        return '<span class="selo veto">o cliente não quer</span>'
    if nome in hist["usados"]:
        return '<span class="selo usado">usado antes</span>'
    return ""


def _ordenar(itens: list[dict], hist: dict) -> list[dict]:
    return sorted(itens, key=lambda i: Path(i["arquivo"]).name.lower() in hist["vetados"])


def _meta(item: dict) -> str:
    partes = [item.get("autor"), item.get("licenca")]
    if item.get("bpm"):
        partes.insert(0, f"{item['bpm']} BPM")
    return html.escape(" · ".join(str(p) for p in partes if p))


def gerar_pagina(vid: Path) -> Path:
    vid = Path(vid).resolve()
    cand = ler_candidatos(vid)
    hist = historico(_padrao_do_cliente(vid))
    sons = vid / "trabalho" / "sons"
    pasta = sons / "escolha"
    if pasta.exists():
        shutil.rmtree(pasta)
    pasta.mkdir(parents=True)
    cortado = vid / "trabalho" / "cortado.mp4"
    tem_fala = cortado.exists() and info_midia(cortado)["tem_audio"]

    blocos_trilha = []
    for t in _ordenar(cand["trilhas"], hist):
        n = t["rotulo"].split()[-1]
        fonte = vid / t["arquivo"]
        ini = float(t.get("inicioFonte") or 0)
        pura = _trecho(fonte, ini, DUR_TRILHA_PURA, pasta / f"trilha-{n}-pura.mp3")
        sob = (previa_sob_fala(cortado, fonte, ini, pasta / f"trilha-{n}-sob-fala.mp3", volume=cand["volumeSobFala"])
               if tem_fala else None)
        player_sob = (f'<span>Sob a fala</span><audio controls preload="none" src="escolha/{sob.name}"></audio>'
                      if sob else "")
        veto = " vetado" if Path(t["arquivo"]).name.lower() in hist["vetados"] else ""
        blocos_trilha.append(f"""
      <label class="opcao{veto}">
        <input type="radio" name="trilha" value="{html.escape(t['rotulo'])}">
        <div class="corpo">
          <div class="topo"><b>{html.escape(t['rotulo'])}</b> {_selo(t['arquivo'], hist)}</div>
          <div class="nome">{html.escape(str(t.get('nome') or Path(t['arquivo']).stem))}</div>
          <div class="meta">{_meta(t)}</div>
          <div class="players">
            <span>Pura</span><audio controls preload="none" src="escolha/{pura.name}"></audio>
            {player_sob}
          </div>
        </div>
      </label>""")

    categorias: dict[str, list[dict]] = {}
    for e in cand["efeitos"]:
        categorias.setdefault(e["categoria"], []).append(e)
    blocos_efeitos = []
    for cat, itens in categorias.items():
        grupo = html.escape(cat)
        opcoes = []
        for e in _ordenar(itens, hist):
            copia = pasta / f"efeito-{re.sub(r'[^a-z0-9]+', '-', e['rotulo'].lower()).strip('-')}{Path(e['arquivo']).suffix}"
            shutil.copy2(vid / e["arquivo"], copia)
            veto = " vetado" if Path(e["arquivo"]).name.lower() in hist["vetados"] else ""
            opcoes.append(f"""
        <label class="opcao{veto}">
          <input type="radio" name="ef-{grupo}" value="{html.escape(e['rotulo'])}">
          <div class="corpo">
            <div class="topo"><b>{html.escape(e['rotulo'])}</b> {_selo(e['arquivo'], hist)}</div>
            <div class="nome">{html.escape(str(e.get('nome') or Path(e['arquivo']).stem))}</div>
            <div class="meta">{_meta(e)}</div>
            <audio controls preload="none" src="escolha/{copia.name}"></audio>
          </div>
        </label>""")
        blocos_efeitos.append(f"""
      <h3>{grupo}</h3>
      <div class="grade">{''.join(opcoes)}
        <label class="opcao nenhum"><input type="radio" name="ef-{grupo}" value="" checked>
          <div class="corpo"><b>Nenhum</b></div></label>
      </div>""")

    pagina = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Escolha os sons — {html.escape(vid.parent.name)} / {html.escape(vid.name)}</title>
<style>
  :root {{ --fundo:#f6f5f2; --cartao:#fff; --texto:#1d1d1b; --suave:#6b6a66; --linha:#e3e1db; --acento:#1f6feb; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font:15px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif; background:var(--fundo);
         color:var(--texto); padding:32px 24px 120px; }}
  main {{ max-width:980px; margin:0 auto; }}
  h1 {{ font-size:24px; margin:0 0 4px; }} h2 {{ font-size:18px; margin:36px 0 12px; }}
  h3 {{ font-size:15px; margin:22px 0 8px; color:var(--suave); font-weight:600; }}
  p.dica {{ color:var(--suave); margin:0 0 8px; }}
  .grade {{ display:grid; grid-template-columns:repeat(auto-fill, minmax(290px, 1fr)); gap:12px; }}
  .opcao {{ display:flex; gap:12px; background:var(--cartao); border:1px solid var(--linha); border-radius:10px;
           padding:14px; cursor:pointer; transition:border-color .15s, box-shadow .15s; }}
  .opcao:has(input:checked) {{ border-color:var(--acento); box-shadow:0 0 0 2px color-mix(in srgb, var(--acento) 25%, transparent); }}
  .opcao input {{ margin-top:4px; accent-color:var(--acento); }}
  .corpo {{ flex:1; min-width:0; }} .topo {{ display:flex; gap:8px; align-items:center; }}
  .nome {{ margin-top:2px; }} .meta {{ color:var(--suave); font-size:13px; margin:2px 0 8px; }}
  .players {{ display:grid; grid-template-columns:auto 1fr; gap:6px 8px; align-items:center; font-size:13px; color:var(--suave); }}
  audio {{ width:100%; height:34px; }}
  .selo {{ font-size:12px; padding:1px 8px; border-radius:99px; }}
  .usado {{ background:#e6f4ea; color:#1e6b34; }} .veto {{ background:#fde8e8; color:#9b1c1c; }}
  .vetado {{ opacity:.5; }} .nenhum {{ align-items:center; color:var(--suave); }}
  footer {{ position:fixed; left:0; right:0; bottom:0; background:var(--cartao); border-top:1px solid var(--linha);
           padding:14px 24px; display:flex; gap:12px; align-items:center; justify-content:center; }}
  #resumo {{ font-weight:600; }}
  button {{ font:inherit; padding:8px 16px; border-radius:8px; border:0; background:var(--acento); color:#fff; cursor:pointer; }}
</style></head>
<body><main>
  <h1>Escolha os sons do vídeo</h1>
  <p class="dica">Ouça cada trilha pura e “sob a fala” (no volume em que ela vai ficar). Marque uma trilha e um efeito de
  cada tipo, copie o resumo e mande no chat.</p>
  <h2>Trilha</h2>
  <div class="grade">{''.join(blocos_trilha)}
    <label class="opcao nenhum"><input type="radio" name="trilha" value="Sem trilha"><div class="corpo"><b>Sem trilha</b></div></label>
  </div>
  <h2>Efeitos</h2>{''.join(blocos_efeitos)}
</main>
<footer><span id="resumo">Escolha uma trilha</span><button id="copiar" type="button">Copiar</button></footer>
<script>
  const resumo = document.getElementById('resumo');
  function atualizar() {{
    const marcados = [...document.querySelectorAll('input[type=radio]:checked')].map(i => i.value).filter(Boolean);
    const trilha = document.querySelector('input[name=trilha]:checked');
    resumo.textContent = trilha ? marcados.join(', ') : 'Escolha uma trilha (ou Sem trilha)';
    document.getElementById('copiar').disabled = !trilha;
  }}
  document.addEventListener('change', atualizar);
  document.addEventListener('play', e => document.querySelectorAll('audio').forEach(a => a !== e.target && a.pause()), true);
  document.getElementById('copiar').onclick = async () => {{
    await navigator.clipboard.writeText(resumo.textContent);
    document.getElementById('copiar').textContent = 'Copiado';
    setTimeout(() => document.getElementById('copiar').textContent = 'Copiar', 1500);
  }};
  atualizar();
</script>
</body></html>
"""
    destino = sons / "escolha.html"
    destino.write_text(pagina, encoding="utf-8")
    return destino


SEM_TRILHA = {"sem trilha", "nenhuma trilha", "sem musica", "nenhuma musica"}


def _norm(texto: str) -> str:
    sem_acento = "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", sem_acento).strip().lower()


def interpretar(texto: str, candidatos: dict) -> dict:
    """"Trilha 2, Whoosh B e Pop A" -> {"trilha": item | None, "efeitos": {categoria: item}}. Maiúsculas, acentos e
    espaços não importam; casa os rótulos conhecidos (o mais longo primeiro), então "Whoosh E" não vira "Whoosh" + "e".
    Rótulo desconhecido, dois do mesmo tipo ou trilha não escolhida -> ValueError com os rótulos válidos."""
    itens = candidatos["trilhas"] + candidatos["efeitos"]
    rotulos = {_norm(i["rotulo"]): i for i in itens}
    for sem in SEM_TRILHA:
        rotulos[sem] = None
    juntos = {r.replace(" ", ""): r for r in rotulos}
    validos = ", ".join([i["rotulo"] for i in itens] + ["Sem trilha"])
    escolha: dict = {"trilha": None, "efeitos": {}}
    viu_trilha = False
    palavras = re.sub(r"[,;+]", " , ", _norm(texto)).replace(".", " ").split()
    i = 0
    while i < len(palavras):
        if palavras[i] in (",", "e"):
            i += 1
            continue
        for k in (3, 2, 1):
            trecho = palavras[i:i + k]
            if "," in trecho:
                continue
            chave = juntos.get("".join(trecho))  # "trilha 2", "trilha2" e "trilha  2" valem igual
            if chave is not None:
                break
        else:
            raise ValueError(f"Não reconheci {palavras[i]!r}. Rótulos válidos: {validos}")
        i += len(trecho)
        item = rotulos[chave]
        if item is None or item in candidatos["trilhas"]:
            if viu_trilha:
                raise ValueError(f"Escolha só uma trilha. Rótulos válidos: {validos}")
            viu_trilha, escolha["trilha"] = True, item
        else:
            cat = item["categoria"]
            if cat in escolha["efeitos"]:
                raise ValueError(f"Escolha um só efeito de {cat}. Rótulos válidos: {validos}")
            escolha["efeitos"][cat] = item
    if candidatos["trilhas"] and not viu_trilha:
        raise ValueError(f"Faltou a trilha: escolha uma ou diga \"Sem trilha\". Rótulos válidos: {validos}")
    return escolha


def conferir_escolha(vid: Path, plano: dict) -> str | None:
    """Antes do render final: com sons ou música no plano, a escolha do usuário tem de existir e ser mais nova
    que os candidatos. Devolve a mensagem de erro, ou None se está tudo certo."""
    if not (plano.get("musica") or plano.get("sons")):
        return None
    sons = Path(vid) / "trabalho" / "sons"
    escolha, cand = sons / "escolha.json", sons / "candidatos.json"
    if not escolha.exists():
        return ("O usuário ainda não escolheu trilha e efeitos: rode escolher_sons (fase 6) e registre a escolha "
                "antes do render final.")
    if cand.exists() and cand.stat().st_mtime > escolha.stat().st_mtime:
        return "Os candidatos mudaram depois da escolha: rode escolher_sons de novo e registre a nova escolha."
    return None


def _linha_credito(tipo: str, item: dict) -> str:
    nome = Path(item["arquivo"]).name
    autor = f" por {item['autor']}" if item.get("autor") else ""
    origem = f" — {item['origem']}" if item.get("origem") else ""
    return f"- {tipo} `{nome}`: \"{item.get('nome') or nome}\"{autor} — {item['licenca']}{origem}\n"


def _anotar_creditos(vid: Path, escolhidos: list[tuple[str, dict]]) -> None:
    arq = vid / "creditos.md"
    texto = arq.read_text(encoding="utf-8-sig") if arq.exists() else "# Créditos e licenças\n\n"
    for tipo, item in escolhidos:
        if f"`{Path(item['arquivo']).name}`" not in texto:
            texto += _linha_credito(tipo, item)
    arq.write_text(texto, encoding="utf-8", newline="\n")


def _anotar_usados(padrao: Path, nomes: list[str]) -> None:
    if not nomes:
        return
    if not padrao.exists():
        print(f"Aviso: {padrao} não existe; a escolha não entrou no histórico do cliente (regra 9: crie o padrao.md).")
        return
    linhas = padrao.read_text(encoding="utf-8-sig").splitlines()
    ini = next((i for i, l in enumerate(linhas) if l.startswith("## ") and _norm(l[3:]) == "audio"), None)
    if ini is None:
        linhas += ["", "## Áudio", f"- Usados: {', '.join(nomes)}"]
    else:
        fim = next((i for i in range(ini + 1, len(linhas)) if linhas[i].startswith("## ")), len(linhas))
        pos = next((i for i in range(ini + 1, fim) if re.match(r"^\s*-\s*Usados:", linhas[i], re.I)), None)
        if pos is None:
            ultimo = max((i for i in range(ini + 1, fim) if linhas[i].strip()), default=ini)
            linhas.insert(ultimo + 1, f"- Usados: {', '.join(nomes)}")
        else:
            atuais = [x.strip() for x in linhas[pos].split(":", 1)[1].split(",") if x.strip()]
            novos = [n for n in nomes if n.lower() not in {a.lower() for a in atuais}]
            linhas[pos] = f"- Usados: {', '.join(atuais + novos)}"
    padrao.write_text("\n".join(linhas) + "\n", encoding="utf-8", newline="\n")


def registrar(vid: Path, texto: str) -> dict:
    vid = Path(vid).resolve()
    cand = ler_candidatos(vid)
    esc = interpretar(texto, cand)
    hoje = dt.date.today().isoformat()
    dados = {"trilha": esc["trilha"], "efeitos": esc["efeitos"], "texto": texto.strip(), "data": hoje}
    salvar_json(vid / "trabalho" / "sons" / "escolha.json", dados)
    escolhidos = ([("Trilha", esc["trilha"])] if esc["trilha"] else []) + [("Som", e) for e in esc["efeitos"].values()]
    _anotar_creditos(vid, escolhidos)
    projeto = vid / "projeto.md"
    anterior = projeto.read_text(encoding="utf-8-sig") if projeto.exists() else f"# {vid.name}\n"
    projeto.write_text(anterior.rstrip("\n") + f"\n- {hoje} — sons escolhidos: {texto.strip()}\n",
                       encoding="utf-8", newline="\n")
    _anotar_usados(_padrao_do_cliente(vid), [Path(i["arquivo"]).name for _, i in escolhidos])
    return dados


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vid")
    ap.add_argument("--registrar", metavar="ESCOLHA")
    a = ap.parse_args()
    if a.registrar is not None:
        print(json.dumps(registrar(Path(a.vid), a.registrar), ensure_ascii=False, indent=1))
        return
    print(f"OK: {gerar_pagina(Path(a.vid))}")


if __name__ == "__main__":
    main()
