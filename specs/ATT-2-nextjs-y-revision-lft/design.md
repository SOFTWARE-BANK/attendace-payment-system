# Diseño de ATT-2

## Cambios al contrato del API

| Método y ruta | Petición | Respuesta | Errores |
|---|---|---|---|
| `GET /api/v1/legal/parameters` | — | `[{year, max_weekly_minutes, double_weekly_cap_minutes, ...}]` | — |
| `POST /api/v1/legal/review` | `{week_start: "YYYY-MM-DD", emp_nos?: [str]}` (cualquier fecha; se usa el lunes de esa semana) | `{week_start, week_end, year, parameters, summary, employees: [...]}` | 422 (sin parámetros del año o petición inválida) |

Se **retiran** (rompe el contrato, sin consumidores fuera de este repo):
`/api/v1/attendance/approval/*`, `/leave/apply`, `/weekend/apply`, `/overtime/*`, y `/api/v1/entities/{approvals, leave_balances, leave_requests, weekend_work_requests, overtime_banks}`.

## Modelo de datos

Tabla nueva `legal_parameters` (una fila por año):

| Columna | Tipo | 2027 |
|---|---|---|
| `year` | int, único | 2027 |
| `max_weekly_minutes` | int | 2760 (46 h) |
| `double_weekly_cap_minutes` | int | 540 (9 h) |
| `double_daily_cap_minutes` | int | 240 |
| `double_max_days` | int | 4 |
| `triple_weekly_cap_minutes` | int | 240 |
| `max_daily_total_minutes` | int | 720 |
| `daily_cap_day_minutes` / `_night_` / `_mixed_` | int | 480 / 420 / 450 |
| `night_start` / `night_end` | str HH:MM | 20:00 / 06:00 |
| `mixed_night_max_minutes` | int | 210 |
| `source` | str | referencia a la LFT y al decreto |

Se retiran las tablas `approvals`, `leave_balances`, `leave_requests`, `weekend_work_requests` y `overtime_banks` (sus modelos se borran; en una base existente las tablas quedan huérfanas hasta la migración base de Alembic, B-08). Los campos `confirm_status`, `approval_id`, `leave_request_id`, `offset_minutes` y `locked` de `daily_attendances` se conservan sin uso hasta RH-05.

## Flujo de datos

```
access_logs → liquidación (settle) → daily_attendances
                                           │
             legal_parameters ──► revisión semanal (services/legal_review.py)
                                           │
                                POST /api/v1/legal/review → pantalla Revisión LFT
```

`services/legal_review.py` separa:
- **Funciones puras** (`classify_shift`, `review_week`): sin base de datos, cubiertas por pruebas unitarias.
- **Servicio** (`LegalReviewService`): lee empleados, jornadas y parámetros y llama a las funciones puras.

### Reglas de cálculo (por día, en orden de fecha)
1. Día sin horas programadas → todo va a `rest_day_minutes`.
2. Día programado: `ordinaria = min(trabajado, programado, tope diario del tipo)`; `extra = trabajado − ordinaria`.
3. Si `ordinaria acumulada + ordinaria del día` > jornada semanal → el excedente pasa a `extra`.
4. `doble = min(extra, 4 h, tope semanal restante)` solo si la semana lleva menos de 4 días con dobles; `triple = extra − doble`.

## Idempotencia y errores
La revisión es de solo lectura: llamarla dos veces da el mismo resultado. Sin parámetros del año → 422.

## Pantallas (Next.js)
`frontend/` pasa a Next.js 15 (App Router). Rutas: `/` Inicio, `/checadas`, `/jornadas`, `/revision-lft`, `/parametros`, `/configuracion`. Todas son componentes cliente (`'use client'`) porque dependen del actor elegido en el navegador. El componente `AppShell` usa `next/link` y `usePathname`. `next.config.mjs` reenvía `/api/*` al backend (`BACKEND_URL`, por omisión `http://127.0.0.1:8000`). Se reutilizan `components/ui` (shadcn/ui) y Tailwind.

## Plan de pruebas
- **Unitarias** (`tests/test_legal_review.py`): R1.1–R1.2, R2, R3, R4 y el caso del documento (57 h → 46/9/2).
- **Integración** (`tests/test_api_legal.py`): base SQLite temporal; R1.3, R1.4, R3.1, R5.1, R6.1.
- **Frontend**: `pnpm lint` y `pnpm build`.
- **Equipo real**: no aplica (no toca los lectores).

## Plan de reversa
Volver al commit anterior a ATT-2. La tabla `legal_parameters` puede quedarse; no la usa el código anterior. Las tablas retiradas no se borran de bases existentes, así que la reversa no pierde datos.

## Riesgos
- **Interpretación legal (R-04):** el orden de asignación de dobles y triples y el corte semanal en lunes son una propuesta; los revisa el asesor laboral antes de usarse con personas reales.
- **Día de descanso provisional:** hasta ATT-7 el descanso se infiere de la liquidación (sábado y domingo sin horas programadas). Una empresa que trabaja sábados verá esas horas como "día de descanso".
- **Datos de 2026:** la revisión de semanas de 2026 responde 422 porque la reforma aún no aplica; los datos de demostración de diciembre de 2026 no se pueden revisar.
