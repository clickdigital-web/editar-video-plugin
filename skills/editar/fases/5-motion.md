# Fase 5 — Motion e legendas

**Remotion compõe o vídeo final; HyperFrames fornece peças prontas.** Projeto em `.editar-video/remotion` (modelo do /editar-video: composição `Edicao`). Antes de mexer em código Remotion, siga a skill `remotion-best-practices` e confira APIs em `remotion-docs`.

## O plano: `vid-N/trabalho/edicao.json`
Formato completo no topo de `scripts/renderizar.py`. Tipos prontos no modelo:
- `titulo` (texto + subtexto em caixa de destaque) · `chamada` (lower-third com barra de destaque) · `logo` (canto ou centro)
- `zoom` (punch-in suave no vídeo, `intensidade` 1.05–1.2) · `insert` (b-roll em tela cheia, mudo) · `imagem` (com leve Ken Burns)
- `custom` (componente seu, ver abaixo) · `ocultarLegenda: true` em qualquer elemento esconde a legenda naquele trecho
- `"legenda": true` liga as legendas por palavra (estilo vem de `brand.json > legenda`)

Use a `receita.md`: gancho forte nos 3 primeiros segundos (título ou zoom), ritmo de zooms/inserts conforme os picos de energia, CTA no final com logo.

Extras do plano: `"duracaoExtra": s` (tela final depois do vídeo, só com música), `"legendaDestaques": [i…]` (palavras-chave da legenda, índices de `cortado.palavras.json`; com `destaque_fundo` na marca viram tarja), `"legendaRemover": [i…]` (some da legenda, o áudio não muda).

## Regras de composição (padrão geral — valem sempre)
- **Rosto livre:** palavra gigante, carimbo, card e título ficam **abaixo do queixo** (≈ `topo` 0.5 da altura para baixo em 9:16). Confira com o zoom do trecho aplicado: zoom amplia a partir do centro e empurra o rosto para cima/baixo.
- **Tela dividida com a pessoa na frente:** recorte **só os trechos usados**, nunca o vídeo inteiro (o recorte é lento: ≈ 5 min para 20 s). Primeiro gere o `edicao.json` com as peças `TelaDividida`/`CartelaFrase` já no lugar (sem `arquivo`); depois rode `python rodar.py recortar_trechos <cliente>/vid-N` (`--simular` mostra os trechos e quanto do vídeo será recortado). O script extrai cada trecho com 0,5 s de margem antes, roda o `remove-background` só nele e grava `arquivo` + `recorteInicio` em cada peça; a margem fica fora da tela. Rode de novo sempre que regerar o `edicao.json` (no fim do `gerar_edicao.py`): trechos sem mudança são reaproveitados na hora. Outro efeito seu que use recorte: `"recorte": true` no elemento e `trimRecorte(elemento, fps)` (de `pecas/base.ts`) no `trimBefore`. A cabeça fica inteira, por cima do painel. Ajuste `deslocamento` para a cabeça não sair do quadro.
- **Tela dividida em bloco (sem recorte):** `"layout": "bloco"` nas props da `TelaDividida` condensa o vídeo num bloco arredondado embaixo (enquadramento centro-topo, rosto inteiro) e o painel ocupa a largura toda no topo. Não precisa de recorte de fundo, então é a escolha para vídeos longos, trechos longos de painel ou quando o recorte fica ruim (cabelo, objetos na mão, fundo parecido com a roupa). Ajuste `topo` (0.37), `margem` (0.035) e `foco` (0.15; aumente se a cabeça ficar colada no topo do bloco). A legenda pode ficar: cai sobre o peito, dentro do bloco — confira no quadro que não cobre o rosto.
- Na tela dividida com recorte e na cartela a legenda sai (`ocultarLegenda: true`): o texto vai para o painel.
- **Ancore os tempos nas palavras**, nunca em segundos fixos: gere o `edicao.json` com um script (`vid-N/trabalho/gerar_edicao.py`) que procura as palavras em `cortado.palavras.json` (`idx('palavra', n)` → início/fim). Um ajuste de corte depois não desalinha nada.

## Peças prontas do modelo (Remotion)
Já vêm no projeto (`src/pecas/`, atualizadas com o plugin) e usam só a marca. Use como `{"tipo":"custom","componente":"<Nome>","inicio":…, "fim":…, "props":{…}}`. Props completas no topo de cada arquivo.

| peça | para quê | props principais |
|---|---|---|
| `PalavraGigante` | palavra-chave que bate na tela (fonte `impacto` da marca) | `texto`, `topo` (0.505), `tamanho`, `rotacao`, `tarja` |
| `TelaDividida` | painel em cima + pessoa embaixo: recortada na frente (padrão) ou em bloco | `modo` `cards` (`cards`, `titulo`, `tituloDepois`, `troca`) ou `ondas` (`linhas`, `monograma`/`usarLogo`); `layout` `recorte` (`deslocamento`; `arquivo` = recorte) ou `bloco` (`topo`, `margem`, `foco`) |
| `Carimbo` | virada com flash e tremor | `texto` (`\n` quebra), `topo` (0.52) |
| `CartelaFrase` | frase-tese em tela cheia, pessoa recortada na frente | `linhas` [{t, ini, estilo titulo/fino/impacto/tarja}], `topo`; `arquivo` = recorte |
| `Encerramento` | logo/monograma desenhado + nome + CTA + @ | `nome`, `papel`, `cta`, `arroba`, `usarLogo` |
| `Vinheta` | bordas escurecidas na cor de fundo | — (do início ao fim) |

Ritmo de referência para fala única em 9:16: gancho com zooms + `PalavraGigante` → `TelaDividida` cards → `Carimbo` → `TelaDividida` ondas → `CartelaFrase` → `Encerramento` em `duracaoExtra`. Troca visual a cada 2–3 s. Para mudar uma peça só para um cliente, copie-a para `<cliente>/marca/efeitos/` com o mesmo nome.

## Peças do HyperFrames (registry)
Quando o efeito existe no registry (vinheta, transição de tela cheia, cartela, kinetic type, overlay social):
1. Siga as skills `hyperframes` e `hyperframes-registry`; crie o projeto da peça em `vid-N/trabalho/hyperframes/<peca>/` e adicione o bloco (`npx hyperframes add <bloco>` — confira o comando atual na skill).
2. Troque cores e fontes pelas do `brand.json`, ajuste duração e textos.
3. Renderize em MP4 (com fundo transparente se a peça for overlay e o formato for suportado — confira na doc) e entre no `edicao.json` como `{"tipo":"insert","arquivo":"trabalho/hyperframes/<peca>.mp4", ...}`.

## Efeito custom no Remotion
Crie `<cliente>/marca/efeitos/NomeDoEfeito.tsx` recebendo `{elemento, marca, duracaoFrames, video}` (imports como se estivesse em `src/efeitos/`: `../tipos`, `../efeitos`, `../pecas/base`); use **só** `marca.cores`/fontes; registre em `<cliente>/marca/efeitos/index.ts` (mesmo formato do `src/efeitos/index.ts` do modelo); use `{"tipo":"custom","componente":"NomeDoEfeito"}`. O `renderizar` copia os efeitos **do cliente do render** para `src/efeitos/` a cada render, então eles valem só para esse cliente, viajam no kit da marca e têm prioridade sobre as peças prontas de mesmo nome. Nunca edite `src/efeitos/` direto: é sobrescrito. Fontes: `.woff2` funciona direto; fonte variável é registrada com a faixa de pesos toda. Se o efeito servir para outros clientes, registre-o no `padrao.md` do cliente (e proponha levá-lo ao plugin).

## Ver antes de seguir
`python "${CLAUDE_SKILL_DIR}/scripts/rodar.py" renderizar vid-N --marca <cliente>/marca --preview` (em segundo plano) e `folha_quadros` do `render_preview.mp4` nos momentos com elementos. Confira: legenda dentro da área segura (não sob a interface do Reels: evite os ~15% de baixo e a faixa direita), contraste, cores da marca, nada cortado. Para ajuste fino visual o usuário pode abrir o estúdio: `renderizar ... --estudio`.
