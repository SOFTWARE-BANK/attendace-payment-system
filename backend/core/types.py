"""Tipos de columna propios (ATT-3).

``UTCDateTime`` es una columna ``timestamptz`` que nunca recibe una hora sin zona: si llega
una (``datetime`` "naive"), se etiqueta como UTC antes de guardarla o compararla. Sin esto,
asyncpg interpreta esas horas en la zona horaria del proceso y una misma checada se guarda
distinta en un servidor en UTC que en uno con hora de México (R5.2, H-09).

El sistema trata la hora de las checadas como "hora de pared" del lector etiquetada como UTC
(ver ``services.attendance_engine.as_utc`` y ``to_naive``).
"""

from datetime import UTC, datetime

from sqlalchemy import DateTime
from sqlalchemy.types import TypeDecorator


class UTCDateTime(TypeDecorator):
    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if isinstance(value, datetime) and value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value
