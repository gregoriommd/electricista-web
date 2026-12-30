# -*- coding: utf-8 -*-
"""Genera todas las páginas de la web de Montoya Electricista.

Uso:  python build.py
Edita los datos de abajo (NEGOCIO, ZONAS, SERVICIOS, RESENAS) y volvé a correrlo.
Los archivos generados (index.html, carpetas de zonas y servicios, sitemap.xml)
se suben a GitHub tal cual; Cloudflare los publica.
"""
import json
import os
from datetime import date
from html import escape
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- datos
NEGOCIO = {
    "nombre": "Montoya Electricista",
    "dominio": "https://montoyaelectricista.com",
    "telefono_visible": "011 5765-5821",
    "telefono_intl": "+541157655821",
    "whatsapp": "5491157655821",
    "logo": "/logo-montoya-electricista.png",
    "maps": "https://maps.google.com/?cid=2468656867047897251",
    "linkedin": None,  # pegá acá la URL de tu LinkedIn si querés vincularla
    "horario_texto": "Lunes a viernes de 9 a 18 h · Sábados de 10 a 14 h · Urgencias fuera de horario",
    "horarios": [
        (["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "09:00", "18:00"),
        (["Saturday"], "10:00", "14:00"),
    ],
}

# Aviso temporal arriba de todo (vacaciones, feriados). Se oculta solo desde el día
# siguiente a "hasta". Para quitarlo del todo: AVISO = None
# Ejemplo: AVISO = {"texto": "Vacaciones del 1 al 7 de marzo.", "hasta": "2027-03-07"}
AVISO = None

# Sección "Quién soy" del inicio. Para sumar tu foto (vertical, 4:5): guardala en el repo
# y poné la ruta en "foto", por ejemplo "/gregorio-montoya.jpg". Sin foto se muestra solo el texto.
QUIEN_SOY = {
    "nombre": "Gregorio Montoya",
    "foto": None,
    "parrafos": [
        "Soy electricista y vivo en Bella Vista. Empecé en la construcción en 2023. Como faltaban electricistas, empecé a hacer ese trabajo, y desde 2024 me dedico a la electricidad.",
        "Lo que más me gusta es armar tableros y hacer obras, porque ahí aplico todo lo que aprendí. Soy prolijo con el trabajo y con el lugar donde trabajo, y me guío por la reglamentación de la AEA (Asociación Electrotécnica Argentina).",
        "Trabajo solo: quien te responde es quien va a tu casa.",
    ],
    "datos": [
        ("Formación", "Electricista domiciliario, Academia Santo Domingo (Córdoba). Hoy me sigo formando como técnico en automatismos y control en la Universidad Nacional de General Sarmiento."),
        ("Garantía", "6 meses en los trabajos hechos según la reglamentación."),
        ("Medios de pago", "Efectivo o transferencia."),
    ],
}

# Orden = orden en que aparecen en la web.
ZONAS = [
    {
        "slug": "electricista-san-miguel",
        "nombre": "San Miguel",
        "intro": "Trabajo todos los días en San Miguel: casas, departamentos y comercios del centro y de los barrios del partido. Al estar en la zona, puedo coordinar visitas rápidas y urgencias fuera de horario.",
        "cerca": "Muñiz, Bella Vista y Santa María",
        "detalle": "En San Miguel muchas casas tienen instalaciones con años encima: tableros sin disyuntor, térmicas que saltan o cableado que ya no soporta los equipos actuales. Reviso la instalación, te explico qué conviene hacer y te paso el presupuesto antes de empezar.",
    },
    {
        "slug": "electricista-bella-vista",
        "nombre": "Bella Vista",
        "intro": "Atiendo casas, quintas y comercios en Bella Vista con servicio a domicilio. Instalación, reparación y revisión completa de la instalación eléctrica.",
        "cerca": "San Miguel, Muñiz y Santa María",
        "detalle": "En casas grandes y quintas de Bella Vista son comunes los problemas en pilares, iluminación exterior y circuitos de bombas o portones. Si el problema es del lado de Edenor, te ayudo a identificarlo y a hacer el seguimiento del reclamo.",
    },
    {
        "slug": "electricista-muniz",
        "nombre": "Muñiz",
        "intro": "Electricista a domicilio en Muñiz para reparaciones, instalaciones nuevas y urgencias. Respondo por WhatsApp y coordino la visita según tu horario.",
        "cerca": "San Miguel, Bella Vista y Santa María",
        "detalle": "Hago desde el cambio de un tomacorriente hasta la renovación del tablero completo. Siempre trabajo con materiales normalizados y dejo la instalación prolija y explicada.",
    },
    {
        "slug": "electricista-san-isidro",
        "nombre": "San Isidro",
        "intro": "Servicio de electricista a domicilio en San Isidro y alrededores: tableros, cableado, iluminación y detección de fallas.",
        "cerca": "Martínez, Acassuso, Beccar, Boulogne y Villa Adelina",
        "detalle": "Para trabajos en San Isidro coordino la visita con anticipación. Si me mandás una foto del tablero o del problema por WhatsApp, te paso un valor aproximado antes de ir.",
    },
    {
        "slug": "electricista-san-fernando",
        "nombre": "San Fernando",
        "intro": "Electricista para casas y comercios en San Fernando. Instalaciones nuevas, reparaciones y revisión de seguridad eléctrica.",
        "cerca": "Victoria y Virreyes",
        "detalle": "Reviso la instalación con un protocolo de chequeo y dejo por escrito lo que encuentro, así sabés el estado real de tu instalación y qué conviene priorizar.",
    },
    {
        "slug": "electricista-nordelta",
        "nombre": "Nordelta",
        "intro": "Electricista a domicilio en Nordelta para casas y departamentos: tableros, iluminación interior y exterior, tomas y detección de fallas.",
        "cerca": "Tigre y alrededores",
        "detalle": "Trabajo con turno coordinado y cumplo los horarios de ingreso de cada barrio. Antes de ir te pido fotos para llevar los materiales correctos y resolver en una sola visita.",
    },
]

# Zonas que también atiendo, sin página propia: se listan en la web y en los datos para Google.
# Conviene crear una página (en ZONAS) recién cuando haya algo propio para contar de esa zona.
ZONAS_EXTRA = [
    "Malvinas Argentinas", "Don Torcuato", "Tigre", "Benavídez", "Pilar",
    "Vicente López", "Hurlingham", "Ituzaingó",
    "Recoleta (CABA)", "Palermo (CABA)", "Belgrano (CABA)", "Núñez (CABA)",
]

# Trabajos reales. Si la lista queda vacía, la sección no aparece en la web.
# Guardá las fotos (horizontales, 4:3) en la carpeta trabajos/.
# Obligatorios: titulo, y foto con foto_desc o bien medios. Opcionales: texto, zona, problema, solucion y precio.
# "medios" es una lista de (rótulo, ruta) con fotos o videos verticales, 9:16.
# Cada video .mp4 necesita una portada .jpg con el mismo nombre.
# "servicio" (opcional) es el slug de la página de servicio donde también se muestra.
# "pagina_zona" (opcional) es el slug de la página de zona donde también se muestra.
TRABAJOS = [
    {
        "titulo": "Recableado completo de un departamento",
        "zona": "Recoleta, CABA",
        "servicio": "tableros-electricos",
        "medios": [
            ("Tablero nuevo", "/trabajos/tablero-recoleta.jpg"),
            ("Prueba de luces", "/trabajos/recableado-recoleta.mp4"),
        ],
        "texto": "Recableé todo el departamento y redimensioné el tablero: dos circuitos de tomas, uno de iluminación, uno para el aire acondicionado y otro para el horno. También reemplacé el cable que sube desde el medidor, en el segundo subsuelo, para que corresponda a la demanda.",
    },
    {
        "titulo": "Disyuntor que saltaba después de la lluvia",
        "zona": "Benavídez",
        "servicio": "urgencias-electricas",
        "medios": [("Medición de la fuga", "/trabajos/fuga-disyuntor-benavidez.mp4")],
        "problema": "se sumaban dos fugas de corriente. La bomba de agua perdía unos 10 mA y, con la lluvia, entró agua en unas lámparas exteriores. Juntas llegaban a los 30 mA y el disyuntor cortaba la luz de toda la casa.",
        "solucion": "medí la fuga con una pinza, circuito por circuito, y reparé la falla de las lámparas. Por la bomba recomendé consultar a un perforista y ponerle un disyuntor propio, para que una fuga ahí no deje sin luz a la casa.",
    },
    {
        "titulo": "Tablero con selector automático de fase",
        "zona": "Bella Vista",
        "pagina_zona": "electricista-bella-vista",
        "servicio": "tableros-electricos",
        "foto": "/trabajos/tablero-selector-de-fase.jpg",
        "foto_desc": "Tablero eléctrico abierto con disyuntor, térmicas por circuito y selector automático de fase",
        "texto": "Disyuntor diferencial, térmicas separadas por circuito y un selector que elige automáticamente una de las tres fases para alimentar la instalación.",
    },
    {
        "titulo": "Tablero exterior con tapa",
        "zona": "Bella Vista",
        "pagina_zona": "electricista-bella-vista",
        "servicio": "tableros-electricos",
        "foto": "/trabajos/tablero-exterior.jpg",
        "foto_desc": "Caja exterior con tapa transparente, térmica tetrapolar y disyuntor diferencial",
        "texto": "Caja para exterior con tapa transparente, térmica tetrapolar de 32 A y disyuntor diferencial de 40 A.",
    },
    {
        "titulo": "Capacitor quemado de un ventilador",
        "zona": "La Horqueta, San Isidro",
        "pagina_zona": "electricista-san-isidro",
        "foto": "/trabajos/capacitor-ventilador.jpg",
        "foto_desc": "Capacitor amarillo de un ventilador con marcas de quemado",
        "texto": "Cuando falla el capacitor, el ventilador no arranca o gira lento.",
    },
    {
        "titulo": "Luces de una galería que no encendían",
        "zona": "Bella Vista",
        "pagina_zona": "electricista-bella-vista",
        "servicio": "urgencias-electricas",
        "medios": [
            ("Antes", "/trabajos/luces-galeria-antes.mp4"),
            ("Después", "/trabajos/luces-galeria-despues.mp4"),
        ],
        "problema": "las luces del techo no encendían. La falla no estaba en la galería: faltaba el empalme de derivación que le llevaba el neutro.",
        "solucion": "hice el empalme del neutro hacia la galería y ahora encienden y apagan desde la llave.",
    },
    {
        "titulo": "Falla de aislación en una bomba de agua",
        "zona": "Bella Vista",
        "pagina_zona": "electricista-bella-vista",
        "servicio": "revision-electrica",
        "medios": [("Medición de aislación", "/trabajos/aislacion-bomba.mp4")],
        "texto": "Medí la aislación del cableado de la bomba con un megóhmetro: dio 0,11 MΩ, un valor muy bajo que confirma una falla. Podía estar en la bomba o en el cable que baja hasta ella, así que recomendé consultar a un perforista para revisar las dos partes.",
    },
]

SERVICIOS = [
    {
        "slug": "tableros-electricos",
        "titulo": "Tableros eléctricos, térmicas y disyuntores",
        "corto": "Tableros eléctricos",
        "icono": "▦",
        "resumen": "Instalación, cambio y revisión de tableros, térmicas y disyuntores.",
        "h1": "Tableros eléctricos, térmicas y disyuntores",
        "intro": "El tablero es el corazón de la instalación: protege a las personas y a los equipos. Si las térmicas saltan seguido, el disyuntor no corta o tu tablero es viejo, conviene revisarlo.",
        "puntos": [
            "Cambio de tableros viejos por tableros normalizados.",
            "Instalación de disyuntor diferencial para proteger a las personas.",
            "Reemplazo y redimensionamiento de térmicas.",
            "Separación de circuitos (iluminación, tomas, aire acondicionado).",
            "Identificación y rotulado de cada circuito.",
        ],
        "senales": "Térmicas que saltan seguido, olor a quemado, tablero caliente, disyuntor que no corta al apretar el botón de prueba o que directamente no existe.",
    },
    {
        "slug": "urgencias-electricas",
        "titulo": "Urgencias eléctricas fuera de horario",
        "corto": "Urgencias eléctricas",
        "icono": "ϟ",
        "resumen": "Cortes, cortocircuitos y fallas que no pueden esperar.",
        "h1": "Urgencias eléctricas",
        "intro": "Si te quedaste sin luz en parte de la casa, salta el disyuntor y no vuelve o hay olor a quemado, escribime. Atiendo urgencias fuera del horario habitual según disponibilidad.",
        "puntos": [
            "Cortes parciales o totales dentro de la casa o comercio.",
            "Cortocircuitos y disyuntor que no se puede levantar.",
            "Tomas o llaves quemadas, chispas u olor a quemado.",
            "Diagnóstico de si el problema es interno o del lado de Edenor.",
            "Seguimiento del reclamo a Edenor cuando la falla es del pilar o la acometida.",
        ],
        "senales": "Mientras tanto: bajá la térmica general si hay olor a quemado o chispas, no toques cables ni partes energizadas y mandame una foto del tablero por WhatsApp.",
    },
    {
        "slug": "revision-electrica",
        "titulo": "Revisión eléctrica completa con protocolo",
        "corto": "Revisión eléctrica",
        "icono": "✓",
        "resumen": "Chequeo completo de la instalación con informe por escrito.",
        "h1": "Revisión eléctrica completa",
        "intro": "Llego con un protocolo de chequeo y reviso toda la instalación punto por punto. Lo que encuentro queda asentado por escrito, para que sepas qué está bien, qué conviene arreglar y en qué orden.",
        "puntos": [
            "Estado del tablero, térmicas y disyuntor.",
            "Tomas, llaves y puntos de iluminación.",
            "Calentamiento de cables y conexiones flojas.",
            "Circuitos sobrecargados (aires, hornos, termotanques eléctricos).",
            "Informe escrito con prioridades y presupuesto.",
        ],
        "senales": "Ideal antes de mudarte, al comprar o alquilar una propiedad, antes del verano (aires acondicionados) o si la instalación tiene muchos años.",
    },
]

# Servicios del listado general (sin página propia, salvo los que tienen slug arriba).
SERVICIOS_GRILLA = [
    ("▦", "Tableros eléctricos", "Instalación y revisión de tableros, térmicas y disyuntores.", "/tableros-electricos/"),
    ("⌁", "Cableado e instalaciones", "Revisión, reparación y tendido de cableado eléctrico.", None),
    ("◉", "Tomacorrientes e interruptores", "Colocación, reemplazo y reparación de tomas y llaves.", None),
    ("✧", "Iluminación", "Instalación y reparación de iluminación interior y exterior.", None),
    ("ϟ", "Urgencias y detección de fallas", "Diagnóstico de cortocircuitos, cortes y problemas eléctricos.", "/urgencias-electricas/"),
    ("✓", "Revisión y mantenimiento", "Chequeo completo de la instalación con informe por escrito.", "/revision-electrica/"),
]

# Reseñas reales de Google (texto y nombre como figuran en el perfil).
RESENAS = [
    ("Jose Ignacio Maciel", "Excelente servicio. Muy atento y educado. En cuanto lo llame vino a solucionar el problema. Tema precio está más que accesible. Lo recomiendo"),
    ("Javier Medina", "Excelente atención y asesoramiento, transparencia y honestidad en las cotizaciones y los trabajos. Súper puntual con los tiempos. Muy satisfecho con el servicio. Recomendable!!!"),
]

# ---------------------------------------------------------------- helpers
N = NEGOCIO


def wa(texto):
    return "https://wa.me/%s?text=%s" % (N["whatsapp"], quote(texto, safe=""))


def wa_btn(texto, label, cls="btn"):
    return '<a class="%s" href="%s" target="_blank" rel="noopener">%s</a>' % (cls, escape(wa(texto)), label)


def schema_negocio(url):
    data = {
        "@context": "https://schema.org",
        "@type": "Electrician",
        "@id": N["dominio"] + "/#negocio",
        "name": N["nombre"],
        "url": N["dominio"] + "/",
        "telephone": N["telefono_intl"],
        "founder": {"@type": "Person", "name": QUIEN_SOY["nombre"]},
        "image": N["dominio"] + N["logo"],
        "logo": N["dominio"] + N["logo"],
        "description": "Electricista a domicilio en Zona Norte y Oeste del Gran Buenos Aires y CABA. Instalación y reparación de tableros, térmicas, disyuntores, cableado, tomas e iluminación. Urgencias fuera de horario.",
        "areaServed": [{"@type": "City", "name": z["nombre"]} for z in ZONAS] + [{"@type": "Place", "name": z} for z in ZONAS_EXTRA],
        "address": {"@type": "PostalAddress", "addressLocality": "San Miguel", "addressRegion": "Buenos Aires", "addressCountry": "AR"},
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": d, "opens": a, "closes": c} for d, a, c in N["horarios"]
        ],
        "sameAs": [u for u in (N["maps"], N["linkedin"]) if u],
        "contactPoint": {"@type": "ContactPoint", "telephone": N["telefono_intl"], "contactType": "customer service", "areaServed": "AR", "availableLanguage": "es"},
    }
    return '<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False)


def schema_migas(items):
    data = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": N["dominio"] + u} for i, (n, u) in enumerate(items)
        ],
    }
    return '<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False)


def head(title, desc, path, extra_schema=""):
    url = N["dominio"] + path
    return """<!DOCTYPE html>
<html lang="es-AR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#141414">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="es_AR">
  <meta property="og:site_name" content="{nombre}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{logo_abs}">
  <link rel="icon" type="image/png" href="{logo}">
  <link rel="stylesheet" href="/styles.css">
  {schema}
  {extra}
</head>
<body>""".format(
        title=escape(title), desc=escape(desc), url=url, nombre=N["nombre"],
        logo=N["logo"], logo_abs=N["dominio"] + N["logo"], schema=schema_negocio(url), extra=extra_schema,
    )


def aviso_html():
    if not AVISO:
        return ""
    return """
  <div class="notice" id="aviso" data-hasta="{hasta}" role="status">{texto}</div>
  <script>(function(){{var a=document.getElementById('aviso');var h=new Date(a.dataset.hasta+'T23:59:59-03:00');if(new Date()>h)a.remove();}})();</script>""".format(
        hasta=AVISO["hasta"], texto=escape(AVISO["texto"]))


def header(home):
    pre = "" if home else "/"
    return aviso_html() + """
  <div class="topbar"><div class="wrap topbar-inner">Electricista a domicilio en San Miguel y Zona Norte · Presupuestos por WhatsApp</div></div>
  <header>
    <div class="wrap nav">
      <a class="brand" href="/" aria-label="{nombre}, ir al inicio">
        <img class="brand-logo" src="{logo}" alt="" width="52" height="52">
        <span>{nombre}<small>INSTALACIÓN · REPARACIÓN · MANTENIMIENTO</small></span>
      </a>
      <nav class="nav-links" aria-label="Navegación principal">
        <a href="{pre}#servicios">Servicios</a><a href="{pre}#presupuesto">Presupuestos</a><a href="{pre}#zonas">Zonas</a><a href="{pre}#opiniones">Opiniones</a><a href="{pre}#contacto">Contacto</a>
      </nav>
      {btn}
    </div>
  </header>
""".format(nombre=N["nombre"], logo=N["logo"], pre=pre, btn=wa_btn("Hola, necesito un presupuesto. Mi barrio es: ", "WhatsApp ↗"))


def footer():
    zonas = " · ".join('<a href="/%s/">%s</a>' % (z["slug"], z["nombre"]) for z in ZONAS)
    servs = " · ".join('<a href="/%s/">%s</a>' % (s["slug"], s["corto"]) for s in SERVICIOS)
    return """
  <footer>
    <div class="wrap">
      <p><strong>{nombre}</strong> · Electricista a domicilio en Zona Norte</p>
      <p><a href="tel:{tel_intl}">{tel}</a> · {horario}</p>
      <p class="footer-links">Zonas: {zonas}</p>
      <p class="footer-links">Servicios: {servs}</p>
      <p class="footer-links"><a href="/montoya-electricista.vcf" download>Guardar contacto</a> · <a href="{maps}" target="_blank" rel="noopener">Ver perfil y opiniones en Google</a></p>
    </div>
  </footer>
  <div class="mobile-cta">{btn}</div>
</body>
</html>
""".format(nombre=N["nombre"], tel_intl=N["telefono_intl"], tel=N["telefono_visible"], horario=N["horario_texto"],
           zonas=zonas, servs=servs, maps=N["maps"], btn=wa_btn("Hola, necesito un presupuesto. Mi barrio es: ", "Consultar por WhatsApp"))


def migas_html(items):
    partes = []
    for i, (n, u) in enumerate(items):
        if i == len(items) - 1:
            partes.append('<span aria-current="page">%s</span>' % escape(n))
        else:
            partes.append('<a href="%s">%s</a>' % (u, escape(n)))
    return '<nav class="breadcrumb wrap" aria-label="Ubicación">%s</nav>' % " › ".join(partes)


def bloque_servicios(head_txt="Servicios eléctricos", sub="Soluciones para instalaciones, mantenimiento y detección de fallas."):
    cards = []
    for icono, t, d, link in SERVICIOS_GRILLA:
        titulo = '<a href="%s">%s</a>' % (link, t) if link else t
        cards.append('<article class="service"><div class="service-icon">%s</div><h3>%s</h3><p>%s</p></article>' % (icono, titulo, d))
    return """
    <section id="servicios">
      <div class="wrap">
        <div class="section-head">
          <span class="eyebrow">Qué hago</span>
          <h2>{h}</h2>
          <p>{s}</p>
        </div>
        <div class="services">
          {cards}
        </div>
      </div>
    </section>
""".format(h=head_txt, s=sub, cards="\n          ".join(cards))


def bloque_presupuesto():
    return """
    <section class="how" id="presupuesto">
      <div class="wrap">
        <div class="section-head">
          <span class="eyebrow">Simple y directo</span>
          <h2>¿Cómo pedir un presupuesto?</h2>
          <p>Con algunos datos podemos empezar a evaluar tu consulta.</p>
        </div>
        <div class="how-grid">
          <article class="step"><span class="step-num">PASO 01</span><h3>Escribime</h3><p>Mandame un WhatsApp indicando tu barrio y qué problema o trabajo necesitás resolver.</p></article>
          <article class="step"><span class="step-num">PASO 02</span><h3>Compartí una foto</h3><p>Si podés, enviá una foto del tablero o de la zona del trabajo. No manipules cables ni partes energizadas.</p></article>
          <article class="step"><span class="step-num">PASO 03</span><h3>Coordinamos</h3><p>Te paso un valor aproximado. El presupuesto final se confirma al revisar el trabajo.</p></article>
        </div>
      </div>
    </section>
"""


def bloque_zonas(actual=None):
    tags = []
    for z in ZONAS:
        if z["nombre"] == actual:
            tags.append('<span class="is-current">%s</span>' % z["nombre"])
        else:
            tags.append('<a href="/%s/">%s</a>' % (z["slug"], z["nombre"]))
    tags += ["<span>%s</span>" % escape(z) for z in ZONAS_EXTRA]
    return """
    <section id="zonas">
      <div class="wrap">
        <div class="areas-box">
          <div><span class="eyebrow eyebrow-light">Dónde trabajo</span><h2>Atención en tu zona</h2><p>Servicio a domicilio. ¿Tu barrio no está en la lista? Consultame igual.</p></div>
          <div class="area-tags">{tags}</div>
        </div>
      </div>
    </section>
""".format(tags="".join(tags))


def bloque_trabajos(slug=None, titulo="Algunos de mis trabajos"):
    trabajos = [t for t in TRABAJOS if slug is None or slug in (t.get("servicio"), t.get("pagina_zona"))]
    if not trabajos:
        return ""
    if len(trabajos) == 1:
        titulo = titulo.replace("Trabajos que hice", "Un trabajo que hice")
    cards = []
    for t in trabajos:
        partes = ['<span class="job-zone">%s</span>' % escape(t["zona"])] if t.get("zona") else []
        partes.append("<h3>%s</h3>" % escape(t["titulo"]))
        for campo, rotulo in (("texto", ""), ("problema", "<strong>Problema:</strong> "), ("solucion", "<strong>Solución:</strong> ")):
            if t.get(campo):
                partes.append("<p>%s%s</p>" % (rotulo, escape(t[campo])))
        if t.get("precio"):
            partes.append('<p class="job-price">Valor orientativo: %s</p>' % escape(t["precio"]))
        if t.get("medios"):
            clase = "job job-wide"
            figuras = []
            for rotulo, ruta in t["medios"]:
                desc = escape("%s: %s" % (t["titulo"], rotulo))
                if ruta.endswith(".mp4"):
                    medio = '<video src="%s" poster="%s.jpg" width="540" height="960" controls playsinline preload="none" aria-label="%s"></video>' % (escape(ruta), escape(ruta[:-4]), desc)
                else:
                    medio = '<img src="%s" alt="%s" width="540" height="960" loading="lazy">' % (escape(ruta), desc)
                figuras.append("<figure>%s<figcaption>%s</figcaption></figure>" % (medio, escape(rotulo)))
            medios = '<div class="job-media">%s</div>' % "".join(figuras)
        else:
            clase = "job"
            medios = '<img src="%s" alt="%s" width="1000" height="750" loading="lazy">' % (escape(t["foto"]), escape(t["foto_desc"]))
        cards.append('<article class="%s">%s<div class="job-body">%s</div></article>' % (clase, medios, "".join(partes)))
    return """
    <section id="trabajos">
      <div class="wrap">
        <div class="section-head">
          <span class="eyebrow">Trabajos realizados</span>
          <h2>{titulo}</h2>
        </div>
        <div class="jobs">{cards}</div>
      </div>
    </section>
""".format(titulo=escape(titulo), cards="".join(cards))


def bloque_opiniones():
    cards = "".join(
        '<figure class="review"><div class="stars" aria-label="5 estrellas">★★★★★</div><blockquote>“%s”</blockquote><figcaption>%s · Google</figcaption></figure>'
        % (escape(t), escape(n)) for n, t in RESENAS
    )
    return """
    <section class="reviews" id="opiniones">
      <div class="wrap">
        <div class="section-head">
          <span class="eyebrow">Opiniones</span>
          <h2>Lo que dicen mis clientes</h2>
          <p>Calificación 5,0 en Google.</p>
        </div>
        <div class="reviews-grid">{cards}</div>
        <p class="reviews-more"><a class="btn btn-outline" href="{maps}" target="_blank" rel="noopener">Ver todas las opiniones en Google ↗</a></p>
      </div>
    </section>
""".format(cards=cards, maps=N["maps"])


def bloque_urgencia(barrio=""):
    texto = "Hola, tengo una urgencia eléctrica. Mi barrio es: " + barrio
    return """
    <section>
      <div class="wrap">
        <div class="urgent">
          <div><h2>¿Tenés una urgencia eléctrica?</h2><p>Atiendo urgencias fuera de horario. Escribime para contarme qué sucede. <a href="/urgencias-electricas/">Qué hacer mientras tanto</a>.</p></div>
          {btn}
        </div>
      </div>
    </section>
""".format(btn=wa_btn(texto, "Consultar urgencia ↗"))


def bloque_contacto(barrio=""):
    return """
    <section class="contact" id="contacto">
      <div class="wrap">
        <div class="contact-card">
          <span class="eyebrow">Hablemos</span>
          <h2>¿Qué trabajo necesitás realizar?</h2>
          <p>Escribime por WhatsApp con tu barrio y una breve descripción. Te respondo para coordinar y orientarte con el presupuesto.</p>
          <p class="hours">{horario}</p>
          <div class="hero-actions center">
            {btn}
            <a class="btn btn-outline" href="tel:{tel_intl}">Llamar al {tel}</a>
            <a class="btn btn-outline" href="/montoya-electricista.vcf" download>Guardar contacto</a>
          </div>
        </div>
      </div>
    </section>
""".format(horario=N["horario_texto"], tel_intl=N["telefono_intl"], tel=N["telefono_visible"],
           btn=wa_btn("Hola, necesito un presupuesto. Mi barrio es: " + barrio, "Enviar mensaje por WhatsApp ↗"))


def escribir(path, html):
    destino = os.path.join(ROOT, path.strip("/"), "index.html") if path != "/" else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)


def bloque_quien_soy():
    q = QUIEN_SOY
    foto = '<img src="%s" alt="%s, electricista" width="800" height="1000" loading="lazy">' % (escape(q["foto"]), escape(q["nombre"])) if q["foto"] else ""
    return """
    <section class="about" id="quien-soy">
      <div class="wrap about-grid{clase}">
        {foto}
        <div>
          <span class="eyebrow">Quién soy</span>
          <h2>{nombre}</h2>
          {parrafos}
          <dl>{datos}</dl>
        </div>
      </div>
    </section>
""".format(clase=" about-photo" if foto else "", foto=foto, nombre=escape(q["nombre"]),
           parrafos="".join("<p>%s</p>" % escape(p) for p in q["parrafos"]),
           datos="".join("<div><dt>%s</dt><dd>%s</dd></div>" % (escape(a), escape(b)) for a, b in q["datos"]))


# ---------------------------------------------------------------- páginas
def pagina_inicio():
    html = head(
        "Electricista en San Miguel, Bella Vista y Zona Norte | %s" % N["nombre"],
        "Electricista a domicilio en San Miguel, Bella Vista, Zona Norte y CABA. Tableros, cableado, iluminación y urgencias. Presupuesto por WhatsApp.",
        "/",
    )
    html += header(True)
    html += """
  <main>
    <section class="hero" id="inicio">
      <div class="wrap hero-grid">
        <div>
          <span class="eyebrow">Soluciones seguras y confiables</span>
          <h1>Electricista a domicilio en <span>San Miguel, Bella Vista y Zona Norte</span></h1>
          <p class="lead">Instalación y reparación eléctrica para tu casa o comercio. Soy de Bella Vista y me traslado por Zona Norte, Zona Oeste y CABA. Atención puntual, explicación clara del trabajo y presupuesto antes de empezar.</p>
          <div class="hero-actions">
            {btn}
            <a class="btn btn-outline" href="tel:{tel_intl}">Llamar al {tel}</a>
            <a class="btn btn-outline" href="/montoya-electricista.vcf" download>Guardar contacto</a>
          </div>
          <div class="trust"><span>5,0 en Google</span><span>Presupuesto claro</span><span>Atención puntual</span><span>Urgencias fuera de horario</span></div>
        </div>
        <div class="hero-card">
          <img src="{logo}" alt="Logo de {nombre}: un rayo rojo y una llave dentro de círculos negros" width="300" height="300">
          <strong>Tu instalación eléctrica, en buenas manos.</strong>
          <p>Contame qué necesitás y coordinamos una visita.</p>
        </div>
      </div>
    </section>
""".format(btn=wa_btn("Hola, necesito un presupuesto. Mi barrio es: ", "Pedir presupuesto por WhatsApp ↗"),
           tel_intl=N["telefono_intl"], tel=N["telefono_visible"], logo=N["logo"], nombre=N["nombre"])
    html += bloque_servicios()
    html += bloque_trabajos()
    html += bloque_quien_soy()
    html += bloque_presupuesto()
    html += bloque_zonas()
    html += bloque_opiniones()
    html += bloque_urgencia()
    html += bloque_contacto()
    html += "  </main>\n" + footer()
    escribir("/", html)


def pagina_zona(z):
    path = "/%s/" % z["slug"]
    migas = [("Inicio", "/"), ("Electricista en %s" % z["nombre"], path)]
    html = head(
        "Electricista en %s a domicilio | %s" % (z["nombre"], N["nombre"]),
        "Electricista a domicilio en %s: tableros, térmicas, disyuntores, cableado, tomas e iluminación. Urgencias fuera de horario. Presupuesto por WhatsApp al %s." % (z["nombre"], N["telefono_visible"]),
        path,
        schema_migas(migas),
    )
    html += header(False)
    html += migas_html(migas)
    html += """
  <main>
    <section class="hero hero-sub">
      <div class="wrap">
        <span class="eyebrow">Servicio a domicilio</span>
        <h1>Electricista en <span>{zona}</span></h1>
        <p class="lead">{intro}</p>
        <div class="hero-actions">
          {btn}
          <a class="btn btn-outline" href="tel:{tel_intl}">Llamar al {tel}</a>
        </div>
        <div class="trust"><span>5,0 en Google</span><span>Presupuesto antes de empezar</span><span>Urgencias fuera de horario</span></div>
      </div>
    </section>

    <section class="prose-section">
      <div class="wrap prose">
        <h2>Trabajos eléctricos en {zona}</h2>
        <p>{detalle}</p>
        <p>También atiendo en zonas cercanas como {cerca}.</p>
      </div>
    </section>
""".format(zona=z["nombre"], intro=z["intro"], detalle=z["detalle"], cerca=z["cerca"],
           btn=wa_btn("Hola, necesito un electricista. Mi barrio es: %s" % z["nombre"], "Pedir presupuesto por WhatsApp ↗"),
           tel_intl=N["telefono_intl"], tel=N["telefono_visible"])
    html += bloque_trabajos(z["slug"], "Trabajos que hice en %s" % z["nombre"])
    html += bloque_servicios("Servicios en %s" % z["nombre"], "Todo lo que necesitás para la instalación eléctrica de tu casa o comercio.")
    html += bloque_presupuesto()
    html += bloque_opiniones()
    html += bloque_zonas(actual=z["nombre"])
    html += bloque_urgencia(z["nombre"])
    html += bloque_contacto(z["nombre"])
    html += "  </main>\n" + footer()
    escribir(path, html)


def pagina_servicio(s):
    path = "/%s/" % s["slug"]
    migas = [("Inicio", "/"), (s["corto"], path)]
    html = head(
        "%s en San Miguel y Zona Norte | %s" % (s["titulo"], N["nombre"]),
        "%s A domicilio en San Miguel, Bella Vista, Zona Norte y CABA. Presupuesto por WhatsApp." % s["resumen"],
        path,
        schema_migas(migas),
    )
    html += header(False)
    html += migas_html(migas)
    puntos = "".join("<li>%s</li>" % escape(p) for p in s["puntos"])
    zonas_links = ", ".join('<a href="/%s/">%s</a>' % (z["slug"], z["nombre"]) for z in ZONAS)
    html += """
  <main>
    <section class="hero hero-sub">
      <div class="wrap">
        <span class="eyebrow">{icono} Servicio</span>
        <h1>{h1}</h1>
        <p class="lead">{intro}</p>
        <div class="hero-actions">
          {btn}
          <a class="btn btn-outline" href="tel:{tel_intl}">Llamar al {tel}</a>
        </div>
      </div>
    </section>

    <section class="prose-section">
      <div class="wrap prose">
        <h2>Qué incluye</h2>
        <ul class="checklist">{puntos}</ul>
        <h2>¿Cuándo conviene llamar?</h2>
        <p>{senales}</p>
        <h2>Zonas donde trabajo</h2>
        <p>Servicio a domicilio en {zonas}.</p>
      </div>
    </section>
""".format(icono=s["icono"], h1=s["h1"], intro=s["intro"], puntos=puntos, senales=s["senales"], zonas=zonas_links,
           btn=wa_btn("Hola, necesito: %s. Mi barrio es: " % s["corto"].lower(), "Consultar por WhatsApp ↗"),
           tel_intl=N["telefono_intl"], tel=N["telefono_visible"])
    html += bloque_trabajos(s["slug"])
    html += bloque_presupuesto()
    html += bloque_opiniones()
    html += bloque_contacto()
    html += "  </main>\n" + footer()
    escribir(path, html)


def sitemap():
    hoy = date.today().isoformat()
    urls = ["/"] + ["/%s/" % z["slug"] for z in ZONAS] + ["/%s/" % s["slug"] for s in SERVICIOS]
    cuerpo = "".join("  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n" % (N["dominio"], u, hoy) for u in urls)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % cuerpo)
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % N["dominio"])


if __name__ == "__main__":
    pagina_inicio()
    for z in ZONAS:
        pagina_zona(z)
    for s in SERVICIOS:
        pagina_servicio(s)
    sitemap()
    print("Listo: 1 inicio + %d zonas + %d servicios + sitemap.xml + robots.txt" % (len(ZONAS), len(SERVICIOS)))
