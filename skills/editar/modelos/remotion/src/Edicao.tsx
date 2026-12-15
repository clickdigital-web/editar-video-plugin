import {Audio, Video} from '@remotion/media';
import React from 'react';
import {AbsoluteFill, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Elementos} from './Elementos';
import {carregarFontesDaMarca} from './fontes';
import {Legendas} from './Legendas';
import type {EdicaoProps} from './tipos';

// Zoom "punch-in" suave nos trechos marcados como {"tipo": "zoom"}.
const useZoom = (props: EdicaoProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  for (const z of props.elementos.filter((e) => e.tipo === 'zoom')) {
    if (t >= z.inicio && t < z.inicio + z.duracao) {
      const alvo = z.intensidade ?? 1.12;
      const rampa = Math.min(0.25, z.duracao / 3);
      return interpolate(t, [z.inicio, z.inicio + rampa, z.inicio + z.duracao - rampa, z.inicio + z.duracao], [1, alvo, alvo, 1], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      });
    }
  }
  return 1;
};

export const Edicao: React.FC<EdicaoProps> = (props) => {
  carregarFontesDaMarca(props.marca);
  const {fps} = useVideoConfig();
  const escala = useZoom(props);
  const falando = (f: number) => props.falaIntervalos.some(([a, b]) => f / fps >= a - 0.15 && f / fps <= b + 0.15);
  return (
    <AbsoluteFill style={{backgroundColor: props.marca.cores.fundo ?? '#000'}}>
      <Sequence durationInFrames={Math.max(1, Math.round((props.duracaoVideo ?? props.duracaoSegundos) * fps))} layout="none">
        <AbsoluteFill style={{transform: `scale(${escala})`}}>
          <Video src={staticFile(props.video)} objectFit="cover" style={{width: '100%', height: '100%'}} />
        </AbsoluteFill>
      </Sequence>
      <Elementos elementos={props.elementos} marca={props.marca} video={props.video} />
      {props.legendaAtiva ? <Legendas palavras={props.palavras} marca={props.marca} elementos={props.elementos} /> : null}
      {props.sons.map((s, i) => (
        <Sequence key={i} from={Math.round(s.inicio * fps)} layout="none">
          <Audio src={s.arquivo.startsWith('http') ? s.arquivo : staticFile(s.arquivo)} volume={s.volume ?? 0.8} />
        </Sequence>
      ))}
      {props.musica ? (
        <Audio
          src={staticFile(props.musica.arquivo)}
          trimBefore={Math.round((props.musica.inicioFonte ?? 0) * fps)}
          volume={(f) => (falando(f) ? props.musica!.volumeSobFala : props.musica!.volume)}
          loop
        />
      ) : null}
    </AbsoluteFill>
  );
};
