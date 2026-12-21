# Fase 3 — Referências e pesquisa de efeitos

Resultado: `vid-N/receita.md` (modelo em `${CLAUDE_SKILL_DIR}/modelos/receita.md`), aprovada pelo usuário.

## 3.0 Padrão do cliente e variação (regras 9 e 10)
Se `<cliente>/marca/padrao.md` existe, a parte **Fixo** vale sempre (identidade, legenda base, posições, CTA, tom, "não fazer"). O estilo de edição **não** é copiado do último vídeo: rode
`python "${CLAUDE_SKILL_DIR}/scripts/rodar.py" variar_estilo <cliente> --atual vid-N`
e veja o que os últimos vídeos usaram em cada eixo (gancho, estrutura, ritmo, legenda, transições, efeitos, b-roll, trilha, sons) e o que ainda não foi usado. Monte este vídeo combinando o **Repertório** do cliente com o que as referências novas (3.1–3.2) trouxerem, de forma que fique visivelmente diferente do anterior. Busque referências com estilo diferente do último vídeo. Se não existe `padrao.md`, a receita aprovada nesta fase vira o rascunho dele (3.5).

## 3.1 Referências do usuário
- Arquivos em `vid-N/referencias/`: use direto.
- Links: `python "${CLAUDE_SKILL_DIR}/scripts/rodar.py" baixar_referencia <url...> --destino vid-N/referencias`. Sem login e sem navegador funcionam TikTok, YouTube/Shorts e anúncios da Biblioteca de Anúncios da Meta (link `facebook.com/ads/library/?id=…` ou só o número do anúncio).
- **Nunca abra o Instagram (nem outro site) no navegador para logar, e nunca descarte uma referência em silêncio.** Se o script responder `PEDE_LOGIN` (Instagram quase sempre pede), siga esta ordem:
  1. **Conector da Meta**: se `ads_library_search` existir (procure com ToolSearch), busque o perfil/marca ou o tema do link (`search_terms`, `countries: ["BR"]`, `ad_active_status: "ACTIVE"`) e baixe os anúncios em vídeo com `baixar_referencia <id>` (`SEM_VIDEO` = anúncio de imagem, pule). Exige conta de anúncios ativa.
  2. **Mesmo perfil em outra plataforma**: muitos perfis postam o mesmo vídeo no TikTok ou YouTube Shorts (`buscar_referencias --tiktok @perfil` / `--youtube @perfil`).
  3. **Peça ao usuário**, numa linha, o arquivo (download ou gravação de tela do Reels em `vid-N/referencias/`) e siga com o que já tem.
  Diga ao usuário o que aconteceu com cada link (baixado, substituído por X, aguardando arquivo).
- Para cada referência:
  - `ritmo <arquivo>` → planos, plano médio, cortes/min, BPM, picos e respiros de energia (método inspirado no onetake: onde acelera, onde respira). Olhe o `.ritmo.png`.
  - `folha_quadros <arquivo> --n 16` e, nos picos, `folha_quadros --tempos ...` para ver o que acontece ali.
  - `transcrever <arquivo>` se tiver fala (estrutura do roteiro: gancho, desenvolvimento, CTA, duração de cada parte).
- Anote: ritmo de corte, estilo e posição das legendas, zooms, textos na tela, transições, uso de b-roll, sons (whoosh em cortes? música de fundo?), gancho dos 3 primeiros segundos.

## 3.2 Referências que você mesmo busca
Faça **sempre**, mesmo quando o usuário mandou referências (elas dizem o que ele quer; a busca mostra o que está funcionando no nicho). Meta: 3–5 vídeos bons, curtos e do mesmo formato do vídeo.
1. **Biblioteca de Anúncios da Meta** (Instagram/Facebook, melhor fonte para o nicho do cliente): veja se o conector existe (ToolSearch `ads_library_search`).
   - Existe: busque pelo nicho/serviço do cliente e pelos concorrentes de `marca.md` (`countries: ["BR"]`, `ad_active_status: "ACTIVE"`, `limit` 10–25). Anúncios ativos há mais tempo tendem a ser os que dão resultado. Baixe os de vídeo com `baixar_referencia <id...>`.
   - Não existe: ofereça **uma vez por cliente** ("Posso buscar anúncios em vídeo do seu nicho na Biblioteca de Anúncios da Meta se você ligar o conector da Meta; precisa de conta de anúncios ativa. Quer?"). Recusou ou sem resposta: siga sem ele e anote em `padrao.md` › Perfis de referência (`Meta: não`) para não perguntar de novo.
2. **TikTok e YouTube Shorts** (sem login): `rodar.py buscar_referencias --termo "<nicho/tema>" --tiktok @perfil --youtube @canal --destino vid-N/referencias`. Use os perfis de `padrao.md` › Perfis de referência; o `--termo` busca no YouTube e serve melhor para estilo de edição ("edição dinâmica reels", "legenda animada") do que para nicho.
3. **Já baixadas para este cliente**: `buscar_referencias --locais <cliente>` lista as referências de vídeos anteriores (com a origem), para reaproveitar sem baixar de novo.
Leia `candidatos.md`, escolha pelos títulos/visualizações, baixe com `baixar_referencia` e analise como em 3.1. Mostre ao usuário as escolhidas (folha de quadros + o que levar de cada uma) junto com a receita. Perfis que renderam boas referências vão para `padrao.md` › Perfis de referência.

## 3.3 Pesquisa própria de efeitos
Para cada efeito que o usuário pediu — e para 2–3 que **você propõe** a partir das referências e do objetivo:
1. Procure primeiro peça pronta no **registry do HyperFrames** (skill `hyperframes-registry`, ex.: transições, kinetic type, títulos, overlays sociais).
2. Pesquise na web exemplos do efeito (WebSearch; vídeos do YouTube/TikTok com `baixar_referencia` + `folha_quadros` nos trechos do efeito).
3. Para copiar um efeito específico de uma referência, considere a skill `reverse-any-video` do HyperFrames.
4. Monte uma folha comparativa (quadros dos exemplos) e descreva 2–3 versões **já com cores e fontes da marca**. Esboço estático: um quadro renderizado (`npx remotion still` do efeito, ou HTML/print) — anime só a opção escolhida.

## 3.4 Receita
Escreva `receita.md` respeitando `padrao-geral.md` (ex.: nada sobre o rosto — já planeje cada elemento **abaixo do queixo** e telas divididas com a pessoa recortada na frente): ritmo alvo (plano médio, cortes/min, onde acelerar/respirar), estrutura (gancho → … → CTA), legenda (do brand.json + ajustes), lista de efeitos escolhidos com tempo aproximado e fonte (registry HyperFrames / Remotion custom), sons, música (clima, BPM), formato final. Preencha a **Assinatura de estilo** (um valor por eixo) e rode `variar_estilo <cliente> --atual vid-N --conferir`: com `PARECIDO_DEMAIS`, troque os eixos apontados antes de mostrar. Mostre ao usuário a receita com uma linha do que muda em relação ao último vídeo ("último: pergunta + lista, médio; este: antes e depois + storytelling, acelerado") e peça OK. Se o usuário pedir para repetir o estilo, registre o pedido em `projeto.md` e siga.

Opcionais (avise licença/custo antes):
- Abertura/vinheta artística → skill `lemo-opuscar` (estilos **CC BY-NC**: não comercial).
- Filme de lançamento a partir de telas do produto → **onetake** (licença **não comercial**; uso com cliente exige a versão Pro paga). Por padrão, use só o método de análise de energia acima.

## 3.5 Rascunho do padrão do cliente (regra 9)
Receita aprovada e o cliente ainda não tem `<cliente>/marca/padrao.md`? Crie agora a partir de `${CLAUDE_SKILL_DIR}/modelos/padrao.md` com a identidade, a legenda base e o CTA em **Fixo** e a estrutura, o ritmo e os efeitos aprovados em **Repertório**. Ele é finalizado na fase 8.
