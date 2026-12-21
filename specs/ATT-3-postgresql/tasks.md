# Tareas de ATT-3

Cada tarea de código empieza con su prueba en rojo. Las que pytest no cubre dicen cómo se verifican. Commits en este orden: `test(...)` antes de su `feat`/`refactor`.

- [x] **T0** D-A y D-B resueltas; spec aprobada el 21/12/2026
- [ ] **T1** Prueba (rojo): validación pura de la URL — `test_r2_2_rechaza_sqlite`, `test_r2_3_rechaza_url_vacia`
- [ ] **T1b** (verde): `database_url` como campo de `Settings` y `validate_database_url`
- [ ] **T2** Fixture de PostgreSQL temporal + prueba (rojo): `test_r4_2_fixture_rechaza_nombres_sin_prefijo`, `test_r4_7_limpia_bases_huerfanas`
- [ ] **T2b** (verde): `conftest.py` con creación, migración en subproceso y borrado
- [ ] **T3** Prueba (rojo): `test_r3_5_modelos_y_migraciones_coinciden` (`alembic check`), `test_r3_1_esquema_incluye_todas_las_tablas`
- [ ] **T3a** Prueba (rojo): `test_r3_7_employees_sin_columnas_de_pago`; quitar las columnas del modelo y de sus esquemas
- [ ] **T3b** (verde): reescribir `alembic/env.py` (R3.2, R3.6) y generar `0001_esquema_base.py`
- [ ] **T4** Prueba (rojo): `test_r3_4_no_arranca_si_falta_migrar`, `test_r3_3_get_db_no_crea_tablas`
- [ ] **T4b** (verde): `assert_schema_at_head`; quitar `create_tables` y la reparación de tablas (R2.4, R3.3, R3.4)
- [ ] **T5** Prueba (rojo): `test_r5_1_carga_inicial_en_postgresql`
- [ ] **T5b** (verde): ajustes de tipos en la carga inicial si hacen falta
- [ ] **T6** Prueba (rojo): `test_r5_2_misma_liquidacion_en_utc_y_en_hora_de_mexico`
- [ ] **T6b** (verde): corrección de zona horaria si la prueba falla (cálculo de horas)
- [ ] **T7** Pasar `test_api_legal.py` y `test_legal_review.py` a PostgreSQL sin cambiar aserciones (R4.5, R4.6)
- [ ] **T8** `docker-compose.yml` y `.env.example` de la raíz (R1). Verificación: `docker compose config` y arranque manual con checklist
- [ ] **T9** CI con servicio PostgreSQL, `alembic check` y `docker compose config` (R6)
- [ ] **T10** Retirar `aiosqlite` y `MGX_IGNORE_INIT_TABLES` (R2.4); comparar ambos `.env.example` (R2.1)
- [ ] **T11** Documentación y línea base (lista en `design.md`); backlog con ATT-9 y ATT-10
- [ ] **T12** Verificación final: `ruff` en archivos tocados, `pytest` completo en PostgreSQL 16, semana de demostración de 2027
- [ ] **T13** `revisor-frio` sobre la rama antes del PR
