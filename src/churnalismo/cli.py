"""churnalismo init | recoger | bucle [--cada SEG] | estado [--solo ID…]"""

import argparse
import logging
import time

from . import almacen, recoger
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
            time.sleep(max(0, a.cada - (time.monotonic() - inicio)))
    elif a.orden == "estado":
        with almacen.conectar() as con:
            filas = almacen.estado(con)
        print(f"{'fuente':22} {'clase':6} {'24h':>5} {'total':>6} {'fallos':>6}  último error")
        for fuente, clase, h24, total, fallos, err in filas:
            print(f"{fuente:22} {clase:6} {h24:>5} {total:>6} {fallos:>6}  {err or ''}")
        sin_piezas = {f.id for f in fuentes} - {fila[0] for fila in filas}
        if sin_piezas:
            print("\nsin ninguna pieza:", ", ".join(sorted(sin_piezas)))
