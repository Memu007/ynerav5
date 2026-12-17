"""Calcula cuánto abre la boca Brote en cada cuadro, a partir del volumen de la voz.

Uso:  python3 video/boca.py <voz.mp3> <salida.js>
Escribe window.BOCA = [...]: un valor de 0 (cerrada) a 1 (abierta) por cuadro, a 30 cuadros por segundo.
"""
import subprocess, sys
import numpy as np

FPS, RATE = 30, 24000
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "s16le", "-ac", "1", "-ar", str(RATE), "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
n = RATE // FPS
rms = np.sqrt(np.mean(audio[: len(audio) // n * n].reshape(-1, n) ** 2, axis=1))

# Por debajo del ruido de fondo, cerrada; el percentil 95 es la boca bien abierta.
level = np.clip((rms - 0.01) / (np.percentile(rms, 95) - 0.01), 0, 1)
# Abre de golpe y cierra más despacio, para que no tiemble.
boca, prev = [], 0.0
for v in level:
    prev = v if v > prev else prev * 0.6 + v * 0.4
    boca.append(round(float(prev), 2))
open(sys.argv[2], "w").write(f"window.BOCA = {boca};\n")
print(sys.argv[2], len(boca), "cuadros")
