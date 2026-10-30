"""Fuentes: medios (fuentes/medios.yaml) y emisores de notas (fuentes/emisores.yaml)."""

from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

import yaml

RAIZ = Path(__file__).resolve().parents[2]


@dataclass
class Fuente:
    id: str
    nombre: str
    clase: str  # "medio" o "nota"
    grupo: str  # grupo editorial en los medios; tipo de emisor en las notas
    dominio: str
    portada: str | None = None
    rss: list[str] = field(default_factory=list)
    listados: list[str] = field(default_factory=list)
    patron: str | None = None
    excluir: str | None = None  # regex de URLs que no son de esta fuente
    remitentes: list[str] = field(default_factory=list)  # dominios de correo, además de `dominio`


def _dominio(url: str) -> str:
    host = urlsplit(url).hostname or ""
    return host.removeprefix("www.")


def cargar(dir_fuentes: Path | None = None) -> list[Fuente]:
    d = dir_fuentes or RAIZ / "fuentes"
    fuentes: list[Fuente] = []
    medios = yaml.safe_load((d / "medios.yaml").read_text())["medios"]
    for m in medios:
        portada = m["portada"]
        fuentes.append(
            Fuente(
                id=m["id"], nombre=m["nombre"], clase="medio", grupo=m["grupo"],
                dominio=m.get("dominio") or _dominio(portada), portada=portada,
                rss=m.get("rss") or [], listados=m.get("listados") or [], patron=m.get("patron"),
                excluir=m.get("excluir"),
            )
        )
    emisores_yaml = d / "emisores.yaml"
    if emisores_yaml.exists():
        for e in yaml.safe_load(emisores_yaml.read_text())["emisores"]:
            primera = (e.get("listados") or e.get("rss") or [""])[0]
            fuentes.append(
                Fuente(
                    id=e["id"], nombre=e["nombre"], clase="nota", grupo=e["tipo"],
                    dominio=e.get("dominio") or _dominio(primera),
                    rss=e.get("rss") or [], listados=e.get("listados") or [], patron=e.get("patron"),
                    remitentes=e.get("remitentes") or [],
                )
            )
    ids = [f.id for f in fuentes]
    repetidos = {i for i in ids if ids.count(i) > 1}
    if repetidos:
        raise ValueError(f"ids repetidos en fuentes: {sorted(repetidos)}")
    return fuentes
