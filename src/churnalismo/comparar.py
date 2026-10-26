"""Comparación literal entre textos: shingles de palabras y contención."""

import re

TAM = 5
_PALABRA = re.compile(r"\w+")
# Citas entre comillas latinas, inglesas o tipográficas; el límite evita tragarse
# medio artículo cuando una comilla queda sin cerrar.
_CITA = re.compile(r"[«\"“][^»\"”]{0,600}[»\"”]")


def palabras(texto: str, sin_citas: bool = False) -> list[str]:
    if sin_citas:
        texto = _CITA.sub(" ", texto)
    return _PALABRA.findall(texto.lower())


def shingles(texto: str, sin_citas: bool = False, tam: int = TAM) -> set[str]:
    p = palabras(texto, sin_citas)
    return {" ".join(p[i : i + tam]) for i in range(len(p) - tam + 1)}


def contencion(nota: set[str], pieza: set[str]) -> float:
    """Qué parte de la nota aparece dentro de la pieza (0 a 1).

    No es simétrica a propósito: que la pieza añada texto propio no rebaja la copia.
    """
    if not nota:
        return 0.0
    return len(nota & pieza) / len(nota)


def contencion_menor(a: set[str], b: set[str]) -> float:
    """Contención sobre el más corto de los dos, para comparar dos piezas entre sí."""
    menor = min(len(a), len(b))
    if not menor:
        return 0.0
    return len(a & b) / menor
