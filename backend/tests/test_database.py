"""Pruebas de ATT-3: PostgreSQL como única base de datos.

Spec: specs/ATT-3-postgresql/requirements.md. Las pruebas que no piden ``pg_database``
corren sin servidor.
"""

import json
from datetime import date
from pathlib import Path

import asyncpg
import pytest
from dotenv import dotenv_values
from sqlalchemy.engine import make_url

from tests import pg

BACKEND_DIR = Path(__file__).resolve().parent.parent
REPO_DIR = BACKEND_DIR.parent


async def _fetch(url: str, sql: str, *args):
    conn = await asyncpg.connect(make_url(url).set(drivername="postgresql").render_as_string(False))
    try:
        return await conn.fetch(sql, *args)
    finally:
        await conn.close()


# ------------------------------------------------------- R2: solo PostgreSQL
@pytest.mark.parametrize(
    "url",
    [
        "sqlite:///./attendance.db",
        "sqlite+aiosqlite:///x.db",
        "mysql://u:p@h/db",
        "oracle://u@h/db",
    ],
)
def test_r2_2_rechaza_motores_que_no_son_postgresql(url):
    from core.config import validate_database_url

    with pytest.raises(ValueError, match="Solo se admite PostgreSQL"):
        validate_database_url(url)


@pytest.mark.parametrize(
    ("url", "esperada"),
    [
        ("postgresql://u:p@h:5432/db", "postgresql+asyncpg://u:p@h:5432/db"),
        ("postgres://u:p@h/db", "postgresql+asyncpg://u:p@h/db"),
        ("postgresql+asyncpg://u:p@h/db", "postgresql+asyncpg://u:p@h/db"),
    ],
)
def test_r2_2_acepta_postgresql_y_usa_asyncpg(url, esperada):
    from core.config import validate_database_url

    assert validate_database_url(url) == esperada


@pytest.mark.parametrize("url", [None, "", "   "])
def test_r2_3_rechaza_url_vacia(url):
    from core.config import validate_database_url

    with pytest.raises(ValueError, match="DATABASE_URL"):
        validate_database_url(url)


def test_r2_1_los_env_example_coinciden():
    raiz = dotenv_values(REPO_DIR / ".env.example")
    backend = dotenv_values(BACKEND_DIR / ".env.example")
    url = make_url(backend["DATABASE_URL"])
    assert url.get_backend_name() == "postgresql"
    assert url.username == raiz["POSTGRES_USER"]
    assert url.password == raiz["POSTGRES_PASSWORD"]
    assert url.database == raiz["POSTGRES_DB"]
    assert str(url.port or 5432) == raiz.get("POSTGRES_PORT", "5432")
    assert make_url(backend["TEST_DATABASE_URL"]).get_backend_name() == "postgresql"


def test_r2_4_sin_restos_de_sqlite():
    requirements = (BACKEND_DIR / "requirements.txt").read_text()
    assert "aiosqlite" not in requirements
    assert "MGX_IGNORE_INIT_TABLES" not in (BACKEND_DIR / ".env.example").read_text()
    from core.database import DatabaseManager

    for attr in ("create_tables", "check_and_repair_existing_tables", "_check_db_exist"):
        assert not hasattr(DatabaseManager, attr), attr


# -------------------------------------------- R4.2: protección de la base de desarrollo
@pytest.mark.parametrize(
    "nombre", ["timeledger", "postgres", "test_timeledger", "TIMELEDGER_TEST_x"]
)
def test_r4_2_rechaza_nombres_sin_prefijo_de_pruebas(nombre):
    with pytest.raises(pg.TestDatabaseError):
        pg.assert_test_db_name(nombre, dev_database="timeledger")


def test_r4_2_rechaza_la_base_de_desarrollo_aunque_tenga_prefijo():
    with pytest.raises(pg.TestDatabaseError):
        pg.assert_test_db_name("timeledger_test_dev", dev_database="timeledger_test_dev")


def test_r4_2_acepta_base_temporal():
    pg.assert_test_db_name("timeledger_test_abc123", dev_database="timeledger")


# ------------------------------------------------------- R4.7: bases huérfanas
async def test_r4_7_limpia_bases_huerfanas(pg_database):
    from tests.conftest import DEV_DATABASE, SESSION_DB, TEST_DATABASE_URL

    huerfana = pg.new_test_db_name("huerfana")
    await pg.create_database(TEST_DATABASE_URL, huerfana, DEV_DATABASE)
    removed = await pg.cleanup_orphans(
        TEST_DATABASE_URL, keep={SESSION_DB}, dev_database=DEV_DATABASE
    )
    assert huerfana in removed
    assert SESSION_DB not in removed
    assert huerfana not in await pg.list_test_databases(TEST_DATABASE_URL)


# ------------------------------------------------------------- R3: migraciones
async def test_r3_1_esquema_incluye_todas_las_tablas(pg_database):
    rows = await _fetch(pg_database, "SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
    tablas = {r["tablename"] for r in rows}
    esperadas = {
        "alembic_version",
        "access_logs",
        "attendance_reasons",
        "daily_attendances",
        "employees",
        "legal_parameters",
        "users",
        "oidc_states",
    }
    assert esperadas <= tablas
    assert not tablas & {"approvals", "leave_balances", "leave_requests", "overtime_banks"}


def test_r3_5_modelos_y_migraciones_coinciden(pg_database):
    result = pg.run_alembic(pg_database, "check")
    assert result.returncode == 0, result.stdout + result.stderr


async def test_r3_7_employees_sin_columnas_de_pago(pg_database):
    rows = await _fetch(
        pg_database,
        "SELECT column_name FROM information_schema.columns WHERE table_name = 'employees'",
    )
    columnas = {r["column_name"] for r in rows}
    assert "emp_no" in columnas
    retiradas = {"pay_type", "hourly_rate", "monthly_salary", "pay_cycle", "annual_leave_days"}
    assert not columnas & retiradas


def test_r3_2_alembic_ini_sin_url():
    ini = (BACKEND_DIR / "alembic.ini").read_text()
    lineas = [x.strip() for x in ini.splitlines() if x.strip().startswith("sqlalchemy.url")]
    assert lineas == [], lineas


async def test_r3_4_no_arranca_si_falta_migrar(make_database):
    vacia = await make_database("vacia", migrate=False)
    code = (
        "import asyncio\n"
        "from services.database import initialize_database\n"
        "asyncio.run(initialize_database())\n"
    )
    result = pg.run_python(code, vacia)
    assert result.returncode != 0
    assert "alembic upgrade head" in result.stderr


async def test_r3_4_arranca_con_la_base_en_head(make_database):
    migrada = await make_database("migrada")
    code = (
        "import asyncio\n"
        "from services.database import initialize_database, close_database\n"
        "async def main():\n"
        "    await initialize_database()\n"
        "    await close_database()\n"
        "asyncio.run(main())\n"
        "print('ok')\n"
    )
    result = pg.run_python(code, migrada)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip().endswith("ok")


async def test_r3_3_get_db_no_crea_tablas(make_database):
    vacia = await make_database("lazy", migrate=False)
    code = (
        "import asyncio\n"
        "from core.database import get_db\n"
        "async def main():\n"
        "    agen = get_db()\n"
        "    try:\n"
        "        await agen.__anext__()\n"
        "    except Exception as e:\n"
        "        print('error', type(e).__name__)\n"
        "asyncio.run(main())\n"
    )
    result = pg.run_python(code, vacia)
    assert "error SchemaNotAtHeadError" in result.stdout, result.stdout + result.stderr
    rows = await _fetch(vacia, "SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
    assert rows == []


# -------------------------------------------------------------- R5.1 carga inicial
async def test_r5_1_carga_inicial_en_postgresql(make_database):
    url = await make_database("carga")
    code = (
        "import asyncio, json\n"
        "from main import app\n"
        "async def main():\n"
        "    async with app.router.lifespan_context(app):\n"
        "        pass\n"
        "asyncio.run(main())\n"
    )
    # La bandera basta con que exista, así que se quita del entorno del subproceso.
    result = pg.run_python(code, url, _drop=("MGX_IGNORE_INIT_DATA",))
    assert result.returncode == 0, result.stderr
    empleados = await _fetch(url, "SELECT hire_date FROM employees")
    motivos = await _fetch(url, "SELECT count(*) AS n FROM attendance_reasons")
    parametros = await _fetch(url, "SELECT year FROM legal_parameters ORDER BY year")
    assert len(empleados) == len(json.loads((BACKEND_DIR / "mock_data/employees.json").read_text()))
    assert len(empleados) == 8
    assert motivos[0]["n"] == 8
    assert [r["year"] for r in parametros] == [2027, 2028, 2029, 2030]
    assert all(isinstance(r["hire_date"], date) for r in empleados)


async def test_r4_7_no_borra_bases_con_conexiones_activas(pg_database):
    """Otra sesión de pytest en curso conserva su base aunque no esté en ``keep``."""
    from tests.conftest import DEV_DATABASE, SESSION_DB, TEST_DATABASE_URL

    activa = pg.new_test_db_name("activa")
    await pg.create_database(TEST_DATABASE_URL, activa, DEV_DATABASE)
    url = pg.url_for(TEST_DATABASE_URL, activa)
    conn = await asyncpg.connect(make_url(url).set(drivername="postgresql").render_as_string(False))
    try:
        removed = await pg.cleanup_orphans(
            TEST_DATABASE_URL, keep={SESSION_DB}, dev_database=DEV_DATABASE
        )
        assert activa not in removed
    finally:
        await conn.close()
        await pg.drop_database(TEST_DATABASE_URL, activa, DEV_DATABASE)


async def test_r3_7_la_api_de_empleados_no_expone_columnas_de_pago(pg_database):
    """BREAKING CHANGE de D-B: la API tampoco acepta ni devuelve los campos retirados."""
    import httpx

    from main import app

    async with app.router.lifespan_context(app):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
            resp = await c.post(
                "/api/v1/entities/employees",
                json={
                    "emp_no": "P001",
                    "name": "Sin pago",
                    "department": "Ventas",
                    "monthly_salary": 12345,
                },
            )
            assert resp.status_code in (200, 201), resp.text
            listado = await c.get("/api/v1/entities/employees", params={"limit": 50})
    retirados = {"pay_type", "hourly_rate", "monthly_salary", "pay_cycle", "annual_leave_days"}
    assert not retirados & set(resp.json())
    for item in listado.json()["items"]:
        assert not retirados & set(item)
