# Fase 2 — Identidade visual do cliente

Se `marcas/<cliente>/brand.json` existe: mostre a `prancha.png` e pergunte se continua valendo. Se sim, pule para a fase 3.

## Coleta (tudo que existir)
1. **Site** — abra no navegador embutido (ferramentas `mcp__Claude_Browser__*`; leia antes a skill `built-in-browser` se ainda não leu). Rode o conteúdo de `${CLAUDE_SKILL_DIR}/modelos/extrair-marca.js` com a ferramenta de JavaScript da página. Ela devolve cores ponderadas por área, fontes de h1/h2/corpo/botão, variáveis CSS, logos. Tire também 1–2 screenshots (topo e meio da página).
2. **Instagram** — abra o perfil no navegador embutido. Se pedir login, peça ao usuário que entre na conta dele no painel (nunca digite senha). Faça screenshot da grade e abra 3–4 posts/reels representativos. Observe: paleta dominante, tipografia dos posts, estilo de legenda nos reels, uso do logo, tom de voz das legendas.
3. **Arquivos** — logo, manual de marca, fontes enviadas pelo usuário.
4. Sem navegador (CLI pura): peça prints ao usuário ou use `curl` no CSS do site.

## Síntese → `marcas/<cliente>/`
- `brand.json` seguindo `${CLAUDE_SKILL_DIR}/modelos/brand.json`:
  - cores: primária/secundária/destaque/fundo/texto — priorize variáveis CSS de marca e cores de botões; descarte cinzas neutros de UI, a não ser que sejam a identidade.
  - fontes: nome exato. Se for Google Font, `"origem": "google"`. Se for comercial e o usuário tiver o arquivo, copie para `assets/fontes/` e use `"origem": "local", "arquivo": "assets/fontes/X.ttf"`. Se não tiver, proponha a alternativa gratuita mais próxima e **avise**.
  - legenda: derive do estilo dos reels do Instagram (caixa alta? destaque colorido? fundo em caixa? posição?).
  - tom e estilo_visual: 1 frase cada, do que você viu.
- `assets/logo.png` (prefira PNG transparente; se só houver SVG, converta com ffmpeg ou Pillow) e `assets/fontes/`.
- `marca.md`: resumo legível + links de onde veio cada decisão.

## Aprovação
`python "${CLAUDE_SKILL_DIR}/scripts/rodar.py" prancha_marca marcas/<cliente>/brand.json` → mostre `prancha.png` ao usuário e peça OK para paleta, fontes e estilo de legenda. Ajuste até aprovar. Anote no `projeto.md`.
