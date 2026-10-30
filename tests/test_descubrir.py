from churnalismo.descubrir import de_feed, de_listado, de_sitemap, feeds_de_portada, normalizar, parece_articulo

PORTADA = """
<html><head>
  <link rel="alternate" type="application/rss+xml" href="/rss/portada.xml">
</head><body>
  <a href="/economia/2026-10-26/telefonica-compra-el-10-de-oga.html">pieza con fecha</a>
  <a href="https://www.ejemplo.es/sociedad/la-dgt-avisa-de-cambios-en-las-carreteras-este-puente">slug largo</a>
  <a href="/deportes/noticia-123456789">id largo</a>
  <a href="/economia/">sección</a>
  <a href="/autor/fulanito-de-tal-y-cual-mas">autor</a>
  <a href="/videos/2026-10-26/un-video-de-algo-que-paso.html">vídeo</a>
  <a href="https://otro.com/2026/10/26/noticia-de-otro-medio-cualquiera">otro dominio</a>
  <a href="/economia/2026-10-26/telefonica-compra-el-10-de-oga.html?utm_source=tw#comentarios">repetida</a>
  <a href="mailto:redaccion@ejemplo.es">correo</a>
</body></html>
"""


def test_portada_sin_patron_saca_solo_piezas_del_medio_sin_repetir():
    urls = de_listado(PORTADA, "https://www.ejemplo.es/", "ejemplo.es")
    assert urls == [
        "https://www.ejemplo.es/economia/2026-10-26/telefonica-compra-el-10-de-oga.html",
        "https://www.ejemplo.es/sociedad/la-dgt-avisa-de-cambios-en-las-carreteras-este-puente",
        "https://www.ejemplo.es/deportes/noticia-123456789",
    ]


def test_con_patron_manda_el_patron():
    html = '<a href="/prensa/notas/2026/nota-uno">1</a><a href="/prensa/agenda">agenda</a><a href="/prensa/notas/2026/nota-dos">2</a>'
    assert de_listado(html, "https://www.min.gob.es/", "min.gob.es", r"/prensa/notas/20\d\d/") == [
        "https://www.min.gob.es/prensa/notas/2026/nota-uno",
        "https://www.min.gob.es/prensa/notas/2026/nota-dos",
    ]


def test_normalizar_quita_rastreo_y_ancla_pero_no_la_query_util():
    assert normalizar("https://WWW.Ej.es/a?id=7&utm_medium=x&fbclid=1&qfr=1#c") == "https://www.ej.es/a?id=7"


def test_subdominio_cuenta_como_del_medio():
    assert parece_articulo("https://cincodias.elpais.com/2026-10-26/algo-de-economia.html", "elpais.com")


def test_feeds_de_portada():
    assert feeds_de_portada(PORTADA, "https://www.ejemplo.es/") == ["https://www.ejemplo.es/rss/portada.xml"]


def test_de_feed():
    rss = """<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>
      <item><title>a</title><link>https://www.ej.es/a-b-c-d-e?utm_source=rss</link></item>
      <item><title>b</title><link>https://www.ej.es/f-g-h-i-j</link></item>
    </channel></rss>"""
    assert de_feed(rss) == ["https://www.ej.es/a-b-c-d-e", "https://www.ej.es/f-g-h-i-j"]


def test_de_sitemap_saca_las_paginas_y_no_sus_imagenes_ni_videos():
    xml = b"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"
        xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">
  <url>
    <loc>https://www.ej.es/economia/una-pieza-de-economia_1_123456.html</loc>
    <image:image><image:loc>https://static.ej.es/clip/foto_16-9_x724y716.jpg</image:loc></image:image>
    <video:video><video:player_loc>https://www.ej.es/video/7</video:player_loc></video:video>
  </url>
</urlset>"""
    assert de_sitemap(xml) == ["https://www.ej.es/economia/una-pieza-de-economia_1_123456.html"]


def test_de_sitemap_de_un_indice_saca_los_sitemaps():
    xml = b"""<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <sitemap><loc>https://www.ej.es/sitemap-noticias-1.xml</loc></sitemap>
</sitemapindex>"""
    assert de_sitemap(xml) == ["https://www.ej.es/sitemap-noticias-1.xml"]
