"""Evita que os vídeos de um cliente saiam todos com a mesma cara (regra 10, fases 3, 6 e 8).

A identidade (cores, fontes, logo, CTA, "não fazer") se repete; o estilo de edição varia. Cada receita tem uma
seção "## Assinatura de estilo" (modelo em modelos/receita.md). Este script lê as dos vídeos anteriores.

Uso:
  python rodar.py variar_estilo <cliente> --atual vid-N
      histórico dos últimos vídeos + sugestões do que ainda não foi usado (rode ANTES de escrever a receita).
  python rodar.py variar_estilo <cliente> --atual vid-N --conferir
      compara a assinatura da receita de vid-N com as anteriores; sai com código 1 se estiver parecida demais.
Opções: --ultimos 3 (quantos vídeos anteriores olhar).

Parecida demais =
  - mesmo gancho OU mesma estrutura do vídeo anterior;
  - mesma trilha de algum dos últimos 3;
  - metade ou mais dos eixos iguais ao vídeo anterior, ou 70% ou mais iguais a algum dos últimos 3.
Repetir de propósito (o usuário pediu "igual ao último"): registre em projeto.md e siga sem --conferir.
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import garantir_utf8  # noqa: E402

EIXOS = ["gancho", "estrutura", "ritmo", "legenda", "transicoes", "efeitos", "broll", "trilha", "sons"]
LISTAS = {"transicoes", "efeitos", "sons"}  # comparadas por sobreposição
SINONIMOS = {"transicao": "transicoes", "b-roll": "broll", "musica": "trilha", "efeito": "efeitos", "som": "sons"}

CATALOGO = {
    "gancho": ["pergunta direta", "afirmação polêmica", "número ou estatística", "antes e depois",
               "resultado primeiro", "erro comum", "história pessoal", "lista (\"3 coisas\")", "encenação/POV",
               "texto gigante sem fala"],
    "estrutura": ["lista", "problema → solução", "tutorial passo a passo", "storytelling", "antes → depois",
                  "mito vs verdade", "pergunta e resposta", "bastidores"],
    "ritmo": ["calmo (plano 3–4 s)", "médio (plano 2–3 s)", "acelerado (plano 1–1,5 s)",
              "contraste (calmo → acelerado)"],
    "legenda": ["palavra a palavra com pop", "karaokê com destaque", "bloco de 2 linhas", "palavra-chave gigante",
                "mínima (só destaques)"],
    "transicoes": ["corte seco", "zoom punch", "whip pan", "glitch", "wipe na cor da marca", "match cut"],
    "broll": ["nenhum", "pontual", "intenso", "tela dividida"],
}


def _norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9>+/ -]", " ", t).split())


def _chave(k: str) -> str:
    k = _norm(k).replace(" ", "")
    return SINONIMOS.get(k, k)


def ler_assinatura(receita: Path) -> dict[str, str]:
    """Lê '- eixo: valor' da seção '## Assinatura de estilo'. Valores vazios ou '…' são ignorados."""
    if not receita.exists():
        return {}
    dentro, a = False, {}
    for linha in receita.read_text(encoding="utf-8-sig").splitlines():
        if linha.startswith("## "):
            dentro = _norm(linha[3:]).startswith("assinatura de estilo")
            continue
        if dentro and linha.lstrip().startswith("- ") and ":" in linha:
            k, _, v = linha.strip()[2:].partition(":")
            k, v = _chave(k), v.strip()
            if k in EIXOS and _norm(v) and v not in ("…", "..."):
                a[k] = v
    return a


def _base(v: str) -> str:
    """Nome sem detalhes entre parênteses: 'médio (plano 2,5 s)' == 'médio (plano 2 s)'."""
    return _norm(re.sub(r"\(.*?\)", " ", v))


def _itens(v: str) -> set[str]:
    return {_norm(x) for x in re.split(r"[,;+]", v) if _norm(x)}


def igual(eixo: str, a: str, b: str) -> bool:
    if eixo in LISTAS:
        x, y = _itens(a), _itens(b)
        return bool(x and y) and len(x & y) / len(x | y) >= 0.5
    return _base(a) == _base(b)


def numero_vid(p: Path) -> int:
    m = re.search(r"(\d+)$", p.name)
    return int(m.group(1)) if m else -1


def anteriores(cliente: Path, atual: str | None, ultimos: int) -> list[tuple[str, dict]]:
    vids = sorted((p for p in cliente.glob("vid-*") if p.is_dir()), key=numero_vid)
    if atual:
        n = numero_vid(Path(atual))
        vids = [v for v in vids if numero_vid(v) < n]
    return [(v.name, ler_assinatura(v / "receita.md")) for v in vids][-ultimos:][::-1]  # mais recente primeiro


def sugestoes(hist: list[tuple[str, dict]]) -> dict[str, list[str]]:
    s = {}
    for eixo, opcoes in CATALOGO.items():
        usados = [a[eixo] for _, a in hist if eixo in a]
        s[eixo] = [o for o in opcoes if not any(igual(eixo, o, u) or _base(o) in _norm(u) for u in usados)]
    return s


def conferir(atual: dict, hist: list[tuple[str, dict]]) -> list[str]:
    """Devolve os motivos de 'parecida demais' (lista vazia = variou o suficiente)."""
    motivos = []
    faltam = [e for e in EIXOS if e not in atual]
    if faltam:
        motivos.append(f"assinatura incompleta: falta {', '.join(faltam)}")
    for i, (nome, ant) in enumerate(hist):
        comuns = [e for e in EIXOS if e in atual and e in ant]
        iguais = [e for e in comuns if igual(e, atual[e], ant[e])]
        if i == 0:
            for e in ("gancho", "estrutura"):
                if e in iguais:
                    motivos.append(f"{e} igual ao {nome} ({ant[e]})")
        if "trilha" in iguais:
            motivos.append(f"trilha repetida do {nome} ({ant['trilha']})")
        if comuns:
            frac = len(iguais) / len(comuns)
            limite = 0.5 if i == 0 else 0.7
            if frac >= limite:
                motivos.append(f"{len(iguais)} de {len(comuns)} eixos iguais ao {nome}: {', '.join(iguais)}")
    return motivos


def tabela(hist: list[tuple[str, dict]], atual: dict | None = None) -> str:
    cols = ([("atual", atual)] if atual is not None else []) + hist
    linhas = ["| eixo | " + " | ".join(n for n, _ in cols) + " |", "|---|" + "---|" * len(cols)]
    for e in EIXOS:
        linhas.append(f"| {e} | " + " | ".join((a.get(e, "—")).replace("|", "/") for _, a in cols) + " |")
    return "\n".join(linhas)


def main():
    garantir_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("cliente")
    ap.add_argument("--atual", help="vid-N do vídeo em produção")
    ap.add_argument("--ultimos", type=int, default=3)
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args()
    cliente = Path(a.cliente)
    hist = anteriores(cliente, a.atual, a.ultimos)
    sem = [n for n, s in hist if not s]
    hist_ok = [(n, s) for n, s in hist if s]

    if not a.conferir:
        if not hist:
            print("Primeiro vídeo do cliente: sem histórico de estilo. Escolha livremente e preencha a assinatura.")
            return
        print(f"Últimos vídeos (mais recente primeiro):\n\n{tabela(hist)}\n")
        if sem:
            print(f"Sem assinatura: {', '.join(sem)}. Leia a receita.md deles e deduza os eixos antes de decidir.\n")
        print("Ainda não usados nos últimos vídeos (prefira estes):")
        for eixo, ops in sugestoes(hist_ok).items():
            print(f"- {eixo}: {', '.join(ops) if ops else '(todos usados: escolha o mais antigo)'}")
        print("- efeitos, trilha e sons: não repita os do vídeo anterior; trilha nunca igual aos últimos "
              f"{a.ultimos}. Repertório aprovado do cliente: padrao.md › Repertório.")
        return

    if not a.atual:
        ap.error("--conferir precisa de --atual vid-N")
    atual = ler_assinatura(cliente / Path(a.atual).name / "receita.md")
    if not atual:
        sys.exit(f"{a.atual}/receita.md sem '## Assinatura de estilo' preenchida (modelo em modelos/receita.md).")
    print(tabela(hist, atual) + "\n")
    motivos = conferir(atual, hist_ok)
    if sem:
        print(f"Aviso: {', '.join(sem)} sem assinatura; compare pela receita deles.")
    if motivos:
        print("PARECIDO_DEMAIS:\n" + "\n".join(f"- {m}" for m in motivos))
        print("Troque esses eixos (veja as sugestões sem --conferir) ou, se o usuário pediu para repetir, "
              "registre em projeto.md.")
        sys.exit(1)
    print("OK: estilo varia em relação aos vídeos anteriores.")


if __name__ == "__main__":
    main()
