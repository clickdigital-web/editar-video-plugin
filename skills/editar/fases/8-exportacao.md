# Fase 8 — Exportação

1. `exportar vid-N/trabalho/render.mp4 vid-N/exportacao/final.mp4` — loudness -14 LUFS / pico -1 dBTP (2 passadas), H.264 High, AAC 48 kHz, faststart.
2. Legenda em arquivo: gere `exportacao/final.srt` a partir de `trabalho/cortado.palavras.json` (agrupe ~8 palavras ou pausa > 0,6 s), útil para YouTube/acessibilidade.
3. Capa (se pedida): `folha_quadros` para escolher o quadro, ou um still no Remotion com título na marca (`npx remotion still`).
4. Outras plataformas (se pedidas): 1:1 ou 16:9 → novo `edl.json` com `formato` diferente e re-render (não esticar).
5. Copie `creditos.md` para `exportacao/` se houver terceiros. Se algum som, música ou voz tiver restrição ou licença não confirmada, diga em uma linha na entrega (aviso, não bloqueio).
6. **Padrão do cliente (obrigatório, regra 9) — a entrega não termina sem isto:**
   - `<cliente>/marca/padrao.md`: finalize o **Fixo** com o que foi aprovado neste vídeo (identidade, posições, legenda base, CTA, regras de áudio) e as correções do usuário em "Não fazer". Se o usuário disse que este vídeo é o padrão, registre-o em "Vídeos de referência aprovados" com os caminhos da receita e do gerador de tempos.
   - Repertório (regra 10): o que foi aprovado de estilo de edição neste vídeo (gancho, estrutura, ritmo, efeitos com props, animação de legenda, transições) entra em `padrao.md` › Repertório com `(vid-N)`, não como regra fixa. Confira que a Assinatura de estilo de `receita.md` está completa e reflete o vídeo entregue (inclusive trilha e sons).
   - `padrao-geral.md`: acrescente as correções que valem para qualquer vídeo.
   - `marca.md`: confira se reflete a identidade aprovada (cores descartadas, CTA).
   - `CLAUDE.md` da pasta de trabalho existe e aponta para esses arquivos (modelo `${CLAUDE_SKILL_DIR}/modelos/CLAUDE-trabalho.md`).
   - `kit_marca conferir <cliente>/marca` sem faltas (fontes `local`, logo e arquivos citados no kit, efeitos do cliente em `marca/efeitos/`). Áudios aprovados (música, sons) copiados para `marca/assets/audio/` com a origem/licença em `padrao.md`.
7. Atualize `projeto.md` (status: entregue, arquivos, pendências) e informe ao usuário os caminhos completos dos entregáveis **e** dos arquivos de padrão criados/atualizados.
