import os

import psycopg
import pytest

# Base de prueba: `.claude/code/run.sh test` levanta un PostgreSQL desechable en este puerto.
URL = os.environ.get("CHURN_TEST_DATABASE_URL", "postgresql://churn:churn@localhost:55432/churn")


@pytest.fixture
def con():
    try:
        c = psycopg.connect(URL, autocommit=True, connect_timeout=2)
    except psycopg.OperationalError:
        pytest.skip("sin base de prueba (CHURN_TEST_DATABASE_URL)")
    from churnalismo import almacen

    c.execute("DROP TABLE IF EXISTS piezas, pasadas")
    almacen.crear_esquema(c)
    yield c
    c.close()
