# Fase 3 — Referências e pesquisa de efeitos

Resultado: `vid-N/receita.md` (modelo em `${CLAUDE_SKILL_DIR}/modelos/receita.md`), aprovada pelo usuário.

## 3.0 Padrão do cliente primeiro
Se `marcas/<cliente>/padrao.md` existe, a receita **parte dele** (estrutura, efeitos, posições, sons, CTA) e as referências novas só acrescentam. Se não existe, a receita aprovada nesta fase vira o rascunho dele (3.4).

## 3.1 Referências do usuário
- Links: `python "${CLAUDE_SKILL_DIR}/scripts/rodar.py" baixar_referencia <url...> --destino vid-N/referencias` (Instagram/TikTok com login: `--cookies-do-navegador chrome|edge|firefox`).
- Para cada referência:
  - `ritmo <arquivo>` → planos, plano médio, cortes/min, BPM, picos e respiros de energia (método inspirado no onetake: onde acelera, onde respira). Olhe o `.ritmo.png`.
  - `folha_quadros <arquivo> --n 16` e, nos picos, `folha_quadros --tempos ...` para ver o que acontece ali.
  - `transcrever <arquivo>` se tiver fala (estrutura do roteiro: gancho, desenvolvimento, CTA, duração de cada parte).
- Anote: ritmo de corte, estilo e posição das legendas, zooms, textos na tela, transições, uso de b-roll, sons (whoosh em cortes? música de fundo?), gancho dos 3 primeiros segundos.

## 3.2 Pesquisa própria de efeitos
Para cada efeito que o usuário pediu — e para 2–3 que **você propõe** a partir das referências e do objetivo:
1. Procure primeiro peça pronta no **registry do HyperFrames** (skill `hyperframes-registry`, ex.: transições, kinetic type, títulos, overlays sociais).
2. Pesquise na web exemplos do efeito (WebSearch; vídeos do YouTube/Instagram com `baixar_referencia` + `folha_quadros` nos trechos do efeito).
3. Para copiar um efeito específico de uma referência, considere a skill `reverse-any-video` do HyperFrames.
4. Monte uma folha comparativa (quadros dos exemplos) e descreva 2–3 versões **já com cores e fontes da marca**. Esboço estático: um quadro renderizado (`npx remotion still` do efeito, ou HTML/print) — anime só a opção escolhida.

## 3.3 Receita
Escreva `receita.md` respeitando `padrao-geral.md` (ex.: nada sobre o rosto — já planeje cada elemento **abaixo do queixo** e telas divididas com a pessoa recortada na frente): ritmo alvo (plano médio, cortes/min, onde acelerar/respirar), estrutura (gancho → … → CTA), legenda (do brand.json + ajustes), lista de efeitos escolhidos com tempo aproximado e fonte (registry HyperFrames / Remotion custom), sons, música (clima, BPM), formato final. Mostre ao usuário e peça OK.

Opcionais (avise licença/custo antes):
- Abertura/vinheta artística → skill `lemo-opuscar` (estilos **CC BY-NC**: não comercial).
- Filme de lançamento a partir de telas do produto → **onetake** (licença **não comercial**; uso com cliente exige a versão Pro paga). Por padrão, use só o método de análise de energia acima.

## 3.4 Rascunho do padrão do cliente (regra 9)
Receita aprovada e o cliente ainda não tem `marcas/<cliente>/padrao.md`? Crie agora a partir de `${CLAUDE_SKILL_DIR}/modelos/padrao.md` com a estrutura, os efeitos, a legenda e o áudio aprovados. Ele é finalizado na fase 8.
