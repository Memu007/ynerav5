# Brote: mascota y voz de los TikTok de Ynera

Lo que está decidido y lo que falta aprobar, para no depender de la memoria de nadie.

## Decidido

- **Plan:** 2 videos por semana, unos 45 s cada uno, para dueños de pymes.
- **Mascota:** la propuesta B, "Brote", de `mascota.html` / `mascota.png`. Tiene el símbolo de Ynera como cara, un brote arriba y bracitos.
- **Nombre en el guion:** se escribe "Inera" para que la voz lo pronuncie bien. En pantalla se escribe "Ynera".
- **Voz:** Puck, de Gemini TTS, modelo `gemini-3.1-flash-tts-preview`, generada con `voz.py`. El tono es cálido y amigable, sin ser vendedor ni exagerado. El acento es latino neutro, para que sirva en toda la región.
  - La muestra aprobada es `voz-referencia.mp3`. El TTS no sale igual dos veces, así que cada audio nuevo se compara de oído con esa.
- **Tema de cada video:** tiene que llevar a algo que Ynera vende (datos, ciberseguridad de accesos y copias, IA aplicada). Un consejo suelto, aunque sea útil, no sirve.
- **Voces descartadas:**
  - Piper, Kokoro y Chatterbox: sonaban mal.
  - Zephyr, Leda y Fenrir: molestas.
  - Sulafat, Vindemiatrix, Algieba y Charon: demasiado planas.
  - Grabar la voz del dueño: descartado.

### Cómo generar la voz

```bash
GEMINI_API_KEY=... python3 video/voz.py guion.txt voz.mp3 [modelo]
```

- **La clave** está en Google AI Studio. Nunca va al repo.
- **Cupo gratis:** 10 audios por día por modelo. Modelos con TTS: `gemini-3.8-flash-tts`, `gemini-3.1-flash-tts-preview`, `gemini-2.5-flash-preview-tts` y `gemini-2.5-pro-preview-tts`.
- **Lectura de instrucciones:** si el prompt no dice "Read aloud ONLY the transcript…", Gemini lee el estilo en voz alta. Tampoco conviene alargar el estilo, porque con prompts largos vuelve a pasar.
- **Verificación:** transcribir el audio con Whisper y comparar con el guion. Así se detectan palabras cambiadas, por ejemplo "la ella" en vez de "la AI".

### Cómo hacer que Brote hable

`brote.html` es una prueba de 10 s con todo armado: voz, boca, poses, subtítulo palabra por palabra y el mail de ejemplo.

```bash
python3 video/boca.py video/voz-referencia.mp3 video/brote-boca.js
node video/render.js brote
```

- `boca.py` mide el volumen de la voz en cada cuadro y escribe cuánto abre la boca (`brote-boca.js`, se rehace, no va al repo).
- La página pide su voz con `VIDEO.voice = { src, at }`; `render.js` la mezcla a partir del segundo `at` y, si hay música, la baja al 30%.
- Los tiempos de cada palabra del subtítulo salen de Whisper (`word_timestamps=True`) sobre el mismo audio.
- Brote se achica a la esquina en una pausa de la voz y sin subtítulo, porque en el camino lo tapa.

### Lo que se sabe de voces que retienen

La evidencia es poca:

- Una voz que suena segura convence más que una entusiasta: un poco rápida, con variación de tono y sin exagerar. [Wharton](https://faculty.wharton.upenn.edu/wp-content/uploads/2019/01/Voice-Persuades.pdf), [PubMed](https://pubmed.ncbi.nlm.nih.gov/31192632/).
- El tono de charla rinde más que el de locutor. Es una hipótesis, no está probado. [UCLA](https://languagedlife.ucla.edu/sociolinguistics/the-tiktok-influencer-voice-do-sociolinguistic-features-influence-the-success-of-tiktok-videos).
- Lo que más pesa es el gancho de los primeros 2 s: el 55% frena el scroll por eso. [Clutch](https://clutch.co/resources/what-makes-viewers-watch).
- Mucha gente mira sin sonido, así que todo lo importante también va escrito en pantalla.

La prueba real es publicar y comparar retención.

## Propuesta: falta aprobar

### Cómo se mueve Brote

La idea es usar pocos movimientos y que se vean bien. Todo es SVG, con las poses que ya están en `mascota.html`. `seek(t)` de `base.js` lo deja en cada cuadro, igual que el resto del video.

| Movimiento | Qué hace | Cuándo |
|---|---|---|
| Respirar | Se estira apenas en vertical (2%) en un ciclo de 2,4 s; las hojas del brote se mecen ±4° | Siempre |
| Parpadear | Cierra los ojos 0,12 s, cada 3 a 5 s en momentos fijos (no al azar, así el render sale siempre igual) | Siempre |
| Hablar | La boca se abre según el volumen de la voz en cada cuadro: cerrada es la sonrisa, abierta es la elipse. En los picos de volumen la cabeza baja 3 px | Mientras habla |
| Entrar | Sube desde abajo con un pequeño rebote (0,4 s) | Al aparecer |
| Señalar | Un brazo apunta a lo que está en pantalla | Cuando muestra algo |
| Alerta | Brazos arriba y ojos grandes, con una sacudida corta (0,3 s) | En el gancho |
| Contento | Ojos en arco | En el cierre |

- **Qué no hace:** no camina, no es 3D y la boca no forma cada sílaba, solo se abre y se cierra. Para una mascota de caricatura alcanza, y es barato de mantener.
- **Dónde va:**
  - En el gancho, grande y centrado.
  - En el resto, abajo a un costado, a unos 380 px de ancho, para dejar el centro al contenido.
- **Sonido:** `render.js` hoy mezcla solo la música. Hay que sumarle la voz y bajar la música mientras Brote habla.

### Primer video: "La factura que no tenés que pagar" (~45 s, ~100 palabras)

**Descartado:** la estafa por mail no lleva a ningún servicio de Ynera. Queda como ejemplo de estructura (gancho, 3 señales, qué hacer).

Este es el formato "Alerta de la semana": una estafa o riesgo concreto y cómo darse cuenta. El otro formato semanal queda por definir.

| Tiempo | Brote | Pantalla | Dice |
|---|---|---|---|
| 0–3 s | Alerta, grande | Un mail de factura con el botón "Pagar hoy" | "Si te llega este mail, no pagues todavía." |
| 3–8 s | Normal, se achica a la esquina | "Facturas falsas por mail" | "Soy Brote, de Inera. Hay facturas falsas que llegan a nombre de proveedores reales." |
| 8–15 s | Señala | El remitente: "Proveedor SA" con la dirección `pagos@proveedor-sa.net` resaltada | "Uno: mirá el mail, no el nombre. El nombre es el de tu proveedor; la dirección, no." |
| 15–22 s | Señala | "Actualizamos nuestros datos bancarios" resaltado | "Dos: te piden pagar a una cuenta nueva." |
| 22–29 s | Señala | "Pagar hoy para evitar recargos" resaltado | "Tres: te apuran." |
| 29–38 s | Normal | Un teléfono con "Llamá al número que ya tenés" | "Antes de pagar, llamá a tu proveedor al número de siempre. Nunca al que viene en el mail." |
| 38–45 s | Contento | Logo y yneralabs.com | "Mandale esto a quien paga las facturas en tu empresa." |

- **Por qué arranca así:** el gancho va primero y "soy Brote" después. Arrancar con "Hola, soy Brote" gasta los 2 s que más pesan.
- **Sin "esta semana":** es una afirmación que hay que poder respaldar, y viene de una empresa de seguridad. Este fraude existe y es común, pero no hay una campaña concreta citada.
- **Sin palabras locales:** "cuenta" en vez de "CBU", para que sirva en toda la región.
- **El cierre:** pide reenviar el video, no comprar. Para un video de alerta tiene sentido; se vende en otros.
