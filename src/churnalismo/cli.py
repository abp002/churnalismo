"""churnalismo init | recoger | bucle [--cada SEG] | estado | analizar --desde --hasta | fechar --desde"""

import argparse
import logging
import os
import time
from pathlib import Path

from . import almacen, analizar, correo, recoger
from .config import cargar


def main() -> None:
    ap = argparse.ArgumentParser(prog="churnalismo")
    sub = ap.add_subparsers(dest="orden", required=True)
    sub.add_parser("init", help="crea las tablas")
    r = sub.add_parser("recoger", help="una pasada por todas las fuentes")
    r.add_argument("--solo", nargs="*", help="ids de fuente")
    b = sub.add_parser("bucle", help="pasadas sin fin")
    b.add_argument("--cada", type=int, default=1800, help="segundos entre el inicio de dos pasadas")
    sub.add_parser("estado", help="piezas por fuente")
    an = sub.add_parser("analizar", help="el listón del prerregistro sobre una muestra")
    an.add_argument("--desde", required=True, help="AAAA-MM-DD")
    an.add_argument("--hasta", required=True, help="AAAA-MM-DD, incluido")
    an.add_argument("--ejemplos", type=int, default=15)
    fe = sub.add_parser("fechar", help="rellena la hora de publicación desde el HTML guardado (#8)")
    fe.add_argument("--desde", required=True, help="AAAA-MM-DD, por fecha de recogida")
    a = ap.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    fuentes = cargar()

    if a.orden == "init":
        with almacen.conectar() as con:
            almacen.crear_esquema(con)
    elif a.orden == "recoger":
        recoger.pasada([f for f in fuentes if not a.solo or f.id in a.solo])
    elif a.orden == "bucle":
        with almacen.conectar() as con:
            almacen.crear_esquema(con)
        while True:
            inicio = time.monotonic()
            recoger.pasada(cargar())  # se relee por si cambian las fuentes
            if os.environ.get("CHURN_IMAP_USER"):
                try:
                    correo.pasada(Path(os.environ.get("CHURN_DATOS", "data")))
                except Exception as e:  # un buzón caído no para el rastreo
                    logging.warning("correo: %s: %s", type(e).__name__, e)
            time.sleep(max(0, a.cada - (time.monotonic() - inicio)))
    elif a.orden == "analizar":
        with almacen.conectar() as con:
            docs = [analizar.Doc(*fila) for fila in almacen.muestra(con, a.desde, a.hasta)]
        _informe(analizar.analizar(docs), a.ejemplos)
    elif a.orden == "fechar":
        _fechar(a.desde)
    elif a.orden == "estado":
        with almacen.conectar() as con:
            filas = almacen.estado(con)
        print(f"{'fuente':22} {'clase':6} {'24h':>5} {'total':>6} {'fallos':>6}  último error")
        for fuente, clase, h24, total, fallos, err in filas:
            print(f"{fuente:22} {clase:6} {h24:>5} {total:>6} {fallos:>6}  {err or ''}")
        sin_piezas = {f.id for f in fuentes} - {fila[0] for fila in filas}
        if sin_piezas:
            print("\nsin ninguna pieza:", ", ".join(sorted(sin_piezas)))


def _fechar(desde: str) -> None:
    import zstandard

    from . import fechas

    base = Path(os.environ.get("CHURN_DATOS", "data")) / "html"
    dz = zstandard.ZstdDecompressor()
    total = con_hora = 0
    with almacen.conectar() as con:
        almacen.crear_esquema(con)
        while filas := almacen.sin_hora(con, desde):
            horas = []
            for id_, rel, recogida in filas:
                try:
                    crudo = dz.decompressobj().decompress((base / rel).read_bytes())
                    h = fechas.plausible(fechas.publicada(crudo.decode("utf-8", "replace")), recogida)
                except (OSError, zstandard.ZstdError):
                    h = None
                horas.append((id_, h))
            almacen.poner_hora(con, horas)
            total += len(horas)
            con_hora += sum(h is not None for _, h in horas)
            logging.info("fechar: %d piezas, %d con hora", total, con_hora)


def _informe(r: analizar.Resultado, ejemplos: int) -> None:
    print(f"piezas: {r.total}  implicadas: {len(r.implicadas)} = {r.porcentaje:.1f} %")
    print(f"decisión: {analizar.decision(r.porcentaje)}\n")

    por_nota = {c.b.id for c in r.con_notas}
    con_agencia = {d.id for c in r.entre_medios for d in (c.a, c.b)
                   if {c.a.grupo, c.b.grupo} & analizar.AGENCIAS}
    sin_agencia = {d.id for c in r.entre_medios for d in (c.a, c.b)
                   if not {c.a.grupo, c.b.grupo} & analizar.AGENCIAS}
    print("desglose (una pieza puede estar en varios):")
    print(f"  con una nota:                   {len(por_nota):>6}  ({len(r.con_notas)} coincidencias)")
    print(f"  con la agencia:                 {len(con_agencia):>6}")
    print(f"  entre medios de distinto grupo: {len(sin_agencia):>6}")
    print(f"  solo por la agencia:            {len(r.implicadas - por_nota - sin_agencia):>6}\n")

    print(f"{'fuente':22} {'impl.':>6} {'total':>6}      %")
    for f, (i, t) in sorted(r.por_fuente.items(), key=lambda x: -x[1][0] / x[1][1]):
        print(f"{f:22} {i:>6} {t:>6} {100 * i / t:>6.1f}")

    def linea(c: analizar.Coincidencia) -> str:
        return f"  {c.contencion:.2f} {c.compartidos:>5}  {c.a.fuente} → {c.b.fuente}  |  {(c.b.titulo or '')[:70]}"

    print("\nnotas copiadas (por palabras compartidas):")
    for c in sorted(r.con_notas, key=lambda c: -c.compartidos)[:ejemplos]:
        print(linea(c))
    print("\nentre medios de distinto grupo:")
    for c in sorted(r.entre_medios, key=lambda c: -c.compartidos)[:ejemplos]:
        print(linea(c))

    o = analizar.origenes(r)
    print("\nde dónde sale (#8; piezas por medio, una pieza puede estar en varias columnas):")
    print(f"{'fuente':22} {'notas':>6} {'agencia':>7} {'común':>6} {'copia':>6} {'copiado':>7} {'sin dir.':>8}")
    fuentes = set(o.de_notas) | set(o.agencia) | set(o.comun) | set(o.copia) | set(o.copiada) | set(o.sin_direccion)
    for f in sorted(fuentes, key=lambda f: -(o.copia[f] + o.de_notas[f])):
        print(f"{f:22} {o.de_notas[f]:>6} {o.agencia[f]:>7} {o.comun[f]:>6} {o.copia[f]:>6} {o.copiada[f]:>7} "
              f"{o.sin_direccion[f]:>8}")
    print("\ncopias con dirección (origen → copia, minutos después):")
    for origen, copia in sorted(o.dirigidas, key=lambda p: p[1].publicada - p[0].publicada)[:ejemplos]:
        minutos = int((copia.publicada - origen.publicada).total_seconds() // 60)
        print(f"  {origen.fuente} → {copia.fuente} (+{minutos} min)  |  {(copia.titulo or '')[:70]}")
