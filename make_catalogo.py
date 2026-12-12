# -*- coding: utf-8 -*-
"""Genera las imágenes del catálogo de WhatsApp Business (1080 x 1080).

Uso:  python make_catalogo.py      (necesita: pip install pillow)
Salida: imprimir/catalogo/*.png
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "imprimir", "catalogo")
LOGO = os.path.join(ROOT, "logo-montoya-electricista.png")

RED = (163, 13, 28)
RED_SOFT = (249, 234, 236)
INK = (20, 20, 20)
PAPER = (245, 245, 244)
GREY = (95, 95, 102)
WHITE = (255, 255, 255)
S = 1080


def font(bold, size):
    for n in (["arialbd.ttf", "segoeuib.ttf"] if bold else ["arial.ttf", "segoeui.ttf"]):
        p = os.path.join(r"C:\Windows\Fonts", n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


# ---------------------------------------------------------------- íconos (centrados en cx, cy)
def icon_tablero(d, cx, cy):
    w, h = 300, 360
    x0, y0 = cx - w // 2, cy - h // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=24, fill=WHITE, outline=INK, width=12)
    d.rectangle([x0 + 30, y0 + 40, x0 + w - 30, y0 + 70], fill=INK)  # riel
    for fila in range(2):
        yy = y0 + 110 + fila * 120
        d.rectangle([x0 + 30, yy - 10, x0 + w - 30, yy - 4], fill=INK)
        for i in range(4):
            bx = x0 + 42 + i * 58
            d.rounded_rectangle([bx, yy, bx + 44, yy + 80], radius=6, fill=WHITE, outline=INK, width=6)
            up = (i + fila) % 2 == 0
            d.rectangle([bx + 14, yy + (12 if up else 44), bx + 30, yy + (36 if up else 68)], fill=RED)


def icon_checklist(d, cx, cy):
    w, h = 300, 380
    x0, y0 = cx - w // 2, cy - h // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=24, fill=WHITE, outline=INK, width=12)
    d.rounded_rectangle([cx - 70, y0 - 30, cx + 70, y0 + 30], radius=14, fill=RED)
    for i in range(4):
        yy = y0 + 90 + i * 70
        d.line([(x0 + 40, yy + 10), (x0 + 60, yy + 30), (x0 + 95, yy - 8)], fill=RED, width=12, joint="curve")
        d.rounded_rectangle([x0 + 120, yy + 4, x0 + w - 40, yy + 22], radius=9, fill=INK if i < 3 else GREY)


def icon_rayo(d, cx, cy):
    d.ellipse([cx - 200, cy - 200, cx + 200, cy + 200], fill=WHITE, outline=INK, width=12)
    pts = [(30, -170), (-90, 20), (-5, 20), (-40, 170), (95, -40), (10, -40), (55, -170)]
    d.polygon([(cx + x, cy + y) for x, y in pts], fill=RED)


def icon_toma(d, cx, cy):
    # tomacorriente a la izquierda, lamparita a la derecha
    x0, y0 = cx - 260, cy - 120
    d.rounded_rectangle([x0, y0, x0 + 220, y0 + 240], radius=26, fill=WHITE, outline=INK, width=12)
    d.ellipse([x0 + 40, y0 + 50, x0 + 180, y0 + 190], outline=INK, width=8)
    d.rounded_rectangle([x0 + 72, y0 + 95, x0 + 88, y0 + 140], radius=6, fill=INK)
    d.rounded_rectangle([x0 + 132, y0 + 95, x0 + 148, y0 + 140], radius=6, fill=INK)
    d.ellipse([x0 + 101, y0 + 150, x0 + 119, y0 + 170], fill=INK)
    bx, by = cx + 150, cy - 30
    d.ellipse([bx - 100, by - 110, bx + 100, by + 90], fill=RED_SOFT, outline=INK, width=12)
    d.line([(bx - 35, by + 10), (bx, by - 40), (bx + 35, by + 10)], fill=RED, width=10)
    d.rectangle([bx - 50, by + 85, bx + 50, by + 160], fill=INK)
    for k in range(3):
        d.line([(bx - 50, by + 105 + k * 20), (bx + 50, by + 105 + k * 20)], fill=WHITE, width=5)
    for ang in (-60, -30, 0, 30, 60):
        a = math.radians(ang - 90)
        d.line([(bx + 130 * math.cos(a), by - 10 + 130 * math.sin(a)),
                (bx + 165 * math.cos(a), by - 10 + 165 * math.sin(a))], fill=RED, width=10)


def icon_cable(d, cx, cy):
    for k, color in enumerate((RED, INK, GREY)):
        pts = []
        for t in range(0, 101):
            x = cx - 300 + t * 6
            y = cy - 60 + k * 60 + 55 * math.sin(t / 100 * 2 * math.pi * 1.5 + k * 0.6)
            pts.append((x, y))
        d.line(pts, fill=color, width=26, joint="curve")
        x1, y1 = pts[-1]
        d.rounded_rectangle([x1 - 4, y1 - 20, x1 + 40, y1 + 20], radius=6, fill=(200, 140, 40))


ITEMS = [
    ("tableros-electricos", "Tableros eléctricos", "Térmicas, disyuntores y\ncircuitos identificados", icon_tablero),
    ("revision-electrica", "Revisión eléctrica", "Chequeo completo con\ninforme por escrito", icon_checklist),
    ("urgencias-electricas", "Urgencias eléctricas", "Cortes y cortocircuitos\nAtención fuera de horario", icon_rayo),
    ("tomas-e-iluminacion", "Tomas, llaves e iluminación", "Instalación y reparación\ninterior y exterior", icon_toma),
    ("cableado", "Cableado", "Tendido y reparación para\nampliaciones y refacciones", icon_cable),
]


def tarjeta(titulo, subtitulo, icono):
    img = Image.new("RGB", (S, S), PAPER)
    d = ImageDraw.Draw(img)
    # Panel del ícono
    d.rounded_rectangle([70, 70, S - 70, 640], radius=48, fill=RED_SOFT)
    icono(d, S // 2, 360)
    # Título y subtítulo
    f_t = font(True, 78 if len(titulo) < 22 else 62)
    d.text((S // 2, 735), titulo, font=f_t, fill=INK, anchor="mm")
    d.multiline_text((S // 2, 850), subtitulo, font=font(False, 44), fill=GREY, anchor="mm", align="center", spacing=14)
    # Franja inferior con marca
    d.rectangle([0, S - 120, S, S], fill=INK)
    d.rectangle([0, S - 126, S, S - 120], fill=RED)
    logo = Image.open(LOGO).convert("RGBA")
    logo.thumbnail((84, 84))
    fondo = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
    ImageDraw.Draw(fondo).ellipse([0, 0, 99, 99], fill=WHITE)
    fondo.paste(logo, (8, 8), logo)
    img.paste(fondo, (60, S - 110), fondo)
    d.text((180, S - 60), "Montoya Electricista", font=font(True, 42), fill=WHITE, anchor="lm")
    d.text((S - 60, S - 60), "011 5765-5821", font=font(True, 40), fill=(255, 139, 151), anchor="rm")
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for i, (slug, titulo, sub, icono) in enumerate(ITEMS, 1):
        tarjeta(titulo, sub, icono).save(os.path.join(OUT, "%d-%s.png" % (i, slug)))
    print("Listo: %d imágenes en imprimir/catalogo/" % len(ITEMS))
