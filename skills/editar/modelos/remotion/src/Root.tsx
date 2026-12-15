import React from 'react';
import {Composition} from 'remotion';
import {Edicao} from './Edicao';
import type {EdicaoProps} from './tipos';

const padrao: EdicaoProps = {
  video: 'exemplo.mp4',
  largura: 1080,
  altura: 1920,
  fps: 30,
  duracaoSegundos: 5,
  marca: {cores: {texto: '#FFFFFF', destaque: '#FFD400', fundo: '#000000', primaria: '#111111'}, fontes: {titulo: {familia: 'Montserrat', peso: 800}}},
  palavras: [],
  legendaAtiva: true,
  elementos: [],
  sons: [],
  musica: null,
  falaIntervalos: [],
};

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Edicao"
    component={Edicao}
    durationInFrames={150}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={padrao}
    calculateMetadata={({props}) => ({
      durationInFrames: Math.max(1, Math.round(props.duracaoSegundos * props.fps)),
      fps: props.fps,
      width: props.largura,
      height: props.altura,
    })}
  />
);
