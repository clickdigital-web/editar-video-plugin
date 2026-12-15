# Pasta de trabalho de vídeos (plugin /editar-video)

Esta pasta é usada pelo plugin `/editar-video:editar`. Antes de editar, cortar, legendar ou propor efeitos para qualquer vídeo daqui — com ou sem o plugin — leia:

1. `padrao-geral.md` — regras que valem para todos os clientes (composição, legenda, ritmo, áudio).
2. `<cliente>/marca/marca.md` e `brand.json` — identidade visual aprovada.
3. `<cliente>/marca/padrao.md` — padrão de edição aprovado do cliente e vídeos de referência.

Siga essa base. Toda correção nova do usuário vai para `padrao-geral.md` (se vale para tudo) ou `<cliente>/marca/padrao.md` (se é do cliente), na hora.

Estrutura: `<cliente>/marca/` (kit da marca: identidade, padrão, assets, efeitos próprios — compartilhável com `kit_marca exportar`), `<cliente>/vid-N/` (um vídeo cada: `bruto/`, `referencias/`, `trabalho/`, `exportacao/`, `projeto.md`), `.editar-video/` (ambiente gerado, compartilhado; não editar efeitos lá: os de cada cliente ficam em `<cliente>/marca/efeitos/`).
