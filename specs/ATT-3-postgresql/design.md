# Diseño de ATT-3

## Archivos que cambian

| Archivo | Cambio |
|---|---|
| `docker-compose.yml` (nuevo, raíz) | Servicio `db`: `postgres:16-alpine`, volumen `timeledger-pgdata`, `127.0.0.1:5432:5432`, healthcheck con `pg_isready`, variables `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` desde `.env` |
| `.env.example` (nuevo, raíz) | Valores de ejemplo para Docker Compose |
| `backend/.env.example` | `DATABASE_URL=postgresql+asyncpg://timeledger:<clave-de-ejemplo>@127.0.0.1:5432/timeledger` y `TEST_DATABASE_URL` apuntando a la base `postgres` del mismo servidor (solo para crear y borrar la base temporal) |
| `backend/core/database.py` | Rechaza URLs que no sean PostgreSQL (R2.2). Se quitan las ramas de SQLite y MySQL, `create_tables` y la "reparación" de tablas heredada |
| `backend/services/database.py` | `initialize_database` conecta y verifica que la base esté en `head` (R3.4) en lugar de crear tablas |
| `backend/alembic/env.py`, `alembic.ini` | La URL sale de `DATABASE_URL` (R3.2). Se incluyen todas las tablas (hoy excluye `users` y `oidc_states`) |
| `backend/alembic/versions/0001_esquema_base.py` (nuevo) | Migración base generada con `autogenerate` y revisada a mano (R3.1) |
| `backend/services/mock_data.py` | Convierte fechas y horas de texto a `date`/`datetime` antes de insertar (R5.1) |
| `backend/requirements.txt` | Se quita `aiosqlite` |
| `backend/tests/conftest.py` | Fixture de sesión: crea `timeledger_test_<aleatorio>`, corre `alembic upgrade head`, entrega la app y borra la base al final (R4) |
| `backend/tests/test_database.py` (nuevo) | Pruebas de R2.2, R2.3, R3.4 y R3.5 |
| `.github/workflows/ci.yml` | Servicio `postgres:16` en el trabajo `backend`; `TEST_DATABASE_URL`; paso `alembic check` (R6) |
| `README.md`, `docs/ARQUITECTURA.md`, `docs/adr/0008-solo-postgresql.md` | Arranque con Docker, decisión de solo PostgreSQL |

## Flujo de arranque

```
docker compose up -d db
cd backend && alembic upgrade head        # crea o actualiza el esquema
uvicorn main:app                          # verifica head; si no, se detiene con el comando a correr
```

El backend no corre migraciones solo: en producción las corre quien despliega, de forma explícita.

## Pruebas

- `TEST_DATABASE_URL` apunta a un servidor PostgreSQL al que el usuario de pruebas puede crear bases. El fixture crea una base nueva con nombre aleatorio, fija `DATABASE_URL` hacia ella, corre `alembic upgrade head` y la borra al terminar, aunque las pruebas fallen.
- Las pruebas unitarias de `test_legal_review.py` no piden el fixture, así que corren sin servidor.
- Prueba de R3.5: `alembic check` sobre la base temporal (falla si los modelos tienen algo que las migraciones no).

## Riesgos

- **Tipos estrictos de asyncpg.** SQLite aceptaba texto en columnas de fecha; PostgreSQL no. Afecta la carga de `mock_data/*.json` (por ejemplo `hire_date`) y puede afectar endpoints del CRUD genérico que reciben fechas como texto. Las pruebas sobre PostgreSQL lo van a mostrar; se corrige en el punto de entrada.
- **Zonas horarias (H-09).** Las columnas `DateTime(timezone=True)` en SQLite ignoraban la zona; en PostgreSQL son `timestamptz`. La liquidación etiqueta la hora local como UTC (`as_utc`) y la vuelve a quitar al leer. Hay que confirmar con la semana de demostración que las horas no se recorren.
- **Windows sin Docker.** El equipo necesita Docker Desktop o PostgreSQL 16 instalado de forma nativa; el README explica ambas opciones.
- **Bases SQLite existentes.** Quedan sin usar; tenían solo datos ficticios.

## Plan de reversa
Revertir la rama de ATT-3. No hay datos reales en ninguna base todavía, así que la reversa no pierde información. El volumen de Docker se borra con `docker compose down -v`.

## Equipo real
No aplica: no toca los lectores.
