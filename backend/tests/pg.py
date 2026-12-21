"""Herramientas de pruebas para bases PostgreSQL temporales (ATT-3, R4).

Todas las bases que crean o borran estas funciones se llaman ``timeledger_test_<algo>``.
Cualquier otro nombre se rechaza antes de tocar el servidor (R4.2).
"""

from __future__ import annotations

import os
import subprocess
import sys
import uuid
from pathlib import Path

import asyncpg
from sqlalchemy.engine import make_url

BACKEND_DIR = Path(__file__).resolve().parent.parent
TEST_PREFIX = "timeledger_test_"


class TestDatabaseError(RuntimeError):
    """Configuración de la base de pruebas inválida o peligrosa."""


def assert_test_db_name(name: str, dev_database: str | None) -> None:
    """R4.2: solo bases con prefijo de pruebas y nunca la base de desarrollo."""
    if not name.startswith(TEST_PREFIX):
        raise TestDatabaseError(f"La base de pruebas debe empezar con '{TEST_PREFIX}': {name!r}")
    if dev_database and name == dev_database:
        raise TestDatabaseError(f"La base de pruebas no puede ser la de desarrollo: {name!r}")


def new_test_db_name(tag: str = "") -> str:
    suffix = f"{tag}_" if tag else ""
    return f"{TEST_PREFIX}{suffix}{uuid.uuid4().hex[:10]}"


def _admin_dsn(admin_url: str) -> str:
    """URL de SQLAlchemy (``postgresql+asyncpg://``) → DSN de asyncpg."""
    url = make_url(admin_url).set(drivername="postgresql")
    return url.render_as_string(hide_password=False)


def url_for(admin_url: str, database: str) -> str:
    """Misma conexión que ``admin_url`` pero hacia ``database``, con controlador async."""
    url = make_url(admin_url).set(drivername="postgresql+asyncpg", database=database)
    return url.render_as_string(hide_password=False)


async def create_database(admin_url: str, name: str, dev_database: str | None) -> None:
    assert_test_db_name(name, dev_database)
    conn = await asyncpg.connect(_admin_dsn(admin_url))
    try:
        await conn.execute(f'CREATE DATABASE "{name}"')
    finally:
        await conn.close()


async def drop_database(admin_url: str, name: str, dev_database: str | None) -> None:
    assert_test_db_name(name, dev_database)
    conn = await asyncpg.connect(_admin_dsn(admin_url))
    try:
        await conn.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')
    finally:
        await conn.close()


async def list_test_databases(admin_url: str, only_idle: bool = False) -> list[str]:
    """Bases ``timeledger_test_*``. Con ``only_idle``, solo las que no tienen conexiones."""
    conn = await asyncpg.connect(_admin_dsn(admin_url))
    try:
        rows = await conn.fetch("SELECT datname FROM pg_database")
        names = [r["datname"] for r in rows if r["datname"].startswith(TEST_PREFIX)]
        if only_idle:
            busy = {
                r["datname"]
                for r in await conn.fetch(
                    "SELECT DISTINCT datname FROM pg_stat_activity WHERE datname IS NOT NULL"
                )
            }
            names = [n for n in names if n not in busy]
        return names
    finally:
        await conn.close()


async def cleanup_orphans(admin_url: str, keep: set[str], dev_database: str | None) -> list[str]:
    """R4.7: borra bases de pruebas que quedaron de sesiones interrumpidas.

    Respeta las que tienen conexiones activas: pueden ser de otra sesión de pytest en curso.
    """
    removed = []
    for name in await list_test_databases(admin_url, only_idle=True):
        if name in keep:
            continue
        await drop_database(admin_url, name, dev_database)
        removed.append(name)
    return removed


def run_alembic(database_url: str, *args: str) -> subprocess.CompletedProcess:
    """R4.3 y R3.6: Alembic en un subproceso, con su propio event loop."""
    env = {**os.environ, "DATABASE_URL": database_url}
    return subprocess.run(
        [sys.executable, "-m", "alembic", *args],
        cwd=BACKEND_DIR,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )


def run_python(
    code: str, database_url: str, _drop: tuple[str, ...] = (), **extra_env: str
) -> subprocess.CompletedProcess:
    """Ejecuta ``code`` en un proceso nuevo del backend contra ``database_url``.

    ``_drop`` quita variables del entorno heredado (las banderas MGX_* cuentan con solo existir).
    """
    env = {k: v for k, v in os.environ.items() if k not in _drop}
    env.update({"DATABASE_URL": database_url, **extra_env})
    return subprocess.run(
        [sys.executable, "-c", code],
        cwd=BACKEND_DIR,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
