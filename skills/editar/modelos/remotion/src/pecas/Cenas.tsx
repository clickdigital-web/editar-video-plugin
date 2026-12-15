import {Video} from '@remotion/media';
import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp, cor, fonte, iniciais, mola, pesoDe, saida, trimRecorte, type PropsPeca} from './base';

/** Vinheta: bordas escurecidas na cor de fundo da marca. Use do início ao fim, como primeiro elemento. */
export const Vinheta: React.FC<PropsPeca> = ({marca}) => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse 75% 60% at 50% 40%, rgba(0,0,0,0) 55%, ${cor(marca, 'fundo', '#000000')}B3 100%)`, mixBlendMode: 'multiply'}} />
);

/**
 * Carimbo: texto bate na tela com flash e tremor. props: texto (use \n para quebrar), topo (padrão 0.52 = abaixo do queixo).
 * Tire da legenda as palavras do carimbo (legendaRemover) e esconda a legenda no trecho (ocultarLegenda).
 */
export const Carimbo: React.FC<PropsPeca> = ({marca, duracaoFrames, ...rest}) => {
  const frame = useCurrentFrame();
  const {height, width} = useVideoConfig();
  const impacto = 5;
  const s = interpolate(frame, [0, impacto], [1.8, 1], {...clamp, easing: (x) => x * x});
  const op = interpolate(frame, [0, 2], [0, 1], clamp) * saida(frame, duracaoFrames, 6);
  const tremor = frame >= impacto && frame < impacto + 10 ? Math.sin(frame * 3.1) * interpolate(frame, [impacto, impacto + 10], [14, 0], clamp) : 0;
  const flash = interpolate(frame, [impacto, impacto + 1, impacto + 7], [0, 0.45, 0], clamp);
  const anel = interpolate(frame, [impacto, impacto + 14], [0, 1], clamp);
  const tam = height * 0.09;
  const topo = Number(rest.topo ?? 0.52);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: cor(marca, 'primaria', '#333'), opacity: flash}} />
      <div style={{position: 'absolute', top: height * (topo - 0.03) - anel * 40, left: width / 2 - width * 0.4 * (0.6 + anel), width: width * 0.8 * (0.6 + anel), height: tam * 2.6 * (0.6 + anel), border: `4px solid ${cor(marca, 'creme', '#fff')}`, borderRadius: tam * 0.4, opacity: (1 - anel) * 0.8, transform: 'rotate(-6deg)'}} />
      <div style={{position: 'absolute', top: height * topo, left: 0, right: 0, transform: `translateX(${tremor}px) rotate(-6deg) scale(${s})`, opacity: op, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <div style={{textAlign: 'center', whiteSpace: 'pre-line', fontFamily: fonte(marca, 'impacto'), fontWeight: pesoDe(marca, 'impacto'), fontSize: tam * 1.1, lineHeight: 0.98, color: cor(marca, 'texto', '#fff'), background: cor(marca, 'primaria', '#333'), padding: `${tam * 0.12}px ${tam * 0.35}px ${tam * 0.04}px`, borderRadius: tam * 0.18, border: `5px solid ${cor(marca, 'creme', '#fff')}`, boxShadow: '0 30px 70px rgba(0,0,0,.45)', letterSpacing: tam * 0.02}}>
          {String(rest.texto ?? '')}
        </div>
      </div>
    </AbsoluteFill>
  );
};

type Linha = {t: string; ini: number; estilo: 'titulo' | 'fino' | 'impacto' | 'tarja'};

/**
 * Cartela de frase-tese: fundo da marca com ondas, pessoa recortada NA FRENTE (elemento.arquivo = webm com alfa),
 * frase entra no tempo da fala ABAIXO do rosto. props: linhas [{t, ini (s, relativo), estilo}], topo (0.56), deslocamento (px).
 * Esconda a legenda neste trecho (ocultarLegenda: true).
 */
export const CartelaFrase: React.FC<PropsPeca> = ({marca, elemento, ...rest}) => {
  const frame = useCurrentFrame();
  const {fps, height, width} = useVideoConfig();
  const linhas = (rest.linhas as Linha[]) ?? [];
  const fundo = interpolate(frame, [0, 10], [0, 1], clamp);
  const desce = Number(rest.deslocamento ?? 0);
  const fd = cor(marca, 'fundo', '#111111');
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: fd, opacity: fundo}}>
        <svg width={width} height={height} style={{position: 'absolute', inset: 0}}>
          {Array.from({length: 8}).map((_, i) => {
            const fase = (frame * 0.007 + i / 8) % 1;
            return <circle key={i} cx={width * 0.45} cy={height * 0.33} r={fase * width * 1.1} fill="none" stroke={cor(marca, 'secundaria', '#888')} strokeWidth={2} opacity={interpolate(fase, [0, 0.12, 1], [0, 0.4, 0])} />;
          })}
        </svg>
      </AbsoluteFill>
      {elemento.arquivo ? (
        <AbsoluteFill style={{transform: `translateY(${desce * fundo}px)`, opacity: fundo}}>
          <Video src={staticFile(elemento.arquivo)} muted trimBefore={trimRecorte(elemento, fps)} objectFit="cover" style={{width: '100%', height: '100%'}} />
        </AbsoluteFill>
      ) : null}
      <AbsoluteFill style={{background: `linear-gradient(180deg, transparent 52%, ${fd}E6 70%, ${fd} 100%)`, opacity: fundo}} />
      <AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'center', paddingTop: height * Number(rest.topo ?? 0.56), gap: height * 0.008}}>
        {linhas.map((l, i) => {
          const f0 = Math.round(l.ini * fps);
          const imp = l.estilo === 'impacto';
          const m = mola(frame, fps, f0, imp ? {damping: 10, stiffness: 240} : {damping: 14, stiffness: 180});
          const visivel = frame >= f0;
          const base = {
            titulo: {f: fonte(marca, 'titulo'), w: pesoDe(marca, 'titulo'), s: width * 0.09},
            fino: {f: fonte(marca, 'texto'), w: 400, s: width * 0.06},
            impacto: {f: fonte(marca, 'impacto'), w: pesoDe(marca, 'impacto'), s: width * 0.17},
            tarja: {f: fonte(marca, 'titulo'), w: pesoDe(marca, 'titulo'), s: width * 0.09},
          }[l.estilo];
          const escala = imp ? interpolate(m, [0, 1], [1.9, 1]) : interpolate(m, [0, 1], [0.85, 1]);
          const trem = imp && frame - f0 < 10 && visivel ? Math.sin(frame * 3) * interpolate(frame - f0, [2, 10], [10, 0], clamp) : 0;
          const espac = imp ? interpolate(frame - f0, [0, 60], [0, 0.03], clamp) : -0.01;
          return (
            <div
              key={i}
              style={{
                fontFamily: base.f,
                fontWeight: base.w,
                fontSize: base.s,
                lineHeight: 1.05,
                letterSpacing: base.s * espac,
                textTransform: imp ? 'uppercase' : 'none',
                color: imp ? cor(marca, 'creme', '#fff') : l.estilo === 'fino' ? cor(marca, 'apoio_claro', '#eee') : cor(marca, 'texto', '#fff'),
                background: l.estilo === 'tarja' ? cor(marca, 'primaria', '#333') : undefined,
                padding: l.estilo === 'tarja' ? `${base.s * 0.04}px ${base.s * 0.3}px` : 0,
                borderRadius: base.s * 0.25,
                boxShadow: l.estilo === 'tarja' ? '0 20px 50px rgba(0,0,0,.35)' : undefined,
                opacity: visivel ? Math.min(1, m * 1.6) : 0,
                filter: `blur(${visivel ? (1 - Math.min(1, m)) * (imp ? 12 : 6) : 0}px)`,
                transform: `translate(${trem}px, ${(1 - Math.min(1, m)) * (imp ? 0 : 30)}px) scale(${escala})`,
              }}
            >
              {l.t}
            </div>
          );
        })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/**
 * Encerramento: círculo desenhado com logo (usarLogo + marca.logo) ou monograma, nome, papel, CTA com brilho e @.
 * props: nome, papel, cta, arroba, monograma, usarLogo. Use no trecho de `duracaoExtra` (só música, sem áudio do vídeo).
 */
export const Encerramento: React.FC<PropsPeca> = ({marca, ...rest}) => {
  const frame = useCurrentFrame();
  const {fps, height, width} = useVideoConfig();
  const r = width * 0.13;
  const cx = width / 2;
  const cy = height * 0.36;
  const circ = 2 * Math.PI * r;
  const desenho = interpolate(frame, [2, 22], [0, 1], {...clamp, easing: (x) => 1 - (1 - x) ** 3});
  const gl = mola(frame, fps, 12);
  const nome = mola(frame, fps, 16);
  const papel = mola(frame, fps, 20);
  const cta = mola(frame, fps, 28, {damping: 11, stiffness: 200});
  const arroba = mola(frame, fps, 36);
  const brilho = interpolate((frame - 40) % 40, [0, 20], [-30, 130], clamp);
  const logoImg = rest.usarLogo && marca.logo ? marca.logo : null;
  return (
    <AbsoluteFill style={{background: cor(marca, 'fundo', '#111'), opacity: interpolate(frame, [0, 6], [0, 1], clamp)}}>
      <svg width={width} height={height} style={{position: 'absolute', inset: 0}}>
        {Array.from({length: 7}).map((_, i) => {
          const fase = (frame * 0.008 + i / 7) % 1;
          return <circle key={i} cx={cx} cy={cy} r={r + fase * width * 0.9} fill="none" stroke={cor(marca, 'secundaria', '#888')} strokeWidth={2} opacity={interpolate(fase, [0, 0.1, 1], [0, 0.35, 0])} />;
        })}
        <circle cx={cx} cy={cy} r={r} fill="none" stroke={cor(marca, 'creme', '#fff')} strokeWidth={5} strokeDasharray={circ} strokeDashoffset={circ * (1 - desenho)} transform={`rotate(-90 ${cx} ${cy})`} />
        {logoImg ? null : (
          <text x={cx} y={cy + r * 0.27} textAnchor="middle" fill={cor(marca, 'texto', '#fff')} fontFamily={fonte(marca, 'titulo')} fontWeight={700} fontSize={r * 0.78} opacity={gl}>
            {String(rest.monograma ?? iniciais(marca))}
          </text>
        )}
      </svg>
      {logoImg ? <Img src={staticFile(logoImg)} style={{position: 'absolute', left: cx - r * 0.7, top: cy - r * 0.7, width: r * 1.4, height: r * 1.4, objectFit: 'contain', opacity: gl, transform: `scale(${0.7 + 0.3 * gl})`}} /> : null}
      <div style={{position: 'absolute', top: cy + r + height * 0.04, width: '100%', textAlign: 'center'}}>
        <div style={{fontFamily: fonte(marca, 'titulo'), fontWeight: pesoDe(marca, 'titulo'), fontSize: width * 0.095, color: cor(marca, 'texto', '#fff'), opacity: nome, transform: `translateY(${(1 - nome) * 30}px)`}}>
          {String(rest.nome ?? marca.nome ?? '')}
        </div>
        {rest.papel ? (
          <div style={{fontFamily: fonte(marca, 'texto'), fontWeight: 500, fontSize: width * 0.042, color: cor(marca, 'apoio_claro', '#eee'), letterSpacing: width * 0.008, textTransform: 'uppercase', marginTop: 6, opacity: papel, transform: `translateY(${(1 - papel) * 20}px)`}}>
            {String(rest.papel)}
          </div>
        ) : null}
        {rest.cta ? (
          <div style={{display: 'inline-block', position: 'relative', overflow: 'hidden', marginTop: height * 0.05, padding: `${width * 0.03}px ${width * 0.07}px`, borderRadius: 999, background: cor(marca, 'creme', '#fff'), color: cor(marca, 'fundo', '#111'), fontFamily: fonte(marca, 'titulo'), fontWeight: pesoDe(marca, 'titulo'), fontSize: width * 0.052, opacity: Math.min(1, cta * 1.5), transform: `scale(${interpolate(cta, [0, 1], [0.6, 1])})`, boxShadow: '0 20px 50px rgba(0,0,0,.35)'}}>
            <span style={{position: 'absolute', top: 0, bottom: 0, left: `${brilho}%`, width: '22%', background: 'linear-gradient(90deg, transparent, rgba(255,255,255,.7), transparent)', transform: 'skewX(-20deg)'}} />
            <span style={{position: 'relative'}}>{String(rest.cta)}</span>
          </div>
        ) : null}
        {rest.arroba ? (
          <div style={{fontFamily: fonte(marca, 'texto'), fontWeight: 600, fontSize: width * 0.045, color: cor(marca, 'texto', '#fff'), marginTop: height * 0.03, opacity: arroba, transform: `translateY(${(1 - arroba) * 20}px)`}}>
            {String(rest.arroba)}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};
