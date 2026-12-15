import {getAvailableFonts} from '@remotion/google-fonts';
import {loadFont as carregarLocal} from '@remotion/fonts';
import {continueRender, delayRender, staticFile} from 'remotion';
import type {Marca} from './tipos';

const carregadas = new Set<string>();

// Carrega as fontes da marca (Google Fonts pelo nome, ou arquivo local em public/) antes de renderizar.
export const carregarFontesDaMarca = (marca: Marca) => {
  for (const f of Object.values(marca.fontes ?? {})) {
    const chave = `${f.familia}-${f.peso ?? 400}`;
    if (!f?.familia || carregadas.has(chave)) continue;
    carregadas.add(chave);
    const h = delayRender(`fonte ${chave}`);
    const fim = () => continueRender(h);
    if (f.origem === 'local' && f.arquivo) {
      // fonte variável: registra a faixa toda, senão o navegador usa a instância padrão para qualquer peso
      const variavel = /variable|\bvf\b|\[wght\]/i.test(f.arquivo);
      carregarLocal({family: f.familia, url: staticFile(f.arquivo), weight: variavel ? '100 900' : String(f.peso ?? 400)}).then(fim, fim);
      continue;
    }
    const g = getAvailableFonts().find((x) => x.fontFamily.toLowerCase() === f.familia.toLowerCase());
    if (!g) {
      console.warn(`Fonte ${f.familia} não está no Google Fonts: use origem "local"`);
      fim();
      continue;
    }
    g.load()
      .then((m) => {
        const info = m.getInfo();
        const pesos = Object.keys(info.fonts.normal ?? {});
        const peso = pesos.includes(String(f.peso)) ? String(f.peso) : pesos[pesos.length - 1];
        const r = m.loadFont('normal', {weights: [peso], subsets: ['latin', 'latin-ext'].filter((s) => info.subsets.includes(s))});
        return r.waitUntilDone();
      })
      .then(fim, fim);
  }
};

export type Papel = 'titulo' | 'texto' | 'legenda' | 'impacto';

export const familia = (marca: Marca, papel: Papel) =>
  (marca.fontes?.[papel] ?? marca.fontes?.titulo ?? marca.fontes?.texto)?.familia ?? 'sans-serif';

export const peso = (marca: Marca, papel: Papel) =>
  (marca.fontes?.[papel] ?? marca.fontes?.titulo)?.peso ?? 700;
