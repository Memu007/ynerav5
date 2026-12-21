// Graba la escena 3D del sitio en movimiento, capítulo por capítulo, como secuencias de imágenes
// en video/escena/ (no se versionan). El video las usa de fondo.
// Uso, desde la raíz del repositorio:  node video/escena.js
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '../public');
const out = path.join(__dirname, 'escena');
const FRAMES = 120; // 4 s a 30 cuadros por segundo
// Tramo de desplazamiento de cada capítulo: [selector, desde, hasta] en fracción de su alto.
const TAKES = {
  semilla: ['.chap.hero', 0.0, 0.5],
  raices: ['#raices', 0.0, 0.8],
  corteza: ['#corteza', 0.0, 0.75],
  copa: ['#copa', 0.0, 0.7],
  bosque: ['#copa', 0.82, 0.99],
};
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };

(async () => {
  const server = http.createServer((req, res) => {
    const file = path.join(root, decodeURIComponent(req.url.split('?')[0]));
    fs.readFile(file, (err, data) => {
      if (err) { res.writeHead(404); res.end(); return; }
      res.writeHead(200, { 'content-type': types[path.extname(file)] || 'application/octet-stream' });
      res.end(data);
    });
  }).listen(0);
  const port = server.address().port;

  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  await page.goto(`http://localhost:${port}/index.html?scene=night`);
  await page.waitForTimeout(5000);
  // Solo la escena: se oculta todo el texto y la navegación.
  await page.addStyleTag({ content: '.nav,nav,header,.mbar,#labels,figcaption,.chap *{visibility:hidden!important}' });
  fs.mkdirSync(out, { recursive: true });

  const scrollTo = (selector, fraction) => page.evaluate(([selector, fraction]) => {
    const el = document.querySelector(selector);
    const y = el.getBoundingClientRect().top + scrollY + el.offsetHeight * fraction;
    scrollTo(0, y);
    if (window.__lenis) window.__lenis.scrollTo(y, { immediate: true, force: true });
  }, [selector, fraction]);

  const frame = (name, i) => path.join(out, `${name}-${String(i).padStart(3, '0')}.jpg`);
  for (const [name, [selector, from, to]] of Object.entries(TAKES)) {
    // Una toma completa no se vuelve a grabar; para rehacerla, borrar sus cuadros.
    if (fs.existsSync(frame(name, FRAMES - 1))) { console.log('ya grabado', name); continue; }
    await scrollTo(selector, from);
    await page.waitForTimeout(3000); // deja asentar la cámara antes de grabar
    for (let i = 0; i < FRAMES; i++) {
      await scrollTo(selector, from + (to - from) * (i / (FRAMES - 1)));
      await page.waitForTimeout(110);
      await page.screenshot({ path: frame(name, i), type: 'jpeg', quality: 90 });
    }
    console.log('grabado', name);
  }
  await browser.close();
  server.close();
})();
