# Fase 7 — Render e autoconferência

1. Prévia: `renderizar vid-N --marca marcas/<cliente> --preview` (segundo plano). Mostre ao usuário o caminho do `render_preview.mp4` + a folha geral e **peça OK** (ou ajustes).
2. Final: `renderizar vid-N --marca marcas/<cliente>` → `trabalho/render.mp4`.
3. Conferência: `conferir vid-N/trabalho/render.mp4` → olhe `trabalho/conferencia/cortes.jpg` e `geral.jpg` e leia o relatório:
   - cada corte (linha da folha): pulo de imagem feio, olho fechado, boca no meio de palavra, gesto cortado;
   - legendas: dentro da área segura, legíveis, **centralizadas**, palavra destacada certa, sem cobrir rosto/produto;
   - **rosto livre** (padrão geral): em cada quadro com elemento, nada sobre olhos/boca — inclusive na entrada animada e com zoom; em tela dividida a cabeça inteira, na frente do painel;
   - encerramento: sem áudio do vídeo original (`volumedetect` no trecho final);
   - cores e fontes = brand.json; logo correto;
   - loudness e pico (a exportação normaliza; pico > -1 dBTP antes disso indica som estourado);
   - formato (1080×1920, fps, duração ≈ alvo).
4. Corrija e re-renderize. **Máximo 3 rodadas**; o que sobrar, liste para o usuário em vez de insistir.
5. Registre no `projeto.md` o que foi conferido e corrigido.

Você não ouve áudio: confie nos números (loudness, picos) e nos tempos dos sons no `edicao.json`, e diga isso ao usuário quando a dúvida for de áudio.

## Falhas conhecidas
- Render do Remotion que termina com código `3221225477` (Windows, Chrome) é falha intermitente do navegador: repita o mesmo comando uma vez antes de investigar.
- `Failed to load font ... 404`: a fonte está com `origem: google` mas o efeito usa `arquivo`. Marque `origem: local` no `brand.json`.

## Correções do usuário na prévia
Cada correção é também uma regra: registre na hora em `padrao-geral.md` (vale para todos) ou `marcas/<cliente>/padrao.md` (só do cliente), com data — regra 9.
