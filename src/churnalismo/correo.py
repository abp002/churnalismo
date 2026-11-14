"""Notas de prensa que llegan por correo a un buzón suscrito a las listas de las salas de prensa.

El buzón se lee por IMAP (CHURN_IMAP_HOST, CHURN_IMAP_USER, CHURN_IMAP_PASS). Cada correo sin
leer de un emisor declarado se guarda como una nota y se marca como leído; el correo crudo se
guarda como el HTML. De los demás remitentes solo queda el dominio.
"""

import email
import hashlib
import imaplib
import logging
import os
import re
from datetime import date, timedelta
from email.message import EmailMessage
from email.policy import default
from email.utils import parseaddr, parsedate_to_datetime
from pathlib import Path

import trafilatura
from lxml import html as lhtml

from . import almacen, descubrir
from .config import Fuente, cargar
from .recoger import MIN_PALABRAS, _guardar_html

log = logging.getLogger("churnalismo")

# Por el asunto: «verifica» a secas puede ser una nota («Hacienda verifica…»).
_CONFIRMAR = re.compile(r"confirm|suscrip|verifi\w* (tu|su) (correo|e-?mail|direcci|cuenta)", re.I)
_ENLACE = re.compile(r"https?://[^\s<>\"']+")
# Un buzón con atasco de correos sin leer frenaba el bucle entero (#6): solo los últimos días,
# y como mucho TOPE por vuelta.
DIAS = 2
TOPE = 200
_MESES = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def criterio(hoy: date) -> str:
    d = hoy - timedelta(days=DIAS)
    return f"(UNSEEN SINCE {d.day:02d}-{_MESES[d.month - 1]}-{d.year})"


def _dominio(remitente: str) -> str:
    return parseaddr(remitente)[1].rpartition("@")[2].lower()


def _emisor(dominio: str, emisores: list[Fuente]) -> Fuente | None:
    for f in emisores:
        if any(descubrir.del_dominio("http://" + dominio, d) for d in [f.dominio, *f.remitentes] if d):
            return f
    return None


def _texto(msg: EmailMessage) -> str:
    parte = msg.get_body(preferencelist=("plain", "html"))
    if parte is None:
        return ""
    contenido = parte.get_content()
    if parte.get_content_subtype() == "plain":
        return contenido
    # Los boletines suelen ir maquetados con tablas: si trafilatura no saca nada, el texto a pelo.
    texto = trafilatura.extract(contenido)
    if not texto:
        try:
            texto = lhtml.fromstring(contenido).text_content()
        except Exception:
            texto = ""
    return texto


def nota_de_correo(msg: EmailMessage, emisores: list[Fuente]) -> dict:
    dominio = _dominio(msg.get("From", ""))
    f = _emisor(dominio, emisores)
    msgid = (msg.get("Message-ID") or "").strip().strip("<>")
    if not msgid:
        msgid = hashlib.sha1(f"{msg.get('From')}|{msg.get('Subject')}|{msg.get('Date')}".encode()).hexdigest()
    try:
        fecha = parsedate_to_datetime(msg["Date"]).date().isoformat()
    except (TypeError, ValueError):
        fecha = None
    asunto = str(msg.get("Subject") or "")
    texto = _texto(msg)
    p = {"url": f"correo:{msgid}", "fuente": f.id if f else f"correo:{dominio}", "clase": "nota",
         "grupo": f.grupo if f else "correo", "titulo": asunto, "autor": parseaddr(msg.get("From", ""))[0] or None,
         "fecha_pub": fecha, "publicada": None, "http": None, "palabras": len(texto.split()), "texto": None, "html": None, "error": None}
    if f is None:
        # #7: el buzón también recibe publicidad y avisos de cuentas. De un remitente no declarado
        # solo queda el dominio, para ver en `estado` qué sala de prensa falta en emisores.yaml.
        p.update(titulo=None, autor=None, palabras=0, error="remitente desconocido")
    elif _CONFIRMAR.search(asunto):
        enlaces = _ENLACE.findall(texto)
        p["error"] = f"confirmación pendiente: {' '.join(enlaces[:3])}"[:500]
    elif p["palabras"] < MIN_PALABRAS:
        p["error"] = "texto corto"
    else:
        p["texto"] = texto
    return p


def pasada(dir_datos: Path) -> None:
    """Lee los correos sin leer del buzón y los guarda como notas."""
    emisores = [f for f in cargar() if f.clase == "nota"]
    con = almacen.conectar()
    imap = imaplib.IMAP4_SSL(os.environ.get("CHURN_IMAP_HOST", "imap.gmail.com"))
    try:
        imap.login(os.environ["CHURN_IMAP_USER"], os.environ["CHURN_IMAP_PASS"])
        imap.select("INBOX")
        _, ids = imap.search(None, criterio(date.today()))
        nuevos = ids[0].split()[:TOPE]
        guardadas = 0
        for i in nuevos:
            _, datos = imap.fetch(i, "(BODY.PEEK[])")
            crudo = datos[0][1]
            msg = email.message_from_bytes(crudo, policy=default)
            p = nota_de_correo(msg, emisores)
            if p["error"] != "remitente desconocido":
                p["html"] = _guardar_html(dir_datos, p["url"], crudo)
            almacen.guardar(con, p)
            imap.store(i, "+FLAGS", "\\Seen")
            guardadas += p["texto"] is not None
            if p["error"] and p["error"].startswith("confirmación"):
                log.warning("correo de %s: %s", p["fuente"], p["error"])
        log.info("correo: %d nuevos, %d notas", len(nuevos), guardadas)
    finally:
        imap.logout()
        con.close()
