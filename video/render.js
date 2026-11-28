// Exporta una página de video a MP4 (1080×1920, 30 cuadros por segundo).
// Uso, desde la raíz del repositorio:
//   node video/escena.js                 (una vez: graba la escena 3D del sitio en video/escena/)
//   python3 video/musica.py [nombre]
//   node video/render.js [nombre]
// nombre: video (general, por omisión), datos, ciberseguridad o desarrollo.
// Lee video/<nombre>.html y escribe video/ynera.mp4 o video/ynera-<nombre>.mp4.
// Requiere Playwright con Chromium y ffmpeg instalados.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');

const FPS = 30;
const dir = __dirname;
const name = process.argv[2] || 'video';
const suffix = name === 'video' ? '' : `-${name}`;
const output = `ynera${suffix}.mp4`;

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.join(dir, `${name}.html`));
  await page.evaluate(() => window.ready);
  const SECONDS = await page.evaluate(() => window.VIDEO.duration);
  await Promise.all((await page.$$('img')).map(img => img.evaluate(el => el.decode())));

  const ffmpeg = spawn('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-i', path.join(dir, `musica${suffix}.wav`),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-t', String(SECONDS), '-movflags', '+faststart',
    path.join(dir, output),
  ], { stdio: ['pipe', 'inherit', 'inherit'] });

  const total = FPS * SECONDS;
  for (let frame = 0; frame < total; frame++) {
    await page.evaluate(t => window.seek(t), frame / FPS);
    const shot = await page.screenshot({ type: 'jpeg', quality: 96 });
    if (!ffmpeg.stdin.write(shot)) await new Promise(done => ffmpeg.stdin.once('drain', done));
    if (frame % 150 === 0) console.log(`cuadro ${frame}/${total}`);
  }
  ffmpeg.stdin.end();
  await new Promise(done => ffmpeg.on('close', done));
  await browser.close();
  console.log(`Listo: video/${output}`);
})();
