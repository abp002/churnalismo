"""Sacar URLs de pieza de listados, portadas y feeds. Sin red: recibe el contenido ya bajado."""

import re
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit

import feedparser
from lxml import etree
from lxml import html as lhtml

_RASTREO = re.compile(r"^(utm_|fbclid$|gclid$|ref$|int$|cid$|ns_|qfr$)", re.I)
# Secciones que nunca son una pieza que pueda copiar una nota.
_NO_PIEZA = re.compile(
    r"(/tags?/|-directo|/temas?/|/autor|/author|/firmas?/|/videos?/|/fotos?/|/galerias?/|/directo|/live/"
    r"|/opinion/|/horoscopo|/sorteos?/|/loterias?/|/esquelas|/suscri|/newsletter|/rss|sitemap"
    r"|\.(xml|pdf|jpe?g|png|gif|mp[34])$)",
    re.I,
)
_FECHA = re.compile(r"/20\d\d[/-]?\d\d[/-]?\d\d|/20\d\d/\d\d/|/20\d\d\d\d\d\d")
_ID = re.compile(r"\d{5,}")


def normalizar(url: str) -> str:
    p = urlsplit(url)
    query = urlencode([(k, v) for k, v in parse_qsl(p.query) if not _RASTREO.match(k)])
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path, query, ""))


def del_dominio(url: str, dominio: str) -> bool:
    host = urlsplit(url).hostname or ""
    return host == dominio or host.endswith("." + dominio)


def parece_articulo(url: str, dominio: str) -> bool:
    """Heurística para portadas sin patrón propio: fecha, id largo o slug de varias palabras."""
    if not del_dominio(url, dominio) or _NO_PIEZA.search(url):
        return False
    ruta = urlsplit(url).path
    ultimo = ruta.rstrip("/").rsplit("/", 1)[-1]
    return bool(_FECHA.search(ruta) or _ID.search(ultimo) or ultimo.count("-") >= 4)


def enlaces(contenido: str, base: str) -> list[str]:
    try:
        doc = lhtml.fromstring(contenido)
    except Exception:
        return []
    vistos = dict.fromkeys(
        normalizar(urljoin(base, a.get("href").strip()))
        for a in doc.iter("a")
        if a.get("href") and not a.get("href").startswith(("#", "mailto:", "javascript:"))
    )
    return list(vistos)


def de_listado(contenido: str, base: str, dominio: str, patron: str | None = None) -> list[str]:
    urls = enlaces(contenido, base)
    if patron:
        r = re.compile(patron)
        return [u for u in urls if del_dominio(u, dominio) and r.search(u) and not _NO_PIEZA.search(u)]
    return [u for u in urls if parece_articulo(u, dominio)]


def feeds_de_portada(contenido: str, base: str) -> list[str]:
    """Los feeds que la portada anuncia con <link rel="alternate">."""
    try:
        doc = lhtml.fromstring(contenido)
    except Exception:
        return []
    tipos = ("application/rss+xml", "application/atom+xml")
    return list(dict.fromkeys(
        urljoin(base, l.get("href")) for l in doc.iter("link")
        if l.get("type") in tipos and l.get("href")
    ))


def de_feed(contenido: str) -> list[str]:
    feed = feedparser.parse(contenido)
    return list(dict.fromkeys(normalizar(e.link) for e in feed.entries if e.get("link")))


def de_sitemap(xml: bytes) -> list[str]:
    """Las URLs de un sitemap o de un índice de sitemaps; no las de sus imágenes ni vídeos."""
    try:
        raiz = etree.fromstring(xml)
    except etree.XMLSyntaxError:
        return []
    locs = raiz.findall("{*}url/{*}loc") + raiz.findall("{*}sitemap/{*}loc")
    return [e.text.strip() for e in locs if e.text]
