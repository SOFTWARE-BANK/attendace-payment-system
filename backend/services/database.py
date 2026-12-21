import logging
import os
import time

from core.database import db_manager
from sqlalchemy import text

logger = logging.getLogger(__name__)


async def check_database_health() -> bool:
    """Check if database is healthy"""
    start_time = time.time()
    logger.debug("[DB_OP] Starting database health check")
    try:
        if not db_manager.async_session_maker:
            return False

        async with db_manager.async_session_maker() as session:
            await session.execute(text("SELECT 1"))
            logger.debug(f"[DB_OP] Database health check completed in {time.time() - start_time:.4f}s - healthy: True")
            return True
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        logger.debug(f"[DB_OP] Database health check failed in {time.time() - start_time:.4f}s - healthy: False")
        return False


async def initialize_database():
    """Conecta a PostgreSQL y verifica que el esquema esté en la última migración (ATT-3).

    No crea tablas: el esquema se crea con ``alembic upgrade head``. Con ``MGX_IGNORE_INIT_DB``
    el backend no se conecta al arrancar (y por lo tanto tampoco verifica).
    """
    if "MGX_IGNORE_INIT_DB" in os.environ:
        logger.info("MGX_IGNORE_INIT_DB: no se conecta a la base al arrancar")
        return
    start_time = time.time()
    try:
        await db_manager.init_db()
        logger.debug("[DB_OP] Base inicializada en %.4fs", time.time() - start_time)
    except Exception as e:
        logger.error("No se pudo inicializar la base de datos: %s", e)
        raise


async def close_database():
    """Close database connections"""
    start_time = time.time()
    logger.debug("[DB_OP] Starting database close")
    try:
        await db_manager.close_db()
        logger.info("Database connections closed")
        logger.debug(f"[DB_OP] Database close completed in {time.time() - start_time:.4f}s")
    except Exception as e:
        logger.error(f"Error closing database: {e}")
        logger.debug(f"[DB_OP] Database close failed in {time.time() - start_time:.4f}s")
