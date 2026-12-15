import {interpolate, spring} from 'remotion';
import {familia, peso, type Papel} from '../fontes';
import type {Elemento, Marca} from '../tipos';

// Utilidades das peças prontas. Cores e fontes sempre da marca (brand.json).
export const cor = (marca: Marca, k: string, padrao: string) => marca.cores?.[k] ?? padrao;

// papel 'impacto' é opcional no brand.json: sem ele, usa o de título
export const fonte = (marca: Marca, papel: Papel) => (papel === 'impacto' && !marca.fontes?.impacto ? familia(marca, 'titulo') : familia(marca, papel));
export const pesoDe = (marca: Marca, papel: Papel) => (papel === 'impacto' && !marca.fontes?.impacto ? 900 : peso(marca, papel));

// Primeiro quadro do arquivo de recorte a mostrar quando o elemento começa. Com recorte por trecho
// (recorteInicio), o arquivo começa em recorteInicio no tempo do cortado.mp4; sem ele, é o recorte do vídeo inteiro.
export const trimRecorte = (elemento: Elemento, fps: number) => Math.max(0, Math.round((elemento.inicio - (elemento.recorteInicio ?? 0)) * fps));

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export const mola = (frame: number, fps: number, de = 0, cfg = {damping: 13, stiffness: 190}) => spring({frame: frame - de, fps, config: cfg});

export const saida = (frame: number, dur: number, n = 8) => interpolate(frame, [dur - n, dur], [1, 0], clamp);

// Iniciais para monograma quando não há logo em imagem
export const iniciais = (marca: Marca) =>
  (marca.nome ?? '')
    .split(/\s+/)
    .filter(Boolean)
    .map((p) => p[0])
    .slice(0, 2)
    .join('')
    .toUpperCase();

// Mesmo formato dos efeitos personalizados; `video` = caminho do cortado.mp4 em public/ (para telas divididas)
export type PropsPeca = {elemento: Elemento; marca: Marca; duracaoFrames: number; video?: string} & Record<string, unknown>;
