"""API de cumplimiento de la LFT 2027 (ATT-2).

- ``GET /api/v1/legal/parameters``: parámetros por año (solo lectura).
- ``POST /api/v1/legal/review``: revisión semanal de la asistencia contra la ley.
"""

from datetime import date

from core.database import get_db
from fastapi import APIRouter, Depends, HTTPException
from models.legal_parameters import Legal_parameters
from pydantic import BaseModel, ConfigDict, Field
from services.legal_review import LegalParamsNotFoundError, LegalReviewService
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/api/v1/legal", tags=["legal"])


class LegalParametersResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    year: int
    max_weekly_minutes: int
    double_weekly_cap_minutes: int
    double_daily_cap_minutes: int
    double_max_days: int
    triple_weekly_cap_minutes: int
    max_daily_total_minutes: int
    daily_cap_day_minutes: int
    daily_cap_night_minutes: int
    daily_cap_mixed_minutes: int
    night_start: str
    night_end: str
    mixed_night_max_minutes: int
    source: str | None = None


class ReviewRequest(BaseModel):
    week_start: date = Field(
        description="Cualquier fecha de la semana; se revisa de lunes a domingo."
    )
    emp_nos: list[str] | None = Field(
        default=None, description="Números de empleado. Vacío = todos los activos."
    )


@router.get(
    "/parameters",
    response_model=list[LegalParametersResponse],
    summary="Parámetros legales por año",
    description="Jornada semanal máxima y topes de tiempo extra de la LFT, de 2027 a 2030.",
)
async def list_parameters(db: AsyncSession = Depends(get_db)):
    rows = await db.execute(select(Legal_parameters).order_by(Legal_parameters.year))
    return rows.scalars().all()


@router.post(
    "/review",
    summary="Revisión semanal contra la LFT",
    description=(
        "Calcula, por persona, horas ordinarias, dobles, triples, trabajo en día de descanso y "
        "domingos, con las alertas de la LFT. Usa las jornadas ya liquidadas. No guarda nada."
    ),
    responses={422: {"description": "No hay parámetros legales para el año de esa semana."}},
)
async def review(data: ReviewRequest, db: AsyncSession = Depends(get_db)):
    try:
        return await LegalReviewService(db).review(data.week_start, data.emp_nos)
    except LegalParamsNotFoundError as e:
        raise HTTPException(
            status_code=422,
            detail=(
                f"No hay parámetros legales para {e.year}. La reforma a la LFT aplica a partir "
                "de 2027."
            ),
        ) from e
