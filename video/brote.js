// Brote, la mascota, y los subtítulos grandes palabra por palabra. Guía en BROTE.md.
// Se carga después de base.js. La página describe su guion con datos y llama:
//   const mover = brote({ voz, lugar, poses, golpes, parpadeos });
//   const subs = subtitulos(FRASES), punch = camara(GOLPES);
//   const seekBase = window.seek; window.seek = t => { seekBase(t); mover(t); subs(t); punch(t); };
// Todo depende solo de t, para que el render salga siempre igual.

const clamp = (v, a = 0, b = 1) => Math.min(Math.max(v, a), b);
const ease = p => 1 - Math.pow(1 - clamp(p), 3);
const lerp = (a, b, p) => a + (b - a) * p;

// Brazos: [izquierdo, derecho], como "M x y Q cx cy x y" en coordenadas del dibujo.
const BRAZOS = {
  normal:   [[2, 70, -10, 84, -6, 96], [106, 70, 118, 84, 114, 96]],
  saluda:   [[2, 70, -10, 84, -6, 96], [106, 70, 122, 60, 122, 42]],
  senala:   [[2, 70, -10, 84, -6, 96], [106, 70, 124, 58, 136, 40]],
  izquierda:[[2, 70, -16, 58, -28, 40], [106, 70, 118, 84, 114, 96]],
  arriba:   [[2, 70, -24, 48, -20, 8], [106, 70, 118, 84, 114, 96]],
  contento: [[2, 70, -14, 60, -14, 44], [106, 70, 122, 60, 122, 44]],
  alerta:   [[2, 70, -14, 56, -18, 38], [106, 70, 122, 56, 126, 38]],
  duda:     [[2, 70, -16, 72, -24, 60], [106, 70, 124, 72, 132, 60]],
};
const camino = n => `M${n[0]} ${n[1]} Q${n[2]} ${n[3]} ${n[4]} ${n[5]}`;

const DIBUJO = `
  <defs>
    <path id="p-top" d="M26.526 7.511 A54 54 0 0 1 81.474 7.511 L56.828 32.157 Q54 34.985 51.172 32.157 Z"/>
    <path id="p-izq" d="M13.918 17.813 L43.072 46.967 Q45.9 49.795 45.9 53.795 V107.389 A54 54 0 0 1 13.918 17.813 Z"/>
    <path id="p-der" d="M94.082 17.813 L64.928 46.967 Q62.1 49.795 62.1 53.795 V107.389 A54 54 0 0 0 94.082 17.813 Z"/>
  </defs>
  <ellipse id="sombra" cx="54" cy="116" rx="44" ry="6" fill="#000" opacity=".35"/>
  <g id="cuerpo">
    <g id="hojas">
      <path d="M54 6 C54 -6 54 -12 54 -18" stroke="#5FD39A" stroke-width="5" fill="none" stroke-linecap="round"/>
      <path d="M54 -14 C44 -30 28 -28 24 -22 C32 -14 46 -12 54 -14 Z" fill="#5FD39A"/>
      <path d="M54 -18 C62 -34 80 -34 84 -26 C76 -18 62 -16 54 -18 Z" fill="#5FD39A"/>
    </g>
    <use href="#p-top" fill="var(--leaf)"/><use href="#p-izq" fill="var(--root)"/><use href="#p-der" fill="var(--bark)"/>
    <path id="brazo-i" fill="none" stroke-width="7" stroke-linecap="round" stroke="var(--root)"/>
    <path id="brazo-d" fill="none" stroke-width="7" stroke-linecap="round" stroke="var(--bark)"/>
    <g id="ojos">
      <ellipse cx="33" cy="62" rx="10.5" ry="13" fill="#fff"/><ellipse cx="75" cy="62" rx="10.5" ry="13" fill="#fff"/>
      <circle class="pupila" cx="35" cy="65" r="7" fill="#17131F"/><circle class="pupila" cx="77" cy="65" r="7" fill="#17131F"/>
      <circle cx="37.5" cy="61.5" r="2.4" fill="#fff"/><circle cx="79.5" cy="61.5" r="2.4" fill="#fff"/>
    </g>
    <g id="ojos-contento" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round">
      <path d="M24 64 Q33 54 42 64"/><path d="M66 64 Q75 54 84 64"/>
    </g>
    <g fill="#fff" opacity=".3"><ellipse cx="24" cy="80" rx="6" ry="3.5"/><ellipse cx="84" cy="80" rx="6" ry="3.5"/></g>
    <path id="sonrisa" d="M45 85 Q54 93 63 85" stroke="#17131F" stroke-width="5" fill="none" stroke-linecap="round"/>
    <ellipse id="boca" cx="54" cy="87" fill="#17131F"/>
  </g>`;

// voz: segundo en que arranca la voz. lugar: [[t, cx, cy, ancho, duración]] en px del cuadro; salta hacia
// cada uno en 0,4 s, o en la duración si se da. Duración 0: aparece ahí, para entrar por el otro lado tras un corte.
// poses: [[t, nombre]]. golpes: segundos en que salta y se aplasta. parpadeos: segundos fijos.
function brote({ voz, lugar, poses, golpes, parpadeos }) {
  const el = document.getElementById('brote');
  el.setAttribute('viewBox', '-30 -40 168 168');
  el.innerHTML = DIBUJO;
  const $ = id => el.querySelector('#' + id);
  const pupilas = el.querySelectorAll('.pupila');

  return t => {
    // Lugar y tamaño: va de un lugar al otro en un salto en arco, inclinado hacia donde va.
    const i = lugar.findLastIndex(l => l[0] <= t);
    const ahora = lugar[Math.max(i, 0)], antes = lugar[Math.max(i - 1, 0)];
    const dur = ahora[4] ?? 0.4, v = dur ? clamp((t - ahora[0]) / dur) : 1, m = ease(v);
    const [cx, cy, w] = [1, 2, 3].map(k => lerp(antes[k], ahora[k], m));
    const dx = ahora[1] - antes[1], tramo = Math.hypot(dx, ahora[2] - antes[2]);
    const arco = v < 1 ? Math.sin(Math.PI * v) * Math.min(0.35 * w, 0.25 * tramo) : 0;
    const inclina = v < 1 ? Math.sign(dx) * Math.min(10, Math.abs(dx) / 30) * Math.sin(Math.PI * v) : 0;
    const e = clamp((t - lugar[0][0]) / 0.5);
    const entra = (1 - e) ** 3 * Math.cos(e * 5) * 700;

    // Golpe: salta 0,3 s y al caer se aplasta, con un resorte que se apaga.
    const g = golpes.filter(x => x <= t).pop();
    const d = g === undefined ? 9 : t - g;
    const salto = d < 0.3 ? Math.sin(Math.PI * d / 0.3) * 0.12 * w : 0;
    const resorte = d >= 0.3 ? Math.exp(-(d - 0.3) * 7) * Math.cos((d - 0.3) * 24) : 0;
    const estira = d < 0.3 ? 0.12 * Math.sin(Math.PI * d / 0.3) : -0.2 * resorte;
    Object.assign(el.style, { left: `${cx - w / 2}px`, top: `${cy - w / 2 - salto - arco + entra}px`, width: `${w}px` });

    // Boca según el volumen de la voz en este cuadro; en los picos cabecea.
    const b = window.BOCA[Math.round((t - voz) * 30)] || 0;
    const habla = b > 0.08;
    $('sonrisa').style.display = habla ? 'none' : '';
    $('boca').style.display = habla ? '' : 'none';
    $('boca').setAttribute('rx', (8 + 5 * b).toFixed(1));
    $('boca').setAttribute('ry', (2 + 9 * b).toFixed(1));

    // Pose, con los brazos interpolados en 0,15 s para que no salten.
    const pi = poses.findLastIndex(p => p[0] <= t);
    const [desde, pose] = poses[Math.max(pi, 0)];
    const previa = poses[Math.max(pi - 1, 0)][1];
    const p = ease((t - desde) / 0.15);
    ['brazo-i', 'brazo-d'].forEach((id, k) =>
      $(id).setAttribute('d', camino(BRAZOS[pose][k].map((n, j) => lerp(BRAZOS[previa][k][j], n, p)))));
    const ola = pose === 'saluda' ? 16 * Math.sin((t - desde) * 16) : 0;
    $('brazo-d').setAttribute('transform', `rotate(${ola.toFixed(1)} 106 70)`);

    // Respira; aplastado o estirado desde la base; en alerta tiembla el primer 0,4 s.
    const resp = 0.02 * Math.sin(t * Math.PI * 2 / 2.4);
    const sy = 1 + resp + estira, sx = 1 - resp - estira * 0.7;
    const tiembla = pose === 'alerta' && t - desde < 0.4 ? 3 * Math.sin(t * 80) : 0;
    $('cuerpo').setAttribute('transform',
      `translate(${tiembla.toFixed(2)} ${(-2.5 * b).toFixed(2)}) rotate(${inclina.toFixed(2)} 54 108) translate(54 108) scale(${sx.toFixed(3)} ${sy.toFixed(3)}) translate(-54 -108)`);
    $('hojas').setAttribute('transform', `rotate(${(4 * Math.sin(t * Math.PI * 2 / 1.9) + 14 * resorte).toFixed(2)} 54 6)`);
    $('sombra').setAttribute('rx', (44 * Math.max(0.2, 1 - (salto + arco) / w * 3)).toFixed(1));

    // Ojos: arcos si está contento, pupilas chicas en alerta, parpadeo en momentos fijos.
    const contento = pose === 'contento';
    $('ojos').style.display = contento ? 'none' : '';
    $('ojos-contento').style.display = contento ? '' : 'none';
    pupilas.forEach(c => c.setAttribute('r', pose === 'alerta' ? 4.5 : 7));
    const parpadeo = parpadeos.some(x => t >= x && t < x + 0.12);
    $('ojos').setAttribute('transform', parpadeo ? 'translate(0 62) scale(1 .1) translate(0 -62)' : '');
  };
}

// frases: [texto, tiempos]. Cada palabra del texto entra de golpe en su tiempo (Whisper + voz).
// tiempos = 0: la frase ya está en pantalla desde el primer cuadro (es la miniatura del video).
// *palabra* se resalta con el color --c de la frase: [texto, tiempos, color].
// Cada frase queda hasta que empieza la siguiente.
function subtitulos(frases) {
  const caja = document.getElementById('sub');
  const nodos = frases.map(([texto, tiempos, color]) => {
    const p = document.createElement('p');
    if (color) p.style.setProperty('--c', color);
    texto.split(' ').forEach((w, k) => {
      const s = document.createElement('span');
      s.textContent = w.replaceAll('*', '');
      if (w.includes('*')) s.className = 'hl';
      if (tiempos) { s.classList.add('a', 'slam'); s.style.setProperty('--d', tiempos[k]); }
      p.append(k ? ' ' : '', s);
    });
    caja.append(p);
    return p;
  });
  const inicio = frases.map(([, tiempos]) => (tiempos ? tiempos[0] : 0));
  frases.forEach(([texto, tiempos]) => {
    if (tiempos && tiempos.length !== texto.split(' ').length) throw new Error(`Faltan tiempos: ${texto}`);
  });
  return t => {
    const actual = inicio.findLastIndex(x => x <= t);
    nodos.forEach((p, k) => { p.style.visibility = k === actual ? 'visible' : 'hidden'; });
  };
}

// Golpe de cámara: el cuadro se acerca un instante en cada momento fuerte. Usa `scale`,
// aparte del `transform` que base.js le pone a #stage en el corte del ritmo.
function camara(golpes) {
  const stage = document.getElementById('stage');
  return t => {
    const g = golpes.filter(x => x <= t).pop();
    stage.style.scale = g === undefined ? 1 : (1 + 0.05 * Math.exp(-(t - g) * 9)).toFixed(4);
  };
}
