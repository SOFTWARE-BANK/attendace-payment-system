"""Carga inicial de los parámetros legales 2027 a 2030 (ATT-2, R1.3).

Son datos de referencia de la ley, no datos de ejemplo: se cargan también en producción.
Nunca sobrescriben un año que ya existe.
"""

import logging
import os

from core.database import db_manager
from models.legal_parameters import Legal_parameters
from sqlalchemy import select

from services.legal_review import _SOURCE, DEFAULT_PARAMETERS

logger = logging.getLogger(__name__)


async def ensure_default_parameters() -> int:
    """Crea los años que falten. Devuelve cuántos creó."""
    if "MGX_IGNORE_INIT_DB" in os.environ:
        return 0
    created = 0
    async with db_manager.async_session_maker() as session:
        existing = set((await session.execute(select(Legal_parameters.year))).scalars().all())
        for year, values in DEFAULT_PARAMETERS.items():
            if year in existing:
                continue
            session.add(Legal_parameters(**values, source=_SOURCE))
            created += 1
        await session.commit()
    if created:
        logger.info("Parámetros legales creados: %s años", created)
    return created
