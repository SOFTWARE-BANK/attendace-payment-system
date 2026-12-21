# Tareas de ATT-2

Cada tarea empezó con su prueba. Las pruebas se ejecutaron y fallaron por la razón correcta (no existía `services.legal_review`) antes de programar.

- [x] **T1** Prueba (rojo): parámetros 2027–2030 y límites comunes (R1.1, R1.2) — `test_legal_review.py`
- [x] **T1b** Implementación (verde): `DEFAULT_PARAMETERS`, modelo `legal_parameters`, carga inicial `ensure_default_parameters`
- [x] **T2** Prueba (rojo): tipo de jornada diurna, nocturna y mixta (R2)
- [x] **T2b** Implementación (verde): `classify_shift`
- [x] **T3** Prueba (rojo): revisión semanal, caso del documento 57 h → 46/9/2, tope diario, tope semanal, dobles por año, día de descanso (R3)
- [x] **T3b** Implementación (verde): `review_week`
- [x] **T4** Prueba (rojo): las 10 alertas (R4)
- [x] **T4b** Implementación (verde): alertas en `review_week`
- [x] **T5** Prueba (rojo): API `GET /legal/parameters`, `POST /legal/review`, 422 sin parámetros, no sobrescribe años (R1.3, R1.4, R3.1, R5.1) — `test_api_legal.py`
- [x] **T5b** Implementación (verde): `routers/legal.py`, `LegalReviewService`
- [x] **T6** Prueba (rojo): endpoints retirados responden 404; la liquidación sigue y cuenta noche desde las 20:00 (R6)
- [x] **T6b** Implementación (verde): retiro de aprobaciones, vacaciones, fin de semana y banco de horas; motor sin esas dependencias; `NIGHT_START = 20`
- [x] **T7** Frontend en Next.js 16 (R7): App Router, cliente `fetch`, 6 pantallas, solo español. `pnpm lint`, `tsc` y `pnpm build` en verde
- [x] **T8** Documentación: ADR-0006, ADR-0007, línea base (`revision-lft.md`), backlog, README, CLAUDE.md
- [ ] **T9** Regenerar `backend/openapi.json` (no existe todavía; se agrega en ATT-3)
- [ ] **T10** Aprobación de la spec por el líder técnico
- [ ] **T11** Revisión de las reglas de cálculo (R3) por el asesor laboral

## Verificación hecha
- `pytest`: 38 pruebas en verde.
- `ruff check` y `ruff format --check` en verde en los archivos nuevos y modificados (el resto del backend heredado sigue pendiente, ATT-3).
- Arranque real con SQLite: semana de demostración del 4 al 10 de enero de 2027 generada, liquidada y revisada desde la pantalla Revisión LFT.
