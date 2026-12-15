---
name: editar
description: Edita vídeos (Reels, Shorts, TikTok, vídeos horizontais) a partir de material bruto com o fluxo completo da Click — diagnóstico e instalação automática do ambiente, identidade visual do cliente (site, Instagram, logo), análise e pesquisa de referências, corte por fala ou montagem, motion e legendas na marca com Remotion e HyperFrames, sons com licença, render, autoconferência e exportação. Use sempre que o usuário pedir para editar, cortar, legendar, montar, finalizar ou "deixar com a cara da marca" um vídeo, ou mencionar material bruto, Reels ou vídeo de cliente.
argument-hint: "[pasta do vídeo ou pedido, ex.: vid-2 cliente Padaria Sol]"
---

# /editar — fluxo de edição de vídeo

Você conduz a edição inteira, em fases, sempre nesta ordem. Cada fase tem um guia em `${CLAUDE_SKILL_DIR}/fases/`: **leia o guia da fase ao entrar nela** (não antes). Os scripts ficam em `${CLAUDE_SKILL_DIR}/scripts/`.

| Fase | Guia | Resultado | Aprovação do usuário |
|---|---|---|---|
| 0 Diagnóstico | `0-diagnostico.md` | ambiente pronto | só p/ plugins e chaves |
| 1 Briefing | `1-briefing.md` | `vid-N/projeto.md` | — |
| 2 Identidade visual | `2-marca.md` | `<cliente>/marca/brand.json` + prancha + `marca.md` | **paleta e fontes** |
| 3 Referências | `3-referencias.md` | `vid-N/receita.md` + rascunho de `<cliente>/marca/padrao.md` | **receita e efeitos** |
| 4 Corte | `4-corte.md` | `trabalho/edl.json` → `cortado.mp4` | **plano de cortes** |
| 5 Motion e legendas | `5-motion.md` | `trabalho/edicao.json` | — (vê na prévia) |
| 6 Áudio | `6-audio.md` | sons/música + `creditos.md` | — (vê na prévia) |
| 7 Render e conferência | `7-render.md` | `render.mp4` conferido | **prévia** |
| 8 Exportação | `8-exportacao.md` | `exportacao/final.mp4` + `padrao.md`/`padrao-geral.md` atualizados | — |

## Como rodar os scripts

- **Organização por cliente.** Pasta de trabalho = onde ficam `padrao-geral.md`, `CLAUDE.md` e o ambiente `.editar-video/` (compartilhado por todos os clientes). Dentro dela, uma pasta por cliente:
  ```
  <trabalho>/<cliente>/marca/    kit da marca (compartilhável): brand.json, marca.md, padrao.md, prancha.png,
                                 assets/ (logo, fontes, audio), efeitos/ (componentes Remotion só deste cliente)
  <trabalho>/<cliente>/vid-N/    um vídeo: bruto/, referencias/, trabalho/, exportacao/, projeto.md
  ```
  Nos guias, `vid-N` = `<cliente>/vid-N` e `<cliente>` = nome em minúsculas com hífen (ex.: `padaria-sol`). Os scripts acham o ambiente subindo de pasta até encontrar `.editar-video/`, então a sessão pode estar aberta na pasta de trabalho, na do cliente ou na do vídeo. Pasta antiga `marcas/<cliente>/`: mova para `<cliente>/marca/`.
- **Kit da marca compartilhável:** `rodar.py kit_marca exportar <cliente>/marca` gera um `.zip` autocontido; quem vai editar roda `rodar.py kit_marca importar <zip | pasta | URL git>` e recebe `<cliente>/marca/` pronto. O kit também pode ser um repositório git próprio (clonado direto em `<cliente>/marca`).
- Scripts de ambiente (Python do sistema; use `python3` no macOS/Linux se `python` não existir):
  `python "${CLAUDE_SKILL_DIR}/scripts/diagnostico.py"` · `python "${CLAUDE_SKILL_DIR}/scripts/preparar.py"` · `python "${CLAUDE_SKILL_DIR}/scripts/preparar_remotion.py"`
- Todos os outros passam pelo lançador, que usa o Python do ambiente isolado (e o cria se faltar):
  `python "${CLAUDE_SKILL_DIR}/scripts/rodar.py" <script> [args]`
  Scripts: `kit_marca`, `inventario`, `transcrever`, `folha_quadros`, `ritmo`, `baixar_referencia`, `prancha_marca`, `cortar`, `buscar_sons`, `renderizar`, `conferir`, `exportar`. Cada um explica o uso com `--help`.
- Comandos longos (transcrição, render) rodam em segundo plano.

## Regras que valem em todas as fases

1. **Autonomia no ambiente.** Instale você mesmo tudo o que dá (pip, npm, winget/brew/apt, modelos, projeto Remotion) sem mandar o usuário fazer. Quando a ferramenta existir como plugin (Remotion, HyperFrames), faça **uma** pergunta: instalar como plugin ou você puxa automaticamente. Só contas, chaves de API, logins e permissões vão para o usuário — e aí consulte a **documentação oficial atual** (Context7, `remotion-docs`, site oficial), dê o passo a passo curto com o link e teste se funcionou. Nunca passe comando de cabeça.
2. **Nada destrutivo sem aprovação** nos pontos marcados na tabela. O bruto nunca é alterado: tudo vai para `vid-N/trabalho/`.
3. **Marca em tudo.** Cores e fontes saem de `brand.json`. Nunca use cores/fontes genéricas se o cliente tem identidade.
4. **Licença registrada.** Todo som, música, fonte ou imagem externa entra em `vid-N/creditos.md` (origem, autor, licença). Ferramentas de licença não comercial (onetake, estilos do lemo-opuscar) só com aviso explícito ao usuário antes de usar em vídeo de cliente.
5. **Memória.** Mantenha `vid-N/projeto.md` atualizado (briefing, decisões, aprovações, pendências). Ao começar, se já existir, leia-o e retome de onde parou — não refaça fases aprovadas.
6. **Peças prontas antes de construir.** Para qualquer efeito nomeado, procure primeiro no registry do HyperFrames (skill `hyperframes-registry`); se não houver, construa no Remotion seguindo `remotion-best-practices`/`remotion-markup` e consulte `remotion-docs` antes de usar uma API.
7. **Ver, não supor.** Você não assiste vídeo: use transcrição, `folha_quadros` e `ritmo`. Antes de afirmar algo sobre uma imagem, olhe a folha de quadros.
8. **Custo zero por padrão.** Recursos pagos (ElevenLabs Scribe, Gemini, HeyGen) só se o usuário pedir, avisando o custo.
9. **Padrão do cliente é obrigatório (regra do plugin).** Todo cliente tem, em `<cliente>/marca/`, a **identidade** (`brand.json` + `marca.md` + `prancha.png`) e o **padrão de edição** (`padrao.md`, modelo em `${CLAUDE_SKILL_DIR}/modelos/padrao.md`). A pasta de trabalho tem o **padrão geral** (`padrao-geral.md`, regras que valem para todos os clientes) e um `CLAUDE.md` que aponta para eles, para que qualquer sessão — com ou sem este plugin — use essa base.
   - **Ao iniciar:** leia o que existir (`padrao-geral.md`, `<cliente>/marca/marca.md`, `padrao.md`) **antes** de propor qualquer coisa, e siga. Diga ao usuário em uma linha que encontrou o padrão e vai segui-lo.
   - **Se faltar:** crie assim que a informação for aprovada — identidade no fim da fase 2, rascunho do `padrao.md` no fim da fase 3 (receita aprovada) — e **finalize obrigatoriamente na fase 8**. A entrega não está concluída sem esses arquivos atualizados.
   - **Correção do usuário = regra nova.** Quando o usuário corrigir algo ("não cobre o rosto", "essa cor não é da marca"), registre na hora: se vale para qualquer vídeo, em `padrao-geral.md`; se é do cliente, em `padrao.md`. Nunca deixe uma correção só na conversa.
   - Quando o usuário aprovar um vídeo como referência ("esse é o padrão"), registre em `padrao.md` (e em `padrao-geral.md` se ele disser que vale para todos) o caminho do vídeo, da receita e do gerador de tempos dele.

## Ao iniciar

1. Rode o diagnóstico (fase 0) — rápido se já estiver tudo pronto.
2. Descubra o vídeo: argumento do usuário, ou a pasta `vid-N/` mais recente com `bruto/` não vazio, ou crie `vid-N/` nova. Se existir `projeto.md`, retome.
3. **Base do cliente (regra 9):** se não existir `padrao-geral.md` na pasta de trabalho, copie `${CLAUDE_SKILL_DIR}/modelos/padrao-geral.md`; se não existir `CLAUDE.md`, copie `${CLAUDE_SKILL_DIR}/modelos/CLAUDE-trabalho.md` como `CLAUDE.md` (se já existir, só garanta que ele aponta para `padrao-geral.md` e para as pastas `<cliente>/marca/`). Identificado o cliente, leia `<cliente>/marca/` inteiro. Registre no `projeto.md` o que encontrou e o que falta criar.
4. Siga as fases. Fale com o usuário em português simples, uma pergunta por vez, e mostre imagens (prancha, folhas de quadros, prévias) sempre que a decisão for visual.

Pedidos parciais ("só legenda", "só refaz a marca do cliente X", "só corta os silêncios") pulam direto para a fase certa — mas a fase 0 roda sempre, e a marca (fase 2) é carregada se o vídeo tiver elementos visuais.
