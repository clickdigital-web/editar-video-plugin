import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp, cor, fonte, mola, pesoDe, saida, type PropsPeca} from './base';

/**
 * Palavra gigante que "bate" na tela (fonte de impacto da marca).
 * props: texto, topo (fração da altura; padrão 0.505 = abaixo do queixo), tamanho (fração da altura, 0.12),
 *        rotacao (graus), tarja (bool: caixa na cor primária)
 * Regra: nunca sobre o rosto — confira a posição com o zoom do trecho.
 */
export const PalavraGigante: React.FC<PropsPeca> = ({marca, duracaoFrames, ...rest}) => {
  const frame = useCurrentFrame();
  const {fps, height, width} = useVideoConfig();
  const texto = String(rest.texto ?? '');
  const topo = Number(rest.topo ?? 0.505);
  const rot = Number(rest.rotacao ?? -4);
  const tarja = Boolean(rest.tarja);
  const m = mola(frame, fps, 0, {damping: 12, stiffness: 230});
  const s = interpolate(m, [0, 1], [1.5, 1]);
  const blur = interpolate(frame, [0, 5], [14, 0], clamp);
  const tremor = frame < 10 ? Math.sin(frame * 2.7) * interpolate(frame, [3, 10], [9, 0], clamp) : 0;
  const deriva = interpolate(frame, [0, duracaoFrames], [0, 1]);
  const fim = saida(frame, duracaoFrames, 6);
  const tam = height * Number(rest.tamanho ?? 0.12);
  return (
    <AbsoluteFill style={{alignItems: 'center'}}>
      <div
        style={{
          position: 'absolute',
          top: height * topo,
          maxWidth: width * 0.94,
          transform: `translateX(${tremor}px) rotate(${rot}deg) scale(${s * (1 + deriva * 0.04) * (0.85 + 0.15 * fim)})`,
          opacity: Math.min(1, m * 2) * fim,
          filter: `blur(${blur}px)`,
          fontFamily: fonte(marca, 'impacto'),
          fontWeight: pesoDe(marca, 'impacto'),
          fontSize: tam,
          lineHeight: 0.95,
          letterSpacing: tam * 0.01,
          textTransform: 'uppercase',
          color: tarja ? cor(marca, 'texto', '#fff') : cor(marca, 'creme', cor(marca, 'texto', '#fff')),
          background: tarja ? cor(marca, 'primaria', '#222') : undefined,
          padding: tarja ? `${tam * 0.06}px ${tam * 0.18}px ${tam * 0.02}px` : 0,
          borderRadius: tam * 0.12,
          WebkitTextStroke: tarja ? undefined : `${tam * 0.06}px ${cor(marca, 'fundo', '#000')}`,
          paintOrder: 'stroke fill',
          textShadow: `0 ${tam * 0.06}px ${tam * 0.25}px rgba(0,0,0,.45)`,
          boxShadow: tarja ? `0 ${tam * 0.08}px ${tam * 0.3}px rgba(0,0,0,.35)` : undefined,
        }}
      >
        {texto}
      </div>
    </AbsoluteFill>
  );
};
