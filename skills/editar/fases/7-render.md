# Fase 7 — Render e autoconferência

Só renderize com `trabalho/sons/escolha.json` do vídeo atual (escolha do usuário na fase 6).

1. Prévia: `renderizar vid-N --marca <cliente>/marca --preview` (segundo plano). Mostre ao usuário o caminho do `render_preview.mp4` + a folha geral e **peça OK** (ou ajustes).
2. Final: `renderizar vid-N --marca <cliente>/marca` → `trabalho/render.mp4`.
3. Conferência: `conferir vid-N/trabalho/render.mp4` → olhe `trabalho/conferencia/cortes.jpg` e `geral.jpg` e leia o relatório:
   - cada corte (linha da folha): pulo de imagem feio, olho fechado, boca no meio de palavra, gesto cortado;
   - legendas: dentro da área segura, legíveis, **centralizadas**, palavra destacada certa, sem cobrir rosto/produto;
   - **rosto livre** (padrão geral): em cada quadro com elemento, nada sobre olhos/boca — inclusive na entrada animada e com zoom; em tela dividida a cabeça inteira, na frente do painel;
   - encerramento: sem áudio do vídeo original (`volumedetect` no trecho final);
   - cores e fontes = brand.json; logo correto;
   - loudness e pico (a exportação normaliza; pico > -1 dBTP antes disso indica som estourado);
   - formato (1080×1920, fps, duração ≈ alvo).
4. Corrija e re-renderize. **Máximo 3 rodadas**; o que sobrar, liste para o usuário em vez de insistir.

## Ajustes sem renderizar tudo de novo
O `renderizar` trabalha em blocos de 2 s com cache (`trabalho/blocos/` e `blocos_preview/`). Ajustou uma legenda, um texto ou uma animação? Rode o mesmo comando: só os blocos afetados são renderizados de novo, o resto é reaproveitado e tudo é juntado sem recodificar (no teste, 25 s em vez de 2 min 40 s). O áudio é renderizado inteiro, à parte (~8 s para 20 s de vídeo), quando muda um elemento, som ou a música.
- Refazem **tudo**: marca (cores, fontes, estilo da legenda), código das peças ou efeitos do cliente, formato, e peças que duram o vídeo inteiro (ex.: `Vinheta`, legenda própria do cliente).
- Mudança de corte refaz os blocos a partir do trecho que mudou.
- `--completo` ignora o cache (use se desconfiar de algum bloco); `--bloco <s>` muda o tamanho do bloco.
- A legenda de um bloco depende do grupo de palavras em que ele cai (até a pausa anterior e a seguinte), então um ajuste de legenda refaz os blocos daquela frase.
5. Registre no `projeto.md` o que foi conferido e corrigido.

Você não ouve áudio: confie nos números (loudness, picos) e nos tempos dos sons no `edicao.json`, e diga isso ao usuário quando a dúvida for de áudio.

## Falhas conhecidas
- Render do Remotion que termina com código `3221225477` (Windows, Chrome) é falha intermitente do navegador: repita o mesmo comando uma vez antes de investigar.
- `Failed to load font ... 404`: a fonte está com `origem: google` mas o efeito usa `arquivo`. Marque `origem: local` no `brand.json`.

## Correções do usuário na prévia
Cada correção é também uma regra: registre na hora em `padrao-geral.md` (vale para todos) ou `<cliente>/marca/padrao.md` (só do cliente), com data — regra 9.
