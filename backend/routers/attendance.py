"""API de dominio de asistencia: ingesta de checadas, liquidación diaria, ajustes y tablero.

Desde ATT-2 ya no incluye aprobaciones, vacaciones, trabajo en fin de semana ni banco de horas
(fuera de alcance según el documento de requerimientos, §2.3). La revisión contra la LFT está en
``routers/legal.py``.
"""

import json
import logging
from datetime import date, datetime, timedelta
from typing import Any

from core.database import get_db
from fastapi import APIRouter, Depends, HTTPException
from models.access_logs import Access_logs
from models.daily_attendances import Daily_attendances
from models.employees import Employees
from pydantic import BaseModel
from services.attendance_engine import AttendanceEngine, as_utc, day_type_of, to_naive
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/attendance", tags=["attendance"])


# --------------------------------------------------------------- esquemas
class ImportLogsRequest(BaseModel):
    records: list[dict[str, Any]]
    terminal_id: str | None = "HIK-MAIN-01"
    device_name: str | None = "Lector Hikvision"
    source: str | None = "upload"


class SettleRequest(BaseModel):
    work_date: date
    emp_nos: list[str] | None = None


class AdjustRequest(BaseModel):
    attendance_id: int
    check_in: datetime | None = None
    check_out: datetime | None = None
    reason_code: str | None = None
    reason_note: str | None = None
    actor_emp_no: str


class PeriodRequest(BaseModel):
    period_start: date
    period_end: date


class SeedRequest(BaseModel):
    days: int = 14
    end_date: date | None = None  # último día a generar; por omisión, ayer


# ------------------------------------------------------- ingesta de checadas
@router.post("/import_logs", summary="Importar checadas de los lectores")
async def import_logs(data: ImportLogsRequest, db: AsyncSession = Depends(get_db)):
    """Recibe checadas en JSON y las guarda en access_logs (contrato de ingesta, ADR-0004)."""
    if not data.records:
        raise HTTPException(status_code=400, detail="No hay checadas para importar.")

    result = await db.execute(select(Employees))
    employees = result.scalars().all()
    by_emp_no = {e.emp_no: e for e in employees}
    by_terminal = {e.terminal_user_id: e for e in employees if e.terminal_user_id}

    inserted, skipped = 0, 0
    for row in data.records:
        emp_no = str(row.get("emp_no") or row.get("employeeNo") or "").strip()
        terminal_user = str(row.get("terminal_user_id") or row.get("userId") or "").strip()
        employee = by_emp_no.get(emp_no) or by_terminal.get(terminal_user)
        if employee is None:
            skipped += 1
            continue
        raw_time = row.get("event_time") or row.get("time") or row.get("eventTime")
        event_time = to_naive(raw_time if isinstance(raw_time, datetime) else str(raw_time or ""))
        if event_time is None:
            skipped += 1
            continue
        db.add(
            Access_logs(
                emp_no=employee.emp_no,
                employee_name=employee.name,
                terminal_id=str(row.get("terminal_id") or data.terminal_id),
                device_name=str(row.get("device_name") or data.device_name),
                event_time=as_utc(event_time),
                event_date=event_time.date(),
                event_type=str(row.get("event_type") or row.get("direction") or "ACCESS").upper(),
                auth_mode=str(row.get("auth_mode") or "face"),
                source=data.source or "upload",
                raw_payload=json.dumps(row, ensure_ascii=False, default=str),
            )
        )
        inserted += 1
    await db.commit()
    return {"inserted": inserted, "skipped": skipped, "message": f"{inserted} checadas importadas"}


# ------------------------------------------------- herramientas de demostración
# Pendiente B-07: limitarlas a ENVIRONMENT=dev.
@router.post("/reset_demo", summary="Borrar datos de demostración")
async def reset_demo(db: AsyncSession = Depends(get_db)):
    """Borra jornadas y checadas. Conserva empleados, motivos y parámetros legales."""
    removed: dict[str, int] = {}
    for label, model in (
        ("daily_attendances", Daily_attendances),
        ("access_logs", Access_logs),
    ):
        result = await db.execute(delete(model))
        removed[label] = int(result.rowcount or 0)
    await db.commit()
    return {"removed": removed, "message": "Datos de demostración borrados"}


_DEMO_PATTERNS = {
    # emp_no: (minutos de retardo, minutos de salida después de la hora)
    "E001": (0, 0),
    "E002": (2, 20),
    "E003": (-10, 45),
    "E004": (18, 95),
    "E005": (0, -35),
    "E006": (25, 60),
    "E007": (-5, 30),
    "E008": (12, 130),
}


@router.post("/seed_demo_logs", summary="Generar checadas de demostración")
async def seed_demo_logs(data: SeedRequest, db: AsyncSession = Depends(get_db)):
    """Genera checadas ficticias para ``days`` días que terminan en ``end_date``.

    No hace nada si ya hay checadas en ese rango.
    """
    end = data.end_date or (date.today() - timedelta(days=1))
    start = end - timedelta(days=data.days - 1)
    range_start = datetime.combine(start, datetime.min.time())
    range_end = datetime.combine(end + timedelta(days=1), datetime.min.time())
    existing = await db.execute(
        select(Access_logs)
        .where(Access_logs.event_time >= as_utc(range_start))
        .where(Access_logs.event_time < as_utc(range_end))
        .limit(1)
    )
    if existing.scalars().first() is not None:
        return {"inserted": 0, "message": "Ya hay checadas en ese periodo."}

    result = await db.execute(select(Employees))
    employees = [e for e in result.scalars().all() if e.active is not False]
    if not employees:
        raise HTTPException(status_code=400, detail="No hay empleados dados de alta.")

    inserted = 0
    for offset in range(data.days):
        work_date = start + timedelta(days=offset)
        dtype = day_type_of(work_date)
        for emp in employees:
            if dtype == "saturday" and emp.department != "Producción":
                continue  # solo Producción trabaja algunos sábados
            if dtype == "sunday":
                continue
            if dtype == "weekday" and emp.emp_no == "E005" and offset % 9 == 3:
                continue  # caso de falta
            late, extra = _DEMO_PATTERNS.get(emp.emp_no, (0, 0))
            base_h, base_m = (int(x) for x in (emp.std_start or "09:00").split(":"))
            end_h, end_m = (int(x) for x in (emp.std_end or "18:00").split(":"))
            jitter = (offset * 7 + len(emp.emp_no)) % 9
            midnight = datetime.combine(work_date, datetime.min.time())
            in_time = midnight.replace(hour=base_h, minute=base_m) + timedelta(
                minutes=late + jitter - 4
            )
            out_time = midnight.replace(hour=end_h, minute=end_m) + timedelta(
                minutes=extra + jitter * 3
            )
            if dtype == "saturday":
                in_time = midnight.replace(hour=9)
                out_time = midnight.replace(hour=14)

            events = [
                (in_time, "IN"),
                (in_time + timedelta(hours=3, minutes=10), "ACCESS"),
                (out_time, "OUT"),
            ]
            for event_time, event_type in events:
                db.add(
                    Access_logs(
                        emp_no=emp.emp_no,
                        employee_name=emp.name,
                        terminal_id="HIK-MAIN-01",
                        device_name="Lector Hikvision DS-K1T671 (demostración)",
                        event_time=as_utc(event_time),
                        event_date=event_time.date(),
                        event_type=event_type,
                        auth_mode="face",
                        source="demo",
                        raw_payload=json.dumps(
                            {"employeeNo": emp.terminal_user_id, "verifyMode": "face"},
                            ensure_ascii=False,
                        ),
                    )
                )
                inserted += 1
    await db.commit()
    return {
        "inserted": inserted,
        "period_start": start.isoformat(),
        "period_end": end.isoformat(),
        "message": f"{inserted} checadas de demostración generadas",
    }


# --------------------------------------------------------- liquidación
@router.post("/settle", summary="Liquidar un día")
async def settle(data: SettleRequest, db: AsyncSession = Depends(get_db)):
    """Obtiene entrada y salida de las checadas del día y calcula la jornada."""
    engine = AttendanceEngine(db)
    try:
        return await engine.settle_date(data.work_date, data.emp_nos)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:  # noqa: BLE001
        logger.error("Error al liquidar: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"No se pudo liquidar: {e}") from e


@router.post("/settle_range", summary="Liquidar un periodo")
async def settle_range(data: PeriodRequest, db: AsyncSession = Depends(get_db)):
    """Liquida cada día del periodo."""
    if data.period_end < data.period_start:
        raise HTTPException(status_code=400, detail="La fecha final es anterior a la inicial.")
    engine = AttendanceEngine(db)
    results, cursor = [], data.period_start
    try:
        while cursor <= data.period_end:
            results.append(await engine.settle_date(cursor))
            cursor += timedelta(days=1)
    except Exception as e:  # noqa: BLE001
        logger.error("Error al liquidar el periodo: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"No se pudo liquidar el periodo: {e}") from e
    return {
        "days": len(results),
        "created": sum(r["created"] for r in results),
        "updated": sum(r["updated"] for r in results),
        "locked_skipped": sum(r["locked_skipped"] for r in results),
        "details": results,
    }


@router.post("/adjust", summary="Ajustar una jornada")
async def adjust(data: AdjustRequest, db: AsyncSession = Depends(get_db)):
    """RH ajusta entrada, salida o motivo de una jornada y queda en el historial.

    Las checadas originales (access_logs) no cambian. Se reemplazará por aclaraciones (RH-03).
    """
    record = await db.get(Daily_attendances, data.attendance_id)
    if record is None:
        raise HTTPException(status_code=404, detail="No se encontró la jornada.")
    if record.locked:
        raise HTTPException(status_code=400, detail="La jornada está bloqueada.")

    engine = AttendanceEngine(db)
    before = {
        "check_in": record.check_in.isoformat() if record.check_in else None,
        "check_out": record.check_out.isoformat() if record.check_out else None,
        "reason_code": record.reason_code,
        "status": record.status,
    }
    if data.check_in is not None:
        record.check_in = to_naive(data.check_in)
    if data.check_out is not None:
        record.check_out = to_naive(data.check_out)
    if data.reason_code is not None:
        record.reason_code = data.reason_code
    if data.reason_note is not None:
        record.reason_note = data.reason_note

    result = await db.execute(select(Employees).where(Employees.emp_no == record.emp_no))
    employee = result.scalars().first()
    if employee is not None and record.check_in:
        metrics = engine.compute_metrics(
            employee,
            record.work_date,
            to_naive(record.check_in),
            to_naive(record.check_out),
            record.day_type or day_type_of(record.work_date),
        )
        for key, value in metrics.items():
            setattr(record, key, value)
        if record.status not in ("holiday_work", "business_trip"):
            record.status = engine.decide_status(metrics, record.day_type or "weekday", True)

    record.adjusted = True
    record.adjusted_by = data.actor_emp_no
    record.adjust_history = AttendanceEngine.append_history(
        record.adjust_history,
        {
            "at": datetime.now().isoformat(timespec="seconds"),
            "by": data.actor_emp_no,
            "before": before,
            "after": {
                "check_in": record.check_in.isoformat() if record.check_in else None,
                "check_out": record.check_out.isoformat() if record.check_out else None,
                "reason_code": record.reason_code,
                "status": record.status,
            },
        },
    )
    await db.commit()
    return {
        "attendance_id": record.id,
        "status": record.status,
        "work_minutes": record.work_minutes,
        "late_minutes": record.late_minutes,
        "overtime_minutes": record.overtime_minutes,
        "message": "Jornada ajustada (queda en el historial)",
    }


# ------------------------------------------------------------- tablero
@router.post("/dashboard", summary="Tablero de asistencia")
async def dashboard(data: PeriodRequest, db: AsyncSession = Depends(get_db)):
    """Resumen por departamento y empleado del periodo."""
    engine = AttendanceEngine(db)
    try:
        return await engine.dashboard(data.period_start, data.period_end)
    except Exception as e:  # noqa: BLE001
        logger.error("Error en el tablero: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"No se pudo calcular el tablero: {e}") from e
