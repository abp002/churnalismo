"""PostgreSQL: piezas recogidas (noticias y notas) y registro de pasadas."""

import os
from datetime import date, timedelta

import psycopg

ESQUEMA = """
CREATE TABLE IF NOT EXISTS piezas (
    id          bigserial PRIMARY KEY,
    url         text UNIQUE NOT NULL,
    fuente      text NOT NULL,
    clase       text NOT NULL,          -- medio | nota
    grupo       text NOT NULL,
    titulo      text,
    autor       text,
    fecha_pub   text,                   -- tal cual la extrae trafilatura
    recogida    timestamptz NOT NULL DEFAULT now(),
    http        int,
    palabras    int,
    texto       text,
    html        text,                   -- ruta relativa del HTML crudo comprimido
    intentos    int NOT NULL DEFAULT 1,
    error       text
);
CREATE INDEX IF NOT EXISTS piezas_fuente_recogida ON piezas (fuente, recogida);
CREATE INDEX IF NOT EXISTS piezas_clase_recogida ON piezas (clase, recogida);
-- #8: hora de publicación sacada del HTML (fecha_pub de trafilatura solo trae el día).
ALTER TABLE piezas ADD COLUMN IF NOT EXISTS publicada timestamptz;

CREATE TABLE IF NOT EXISTS pasadas (
    id           bigserial PRIMARY KEY,
    fuente       text NOT NULL,
    inicio       timestamptz NOT NULL,
    fin          timestamptz NOT NULL DEFAULT now(),
    descubiertas int NOT NULL,
    nuevas       int NOT NULL,
    guardadas    int NOT NULL,
    error        text
);
CREATE INDEX IF NOT EXISTS pasadas_fuente_inicio ON pasadas (fuente, inicio);
"""

MAX_INTENTOS = 3


def conectar() -> psycopg.Connection:
    return psycopg.connect(os.environ.get("DATABASE_URL", "postgresql://churn:churn@localhost:5432/churn"), autocommit=True)


def crear_esquema(con: psycopg.Connection) -> None:
    con.execute(ESQUEMA)


def pendientes(con: psycopg.Connection, urls: list[str]) -> list[str]:
    """Las URLs que no se han guardado aún o que fallaron menos de MAX_INTENTOS veces."""
    if not urls:
        return []
    hechas = {
        u for (u,) in con.execute(
            "SELECT url FROM piezas WHERE url = ANY(%s) AND (texto IS NOT NULL OR intentos >= %s)",
            (urls, MAX_INTENTOS),
        )
    }
    return [u for u in urls if u not in hechas]


def guardar(con: psycopg.Connection, p: dict) -> None:
    con.execute(
        """
        INSERT INTO piezas (url, fuente, clase, grupo, titulo, autor, fecha_pub, publicada, http, palabras, texto, html, error)
        VALUES (%(url)s, %(fuente)s, %(clase)s, %(grupo)s, %(titulo)s, %(autor)s, %(fecha_pub)s, %(publicada)s,
                %(http)s, %(palabras)s, %(texto)s, %(html)s, %(error)s)
        ON CONFLICT (url) DO UPDATE SET
            titulo = EXCLUDED.titulo, autor = EXCLUDED.autor, fecha_pub = EXCLUDED.fecha_pub, publicada = EXCLUDED.publicada,
            http = EXCLUDED.http, palabras = EXCLUDED.palabras, texto = EXCLUDED.texto,
            html = EXCLUDED.html, error = EXCLUDED.error, recogida = now(),
            intentos = piezas.intentos + 1
        WHERE piezas.texto IS NULL
        """,
        p,
    )


def registrar_pasada(con: psycopg.Connection, fuente: str, inicio, descubiertas: int, nuevas: int,
                     guardadas: int, error: str | None) -> None:
    con.execute(
        "INSERT INTO pasadas (fuente, inicio, descubiertas, nuevas, guardadas, error) VALUES (%s, %s, %s, %s, %s, %s)",
        (fuente, inicio, descubiertas, nuevas, guardadas, error),
    )


def estado(con: psycopg.Connection) -> list[tuple]:
    return con.execute(
        """
        SELECT p.fuente, p.clase,
               count(*) FILTER (WHERE p.texto IS NOT NULL AND p.recogida > now() - interval '24 hours') AS ult24h,
               count(*) FILTER (WHERE p.texto IS NOT NULL) AS total,
               count(*) FILTER (WHERE p.texto IS NULL) AS fallidas,
               (SELECT error FROM pasadas x WHERE x.fuente = p.fuente ORDER BY inicio DESC LIMIT 1) AS ult_error
        FROM piezas p GROUP BY p.fuente, p.clase ORDER BY p.clase, ult24h DESC
        """
    ).fetchall()


def muestra(con: psycopg.Connection, desde: str, hasta: str, margen_notas: int = 2) -> list[tuple]:
    """Piezas con texto publicadas entre desde y hasta (incluidos), y las notas desde unos días
    antes: una noticia puede salir de una nota de la víspera. Sin fecha, vale la de recogida."""
    return con.execute(
        """
        WITH p AS (
            SELECT id, fuente, grupo, clase, titulo, texto, nullif(publicada, 'epoch') AS publicada, url,
                   coalesce(left(fecha_pub, 10), recogida::date::text) AS dia
            FROM piezas WHERE texto IS NOT NULL
        )
        SELECT id, fuente, grupo, clase, titulo, texto, publicada, url FROM p
        WHERE dia <= %(hasta)s
          AND dia >= CASE WHEN clase = 'nota' THEN %(desde_notas)s ELSE %(desde)s END
        """,
        {"desde": desde, "hasta": hasta,
         "desde_notas": (date.fromisoformat(desde) - timedelta(days=margen_notas)).isoformat()},
    ).fetchall()


def sin_hora(con: psycopg.Connection, desde: str, limite: int = 5000) -> list[tuple]:
    """Piezas con HTML guardado y sin hora de publicación (para rellenarla, #8)."""
    return con.execute(
        "SELECT id, html, recogida FROM piezas WHERE html IS NOT NULL AND publicada IS NULL"
        " AND clase = 'medio' AND recogida >= %s ORDER BY id LIMIT %s",
        (desde, limite),
    ).fetchall()


def poner_hora(con: psycopg.Connection, horas: list[tuple]) -> None:
    """horas: (id, publicada o None). Sin hora se marca con la época para no volver a leerla."""
    with con.cursor() as cur:
        cur.executemany("UPDATE piezas SET publicada = coalesce(%s::timestamptz, 'epoch'::timestamptz) WHERE id = %s",
                        [(h, i) for i, h in horas])
