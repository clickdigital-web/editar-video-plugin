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

## Primeiro olhe, depois pergunte
1. `python "${CLAUDE_SKILL_DIR}/scripts/rodar.py" inventario vid-N/bruto` — duração, formato, áudio, silêncio.
2. `folha_quadros` de cada arquivo (n=8) para ver o conteúdo.
3. Classifique cada arquivo: **fala** (alguém falando — confirme depois na transcrição), **apoio** (b-roll, produto, ambiente) ou **música/áudio**. O vídeo é *fala*, *montagem* ou *misto*.

## Pergunte só o que o material não responde (uma por vez)
- Cliente/marca (se `marcas/` já tem, ofereça a lista).
- Plataforma e formato — padrão Reels 9:16 1080×1920 30fps.
- Duração alvo e objetivo (vender, ensinar, anunciar, engajar) — e qual a ação final (CTA).
- O que precisa ficar / sair.
- Efeitos ou estilo desejados; referências (arquivos em `referencias/` ou links).

Registre tudo em `projeto.md` (seção Briefing) e siga para a fase 2.
