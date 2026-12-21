# Tareas de ATT-3

Cada tarea de código empieza con su prueba en rojo. Las que pytest no cubre dicen cómo se verifican. Commits en este orden: `test(...)` antes de su `feat`/`refactor`.

- [x] **T0** D-A y D-B resueltas; spec aprobada el 21/12/2026
- [x] **T1** Prueba (rojo): validación pura de la URL — `test_r2_2_rechaza_sqlite`, `test_r2_3_rechaza_url_vacia`
- [x] **T1b** (verde): `database_url` como campo de `Settings` y `validate_database_url`
- [x] **T2** Fixture de PostgreSQL temporal + prueba (rojo): `test_r4_2_fixture_rechaza_nombres_sin_prefijo`, `test_r4_7_limpia_bases_huerfanas`
- [x] **T2b** (verde): `conftest.py` con creación, migración en subproceso y borrado
- [x] **T3** Prueba (rojo): `test_r3_5_modelos_y_migraciones_coinciden` (`alembic check`), `test_r3_1_esquema_incluye_todas_las_tablas`
- [x] **T3a** Prueba (rojo): `test_r3_7_employees_sin_columnas_de_pago`; quitar las columnas del modelo y de sus esquemas
- [x] **T3b** (verde): reescribir `alembic/env.py` (R3.2, R3.6) y generar `0001_esquema_base.py`
- [x] **T4** Prueba (rojo): `test_r3_4_no_arranca_si_falta_migrar`, `test_r3_3_get_db_no_crea_tablas`
- [x] **T4b** (verde): `assert_schema_at_head`; quitar `create_tables` y la reparación de tablas (R2.4, R3.3, R3.4)
- [x] **T5** Prueba (rojo): `test_r5_1_carga_inicial_en_postgresql`
- [x] **T5b** (verde): ajustes de tipos en la carga inicial si hacen falta
- [x] **T6** Prueba (rojo): `test_r5_2_misma_liquidacion_en_utc_y_en_hora_de_mexico`
- [x] **T6b** (verde): corrección de zona horaria si la prueba falla (cálculo de horas)
- [x] **T7** Pasar `test_api_legal.py` y `test_legal_review.py` a PostgreSQL sin cambiar aserciones (R4.5, R4.6)
- [x] **T8** `docker-compose.yml` y `.env.example` de la raíz (R1). Verificación: `docker compose config` y arranque manual con checklist
- [x] **T9** CI con servicio PostgreSQL, `alembic check` y `docker compose config` (R6)
- [x] **T10** Retirar `aiosqlite` y `MGX_IGNORE_INIT_TABLES` (R2.4); comparar ambos `.env.example` (R2.1)
- [x] **T11** Documentación y línea base (lista en `design.md`); backlog con ATT-9 y ATT-10
- [x] **T12** Verificación final: `ruff` en archivos tocados, `pytest` completo en PostgreSQL 16, semana de demostración de 2027
- [ ] **T13** `revisor-frio` sobre la rama antes del PR

## Verificación hecha (21/12/2026)
- PostgreSQL 16.15 local. `pytest`: 68 pruebas en verde, también con `TZ=America/Mexico_City`. Sin `TEST_DATABASE_URL`: 24 pruebas puras en verde y las de integración fallan con mensaje claro.
- R5.2 encontró un error real: con TZ distinta de UTC la liquidación perdía checadas del borde del día. Corregido en `attendance_engine.extract_pairs`.
- Arranque real: sin migrar se detiene y pide `alembic upgrade head`; con SQLite se niega; migrado, la semana de demostración de enero de 2027 da las mismas horas que con SQLite.
- `alembic check` sin diferencias; `docker compose config` válido. Docker no se pudo ejecutar en el entorno de desarrollo: falta levantar el compose en una máquina real.
