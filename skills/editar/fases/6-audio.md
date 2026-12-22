# Fase 6 — Áudio

Tudo entra no `edicao.json` (`sons`, `musica`) e toda origem/licença vai para `vid-N/creditos.md`.

## Escolha do usuário — obrigatória, em todo vídeo
O usuário escolhe a trilha e os efeitos **ouvindo**; você não decide sozinho e **não renderiza sem a escolha**.
1. **Candidatos.** Com as fontes abaixo, separe **3–4 trilhas** no clima e BPM da receita (meça `inicioFonte` para não abrir no silêncio) e **2–3 opções por tipo de efeito** que a edição usa (ex.: Whoosh nas transições, Pop nos textos, Impacto no gancho). Leia `padrao.md` › Áudio: o que está em `- Não quer:` não entra; o que está em `- Usados:` pode voltar (aparece marcado), mas **a trilha dos últimos 3 vídeos e o conjunto de efeitos do vídeo anterior não se repetem** (regra 10; veja `variar_estilo <cliente> --atual vid-N`, eixos trilha e sons). Prefira clima/BPM diferentes do último vídeo. Baixe tudo para `vid-N/trabalho/musica/` e `vid-N/trabalho/sons/`.
2. **`trabalho/sons/candidatos.json`** — preencha a licença de cada item (sem ela, o som entra com o aviso "confira antes de publicar"):
   ```json
   {"trilhas": [{"arquivo": "trabalho/musica/a.mp3", "nome": "Upbeat Corporate", "licenca": "Pixabay Content License",
                 "origem": "https://…", "autor": "…", "inicioFonte": 2.4, "bpm": 118}],
    "efeitos": [{"categoria": "Whoosh", "arquivo": "trabalho/sons/whoosh.mp3", "nome": "whoosh", "licenca": "…",
                 "origem": "…", "autor": "…"}]}
   ```
3. **Página:** `escolher_sons vid-N` gera `trabalho/sons/escolha.html` (cada trilha pura e **sob 15 s da fala real** no volume em que vai ficar; efeitos com player; selos "usado antes"/"o cliente não quer"). Sirva a pasta em segundo plano — `python -m http.server 8765 --bind 127.0.0.1 --directory vid-N/trabalho/sons` (porta ocupada → use outra) — e abra `http://127.0.0.1:<porta>/escolha.html` no painel do navegador; confira que o título da página nomeia o cliente e o vídeo certos (aberta como arquivo, o painel desliga o resumo e o botão Copiar). Pare o servidor depois da escolha.
4. **Pergunte** qual trilha e quais efeitos. Vale o resumo copiado da página ou texto livre ("trilha 2, whoosh b", "sem trilha"). "Quero algo mais animado/calmo" → volte ao passo 1 com o novo clima.
5. **Registre:** `escolher_sons vid-N --registrar "<resposta>"` → `trabalho/sons/escolha.json`, créditos em `creditos.md`, linha em `projeto.md` e os arquivos em `padrao.md` › Áudio › `- Usados:`. Se o usuário vetar um som, acrescente-o em `- Não quer:`. Atualize `trilha` e `sons` na Assinatura de estilo de `receita.md` com o que foi escolhido.
6. Só então monte `sons` e `musica` no `edicao.json` com os arquivos de `escolha.json` (posições e volumes como abaixo).

Pedidos parciais de som ("só troca a música") também passam pela página.

## Licença: avise, não bloqueie
Use o que o usuário escolher, de qualquer fonte. A licença é um **adendo**: aparece na página, vai para `creditos.md` e, se tiver restrição ou dúvida, você diz em uma linha ao registrar a escolha e de novo na entrega. Não tire opções da página nem pare o render por causa dela. Referência em 12/2026 (confira se mudou): **Mixkit** — efeitos livres para uso comercial, música livre para anúncio online (não TV nem rádio), sem crédito; **HeyGen** — o plano grátis fala em uso não comercial e não detalha o catálogo de sons.

## Efeitos sonoros — ordem de preferência
0. **Biblioteca inclusa no HyperFrames** (`media-use/audio/assets/sfx/`, Pixabay Content License, uso comercial livre, sem chave): pop, whoosh, whoosh-short, impact-bass-1/2, chime, sparkle, click… Copie para `vid-N/trabalho/sons/`.
1. **@remotion/sfx** (sem chave): `{"arquivo":"remotion-sfx:whoosh","inicio":4.9,"volume":0.6}`. Nomes em kebab-case conforme https://www.remotion.dev/docs/sfx/ (whoosh, whip, page-turn, ui-switch, mouse-click, ding, shutter-modern…). **Confira a licença na página de cada som** (nem todos são CC0; muitos são memes — evite em vídeo de cliente) e registre.
2. **Mixkit** (grátis, sem chave): `buscar_sons whoosh --vid vid-N` → escolha → repita com `--baixar ID,ID` (anota créditos sozinho). Busque em inglês, uma ou duas palavras.
3. **HeyGen** (media-use do HyperFrames, ou `search_audio_sounds` com `type: sound_effects` se o conector estiver ligado). Buscar no catálogo é grátis; geração paga só com o usuário autorizando. Baixe para `vid-N/trabalho/sons/`.
   Misture Mixkit e HeyGen na mesma página: 2–3 opções por tipo, de fontes diferentes.
4. **Freesound**: `buscar_sons "whoosh transition" --fonte freesound --vid vid-N --licenca cc0` → escolha → `--baixar ID,ID` (anota créditos sozinho). Precisa `FREESOUND_API_KEY` (grátis em https://freesound.org/apiv2/apply — ensine se faltar). Uso comercial da API tem termos próprios: avise.

Uso típico: whoosh/whip em transições e inserts, pop/click em textos que entram, impacto no gancho. Pouco e no tempo certo — nunca em todo corte. Volume 0.4–0.7 sob fala.

## Música
- Fontes: combine **HeyGen e Mixkit** nas 3–4 trilhas da página. **Mixkit** (sem login): `buscar_sons happy --tipo musica --vid vid-N` → `--baixar ID`. **HeyGen**: `search_audio_sounds` se o conector estiver ligado, ou media-use do HyperFrames — catálogo com 10k+ faixas, **grátis com login** (`npx hyperframes auth status`; se não estiver logado, peça ao usuário `npx hyperframes auth login`): `npx hyperframes media-use resolve --type bgm --intent "<clima>" --project vid-N/trabalho/hf --json`. Meça onde a faixa começa a soar (astats) e use `inicioFonte` para não abrir no silêncio. Depois: → biblioteca com licença clara (ex.: Pixabay Music, YouTube Audio Library — confira a licença atual) → trilha enviada pelo usuário.
- Escolha pelo clima e BPM da receita (`ritmo <musica>` dá o BPM). Em montagem, os cortes já foram alinhados às batidas.
- `{"musica":{"arquivo":"trabalho/musica/x.mp3","volume":0.35,"volumeSobFala":0.08,"inicioFonte":0}}` — o modelo abaixa a música sozinho durante a fala (ducking pelos intervalos da transcrição).

## Voz
A voz fica em primeiro plano e já chega tratada da fase 4 (`tratar_voz`). Narração por IA vem pronta do `narrar` (`narracao.md`) e não passa pelo tratamento. Se o usuário achar o tratamento forte ou fraco, rode `tratar_voz vid-N/trabalho/cortado.mp4 --nivel leve|forte|desligado` e registre o nível em `padrao.md` › Áudio. Eco forte de sala não sai com o tratamento: avise.

Loudness final (-14 LUFS, pico -1 dBTP) é feito na exportação.

## Tela final só com música
O encerramento não leva **nenhum** áudio do vídeo original. Com `duracaoExtra` (fase 4/5) isso já sai certo. Se houver sobra de gravação sob a tela final, silencie o **`cortado.sem-tratamento.mp4`** a partir do fim da última palavra (`-af afade=t=out:st=<fim>:d=0.1`, vídeo em `-c:v copy`), rode `tratar_voz` de novo com o mesmo `--nivel` (de `trabalho/audio/tratamento.json`) e confira o `cortado.mp4` com `volumedetect` (≈ -91 dB). Editar só o `cortado.mp4` faz o `tratar_voz` parar com erro na próxima vez, para não desfazer a edição.

Pedidos de tirar um som específico ("tira o som dessa palavra") também valem como regra do cliente: registre em `padrao.md`.
