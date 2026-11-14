"""El listón del prerregistro (docs/plano.md, «Cómo se sabe que funciona») sobre una muestra.

Una pieza cuenta si comparte la mitad o más de su texto, con un mínimo de 80 palabras, con una
nota (contención sobre la nota) o con una pieza de un medio de otro grupo (contención sobre la
más corta de las dos; cuentan las dos). La sindicación dentro del grupo no cuenta (D8).
"""

import re
import zlib
from array import array
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from .comparar import TAM, shingles

MITAD = 0.5
MIN_COMPARTIDOS = 80 - TAM + 1  # 80 palabras seguidas son 76 shingles de 5
AGENCIAS = {"Europa Press"}  # intermediarios, no medios que copian: se desglosan aparte

# Para no comparar todo con todo, los candidatos salen de 1 de cada MUESTREO shingles (los de
# hash múltiplo de MUESTREO). Con 76 compartidos se esperan 19 en la muestra; pedir 5 deja
# fuera una pareja real con probabilidad ~1e-5. Luego se cuenta con todos los shingles.
MUESTREO = 4
MIN_MUESTRAS = 5
# Un shingle que está en más documentos que esto es texto fijo de plantilla, no copia.
MAX_FRECUENCIA = 300


@dataclass
class Doc:
    id: int
    fuente: str
    grupo: str
    clase: str  # "medio" o "nota"
    titulo: str | None
    texto: str
    publicada: datetime | None = None  # con hora (#8); None si el HTML no la trae


@dataclass
class Coincidencia:
    a: Doc  # la nota, o la primera pieza de la pareja
    b: Doc
    contencion: float
    compartidos: int


@dataclass
class Resultado:
    total: int = 0
    implicadas: set[int] = field(default_factory=set)
    con_notas: list[Coincidencia] = field(default_factory=list)
    entre_medios: list[Coincidencia] = field(default_factory=list)
    por_fuente: dict[str, tuple[int, int]] = field(default_factory=dict)  # fuente: (implicadas, total)

    @property
    def porcentaje(self) -> float:
        return 100 * len(self.implicadas) / self.total if self.total else 0.0


def decision(porcentaje: float) -> str:
    if porcentaje >= 10:
        return "sigue como está"
    if porcentaje >= 3:
        return "sigue, con las notas como prioridad del H1"
    return "se replantea: el ranking no tendría material"


def _hashes(texto: str) -> array:
    return array("I", sorted(zlib.crc32(s.encode()) for s in shingles(texto)))


def analizar(docs: list[Doc]) -> Resultado:
    hashes = [_hashes(d.texto) for d in docs]
    indice: dict[int, list[int]] = defaultdict(list)
    for i, hs in enumerate(hashes):
        for h in hs:
            if h % MUESTREO == 0:
                indice[h].append(i)

    r = Resultado(total=sum(d.clase == "medio" for d in docs))
    for i, hs in enumerate(hashes):
        candidatos: Counter[int] = Counter()
        for h in hs:
            if h % MUESTREO == 0 and len(indice[h]) <= MAX_FRECUENCIA:
                candidatos.update(j for j in indice[h] if j > i)
        propios = set(hs) if candidatos else set()
        for j, n in candidatos.items():
            if n < MIN_MUESTRAS:
                continue
            a, b = docs[i], docs[j]
            if a.clase == "nota" and b.clase == "nota":
                continue
            compartidos = len(propios.intersection(hashes[j]))
            if compartidos < MIN_COMPARTIDOS:
                continue
            if "nota" in (a.clase, b.clase):
                n_, p_ = (i, j) if a.clase == "nota" else (j, i)
                c = compartidos / len(hashes[n_]) if hashes[n_] else 0.0
                if c >= MITAD:
                    r.con_notas.append(Coincidencia(docs[n_], docs[p_], c, compartidos))
                    r.implicadas.add(docs[p_].id)
            elif a.grupo != b.grupo:
                c = compartidos / min(len(hs), len(hashes[j]))
                if c >= MITAD:
                    r.entre_medios.append(Coincidencia(a, b, c, compartidos))
                    r.implicadas |= {a.id, b.id}

    totales = Counter(d.fuente for d in docs if d.clase == "medio")
    implicadas = Counter(d.fuente for d in docs if d.id in r.implicadas)
    r.por_fuente = {f: (implicadas[f], t) for f, t in totales.items()}
    return r


# #8: quién copia a quién entre medios.
# La hora de publicación que ponen los medios no es exacta al minuto (actualizaciones, zonas mal
# puestas); por debajo de este margen no se da dirección.
MARGEN = timedelta(minutes=30)
# Firma de agencia al principio o al final del texto: el origen es la agencia, no el otro medio.
_FIRMA_AGENCIA = re.compile(r"\b(EFE|Europa Press|Servimedia|Colpisa|Agencias)\b")


def firma_agencia(texto: str) -> bool:
    return bool(_FIRMA_AGENCIA.search(texto[:300]) or _FIRMA_AGENCIA.search(texto[-300:]))


@dataclass
class Origenes:
    copia: Counter = field(default_factory=Counter)  # fuente: piezas publicadas después de otro medio
    copiada: Counter = field(default_factory=Counter)  # fuente: piezas suyas que otro publicó después
    sin_direccion: Counter = field(default_factory=Counter)  # fuente: parejas sin hora fiable
    comun: Counter = field(default_factory=Counter)  # fuente: piezas en un texto de 3 o más grupos
    agencia: Counter = field(default_factory=Counter)  # fuente: piezas con origen en una agencia
    de_notas: Counter = field(default_factory=Counter)  # fuente: piezas que salen de una nota
    dirigidas: list[tuple[Doc, Doc]] = field(default_factory=list)  # (origen, copia)


def origenes(r: Resultado) -> Origenes:
    """Separa las coincidencias entre medios en: con dirección (dos grupos y una hora clara),
    sin dirección, origen común (el mismo texto en 3 o más grupos) y agencia (está la agencia o
    su firma). Con las notas siempre hay dirección: la nota es el origen."""
    o = Origenes()
    for pid, fuente in {c.b.id: c.b.fuente for c in r.con_notas}.items():
        o.de_notas[fuente] += 1

    padre: dict[int, int] = {}

    def raiz(x: int) -> int:
        padre.setdefault(x, x)
        while padre[x] != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x

    docs: dict[int, Doc] = {}
    for c in r.entre_medios:
        docs[c.a.id], docs[c.b.id] = c.a, c.b
        padre[raiz(c.a.id)] = raiz(c.b.id)
    componentes: dict[int, list[Doc]] = defaultdict(list)
    for i, d in docs.items():
        componentes[raiz(i)].append(d)
    tipo = {}
    for k, ds in componentes.items():
        if any(d.grupo in AGENCIAS or firma_agencia(d.texto) for d in ds):
            tipo[k] = "agencia"
        elif len({d.grupo for d in ds}) >= 3:
            tipo[k] = "comun"
        else:
            tipo[k] = "pareja"
        if tipo[k] != "pareja":
            for d in ds:
                if d.grupo not in AGENCIAS:
                    getattr(o, tipo[k])[d.fuente] += 1

    copias, copiadas, sin = set(), set(), set()
    for c in r.entre_medios:
        if tipo[raiz(c.a.id)] != "pareja":
            continue
        a, b = c.a, c.b
        if a.publicada and b.publicada and abs(a.publicada - b.publicada) >= MARGEN:
            origen, copia = (a, b) if a.publicada < b.publicada else (b, a)
            copias.add(copia.id)
            copiadas.add(origen.id)
            o.dirigidas.append((origen, copia))
        else:
            sin |= {a.id, b.id}
    # Una pieza cuenta una vez aunque coincida con varias del otro grupo (su sindicación).
    for conjunto, contador in ((copias, o.copia), (copiadas, o.copiada), (sin - copias - copiadas, o.sin_direccion)):
        for i in conjunto:
            contador[docs[i].fuente] += 1
    return o
