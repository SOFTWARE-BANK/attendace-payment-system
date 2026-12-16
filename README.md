<div align="center">

# TimeLedger

### Asistencia, aprobaciones, vacaciones y banco de horas

De las marcaciones de un lector Hikvision a una asistencia diaria validada y aprobada.

[![Backend](https://img.shields.io/badge/backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](backend)
[![Frontend](https://img.shields.io/badge/frontend-React%20%2B%20shadcn%2Fui-61DAFB?style=for-the-badge&logo=react&logoColor=111827)](frontend)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](backend/requirements.txt)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.x-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](frontend/package.json)

</div>

> **Estado: en reestructuración.** El proyecto se generó sin requerimientos formales. Desde ATT-1 se trabaja con specs, TDD y agentes de IA. Lo que el sistema hace hoy está en [`specs/00-linea-base/`](specs/00-linea-base/README.md); lo que falta, en [`specs/backlog.md`](specs/backlog.md).

## Qué hace (y qué no)

| ✅ Hace | ❌ No hace |
|---|---|
| Recibe las marcaciones de los lectores y calcula la asistencia diaria (retardos, salidas anticipadas, extras, horas nocturnas y de fin de semana) | **No calcula nómina**: ni impuestos, ni cuotas, ni prestaciones, ni pagos |
| Circuito de aprobación en tres etapas (asistencia → jefe de departamento → CEO) con bloqueo del registro aprobado | **No se integra** con sistemas contables ni de nómina (CONTPAQi, Aspel, etc.) |
| Solicitudes y saldos de vacaciones; solicitudes de trabajo en fin de semana | No calcula los días de vacaciones por antigüedad: se capturan |
| Banco de horas extra: acumular, convertir en descanso y compensar retardos | No tiene calendario de festivos |
| Tablero por departamento y empleado | No protege sus endpoints con autenticación por rol (ver backlog) |
| Interfaz en español y coreano | No incluye el conector que consulta al lector (ver [ADR-0004](docs/adr/0004-ingesta-de-lectores.md)) |

La decisión de retirar la nómina está en [ADR-0003](docs/adr/0003-nomina-fuera-de-alcance.md).

## Arquitectura

```mermaid
flowchart LR
    L[Lector Hikvision] -->|marcaciones JSON| API
    subgraph Backend [backend/ · FastAPI]
        API[POST /attendance/import_logs] --> M[Motor de asistencia]
        M --> A[Aprobación en 3 etapas]
        A --> V[Vacaciones]
        A --> H[Banco de horas]
    end
    UI[frontend/ · React + shadcn/ui] <-->|/api/v1| Backend
    Backend --- DB[(SQLite o PostgreSQL)]
```

Más detalle: [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md). Backend y frontend viven en un monorepo y solo se comunican por la API ([ADR-0001](docs/adr/0001-monorepo.md)).

## Estructura del repositorio

```text
.
├── backend/        # API FastAPI: routers/ services/ models/ core/ mock_data/ tests/
├── frontend/       # React + Vite + Tailwind + shadcn/ui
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
- Node.js 20 o posterior y pnpm 9 (`corepack enable` o `npm i -g pnpm@9`)
- Git

PostgreSQL no hace falta para desarrollo: se usa SQLite.

## Arranque local

Abre dos terminales de PowerShell en la raíz del proyecto.

### Backend (puerto 8000)

```powershell
Set-Location .\backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Copy-Item .env.example .env        # edita JWT_SECRET_KEY y lo que necesites
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

- API: http://127.0.0.1:8000 · Salud: `/health` · Swagger: `/docs`
- Al arrancar con la base vacía carga empleados, motivos y saldos de ejemplo desde `backend/mock_data/` (datos ficticios).

### Frontend (puerto 3000)

```powershell
Set-Location .\frontend
pnpm install
$env:BACKEND_PORT = "8000"
pnpm dev --host 127.0.0.1 --port 3000
```

Abre http://127.0.0.1:3000. Vite reenvía `/api` al backend indicado en `BACKEND_PORT`.

## Prueba rápida con datos de demostración

1. Abre el frontend y, en el inicio, usa la acción de preparar datos de demostración: crea 14 días de marcaciones ficticias y las liquida.
2. Revisa Asistencia diaria, Aprobaciones, Vacaciones y Horas extra.
3. `POST /api/v1/attendance/reset_demo` borra los datos transaccionales (no los maestros).

> ⚠️ `reset_demo` y la carga de datos de ejemplo no están protegidos todavía. No uses este sistema con datos reales de empleados hasta cerrar [B-01 y B-07](specs/backlog.md).

## Comandos

| Dónde | Comando | Para qué |
|---|---|---|
| `frontend/` | `pnpm dev` | Servidor de desarrollo |
| `frontend/` | `pnpm lint` | ESLint |
| `frontend/` | `pnpm exec tsc -p tsconfig.app.json --noEmit` | Verificación de tipos |
| `frontend/` | `pnpm build` | Compilación de producción |
| `backend/` | `ruff check . && ruff format --check .` | Estilo (el código heredado aún no pasa; ver ATT-2) |
| `backend/` | `pytest` | Pruebas (aún no hay; ver ATT-2) |

## API principal

Swagger interactivo en `/docs`.

| Área | Base | Uso |
|---|---|---|
| Salud | `/health` | Disponibilidad |
| Sesión | `/api/v1/auth` | Inicio de sesión OIDC y usuario actual |
| Asistencia | `/api/v1/attendance` | Importar marcaciones, liquidar, ajustar, aprobar, vacaciones, horas extra, tablero |
| Entidades | `/api/v1/entities/*` | Consulta y mantenimiento de tablas (empleados, motivos, saldos...) |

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

## Solución de problemas

- **El backend falla indicando que falta `DATABASE_URL`:** crea `backend/.env` desde `.env.example`.
- **El frontend no consulta la API:** comprueba que el backend está en el puerto de `BACKEND_PORT`.
- **PowerShell bloquea `pnpm`/`npm`:** usa `pnpm.cmd` o ajusta la política de ejecución.

## Repositorio

https://github.com/SOFTWARE-BANK/attendace-payment-system
