"""Corre en el tiempo todo lo que pasa desde un segundo en adelante, en una página de video.

Uso: python3 video/retime.py <página.html> <segundo> <segundos a sumar> [<segundo> <suma> ...]
Mueve data-in/out/from/to/show/hide, --d/--x/--o y los tiempos de window.VIDEO (cortes,
duración y entrada del ritmo) que sean mayores o iguales al segundo indicado. Sirve para dar
más tiempo de lectura a una escena sin recalcular a mano las siguientes.
"""
import re
import sys
from pathlib import Path


def shift(s, at, delta):
    move = lambda v: f'{float(v) + delta:g}' if float(v) >= at else v
    s = re.sub(r'(data-(?:in|out|from|to|show|hide)=")([\d.]+)(")', lambda m: m[1] + move(m[2]) + m[3], s)
    s = re.sub(r'(--(?:d|x|o):)([\d.]+)', lambda m: m[1] + move(m[2]), s)

    def video(m):
        cfg = m[0]
        cfg = re.sub(r'(duration: )([\d.]+)', lambda n: n[1] + move(n[2]), cfg)
        cfg = re.sub(r'(drop: )([\d.]+)', lambda n: n[1] + move(n[2]), cfg)
        return re.sub(r'cuts: \[([^\]]*)\]', lambda n: 'cuts: [' + ', '.join(move(c.strip()) for c in n[1].split(',')) + ']', cfg)

    return re.sub(r'window\.VIDEO = \{[^}]*\}', video, s)


page = Path(sys.argv[1])
pairs = [(float(a), float(b)) for a, b in zip(sys.argv[2::2], sys.argv[3::2])]
text = page.read_text()
for at, delta in sorted(pairs, reverse=True):  # de atrás hacia adelante, para que cada segundo siga valiendo
    text = shift(text, at, delta)
page.write_text(text)
print(page.name, re.search(r'window\.VIDEO = \{[^}]*\}', text)[0])
