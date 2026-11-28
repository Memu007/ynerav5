"""Genera la pista del video (video/musica.wav), sincronizada con video/video.html.

Se sintetiza aquí, sin samples ni grabaciones de terceros, así que no tiene derechos ajenos.
120 pulsos por minuto (un pulso cada 0,5 s), en Re menor. Estructura:
  0–6 s    tensión: tic de reloj, bajo sostenido y un ascenso de ruido hasta el corte.
  6 s      golpe: entra el ritmo completo con Ynera.
  6–31 s   ritmo: bombo en cada pulso, palmas, hi-hats, bajo y arpegio que "respiran" con el bombo.
  31–33 s  pausa: quedan los acordes y vuelve a subir.
  33 s     golpe final con el logo; cola hasta 37 s.
"""
from pathlib import Path
import wave
import numpy as np

SR = 44100
DUR = 37.0
BEAT = 0.5
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def place(track, sound, start, gain=1.0):
    i = int(round(start * SR))
    if 0 <= i < len(track):
        sound = sound[: len(track) - i]
        track[i : i + len(sound)] += sound * gain


def env(n, attack, decay):
    return np.minimum(n / attack, 1) * np.exp(-n * decay)


def kick():
    n = np.arange(int(0.35 * SR)) / SR
    phase = 2 * np.pi * (45 * n + 110 * (1 - np.exp(-n * 35)) / 35)
    return np.tanh(2.2 * np.sin(phase) * np.exp(-n * 9))


def noise(length):
    return rng.standard_normal(int(length * SR))


def hat(length=0.06):
    x = np.diff(noise(length + 1 / SR))  # derivar el ruido lo vuelve agudo
    n = np.arange(len(x)) / SR
    return x * np.exp(-n * 70) * 0.5


def clap():
    x = np.diff(np.diff(noise(0.25 + 2 / SR)))
    n = np.arange(len(x)) / SR
    burst = sum(np.exp(-np.maximum(n - d, 0) * 60) * (n >= d) for d in (0, 0.012, 0.024))
    return x * burst * 0.18


def tick():
    n = np.arange(int(0.03 * SR)) / SR
    return np.sin(2 * np.pi * 2400 * n) * np.exp(-n * 220)


def saw(freq, n):
    # Diente de sierra suave (pocas armónicas, sin aliasing audible).
    return sum(np.sin(2 * np.pi * freq * k * n) / k for k in range(1, 9)) * 0.6


def chord(notes, length):
    n = np.arange(int(length * SR)) / SR
    tone = sum(saw(hz(m) * d, n) for m in notes for d in (0.996, 1.004)) / (2 * len(notes))
    return tone * np.minimum(n / 0.05, 1) * np.minimum((length - n) / 0.08, 1)


def bass(midi, length):
    n = np.arange(int(length * SR)) / SR
    tone = np.sin(2 * np.pi * hz(midi) * n) + 0.4 * saw(hz(midi), n) * np.exp(-n * 8)
    return tone * env(n, 0.004, 3.5)


def pluck(midi):
    n = np.arange(int(0.35 * SR)) / SR
    tone = saw(hz(midi), n) * np.exp(-n * 10) + 0.5 * np.sin(2 * np.pi * hz(midi) * 2 * n) * np.exp(-n * 14)
    return tone * np.minimum(n / 0.002, 1)


def impact():
    n = np.arange(int(2.5 * SR)) / SR
    boom = np.sin(2 * np.pi * (38 * n + 60 * (1 - np.exp(-n * 12)) / 12)) * np.exp(-n * 2.2)
    crash = np.diff(noise(2.5 + 1 / SR)) * np.exp(-n * 2.8) * 0.25
    return np.tanh(1.6 * boom) + crash


def riser(length):
    n = np.arange(int(length * SR)) / SR
    p = n / length
    white = noise(length)
    bright = np.concatenate([[0], np.diff(white)])
    sweep = np.sin(2 * np.pi * (200 * n + 900 * p ** 2 * n))
    return ((1 - p) * white * 0.3 + p * bright * 0.8 + sweep * 0.25) * p ** 2


# Re menor: Rem – Sib – Fa – Do, un acorde cada compás (2 s).
PROG = [(38, (62, 65, 69)), (34, (62, 65, 70)), (41, (60, 65, 69)), (36, (60, 64, 67))]

drums, clapt, hats, ticks, bassl, pads, arp, fx = (np.zeros(N) for _ in range(8))

# 0–6 s: tensión.
for i in range(int(6 / (BEAT / 2))):
    place(ticks, tick(), i * BEAT / 2, 1.0 if i % 2 == 0 else 0.6)
for b in range(0, int(4 / BEAT), 2):  # pulso grave desde el primer segundo, a medio tiempo
    place(drums, kick(), b * BEAT, 0.75)
place(bassl, np.sin(2 * np.pi * hz(38) * np.arange(int(4.0 * SR)) / SR) * 0.7, 0.0)
place(pads, chord((50, 57, 62), 6.0) * np.linspace(0.7, 1, int(6.0 * SR)), 0.0, 1.6)
place(fx, riser(2.0), 4.0, 0.9)

# Golpes.
place(fx, impact(), 6.0, 1.0)
place(fx, impact(), 33.0, 0.9)
place(fx, riser(2.0), 31.0, 0.7)

# 6–31 s: ritmo.
for b in range(int(6 / BEAT), int(31 / BEAT)):
    s = b * BEAT
    place(drums, kick(), s)
    place(hats, hat(), s + BEAT / 2, 1.0)
    if b % 2 == 1:
        place(clapt, clap(), s)
    if s >= 14:  # más movimiento desde la sección de seguridad
        place(hats, hat(0.03), s + BEAT / 4, 0.45)
        place(hats, hat(0.03), s + 3 * BEAT / 4, 0.45)

bar = 4 * BEAT
for k in range(int(6 / bar), int(37 / bar) + 1):
    s = k * bar
    root, notes = PROG[k % 4]
    if s < 31:
        for e in range(8):  # bajo en corcheas, con salto de octava
            place(bassl, bass(root + (12 if e % 4 == 3 else 0), BEAT / 2), s + e * BEAT / 2)
        if s >= 8:
            order = (0, 1, 2, 1, 0, 2, 1, 2)
            for e, idx in enumerate(order):
                place(arp, pluck(notes[idx] + 12), s + e * BEAT / 2, 0.8 if e % 2 == 0 else 0.55)
    if s < 33:
        place(pads, chord(notes, bar), s, 1.0)
place(pads, chord((62, 65, 69, 74), 4.0), 33.0, 2.6)  # acorde final sostenido bajo el logo
place(bassl, bass(38, 4.0), 33.0, 1.2)

# "Respiración": acordes y bajo bajan con cada bombo durante el ritmo.
pump = np.ones(N)
groove = (t >= 6) & (t < 31)
pump[groove] = 1 - 0.55 * np.exp(-((t[groove] - 6) % BEAT) / 0.09)

# Eco del arpegio.
d = int(BEAT * 0.75 * SR)
echo = np.zeros(N)
echo[d:] += arp[:-d] * 0.35
echo[2 * d :] += arp[: -2 * d] * 0.15

core = 0.34 * drums + 0.10 * clapt + 0.09 * hats + 0.12 * ticks + 0.40 * fx
left = core + pump * (0.20 * bassl + 0.11 * pads) + 0.12 * arp + 0.06 * echo
right = core + pump * (0.20 * bassl + 0.11 * pads) + 0.09 * arp + 0.10 * echo
mix = np.stack([left, right], axis=1)
mix *= (np.minimum(t / 0.05, 1) * np.minimum((DUR - t) / 2.5, 1))[:, None]
mix = np.tanh(mix * 1.8) / np.tanh(1.8)
mix *= 0.89 / np.abs(mix).max()

out = Path(__file__).with_name("musica.wav")
with wave.open(str(out), "wb") as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((mix * 32767).astype("<i2").tobytes())
print("Escrito", out, f"{DUR:.0f} s")
