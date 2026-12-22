# Núcleo comum do plugin (vale para todas as skills)

Todas as skills do plugin (`editar`, `marca`, `legendar`, `cortar`) leem este arquivo antes de começar. Os guias das fases, os scripts e os modelos ficam nesta pasta (`skills/editar/`). **Nos guias, `${CLAUDE_SKILL_DIR}` significa esta pasta** — numa skill irmã, troque por `${CLAUDE_SKILL_DIR}/../editar`.

## Organização e scripts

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
  Scripts: `kit_marca`, `inventario`, `transcrever`, `folha_quadros`, `ritmo`, `baixar_referencia`, `buscar_referencias`, `variar_estilo`, `prancha_marca`, `cortar`, `tratar_voz`, `recortar_trechos`, `narrar`, `buscar_sons`, `escolher_sons`, `renderizar`, `conferir`, `exportar`. Cada um explica o uso com `--help`.
- Comandos longos (transcrição, render) rodam em segundo plano.

## Regras que valem em todas as fases

1. **Autonomia no ambiente.** Instale você mesmo tudo o que dá (pip, npm, winget/brew/apt, modelos, projeto Remotion) sem mandar o usuário fazer. Quando a ferramenta existir como plugin (Remotion, HyperFrames), faça **uma** pergunta: instalar como plugin ou você puxa automaticamente. Só contas, chaves de API, logins e permissões vão para o usuário — e aí consulte a **documentação oficial atual** (Context7, `remotion-docs`, site oficial), dê o passo a passo curto com o link e teste se funcionou. Nunca passe comando de cabeça.
2. **Nada destrutivo sem aprovação** nos pontos marcados na tabela. O bruto nunca é alterado: tudo vai para `vid-N/trabalho/`.
3. **Marca em tudo.** Cores e fontes saem de `brand.json`. Nunca use cores/fontes genéricas se o cliente tem identidade.
4. **Licença: registrar e avisar, sem bloquear.** Todo som, música, voz, fonte ou imagem externa entra em `vid-N/creditos.md` (origem, autor, licença). Use sempre o que o usuário escolher; restrição ou licença não confirmada vira um aviso de uma linha, nunca motivo para recusar ou parar o vídeo. Ferramentas de licença não comercial (onetake, estilos do lemo-opuscar) só com aviso explícito ao usuário antes de usar em vídeo de cliente.
5. **Memória.** Mantenha `vid-N/projeto.md` atualizado (briefing, decisões, aprovações, pendências). Ao começar, se já existir, leia-o e retome de onde parou — não refaça fases aprovadas.
6. **Peças prontas antes de construir.** Para qualquer efeito nomeado, procure primeiro no registry do HyperFrames (skill `hyperframes-registry`); se não houver, construa no Remotion seguindo `remotion-best-practices`/`remotion-markup` e consulte `remotion-docs` antes de usar uma API.
7. **Ver, não supor.** Você não assiste vídeo: use transcrição, `folha_quadros` e `ritmo`. Antes de afirmar algo sobre uma imagem, olhe a folha de quadros.
8. **Custo zero por padrão.** Recursos pagos (ElevenLabs Scribe, Gemini, gerações da HeyGen) só com o OK do usuário, avisando o custo. A narração começa pela cota grátis da ElevenLabs (`fases/narracao.md`).
9. **Padrão do cliente é obrigatório (regra do plugin).** Todo cliente tem, em `<cliente>/marca/`, a **identidade** (`brand.json` + `marca.md` + `prancha.png`) e o **padrão de edição** (`padrao.md`, modelo em `${CLAUDE_SKILL_DIR}/modelos/padrao.md`). A pasta de trabalho tem o **padrão geral** (`padrao-geral.md`, regras que valem para todos os clientes) e um `CLAUDE.md` que aponta para eles, para que qualquer sessão — com ou sem este plugin — use essa base.
   - **Ao iniciar:** leia o que existir (`padrao-geral.md`, `<cliente>/marca/marca.md`, `padrao.md`) **antes** de propor qualquer coisa, e siga. Diga ao usuário em uma linha que encontrou o padrão e vai segui-lo.
   - **Se faltar:** crie assim que a informação for aprovada — identidade no fim da fase 2, rascunho do `padrao.md` no fim da fase 3 (receita aprovada) — e **finalize obrigatoriamente na fase 8**. A entrega não está concluída sem esses arquivos atualizados.
   - **Correção do usuário = regra nova.** Quando o usuário corrigir algo ("não cobre o rosto", "essa cor não é da marca"), registre na hora: se vale para qualquer vídeo, em `padrao-geral.md`; se é do cliente, em `padrao.md`. Nunca deixe uma correção só na conversa.
   - Quando o usuário aprovar um vídeo como referência ("esse é o padrão"), registre em `padrao.md` (e em `padrao-geral.md` se ele disser que vale para todos) o caminho do vídeo, da receita e do gerador de tempos dele.

10. **Identidade fixa, estilo variado.** A identidade se repete em todo vídeo; o estilo de edição não. Vídeos do mesmo cliente não podem sair do mesmo molde: cada `receita.md` tem a **Assinatura de estilo** (gancho, estrutura, ritmo, legenda, transições, efeitos, b-roll, trilha, sons) e o `variar_estilo` compara com os últimos vídeos (fase 3) — gancho e estrutura diferentes do anterior, trilha diferente dos últimos 3, no máximo metade dos eixos iguais ao anterior. O que foi aprovado vira **Repertório** em `padrao.md` (opções para alternar), não regra. Repetir só quando o usuário pedir, registrado em `projeto.md`. Vale também para `/cortar` e `/legendar` quando eles escolhem estilo (ex.: animação da legenda).

## Base do cliente ao iniciar (toda skill)

1. Rode o diagnóstico (fase 0) — rápido se já estiver tudo pronto.
2. Se não existir `padrao-geral.md` na pasta de trabalho, copie `${CLAUDE_SKILL_DIR}/modelos/padrao-geral.md`; se não existir `CLAUDE.md`, copie `${CLAUDE_SKILL_DIR}/modelos/CLAUDE-trabalho.md` como `CLAUDE.md` (se já existir, só garanta que ele aponta para `padrao-geral.md` e para as pastas `<cliente>/marca/`).
3. Identificado o cliente, leia `<cliente>/marca/` inteiro (regra 9). Registre no `projeto.md` do vídeo (se houver vídeo) o que encontrou e o que falta criar.
4. Fale com o usuário em português simples, uma pergunta por vez, e mostre imagens (prancha, folhas de quadros, prévias) sempre que a decisão for visual.
