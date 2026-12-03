// Motor compartido de los videos. Cada página define antes:
//   window.VIDEO = { duration, cuts: [segundos con destello], drop: segundo en que entra el ritmo }
// seek(t) deja la página en el instante t; render.js lo llama cuadro por cuadro.
const { duration: DURATION, cuts: CUTS, drop: DROP } = window.VIDEO;
const FRAMES = 120;                       // cuadros por toma grabada con video/escena.js
const frames = {};

// Logo de Ynera, para usar con <svg viewBox="-4 -4 491 118"><use href="#lockup"/></svg>.
document.body.insertAdjacentHTML('beforeend', `<svg width="0" height="0" style="position:absolute"><defs>
  <g id="lockup" fill="currentColor"><g transform="translate(0 -4)"><path d="M26.526 11.511 A54 54 0 0 1 81.474 11.511 L56.828 36.157 Q54 38.985 51.172 36.157 Z"/><path d="M13.918 21.813 L43.072 50.967 Q45.9 53.795 45.9 57.795 V111.389 A54 54 0 0 1 13.918 21.813 Z"/><path d="M94.082 21.813 L64.928 50.967 Q62.1 53.795 62.1 57.795 V111.389 A54 54 0 0 0 94.082 21.813 Z"/></g><g fill-rule="evenodd"><path d="M126 8 H149 L173 32 L197 8 H220 L184 44 Q181 47 181 52 V108 H165 V52 Q165 47 162 44 Z"/><path d="M212 108 V41 L223 36 Q227 34 227 38 V47 C232 39 240 34 250 34 C267 34 275 46 275 64 V108 H260 V65 C260 53 256 48 247 48 C236 48 227 57 227 70 V108 Z"/><path transform="translate(14.3 0) scale(.95 1)" d="M356 96 C348 105 338 110 324 110 C301 110 286 95 286 73 C286 50 299 34 321 34 C342 34 353 49 353 70 V75 H301 C302 89 310 97 324 97 C333 97 340 93 346 86 Z M301 64 H338 C336 53 330 47 320 47 C310 47 303 53 301 64 Z"/><path transform="translate(-4 0)" d="M368 108 V40 L383 34 V49 C388 39 396 34 405 34 C408 34 411 35 414 38 L404 48 C402 47 401 47 398 47 C388 47 383 61 383 77 V108 Z"/><path transform="translate(-16 0)" d="M430 47 C438 38 447 34 459 34 C481 34 492 46 492 65 V108 H479 L477 98 C472 106 464 110 453 110 C437 110 427 100 427 87 C427 72 441 63 462 63 C468 63 474 65 479 67 V64 C479 53 473 47 461 47 C451 47 444 52 439 58 Z M479 79 C473 76 468 75 463 75 C450 75 442 79 442 87 C442 94 447 98 455 98 C469 98 479 89 479 80 Z"/></g></g>
</defs></svg>`);

// Precarga las tomas de la escena 3D. window.ready resuelve cuando están todas.
window.ready = Promise.all([...new Set([...document.querySelectorAll('[data-seq]')].map(c => c.dataset.seq))].map(name =>
  Promise.all(Array.from({length: FRAMES}, (_, i) => {
    const img = new Image();
    img.src = `escena/${name}-${String(i).padStart(3, '0')}.jpg`;
    return img.decode().then(() => img, () => null);
  })).then(list => { frames[name] = list; })
)).then(() => document.fonts.ready);

function seek(t) {
  document.getAnimations().forEach(a => { a.pause(); a.currentTime = t * 1000; });

  for (const sc of document.querySelectorAll('.sc')) {
    const on = t >= +sc.dataset.in && t < +sc.dataset.out;
    sc.style.visibility = on ? 'visible' : 'hidden';
    if (!on) continue;
    // Fondo: recorre la toma durante la escena, con un leve acercamiento.
    for (const c of sc.querySelectorAll('[data-seq]')) {
      const list = frames[c.dataset.seq];
      if (!list) continue;
      const span = Math.min(+sc.dataset.out, DURATION) - +sc.dataset.in;
      const p = Math.min(Math.max((t - +sc.dataset.in) / span, 0), 1);
      const img = list[Math.min(FRAMES - 1, Math.floor(p * (FRAMES - 1)))];
      const ctx = c.getContext('2d');
      const z = 1 + p * 0.06;
      ctx.fillStyle = '#17131F'; ctx.fillRect(0, 0, 1080, 1920);
      if (img) ctx.drawImage(img, 540 - 540 * z, 960 - 960 * z, 1080 * z, 1920 * z);
    }
  }

  // Contadores.
  for (const el of document.querySelectorAll('[data-count]')) {
    const p = Math.min(Math.max((t - el.dataset.from) / (el.dataset.to - el.dataset.from), 0), 1);
    const v = Math.round(+el.dataset.count * (1 - Math.pow(1 - p, 3)));
    el.textContent = (el.dataset.prefix || '') + v.toLocaleString('es-AR') + (el.dataset.suffix || '');
  }
  // Texto que se escribe.
  for (const el of document.querySelectorAll('[data-type]')) {
    const p = Math.min(Math.max((t - el.dataset.from) / (el.dataset.to - el.dataset.from), 0), 1);
    const text = el.dataset.type;
    el.textContent = text.slice(0, Math.round(text.length * p));
    el.style.display = t < +el.dataset.from ? 'none' : '';
  }
  for (const el of document.querySelectorAll('[data-show]')) {
    el.style.display = t >= +el.dataset.show && t < +el.dataset.hide ? '' : 'none';
  }

  // Destello en los cortes y pequeño golpe de cámara al entrar el ritmo.
  const flash = Math.max(0, ...CUTS.map(c => t >= c ? Math.exp(-(t - c) * 14) : 0));
  document.getElementById('flash').style.opacity = (flash * 0.55).toFixed(3);
  const hit = t >= DROP ? Math.exp(-(t - DROP) * 6) : 0;
  document.getElementById('stage').style.transform =
    `translate(${(Math.sin(t * 90) * 14 * hit).toFixed(1)}px,${(Math.cos(t * 70) * 14 * hit).toFixed(1)}px) scale(${1 + 0.03 * hit})`;
  document.getElementById('bar').style.width = `${(t / DURATION) * 100}%`;
}
window.seek = seek;

const q = new URLSearchParams(location.search).get('t');
if (q !== null) window.ready.then(() => seek(Number(q)));
