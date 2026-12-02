"""Dibuja el icono de la app del CePSO (cabeza de perfil con una espiral)."""
import math

from PIL import Image, ImageDraw

AZUL = (26, 82, 118, 255)      # mismo azul que el icono de la app médica
BLANCO = (255, 255, 255, 255)
ESCALA = 8                     # se dibuja en grande y se reduce (antialias)

PERFIL = [
    (84, 220), (78, 200), (72, 176), (70, 150), (74, 120), (86, 94),
    (106, 76), (130, 68), (156, 68), (178, 78), (192, 96), (196, 112),
    (190, 122), (196, 132), (204, 142), (196, 148), (200, 154), (192, 158),
    (198, 164), (190, 168), (192, 180), (180, 194), (162, 203), (142, 208),
    (132, 218), (84, 220),
]


def _espiral(centro, radio_max, vueltas, puntos=260):
    cx, cy = centro
    pts = []
    for i in range(puntos + 1):
        t = i / puntos
        ang = 2 * math.pi * vueltas * t
        r = radio_max * (1 - t) + 3
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def dibujar(lado=256, rellena=True):
    n = lado * ESCALA
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    radio = int(n * 0.22)
    d.rounded_rectangle([0, 0, n - 1, n - 1], radius=radio, fill=AZUL)

    k = n / 256
    grosor = max(2, int(9 * k))
    perfil = [(x * k, y * k) for x, y in PERFIL]
    if rellena:
        # cabeza maciza: se lee mejor en tamaños chicos (16–32 px)
        d.polygon(perfil, fill=BLANCO)
        espiral = [(x * k, y * k) for x, y in _espiral((120, 132), 28, 2.0)]
        d.line(espiral, fill=AZUL, width=max(2, int(10 * k)), joint="curve")
        return im.resize((lado, lado), Image.LANCZOS)

    d.line(perfil, fill=BLANCO, width=grosor, joint="curve")
    espiral = [(x * k, y * k) for x, y in _espiral((126, 136), 32, 2.4)]
    d.line(espiral, fill=BLANCO, width=max(2, int(8 * k)), joint="curve")
    return im.resize((lado, lado), Image.LANCZOS)


if __name__ == "__main__":
    import sys
    destino = sys.argv[1] if len(sys.argv) > 1 else "icono.ico"
    grande = dibujar(256)
    tam = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128),
           (256, 256)]
    grande.save(destino, sizes=tam)
    for lado in (256, 64, 32, 16):
        grande.resize((lado, lado), Image.LANCZOS).save(
            rf"C:\Users\saguirre\AppData\Local\Temp\opencode\psi_{lado}.png")
    print("listo:", destino)
