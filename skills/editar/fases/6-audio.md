# Fase 6 — Áudio

Tudo entra no `edicao.json` (`sons`, `musica`) e toda origem/licença vai para `vid-N/creditos.md`.

## Efeitos sonoros — ordem de preferência
0. **Biblioteca inclusa no HyperFrames** (`media-use/audio/assets/sfx/`, Pixabay Content License, uso comercial livre, sem chave): pop, whoosh, whoosh-short, impact-bass-1/2, chime, sparkle, click… Copie para `vid-N/trabalho/sons/`.
1. **@remotion/sfx** (sem chave): `{"arquivo":"remotion-sfx:whoosh","inicio":4.9,"volume":0.6}`. Nomes em kebab-case conforme https://www.remotion.dev/docs/sfx/ (whoosh, whip, page-turn, ui-switch, mouse-click, ding, shutter-modern…). **Confira a licença na página de cada som** (nem todos são CC0; muitos são memes — evite em vídeo de cliente) e registre.
2. **media-use do HyperFrames** (fontes grátis/locais; nunca as pagas da HeyGen sem o usuário autorizar). Baixe para `vid-N/trabalho/sons/`.
3. **Freesound**: `buscar_sons "whoosh transition" --vid vid-N --licenca cc0` → escolha → `--baixar ID,ID` (anota créditos sozinho). Precisa `FREESOUND_API_KEY` (grátis em https://freesound.org/apiv2/apply — ensine se faltar). Uso comercial da API tem termos próprios: avise.

Uso típico: whoosh/whip em transições e inserts, pop/click em textos que entram, impacto no gancho. Pouco e no tempo certo — nunca em todo corte. Volume 0.4–0.7 sob fala.

## Música
- Fontes: media-use do HyperFrames — catálogo da HeyGen com 10k+ faixas, **grátis com login** (`npx hyperframes auth status`; se não estiver logado, peça ao usuário `npx hyperframes auth login`): `npx hyperframes media-use resolve --type bgm --intent "<clima>" --project vid-N/trabalho/hf --json`. Meça onde a faixa começa a soar (astats) e use `inicioFonte` para não abrir no silêncio. Depois: → biblioteca com licença clara (ex.: Pixabay Music, YouTube Audio Library — confira a licença atual) → trilha enviada pelo usuário. Licença comercial obrigatória para cliente.
- Escolha pelo clima e BPM da receita (`ritmo <musica>` dá o BPM). Em montagem, os cortes já foram alinhados às batidas.
- `{"musica":{"arquivo":"trabalho/musica/x.mp3","volume":0.35,"volumeSobFala":0.08,"inicioFonte":0}}` — o modelo abaixa a música sozinho durante a fala (ducking pelos intervalos da transcrição).

## Voz
A voz fica em primeiro plano e já chega tratada da fase 4 (`tratar_voz`). Se o usuário achar o tratamento forte ou fraco, rode `tratar_voz vid-N/trabalho/cortado.mp4 --nivel leve|forte|desligado` e registre o nível em `padrao.md` › Áudio. Eco forte de sala não sai com o tratamento: avise.

Loudness final (-14 LUFS, pico -1 dBTP) é feito na exportação.

## Tela final só com música
O encerramento não leva **nenhum** áudio do vídeo original. Com `duracaoExtra` (fase 4/5) isso já sai certo. Se houver sobra de gravação sob a tela final, silencie o `cortado.mp4` a partir do fim da última palavra (`-af afade=t=out:st=<fim>:d=0.1`, vídeo em `-c:v copy`) e confira com `volumedetect` (≈ -91 dB).

Pedidos de tirar um som específico ("tira o som dessa palavra") também valem como regra do cliente: registre em `padrao.md`.
