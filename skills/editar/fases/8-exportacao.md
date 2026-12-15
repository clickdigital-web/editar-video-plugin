# Fase 8 — Exportação

1. `exportar vid-N/trabalho/render.mp4 vid-N/exportacao/final.mp4` — loudness -14 LUFS / pico -1 dBTP (2 passadas), H.264 High, AAC 48 kHz, faststart.
2. Legenda em arquivo: gere `exportacao/final.srt` a partir de `trabalho/cortado.palavras.json` (agrupe ~8 palavras ou pausa > 0,6 s), útil para YouTube/acessibilidade.
3. Capa (se pedida): `folha_quadros` para escolher o quadro, ou um still no Remotion com título na marca (`npx remotion still`).
4. Outras plataformas (se pedidas): 1:1 ou 16:9 → novo `edl.json` com `formato` diferente e re-render (não esticar).
5. Copie `creditos.md` para `exportacao/` se houver terceiros.
6. Atualize `projeto.md` (status: entregue, arquivos, pendências) e informe ao usuário os caminhos completos dos entregáveis.
