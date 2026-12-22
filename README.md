# editar-video-plugin

Plugin do Claude Code para edição de vídeo, com as skills `editar`, `marca`, `legendar` e `cortar`.

**Do material bruto ao Reels pronto, com a cara da marca.** Um plugin do [Claude Code](https://code.claude.com) que conduz a edição de vídeo inteira em fases: prepara o ambiente sozinho, estuda a identidade visual do cliente (site, Instagram, logo), analisa e pesquisa referências, corta por fala ou por montagem, aplica motion e legendas nas cores e fontes da marca, coloca sons com licença registrada, renderiza, confere o próprio resultado e exporta.

> [English version](README.en.md)

## Skills

| Comando | Para quê |
|---|---|
| `/editar-video:editar` | Vídeo completo, do bruto à exportação, nas 9 fases abaixo |
| `/editar-video:marca` | Criar, atualizar, conferir, importar ou exportar o kit de marca de um cliente, sem editar vídeo |
| `/editar-video:legendar` | Só legendas na marca (vídeo + `.srt`), sem mexer no corte |
| `/editar-video:cortar` | Só corte: silêncios, vícios, erros e retakes, ou montagem de takes |

Não precisa decorar: pedindo em palavras ("legenda esse vídeo", "importa o kit da marca que me mandaram"), o Claude escolhe a skill certa. Todas leem as mesmas regras (`skills/editar/regras.md`), então uma correção vale para todas.

## O fluxo completo (`/editar`)

| Fase | O que acontece | Você aprova? |
|---|---|---|
| 0. Diagnóstico | Verifica e **instala sozinho** Node, ffmpeg, Python, Whisper, yt-dlp, projeto Remotion, CLI do HyperFrames | só plugins, conectores e chaves |
| 1. Briefing | Olha o material, pergunta só o que falta (formato, duração, objetivo, CTA) | — |
| 2. Identidade visual | Lê cores e fontes reais do site, analisa o Instagram, monta o `brand.json` e uma prancha | ✅ paleta e fontes |
| 3. Referências | Baixa referências por link (TikTok, YouTube e anúncios da Meta, sem login), **busca referências sozinho** no nicho do cliente, **varia o estilo** em relação aos últimos vídeos do cliente, mede ritmo, energia e batida, **pesquisa efeitos** e propõe versões na marca | ✅ receita |
| 4. Corte | **Fala:** transcrição palavra a palavra, tira vícios, repetições e silêncios. **Montagem:** escolhe planos e corta na batida. Depois, **trata a voz** sempre: tira ruído, dá presença, deixa o volume constante (com antes e depois para ouvir) | ✅ plano de cortes |
| 4b. Narração por IA | Para vídeo sem voz gravada: gera 2–3 vozes na ElevenLabs (ou Gemini) e sincroniza cada palavra com o motion | ✅ roteiro e voz |
| 5. Motion e legendas | Legendas por palavra, títulos, chamadas, logo, zoom, b-roll; peças prontas do HyperFrames | (na prévia) |
| 6. Áudio | Página com 3–4 trilhas (puras e sob a fala real) e opções de efeitos: **o usuário escolhe ouvindo**; sons da Mixkit e da HeyGen, com licença e créditos anotados; música abaixa sozinha na fala | ✅ trilha e efeitos |
| 7. Render e conferência | Prévia, render final, checagem de cada corte, legendas, cores e volume (até 3 rodadas) | ✅ prévia |
| 8. Exportação | MP4 a -14 LUFS, `.srt`, créditos e **padrão do cliente atualizado** | — |

Nada é cortado ou renderizado sem a sua aprovação, e o material bruto nunca é alterado.

## Requisitos

- **Claude Code** (app desktop recomendado: o navegador embutido é usado para ler o site e o Instagram do cliente).
- Windows 10+, macOS ou Linux. **Python 3.10+**, **Node 22+** e **ffmpeg** são instalados pelo próprio Claude se faltarem (winget, Homebrew ou apt).
- Cerca de 1,5 GB livres (modelo Whisper e projeto Remotion).
- Plugins recomendados (o Claude pergunta se você quer instalar como plugin ou se ele puxa automaticamente):
  - [Remotion](https://www.remotion.dev/docs/agents/claude-code-plugin)
  - [HyperFrames](https://github.com/heygen-com/hyperframes)

## Instalação

No Claude Code:

```
/plugin marketplace add clickdigital-web/editar-video-plugin
/plugin install editar-video@click-video
```

Ou pelo terminal:

```
claude plugin marketplace add clickdigital-web/editar-video-plugin
claude plugin install editar-video@click-video
```

Depois rode `/reload-plugins`, ou reinicie o Claude Code.

### Ligue a atualização automática (recomendado)

O Claude Code deixa a atualização automática **desligada** em marketplaces de terceiros, e o marketplace não consegue ligar isso por você. Sem ela, o plugin fica na versão instalada e nenhum aviso aparece quando sai uma nova. Ligue uma vez, de um destes jeitos:

- **Pedindo ao Claude:** "liga a atualização automática do marketplace click-video no meu `~/.claude/settings.json`".
- **No terminal do Claude Code:** `/plugin` → **Marketplaces** → `click-video` → ligue a atualização automática (auto-update).
- **No arquivo `~/.claude/settings.json`**, com `"autoUpdate": true` ao lado de `source` (se o arquivo já tiver outros itens, junte em vez de substituir):

```json
{
  "extraKnownMarketplaces": {
    "click-video": {
      "source": { "source": "github", "repo": "clickdigital-web/editar-video-plugin" },
      "autoUpdate": true
    }
  }
}
```

Esse bloco também pode ser colado **antes** da instalação. Depois rode os dois comandos de instalação acima, e o plugin já começa com a atualização automática ligada.

### Atualizar na mão

```
claude plugin marketplace update click-video
claude plugin update editar-video@click-video
```

Rode nessa ordem: o primeiro comando busca a lista de versões, o segundo atualiza o plugin. Depois abra uma sessão nova. Se reinstalar e a versão continuar antiga, faltou o primeiro comando.

## Primeiro uso

1. Crie uma pasta de trabalho, por exemplo `Documentos/videos`, e abra o Claude Code nela.
2. Coloque o material em `vid-1/bruto/`. Referências, se houver, vão em `vid-1/referencias/` (ou mande links). Links do Instagram pedem login: o agente busca o mesmo criativo na Biblioteca de Anúncios da Meta (com o conector da Meta ligado), no TikTok/YouTube, ou pede o arquivo — sem senha e sem navegador.
3. Peça: **`/editar-video:editar vid-1, cliente Padaria Sol, site padariasol.com.br, @padariasol`**, ou simplesmente "edita o vídeo da pasta vid-1".

O Claude prepara o ambiente (na primeira vez leva alguns minutos e baixa cerca de 500 MB) e segue as fases.

### Estrutura da pasta de trabalho

```
videos/
  .env                 chaves opcionais (veja .env.example)
  CLAUDE.md            aponta qualquer sessão para os padrões abaixo
  padrao-geral.md      regras de edição que valem para todos os clientes
  .editar-video/       ambiente gerado automaticamente (Python, modelos, projeto Remotion)
  <cliente>/            uma pasta por cliente (ex.: padaria-sol/)
    marca/             KIT DA MARCA (compartilhável): brand.json, marca.md, padrao.md, prancha.png,
                       assets/ (logo, fontes, áudios aprovados), efeitos/ (componentes só deste cliente)
    vid-1/
      bruto/           material original (nunca alterado)
      referencias/     referências do vídeo
      trabalho/        transcrições, análises, edl.json, edicao.json, renders
      exportacao/      final.mp4, final.srt, creditos.md
      projeto.md       memória do vídeo: decisões, aprovações, pendências
```

As marcas e os padrões ficam salvos: no próximo vídeo do mesmo cliente, a identidade e o estilo aprovado já estão prontos. Criar e atualizar `marca.md`, `padrao.md` e `padrao-geral.md` é obrigatório em todo projeto (regra 9): se faltar, o /editar cria depois da aprovação e finaliza na exportação, e toda correção sua vira regra registrada.

**Compartilhar a marca de um cliente** com outra pessoa que também usa o plugin:

```
python rodar.py kit_marca exportar padaria-sol/marca          # gera padaria-sol-marca-AAAA-MM-DD.zip
python rodar.py kit_marca importar padaria-sol-marca-....zip  # do outro lado: cria padaria-sol/marca/
```

O kit também pode morar num repositório git (privado) ou numa pasta compartilhada: `importar` aceita zip, pasta ou URL git. Peça ao Claude "importa o kit da marca X" que ele roda isso.

## Custos

**Tudo funciona de graça por padrão.** O Whisper roda local, e o Remotion, o HyperFrames e o ffmpeg rodam na sua máquina.

| Opcional | Para quê | Custo |
|---|---|---|
| ElevenLabs (conector no Claude) | Narração por IA em vídeos sem voz gravada: 1ª opção | Cota grátis mensal, com login e sem chave. Uso comercial só nos planos pagos |
| Gemini (`GEMINI_API_KEY`) | Narração por IA: alternativa à ElevenLabs | Pago por uso (centavos por vídeo) |
| ElevenLabs Scribe | Transcrição mais fiel a "ãh", "né" e risadas | Pago por hora de áudio. A cota grátis não permite uso comercial |
| Freesound API | Mais efeitos sonoros | Chave grátis. O uso comercial da API tem termos próprios |
| Gemini (gbro-collage-broll) | B-roll gerado em estilo colagem | Pago por uso |
| Remotion | Composição e render | Grátis para pessoa física e empresas de até 3 pessoas. Acima disso, [licença de empresa](https://www.remotion.dev/docs/license) |

As chaves vão no `.env` da pasta de trabalho (modelo em [.env.example](.env.example)). O Claude só pede uma chave quando o recurso é necessário e ensina como criá-la.

## Licenças de terceiros: atenção

- **Sons, músicas e vozes:** cada arquivo tem a própria licença. O plugin usa o que você escolher, registra origem, autor e licença em `creditos.md` e avisa quando há restrição; a decisão de publicar é sua. Alguns sons do `@remotion/sfx` são memes sem licença livre; evite usá-los em vídeo de cliente.
- **[onetake](https://github.com/feitangyuan/onetake):** licença **não comercial**. Usamos só o método de análise de energia, nenhum código. Para usar a ferramenta com clientes, é preciso a versão Pro.
- **[lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar):** os estilos são **CC BY-NC (não comercial)**. O plugin avisa antes de usar.
- **Fontes comerciais** do cliente só entram se você tiver o arquivo e a licença. Senão, o plugin propõe uma alternativa gratuita.

## Como funciona por dentro

- `skills/editar/SKILL.md`: o fluxo completo (fases).
- `skills/editar/regras.md`: núcleo comum — organização por cliente, scripts e as 9 regras, lido por todas as skills.
- `skills/marca/`, `skills/legendar/`, `skills/cortar/`: entradas curtas para pedidos parciais; usam os guias e scripts de `skills/editar/`.
- `skills/editar/fases/`: um guia por fase, carregado só quando a fase chega.
- `skills/editar/scripts/`: scripts em Python, multiplataforma. Todos aceitam `--help`.
  - `diagnostico`, `preparar`, `preparar_remotion`: ambiente.
  - `inventario`, `transcrever`, `folha_quadros`, `ritmo`, `baixar_referencia`, `buscar_referencias`, `variar_estilo`: análise, referências e variação de estilo entre vídeos.
  - `prancha_marca`, `kit_marca`: marca e kit compartilhável.
  - `cortar`: aplica o `edl.json`.
  - `tratar_voz`: tratamento da voz depois do corte (DeepFilterNet, ou o filtro RNNoise do ffmpeg com o modelo em `modelos/rnnoise/`).
  - `recortar_trechos`: recorte de fundo só nos trechos que usam a pessoa recortada.
  - `renderizar`: monta as props e renderiza no Remotion em blocos com cache (`blocos.py`): num ajuste, só os trechos afetados são renderizados de novo.
  - `narrar`: narração por IA (opções de voz, página de escolha e tempo de cada palavra).
  - `buscar_sons`: trilhas e efeitos da Mixkit; efeitos do Freesound.
  - `escolher_sons`: página para o usuário ouvir e escolher trilha e efeitos, e registro da escolha.
  - `conferir`, `exportar`: conferência e exportação.
- `skills/editar/modelos/`: `brand.json`, `projeto.md`, `receita.md`, o extrator de marca para o navegador e o projeto-modelo do Remotion (composição `Edicao`, legendas, elementos e pasta `efeitos/` para efeitos personalizados).

## Créditos e inspirações

Este plugin reúne ideias e métodos destes projetos (sem redistribuir o código deles):

- [browser-use/video-use](https://github.com/browser-use/video-use): método de corte por transcrição, regras de corte, autoconferência.
- [digitalsamba/agent-video-toolkit](https://github.com/digitalsamba/agent-video-toolkit): sistema de marca por cliente.
- [Remotion](https://www.remotion.dev) e o [plugin para Claude Code](https://www.remotion.dev/docs/agents/claude-code-plugin): composição, legendas e sons.
- [HyperFrames](https://github.com/heygen-com/hyperframes): registry de blocos e media-use.
- [onetake](https://github.com/feitangyuan/onetake): ideia da análise de energia da referência.
- [gbro-collage-broll](https://github.com/pyang5166/gbro-collage-broll) e [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar): integrações opcionais.

## Contribuindo

Issues e pull requests são bem-vindos. Para testar localmente:

```
claude --plugin-dir ./editar-video-plugin
claude plugin validate ./editar-video-plugin
```

## Licença

[MIT](LICENSE) © Click
