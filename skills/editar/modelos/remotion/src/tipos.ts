// Props da composição "Edicao" — geradas por scripts/renderizar.py a partir de trabalho/edicao.json + brand.json.
export type Marca = {
  nome?: string;
  cores: Record<string, string>;
  fontes: Record<string, {familia: string; peso?: number; origem?: 'google' | 'local'; arquivo?: string}>; // papéis: titulo, texto, legenda, impacto (opcional)
  legenda?: {
    cor?: string;
    destaque?: string;
    destaque_fundo?: string | null; // tarja atrás das palavras-chave (texto na cor 'destaque')
    fundo?: string | null;
    contorno?: string | null;
    caixa_alta?: boolean;
    palavras_por_pagina?: number;
    posicao?: 'terco-inferior' | 'centro' | 'superior';
    animacao?: 'pop' | 'subir' | 'nenhuma';
  };
  logo?: string | null; // caminho dentro de public/
};

export type Palavra = {texto: string; inicioMs: number; fimMs: number; destaque?: boolean};

export type Elemento = {
  tipo: 'titulo' | 'chamada' | 'logo' | 'insert' | 'imagem' | 'zoom' | 'custom';
  inicio: number; // segundos no vídeo final
  duracao: number;
  texto?: string;
  subtexto?: string;
  arquivo?: string; // dentro de public/ (insert, imagem, peças do HyperFrames)
  inicioFonte?: number; // insert: de onde começa no arquivo (s)
  recorteInicio?: number; // recorte por trecho (recortar_trechos.py): segundo do cortado.mp4 em que o arquivo de recorte começa
  recorte?: boolean; // custom: true = recortar_trechos.py gera o recorte deste elemento; false = não gera
  posicao?: 'topo' | 'centro' | 'baixo' | 'canto';
  intensidade?: number; // zoom: 1.08 = 8%
  componente?: string; // custom: nome registrado em efeitos/index.ts
  props?: Record<string, unknown>;
  ocultarLegenda?: boolean;
};

export type Som = {arquivo: string; inicio: number; volume?: number};

export type EdicaoProps = {
  video: string; // dentro de public/
  largura: number;
  altura: number;
  fps: number;
  duracaoSegundos: number; // total da composição (vídeo + duracaoExtra)
  duracaoVideo?: number; // duração do cortado.mp4; depois dela só fundo/elementos/música
  marca: Marca;
  palavras: Palavra[];
  legendaAtiva: boolean;
  elementos: Elemento[];
  sons: Som[];
  musica?: {arquivo: string; volume: number; volumeSobFala: number; inicioFonte?: number} | null;
  falaIntervalos: [number, number][]; // segundos, para ducking da música
};
