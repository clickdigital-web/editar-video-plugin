# Pasta de trabalho de vídeos (plugin /editar-video)

Esta pasta é usada pelo plugin `/editar-video:editar`. Antes de editar, cortar, legendar ou propor efeitos para qualquer vídeo daqui — com ou sem o plugin — leia:

1. `padrao-geral.md` — regras que valem para todos os clientes (composição, legenda, ritmo, áudio).
2. `marcas/<cliente>/marca.md` e `brand.json` — identidade visual aprovada.
3. `marcas/<cliente>/padrao.md` — padrão de edição aprovado do cliente e vídeos de referência.

Siga essa base. Toda correção nova do usuário vai para `padrao-geral.md` (se vale para tudo) ou `marcas/<cliente>/padrao.md` (se é do cliente), na hora.

Estrutura: `marcas/<cliente>/` (identidade + padrão), `vid-N/` (um vídeo cada: `bruto/`, `referencias/`, `trabalho/`, `exportacao/`, `projeto.md`), `.editar-video/` (ambiente gerado; efeitos reutilizáveis em `.editar-video/remotion/src/efeitos/`).
