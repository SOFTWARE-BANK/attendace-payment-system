from datetime import datetime

from core.database import Base
from core.types import UTCDateTime
from sqlalchemy import Column, Integer, String


class Legal_parameters(Base):  # noqa: N801 (convención de nombres de los modelos existentes)
    """Parámetros de la LFT por año (ATT-2, R1). Una fila por año."""

    __tablename__ = "legal_parameters"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, nullable=False)
    year = Column(Integer, unique=True, index=True, nullable=False)
    max_weekly_minutes = Column(Integer, nullable=False)
    double_weekly_cap_minutes = Column(Integer, nullable=False)
    double_daily_cap_minutes = Column(Integer, nullable=False)
    double_max_days = Column(Integer, nullable=False)
    triple_weekly_cap_minutes = Column(Integer, nullable=False)
    max_daily_total_minutes = Column(Integer, nullable=False)
    daily_cap_day_minutes = Column(Integer, nullable=False)
    daily_cap_night_minutes = Column(Integer, nullable=False)
    daily_cap_mixed_minutes = Column(Integer, nullable=False)
    night_start = Column(String, nullable=False)
    night_end = Column(String, nullable=False)
    mixed_night_max_minutes = Column(Integer, nullable=False)
    source = Column(String, nullable=True)
    created_at = Column(UTCDateTime, default=datetime.now)
    updated_at = Column(UTCDateTime, default=datetime.now, onupdate=datetime.now)
