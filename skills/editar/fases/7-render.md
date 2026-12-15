# Fase 7 — Render e autoconferência

1. Prévia: `renderizar vid-N --marca marcas/<cliente> --preview` (segundo plano). Mostre ao usuário o caminho do `render_preview.mp4` + a folha geral e **peça OK** (ou ajustes).
2. Final: `renderizar vid-N --marca marcas/<cliente>` → `trabalho/render.mp4`.
3. Conferência: `conferir vid-N/trabalho/render.mp4` → olhe `trabalho/conferencia/cortes.jpg` e `geral.jpg` e leia o relatório:
   - cada corte (linha da folha): pulo de imagem feio, olho fechado, boca no meio de palavra, gesto cortado;
   - legendas: dentro da área segura, legíveis, palavra destacada certa, sem cobrir rosto/produto;
   - cores e fontes = brand.json; logo correto;
   - loudness e pico (a exportação normaliza; pico > -1 dBTP antes disso indica som estourado);
   - formato (1080×1920, fps, duração ≈ alvo).
4. Corrija e re-renderize. **Máximo 3 rodadas**; o que sobrar, liste para o usuário em vez de insistir.
5. Registre no `projeto.md` o que foi conferido e corrigido.

Você não ouve áudio: confie nos números (loudness, picos) e nos tempos dos sons no `edicao.json`, e diga isso ao usuário quando a dúvida for de áudio.
