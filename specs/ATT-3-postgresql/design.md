# Diseño de ATT-3

## Cambios al contrato del API
- **¿Rompe el contrato?** Sí, en un punto: por la decisión D-B, `/api/v1/entities/employees` deja de aceptar y devolver `pay_type`, `hourly_rate`, `monthly_salary`, `pay_cycle` y `annual_leave_days` (commit con `BREAKING CHANGE`; el frontend ya no los usaba desde ATT-2). El resto de los endpoints no cambia.

## Archivos que cambian

| Archivo | Cambio | Req. |
|---|---|---|
| `docker-compose.yml` (nuevo, raíz) | Servicio `db`: `postgres:16-alpine`, volumen `timeledger-pgdata`, `127.0.0.1:5432:5432`, healthcheck `pg_isready`, variables desde `.env` | R1 |
| `.env.example` (nuevo, raíz) | `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` de ejemplo. `.gitignore` ya ignora `.env` y permite `.env.example` | R1.3 |
| `backend/.env.example` | `DATABASE_URL` y `TEST_DATABASE_URL` de PostgreSQL. Se retira `MGX_IGNORE_INIT_TABLES` | R2.1, R2.4 |
| `backend/core/config.py` | `database_url` pasa a campo declarado de `Settings` (hoy se resuelve con `__getattr__` y se guarda en caché). Función pura `validate_database_url(url)` | R2.2, R2.3 |
| `backend/core/database.py` | Usa `validate_database_url`. Se quitan las ramas de SQLite/MySQL, `_check_db_exist`, `create_tables`, la reparación de tablas y la llamada a `create_tables` en `ensure_initialized`/`get_db`. Nueva `assert_schema_at_head()`: compara `ScriptDirectory.get_current_head()` con `MigrationContext.get_current_revision()` en la conexión de la app, sin ejecutar `env.py` | R2, R3.3, R3.4 |
| `backend/services/database.py` | `initialize_database` conecta y llama `assert_schema_at_head()`. `MGX_IGNORE_INIT_DB` sigue significando "no conectar"; si conecta, verifica siempre | R3.4 |
| `backend/alembic/env.py` | Reescrito: URL desde `DATABASE_URL`; sin `clear_backend_import_cache`; sin `loop.create_task` (siempre `asyncio.run`); incluye todas las tablas | R3.2, R3.6 |
| `backend/alembic.ini` | Sin `sqlalchemy.url` | R3.2 |
| `backend/alembic/versions/0001_esquema_base.py` (nuevo) | Generada con `autogenerate` sobre una base vacía y revisada a mano | R3.1 |
| `backend/requirements.txt` | Se quita `aiosqlite` | R2.4 |
| `backend/tests/conftest.py` | Fixture de sesión **no** `autouse` y sin conexión al importar: limpia huérfanas, crea la base temporal, corre `alembic upgrade head` en subproceso, fija `DATABASE_URL` antes de importar `core.config`, y borra la base al final | R4 |
| `backend/tests/test_database.py` (nuevo) | Pruebas de R2.2, R2.3, R3.4, R3.5, R4.2 y R5.1 | — |
| `backend/tests/test_timezone.py` (nuevo) | R5.2: corre la liquidación en un subproceso con `TZ=America/Mexico_City` y otro con `TZ=UTC` y compara | R5.2 |
| `backend/services/attendance_engine.py` y `models/*` | Solo si R5.2 falla: los filtros y los valores por omisión de fecha y hora pasan a hora con zona explícita. **Es cálculo de horas (clase Alto)** | R5.2 |
| `.github/workflows/ci.yml` | Servicio `postgres:16-alpine`; `TEST_DATABASE_URL`; pasos `alembic upgrade head` + `alembic check`; `docker compose config`; sin `|| [ $? -eq 5 ]`; comentario de ruff apunta a ATT-9 | R6 |
| Documentación (ver abajo) | PostgreSQL en lugar de SQLite, nueva numeración | — |

### Documentación que se actualiza en el mismo PR
- `CLAUDE.md` (sección Stack) y `README.md` (arranque con Docker Compose o PostgreSQL nativo en Windows; credenciales en dos `.env` que deben coincidir).
- `docs/FLUJO_DE_DESARROLLO.md` §1.7, §6, §10.2, §10.3, §11 y §12 (**requiere aprobación del líder técnico**).
- `docs/ARQUITECTURA.md`; `docs/adr/0008-solo-postgresql.md` (nuevo; sustituye el punto de SQLite de ADR-0002 y cierra B-08 citado en ADR-0003 y ADR-0007); ADR-0001 líneas 35 y 54.
- `specs/backlog.md`: ATT-3 hecha; ATT-9 (ruff y openapi) y ATT-10 (línea base en pruebas) nuevas; B-08 cerrado.
- Línea base: `maestros.md` (R-MAE-5 pasa a migraciones; R-MAE-4), `ingesta-lectores.md` (hora de las checadas si cambia), `README.md` y `asistencia.md` (las pruebas de la línea base son ATT-10).
- Docstring de `backend/tests/test_api_legal.py`; `CONTRIBUTING.md` (las pruebas de integración necesitan PostgreSQL local).

## Flujo de arranque

```
docker compose up -d db
cd backend && alembic upgrade head        # crea o actualiza el esquema
uvicorn main:app                          # verifica head; si no, se detiene y dice el comando
```

El backend nunca corre migraciones solo: en producción las corre quien despliega.

### Si ya existiera una base creada con `create_all` (D-A)
1. Respaldar con `pg_dump`.
2. `alembic stamp head` para marcarla como migrada.
3. `alembic check`: si hay diferencias, no seguir; se crea una migración de ajuste.

## Plan de pruebas
- **Unitarias (sin servidor):** `test_legal_review.py` y la validación pura de la URL (R2.2, R2.3).
- **Integración (PostgreSQL temporal):** `test_api_legal.py` sin cambios en sus aserciones (R4.6), `test_database.py`, `test_timezone.py`.
- **Contrato:** cambia solo `/api/v1/entities/employees` (D-B); lo cubre `test_r3_7_la_api_de_empleados_no_expone_columnas_de_pago`.
- **Verificación sin pytest:** R1 con `docker compose config` en el CI y revisión manual del archivo; R2.1 con una comparación en `test_database.py` que lee ambos `.env.example`.

## Riesgos
- **Zona horaria (H-09).** asyncpg convierte un `datetime` sin zona hacia `timestamptz` como hora local del proceso. En el CI (UTC) todo pasaría; en un equipo con hora de México los filtros por día y las horas guardadas podrían moverse 6 horas. R5.2 lo detecta; si falla, la corrección toca el cálculo de horas.
- **Superusuario.** La app se conecta con el usuario de Docker Compose, que es superusuario y se salta los permisos por tabla. ATT-4 debe crear un rol de aplicación sin privilegios.
- **Mismo servidor para pruebas y desarrollo.** Lo mitiga R4.2 (prefijo obligatorio y nombre distinto de la base de desarrollo).
- **Windows sin Docker.** El equipo necesita Docker Desktop o PostgreSQL 16 nativo. `pytest` completo exige un PostgreSQL local; queda en README y CONTRIBUTING.
- **Rama sobre ATT-2.** Mientras ATT-2 no se una, el PR de ATT-3 mostrará también el diff de ATT-2.

## Plan de reversa
1. `git revert` del commit de unión de ATT-3 en `main` (no "revertir la rama", porque el contrato une con squash).
2. En cada `backend/.env`, volver `DATABASE_URL` a SQLite y reinstalar dependencias (`aiosqlite` vuelve con el revert).
3. El CI vuelve a su versión anterior con el mismo revert.
4. `docker compose down -v` borra el volumen local.

Esta reversa es sencilla **solo mientras no haya datos reales**: al 21/12/2026 no los hay (lo confirma quien resuelva D-A). Después de ATT-4 (registro inalterable sobre PostgreSQL) volver a SQLite ya no es viable y la reversa sería una migración hacia atrás.

## Equipo real
No aplica: no toca los lectores.
