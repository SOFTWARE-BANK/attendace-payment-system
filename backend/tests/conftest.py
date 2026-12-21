"""Configuración común de pruebas (ATT-3, R4).

- Las pruebas de integración corren contra una base PostgreSQL temporal
  ``timeledger_test_<aleatorio>`` en el servidor de ``TEST_DATABASE_URL``. Se crea con
  ``alembic upgrade head`` y se borra al terminar.
- Las pruebas unitarias (funciones puras) no piden el fixture y corren sin servidor.
- ``DATABASE_URL`` se fija hacia la base temporal **antes** de importar la aplicación, para
  que nada toque la base de desarrollo.
"""

import os
import sys
from pathlib import Path

import pytest
import pytest_asyncio
from dotenv import dotenv_values
from sqlalchemy.engine import make_url

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from tests import pg  # noqa: E402

# Valores de backend/.env del desarrollador, sin pisar lo que ya venga del entorno.
_local_env = dotenv_values(BACKEND_DIR / ".env")
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL") or _local_env.get("TEST_DATABASE_URL")
_dev_url = os.environ.get("DATABASE_URL") or _local_env.get("DATABASE_URL")
DEV_DATABASE = make_url(_dev_url).database if _dev_url else None

SESSION_DB = pg.new_test_db_name()
if TEST_DATABASE_URL:
    os.environ["DATABASE_URL"] = pg.url_for(TEST_DATABASE_URL, SESSION_DB)
else:
    # Sin servidor de pruebas: nada se conecta al importar; el fixture fallará con un mensaje.
    os.environ["DATABASE_URL"] = "postgresql+asyncpg://sin-servidor-de-pruebas/invalida"
os.environ["ENVIRONMENT"] = "test"
os.environ.setdefault("JWT_SECRET_KEY", "clave-solo-para-pruebas")
os.environ["MGX_IGNORE_INIT_DATA"] = "1"  # sin datos de ejemplo: cada prueba crea los suyos
os.environ["MGX_IGNORE_INIT_ADMIN"] = "1"


def _require_server() -> str:
    """R4.4: sin servidor de pruebas, falla con un mensaje claro (nunca se salta)."""
    if not TEST_DATABASE_URL:
        pytest.fail(
            "Falta TEST_DATABASE_URL: las pruebas de integración necesitan un PostgreSQL. "
            "Levanta `docker compose up -d db` y copia TEST_DATABASE_URL de "
            "backend/.env.example a backend/.env.",
            pytrace=False,
        )
    return TEST_DATABASE_URL


@pytest_asyncio.fixture(scope="session")
async def pg_database():
    """Base temporal de la sesión, migrada a ``head``. Devuelve su URL."""
    admin_url = _require_server()
    await pg.cleanup_orphans(admin_url, keep=set(), dev_database=DEV_DATABASE)  # R4.7
    await pg.create_database(admin_url, SESSION_DB, DEV_DATABASE)
    url = pg.url_for(admin_url, SESSION_DB)
    try:
        result = pg.run_alembic(url, "upgrade", "head")
        assert result.returncode == 0, f"alembic upgrade head falló:\n{result.stderr}"
        yield url
    finally:
        from core.database import db_manager

        await db_manager.close_db()
        await pg.drop_database(admin_url, SESSION_DB, DEV_DATABASE)


@pytest_asyncio.fixture(scope="session")
async def make_database(pg_database):
    """Fábrica de bases temporales extra (vacías o migradas); se borran al final."""
    admin_url = TEST_DATABASE_URL
    created: list[str] = []

    async def _make(tag: str, migrate: bool = True) -> str:
        name = pg.new_test_db_name(tag)
        await pg.create_database(admin_url, name, DEV_DATABASE)
        created.append(name)
        url = pg.url_for(admin_url, name)
        if migrate:
            result = pg.run_alembic(url, "upgrade", "head")
            assert result.returncode == 0, f"alembic upgrade head falló:\n{result.stderr}"
        return url

    yield _make
    for name in created:
        await pg.drop_database(admin_url, name, DEV_DATABASE)
