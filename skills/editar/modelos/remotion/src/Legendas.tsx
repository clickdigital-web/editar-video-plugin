import {createTikTokStyleCaptions, type Caption} from '@remotion/captions';
import React, {useMemo} from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {familia, peso} from './fontes';
import type {Elemento, Marca, Palavra} from './tipos';

// Legendas por palavra no estilo da marca (cores, fonte, caixa alta, posição, animação).
export const Legendas: React.FC<{palavras: Palavra[]; marca: Marca; elementos: Elemento[]}> = ({palavras, marca, elementos}) => {
  const frame = useCurrentFrame();
  const {fps, height} = useVideoConfig();
  const leg = marca.legenda ?? {};
  const porPagina = leg.palavras_por_pagina ?? 3;

  const paginas = useMemo(() => {
    const captions: Caption[] = palavras.map((p, i) => ({
      text: (i === 0 ? '' : ' ') + p.texto,
      startMs: p.inicioMs,
      endMs: p.fimMs,
      timestampMs: (p.inicioMs + p.fimMs) / 2,
      confidence: null,
    }));
    // agrupa por tempo (~porPagina palavras) e quebra em pausas
    return createTikTokStyleCaptions({
      captions,
      combineTokensWithinMilliseconds: porPagina * 260,
      breakOnSilenceAfterMilliseconds: 450,
    }).pages;
  }, [palavras, porPagina]);

  const ms = (frame / fps) * 1000;
  const t = frame / fps;
  if (elementos.some((e) => e.ocultarLegenda && t >= e.inicio && t < e.inicio + e.duracao)) return null;
  const pagina = paginas.find((p) => ms >= p.startMs && ms < p.startMs + p.durationMs);
  if (!pagina) return null;

  const inicioPag = Math.round((pagina.startMs / 1000) * fps);
  const entrada = leg.animacao === 'nenhuma' ? 1 : spring({frame: frame - inicioPag, fps, config: {damping: 14, stiffness: 220}, durationInFrames: 8});
  const top = leg.posicao === 'centro' ? height * 0.45 : leg.posicao === 'superior' ? height * 0.14 : height * 0.68;
  const tam = Math.round(height * 0.04);
  const contorno = leg.contorno ? `${Math.max(3, tam * 0.09)}px ${leg.contorno}` : undefined;

  return (
    <AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'center'}}>
      <div
        style={{
          position: 'absolute',
          top,
          left: '7%',
          right: '7%',
          textAlign: 'center',
          fontFamily: familia(marca, 'legenda'),
          fontWeight: peso(marca, 'legenda'),
          fontSize: tam,
          lineHeight: 1.15,
          textTransform: leg.caixa_alta === false ? 'none' : 'uppercase',
          background: leg.fundo ?? undefined,
          padding: leg.fundo ? `${tam * 0.18}px ${tam * 0.4}px` : 0,
          borderRadius: tam * 0.25,
          transform: `scale(${leg.animacao === 'subir' ? 1 : interpolate(entrada, [0, 1], [0.8, 1])}) translateY(${leg.animacao === 'subir' ? interpolate(entrada, [0, 1], [30, 0]) : 0}px)`,
          opacity: entrada,
        }}
      >
        {pagina.tokens.map((tk) => {
          const ativo = ms >= tk.fromMs && ms < tk.toMs;
          return (
            <span
              key={tk.fromMs}
              style={{
                color: ativo ? (leg.destaque ?? marca.cores.destaque ?? '#FFD400') : (leg.cor ?? marca.cores.texto ?? '#fff'),
                WebkitTextStroke: contorno,
                paintOrder: 'stroke fill',
                whiteSpace: 'pre-wrap',
              }}
            >
              {tk.text}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
