"""Lo que enseña la web (#11): la ventana analizada, en un JSON sin textos.

Cada pieza implicada va a un solo origen, por este orden: sale de una nota recogida, comparte
texto de agencia, o comparte texto con otro grupo sin origen identificado (D15: entre medios no
se dice quién copia). Las piezas de la propia agencia cuentan como agencia. Así el reparto suma
las implicadas de `analizar`, que es de donde salen todas las cifras.
"""

from collections import defaultdict
from datetime import datetime, timezone

from .analizar import AGENCIAS, Doc, Resultado, analizar, compartidas
from .config import Fuente

ORIGENES = ("nota", "agencia", "sin_identificar")


def origen_por_pieza(r: Resultado) -> dict[int, str]:
    origen = {i: "agencia" if agencia or d.grupo in AGENCIAS else "sin_identificar"
              for i, (d, agencia) in compartidas(r).items()}
    origen.update({c.b.id: "nota" for c in r.con_notas})
    return origen


def _cuenta(piezas_por_otro: dict[str, set[int]], fuentes: dict[str, Fuente]) -> list[dict]:
    filas = [{"id": f, "nombre": fuentes[f].nombre if f in fuentes else f, "piezas": len(ids)}
             for f, ids in piezas_por_otro.items()]
    return sorted(filas, key=lambda x: (-x["piezas"], x["nombre"]))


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
    }
