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

### Cómo armar un video nuevo

`exempleado.html` es el modelo: copiarlo y cambiar los datos de arriba del script.

```bash
GEMINI_API_KEY=... python3 video/voz.py video/guion-X.txt video/voz-X.mp3
python3 video/boca.py video/voz-X.mp3 video/X-boca.js
python3 video/musica.py X        # antes, sumar X a PIECES con sus tiempos
node video/render.js X           # escribe video/ynera-X.mp4, unos 3 min
```

- **`brote.js`** tiene todo lo que se mueve; la página solo describe el guion con datos:
  - `lugar`: dónde está Brote y de qué tamaño: `[t, cx, cy, ancho, duración]`. Salta en arco hacia cada lugar nuevo en 0,4 s, o en la duración que se le dé; con 0 aparece ahí directo.
  - `poses`: normal, saluda, senala, contento, alerta, duda.
  - `golpes`: salta y se aplasta en los momentos fuertes (cuando entra algo en pantalla).
  - `parpadeos`: segundos fijos, para que el render salga siempre igual.
  - `subtitulos(FRASES)`: cada palabra entra de golpe en su tiempo. `*palabra*` se resalta. La primera frase está quieta desde el cuadro 0 porque es la miniatura.
  - `camara(GOLPES)`: el cuadro se acerca un instante en los golpes más fuertes.
- **Tiempos:** salen de Whisper (`word_timestamps=True`) sobre la voz final. Si se rehace la voz, se rehacen los tiempos.
- **Boca:** `boca.py` mide el volumen por cuadro (`X-boca.js`, se rehace, no va al repo).
- **Sonido:** `render.js` mezcla la voz desde `VIDEO.voice.at` y baja la música al 30%.
- **Estilo de movimiento (decidido):** Brote no se queda quieto en una esquina.
  - En el gancho y en el cierre va grande y al centro.
  - En el resto, las tarjetas van angostas a la derecha (clase `angosta`, `left: 330px`) y Brote vive en la columna de la izquierda (x 170, 280 px de ancho). Salta a la altura de lo que se está nombrando y lo señala.
  - En cada corte de escena sale por la derecha unos 0,4 s antes y entra por la izquierda en el corte (un lugar con duración 0 fuera de cuadro, en x −200, y el siguiente en la columna).
- **Zona segura de TikTok:** nada importante debajo de y = 1520 ni pegado al borde derecho. Brote, en la esquina, no puede tapar tarjetas ni subtítulos: revisar cuadros sueltos antes del render completo.

### Lo que se sabe de voces que retienen

La evidencia es poca:

- Una voz que suena segura convence más que una entusiasta: un poco rápida, con variación de tono y sin exagerar. [Wharton](https://faculty.wharton.upenn.edu/wp-content/uploads/2019/01/Voice-Persuades.pdf), [PubMed](https://pubmed.ncbi.nlm.nih.gov/31192632/).
- El tono de charla rinde más que el de locutor. Es una hipótesis, no está probado. [UCLA](https://languagedlife.ucla.edu/sociolinguistics/the-tiktok-influencer-voice-do-sociolinguistic-features-influence-the-success-of-tiktok-videos).
- Lo que más pesa es el gancho de los primeros 2 s: el 55% frena el scroll por eso. [Clutch](https://clutch.co/resources/what-makes-viewers-watch).
- Mucha gente mira sin sonido, así que todo lo importante también va escrito en pantalla.

La prueba real es publicar y comparar retención.

## Propuesta: falta aprobar

### Cómo se mueve Brote (hecho en `brote.js`)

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
  - En el resto, en una columna a la izquierda, al lado de lo que nombra (ver "Estilo de movimiento").

### Primer video: "El ex empleado que todavía entra" (45 s)

Lleva a la revisión de accesos de Ynera. Archivos: `guion-exempleado.txt`, `voz-exempleado.mp3`, `exempleado.html`.

| Tiempo | Brote | Pantalla | Dice |
|---|---|---|---|
| 0–5,6 s | Grande, alerta | Aviso "Inicio de sesión correcto" | "El empleado que se fue hace seis meses todavía puede entrar a tu sistema." |
| 5,6–12,5 s | Saluda, pasa a la esquina | Ficha de Martín Gómez, sello "SE FUE", "3 accesos siguen activos" | "Soy Brote, de Inera. Pasa más de lo que pensás…" |
| 12,5–19,9 s | Señala | Mail, contraseña y carpeta, cada uno en rojo | "El mail sigue activo. La contraseña… La carpeta compartida, abierta." |
| 19,9–25,7 s | Duda, alerta | "De confianza" y dos alertas rojas | "No hace falta que sea mala persona. Basta con que le roben la contraseña a él." |
| 25,7–33,9 s | Señala | "Hacé esta prueba", 2 pasos, mail / carpetas / sistemas | "Listá quién se fue este año…" |
| 33,9–39,6 s | Señala | "Revisión de accesos · Ynera", todo pasa a verde | "En Inera revisamos quién tiene acceso a tu sistema y te decimos qué cerrar primero." |
| 39,6–45 s | Contento, centro | Logo, "Primera charla gratis", yneralabs.com | "La primera charla es gratis." |

- **"tu sistema", en singular:** la oferta cubre un sistema; prometer "todos tus accesos" sería de más.
- **Nombres y pantallas inventados:** Martín Gómez y las alertas son de ejemplo.

### Los otros tres: datos, implementación y seguridad (mismo molde que el ex empleado)

Cada uno lleva a un servicio que ya está en el sitio y cierra con "la primera charla es gratis". Guion en `guion-X.txt`, voz en `voz-X.mp3`, página en `X.html`. Los números, archivos y preguntas que se ven son ilustrativos.

| Archivo | Tema | Gancho | Prueba que se le pide al cliente | Servicio al que lleva |
|---|---|---|---|---|
| `informe` (45 s) | Datos | El informe que sale distinto cada vez (48.000 / 46.000 / 49.000) | Comparar el total del mes en tres archivos | Panel con fuentes conectadas y reglas de actualización acordadas |
| `asistente` (47,5 s) | Implementación | El equipo responde siempre las mismas preguntas | Anotar las cinco preguntas más repetidas de una semana | Asistente para un conjunto definido de documentos, probado con preguntas reales y con revisión humana; "si no conviene, te lo decimos" |
| `copias` (41 s) | Seguridad | "¿Alguna vez probaste restaurar una copia?" | Restaurar un archivo de ayer y medir cuánto tardan | Revisión de cómo se copia y cómo se recupera un sistema, con prioridades |

Pipeline por video: `voz.py` → `boca.py X.mp3 X-boca.js` → entrada en `PIECES` de `musica.py` → `python3 video/musica.py X` → `node video/render.js X`.

### Descartado: "La factura que no tenés que pagar" (~45 s, ~100 palabras)

La estafa por mail no lleva a ningún servicio de Ynera. Queda como ejemplo de estructura (gancho, 3 señales, qué hacer).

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
