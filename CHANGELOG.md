# Changelog

## 1.4.1 — 2026-12-22
- Narração: limite de 5 minutos para a fila do plano grátis da ElevenLabs, sem repetir a geração (cobraria de novo); depois disso, o usuário escolhe entre esperar e usar o Gemini.

## 1.4.0 — 2026-12-22

**Narração por IA**
- Novo guia `fases/narracao.md` e novo script `narrar`, para vídeos sem voz gravada: guarda 2–3 opções de voz, gera a página para ouvir e, com a escolha, monta o `cortado.mp4` e o tempo de cada palavra para o motion.
- ElevenLabs pelo conector do Claude é a primeira opção (cota grátis, sem chave); Gemini, com `GEMINI_API_KEY` no `.env`, é a alternativa. Modelos de voz locais ficam de fora.
- Fase 0 confere se o conector da ElevenLabs está ligado e pede a conexão se não estiver.
- `conferir` não cobra mais o `tratar_voz` quando a voz é narração por IA.

**Sons**
- `buscar_sons` busca trilhas e efeitos na Mixkit, sem chave, e passa a usá-la por padrão. O Freesound agora pede `--fonte freesound`.
- Fase 6 combina Mixkit e HeyGen nas opções da página.

**Licença vira aviso**
- O plugin usa o que o usuário escolher. Som sem licença informada não trava mais o `escolher_sons`: entra com "confira antes de publicar" na página e em `creditos.md`. Vale também para vozes.

## 1.3.0 — 2026-12-21

**Identidade fixa, estilo variado**
- Nova regra 10: os vídeos de um cliente mantêm a identidade (cores, fontes, logo, legenda base, CTA, "não fazer"), mas não saem do mesmo molde de edição.
- Toda `receita.md` ganha a seção "Assinatura de estilo": gancho, estrutura, ritmo, legenda, transições, efeitos, b-roll, trilha e sons.
- Novo script `variar_estilo`: mostra o que os últimos vídeos do cliente usaram em cada eixo e sugere o que ainda não foi usado; com `--conferir`, barra (`PARECIDO_DEMAIS`) a receita com gancho ou estrutura iguais ao vídeo anterior, trilha de um dos últimos 3, ou metade ou mais dos eixos iguais ao anterior.
- `padrao.md` dividido em **Fixo** (sempre igual) e **Repertório** (opções aprovadas para alternar, com o vídeo em que foram usadas). O vídeo aprovado como referência passa a valer pela qualidade e pela identidade, não como modelo de edição.
- Fase 3 parte do repertório + referências novas e mostra ao usuário o que muda em relação ao último vídeo; fase 6 não repete a trilha dos últimos 3 vídeos nem os efeitos do anterior; fase 8 registra o estilo aprovado no Repertório.
- Clientes com `padrao.md` e receitas antigos continuam funcionando: o `variar_estilo` avisa quais vídeos não têm assinatura para o agente deduzir pela receita.

## 1.2.0 — 2026-12-21

**Referências sem login e busca própria**
- A fase 3 passa a buscar referências sozinha em todo vídeo (3.2), além das que o usuário manda: Biblioteca de Anúncios da Meta pelo conector da Meta (oferecido uma vez por cliente se não estiver ligado), TikTok e YouTube Shorts sem login, e referências já baixadas em vídeos anteriores do cliente.
- Novo script `buscar_referencias`: `--termo` (YouTube, só vídeos curtos), `--tiktok @perfil`, `--youtube @canal` e `--locais <cliente>`; grava `candidatos.md` ordenado por visualizações.
- `baixar_referencia` aceita o número de um anúncio da Biblioteca de Anúncios da Meta, avisa `PEDE_LOGIN` (Instagram) e `SEM_VIDEO` (anúncio de imagem) com o que fazer, não repete a origem em `fontes.md` e não gera mais nomes com `：`.
- Instagram: o agente não abre navegador para logar nem descarta o link em silêncio; procura o mesmo criativo na Meta, o mesmo perfil no TikTok/YouTube ou pede o arquivo.
- `padrao.md` ganha a seção "Perfis de referência" (perfis do TikTok/YouTube, páginas da Meta e termos de busca do cliente).

## 1.1.0 — 2026-12-17

**Voz tratada em todo vídeo**
- Novo script `tratar_voz`, que roda sempre depois do corte (`/editar` e `/cortar`): mede o ruído de fundo nas micro pausas e escolhe a intensidade (`leve` em áudio limpo, `forte` em áudio com ruído), limpa o ruído, corta graves abaixo de 80 Hz, tira o "embolado", dá presença à voz, suaviza os "s", aplica compressor leve e ganho fixo até -16 LUFS (sem subir o ruído nas pausas).
- Redução de ruído com DeepFilterNet3 (binário avulso que o `preparar` baixa, sem Python/torch); sem ele, filtro RNNoise do ffmpeg com modelo embutido (`modelos/rnnoise/`) e, por último, `afftdn`.
- Original guardado em `cortado.sem-tratamento.mp4` (rodar de novo não trata em dobro), `trabalho/audio/antes-depois.mp3` para ouvir e `tratamento.json`. Nível por cliente em `padrao.md` › Áudio (`auto | leve | forte | desligado`).
- Voz e imagem continuam em sincronia: a extração segue os tempos do arquivo (o corte junta trechos AAC com amostras extras) e o atraso do RNNoise é compensado.
- Se o `cortado.mp4` foi alterado depois do tratamento, o `tratar_voz` para em vez de desfazer a alteração (`--fonte-atual` adota um vídeo novo).
- O DeepFilterNet é baixado na primeira vez que o `tratar_voz` precisa (instalações antigas também ganham), com SHA-256 conferido no Windows.
- `cortar` apaga o tratamento do corte anterior; `conferir` avisa quando a voz de um vídeo com fala não foi tratada (montagem não); `diagnostico` mostra o DeepFilterNet.

**Trilha e efeitos escolhidos pelo usuário, em todo vídeo**
- Novo script `escolher_sons`: página com 3–4 trilhas (puras e sob 15 s da fala real, no volume final) e 2–3 opções por tipo de efeito, com licença, BPM e selos "usado antes" / "o cliente não quer". Resumo da escolha pronto para copiar.
- `--registrar "Trilha 2, Whoosh B"` grava `escolha.json`, os créditos, a decisão no `projeto.md` e os arquivos em `padrao.md` › Áudio › `Usados`.
- A fase 6 passa a exigir a escolha antes do render, e o `renderizar` final para se ela faltar ou estiver velha; pedidos parciais de som também passam pela página.
- Testes automatizados em `skills/editar/testes/` (`python -m unittest discover -s skills/editar/testes`).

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
