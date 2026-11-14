"""Una pasada de recogida: descubrir URLs nuevas de cada fuente, bajarlas, extraer y guardar."""

import hashlib
import json
import logging
import os
import re
import ssl
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import certifi
import httpx
import trafilatura
import zstandard

from . import almacen, descubrir, fechas
from .config import Fuente

log = logging.getLogger("churnalismo")

# Nos identificamos y respetamos robots.txt (D12). El prefijo de navegador es porque Prensa
# Ibérica filtra cualquier user-agent que no lo lleve, aunque su robots.txt nos permite leer.
ROBOT = "churnalismo"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/130 Safari/537.36 churnalismo/0.1 (+mailto:contacto@alejandroborrego.dev)")
PAUSA = 2.0  # segundos entre peticiones al mismo medio
MAX_NUEVAS = 100  # por fuente y pasada; la primera pasada de un medio puede traer miles
BLOQUEO = (403, 429)
MAX_BLOQUEOS = 3  # seguidos: la fuente se deja hasta la pasada siguiente
MIN_PALABRAS = 80

# Algunos servidores de la administración no envían el certificado intermedio de la FNMT: se añade
# a las raíces de siempre, sin dejar de verificar.
_tls = ssl.create_default_context(cafile=certifi.where())
_tls.load_verify_locations(Path(__file__).with_name("intermedios.pem"))
_cliente = httpx.Client(headers={"User-Agent": UA, "From": "contacto@alejandroborrego.dev"}, timeout=20,
                        follow_redirects=True, verify=_tls)
_robots: dict[str, RobotFileParser | None] = {}
# Un ZstdCompressor no se puede compartir entre hilos: compartido, el proceso muere con SIGSEGV.
_local = threading.local()


def _get(url: str) -> httpx.Response:
    r = _cliente.get(url)
    time.sleep(PAUSA)
    return r


def _robots_de(url: str) -> RobotFileParser | None:
    p = urlsplit(url)
    host = f"{p.scheme}://{p.netloc}"
    if host not in _robots:
        rp = RobotFileParser()
        try:
            r = _cliente.get(host + "/robots.txt")
            rp.parse(r.text.splitlines() if r.status_code == 200 else [])
            _robots[host] = rp
        except httpx.HTTPError:
            _robots[host] = None
    return _robots[host]


def permitido(url: str) -> bool:
    rp = _robots_de(url)
    return rp is None or rp.can_fetch(ROBOT, url)


def _sitemaps_de_noticias(portada: str) -> list[str]:
    rp = _robots_de(portada)
    mapas = (rp.site_maps() or []) if rp else []
    return [m for m in mapas if re.search(r"news|noticias|google", m, re.I)][:3]


def descubrir_fuente(f: Fuente) -> list[str]:
    urls: list[str] = []
    for feed in f.rss:
        urls += descubrir.de_feed(_get(feed).text)
    for listado in f.listados:
        urls += descubrir.de_listado(_get(listado).text, listado, f.dominio, f.patron)
    if f.clase == "medio" and f.portada:
        r = _get(f.portada)
        if r.status_code in BLOQUEO:
            raise RuntimeError(f"portada http {r.status_code}")
        urls += descubrir.de_listado(r.text, str(r.url), f.dominio, f.patron)
        if not f.rss:
            for feed in descubrir.feeds_de_portada(r.text, str(r.url))[:5]:
                urls += descubrir.de_feed(_get(feed).text)
        for mapa in _sitemaps_de_noticias(f.portada):
            locs = descubrir.de_sitemap(_get(mapa).content)
            # Un índice de sitemaps lista otros sitemaps: se baja solo el primero (el más reciente).
            if locs and locs[0].endswith(".xml"):
                locs = descubrir.de_sitemap(_get(locs[0]).content)
            urls += [descubrir.normalizar(u) for u in locs]
    urls = [u for u in dict.fromkeys(urls) if descubrir.del_dominio(u, f.dominio)]
    if not urls:
        # Los antibots a veces responden 200 con una página de bloqueo de pocos KB.
        raise RuntimeError("ninguna URL descubierta (¿página de bloqueo?)")
    if f.excluir:
        urls = [u for u in urls if not re.search(f.excluir, u)]
    return urls


def _guardar_html(dir_datos: Path, url: str, contenido: bytes) -> str:
    sha = hashlib.sha1(url.encode()).hexdigest()
    rel = Path(datetime.now(timezone.utc).strftime("%Y/%m/%d")) / f"{sha}.html.zst"
    destino = dir_datos / "html" / rel
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not hasattr(_local, "zstd"):
        _local.zstd = zstandard.ZstdCompressor(level=10)
    destino.write_bytes(_local.zstd.compress(contenido))
    return str(rel)


def bajar(f: Fuente, url: str, dir_datos: Path) -> dict:
    p = {"url": url, "fuente": f.id, "clase": f.clase, "grupo": f.grupo, "titulo": None, "autor": None,
         "fecha_pub": None, "publicada": None, "http": None, "palabras": None, "texto": None, "html": None,
         "error": None}
    if not permitido(url):
        p["error"] = "robots.txt"
        return p
    try:
        r = _get(url)
    except httpx.HTTPError as e:
        p["error"] = f"red: {type(e).__name__}"
        return p
    p["http"] = r.status_code
    if r.status_code != 200:
        p["error"] = f"http {r.status_code}"
        return p
    if "html" not in r.headers.get("content-type", "html"):
        p["error"] = f"no es html: {r.headers['content-type'][:80]}"
        return p
    p["html"] = _guardar_html(dir_datos, url, r.content)
    p["publicada"] = fechas.plausible(fechas.publicada(r.text), datetime.now(timezone.utc))
    try:
        meta = trafilatura.extract(r.text, output_format="json", with_metadata=True, url=url)
        datos = json.loads(meta) if meta else {}
    except Exception as e:  # se guarda con su error: si no, vuelve a salir pendiente en cada pasada
        p["error"] = f"extracción: {type(e).__name__}"
        return p
    texto = datos.get("text") or ""
    p.update(titulo=datos.get("title"), autor=datos.get("author"), fecha_pub=datos.get("date"),
             palabras=len(texto.split()))
    if p["palabras"] < MIN_PALABRAS:
        p["error"] = "texto corto"
    else:
        p["texto"] = texto
    return p


def pasada_fuente(f: Fuente, dir_datos: Path) -> None:
    inicio = datetime.now(timezone.utc)
    con = almacen.conectar()
    descubiertas, nuevas, guardadas, error = 0, [], 0, None
    try:
        urls = descubrir_fuente(f)
        descubiertas = len(urls)
        nuevas = almacen.pendientes(con, urls)[:MAX_NUEVAS]
        bloqueos = 0
        for url in nuevas:
            p = bajar(f, url, dir_datos)
            almacen.guardar(con, p)
            guardadas += p["texto"] is not None
            # Un medio que empieza a rechazarnos no se fuerza: se vuelve en la pasada siguiente.
            bloqueos = bloqueos + 1 if p["http"] in BLOQUEO else 0
            if bloqueos >= MAX_BLOQUEOS:
                error = f"bloqueo http {p['http']}: se deja para la pasada siguiente"
                break
    except Exception as e:  # una fuente rota no para a las demás
        error = f"{type(e).__name__}: {e}"[:500]
        log.warning("%s: %s", f.id, error)
    almacen.registrar_pasada(con, f.id, inicio, descubiertas, len(nuevas), guardadas, error)
    log.info("%s: %d descubiertas, %d nuevas, %d guardadas", f.id, descubiertas, len(nuevas), guardadas)
    con.close()


def pasada(fuentes: list[Fuente], hilos: int = 12) -> None:
    dir_datos = Path(os.environ.get("CHURN_DATOS", "data"))
    # Cada fuente va en su hilo y pide en serie: nunca hay dos peticiones a la vez a la misma fuente.
    # Los emisores que solo llegan por correo no tienen nada que rastrear.
    web = [f for f in fuentes if f.portada or f.rss or f.listados]
    with ThreadPoolExecutor(hilos) as ex:
        list(ex.map(lambda f: pasada_fuente(f, dir_datos), web))
