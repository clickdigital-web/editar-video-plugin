# Fase 1 — Briefing

## Estrutura
Crie ou use `vid-N/` na pasta de trabalho:
```
vid-N/
  bruto/         material original (nunca alterar)
  referencias/   vídeos/links de referência
  trabalho/      tudo que você gerar
  exportacao/    entregáveis
  projeto.md     memória do vídeo (modelo em ${CLAUDE_SKILL_DIR}/modelos/projeto.md)
```
Se o usuário passou arquivos em outro lugar, copie (não mova) para `bruto/`.

## Base do cliente (regra 9) — antes de qualquer pergunta
Leia `padrao-geral.md` (pasta de trabalho) e, se o cliente já tem pasta (`<cliente>/marca/`), `marca.md`, `brand.json` e `padrao.md`. O que estiver lá **não se pergunta de novo** (formato, CTA, estilo de legenda, efeitos aprovados): confirme em uma linha que vai seguir o padrão e pergunte só o que é novo neste vídeo. Anote no `projeto.md` (seção Base do cliente) o que existe e o que falta criar.

## Primeiro olhe, depois pergunte
1. `python "${CLAUDE_SKILL_DIR}/scripts/rodar.py" inventario vid-N/bruto` — duração, formato, áudio, silêncio.
2. `folha_quadros` de cada arquivo (n=8) para ver o conteúdo.
3. Classifique cada arquivo: **fala** (alguém falando — confirme depois na transcrição), **apoio** (b-roll, produto, ambiente) ou **música/áudio**. O vídeo é *fala*, *montagem* ou *misto*.

## Pergunte só o que o material não responde (uma por vez)
- Cliente/marca (se já há pastas de clientes, ofereça a lista). Cliente novo com kit de marca de outra pessoa (zip, pasta ou repositório)? Importe com `kit_marca importar` antes da fase 2.
- Plataforma e formato — padrão Reels 9:16 1080×1920 30fps.
- Duração alvo e objetivo (vender, ensinar, anunciar, engajar) — e qual a ação final (CTA).
- O que precisa ficar / sair.
- **Sem voz gravada** (motion, anúncio animado): vai ter narração por IA? Se sim, siga `narracao.md` no lugar da fase 4.
- Efeitos ou estilo desejados; referências (arquivos em `referencias/` ou links).

Registre tudo em `projeto.md` (seção Briefing) e siga para a fase 2.
