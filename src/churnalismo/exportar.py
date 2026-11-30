"""Lo que enseña la web (#11): la ventana analizada, en un JSON sin textos.

Cada pieza implicada va a un solo origen, por este orden: sale de una nota recogida, comparte
texto de agencia, o comparte texto con otro grupo sin origen identificado (D15: entre medios no
se dice quién copia). Las piezas de la propia agencia cuentan como agencia. Así el reparto suma
las implicadas de `analizar`, que es de donde salen todas las cifras.

Los ejemplos son los textos que salen en más grupos: de cada pieza solo el titular y el enlace.
"""

from collections import defaultdict
from datetime import datetime, timezone

from .analizar import AGENCIAS, Doc, Resultado, analizar, compartidas
from .config import Fuente

ORIGENES = ("nota", "agencia", "sin_identificar")


def origen_por_pieza(r: Resultado) -> dict[int, str]:
    origen = {i: "agencia" if agencia or d.grupo in AGENCIAS else "sin_identificar"
              for i, (d, agencia, _) in compartidas(r).items()}
    origen.update({c.b.id: "nota" for c in r.con_notas})
    return origen


def _cuenta(piezas_por_otro: dict[str, set[int]], fuentes: dict[str, Fuente]) -> list[dict]:
    filas = [{"id": f, "nombre": fuentes[f].nombre if f in fuentes else f, "piezas": len(ids)}
             for f, ids in piezas_por_otro.items()]
    return sorted(filas, key=lambda x: (-x["piezas"], x["nombre"]))


N_EJEMPLOS = 4
MAX_PIEZAS_EJEMPLO = 60


def _nombre(f: str, fuentes: dict[str, Fuente]) -> str:
    return fuentes[f].nombre if f in fuentes else f


def _titulo(t: str) -> str:
    """Sin la coletilla del sitio («… | El Norte de Castilla»): en un suplemento compartido
    nombra a otro diario (XLSemanal en La Voz de Galicia acaba en «| Hoy»)."""
    cuerpo, sep, sitio = t.rpartition(" | ")
    return cuerpo.strip() if sep and cuerpo.strip() and len(sitio) <= 40 else t


def _pieza(d: Doc, fuentes: dict[str, Fuente]) -> dict:
    return {"medio": d.fuente, "nombre": _nombre(d.fuente, fuentes), "titulo": _titulo(d.titulo), "url": d.url}


# Suplementos que un grupo reparte entre sus diarios y otros: comparten texto, pero como ejemplo
# de una pareja engañan (no son las noticias que la explican).
SUPLEMENTOS = ("/xlsemanal/", "/mujerhoy/")


def _suplemento(d: Doc) -> bool:
    return any(s in d.url for s in SUPLEMENTOS)


MIN_PAREJA = 10  # menos noticias compartidas que esto no es una relación entre dos medios


def parejas(r: Resultado, origen: dict[int, str], fuentes: dict[str, Fuente], minimo: int = MIN_PAREJA) -> list[dict]:
    """Qué dos medios publican el mismo texto, sin dirección (D15): cuántas noticias comparten,
    de qué origen y un ejemplo con el titular de cada uno. Las agencias no son medio: fuera."""
    lados: dict[tuple[str, str], dict[str, dict[int, str]]] = defaultdict(lambda: defaultdict(dict))
    ejemplo: dict[tuple[str, str], tuple[Doc, Doc, tuple[bool, float]]] = {}
    for c in r.entre_medios:
        if c.a.grupo in AGENCIAS or c.b.grupo in AGENCIAS:
            continue
        a, b = sorted((c.a, c.b), key=lambda d: d.fuente)
        clave = (a.fuente, b.fuente)
        for d in (a, b):
            lados[clave][d.fuente][d.id] = origen.get(d.id, "sin_identificar")
        if a.titulo and a.url and b.titulo and b.url:
            mejor = (not (_suplemento(a) or _suplemento(b)), c.contencion)
            if clave not in ejemplo or mejor > ejemplo[clave][2]:
                ejemplo[clave] = (a, b, mejor)
    filas = []
    for (fa, fb), lado in lados.items():
        # Se cuenta por el medio que menos piezas pone en la pareja: dos versiones de la misma
        # noticia en un medio no hacen dos noticias compartidas.
        menor = min(lado[fa], lado[fb], key=len)
        if len(menor) < minimo:
            continue
        ej = ejemplo.get((fa, fb))
        filas.append({
            "a": fa, "nombre_a": _nombre(fa, fuentes), "b": fb, "nombre_b": _nombre(fb, fuentes),
            "piezas": len(menor), **{o: sum(v == o for v in menor.values()) for o in ORIGENES},
            "ejemplo": {"a": _pieza(ej[0], fuentes), "b": _pieza(ej[1], fuentes)} if ej else None,
        })
    return sorted(filas, key=lambda f: (-f["piezas"], f["nombre_a"], f["nombre_b"]))


def comunicados(r: Resultado, fuentes: dict[str, Fuente]) -> list[dict]:
    """Por emisor: cuántos de sus comunicados salieron como noticia y en qué medios."""
    notas: dict[str, set[int]] = defaultdict(set)
    medios: dict[str, dict[str, set[int]]] = defaultdict(lambda: defaultdict(set))
    for c in r.con_notas:
        notas[c.a.fuente].add(c.a.id)
        medios[c.a.fuente][c.b.fuente].add(c.b.id)
    filas = [{"id": e, "nombre": _nombre(e, fuentes), "comunicados": len(notas[e]),
              "piezas": sum(len(ids) for ids in medios[e].values()), "medios": _cuenta(medios[e], fuentes)}
             for e in notas]
    return sorted(filas, key=lambda f: (-f["piezas"], f["nombre"]))


def ejemplos(r: Resultado, fuentes: dict[str, Fuente]) -> dict[str, list[dict]]:
    """Por origen, los textos que aparecen en más grupos distintos (y con titular y enlace)."""
    def una_por_medio(ds: list[Doc]) -> list[dict]:
        vistas: dict[str, Doc] = {}
        for d in sorted(ds, key=lambda d: d.id):
            if d.titulo and d.url:
                vistas.setdefault(d.fuente, d)
        return sorted((_pieza(d, fuentes) for d in vistas.values()), key=lambda p: p["nombre"].lower())

    def mejores(grupos_de_piezas: list[tuple[dict, list[Doc]]], minimo: int = 2) -> list[dict]:
        filas = []
        for cabecera, ds in grupos_de_piezas:
            piezas = una_por_medio(ds)
            if len(piezas) >= minimo and len(ds) <= MAX_PIEZAS_EJEMPLO:
                filas.append({**cabecera, "grupos": len({d.grupo for d in ds}), "piezas": piezas})
        return sorted(filas, key=lambda f: (-f["grupos"], -len(f["piezas"])))[:N_EJEMPLOS]

    # Entre medios: una pieza y las que coinciden directamente con ella (no todo el componente,
    # que encadena textos distintos). Una por componente, la que llega a más grupos.
    de_nota = {c.b.id for c in r.con_notas}
    info = compartidas(r)
    vecinas: dict[int, list[Doc]] = defaultdict(list)
    for c in r.entre_medios:
        vecinas[c.a.id].append(c.b)
        vecinas[c.b.id].append(c.a)
    estrellas: dict[int, list[Doc]] = {}
    for i, vs in vecinas.items():
        d, _, comp = info[i]
        ds = [d, *vs]
        if any(x.id in de_nota for x in ds):
            continue
        if comp not in estrellas or len({x.grupo for x in ds}) > len({x.grupo for x in estrellas[comp]}):
            estrellas[comp] = ds
    agencia_de = {comp: agencia for _, agencia, comp in info.values()}
    limpios = estrellas

    notas: dict[int, tuple[Doc, list[Doc]]] = {}
    literal: dict[tuple[int, str], float] = {}  # (nota, url de la pieza): qué parte de la nota lleva
    for c in r.con_notas:
        notas.setdefault(c.a.id, (c.a, []))[1].append(c.b)
        if c.b.url:
            literal[c.a.id, c.b.url] = max(literal.get((c.a.id, c.b.url), 0.0), c.contencion)
    de_notas = mejores([({"emisor": _nombre(nt.fuente, fuentes), "titulo": nt.titulo, "url": nt.url, "_nota": nt.id}, ds)
                        for nt, ds in notas.values()], minimo=1)
    for f in de_notas:
        nota_id = f.pop("_nota")
        for p in f["piezas"]:
            p["literal"] = round(100 * literal[nota_id, p["url"]])
    return {
        "nota": de_notas,
        "agencia": mejores([({}, ds) for comp, ds in limpios.items() if agencia_de[comp]]),
        "sin_identificar": mejores([({}, ds) for comp, ds in limpios.items() if not agencia_de[comp]]),
    }


def exportar(docs: list[Doc], fuentes: list[Fuente], desde: str, hasta: str,
             generado: datetime | None = None) -> dict:
    r = analizar(docs)
    origen = origen_por_pieza(r)
    por_id = {f.id: f for f in fuentes}

    reparto: dict[str, dict[str, int]] = defaultdict(lambda: dict.fromkeys(ORIGENES, 0))
    fuente_de = {d.id: d.fuente for d in docs}
    for i, o in origen.items():
        reparto[fuente_de[i]][o] += 1

    # Con quién comparte texto cada medio (sin dirección) y de qué emisores son sus notas.
    comparte: dict[str, dict[str, set[int]]] = defaultdict(lambda: defaultdict(set))
    for c in r.entre_medios:
        comparte[c.a.fuente][c.b.fuente].add(c.a.id)
        comparte[c.b.fuente][c.a.fuente].add(c.b.id)
    emisores: dict[str, dict[str, set[int]]] = defaultdict(lambda: defaultdict(set))
    for c in r.con_notas:
        emisores[c.b.fuente][c.a.fuente].add(c.b.id)

    def fila(f: Fuente) -> dict:
        implicadas, total = r.por_fuente.get(f.id, (0, 0))
        return {"id": f.id, "nombre": f.nombre, "grupo": f.grupo, "total": total,
                "implicadas": implicadas, **reparto[f.id],
                "comparte_con": _cuenta(comparte[f.id], por_id),
                "emisores": _cuenta(emisores[f.id], por_id)}

    medios = [fila(f) for f in fuentes if f.clase == "medio" and f.grupo not in AGENCIAS]
    agencias = [fila(f) for f in fuentes if f.clase == "medio" and f.grupo in AGENCIAS]
    total_origen = dict.fromkeys(ORIGENES, 0)
    for o in origen.values():
        total_origen[o] += 1
    return {
        "desde": desde, "hasta": hasta,
        "generado": (generado or datetime.now(timezone.utc)).isoformat(timespec="seconds"),
        "total": r.total, "implicadas": len(r.implicadas), "porcentaje": round(r.porcentaje, 1),
        "origen": total_origen,
        "notas_recogidas": sum(d.clase == "nota" for d in docs),
        "emisores_con_notas": len({d.fuente for d in docs if d.clase == "nota"}),
        "medios": sorted(medios, key=lambda m: m["nombre"].lower()),
        "agencias": agencias,
        "ejemplos": ejemplos(r, por_id),
        "parejas": parejas(r, origen, por_id),
        "comunicados": comunicados(r, por_id),
    }
