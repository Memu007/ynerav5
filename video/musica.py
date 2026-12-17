"""Genera la pista de un video, sincronizada con su página.

Uso:  python3 video/musica.py [nombre]     (nombre: una clave de PIECES)
Escribe video/musica.wav para el video general y video/musica-<nombre>.wav para los demás.

Se sintetiza aquí, sin samples ni grabaciones de terceros, así que no tiene derechos ajenos.
120 pulsos por minuto (un pulso cada 0,5 s), en tono menor. Estructura, con los tiempos de PIECES:
  0–drop     tensión: tic de reloj, pulso grave y un ascenso de ruido hasta el corte.
  drop       golpe: entra el ritmo completo con Ynera.
  drop–end   ritmo: bombo en cada pulso, palmas, hi-hats, bajo y arpegio que "respiran" con el bombo.
  end–hit    pausa: quedan los acordes y vuelve a subir.
  hit        golpe final con el logo; cola hasta dur.
"""
from pathlib import Path
import sys
import wave
import numpy as np

# Tiempos en segundos; deben coincidir con window.VIDEO de cada página (drop, cortes y duración). key: semitonos desde Re menor.
PIECES = {
    "video": dict(dur=39.5, drop=6, end=33.5, hit=35.5, busy=14, key=0),
    "datos": dict(dur=29, drop=4, end=23.5, hit=25, busy=13, key=0),
    "ciberseguridad": dict(dur=29, drop=4, end=23.5, hit=25, busy=13, key=-2),
    "desarrollo": dict(dur=29, drop=4, end=23.5, hit=25, busy=12, key=2),
    "exempleado": dict(dur=45, drop=6, end=39.5, hit=41, busy=20, key=-2),
    "informe": dict(dur=45, drop=7.5, end=39, hit=40.6, busy=20, key=0),
    "asistente": dict(dur=47.5, drop=8.5, end=42.8, hit=44.6, busy=22, key=2),
    "copias": dict(dur=41, drop=5.8, end=36.3, hit=37.9, busy=18, key=-3),
}
NAME = sys.argv[1] if len(sys.argv) > 1 else "video"
P = PIECES[NAME]
DROP, END, HIT, BUSY, KEY = P["drop"], P["end"], P["hit"], P["busy"], P["key"]

SR = 44100
DUR = float(P["dur"])
BEAT = 0.5
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)


def hz(midi):
    return 440 * 2 ** ((midi + KEY - 69) / 12)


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

# Tensión hasta el corte.
for i in range(int(DROP / (BEAT / 2))):
    place(ticks, tick(), i * BEAT / 2, 1.0 if i % 2 == 0 else 0.6)
for b in range(0, int((DROP - 2) / BEAT), 2):  # pulso grave desde el primer segundo, a medio tiempo
    place(drums, kick(), b * BEAT, 0.75)
place(bassl, np.sin(2 * np.pi * hz(38) * np.arange(int((DROP - 2) * SR)) / SR) * 0.7, 0.0)
place(pads, chord((50, 57, 62), DROP) * np.linspace(0.7, 1, int(DROP * SR)), 0.0, 1.6)
place(fx, riser(2.0), DROP - 2, 0.9)

# Golpes.
place(fx, impact(), DROP, 1.0)
place(fx, impact(), HIT, 0.9)
place(fx, riser(2.0), END, 0.7)

# Ritmo.
for b in range(int(DROP / BEAT), int(END / BEAT)):
    s = b * BEAT
    place(drums, kick(), s)
    place(hats, hat(), s + BEAT / 2, 1.0)
    if b % 2 == 1:
        place(clapt, clap(), s)
    if s >= BUSY:  # más movimiento en la segunda mitad
        place(hats, hat(0.03), s + BEAT / 4, 0.45)
        place(hats, hat(0.03), s + 3 * BEAT / 4, 0.45)

bar = 4 * BEAT
for k in range(int(DROP / bar), int(DUR / bar) + 1):
    s = k * bar
    root, notes = PROG[k % 4]
    if s < END:
        for e in range(8):  # bajo en corcheas, con salto de octava
            place(bassl, bass(root + (12 if e % 4 == 3 else 0), BEAT / 2), s + e * BEAT / 2)
        if s >= DROP + 2:
            order = (0, 1, 2, 1, 0, 2, 1, 2)
            for e, idx in enumerate(order):
                place(arp, pluck(notes[idx] + 12), s + e * BEAT / 2, 0.8 if e % 2 == 0 else 0.55)
    if s < HIT:
        place(pads, chord(notes, bar), s, 1.0)
place(pads, chord((62, 65, 69, 74), DUR - HIT), HIT, 2.6)  # acorde final sostenido bajo el logo
place(bassl, bass(38, DUR - HIT), HIT, 1.2)

# "Respiración": acordes y bajo bajan con cada bombo durante el ritmo.
pump = np.ones(N)
groove = (t >= DROP) & (t < END)
pump[groove] = 1 - 0.55 * np.exp(-((t[groove] - DROP) % BEAT) / 0.09)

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

out = Path(__file__).with_name("musica.wav" if NAME == "video" else f"musica-{NAME}.wav")
with wave.open(str(out), "wb") as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((mix * 32767).astype("<i2").tobytes())
print("Escrito", out, f"{DUR:.0f} s")
