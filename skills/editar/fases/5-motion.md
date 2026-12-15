# Fase 5 — Motion e legendas

**Remotion compõe o vídeo final; HyperFrames fornece peças prontas.** Projeto em `.editar-video/remotion` (modelo do /editar-video: composição `Edicao`). Antes de mexer em código Remotion, siga a skill `remotion-best-practices` e confira APIs em `remotion-docs`.

## O plano: `vid-N/trabalho/edicao.json`
Formato completo no topo de `scripts/renderizar.py`. Tipos prontos no modelo:
- `titulo` (texto + subtexto em caixa de destaque) · `chamada` (lower-third com barra de destaque) · `logo` (canto ou centro)
- `zoom` (punch-in suave no vídeo, `intensidade` 1.05–1.2) · `insert` (b-roll em tela cheia, mudo) · `imagem` (com leve Ken Burns)
- `custom` (componente seu, ver abaixo) · `ocultarLegenda: true` em qualquer elemento esconde a legenda naquele trecho
- `"legenda": true` liga as legendas por palavra (estilo vem de `brand.json > legenda`)

Use a `receita.md`: gancho forte nos 3 primeiros segundos (título ou zoom), ritmo de zooms/inserts conforme os picos de energia, CTA no final com logo.

## Peças do HyperFrames (registry)
Quando o efeito existe no registry (vinheta, transição de tela cheia, cartela, kinetic type, overlay social):
1. Siga as skills `hyperframes` e `hyperframes-registry`; crie o projeto da peça em `vid-N/trabalho/hyperframes/<peca>/` e adicione o bloco (`npx hyperframes add <bloco>` — confira o comando atual na skill).
2. Troque cores e fontes pelas do `brand.json`, ajuste duração e textos.
3. Renderize em MP4 (com fundo transparente se a peça for overlay e o formato for suportado — confira na doc) e entre no `edicao.json` como `{"tipo":"insert","arquivo":"trabalho/hyperframes/<peca>.mp4", ...}`.

## Efeito custom no Remotion
Crie `src/efeitos/NomeDoEfeito.tsx` recebendo `{elemento, marca, duracaoFrames}`; use **só** `marca.cores`/fontes; registre em `src/efeitos/index.ts`; use `{"tipo":"custom","componente":"NomeDoEfeito"}`. Efeitos ficam no projeto da pasta de trabalho e são reaproveitados nos próximos vídeos.

## Ver antes de seguir
`python "${CLAUDE_SKILL_DIR}/scripts/rodar.py" renderizar vid-N --marca marcas/<cliente> --preview` (em segundo plano) e `folha_quadros` do `render_preview.mp4` nos momentos com elementos. Confira: legenda dentro da área segura (não sob a interface do Reels: evite os ~15% de baixo e a faixa direita), contraste, cores da marca, nada cortado. Para ajuste fino visual o usuário pode abrir o estúdio: `renderizar ... --estudio`.
