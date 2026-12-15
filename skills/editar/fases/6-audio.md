# Fase 6 — Áudio

Tudo entra no `edicao.json` (`sons`, `musica`) e toda origem/licença vai para `vid-N/creditos.md`.

## Efeitos sonoros — ordem de preferência
1. **@remotion/sfx** (sem chave): `{"arquivo":"remotion-sfx:whoosh","inicio":4.9,"volume":0.6}`. Nomes em kebab-case conforme https://www.remotion.dev/docs/sfx/ (whoosh, whip, page-turn, ui-switch, mouse-click, ding, shutter-modern…). **Confira a licença na página de cada som** (nem todos são CC0; muitos são memes — evite em vídeo de cliente) e registre.
2. **media-use do HyperFrames** (fontes grátis/locais; nunca as pagas da HeyGen sem o usuário autorizar). Baixe para `vid-N/trabalho/sons/`.
3. **Freesound**: `buscar_sons "whoosh transition" --vid vid-N --licenca cc0` → escolha → `--baixar ID,ID` (anota créditos sozinho). Precisa `FREESOUND_API_KEY` (grátis em https://freesound.org/apiv2/apply — ensine se faltar). Uso comercial da API tem termos próprios: avise.

Uso típico: whoosh/whip em transições e inserts, pop/click em textos que entram, impacto no gancho. Pouco e no tempo certo — nunca em todo corte. Volume 0.4–0.7 sob fala.

## Música
- Fontes: media-use do HyperFrames (grátis) → biblioteca com licença clara (ex.: Pixabay Music, YouTube Audio Library — confira a licença atual) → trilha enviada pelo usuário. Licença comercial obrigatória para cliente.
- Escolha pelo clima e BPM da receita (`ritmo <musica>` dá o BPM). Em montagem, os cortes já foram alinhados às batidas.
- `{"musica":{"arquivo":"trabalho/musica/x.mp3","volume":0.35,"volumeSobFala":0.08,"inicioFonte":0}}` — o modelo abaixa a música sozinho durante a fala (ducking pelos intervalos da transcrição).

## Voz
A voz original fica em primeiro plano. Se estiver com ruído/eco forte, avise; filtros simples do ffmpeg (`afftdn`, `highpass=f=80`) podem ser aplicados no `cortado.mp4` antes do render, com aprovação.

Loudness final (-14 LUFS, pico -1 dBTP) é feito na exportação.
