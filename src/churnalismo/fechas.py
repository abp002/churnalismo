"""Hora de publicación de una pieza a partir de su HTML (#8).

trafilatura solo da el día; para saber qué medio publicó antes hace falta la hora. Todos los
medios de la v1 la ponen en `article:published_time` o en el `datePublished` del JSON-LD.
Si las dos dicen cosas distintas, manda el JSON-LD: Público pone en la meta la hora local
marcada como UTC.
"""

import re
from datetime import datetime, timedelta, timezone

_LD = re.compile(r'"datePublished"\s*:\s*"([^"]+)"')
_META = re.compile(
    r'<meta[^>]+(?:property|name|itemprop)=["\'](?:article:published_time|datePublished)["\'][^>]*>', re.I)
_CONTENT = re.compile(r'content=["\']([^"\']+)["\']', re.I)
_TIME = re.compile(r'<time[^>]*datetime=["\']([^"\']+)["\']', re.I)
# 2026-11-13T18:05:49+0100 → +01:00; fracciones de segundo fuera.
_ZONA_SIN_DOS_PUNTOS = re.compile(r"([+-]\d{2})(\d{2})$")


def parsear(valor: str) -> datetime | None:
    """Un ISO 8601 con hora y zona, en UTC. Sin hora o sin zona, no vale para ordenar."""
    v = valor.strip().replace("Z", "+00:00")
    v = re.sub(r"\.\d+", "", v)
    v = _ZONA_SIN_DOS_PUNTOS.sub(r"\1:\2", v)
    if "T" not in v and " " not in v:
        return None
    try:
        d = datetime.fromisoformat(v)
    except ValueError:
        return None
    if d.tzinfo is None:
        return None
    return d.astimezone(timezone.utc)


def publicada(html: str) -> datetime | None:
    candidatos = [m.group(1) for m in _LD.finditer(html)]
    for m in _META.finditer(html):
        if c := _CONTENT.search(m.group(0)):
            candidatos.append(c.group(1))
    candidatos += [m.group(1) for m in _TIME.finditer(html)][:1]
    for c in candidatos:
        if d := parsear(c):
            return d
    return None


def plausible(publicada: datetime | None, recogida: datetime) -> datetime | None:
    """Una hora de publicación posterior a la recogida (con 10 min de holgura) está mal puesta."""
    if publicada is None or publicada > recogida + timedelta(minutes=10):
        return None
    return publicada
