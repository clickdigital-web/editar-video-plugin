# Changelog

## 1.0.0 — 2026-12-15
Primeira versão estável. Substitui todas as versões anteriores.

**Skills**
- `/editar-video:editar` — vídeo completo, em 9 fases (diagnóstico → exportação), com um guia por fase.
- `/editar-video:marca` — criar, atualizar, conferir, importar ou exportar o kit de marca de um cliente, sem editar vídeo.
- `/editar-video:legendar` — só legendas na marca (vídeo + `.srt`), sem refazer corte, motion ou áudio.
- `/editar-video:cortar` — só corte por fala ou montagem, com plano aprovado antes de cortar.
- Regras, organização e scripts num núcleo comum (`skills/editar/regras.md`) lido por todas as skills: uma correção vale para todas.

**Fluxo e ferramentas**
- Diagnóstico e instalação automática do ambiente (Windows, macOS, Linux).
- Identidade visual: extração de cores/fontes do site, prancha para aprovação, `brand.json` por cliente.
- Referências: download por link, análise de ritmo/energia/batida, folhas de quadros.
- Corte por fala (transcrição palavra a palavra, Whisper local ou Scribe) e por montagem.
- Modelo Remotion: legendas por palavra na marca, títulos, chamadas, logo, zoom, inserts, sons e música com ducking.
- Sons: @remotion/sfx, Freesound com créditos automáticos.
- Render, autoconferência (cortes, loudness, formato) e exportação a -14 LUFS.

**Padrão de qualidade**
- **Organização por cliente:** `<cliente>/marca/` (kit da marca) + `<cliente>/vid-N/`; `padrao-geral.md`, `CLAUDE.md` e `.editar-video/` na raiz. Os scripts acham o ambiente subindo de pasta. `marcas/<cliente>/` antigo: mover para `<cliente>/marca/`.
- **Kit da marca compartilhável:** `kit_marca exportar | importar | conferir` (zip, pasta ou URL git). Efeitos personalizados vivem no kit (`marca/efeitos/`) e o render usa só os do cliente do vídeo.
- **Regra 9: padrão do cliente obrigatório.** Todo cliente ganha `<cliente>/marca/marca.md` + `padrao.md`, e a pasta de trabalho ganha `padrao-geral.md` e um `CLAUDE.md` que aponta para eles. Lidos ao iniciar, criados depois da aprovação (fases 2 e 3) e finalizados obrigatoriamente na fase 8. Correção do usuário vira regra na hora. Modelos em `modelos/padrao.md`, `padrao-geral.md` e `CLAUDE-trabalho.md`.
- Regras de composição nos guias: nada cobre o rosto (elementos abaixo do queixo, conferidos com zoom); tela dividida com a pessoa recortada (`remove-background`) na frente do painel; legenda some quando a pessoa está embaixo; destaque só com cores da marca.
- Peças prontas do Remotion em `src/pecas/`: `PalavraGigante`, `TelaDividida` (cards/ondas, com recorte na frente), `Carimbo`, `CartelaFrase`, `Encerramento`, `Vinheta`. Efeitos em `src/efeitos/` com o mesmo nome têm prioridade.
- Legenda do modelo sempre centralizada (palavra só ocupa espaço quando é dita), com tarja opcional (`destaque_fundo`) e palavras-chave por índice (`legendaDestaques`); `legendaRemover` tira palavras só da legenda.
- **Recorte de fundo só nos trechos usados.** Novo script `recortar_trechos`: lê o `edicao.json`, extrai do `cortado.mp4` só as janelas das peças com recorte (`TelaDividida`, `CartelaFrase` ou `"recorte": true`), com 0,5 s de margem antes, roda o `remove-background` nelas e grava `arquivo` + `recorteInicio` no plano. Num vídeo longo com poucos trechos recortados, o tempo cai na mesma proporção.
- Recortes nomeados pelo hash dos quadros do trecho: depois de mudar o corte, só os trechos alterados são recortados de novo.
- `TelaDividida` com `layout: "bloco"`: o vídeo se condensa num bloco arredondado embaixo (enquadramento centro-topo) e o painel ocupa a largura toda no topo, sem recorte de fundo. Indicado para vídeos e trechos longos; `recortar_trechos` pula essas peças.
- Peças: `trimRecorte(elemento, fps)` em `pecas/base.ts` (sem `recorteInicio`, aceita também um recorte do vídeo inteiro).
- **Render em blocos com cache.** O `renderizar` divide o vídeo em blocos de 2 s com uma impressão digital cada (quadros do vídeo, elementos, grupo de legenda, marca e código) e só renderiza de novo os blocos que mudaram; o áudio sai à parte, em WAV, e só é refeito quando muda. ffmpeg junta tudo sem recodificar o vídeo. Ajuste de um elemento num vídeo de 20 s: 25 s em vez de 2 min 40 s. `--completo` ignora o cache; `--bloco` muda o tamanho.
- `duracaoExtra` no `edicao.json`: tela final só com música, sem sobra de gravação.
- Fontes: fonte variável registrada com a faixa de pesos; papel `impacto` opcional; prancha converte `.woff2` para TTF, aplica o peso e desenha a tarja.
- Guias: conferir o fim das palavras pela energia do áudio antes de cortar; ancorar tempos nas palavras; música pelo catálogo HeyGen (grátis com login) e SFX Pixabay do HyperFrames; repetir render que falha com 3221225477.
