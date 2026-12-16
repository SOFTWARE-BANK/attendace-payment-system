# Arquitectura de TimeLedger

Estado: **línea base posterior a ATT-1** (limpieza y reestructura). Describe lo que existe hoy, no lo deseado. Lo deseado vive en [`specs/backlog.md`](../specs/backlog.md).

## 1. Propósito

Convertir las marcaciones de lectores de control de acceso (Hikvision) en **asistencia diaria validada y aprobada**, con gestión de **vacaciones** y **banco de horas extra**. No calcula nómina (ver [ADR-0003](adr/0003-nomina-fuera-de-alcance.md)).

## 2. Vista general

```mermaid
flowchart LR
    L[Lector Hikvision] -->|marcaciones JSON| I[POST /attendance/import_logs]
    subgraph Backend [backend/ · FastAPI]
        I --> AL[(access_logs)]
        AL --> M[Motor de asistencia<br/>services/attendance_engine.py]
        M --> DA[(daily_attendances)]
        DA --> AF[Flujo de aprobación<br/>services/approval_flow.py]
        AF --> AP[(approvals)]
        AF --> LB[(leave_balances / leave_requests)]
        AF --> OB[(overtime_banks)]
    end
    UI[frontend/ · React + shadcn/ui] <-->|/api/v1 REST| Backend
    Backend --- DB[(SQLite dev / PostgreSQL prod)]
```

## 3. Estructura del código

```
backend/
├── main.py              # app FastAPI, descubre routers automáticamente, logging, manejo de errores
├── core/                # config (variables de entorno), database (engine async + reparación de columnas), auth (JWT/OIDC)
├── models/              # modelos SQLAlchemy (una tabla por archivo)
├── routers/
│   ├── attendance.py            # API de dominio: ingesta, liquidación, ajustes, aprobación, vacaciones, horas extra, dashboard
│   ├── <entidad>.py             # CRUD genérico por tabla en /api/v1/entities/<entidad> (generado)
│   ├── auth.py, health.py
├── services/
│   ├── attendance_engine.py     # reglas de cálculo de asistencia y banco de horas
│   ├── approval_flow.py         # circuito de aprobación en 3 etapas y efectos al aprobar
│   ├── <entidad>.py             # acceso a datos CRUD genérico (generado)
│   ├── mock_data.py, database.py, auth.py
├── schemas/ dependencies/ utils/ mock_data/ alembic/ tests/

frontend/src/
├── pages/               # una pantalla por módulo (Index, AccessLogs, DailyAttendance, Approvals, LeaveManagement, OvertimeBank, MasterSettings)
├── components/          # AppShell (navegación, actor, idioma) + ui/ (shadcn/ui)
├── lib/                 # api.ts (cliente y tipos), i18n.ts (ko/es), auth.ts, config.ts
├── hooks/ contexts/     # sesión y autenticación
```

## 4. Modelo de datos

| Tabla | Para qué |
|---|---|
| `employees` | Maestro: horario estándar, tolerancia, descanso, rol (`employee`/`hr`/`manager`/`ceo`), jefe (`manager_emp_no`), `terminal_user_id` (ID en el lector) |
| `access_logs` | Marcaciones crudas: `event_time`, `event_type` (`IN`/`OUT`/`ACCESS`), `terminal_id`, `raw_payload` |
| `daily_attendances` | Una fila por empleado y día: hora de entrada/salida (cruda y ajustada), minutos calculados, `status`, `confirm_status`, `locked`, historial de ajustes |
| `attendance_reasons` | Catálogo de motivos (`NORMAL`, `LATE_*`, `ABSENT`, `ANNUAL`, `HOLIDAY_WORK`…) |
| `approvals` | Documentos de aprobación (cierre diario, vacaciones, trabajo en fin de semana, conversión de horas extra) con las tres firmas |
| `leave_balances` / `leave_requests` | Saldo por empleado/año/tipo y solicitudes |
| `weekend_work_requests` | Solicitud previa de trabajo en sábado, domingo o festivo |
| `overtime_banks` | Movimientos del banco de horas (`earn`, `convert_leave`, `offset_late`) con saldo posterior |
| `users`, `oidc_states` | Sesión e inicio de sesión OIDC |

## 5. Flujos principales

1. **Ingesta.** Un proceso externo envía marcaciones a `POST /api/v1/attendance/import_logs`; se asocian al empleado por `emp_no` o `terminal_user_id` y se guardan en `access_logs`.
2. **Liquidación** (`settle` / `settle_range`). Por cada empleado activo y día: primera entrada y última salida → minutos trabajados, retardo, salida anticipada, extra, nocturnos, festivos → `status` automático. Los registros bloqueados no se tocan.
3. **Aprobación en tres etapas.** Responsable de asistencia (`hr`) → jefe de departamento (`manager`) → CEO. Al aprobar el CEO, los registros pasan a `ceo_approved` y se bloquean.
4. **Vacaciones.** Solicitud (reserva `pending_days`) → aprobación → descuenta saldo y marca los días como `leave` en la asistencia.
5. **Horas extra.** Los registros aprobados acumulan `earn` en el banco; se puede convertir a días de descanso (480 min = 1 día, requiere aprobación) o compensar retardos (`offset_late`).

Detalle de cada flujo con requerimientos verificables: [`specs/00-linea-base/`](../specs/00-linea-base/README.md).

## 6. Decisiones vigentes

| ADR | Decisión | Estado |
|---|---|---|
| [0001](adr/0001-monorepo.md) | Mantener backend y frontend en un monorepo con frontera estricta por API | Aceptada |
| [0002](adr/0002-stack-conservado.md) | Conservar FastAPI + SQLAlchemy async + React/shadcn/ui | Aceptada |
| [0003](adr/0003-nomina-fuera-de-alcance.md) | Retirar el cálculo de nómina; el sistema entrega horas, no pesos | Aceptada |
| [0004](adr/0004-ingesta-de-lectores.md) | La ingesta de lectores es un contrato de la API; el conector se define aparte | Propuesta (requiere confirmar) |
| [0005](adr/0005-desacoplar-plataforma-atoms.md) | Retirar la dependencia de la plataforma donde se generó el proyecto (SDK web y OIDC) | Propuesta |

## 7. Deuda técnica conocida

Está priorizada en [`specs/backlog.md`](../specs/backlog.md). Las más importantes:

- **Sin pruebas automáticas.** Todo el comportamiento de la línea base está sin red de seguridad.
- **Endpoints de dominio sin autenticación.** Solo `auth/me` y `auth/logout` la exigen; el "actor" lo elige la interfaz y viaja en el cuerpo de la petición.
- **CRUD genérico duplicado.** Nueve routers y nueve servicios de ~300–400 líneas casi idénticos, expuestos sin autenticación en `/api/v1/entities/*`.
- **Acoplamiento a una plataforma.** El frontend usa `@metagptx/web-sdk` y el login depende de un proveedor OIDC externo.
- **Textos de dominio en coreano** en comentarios, mensajes de error y datos de ejemplo.
- **CORS abierto:** acepta cualquier origen con credenciales (H-14).
- **Herramientas de demostración sin protección** (`reset_demo`, `seed_demo_logs`) en la API de producción.

## 8. Cómo se verificó esta documentación

Se leyó el código fuente de `attendance_engine.py`, `approval_flow.py`, `routers/attendance.py`, los modelos y las pantallas. El frontend se verificó con `pnpm lint`, `tsc` y `pnpm build`. **El backend no se pudo ejecutar** en la máquina donde se hizo ATT-1 (no había Python instalado), por lo que los cambios al backend (solo eliminaciones) se revisaron leyendo el código y buscando referencias, no ejecutándolo. Ver la tarea `ATT-1` en [`specs/ATT-1-limpieza-y-reestructura/tasks.md`](../specs/ATT-1-limpieza-y-reestructura/tasks.md).
