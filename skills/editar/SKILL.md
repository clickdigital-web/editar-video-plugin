---
name: editar
description: Edita um vídeo completo (Reels, Shorts, TikTok, vídeos horizontais) a partir do material bruto com o fluxo da Click — ambiente automático, identidade visual do cliente, referências, corte por fala ou montagem, motion e legendas na marca com Remotion e HyperFrames, narração por IA (ElevenLabs ou Gemini), sons escolhidos pelo usuário, render, autoconferência e exportação. Use quando o usuário pedir para editar, montar, finalizar ou "deixar com a cara da marca" um vídeo, ou mencionar material bruto, Reels ou vídeo de cliente. Se o pedido for só legenda, só corte ou só a identidade/kit do cliente, use as skills legendar, cortar ou marca.
argument-hint: "[pasta do vídeo ou pedido, ex.: vid-2 cliente Padaria Sol]"
---

# /editar — fluxo completo de edição de vídeo

**Antes de tudo, leia `${CLAUDE_SKILL_DIR}/regras.md`** (organização por cliente, scripts, as 9 regras e a base do cliente). Elas valem em todas as fases.

Você conduz a edição inteira, em fases, sempre nesta ordem. Cada fase tem um guia em `${CLAUDE_SKILL_DIR}/fases/`: **leia o guia da fase ao entrar nela** (não antes). Os scripts ficam em `${CLAUDE_SKILL_DIR}/scripts/`.

| Fase | Guia | Resultado | Aprovação do usuário |
|---|---|---|---|
| 0 Diagnóstico | `0-diagnostico.md` | ambiente pronto | só p/ plugins e chaves |
| 1 Briefing | `1-briefing.md` | `vid-N/projeto.md` | — |
| 2 Identidade visual | `2-marca.md` | `<cliente>/marca/brand.json` + prancha + `marca.md` | **paleta e fontes** |
| 3 Referências | `3-referencias.md` | `vid-N/receita.md` (com Assinatura de estilo diferente dos últimos vídeos) + rascunho de `<cliente>/marca/padrao.md` | **receita e efeitos** |
| 4 Corte | `4-corte.md` | `trabalho/edl.json` → `cortado.mp4` com voz tratada | **plano de cortes** |
| 4 (sem voz gravada) Narração por IA | `narracao.md` | `trabalho/voz/` → `cortado.mp4` com a narração | **roteiro e voz** (ouvindo as opções) |
| 5 Motion e legendas | `5-motion.md` | `trabalho/edicao.json` | — (vê na prévia) |
| 6 Áudio | `6-audio.md` | escolha de sons + `creditos.md` | **trilha e efeitos** (ouvindo as opções) |
| 7 Render e conferência | `7-render.md` | `render.mp4` conferido | **prévia** |
| 8 Exportação | `8-exportacao.md` | `exportacao/final.mp4` + `padrao.md`/`padrao-geral.md` atualizados | — |

## Ao iniciar

1. Faça a "Base do cliente ao iniciar" de `regras.md` (diagnóstico, padrão geral, kit do cliente).
2. Descubra o vídeo: argumento do usuário, ou a pasta `<cliente>/vid-N/` mais recente com `bruto/` não vazio, ou crie `vid-N/` nova. Se existir `projeto.md`, retome.
3. Siga as fases.

## Pedidos parciais
Há skills próprias para eles — use-as em vez de rodar o fluxo inteiro:
- só identidade/kit do cliente (criar, atualizar, importar, exportar) → `/editar-video:marca`
- só legenda num vídeo → `/editar-video:legendar`
- só corte (silêncios, erros, retakes) → `/editar-video:cortar`

Outros pedidos parciais ("só troca a música", "só refaz a tela final") pulam direto para a fase certa — a fase 0 roda sempre e a marca é carregada se o vídeo tiver elementos visuais.
