# -*- coding: utf-8 -*-
"""Genera las imágenes para estados de WhatsApp (1080 x 1920).

Uso:  python make_estados.py      (necesita: pip install segno pillow)
Salida: imprimir/estados/*.png
"""
import io
import os
import textwrap

import segno
from PIL import Image, ImageDraw

from make_catalogo import (GREY, INK, LOGO, PAPER, RED, RED_SOFT, WHITE, font, icon_cable, icon_checklist,
                           icon_rayo, icon_tablero, icon_toma)

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "imprimir", "estados")
W, H = 1080, 1920
WA = "https://wa.me/5491157655821"


def qr(data, size):
    buf = io.BytesIO()
    segno.make(data, error="m").save(buf, kind="png", scale=20, border=2, dark="#141414", light="white")
    buf.seek(0)
    return Image.open(buf).convert("RGB").resize((size, size), Image.NEAREST)


def base(fondo=PAPER):
    img = Image.new("RGB", (W, H), fondo)
    d = ImageDraw.Draw(img)
    # Encabezado con marca
    logo = Image.open(LOGO).convert("RGBA")
    logo.thumbnail((120, 120))
    circ = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(circ).ellipse([0, 0, 139, 139], fill=WHITE)
    circ.paste(logo, (10, 10), logo)
    img.paste(circ, (80, 120), circ)
    color = WHITE if fondo in (INK, RED) else INK
    d.text((250, 165), "Montoya", font=font(True, 56), fill=color, anchor="lm")
    d.text((250, 225), "Electricista", font=font(True, 56), fill=RED if fondo != RED else WHITE, anchor="lm")
    return img, d


CON_QR = False  # False: estados de WhatsApp (link tocable) · True: carteles para imprimir (con QR)


def pie(img, d, texto_cta="Escribime por WhatsApp"):
    if not CON_QR:
        # En el celular no se puede escanear: el link va en el texto del estado.
        d.rounded_rectangle([60, H - 470, W - 60, H - 90], radius=40, fill=WHITE, outline=INK, width=6)
        d.text((W // 2, H - 400), texto_cta, font=font(True, 48), fill=INK, anchor="mm")
        d.text((W // 2, H - 310), "011 5765-5821", font=font(True, 92), fill=RED, anchor="mm")
        d.rounded_rectangle([170, H - 245, W - 170, H - 140], radius=52, fill=RED)
        d.text((W // 2 - 30, H - 192), "Tocá el link de abajo", font=font(True, 46), fill=WHITE, anchor="mm")
        ax, ay = W // 2 + 255, H - 192
        d.polygon([(ax - 22, ay - 12), (ax + 22, ay - 12), (ax, ay + 16)], fill=WHITE)
        return
    # Bloque inferior: QR + teléfono
    d.rounded_rectangle([60, H - 470, W - 60, H - 90], radius=40, fill=WHITE, outline=INK, width=6)
    img.paste(qr(WA, 300), (100, H - 430))
    d.text((440, H - 360), texto_cta, font=font(True, 44), fill=INK, anchor="lm")
    d.text((440, H - 280), "011 5765-5821", font=font(True, 70), fill=RED, anchor="lm")
    d.text((440, H - 200), "montoyaelectricista.com", font=font(False, 38), fill=GREY, anchor="lm")
    d.text((440, H - 150), "San Miguel y Zona Norte", font=font(False, 38), fill=GREY, anchor="lm")


def titulo(d, y, texto, size=96, color=INK, ancho=18):
    for linea in textwrap.wrap(texto, ancho):
        d.text((W // 2, y), linea, font=font(True, size), fill=color, anchor="mm")
        y += int(size * 1.15)
    return y


def cuerpo(d, y, texto, size=50, color=GREY, ancho=34):
    for linea in textwrap.wrap(texto, ancho):
        d.text((W // 2, y), linea, font=font(False, size), fill=color, anchor="mm")
        y += int(size * 1.4)
    return y


def con_icono(nombre, icono, tit, txt):
    img, d = base()
    d.rounded_rectangle([90, 330, W - 90, 800], radius=50, fill=RED_SOFT)
    icono(d, W // 2, 565)
    y = titulo(d, 900, tit, 88, ancho=20)
    cuerpo(d, y + 20, txt, 46, ancho=36)
    pie(img, d)
    return nombre, img


def presentacion():
    img, d = base(INK)
    y = titulo(d, 470, "¿Necesitás un electricista?", 104, WHITE, 14)
    y += 40
    for s in ["Tableros, térmicas y disyuntores", "Cableado y tomacorrientes", "Iluminación interior y exterior",
              "Revisión con informe por escrito", "Urgencias fuera de horario"]:
        d.ellipse([140, y - 14, 168, y + 14], fill=RED)
        d.text((200, y), s, font=font(False, 50), fill=WHITE, anchor="lm")
        y += 90
    pie(img, d, "Pedí tu presupuesto")
    return "1-presentacion", img


def estrella(d, cx, cy, r):
    import math
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.42
        a = math.radians(-90 + k * 36)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=(232, 168, 23))


def resena(nombre_archivo, autor, texto):
    img, d = base()
    for i in range(5):
        estrella(d, W // 2 + (i - 2) * 130, 430, 55)
    d.text((W // 2, 540), "Opinión real en Google", font=font(True, 46), fill=GREY, anchor="mm")
    d.text((120, 640), "“", font=font(True, 220), fill=RED, anchor="lt")
    y = 760
    for linea in textwrap.wrap(texto, 30):
        d.text((W // 2, y), linea, font=font(False, 52), fill=INK, anchor="mm")
        y += 74
    d.text((W // 2, y + 50), "— " + autor, font=font(True, 52), fill=RED, anchor="mm")
    pie(img, d)
    return nombre_archivo, img


def zonas():
    img, d = base(RED)
    y = titulo(d, 450, "Trabajo en tu barrio", 100, WHITE, 16)
    y += 50
    for z in ["San Miguel", "Muñiz", "Bella Vista", "San Isidro", "San Fernando", "Nordelta"]:
        d.rounded_rectangle([240, y - 50, W - 240, y + 50], radius=50, fill=WHITE)
        d.text((W // 2, y), z, font=font(True, 54), fill=INK, anchor="mm")
        y += 125
    pie(img, d, "Contame tu barrio")
    return "8-zonas", img


def vacaciones():
    img, d = base()
    d.rounded_rectangle([90, 360, W - 90, 760], radius=50, fill=(255, 244, 214))
    d.text((W // 2, 500), "Vacaciones", font=font(True, 110), fill=(90, 67, 0), anchor="mm")
    d.text((W // 2, 640), "20 al 27 de diciembre", font=font(True, 70), fill=(90, 67, 0), anchor="mm")
    y = cuerpo(d, 880, "Si necesitás algo antes de las fiestas, escribime esta semana y lo coordinamos.", 54, INK, 30)
    cuerpo(d, y + 40, "Vuelvo a trabajar el 28. ¡Felices fiestas!", 54, RED, 30)
    pie(img, d, "Escribime esta semana")
    return "9-vacaciones", img


ESTADOS = [
    presentacion,
    lambda: con_icono("2-tableros", icon_tablero, "¿Tu tablero no tiene disyuntor?",
                      "Cambio y actualizo tableros con térmicas, disyuntor y cada circuito identificado."),
    lambda: con_icono("3-termicas-verano", icon_rayo, "¿Se te corta la luz al prender el aire?",
                      "Reviso la instalación y armo un circuito para cada aire, así deja de saltar la térmica."),
    lambda: resena("4-resena-jose", "José Ignacio Maciel",
                   "Excelente servicio. Muy atento y educado. En cuanto lo llame vino a solucionar el problema. "
                   "Tema precio está más que accesible. Lo recomiendo"),
    lambda: con_icono("5-revision", icon_checklist, "¿Te mudás o alquilás?",
                      "Hago una revisión eléctrica completa y te dejo un informe por escrito del estado de la instalación."),
    lambda: con_icono("6-iluminacion", icon_toma, "Luces y tomas nuevos",
                      "Instalo tomacorrientes, llaves e iluminación interior y exterior: patios, galerías y entradas."),
    lambda: resena("7-resena-javier", "Javier Medina",
                   "Excelente atención y asesoramiento, transparencia y honestidad en las cotizaciones y los trabajos. "
                   "Súper puntual con los tiempos. Muy satisfecho con el servicio. Recomendable!!!"),
    zonas,
    vacaciones,
]

if __name__ == "__main__":
    CARTELES = os.path.join(ROOT, "imprimir", "carteles")
    for con_qr, carpeta in ((False, OUT), (True, CARTELES)):
        CON_QR = con_qr
        os.makedirs(carpeta, exist_ok=True)
        for f in ESTADOS:
            nombre, img = f()
            if con_qr and nombre == "9-vacaciones":
                continue  # el aviso de vacaciones no se imprime
            img.save(os.path.join(carpeta, nombre + ".png"), dpi=(300, 300))
    print("Listo: estados (sin QR) en imprimir/estados/ y carteles (con QR) en imprimir/carteles/")
