# Fase 0 — Diagnóstico e preparação do ambiente

Objetivo: deixar tudo pronto **sozinho**, antes de tocar no vídeo.

## Passos

1. `python "${CLAUDE_SKILL_DIR}/scripts/diagnostico.py"` (use `--rapido` se `.editar-video/diagnostico.json` tiver menos de 1 dia e estava `pronto`).
2. Para cada `XX` (obrigatório faltando), resolva você mesmo, na ordem:
   - **Node 22+ / ffmpeg / git / Python 3.10+**: rode o comando da coluna "->" (winget no Windows, brew no macOS, apt no Linux). No Windows, depois de instalar pelo winget, o PATH só atualiza em um shell novo: rode o próximo comando com o caminho completo ou abra novo shell. Se o gerenciador não existir (ex.: Mac sem Homebrew), consulte a documentação oficial da ferramenta e instale pelo método oficial.
   - **venv / pacotes python / yt-dlp / modelo whisper**: `python "${CLAUDE_SKILL_DIR}/scripts/preparar.py"` (baixa ~500 MB do modelo `small` na 1ª vez — rode em segundo plano e avise o usuário).
   - **projeto remotion**: `python "${CLAUDE_SKILL_DIR}/scripts/preparar_remotion.py"`.
   - **hyperframes cli**: `python "${CLAUDE_SKILL_DIR}/scripts/preparar.py" --sem-modelo --hyperframes`.
3. **Skills do Remotion e do HyperFrames.** A fonte final é a lista de skills disponível para você nesta sessão: se aparecem `remotion:*` e `hyperframes:*`, está ok, mesmo que o script diga "não detectado". Se faltar, pergunte **uma vez**, com as duas opções:
   - **Plugin (recomendado)** — o usuário roda no Claude Code: `/plugin marketplace add remotion-dev/claude-code-plugin` e `/plugin install remotion@remotion`; `/plugin marketplace add heygen-com/hyperframes` e instala o plugin `hyperframes` (confira os nomes atuais na documentação oficial antes de passar). Depois `/reload-plugins`.
   - **Automático** — você instala as skills na pasta do projeto: `npx skills add heygen-com/hyperframes` e, dentro de `.editar-video/remotion`, `npx remotion skills add` (confirme os comandos atuais em remotion.dev/docs/ai e no README do HyperFrames). Ficam disponíveis na próxima sessão; nesta, siga usando `remotion-docs`/documentação direto.
4. **Voz por IA (conector da ElevenLabs).** O script não enxerga conectores: veja se a sessão tem ferramentas da ElevenLabs (`creative_generate_speech`; se houver ToolSearch, procure "elevenlabs speech").
   - **Ligado:** diga em uma linha e siga.
   - **Não ligado:** peça **uma vez** para conectar (tem cota grátis, sem chave). Com `suggest_connectors` na sessão, mostre o cartão; senão, passe o caminho: configurações do Claude › Conectores › adicionar conector personalizado › `https://api.elevenlabs.io/v1/mcp` e fazer login ([doc oficial](https://elevenlabs.io/docs/eleven-api/resources/mcp-server)). Só o usuário faz o login.
   - **Não quis:** a alternativa é o Gemini, com `GEMINI_API_KEY` no `.env` da pasta de trabalho (https://aistudio.google.com/apikey). Se o vídeo não vai ter narração, nenhuma das duas é necessária: siga. Anote a resposta em `padrao-geral.md` › Áudio (`Voz por IA: …`) para não perguntar em todo vídeo.
5. **Chaves opcionais** (`FREESOUND_API_KEY`, `ELEVENLABS_API_KEY` só para o Scribe, `GEMINI_API_KEY`): não peça agora. Só quando o recurso for necessário; aí ensine a criar (doc oficial), o usuário cola no `.env` da pasta de trabalho, e você testa.
6. Rode o diagnóstico de novo até `PRONTO`. Registre no `projeto.md` (quando existir) o que foi instalado.

## Se algo falhar
Leia o erro, procure na documentação oficial da ferramenta, tente a alternativa oficial. Só depois de 2 tentativas diferentes explique ao usuário o que falta, com o passo a passo.
