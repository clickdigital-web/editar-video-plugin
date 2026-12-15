import {Video} from '@remotion/media';
import React from 'react';
import {AbsoluteFill, Img, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {efeitos} from './efeitos';
import {pecas} from './pecas';
import {familia, peso} from './fontes';
import type {Elemento, Marca} from './tipos';

const useEntradaSaida = (duracaoFrames: number) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const entra = spring({frame, fps, config: {damping: 15, stiffness: 180}, durationInFrames: 12});
  const sai = interpolate(frame, [duracaoFrames - 8, duracaoFrames], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return Math.min(entra, sai);
};

const Titulo: React.FC<{e: Elemento; marca: Marca; dur: number}> = ({e, marca, dur}) => {
  const v = useEntradaSaida(dur);
  const {height} = useVideoConfig();
  const top = e.posicao === 'baixo' ? '62%' : e.posicao === 'centro' ? '40%' : '12%';
  return (
    <AbsoluteFill style={{alignItems: 'center'}}>
      <div style={{position: 'absolute', top, width: '88%', textAlign: 'center', opacity: v, transform: `translateY(${(1 - v) * 40}px) scale(${0.9 + 0.1 * v})`}}>
        <div style={{fontFamily: familia(marca, 'titulo'), fontWeight: peso(marca, 'titulo'), fontSize: height * 0.055, lineHeight: 1.05, color: marca.cores.texto ?? '#fff', textShadow: '0 6px 30px rgba(0,0,0,.45)'}}>
          {e.texto}
        </div>
        {e.subtexto ? (
          <div style={{marginTop: height * 0.012, display: 'inline-block', padding: `${height * 0.006}px ${height * 0.016}px`, background: marca.cores.destaque ?? marca.cores.primaria, color: marca.cores.fundo ?? '#000', fontFamily: familia(marca, 'texto'), fontWeight: peso(marca, 'texto'), fontSize: height * 0.022, borderRadius: 8}}>
            {e.subtexto}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

const Chamada: React.FC<{e: Elemento; marca: Marca; dur: number}> = ({e, marca, dur}) => {
  const v = useEntradaSaida(dur);
  const {height, width} = useVideoConfig();
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: width * 0.06, top: e.posicao === 'topo' ? height * 0.1 : height * 0.56, display: 'flex', alignItems: 'stretch', transform: `translateX(${(1 - v) * -60}px)`, opacity: v}}>
        <div style={{width: height * 0.008, background: marca.cores.destaque ?? '#FFD400', borderRadius: 4}} />
        <div style={{background: marca.cores.primaria ?? '#111', padding: `${height * 0.012}px ${height * 0.02}px`, borderRadius: '0 10px 10px 0'}}>
          <div style={{fontFamily: familia(marca, 'titulo'), fontWeight: peso(marca, 'titulo'), fontSize: height * 0.028, color: marca.cores.texto ?? '#fff'}}>{e.texto}</div>
          {e.subtexto ? <div style={{fontFamily: familia(marca, 'texto'), fontSize: height * 0.018, color: marca.cores.texto ?? '#fff', opacity: 0.85}}>{e.subtexto}</div> : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Logo: React.FC<{e: Elemento; marca: Marca; dur: number}> = ({e, marca, dur}) => {
  const v = useEntradaSaida(dur);
  const {height} = useVideoConfig();
  const src = e.arquivo ?? marca.logo;
  if (!src) return null;
  const centro = e.posicao === 'centro';
  return (
    <AbsoluteFill style={{alignItems: centro ? 'center' : 'flex-end', justifyContent: centro ? 'center' : 'flex-start', padding: height * 0.04}}>
      <Img src={staticFile(src)} style={{height: centro ? height * 0.12 : height * 0.045, opacity: v, transform: `scale(${0.85 + 0.15 * v})`}} />
    </AbsoluteFill>
  );
};

const Insert: React.FC<{e: Elemento}> = ({e}) => {
  const {fps} = useVideoConfig();
  if (!e.arquivo) return null;
  return (
    <AbsoluteFill>
      <Video src={staticFile(e.arquivo)} muted trimBefore={Math.round((e.inicioFonte ?? 0) * fps)} objectFit="cover" style={{width: '100%', height: '100%'}} />
    </AbsoluteFill>
  );
};

const Imagem: React.FC<{e: Elemento; dur: number}> = ({e, dur}) => {
  const frame = useCurrentFrame();
  const v = useEntradaSaida(dur);
  if (!e.arquivo) return null;
  const ken = interpolate(frame, [0, dur], [1, 1.08]);
  return (
    <AbsoluteFill style={{opacity: v}}>
      <Img src={staticFile(e.arquivo)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${ken})`}} />
    </AbsoluteFill>
  );
};

// Camada de elementos sobre o vídeo. "zoom" é aplicado no vídeo (ver Edicao.tsx).
export const Elementos: React.FC<{elementos: Elemento[]; marca: Marca; video?: string}> = ({elementos, marca, video}) => {
  const {fps} = useVideoConfig();
  return (
    <>
      {elementos
        .filter((e) => e.tipo !== 'zoom')
        .map((e, i) => {
          const dur = Math.max(1, Math.round(e.duracao * fps));
          // efeitos/ (personalizados) têm prioridade sobre as peças prontas do modelo
          const Custom = e.tipo === 'custom' && e.componente ? (efeitos[e.componente] ?? pecas[e.componente] ?? null) : null;
          return (
            <Sequence key={i} from={Math.round(e.inicio * fps)} durationInFrames={dur} layout="none">
              {e.tipo === 'titulo' && <Titulo e={e} marca={marca} dur={dur} />}
              {e.tipo === 'chamada' && <Chamada e={e} marca={marca} dur={dur} />}
              {e.tipo === 'logo' && <Logo e={e} marca={marca} dur={dur} />}
              {e.tipo === 'insert' && <Insert e={e} />}
              {e.tipo === 'imagem' && <Imagem e={e} dur={dur} />}
              {Custom ? <Custom elemento={e} marca={marca} duracaoFrames={dur} video={video} {...(e.props ?? {})} /> : null}
            </Sequence>
          );
        })}
    </>
  );
};
