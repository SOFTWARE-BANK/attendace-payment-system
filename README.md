<div align="center">

# TimeLedger

### Checador de asistencia según la Ley Federal del Trabajo 2027

De las checadas de un lector Hikvision a una jornada revisada contra los topes de la LFT.

[![Backend](https://img.shields.io/badge/backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](backend)
[![Frontend](https://img.shields.io/badge/frontend-Next.js%20%2B%20shadcn%2Fui-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)](frontend)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](backend/requirements.txt)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.x-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](frontend/package.json)

</div>

> **Estado: en construcción.** Documento rector: *Checador de asistencia LFT: requerimientos y arquitectura* (20/12/2026). Lo que el sistema hace hoy está en [`specs/00-linea-base/`](specs/00-linea-base/README.md); lo que falta, en [`specs/backlog.md`](specs/backlog.md). Último cambio: [ATT-2](specs/ATT-2-nextjs-y-revision-lft/requirements.md).

## Qué hace (y qué no)

| ✅ Hace | ❌ No hace |
|---|---|
| Recibe las checadas de los lectores y calcula la jornada diaria (retardos, salidas anticipadas, extra, nocturnas y días de descanso) | **No calcula nómina ni prenómina**: eso lo hace otro sistema ([ADR-0007](docs/adr/0007-alcance-checador-lft.md)) |
| **Revisa cada semana contra la LFT 2027**: ordinarias, dobles y triples con los topes de cada año, domingos, días de descanso y alertas con su artículo | No maneja vacaciones, permisos, aprobaciones ni banco de horas |
| Parámetros legales de 2027 a 2030 en una tabla, no en el código | No tiene turnos todavía: el horario sale del empleado (ATT-7) |
| Tablero por departamento y empleado | No protege sus endpoints con autenticación por rol (ATT-6) |
| Interfaz en español (Next.js) | No incluye el conector ISAPI del lector (ATT-5) |

## Arquitectura

```mermaid
flowchart LR
    L[Lector Hikvision] -->|checadas JSON| API
    subgraph Backend [backend/ · FastAPI]
        API[POST /attendance/import_logs] --> M[Liquidación diaria]
        M --> R[Revisión LFT semanal]
        P[(legal_parameters 2027-2030)] --> R
    end
    UI[frontend/ · Next.js + shadcn/ui] <-->|/api/v1| Backend
    Backend --- DB[(PostgreSQL 16)]
```

Más detalle: [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md). Backend y frontend viven en un monorepo y solo se comunican por la API ([ADR-0001](docs/adr/0001-monorepo.md)).

## Estructura del repositorio

```text
.
├── backend/        # API FastAPI: routers/ services/ models/ core/ mock_data/ tests/
├── frontend/       # Next.js (App Router) + Tailwind + shadcn/ui
├── docs/           # Flujo de desarrollo, arquitectura y ADRs
├── specs/          # Especificaciones (SDD): línea base, backlog y una carpeta por cambio
├── .github/        # CI, plantilla de PR, CODEOWNERS
├── .claude/agents/ # Agentes de Claude Code (revisor-frio)
├── CLAUDE.md       # Reglas para Claude Code
└── CONTRIBUTING.md
```

## Flujo de trabajo

Tarea `ATT-n` → spec → pruebas primero (TDD) → rama `tipo/ATT-n-resumen` → commits convencionales → PR con plantilla → CI en verde → revisión según la clase (Menor, Bajo, Alto) → squash merge.

- Contrato completo: [`docs/FLUJO_DE_DESARROLLO.md`](docs/FLUJO_DE_DESARROLLO.md)
- Reglas para el agente: [`CLAUDE.md`](CLAUDE.md)
- Plantillas de spec: [`specs/_plantilla/`](specs/_plantilla/)

Instala los hooks una vez:

```bash
pip install pre-commit
pre-commit install --install-hooks
pre-commit install --hook-type commit-msg
git config commit.template .gitmessage
```

## Requisitos

- Python 3.11 o posterior
- Node.js 20.9 o posterior y pnpm 9 o 10 (`corepack enable`)
- Git

- **PostgreSQL 16**: con Docker Desktop (recomendado) o instalado en Windows. Es la única base de datos admitida ([ADR-0008](docs/adr/0008-solo-postgresql.md)).

## Arranque local

Abre dos terminales de PowerShell en la raíz del proyecto.

### Base de datos (PostgreSQL 16)

```powershell
Copy-Item .env.example .env        # en la raíz; cambia la contraseña si quieres
docker compose up -d db            # PostgreSQL solo en 127.0.0.1:5432
```

Sin Docker: instala PostgreSQL 16 y crea el usuario y la base de `.env.example`. Las credenciales de `.env` (raíz) y de `DATABASE_URL` en `backend/.env` deben coincidir.

### Backend (puerto 8000)

```powershell
Set-Location .\backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Copy-Item .env.example .env        # edita JWT_SECRET_KEY y lo que necesites
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

- API: http://127.0.0.1:8000 · Salud: `/health` · Swagger: `/docs`
- Si falta correr `alembic upgrade head`, el backend no arranca y lo dice.
- Con la base vacía carga los parámetros legales de 2027 a 2030 y empleados y motivos de ejemplo desde `backend/mock_data/` (datos ficticios).

### Frontend (puerto 3000)

```powershell
Set-Location .\frontend
pnpm install
$env:BACKEND_URL = "http://127.0.0.1:8000"
pnpm dev --port 3000
```

Abre http://localhost:3000 (no `127.0.0.1:3000`: en desarrollo Next.js 16 bloquea sus archivos
si la dirección no coincide con la que muestra al arrancar, y la página se queda en blanco).
Next.js reenvía `/api` al backend indicado en `BACKEND_URL`.

## Prueba rápida con datos de demostración

1. Abre **Revisión LFT**. Si hoy es antes de 2027, se abre la semana del 4 de enero de 2027.
2. Pulsa **Generar semana de demostración**: crea checadas ficticias de esa semana y las liquida.
3. Revisa horas ordinarias, dobles y triples, y las alertas de cada persona (clic en la fila).
4. `POST /api/v1/attendance/reset_demo` borra checadas y jornadas (no los empleados ni los parámetros).

> ⚠️ `reset_demo` y la carga de datos de ejemplo no están protegidos todavía. No uses este sistema con datos reales hasta cerrar ATT-6 y B-07.

## Comandos

| Dónde | Comando | Para qué |
|---|---|---|
| `frontend/` | `pnpm dev` | Servidor de desarrollo |
| `frontend/` | `pnpm lint` | ESLint |
| `frontend/` | `pnpm typecheck` | Verificación de tipos |
| `frontend/` | `pnpm build` | Compilación de producción |
| `backend/` | `pytest` | Pruebas (necesita PostgreSQL; ver CONTRIBUTING) |
| `backend/` | `ruff check . && ruff format --check .` | Estilo (los archivos nuevos pasan; el código heredado aún no, ATT-9) |
| `backend/` | `alembic upgrade head` | Crea o actualiza el esquema de la base |
| `backend/` | `alembic check` | Verifica que los modelos y las migraciones coincidan |

## API principal

Swagger interactivo en `/docs`.

| Área | Base | Uso |
|---|---|---|
| Salud | `/health` | Disponibilidad |
| Revisión LFT | `/api/v1/legal` | `GET /parameters` (topes por año) y `POST /review` (revisión semanal) |
| Asistencia | `/api/v1/attendance` | Importar checadas, liquidar, ajustar, tablero |
| Entidades | `/api/v1/entities/*` | Consulta y mantenimiento de empleados, motivos, checadas y jornadas |
| Sesión | `/api/v1/auth` | Inicio de sesión heredado (se reemplaza en ATT-6) |

## Variables de entorno

Ver [`backend/.env.example`](backend/.env.example). Nunca subas `.env` al repositorio.

## Documentación

| Documento | Para qué |
|---|---|
| [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) | Cómo está construido hoy |
| [`docs/adr/`](docs/adr) | Decisiones y su motivo |
| [`specs/00-linea-base/`](specs/00-linea-base/README.md) | Qué hace cada módulo, con requerimientos verificables |
| [`specs/backlog.md`](specs/backlog.md) | Pendientes, hallazgos y trabajo futuro |
| [`specs/ATT-1-limpieza-y-reestructura/`](specs/ATT-1-limpieza-y-reestructura) | Qué se conservó, qué se eliminó y por qué |
| [`specs/ATT-2-nextjs-y-revision-lft/`](specs/ATT-2-nextjs-y-revision-lft) | Next.js y revisión de asistencia según la LFT 2027 |

## Solución de problemas

- **El backend falla indicando que falta `DATABASE_URL`:** crea `backend/.env` desde `.env.example`.
- **El frontend no consulta la API:** comprueba que `BACKEND_URL` apunta al backend.
- **La página de `127.0.0.1:3000` se queda en blanco:** abre http://localhost:3000.
- **`docker compose up` falla con `authentication required - incorrect username or password`:** Docker tiene guardada una sesión de Docker Hub vencida. La imagen de PostgreSQL es pública: corre `docker logout` y repite.
- **Revisión LFT dice que no hay parámetros:** la reforma aplica desde 2027; elige una semana de 2027 o posterior.
- **PowerShell bloquea `pnpm`/`npm`:** usa `pnpm.cmd` o ajusta la política de ejecución.

## Repositorio

https://github.com/SOFTWARE-BANK/attendace-payment-system
