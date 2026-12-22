# Narração por IA (vídeo sem voz gravada)

Use quando o vídeo é de motion, anúncio animado ou montagem que pede locução e **não há gravação de voz**. Entra depois da receita aprovada (fase 3) e **no lugar da fase 4**: o resultado é o `cortado.mp4` com a narração e o `cortado.palavras.json` com o tempo de cada palavra, e a fase 5 prende o motion nesses tempos.

## Qual voz usar, nesta ordem
1. **ElevenLabs pelo conector** — primeira opção, tem cota grátis (10 mil créditos por mês em 12/2026; `account_get_usage` mostra o saldo). Está ligada se a sessão tem ferramentas da ElevenLabs como `creative_generate_speech` e `creative_list_voices` (procure por "elevenlabs speech" no ToolSearch).
   - **Não está ligada?** Peça para o usuário conectar (fase 0) e espere a resposta.
2. **Gemini** — alternativa, se o usuário não quiser conectar a ElevenLabs, a cota acabar ou ela estiver ocupada. Precisa de `GEMINI_API_KEY` no `.env` da pasta de trabalho (https://aistudio.google.com/apikey). É pago por uso (4 amostras de 28 s ≈ US$ 0,02): diga o custo antes de gerar.
3. **Gravação do usuário** — sempre aceita.

**Não use modelos de voz locais** (Kokoro, Qwen, Piper…): foram testados e soam robóticos.

## Passos
1. **Roteiro.** Escreva o texto, mostre e espere o OK. Salve em `vid-N/trabalho/voz/roteiro.txt`, com números e siglas como se fala ("três mil reais"). Conte ~2,5 palavras por segundo.
2. **Gere 2–3 vozes** do roteiro inteiro, numa tomada só (frases geradas em separado mudam de tom).
   - **ElevenLabs:** `creative_list_voices` com `languages: ["pt"]` e `use_cases: ["social_media","advertisement"]`; fique com sotaque `pt-brazilian`, no tom da marca. `creative_generate_speech` com `estimate_only: true` para o custo em créditos e compare com o saldo. Depois gere com `generations_count: 1` por voz, no mesmo `flow_id`. Pegue o link em `creative_get_flow_run_status` / `creative_get_generations` (`full_res_url`) e guarde na hora, porque ele expira:
     `narrar vid-N --adicionar "<link>" --nome "<voz>"`
     - **"Free generations are busy"**: nada foi cobrado. Não repita na mesma rodada: conte ao usuário e pergunte se ele prefere tentar daqui a pouco ou usar o Gemini.
     - **Fila (`pending`)**: no plano grátis a voz pode levar alguns minutos. **Não peça outra geração** (cobra de novo): espere em segundo plano e consulte `creative_get_generations` com o mesmo `generation_id` a cada 1–2 minutos, por até 5 minutos. Passou disso, pergunte ao usuário se continua esperando ou usa o Gemini; a geração na fila ainda pode terminar e ser cobrada.
     - Sem link de download no resultado: peça ao usuário para baixar pela página da ElevenLabs e passe o arquivo em `--adicionar`.
   - **Gemini:** `narrar vid-N --vozes-gemini` lista; `narrar vid-N --gemini "voz1,voz2,voz3"` gera. `--estilo` muda a interpretação (em inglês).
3. **O usuário escolhe ouvindo.** `narrar vid-N --pagina` gera `trabalho/voz/escolha.html`; sirva a pasta como na página de sons (fase 6) e abra no painel do navegador. Você não ouve o áudio: não diga que uma voz "ficou natural".
4. **Aplique:** `narrar vid-N --usar "Voz 2"`. Se avisar que reconheceu pouco do roteiro, confira se a voz leu tudo. `--respiro` é o tempo depois da última palavra, para a tela final.
5. **Registre** a voz aprovada (nome, fonte, id) em `padrao.md` › Áudio › `Voz da narração` e a decisão em `projeto.md`. Cliente com voz aprovada: ofereça ela primeiro.

Não rode `tratar_voz`: ele é para voz gravada, e o `conferir` já sabe disso.

## Licença: avise, não bloqueie
Use a voz que o usuário escolher. Diga a licença em uma linha junto com as opções e siga; ela fica em `creditos.md` e volta no resumo da entrega. Referência (confira se mudou): o plano grátis da ElevenLabs não dá uso comercial e pede crédito; os planos pagos liberam (https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform).
