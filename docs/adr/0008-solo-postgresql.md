# ADR-0008: PostgreSQL como única base de datos, con esquema por migraciones

- **Estado:** Aceptada
- **Fecha:** 2026-12-21
- **Origen:** ADR-005 del documento rector (*Checador de asistencia LFT*). Tarea ATT-3.
- **Sustituye:** el punto "SQLite en desarrollo" de [ADR-0002](0002-stack-conservado.md). Cierra B-08 (citado en ADR-0003 y ADR-0007).

## Contexto
El sistema usaba SQLite en desarrollo y PostgreSQL en producción, y creaba o reparaba tablas al arrancar con `create_all`. El registro inalterable (ATT-4) depende de permisos por tabla y disparadores que SQLite no tiene, y probar en un motor distinto al de producción escondía errores: al pasar a PostgreSQL apareció que la liquidación filtraba el día con horas sin zona y perdía checadas del borde del día cuando el proceso no estaba en UTC.

## Decisión
- **Solo PostgreSQL 16**, en desarrollo, pruebas, CI y producción. El backend rechaza cualquier otra `DATABASE_URL`.
- En desarrollo se levanta con `docker compose up -d db` (o PostgreSQL 16 nativo).
- **El esquema solo cambia con migraciones de Alembic** (`backend/alembic/versions/`). El backend no crea ni repara tablas; al conectar verifica que la base esté en la última migración y, si no, se detiene y pide `alembic upgrade head`.
- Las pruebas de integración crean una base temporal `timeledger_test_*`, la migran y la borran.
- El CI corre `alembic upgrade head` y `alembic check`: falla si un modelo cambia sin su migración.
- Las columnas de fecha y hora con zona usan el tipo `UTCDateTime` (`backend/core/types.py`): una hora sin zona se etiqueta como UTC al guardarla o compararla, así que el resultado no depende de la zona horaria del servidor. Se prueba con UTC, México y Madrid.

## Consecuencias
- Todo cambio de modelo lleva su migración en el mismo PR (clase Alto).
- `pytest` completo necesita un PostgreSQL local; las pruebas puras corren sin él.
- La app se conecta hoy como superusuario. ATT-4 debe crear un rol de aplicación sin privilegios para que los permisos de solo inserción tengan efecto.
