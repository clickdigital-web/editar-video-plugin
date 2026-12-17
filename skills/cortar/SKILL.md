---
name: cortar
description: Corta um vídeo por fala (tira silêncios, vícios, erros e retakes) ou monta takes e b-roll em sequência, sem motion, legenda ou música. Use quando o usuário pedir só para cortar, limpar, tirar os silêncios, tirar os erros ou juntar os takes de um vídeo.
argument-hint: "[vídeo ou pasta vid-N]"
---

# /cortar — só corte

**Antes de tudo, leia `${CLAUDE_SKILL_DIR}/../editar/regras.md`.** Os guias, scripts e modelos ficam em `${CLAUDE_SKILL_DIR}/../editar/` — nos guias, onde estiver `${CLAUDE_SKILL_DIR}`, use essa pasta.

1. **Base:** fase 0 e a base do cliente (`regras.md`) — o `padrao.md` do cliente pode ter regras de ritmo e de corte.
2. **Vídeo:** `<cliente>/vid-N/bruto/` (crie a pasta e mova/copie o arquivo para lá se preciso; o bruto nunca é alterado). `inventario` do bruto. Pergunte só o que faltar: duração alvo e o que pode sair.
3. **Corte:** siga `fases/4-corte.md` inteiro — transcrição, plano de cortes em poucas frases, **aprovação do usuário antes de cortar**, bordas conferidas pela energia do áudio, `cortar --preview` e conferência com `folha_quadros`, depois `cortar` final e, **sempre**, `tratar_voz` (passo 7 de `fases/4-corte.md`: voz limpa e com volume constante, com o antes e depois para o usuário ouvir).
4. **Entrega:** `exportar vid-N/trabalho/cortado.mp4 vid-N/exportacao/final.mp4` (loudness e formato de `fases/8-exportacao.md`). Registre no `projeto.md` o plano aprovado e diga que o mesmo corte pode seguir para legenda (`/editar-video:legendar`) ou para a edição completa (`/editar-video:editar`) sem refazer nada.
