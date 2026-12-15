---
name: marca
description: Cria, atualiza, confere, importa ou exporta o kit de marca de um cliente para edição de vídeo (identidade visual, padrão de edição, fontes, logo, áudios e efeitos aprovados), sem editar vídeo. Use quando o usuário pedir para montar ou refazer a identidade/marca de um cliente, importar ou puxar o kit de marca que alguém mandou (zip, pasta ou link git), exportar ou compartilhar o kit de um cliente, ou conferir se o kit está completo.
argument-hint: "[criar|atualizar|importar|exportar|conferir] [cliente, zip ou URL]"
---

# /marca — kit de marca do cliente

**Antes de tudo, leia `${CLAUDE_SKILL_DIR}/../editar/regras.md`.** Os guias, scripts e modelos ficam em `${CLAUDE_SKILL_DIR}/../editar/` — nos guias, onde estiver `${CLAUDE_SKILL_DIR}`, use essa pasta.

O kit fica em `<trabalho>/<cliente>/marca/`: `brand.json`, `marca.md`, `padrao.md`, `prancha.png`, `assets/` (logo, fontes, audio) e `efeitos/`. Scripts pelo lançador: `python "${CLAUDE_SKILL_DIR}/../editar/scripts/rodar.py" kit_marca <ação> ...` (veja `--help`).

Rode sempre a fase 0 (diagnóstico) antes. Depois, conforme o pedido:

## Importar (alguém mandou o kit)
`kit_marca importar <zip | pasta | URL git> [--cliente <nome>]` → depois `kit_marca conferir <cliente>/marca` e mostre a `prancha.png` ao usuário. Se já existir um kit desse cliente, pergunte antes de usar `--substituir` (o antigo vira `marca.bak`). Garanta `padrao-geral.md` e `CLAUDE.md` na pasta de trabalho (base do cliente, em `regras.md`).

## Exportar / compartilhar
`kit_marca conferir <cliente>/marca` (corrija faltas antes) → `kit_marca exportar <cliente>/marca` → informe o caminho do `.zip`. Avise que músicas de catálogo com licença da conta de quem baixou não devem ser divulgadas publicamente. Alternativa: versionar `<cliente>/marca` num repositório git privado.

## Criar ou atualizar a identidade
Siga o guia `fases/2-marca.md` inteiro (coleta no site/Instagram/arquivos, `brand.json`, `marca.md`, prancha, **aprovação do usuário** em paleta, fontes e legenda). Sem vídeo em andamento, a amostra de legenda pode ser feita sobre um quadro de qualquer vídeo do cliente que o usuário indicar.

## Padrão de edição (`padrao.md`)
Se faltar, crie a partir de `modelos/padrao.md` com o que o usuário disser (estrutura, efeitos, legenda, sons, CTA, "Não fazer"). Correções do usuário viram regra na hora (regra 9).

## Fim
`kit_marca conferir <cliente>/marca` sem faltas e informe os caminhos dos arquivos criados ou alterados.
