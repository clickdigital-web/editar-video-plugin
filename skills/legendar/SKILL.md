---
name: legendar
description: Coloca legendas animadas na marca do cliente num vídeo (sem refazer corte, motion ou áudio) e gera também o .srt. Use quando o usuário pedir só para legendar, colocar legenda, trocar o estilo da legenda ou gerar o arquivo de legenda de um vídeo.
argument-hint: "[vídeo ou pasta vid-N] [cliente]"
---

# /legendar — só legendas

**Antes de tudo, leia `${CLAUDE_SKILL_DIR}/../editar/regras.md`.** Os guias, scripts e modelos ficam em `${CLAUDE_SKILL_DIR}/../editar/` — nos guias, onde estiver `${CLAUDE_SKILL_DIR}`, use essa pasta.

1. **Base:** fase 0 e a base do cliente (`regras.md`). A legenda segue `<cliente>/marca/brand.json > legenda` e o `padrao.md`. Sem kit da marca: ofereça `/editar-video:marca` (criar ou importar) ou, se o usuário quiser seguir sem, um estilo neutro legível — e avise.
2. **Vídeo:** use `<cliente>/vid-N/` (crie se preciso, com o arquivo em `bruto/`). Se já houver `trabalho/cortado.mp4`, legende ele; senão o vídeo é usado como está — **não corte** sem o usuário pedir (para isso existe `/editar-video:cortar`).
3. **Transcrição:** `transcrever` (guia `fases/4-corte.md`, passo 1). Sem corte, copie o vídeo para `trabalho/cortado.mp4` (a legenda não mexe no áudio: se o `conferir` avisar "voz sem tratamento", ignore; se já existir `cortado.sem-tratamento.mp4` de outro vídeo, apague-o junto com `trabalho/audio/`) e `trabalho/transcricao/<nome>.palavras.json` para `trabalho/cortado.palavras.json` (mesmo formato) — é onde o render procura os tempos. Revise nomes próprios e termos do cliente na transcrição antes de seguir.
4. **Legenda:** `edicao.json` só com `"legenda": true` (sem elementos), seguindo a seção de legendas de `fases/5-motion.md` — `legendaDestaques` para palavras-chave, `legendaRemover` para o que não deve aparecer. Legenda centralizada, fora do rosto e da área da interface do Reels.
5. **Prévia e conferência:** `renderizar <cliente>/vid-N --preview` + `folha_quadros`, conforme `fases/7-render.md`. Ajustes de legenda depois disso renderizam só os blocos das frases mudadas (render em blocos com cache). Mostre ao usuário e ajuste até aprovar.
6. **Exportação:** `fases/8-exportacao.md` passos 1 e 2 (vídeo final + `final.srt`). Correções de estilo aprovadas vão para o `padrao.md` do cliente (regra 9).
