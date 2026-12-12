# -*- coding: utf-8 -*-
"""Kit para pedir reseñas de Google.

Uso:  python make_resenas.py      (necesita: pip install segno pillow)
Salida: imprimir/resenas/
  - tarjeta-resena.png        tarjeta de 9 x 5,5 cm para dejarle al cliente
  - tarjetas-resena-A4.png    hoja A4 con 10 tarjetas (imprimir al 100 %)
  - pantalla-resena.png       imagen para el celular: el cliente escanea el QR desde tu pantalla
  - qr-resenas.png            QR suelto
  - mensajes-whatsapp.txt     textos para pedir la reseña
"""
import math
import os

from PIL import Image, ImageDraw

from make_assets import DPI, GREY, INK, LOGO, RED, TEL_VISIBLE, font, hoja_a4, mm, qr_img

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "imprimir", "resenas")

# Link oficial de Google ("Pedir reseñas" en el Perfil de Empresa)
LINK_RESENA = "https://g.page/r/CaP4t1BXbkIiECE/review"
GOLD = (245, 180, 0)


def estrella(d, cx, cy, r, color=GOLD):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)


def estrellas(d, x, cy, r, gap):
    for i in range(5):
        estrella(d, x + r + i * (2 * r + gap), cy, r)


# ---------------------------------------------------------------- tarjeta 9 x 5,5 cm
def tarjeta():
    W, H = mm(90), mm(55)
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=mm(3), outline=INK, width=mm(0.5))
    d.rectangle([mm(0.5), mm(0.5), W - mm(0.5), mm(9)], fill=RED)
    d.text((mm(4), mm(4.7)), "¡GRACIAS POR TU CONFIANZA!", font=font(True, mm(3.4)), fill="white", anchor="lm")

    qr_size = mm(31)
    qx, qy = W - qr_size - mm(4), mm(13)
    img.paste(qr_img(LINK_RESENA, qr_size), (qx, qy))
    d.text((qx + qr_size // 2, qy + qr_size + mm(2.8)), "Escaneá con la cámara", font=font(True, mm(2.5)),
           fill=INK, anchor="mm")

    x = mm(4)
    d.text((x, mm(15)), "¿Quedaste conforme?", font=font(True, mm(4.2)), fill=INK, anchor="lm")
    d.text((x, mm(21)), "Dejame tu reseña", font=font(True, mm(4.2)), fill=RED, anchor="lm")
    d.text((x, mm(26.5)), "en Google", font=font(True, mm(4.2)), fill=RED, anchor="lm")
    estrellas(d, x, mm(32.5), mm(2.4), mm(1))
    d.text((x, mm(38.5)), "Tarda 1 minuto y me ayuda", font=font(False, mm(2.7)), fill=GREY, anchor="lm")
    d.text((x, mm(42.3)), "muchísimo. Contá qué trabajo", font=font(False, mm(2.7)), fill=GREY, anchor="lm")
    d.text((x, mm(46.1)), "hice y en qué barrio.", font=font(False, mm(2.7)), fill=GREY, anchor="lm")

    logo = Image.open(LOGO).convert("RGBA")
    logo.thumbnail((mm(5), mm(5)))
    img.paste(logo, (x, mm(48.5)), logo)
    d.text((x + mm(6), mm(51)), "Montoya Electricista · " + TEL_VISIBLE, font=font(True, mm(2.5)),
           fill=INK, anchor="lm")
    return img


# ---------------------------------------------------------------- pantalla para el celular
def pantalla():
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 260], fill=RED)
    d.text((W // 2, 130), "¡Gracias por tu confianza!", font=font(True, 70), fill="white", anchor="mm")

    d.text((W // 2, 380), "¿Quedaste conforme?", font=font(True, 80), fill=INK, anchor="mm")
    d.text((W // 2, 480), "Dejame tu reseña en Google", font=font(True, 64), fill=RED, anchor="mm")
    r, gap = 42, 22
    total = 5 * 2 * r + 4 * gap
    estrellas(d, (W - total) // 2, 580, r, gap)

    qs = 680
    qx, qy = (W - qs) // 2, 680
    d.rounded_rectangle([qx - 30, qy - 30, qx + qs + 30, qy + qs + 30], radius=30, outline=INK, width=8)
    img.paste(qr_img(LINK_RESENA, qs), (qx, qy))

    d.text((W // 2, 1480), "Abrí la cámara de tu celular", font=font(True, 58), fill=INK, anchor="mm")
    d.text((W // 2, 1560), "y apuntá al código", font=font(True, 58), fill=INK, anchor="mm")
    d.text((W // 2, 1660), "Tarda 1 minuto · Contá qué trabajo hice y en qué barrio", font=font(False, 38),
           fill=GREY, anchor="mm")

    logo = Image.open(LOGO).convert("RGBA")
    logo.thumbnail((110, 110))
    lx = W // 2 - 330
    img.paste(logo, (lx, 1760), logo)
    d.text((lx + 130, 1790), "Montoya Electricista", font=font(True, 48), fill=INK, anchor="lm")
    d.text((lx + 130, 1848), TEL_VISIBLE, font=font(False, 40), fill=GREY, anchor="lm")
    return img


MENSAJES = f"""MENSAJES PARA PEDIR RESEÑAS
Link de reseñas: {LINK_RESENA}

1) Al terminar el trabajo (reemplazá [nombre] y [trabajo])
Hola [nombre], gracias por confiar en mí para [trabajo]. Si quedaste conforme, ¿me dejarías una reseña en Google? Me ayuda muchísimo. Si podés, contá qué trabajo hice y en qué barrio. Te dejo el link: {LINK_RESENA} ¡Gracias!

2) Recordatorio (3 o 4 días después, una sola vez)
Hola [nombre], ¿cómo anda todo con [trabajo]? Si tenés un minuto, me ayudaría mucho tu reseña en Google: {LINK_RESENA} ¡Gracias!

3) En persona
Mostrale al cliente la imagen pantalla-resena.png desde tu celular para que escanee el QR, o dejale una tarjeta.

Reglas de Google: no pedir reseñas a familiares ni ofrecer descuentos o regalos a cambio.
"""


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    t = tarjeta()
    t.save(os.path.join(OUT, "tarjeta-resena.png"), dpi=(DPI, DPI))
    hoja = hoja_a4(t)
    # hoja_a4 escribe "cada sticker mide…": lo reemplazo por "tarjeta"
    hd = ImageDraw.Draw(hoja)
    y_txt = (hoja.height - (5 * t.height + 4 * mm(4))) // 2 - mm(4)
    hd.rectangle([0, y_txt - mm(3), hoja.width, y_txt + mm(3)], fill="white")
    hd.text((hoja.width // 2, y_txt), "Imprimir al 100 % (sin \"ajustar a la página\") · cada tarjeta mide 9 x 5,5 cm",
            font=font(False, mm(2.8)), fill=GREY, anchor="mm")
    hoja.save(os.path.join(OUT, "tarjetas-resena-A4.png"), dpi=(DPI, DPI))
    pantalla().save(os.path.join(OUT, "pantalla-resena.png"))
    q = Image.new("RGB", (mm(46), mm(46)), "white")
    q.paste(qr_img(LINK_RESENA, mm(40)), (mm(3), mm(3)))
    q.save(os.path.join(OUT, "qr-resenas.png"), dpi=(DPI, DPI))
    with open(os.path.join(OUT, "mensajes-whatsapp.txt"), "w", encoding="utf-8") as f:
        f.write(MENSAJES)
    print("Listo: imprimir/resenas/")
