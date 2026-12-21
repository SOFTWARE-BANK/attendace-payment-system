# Arquitectura de TimeLedger

Estado: **posterior a ATT-2** (Next.js y revisión de asistencia según la LFT 2027). Describe lo que existe hoy, no lo deseado. Lo deseado vive en [`specs/backlog.md`](../specs/backlog.md).

## 1. Propósito

Convertir las checadas de los lectores Hikvision en **jornadas diarias** y **revisarlas cada semana contra la Ley Federal del Trabajo reformada** (vigente desde el 1/01/2027). No calcula nómina ni prenómina ([ADR-0007](adr/0007-alcance-checador-lft.md)).

## 2. Vista general

```mermaid
flowchart LR
    L[Lector Hikvision] -->|checadas JSON| I[POST /attendance/import_logs]
    subgraph Backend [backend/ · FastAPI]
        I --> AL[(access_logs)]
        AL --> M[Liquidación diaria<br/>services/attendance_engine.py]
        M --> DA[(daily_attendances)]
        DA --> R[Revisión LFT semanal<br/>services/legal_review.py]
        LP[(legal_parameters)] --> R
    end
    UI[frontend/ · Next.js + shadcn/ui] <-->|/api/v1 REST| Backend
    Backend --- DB[(PostgreSQL 16)]
```

## 3. Estructura del código

```
backend/
├── main.py              # app FastAPI, descubre routers, logging, errores; carga parámetros legales al arrancar
├── core/                # config, database (engine async), auth (JWT/OIDC heredado)
├── models/              # modelos SQLAlchemy (una tabla por archivo), incluido legal_parameters
├── routers/
│   ├── attendance.py            # ingesta, liquidación, ajustes, tablero, datos de demostración
│   ├── legal.py                 # parámetros legales y revisión semanal (ATT-2)
│   ├── <entidad>.py             # CRUD genérico en /api/v1/entities/<entidad>
│   ├── auth.py, health.py
├── services/
│   ├── attendance_engine.py     # liquidación diaria
│   ├── legal_review.py          # reglas de la LFT: tipo de jornada, dobles, triples, alertas (funciones puras)
│   ├── legal_parameters.py      # carga de los parámetros 2027-2030
│   ├── <entidad>.py, mock_data.py, database.py, auth.py
├── tests/               # pytest con PostgreSQL temporal (tests/pg.py)
├── alembic/             # migraciones; única forma de cambiar el esquema (ADR-0008)
├── schemas/ dependencies/ utils/ mock_data/ alembic/

frontend/src/
├── app/                 # rutas de Next.js (App Router), layout y providers
├── views/               # Inicio, Checadas, Jornadas, RevisionLFT, Parametros, Configuracion
├── components/          # AppShell + ui/ (shadcn/ui)
├── lib/                 # api.ts (cliente fetch y tipos), i18n.ts (español), utils.ts
├── hooks/               # useSession
```

## 4. Modelo de datos

| Tabla | Para qué |
|---|---|
| `employees` | Horario estándar, tolerancia, descanso, rol (`employee`/`hr`/`manager`), supervisor (`manager_emp_no`), `terminal_user_id` (ID en el lector). Los campos de pago heredados ya no se usan |
| `access_logs` | Checadas crudas: `event_time`, `event_type` (`IN`/`OUT`/`ACCESS`), `terminal_id`, `raw_payload` |
| `daily_attendances` | Una fila por empleado y día: entrada y salida (original y usada), minutos calculados, `status`, ajustes e historial |
| `attendance_reasons` | Catálogo de motivos (`NORMAL`, `LATE_*`, `ABSENT`, `HOLIDAY_WORK`…) |
| `legal_parameters` | Una fila por año (2027–2030): jornada semanal máxima, topes de dobles y triples, topes diarios por tipo de jornada, horario nocturno |
| `users`, `oidc_states` | Sesión heredada (se reemplaza en ATT-6) |

## 5. Flujos principales

1. **Ingesta.** Las checadas llegan a `POST /api/v1/attendance/import_logs` y se guardan en `access_logs`.
2. **Liquidación** (`settle` / `settle_range`). Por empleado activo y día: primera entrada y última salida → minutos trabajados, retardo, salida anticipada, extra, nocturnos (20:00–06:00) y de día de descanso.
3. **Revisión LFT** (`POST /api/v1/legal/review`). Por semana de lunes a domingo y con los parámetros del año: ordinarias, dobles, triples, día de descanso trabajado, domingos y alertas con su artículo. Se calcula al momento y no se guarda.

Detalle con requerimientos verificables: [`specs/00-linea-base/`](../specs/00-linea-base/README.md).

## 6. Decisiones vigentes

| ADR | Decisión | Estado |
|---|---|---|
| [0001](adr/0001-monorepo.md) | Mantener backend y frontend en un monorepo con frontera estricta por API | Aceptada |
| [0002](adr/0002-stack-conservado.md) | Conservar FastAPI + SQLAlchemy async + shadcn/ui | Backend vigente; frontend sustituido por 0006 |
| [0003](adr/0003-nomina-fuera-de-alcance.md) | Retirar el cálculo de nómina; el sistema entrega horas, no pesos | Aceptada |
| [0004](adr/0004-ingesta-de-lectores.md) | La ingesta de lectores es un contrato de la API; el conector se define aparte | Propuesta (requiere confirmar) |
| [0005](adr/0005-desacoplar-plataforma-atoms.md) | Retirar la dependencia de la plataforma donde se generó el proyecto (SDK web y OIDC) | Propuesta (SDK retirado en ATT-2; falta OIDC) |
| [0006](adr/0006-frontend-nextjs.md) | Frontend en Next.js y solo en español | Aceptada |
| [0007](adr/0007-alcance-checador-lft.md) | Checador de asistencia LFT; se retiran aprobaciones, vacaciones y banco de horas | Aceptada |
| [0008](adr/0008-solo-postgresql.md) | PostgreSQL como única base de datos, esquema por migraciones | Aceptada |

## 7. Deuda técnica conocida

Está priorizada en [`specs/backlog.md`](../specs/backlog.md). Las más importantes:

- **Pocas pruebas automáticas.** Solo la revisión LFT y su API tienen pruebas (ATT-2); la liquidación diaria casi no.
- **Endpoints de dominio sin autenticación.** Solo `auth/me` y `auth/logout` la exigen; el "actor" lo elige la interfaz y viaja en el cuerpo de la petición.
- **CRUD genérico duplicado.** Nueve routers y nueve servicios de ~300–400 líneas casi idénticos, expuestos sin autenticación en `/api/v1/entities/*`.
- **Acoplamiento a una plataforma.** El login depende de un proveedor OIDC externo (el SDK del frontend ya se retiró).
- **Comentarios en coreano** en los módulos que ATT-2 no tocó (CRUD genérico, auth).
- **CORS abierto:** acepta cualquier origen con credenciales (H-14).
- **Herramientas de demostración sin protección** (`reset_demo`, `seed_demo_logs`) en la API de producción.

## 8. Cómo se verificó esta documentación

ATT-2: el backend se ejecutó con Python 3.13 y SQLite; `pytest` (38 pruebas) en verde; se generó, liquidó y revisó una semana de demostración de enero de 2027 contra el servidor real y se revisaron las pantallas en un navegador. El frontend pasó `pnpm lint`, `tsc` y `pnpm build`. Ver [`specs/ATT-2-nextjs-y-revision-lft/tasks.md`](../specs/ATT-2-nextjs-y-revision-lft/tasks.md).
