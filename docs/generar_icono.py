"""Dibuja el icono de la app del CePSO (cabeza de perfil con una espiral).

Cada tamaño se dibuja por separado: a 16 y 32 px la espiral se simplifica y se
engrosa, porque al reducir la versión grande queda una mancha.
"""
import io
import math
import struct

from PIL import Image, ImageDraw

AZUL = (26, 82, 118, 255)      # mismo azul que el icono de la app médica
BLANCO = (255, 255, 255, 255)
ESCALA = 8                     # se dibuja en grande y se reduce (antialias)
TAMANOS = (16, 24, 32, 48, 64, 128, 256)

PERFIL = [
    (84, 220), (78, 200), (72, 176), (70, 150), (74, 120), (86, 94),
    (106, 76), (130, 68), (156, 68), (178, 78), (192, 96), (196, 112),
    (190, 122), (196, 132), (204, 142), (196, 148), (200, 154), (192, 158),
    (198, 164), (190, 168), (192, 180), (180, 194), (162, 203), (142, 208),
    (132, 218), (84, 220),
]


def _espiral(centro, radio, vueltas, grosor, puntos=240):
    """Puntos de una espiral que arranca afuera y termina en el centro."""
    cx, cy = centro
    pts = []
    for i in range(puntos + 1):
        t = i / puntos
        ang = 2 * math.pi * vueltas * t
        r = radio * (1 - t) + grosor * 0.9
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def dibujar(lado=256):
    n = lado * ESCALA
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, n - 1, n - 1], radius=int(n * 0.22), fill=AZUL)

    k = n / 256
    d.polygon([(x * k, y * k) for x, y in PERFIL], fill=BLANCO)

    if lado <= 20:
        vueltas, radio, grosor = 1.0, 32, 15
    elif lado <= 24:
        vueltas, radio, grosor = 1.15, 30, 13
    elif lado <= 48:
        vueltas, radio, grosor = 1.45, 30, 11
    else:
        vueltas, radio, grosor = 1.85, 30, 9.5
    espiral = [(x * k, y * k)
               for x, y in _espiral((126, 136), radio, vueltas, grosor)]
    d.line(espiral, fill=AZUL, width=max(2, int(grosor * k)), joint="curve")
    return im.resize((lado, lado), Image.LANCZOS)


def guardar_ico(ruta, tamanos=TAMANOS):
    """ICO con una imagen propia por tamaño (PNG dentro del contenedor)."""
    imagenes = [(t, dibujar(t)) for t in tamanos]
    datos = []
    for t, im in imagenes:
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        datos.append((t, buf.getvalue()))

    cabecera = struct.pack("<HHH", 0, 1, len(datos))
    entradas, cuerpo = b"", b""
    offset = 6 + 16 * len(datos)
    for t, png in datos:
        lado = 0 if t >= 256 else t
        entradas += struct.pack("<BBBBHHII", lado, lado, 0, 0, 1, 32,
                                len(png), offset)
        offset += len(png)
        cuerpo += png
    with open(ruta, "wb") as fh:
        fh.write(cabecera + entradas + cuerpo)
    return ruta


if __name__ == "__main__":
    import sys

    destino = sys.argv[1] if len(sys.argv) > 1 else "icono.ico"
    guardar_ico(destino)
    for lado in (16, 32, 48, 256):
        dibujar(lado).resize((lado * 4, lado * 4), Image.NEAREST).save(
            rf"C:\Users\saguirre\AppData\Local\Temp\opencode\psi_{lado}.png")
    print("listo:", destino)
