"""Entorno de Alembic (ATT-3).

- La conexión sale de ``DATABASE_URL`` (R3.2); ``alembic.ini`` no lleva URL.
- Siempre crea su propio event loop con ``asyncio.run`` (R3.6). Por eso se ejecuta desde la
  línea de comandos o en un subproceso, nunca dentro de un proceso que ya tiene un loop.
- Incluye todas las tablas de los modelos.
"""

import asyncio
import importlib
import pkgutil
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.ext.asyncio import create_async_engine

import models
from alembic import context
from core.config import settings, validate_database_url
from core.database import Base

for _, module_name, _ in pkgutil.iter_modules(models.__path__):
    importlib.import_module(f"{models.__name__}.{module_name}")

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

target_metadata = Base.metadata


def _configure(connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        compare_server_default=True,
    )


def run_migrations_offline() -> None:
    """``alembic upgrade head --sql``: genera el SQL sin conectarse."""
    context.configure(
        url=validate_database_url(settings.database_url),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    engine = create_async_engine(
        validate_database_url(settings.database_url), poolclass=pool.NullPool
    )
    try:
        async with engine.connect() as connection:
            await connection.run_sync(_configure)
            async with connection.begin():
                await connection.run_sync(lambda _: context.run_migrations())
    finally:
        await engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
