"""Conexión a la base de datos (solo PostgreSQL, ATT-3).

El backend no crea ni modifica tablas: el esquema lo manejan las migraciones de Alembic
(``alembic upgrade head``). Al conectar se verifica que la base esté en la última migración.
"""

import asyncio
import logging
import time
from pathlib import Path

from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from core.config import settings, validate_database_url

logger = logging.getLogger(__name__)

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Base(DeclarativeBase):
    pass


class SchemaNotAtHeadError(RuntimeError):
    """La base no está en la última migración de Alembic."""


def _alembic_head() -> str | None:
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    return ScriptDirectory.from_config(config).get_current_head()


def _is_transaction_pooler_url(database_url: str) -> bool:
    """Los poolers en modo transacción (PgBouncer, Neon, Supabase) no conservan las
    sentencias preparadas de asyncpg; en ese caso se desactiva su caché."""
    lowered = database_url.lower()
    return "pooler" in lowered or "pgbouncer" in lowered


class DatabaseManager:
    def __init__(self):
        self.engine = None
        self.async_session_maker = None
        self._init_lock = asyncio.Lock()

    async def init_db(self) -> None:
        """Crea el motor y verifica que el esquema esté en ``head`` (R3.4)."""
        async with self._init_lock:
            if self.engine is not None:
                return
            database_url = validate_database_url(settings.database_url)  # R2.2, R2.3
            engine_kwargs = {
                "echo": settings.debug,
                "pool_pre_ping": True,
                "pool_size": 10,
                "max_overflow": 20,
                "pool_recycle": 3600,
                "pool_timeout": 30,
            }
            if _is_transaction_pooler_url(database_url):
                engine_kwargs["connect_args"] = {"statement_cache_size": 0}
            engine = create_async_engine(database_url, **engine_kwargs)
            try:
                await self._assert_schema_at_head(engine)
            except Exception:
                await engine.dispose()
                raise
            self.engine = engine
            self.async_session_maker = async_sessionmaker(
                engine, class_=AsyncSession, expire_on_commit=False
            )
            logger.info("Conexión a PostgreSQL lista; esquema en la última migración")

    @staticmethod
    async def _assert_schema_at_head(engine) -> None:
        """Compara la revisión de la base con la última migración sin ejecutar ``env.py``."""
        head = _alembic_head()
        async with engine.connect() as conn:
            current = await conn.run_sync(
                lambda sync_conn: MigrationContext.configure(sync_conn).get_current_revision()
            )
        if current != head:
            raise SchemaNotAtHeadError(
                f"La base de datos no está en la última migración (actual: {current or 'vacía'}, "
                f"última: {head}). Ejecuta `alembic upgrade head` en backend/ antes de arrancar."
            )

    async def close_db(self) -> None:
        if not self.engine:
            return
        try:
            await self.engine.dispose()
        except Exception as e:  # noqa: BLE001
            logger.warning("Error al cerrar el motor de base de datos: %s", e)
        finally:
            self.engine = None
            self.async_session_maker = None

    async def ensure_initialized(self) -> None:
        """Inicialización perezosa (si el arranque no la hizo). No crea tablas (R3.3)."""
        if self.async_session_maker is None:
            await self.init_db()


db_manager = DatabaseManager()


async def get_db() -> AsyncSession:
    """Dependencia de FastAPI: una sesión por petición."""
    start_time = time.time()
    if not db_manager.async_session_maker:
        await db_manager.ensure_initialized()
    async with db_manager.async_session_maker() as session:
        try:
            yield session
        finally:
            logger.debug("[DB_OP] Sesión cerrada tras %.4fs", time.time() - start_time)
