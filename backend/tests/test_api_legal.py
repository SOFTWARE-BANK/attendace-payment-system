"""Pruebas de integración de ATT-2: parámetros legales, revisión semanal y retiro de módulos.

Usan la aplicación real con una base PostgreSQL temporal migrada a ``head`` (ver conftest.py).
"""

from datetime import date

import httpx
import pytest
import pytest_asyncio
from core.database import db_manager
from main import app
from models.daily_attendances import Daily_attendances
from models.employees import Employees

H = 60


@pytest_asyncio.fixture
async def client(pg_database):
    async with app.router.lifespan_context(app):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
            yield c


async def seed(rows: list[dict]) -> None:
    async with db_manager.async_session_maker() as s:
        s.add(
            Employees(
                emp_no="T001",
                name="Persona de prueba",
                department="Producción",
                std_start="09:00",
                std_end="18:00",
                break_minutes=60,
                active=True,
            )
        )
        for r in rows:
            s.add(Daily_attendances(emp_no="T001", employee_name="Persona de prueba", **r))
        await s.commit()


async def clear() -> None:
    async with db_manager.async_session_maker() as s:
        for model in (Daily_attendances, Employees):
            for row in (await s.execute(model.__table__.select())).all():
                await s.execute(model.__table__.delete().where(model.__table__.c.id == row.id))
        await s.commit()


# ------------------------------------------------------------ R1.3 y R1.4
async def test_r1_3_y_r1_4_parametros_2027_a_2030_al_arrancar(client):
    resp = await client.get("/api/v1/legal/parameters")
    assert resp.status_code == 200
    rows = resp.json()
    assert [r["year"] for r in rows] == [2027, 2028, 2029, 2030]
    assert rows[0]["max_weekly_minutes"] == 46 * H
    assert rows[3]["double_weekly_cap_minutes"] == 12 * H


async def test_r1_3_no_sobrescribe_un_anio_existente(client):
    from models.legal_parameters import Legal_parameters
    from services.legal_parameters import ensure_default_parameters

    async with db_manager.async_session_maker() as s:
        row = (
            await s.execute(
                Legal_parameters.__table__.select().where(Legal_parameters.year == 2027)
            )
        ).first()
        await s.execute(
            Legal_parameters.__table__.update()
            .where(Legal_parameters.id == row.id)
            .values(max_weekly_minutes=45 * H)
        )
        await s.commit()
    await ensure_default_parameters()
    rows = (await client.get("/api/v1/legal/parameters")).json()
    assert rows[0]["max_weekly_minutes"] == 45 * H
    # se deja como estaba para las demás pruebas
    async with db_manager.async_session_maker() as s:
        await s.execute(
            Legal_parameters.__table__.update()
            .where(Legal_parameters.year == 2027)
            .values(max_weekly_minutes=46 * H)
        )
        await s.commit()


# ------------------------------------------------------------------ R3.1
async def test_r3_1_revision_semanal_desde_las_jornadas(client):
    await clear()
    # semana del lunes 4 de enero de 2027: lun 13 h, mar a vie 8 h
    dias = [(date(2027, 1, 4), 13 * H)] + [(date(2027, 1, d), 8 * H) for d in (5, 6, 7, 8)]
    await seed(
        [
            {"work_date": d, "day_type": "weekday", "work_minutes": w, "scheduled_minutes": 8 * H}
            for d, w in dias
        ]
    )
    # cualquier fecha de la semana sirve
    resp = await client.post("/api/v1/legal/review", json={"week_start": "2027-01-07"})
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["week_start"] == "2027-01-04"
    assert body["week_end"] == "2027-01-10"
    assert body["year"] == 2027
    emp = next(e for e in body["employees"] if e["emp_no"] == "T001")
    assert emp["shift_type"] == "diurna"
    assert emp["ordinary_minutes"] == 40 * H
    assert emp["double_minutes"] == 4 * H
    assert emp["triple_minutes"] == 1 * H
    assert "EXTRA_DIARIO_MAYOR_4H" in [a["code"] for a in emp["alerts"]]
    assert body["summary"]["employees_with_alerts"] == 1
    # R3.6: nada en dinero
    assert "amount" not in resp.text and "salary" not in resp.text


# ------------------------------------------------------------------ R5.1
async def test_r5_1_sin_parametros_del_anio_responde_422(client):
    resp = await client.post("/api/v1/legal/review", json={"week_start": "2026-12-14"})
    assert resp.status_code == 422
    assert "2026" in resp.json()["detail"]


# ------------------------------------------------------------------ R6.1
@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("post", "/api/v1/attendance/leave/apply"),
        ("post", "/api/v1/attendance/weekend/apply"),
        ("post", "/api/v1/attendance/approval/approve"),
        ("get", "/api/v1/attendance/overtime/balance"),
        ("get", "/api/v1/entities/approvals"),
        ("get", "/api/v1/entities/leave_balances"),
        ("get", "/api/v1/entities/leave_requests"),
        ("get", "/api/v1/entities/weekend_work_requests"),
        ("get", "/api/v1/entities/overtime_banks"),
    ],
)
async def test_r6_1_modulos_fuera_de_alcance_no_existen(client, method, path):
    resp = await getattr(client, method)(path)
    assert resp.status_code == 404


# ------------------------------------------------------------------ R6.2 / R6.3
async def test_r6_2_y_r6_3_la_liquidacion_sigue_y_cuenta_noche_desde_las_20(client):
    await clear()
    await seed([])
    logs = [
        {"emp_no": "T001", "event_time": "2027-01-05T14:00:00", "event_type": "IN"},
        {"emp_no": "T001", "event_time": "2027-01-05T22:00:00", "event_type": "OUT"},
    ]
    resp = await client.post("/api/v1/attendance/import_logs", json={"records": logs})
    assert resp.status_code == 200, resp.text
    resp = await client.post("/api/v1/attendance/settle", json={"work_date": "2027-01-05"})
    assert resp.status_code == 200, resp.text
    async with db_manager.async_session_maker() as s:
        row = (
            await s.execute(
                Daily_attendances.__table__.select().where(Daily_attendances.emp_no == "T001")
            )
        ).first()
    assert row.night_minutes == 2 * H  # 20:00 a 22:00
