"""Genera la pista de fondo del video (video/musica.wav).

La música se sintetiza aquí, sin samples ni grabaciones de terceros, así que no tiene
derechos de autor ajenos. Progresión Re–La–Sim–Sol a 96 pulsos por minuto, 38 segundos.
"""
from pathlib import Path
import wave
import numpy as np

SR = 44100
DUR = 38.0
BEAT = 60 / 96
BAR = BEAT * 4
t = np.arange(int(SR * DUR)) / SR


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def place(track, sound, start):
    i = int(start * SR)
    if i >= len(track):
        return
    sound = sound[: len(track) - i]
    track[i : i + len(sound)] += sound


def pad(midi, length):
    n = np.arange(int(length * SR)) / SR
    tone = sum(np.sin(2 * np.pi * hz(midi) * d * n) for d in (0.997, 1.0, 1.003)) / 3
    tone += 0.25 * np.sin(2 * np.pi * hz(midi) * 2 * n)
    env = np.minimum(n / 0.9, 1) * np.minimum((length - n) / 0.9, 1)
    return tone * env


def pluck(midi, length=0.9):
    n = np.arange(int(length * SR)) / SR
    tone = np.sin(2 * np.pi * hz(midi) * n) + 0.35 * np.sin(2 * np.pi * hz(midi) * 2 * n) * np.exp(-n * 9)
    return tone * np.exp(-n * 5.5) * np.minimum(n / 0.004, 1)


def kick():
    n = np.arange(int(0.28 * SR)) / SR
    return np.sin(2 * np.pi * (48 * n + 60 * (1 - np.exp(-n * 30)) / 30)) * np.exp(-n * 14)


# Acordes por compás: fundamental del bajo y notas del acorde.
CHORDS = [
    (38, (62, 66, 69, 74)),  # Re
    (45, (61, 64, 69, 73)),  # La
    (47, (62, 66, 71, 74)),  # Si menor
    (43, (62, 67, 71, 74)),  # Sol
]

pads, plucks, bass, drums = (np.zeros(len(t)) for _ in range(4))
bars = int(np.ceil(DUR / BAR))
for bar in range(bars):
    start = bar * BAR
    root, notes = CHORDS[bar % 4]
    for note in notes[:3]:
        place(pads, pad(note, BAR + 0.8), start)
    if bar >= 1:  # el bajo entra con el titular
        place(bass, pad(root, BAR + 0.3) * 0.9, start)
    if bar >= 3 and start < 34:  # arpegio y pulso acompañan servicios y proyectos
        order = (0, 2, 1, 3, 2, 1, 3, 2)
        for step, idx in enumerate(order):
            place(plucks, pluck(notes[idx] + 12) * (0.9 if step % 2 == 0 else 0.6), start + step * BEAT / 2)
        for beat in range(4):
            place(drums, kick() * (1.0 if beat % 2 == 0 else 0.55), start + beat * BEAT)

# Eco sencillo en el arpegio para darle espacio.
delay = int(BEAT * 0.75 * SR)
echo = np.zeros(len(t))
echo[delay:] = plucks[:-delay] * 0.35
echo[2 * delay :] += plucks[: -2 * delay] * 0.15

left = 0.20 * pads + 0.16 * plucks + 0.10 * echo + 0.22 * bass + 0.30 * drums
right = 0.20 * pads + 0.12 * plucks + 0.16 * echo + 0.22 * bass + 0.30 * drums
mix = np.stack([left, right], axis=1)
fade = np.minimum(t / 1.5, 1) * np.minimum((DUR - t) / 3.0, 1)
mix *= fade[:, None]
mix = np.tanh(mix * 1.4) / np.tanh(1.4) * 0.85

out = Path(__file__).with_name("musica.wav")
with wave.open(str(out), "wb") as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((mix * 32767).astype("<i2").tobytes())
print("Escrito", out, f"{DUR:.0f} s")
