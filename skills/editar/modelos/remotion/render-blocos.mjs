// Renderiza blocos da composição "Edicao" (só vídeo) e/ou o áudio inteiro, com um bundle e um navegador só.
// Chamado pelo scripts/renderizar.py: node render-blocos.mjs <tarefa.json>
// tarefa: {props, publicDir, crf, scale, blocos: [{ini, fim, saida}], audio: caminho | null}
//   ini/fim em quadros, fim exclusivo. Cada bloco é escrito em <saida>.parcial.mp4 e renomeado no fim.
import {bundle} from '@remotion/bundler';
import {openBrowser, renderMedia, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';

const tarefa = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const inputProps = JSON.parse(fs.readFileSync(tarefa.props, 'utf8'));
const seg = (t) => ((Date.now() - t) / 1000).toFixed(1) + 's';

const t0 = Date.now();
const serveUrl = await bundle({
  entryPoint: path.resolve('src/index.ts'),
  publicDir: tarefa.publicDir,
  rspack: true,
  onProgress: () => undefined,
});
console.log(`bundle ok (${seg(t0)})`);

const browser = await openBrowser('chrome');
try {
  const composition = await selectComposition({serveUrl, id: 'Edicao', inputProps, puppeteerInstance: browser});
  const comum = {composition, serveUrl, inputProps, puppeteerInstance: browser, imageFormat: 'jpeg', logLevel: 'error'};
  for (const [i, b] of tarefa.blocos.entries()) {
    const t = Date.now();
    const parcial = b.saida.replace(/\.mp4$/, '.parcial.mp4');
    await renderMedia({
      ...comum,
      codec: 'h264',
      outputLocation: parcial,
      frameRange: [b.ini, b.fim - 1],
      muted: true,
      crf: tarefa.crf,
      scale: tarefa.scale,
    });
    fs.renameSync(parcial, b.saida);
    console.log(`bloco ${i + 1}/${tarefa.blocos.length} (quadros ${b.ini}-${b.fim - 1}) ok em ${seg(t)}`);
  }
  if (tarefa.audio) {
    const t = Date.now();
    const parcial = tarefa.audio.replace(/(\.[a-z0-9]+)$/, '.parcial$1');
    await renderMedia({...comum, codec: 'wav', outputLocation: parcial});
    fs.renameSync(parcial, tarefa.audio);
    console.log(`áudio ok em ${seg(t)}`);
  }
} finally {
  await browser.close({silent: true});
}
console.log(`total ${seg(t0)}`);
