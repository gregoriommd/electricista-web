# -*- coding: utf-8 -*-
"""Genera la tarjeta de contacto (.vcf) y los stickers con QR para imprimir.

Uso:  python make_assets.py      (necesita: pip install segno pillow)

Salidas:
  montoya-electricista.vcf                   -> se publica en la web (botón "Guardar contacto")
  imprimir/sticker-tablero.png               -> un sticker 9 x 5,5 cm a 300 dpi
  imprimir/stickers-A4.png                   -> hoja A4 con 10 stickers para imprimir y recortar
  imprimir/qr-whatsapp.png, qr-web.png       -> QR sueltos (para tarjetas, presupuestos, la camioneta)
"""
import base64
import io
import os
from urllib.parse import quote

import segno
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "imprimir")

NOMBRE = "Montoya Electricista"
PERSONA = "Gregorio Montoya"
TEL_VISIBLE = "011 5765-5821"
TEL_INTL = "+541157655821"
WEB = "https://montoyaelectricista.com"
WA_TABLERO = "https://wa.me/5491157655821?text=" + quote(
    "Hola, te escribo por el sticker del tablero. Mi barrio es: ", safe="")
WA_SIMPLE = "https://wa.me/5491157655821"
LOGO = os.path.join(ROOT, "logo-montoya-electricista.png")

RED = (163, 13, 28)
INK = (20, 20, 20)
GREY = (95, 95, 102)
DPI = 300


def mm(v):
    return int(round(v / 25.4 * DPI))


def font(bold, size_px):
    nombres = ["arialbd.ttf", "segoeuib.ttf"] if bold else ["arial.ttf", "segoeui.ttf"]
    for n in nombres:
        for base in (r"C:\Windows\Fonts", "/usr/share/fonts/truetype/dejavu"):
            p = os.path.join(base, n)
            if os.path.exists(p):
                return ImageFont.truetype(p, size_px)
    return ImageFont.load_default()


# ---------------------------------------------------------------- vCard
def vcard():
    logo = Image.open(LOGO).convert("RGBA")
    fondo = Image.new("RGB", logo.size, "white")
    fondo.paste(logo, mask=logo.split()[3])
    fondo.thumbnail((240, 240))
    buf = io.BytesIO()
    fondo.save(buf, "JPEG", quality=85)
    foto = base64.b64encode(buf.getvalue()).decode()
    # Líneas de vCard: máximo 75 caracteres, continuación con un espacio.
    foto_lines = "PHOTO;ENCODING=b;TYPE=JPEG:" + foto
    plegado = "\r\n ".join(foto_lines[i:i + 74] for i in range(0, len(foto_lines), 74))
    lineas = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        "N:Montoya Electricista;;;;",
        "FN:" + NOMBRE,
        "ORG:" + NOMBRE,
        "TITLE:Electricista a domicilio",
        "TEL;TYPE=CELL,VOICE:" + TEL_INTL,
        "URL:" + WEB,
        "ADR;TYPE=WORK:;;;San Miguel;Buenos Aires;;Argentina",
        "NOTE:Electricista a domicilio en San Miguel\\, Muñiz\\, Bella Vista\\, San Isidro\\, San Fernando y Nordelta. "
        "Lun a vie 9-18 h\\, sáb 10-14 h. Urgencias fuera de horario. WhatsApp: " + TEL_VISIBLE,
        plegado,
        "END:VCARD",
    ]
    with open(os.path.join(ROOT, "montoya-electricista.vcf"), "w", encoding="utf-8", newline="") as f:
        f.write("\r\n".join(lineas) + "\r\n")


# ---------------------------------------------------------------- QR
def qr_img(data, size_px, color=INK):
    q = segno.make(data, error="m")
    buf = io.BytesIO()
    q.save(buf, kind="png", scale=20, border=0, dark="#%02x%02x%02x" % color, light="white")
    buf.seek(0)
    return Image.open(buf).convert("RGB").resize((size_px, size_px), Image.NEAREST)


def qr_sueltos():
    for nombre, data in (("qr-whatsapp.png", WA_SIMPLE), ("qr-web.png", WEB)):
        img = Image.new("RGB", (mm(40) + mm(6), mm(40) + mm(6)), "white")
        img.paste(qr_img(data, mm(40)), (mm(3), mm(3)))
        img.save(os.path.join(OUT, nombre), dpi=(DPI, DPI))


# ---------------------------------------------------------------- sticker
def sticker():
    W, H = mm(90), mm(55)
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    # Borde y franja roja superior
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=mm(3), outline=INK, width=mm(0.5))
    d.rectangle([mm(0.5), mm(0.5), W - mm(0.5), mm(9)], fill=RED)
    d.text((mm(4), mm(4.7)), "ANTE CUALQUIER PROBLEMA ELÉCTRICO", font=font(True, mm(3.3)), fill="white", anchor="lm")

    # QR a la derecha
    qr_size = mm(33)
    qx, qy = W - qr_size - mm(4), mm(13)
    img.paste(qr_img(WA_TABLERO, qr_size), (qx, qy))
    d.text((qx + qr_size // 2, qy + qr_size + mm(2.6)), "Escaneá y escribime", font=font(True, mm(2.6)), fill=INK, anchor="mm")

    # Logo + nombre
    logo = Image.open(LOGO).convert("RGBA")
    logo.thumbnail((mm(13), mm(13)))
    img.paste(logo, (mm(4), mm(13)), logo)
    tx = mm(4) + mm(14.5)
    d.text((tx, mm(16)), "Montoya", font=font(True, mm(5)), fill=INK, anchor="lm")
    d.text((tx, mm(22)), "Electricista", font=font(True, mm(5)), fill=RED, anchor="lm")

    # Datos
    y = mm(31)
    d.text((mm(4), y), "WhatsApp / Tel.", font=font(False, mm(2.8)), fill=GREY, anchor="lm")
    d.text((mm(4), y + mm(6)), TEL_VISIBLE, font=font(True, mm(5.6)), fill=INK, anchor="lm")
    d.text((mm(4), y + mm(13)), "montoyaelectricista.com", font=font(True, mm(3.1)), fill=INK, anchor="lm")
    d.text((mm(4), y + mm(18)), "Urgencias fuera de horario", font=font(False, mm(2.8)), fill=RED, anchor="lm")
    return img


def hoja_a4(st):
    W, H = mm(210), mm(297)
    hoja = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(hoja)
    cols, filas = 2, 5
    gap = mm(4)
    ancho_total = cols * st.width + (cols - 1) * gap
    alto_total = filas * st.height + (filas - 1) * gap
    x0, y0 = (W - ancho_total) // 2, (H - alto_total) // 2
    for f in range(filas):
        for c in range(cols):
            hoja.paste(st, (x0 + c * (st.width + gap), y0 + f * (st.height + gap)))
    d.text((W // 2, y0 - mm(4)), "Imprimir al 100 % (sin \"ajustar a la página\") · cada sticker mide 9 x 5,5 cm",
           font=font(False, mm(2.8)), fill=GREY, anchor="mm")
    return hoja


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    vcard()
    qr_sueltos()
    st = sticker()
    st.save(os.path.join(OUT, "sticker-tablero.png"), dpi=(DPI, DPI))
    hoja_a4(st).save(os.path.join(OUT, "stickers-A4.png"), dpi=(DPI, DPI))
    print("Listo: montoya-electricista.vcf + carpeta imprimir/")
