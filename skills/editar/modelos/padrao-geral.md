# Padrão geral de edição

> Regras que valem para **todos** os clientes desta pasta de trabalho. Criado pelo /editar a partir do modelo do plugin; toda correção do usuário que valha para qualquer vídeo entra aqui na hora (com data). O padrão de cada cliente fica em `<cliente>/marca/padrao.md`.

## Composição
- **Nada cobre o rosto de quem fala.** Palavras gigantes, carimbos, cards e títulos ficam **abaixo do queixo** (≈ 50% da altura para baixo em 9:16). Confira a posição **com o zoom aplicado** naquele trecho.
- **Tela dividida = pessoa recortada na frente do painel**, cabeça inteira (nunca cortar o topo da cabeça). O recorte (`remove-background`) vai por cima do painel; o conteúdo do painel desvia da cabeça. Alternativa sem recorte (vídeos longos): `layout: "bloco"`, com o vídeo condensado num bloco embaixo e o painel na largura toda em cima.
- Durante a tela dividida a pessoa está na metade de baixo: **a legenda sai** (o texto vai para o painel de cima).
- Frase de impacto em tela cheia: fundo da marca + pessoa recortada **na frente**, texto abaixo do rosto. Nunca desfocar/cobrir o rosto enquanto a pessoa fala.
- Respeite a área segura do Reels: nada essencial nos ~15% de baixo nem na faixa direita.

## Legenda
- **Sempre centralizada**: a palavra só ocupa espaço quando é dita (sem espaço reservado para palavras futuras).
- Palavra-chave com o destaque da marca (cor ou tarja) — **só cores da marca**; nunca invente cor a partir de um post isolado.
- Palavra que já aparece em destaque gráfico naquele trecho (carimbo, palavra gigante, cartela) sai da legenda.
- Palavras de ligação podem sair da legenda quando o usuário pedir ("de", "que"…), sem mexer no áudio.

## Ritmo
- Plano único de fala: o "corte" vem de **mudança visual a cada 2–3 s** (zoom, tela dividida, cartela, palavra gigante).
- Estrutura que funcionou: gancho (zooms + palavra gigante) → contraste em tela dividida → virada com carimbo → reflexão em tela dividida → frase-tese em tela cheia → encerramento com logo + CTA + @.

## Áudio
- Efeitos sonoros discretos (pop nas palavras gigantes, whoosh nas trocas, impacto no carimbo, chime no encerramento); tire qualquer um que o usuário pedir.
- **Tela final só com música**: sem nenhum áudio do vídeo original no encerramento (use `duracaoExtra` no `edicao.json` em vez de deixar sobra de gravação).
- Música sob a fala (ducking automático), sobe no encerramento. Exportação a -14 LUFS.
- Voz por IA: ElevenLabs pelo conector (1ª opção) · Gemini pelo `.env` (alternativa) · nunca modelos locais. Anote aqui se o usuário recusou alguma.
- Voz gravada sempre tratada (`tratar_voz`: ruído, presença, volume constante). Trilha e efeitos escolhidos pelo usuário, ouvindo as opções, em todo vídeo.

## Corte
- Antes de fechar o plano, confira **pela energia do áudio** o fim das palavras nas bordas dos cortes: o Whisper às vezes marca o fim cedo e o corte come a última sílaba.

## Histórico de correções
- AAAA-MM-DD — (vid de origem) correção registrada
