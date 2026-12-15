// Fase 2 — rodar na página do site do cliente com a ferramenta de JavaScript do navegador.
// Devolve as cores reais calculadas pelo CSS (ponderadas pela área visível), fontes de títulos e texto,
// variáveis CSS de :root, theme-color e candidatos a logo.
(() => {
  const toHex = (c) => {
    const m = c && c.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/);
    if (!m || (m[4] !== undefined && parseFloat(m[4]) < 0.5)) return null;
    return '#' + [m[1], m[2], m[3]].map((n) => (+n).toString(16).padStart(2, '0')).join('').toUpperCase();
  };
  const peso = {};
  const somar = (hex, area, papel) => {
    if (!hex) return;
    peso[hex] = peso[hex] || { hex, area: 0, papeis: new Set() };
    peso[hex].area += area;
    peso[hex].papeis.add(papel);
  };
  const visiveis = [...document.querySelectorAll('body *')].filter((el) => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return r.width > 4 && r.height > 4 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.1;
  });
  for (const el of visiveis.slice(0, 4000)) {
    const s = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    const area = Math.min(r.width * r.height, innerWidth * innerHeight);
    somar(toHex(s.backgroundColor), area, 'fundo');
    if (el.childNodes && [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()))
      somar(toHex(s.color), Math.min(area, 20000), 'texto');
    if (el.matches('a, button, [class*="btn"], [class*="button"]')) somar(toHex(s.backgroundColor) || toHex(s.color), 50000, 'acao');
  }
  const fonte = (sel) => {
    const el = document.querySelector(sel);
    if (!el) return null;
    const s = getComputedStyle(el);
    return { familia: s.fontFamily, peso: s.fontWeight, tamanho: s.fontSize, caixa: s.textTransform, espacamento: s.letterSpacing };
  };
  const vars = {};
  const raiz = getComputedStyle(document.documentElement);
  for (const sheet of [...document.styleSheets]) {
    let regras = [];
    try { regras = [...sheet.cssRules]; } catch (e) { continue; }
    for (const r of regras) {
      if (r.selectorText === ':root' && r.style) {
        for (const p of r.style) if (p.startsWith('--')) vars[p] = raiz.getPropertyValue(p).trim();
      }
    }
  }
  const logos = [...document.querySelectorAll('img, svg')]
    .filter((el) => /logo|brand|marca/i.test([el.getAttribute('src'), el.getAttribute('alt'), el.className?.baseVal ?? el.className, el.id, el.closest('a')?.getAttribute('href') === '/' ? 'logo' : ''].join(' ')))
    .slice(0, 6)
    .map((el) => (el.tagName === 'IMG' ? { tipo: 'img', src: el.currentSrc || el.src } : { tipo: 'svg', svg: el.outerHTML.slice(0, 20000) }));
  const fontesCarregadas = [...document.fonts].filter((f) => f.status === 'loaded').map((f) => `${f.family} ${f.weight} ${f.style}`);
  return {
    url: location.href,
    themeColor: document.querySelector('meta[name="theme-color"]')?.content || null,
    cores: Object.values(peso).sort((a, b) => b.area - a.area).slice(0, 14).map((c) => ({ hex: c.hex, area: Math.round(c.area), papeis: [...c.papeis] })),
    fontes: { h1: fonte('h1'), h2: fonte('h2'), corpo: fonte('p') || fonte('body'), botao: fonte('button, a[class*="btn"]') },
    fontesCarregadas: [...new Set(fontesCarregadas)].slice(0, 20),
    variaveisCss: Object.fromEntries(Object.entries(vars).filter(([k, v]) => /color|cor|font|brand|primary|secondary|accent/i.test(k) || /^#|rgb/.test(v)).slice(0, 60)),
    logos,
    favicon: document.querySelector('link[rel~="icon"]')?.href || null,
    ogImage: document.querySelector('meta[property="og:image"]')?.content || null,
  };
})();
