"""ATT-3, R5.2: la liquidación da lo mismo con el proceso en UTC o en hora de México.

Cada zona horaria corre en su propio proceso (``TZ`` se lee al iniciar Python) y contra su
propia base temporal.
"""

import json

import pytest

from tests import pg

_SCRIPT = """
import asyncio, json
from datetime import date
from sqlalchemy import select
from main import app
from core.database import db_manager
from models.employees import Employees
from models.daily_attendances import Daily_attendances
from routers.attendance import ImportLogsRequest, SettleRequest, import_logs, settle
from services.attendance_engine import to_naive

async def main():
    async with app.router.lifespan_context(app):
        async with db_manager.async_session_maker() as s:
            s.add(Employees(emp_no="Z001", name="Zona", department="Producción",
                            std_start="09:00", std_end="18:00", break_minutes=60,
                            grace_minutes=10, active=True))
            await s.commit()
        async with db_manager.async_session_maker() as s:
            await import_logs(ImportLogsRequest(records=[
                {"emp_no": "Z001", "event_time": "2027-01-05T08:55:00", "event_type": "IN"},
                {"emp_no": "Z001", "event_time": "2027-01-05T18:20:00", "event_type": "OUT"},
                {"emp_no": "Z001", "event_time": "2027-01-05T23:30:00", "event_type": "ACCESS"},
                # Bordes: no pertenecen al 5 de enero
                {"emp_no": "Z001", "event_time": "2027-01-04T23:50:00", "event_type": "ACCESS"},
                {"emp_no": "Z001", "event_time": "2027-01-06T00:10:00", "event_type": "ACCESS"},
            ]), db=s)
        async with db_manager.async_session_maker() as s:
            await settle(SettleRequest(work_date=date(2027, 1, 5)), db=s)
        async with db_manager.async_session_maker() as s:
            r = (await s.execute(select(Daily_attendances).where(
                Daily_attendances.work_date == date(2027, 1, 5)))).scalars().one()
            print(json.dumps({
                "check_in": to_naive(r.check_in).isoformat(),
                "check_out": to_naive(r.check_out).isoformat(),
                "work_minutes": r.work_minutes,
                "late_minutes": r.late_minutes,
                "overtime_minutes": r.overtime_minutes,
                "log_count": r.log_count,
            }))

asyncio.run(main())
"""


async def _liquidar_en(tz: str, make_database) -> dict:
    url = await make_database(f"tz_{tz.split('/')[-1].lower()}")
    result = pg.run_python(_SCRIPT, url, TZ=tz)
    assert result.returncode == 0, result.stderr[-3000:]
    return json.loads(result.stdout.strip().splitlines()[-1])


@pytest.mark.parametrize("tz", ["UTC", "America/Mexico_City", "Europe/Madrid"])
async def test_r5_2_misma_liquidacion_en_cualquier_zona_horaria(tz, make_database):
    r = await _liquidar_en(tz, make_database)
    # Las checadas son hora local del lector: deben conservarse tal cual.
    assert r["check_in"] == "2027-01-05T08:55:00"
    assert r["check_out"] == "2027-01-05T23:30:00"  # última checada del mismo día
    assert r["log_count"] == 3  # las checadas del 4 y del 6 no cuentan
    assert r["late_minutes"] == 0
    # 08:55 a 23:30 = 875 min, menos 60 de descanso; programado 9:00-18:00 menos 60 = 480
    assert r["work_minutes"] == 815
    assert r["overtime_minutes"] == 335


_SCRIPT_ESCRITURAS = """
import asyncio, json
from datetime import date, datetime
import httpx
from sqlalchemy import select
from main import app
from core.database import db_manager
from models.employees import Employees
from models.daily_attendances import Daily_attendances
from models.access_logs import Access_logs
from routers.attendance import (AdjustRequest, ImportLogsRequest, SettleRequest, adjust,
                                import_logs, settle)
from services.attendance_engine import to_naive

async def main():
    async with app.router.lifespan_context(app):
        async with db_manager.async_session_maker() as s:
            s.add(Employees(emp_no="Z001", name="Zona", department="Producción",
                            std_start="09:00", std_end="18:00", break_minutes=60,
                            grace_minutes=10, active=True))
            await s.commit()
        async with db_manager.async_session_maker() as s:
            await import_logs(ImportLogsRequest(records=[
                {"emp_no": "Z001", "event_time": "2027-01-05T09:40:00", "event_type": "IN"},
                {"emp_no": "Z001", "event_time": "2027-01-05T18:05:00", "event_type": "OUT"},
            ]), db=s)
        async with db_manager.async_session_maker() as s:
            await settle(SettleRequest(work_date=date(2027, 1, 5)), db=s)
        async with db_manager.async_session_maker() as s:
            r = (await s.execute(select(Daily_attendances))).scalars().one()
            await adjust(AdjustRequest(attendance_id=r.id, check_in=datetime(2027, 1, 5, 9, 30),
                                       actor_emp_no="RH01"), db=s)
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://t") as c:
            resp = await c.post("/api/v1/entities/access_logs", json={
                "emp_no": "Z001", "employee_name": "Zona", "event_time": "2027-01-05T07:15:00",
                "event_type": "ACCESS"})
            assert resp.status_code in (200, 201), resp.text
        async with db_manager.async_session_maker() as s:
            r = (await s.execute(select(Daily_attendances))).scalars().one()
            log = (await s.execute(select(Access_logs).where(
                Access_logs.event_type == "ACCESS"))).scalars().one()
            print(json.dumps({
                "ajuste_check_in": to_naive(r.check_in).isoformat(),
                "ajuste_late": r.late_minutes,
                "crud_event_time": to_naive(log.event_time).isoformat(),
            }))

asyncio.run(main())
"""


@pytest.mark.parametrize("tz", ["UTC", "America/Mexico_City", "Europe/Madrid"])
async def test_r5_2_escrituras_de_horas_no_dependen_de_la_zona_horaria(tz, make_database):
    """Ajuste manual de RH y alta por el CRUD genérico guardan la hora tal como se dio."""
    url = await make_database(f"tzw_{tz.split('/')[-1].lower()}")
    result = pg.run_python(_SCRIPT_ESCRITURAS, url, TZ=tz)
    assert result.returncode == 0, result.stderr[-3000:]
    r = json.loads(result.stdout.strip().splitlines()[-1])
    assert r["ajuste_check_in"] == "2027-01-05T09:30:00"
    assert r["ajuste_late"] == 20  # 09:30 contra 09:00 con 10 min de tolerancia
    assert r["crud_event_time"] == "2027-01-05T07:15:00"
