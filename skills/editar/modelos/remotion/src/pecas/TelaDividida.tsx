import {Video} from '@remotion/media';
import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Marca} from '../tipos';
import {clamp, cor, fonte, iniciais, mola, pesoDe, trimRecorte, type PropsPeca} from './base';

type Linha = {t: string; ini: number; estilo?: 'fino' | 'forte' | 'tarja'};
type CardP = {texto: string; sub?: string; claro?: boolean};

// Ondas concêntricas lentas — fundo dos painéis.
export const Ondas: React.FC<{marca: Marca; cx: number; cy: number; vel?: number; forte?: boolean; n?: number}> = ({marca, cx, cy, vel = 1, forte, n = 9}) => {
  const frame = useCurrentFrame();
  const {width} = useVideoConfig();
  return (
    <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
      {Array.from({length: n}).map((_, i) => {
        const fase = (frame * 0.006 * vel + i / n) % 1;
        const op = interpolate(fase, [0, 0.15, 1], [0, forte ? 0.55 : 0.35, 0]);
        return <circle key={i} cx={cx} cy={cy} r={fase * width * 1.05} fill="none" stroke={cor(marca, 'secundaria', '#888')} strokeWidth={forte ? 3 : 2} opacity={op} />;
      })}
    </svg>
  );
};

const Card: React.FC<{marca: Marca; c: CardP; x: number; y: number; rot: number; w: number; h: number}> = ({marca, c, x, y, rot, w, h}) => (
  <div style={{position: 'absolute', left: x - w / 2, top: y - h / 2, width: w, height: h, transform: `rotate(${rot}deg)`}}>
    <div
      style={{
        width: '100%',
        height: '100%',
        borderRadius: w * 0.11,
        background: c.claro ? cor(marca, 'creme', '#F5F5F5') : cor(marca, 'primaria', '#333'),
        boxShadow: '0 30px 60px rgba(0,0,0,.35)',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        border: c.claro ? undefined : `2px solid ${cor(marca, 'secundaria', '#888')}`,
      }}
    >
      <div style={{fontFamily: fonte(marca, 'impacto'), fontWeight: pesoDe(marca, 'impacto'), fontSize: w * 0.34, lineHeight: 1, color: c.claro ? cor(marca, 'fundo', '#111') : cor(marca, 'texto', '#fff')}}>{c.texto}</div>
      {c.sub ? <div style={{fontFamily: fonte(marca, 'texto'), fontWeight: 500, fontSize: w * 0.075, marginTop: w * 0.04, color: c.claro ? cor(marca, 'primaria', '#333') : cor(marca, 'apoio_claro', '#eee')}}>{c.sub}</div> : null}
    </div>
  </div>
);

// Modo "cards": dois cards entram dos lados; em `troca` (s) trocam de lugar num arco ("confunde", "versus").
const Cards: React.FC<{marca: Marca; rest: Record<string, unknown>; H?: number}> = ({marca, rest, H = 960}) => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const [a, b] = ((rest.cards as CardP[]) ?? [{texto: 'A', claro: true}, {texto: 'B'}]).slice(0, 2);
  const troca = rest.troca === undefined ? 1e9 : Number(rest.troca) * fps;
  const w = width * 0.41;
  const h = w * 0.82;
  const xa = width * 0.27;
  const xb = width * 0.73;
  const yc = H * 0.5;
  const eA = mola(frame, fps, 6);
  const eB = mola(frame, fps, 10);
  const vs = mola(frame, fps, 14, {damping: 9, stiffness: 260});
  const tr = mola(frame, fps, troca, {damping: 14, stiffness: 120});
  const arco = Math.sin(tr * Math.PI) * h * 0.35;
  const balanco = frame > troca ? Math.sin((frame - troca) * 0.5) * interpolate(frame - troca, [0, 25], [6, 0], clamp) : 0;
  const tt = mola(frame, fps, Number(rest.tituloIni ?? 0.1) * fps);
  const tc = rest.tituloDepois ? mola(frame, fps, troca + 4) : 0;
  const flutua = Math.sin(frame / 14) * 6;
  const titulo = (txt: string, op: number, dy: number) => (
    <div style={{position: 'absolute', top: H * 0.1, width: '100%', textAlign: 'center', fontFamily: fonte(marca, 'titulo'), fontWeight: pesoDe(marca, 'titulo'), fontSize: width * 0.064, color: cor(marca, 'texto', '#fff'), opacity: op, transform: `translateY(${dy}px)`}}>
      {txt}
    </div>
  );
  return (
    <>
      <Ondas marca={marca} cx={width / 2} cy={yc} />
      {rest.titulo ? titulo(String(rest.titulo), tt * (1 - tc), (1 - tt) * 30) : null}
      {rest.tituloDepois ? titulo(String(rest.tituloDepois), tc, (1 - tc) * -30) : null}
      {a ? <Card marca={marca} c={a} x={interpolate(eA, [0, 1], [-w, xa]) + (xb - xa) * tr} y={yc - arco + flutua} rot={interpolate(eA, [0, 1], [-20, -3]) + tr * 14 + balanco} w={w} h={h} /> : null}
      {b ? <Card marca={marca} c={b} x={interpolate(eB, [0, 1], [width + w, xb]) - (xb - xa) * tr} y={yc + arco - flutua} rot={interpolate(eB, [0, 1], [20, 3]) - tr * 14 - balanco} w={w} h={h} /> : null}
      <div style={{position: 'absolute', left: width / 2 - 40, top: yc - 50, width: 80, textAlign: 'center', fontFamily: fonte(marca, 'texto'), fontWeight: 700, fontSize: 90, lineHeight: '100px', color: cor(marca, 'apoio_claro', '#eee'), transform: `scale(${vs * (1 - tr * 0.6)}) rotate(${tr * 180}deg)`}}>
        {String(rest.separador ?? '×')}
      </div>
    </>
  );
};

// Modo "ondas": logo/monograma pulsando em ondas + linhas de texto que entram no tempo da fala.
const OndasTexto: React.FC<{marca: Marca; rest: Record<string, unknown>; H?: number}> = ({marca, rest, H = 960}) => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const linhas = (rest.linhas as Linha[]) ?? [];
  const cx = width / 2;
  const cy = H * 0.19;
  const r = width * 0.085;
  const desenho = interpolate(frame, [4, 26], [0, 1], clamp);
  const pulso = 1 + Math.sin(frame / 9) * 0.03;
  const circ = 2 * Math.PI * r;
  const logoImg = rest.usarLogo && marca.logo ? marca.logo : null;
  return (
    <>
      <Ondas marca={marca} cx={cx} cy={cy} vel={1.6} forte />
      <svg width="100%" height={H} style={{position: 'absolute', inset: 0}}>
        <circle cx={cx} cy={cy} r={r * pulso} fill={cor(marca, 'fundo', '#111')} stroke={cor(marca, 'creme', '#fff')} strokeWidth={4} strokeDasharray={circ} strokeDashoffset={circ * (1 - desenho)} transform={`rotate(-90 ${cx} ${cy})`} />
        {logoImg ? null : (
          <text x={cx} y={cy + r * 0.27} textAnchor="middle" fill={cor(marca, 'texto', '#fff')} fontFamily={fonte(marca, 'titulo')} fontWeight={700} fontSize={r * 0.75} opacity={interpolate(frame, [16, 26], [0, 1], clamp)}>
            {String(rest.monograma ?? iniciais(marca))}
          </text>
        )}
      </svg>
      {logoImg ? <Img src={staticFile(logoImg)} style={{position: 'absolute', left: cx - r * 0.65, top: cy - r * 0.65, width: r * 1.3, height: r * 1.3, objectFit: 'contain', opacity: interpolate(frame, [16, 26], [0, 1], clamp)}} /> : null}
      <div style={{position: 'absolute', top: H * 0.33, width: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10}}>
        {linhas.map((l, i) => {
          const m = mola(frame, fps, Math.round(l.ini * fps));
          const fino = l.estilo === 'fino';
          const tam = fino ? width * 0.07 : width * 0.085;
          return (
            <div
              key={i}
              style={{
                fontFamily: fino ? fonte(marca, 'texto') : fonte(marca, 'titulo'),
                fontWeight: fino ? 300 : pesoDe(marca, 'titulo'),
                fontStyle: fino ? 'italic' : 'normal',
                fontSize: tam,
                lineHeight: 1.1,
                color: cor(marca, 'texto', '#fff'),
                background: l.estilo === 'tarja' ? cor(marca, 'primaria', '#333') : undefined,
                padding: l.estilo === 'tarja' ? `${tam * 0.05}px ${tam * 0.3}px` : 0,
                borderRadius: tam * 0.25,
                boxShadow: l.estilo === 'tarja' ? '0 16px 40px rgba(0,0,0,.35)' : undefined,
                opacity: Math.min(1, m * 1.4),
                transform: `translateY(${(1 - m) * 40}px) scale(${0.8 + 0.2 * m})`,
                filter: `blur(${(1 - Math.min(1, m)) * 8}px)`,
              }}
            >
              {l.t}
            </div>
          );
        })}
      </div>
    </>
  );
};

/**
 * Layout "bloco": o vídeo da pessoa se condensa num bloco arredondado embaixo (enquadramento centro-topo, rosto preservado)
 * e o painel ocupa a largura toda no topo. Não usa recorte de fundo: bom para trechos longos.
 * props extras: topo (0.37 — onde o bloco começa, fração da altura), margem (0.035 — laterais/base, fração da largura),
 *               foco (0.15 — posição vertical do enquadramento no bloco: 0 = topo do quadro, 0.5 = centro).
 */
// Cor da marca com transparência (qualquer formato de cor CSS).
const alfa = (c: string, pct: number) => `color-mix(in srgb, ${c} ${pct.toFixed(1)}%, transparent)`;

const Bloco: React.FC<PropsPeca & {p: number; fonteVideo: string; trim: number}> = ({marca, p, fonteVideo, trim, ...rest}) => {
  const {width, height} = useVideoConfig();
  const topo = height * Number(rest.topo ?? 0.37);
  const mg = width * Number(rest.margem ?? 0.035);
  const foco = Number(rest.foco ?? 0.15);
  const raio = width * 0.045 * p;
  const sec = cor(marca, 'secundaria', '#888');
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: cor(marca, 'fundo', '#111'), opacity: Math.min(1, p * 1.5)}} />
      <div style={{position: 'absolute', left: 0, top: 0, width, height: topo, overflow: 'hidden', opacity: p, transform: `translateY(${-40 * (1 - p)}px)`}}>
        {rest.modo === 'ondas' ? <OndasTexto marca={marca} rest={rest} H={topo} /> : <Cards marca={marca} rest={rest} H={topo} />}
      </div>
      {fonteVideo ? (
        <div
          style={{
            position: 'absolute',
            left: mg * p,
            top: topo * p,
            width: width - 2 * mg * p,
            height: height - topo * p - mg * p,
            borderRadius: raio,
            overflow: 'hidden',
            border: `2px solid ${alfa(sec, 40 * p)}`,
            boxShadow: `0 ${20 * p}px ${60 * p}px rgba(0,0,0,${0.5 * p}), 0 ${6 * p}px ${28 * p}px ${alfa(sec, 35 * p)}`,
          }}
        >
          <Video src={staticFile(fonteVideo)} muted trimBefore={trim} objectFit="cover" style={{width: '100%', height: '100%', objectPosition: `50% ${interpolate(p, [0, 1], [50, foco * 100])}%`}} />
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/**
 * Tela dividida: painel animado em cima e a pessoa embaixo. Dois layouts (prop `layout`):
 * - 'recorte' (padrão): a pessoa desliza para a metade de baixo e, com o recorte (elemento.arquivo = webm com alfa do
 *   remove-background), fica NA FRENTE do painel, cabeça inteira. Esconda a legenda (ocultarLegenda: true).
 * - 'bloco': o vídeo se condensa num bloco arredondado embaixo e o painel ocupa a largura toda no topo (ver Bloco acima).
 *   Não precisa de recorte (recortar_trechos pula); a legenda pode ficar, pois cai sobre o peito, dentro do bloco.
 * props: modo 'cards' | 'ondas', deslocamento (layout recorte: px que a pessoa desce; padrão 520 — ajuste para a cabeça
 *        não sair do quadro), cards [{texto, sub, claro}], titulo, tituloDepois, troca (s), separador |
 *        linhas [{t, ini, estilo}], monograma, usarLogo
 */
export const TelaDividida: React.FC<PropsPeca> = (props) => {
  const {marca, elemento, duracaoFrames, video, ...rest} = props;
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const entra = mola(frame, fps, 0, {damping: 16, stiffness: 140});
  const sai = interpolate(frame, [duracaoFrames - 9, duracaoFrames], [0, 1], clamp);
  const p = Math.max(0, entra - sai * sai);
  if (rest.layout === 'bloco') {
    return <Bloco {...props} p={p} fonteVideo={String(rest.video ?? video ?? '')} trim={Math.round(elemento.inicio * fps)} />;
  }
  const desloc = Number(rest.deslocamento ?? 520);
  const meio = height / 2;
  const fonteVideo = String(rest.video ?? video ?? '');
  const trim = Math.round(elemento.inicio * fps);
  return (
    <AbsoluteFill>
      {fonteVideo ? (
        <div style={{position: 'absolute', inset: 0, transform: `translateY(${desloc * p}px)`}}>
          <Video src={staticFile(fonteVideo)} muted trimBefore={trim} objectFit="cover" style={{width: '100%', height: '100%'}} />
        </div>
      ) : null}
      <div style={{position: 'absolute', left: 0, top: 0, width, height: meio, transform: `translateY(${-meio * (1 - p)}px)`, background: cor(marca, 'fundo', '#111'), overflow: 'hidden'}}>
        {rest.modo === 'ondas' ? <OndasTexto marca={marca} rest={rest} /> : <Cards marca={marca} rest={rest} />}
        <div style={{position: 'absolute', bottom: 0, left: 0, height: 6, width: `${100 * p}%`, background: cor(marca, 'secundaria', '#888')}} />
      </div>
      {elemento.arquivo ? (
        <div style={{position: 'absolute', inset: 0, transform: `translateY(${desloc * p}px)`, filter: `drop-shadow(0 -10px 30px rgba(0,0,0,${0.45 * p}))`}}>
          <Video src={staticFile(elemento.arquivo)} muted trimBefore={trimRecorte(elemento, fps)} objectFit="cover" style={{width: '100%', height: '100%'}} />
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
