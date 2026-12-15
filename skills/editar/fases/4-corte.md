# Fase 4 — Corte

Todo corte vira `vid-N/trabalho/edl.json` (formato no topo de `scripts/cortar.py`) e é aplicado com
`python "${CLAUDE_SKILL_DIR}/scripts/rodar.py" cortar vid-N/trabalho/edl.json [--preview]`.
**Nunca rode o corte antes de o usuário aprovar o plano.**

## Modo fala (método video-use)
1. `transcrever vid-N/bruto` (Whisper local; o prompt preserva "ãh", "né", "tipo"). Se o usuário escolheu Scribe e há `ELEVENLABS_API_KEY`: `--motor scribe` (confira o `model_id` atual na doc oficial da ElevenLabs e passe via env `SCRIBE_MODELO`).
2. Leia `trabalho/transcricao/transcricao.md`: `[início-fim]` por frase, `~ pausa` (pontos de corte seguros), `*vícios*`.
3. Pré-análise: vícios, repetições/retakes (a mesma frase dita 2×: fique com a melhor — geralmente a última), frases quebradas, pausas longas, trechos fora do objetivo.
4. Proponha o plano em 4–8 frases (o que sai, o que fica, ordem, duração estimada vs. alvo). **Espere o OK.**
5. Monte o `edl.json`:
   - cortes na fronteira da palavra, com margem de 30–200 ms;
   - prefira pausas ≥ 400 ms; evite cortar em pausas < 150 ms;
   - tempos ±50–100 ms podem variar na transcrição: nos pontos duvidosos rode `folha_quadros <arquivo> --inicio X --fim Y --n 8 --palavras <.palavras.json> --onda` e ajuste.
6. `cortar --preview` → confira com `folha_quadros` nos cortes (ou `conferir`), depois `cortar` final. O script já aplica fade de áudio de 30 ms em cada corte e gera `cortado.palavras.json` (legendas no novo tempo).

## Modo montagem (sem fala, b-roll, vários takes)
1. `ritmo` e `folha_quadros --n 16` de cada arquivo; descreva cada plano (o que mostra, qualidade, tremido/foco, movimento).
2. Escolha os melhores trechos e a ordem segundo briefing + receita.
3. Com música: `ritmo <musica>` → BPM e batidas; alinhe os cortes às batidas (a cada 1, 2 ou 4 batidas, conforme o ritmo da receita).
4. Proponha o plano. **Espere o OK.** Monte `edl.json` e corte.

## Misto
A fala é a espinha (trilha principal no `edl.json`). B-roll entra na fase 5 como `{"tipo":"insert"}` sobre a fala — sugira onde: cortes visíveis (jump cuts), menção a produto/lugar, planos longos demais.

## Falta material de apoio?
Ofereça: (a) elemento gráfico de motion na marca (HyperFrames/Remotion, grátis) ou (b) b-roll em colagem com **gbro-collage-broll** (gera via API do Gemini, **pago**; feito para Codex — adapte: a imagem final pode vir do usuário ou de outra ferramenta). Se (b): consulte o README atual do projeto, ensine a criar a `GEMINI_API_KEY` (doc oficial do Google AI Studio) e teste.

Registre no `projeto.md`: plano aprovado, duração final, arquivos usados.
