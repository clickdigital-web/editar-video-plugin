# Padrão de edição — <cliente>

> Obrigatório (regra 9 do /editar). Rascunho no fim da fase 3, versão final na fase 8. Toda correção do usuário específica deste cliente entra aqui na hora.
> Identidade visual (cores, fontes, logo, legenda): `brand.json` + `marca.md` desta pasta. Regras gerais: `../../padrao-geral.md`.
> **Fixo** = o que se repete em todo vídeo (identidade, gravação, legenda base, CTA, tom, "não fazer"). **Repertório** = opções já aprovadas de estilo de edição, para variar entre vídeos — não é modelo a copiar (regra 10).

Atualizado em: AAAA-MM-DD (vid-N)

# Fixo

## Vídeo(s) de referência aprovados
> Mostram o nível de qualidade e a identidade aprovados; o estilo de edição deles entra no Repertório, não se repete.
- `vid-N/exportacao/final.mp4` — receita `vid-N/receita.md`, gerador de tempos `vid-N/trabalho/gerar_edicao.py` — aprovado em AAAA-MM-DD ("esse é o padrão")

## Perfis de referência
> Usados pela fase 3.2 para buscar referências sozinho (sem login). Acrescente os que renderam boas referências.
- TikTok: @…
- YouTube: @…
- Meta (Biblioteca de Anúncios): páginas/concorrentes a acompanhar · `Meta: não` se o usuário não quis ligar o conector
- Termos de busca: …

## Gravação típica
- Ex.: celular vertical 576×1024, sala clara, plano médio sentado. Implicações: upscale, recorte de fundo funciona bem.

## Fechamento / CTA
- Texto exato do CTA, @, duração do encerramento.

## Legenda (base)
- Fonte, cores, posição, palavras por página, o que sai da legenda, quando esconder. A animação da legenda varia (Repertório).

## Áudio
- Sons usados e onde.
> `Usados` é preenchido pelo `escolher_sons`; em `Não quer`, arquivos vetados separados por vírgula.
- Usados:
- Não quer:
- Música: clima, fonte, volume sob a fala.
- Voz da narração (IA): nome, fonte e id da voz aprovada, se houver
- Tratamento da voz: auto (auto | leve | forte | desligado)

## Não fazer (correções do usuário)
- AAAA-MM-DD — …

## Tom e texto
- Como o cliente fala; CTA padrão; hashtags/@.

# Repertório (varia entre vídeos)
> Opções aprovadas. Cada vídeo combina de um jeito diferente do anterior (`variar_estilo`). Opção nova aprovada entra aqui na fase 8.

## Ganchos e estruturas que funcionaram
- Ex.: pergunta direta + lista (vid-1) · antes e depois + storytelling (vid-2)

## Ritmos
- Ex.: médio, plano 2,5 s (vid-1) · acelerado, plano 1,2 s (vid-2)

## Efeitos aprovados (e onde estão)
| efeito | quando usar | componente / fonte | props principais | último uso |
|---|---|---|---|---|
| Ex.: palavra gigante | palavra-chave do gancho | `PalavraGigante` | `topo: 0.505`, `tarja` | vid-1 |

## Animações de legenda e transições aprovadas
- Ex.: palavra a palavra com pop (vid-1) · karaokê com destaque (vid-2) · zoom punch, wipe na cor da marca
