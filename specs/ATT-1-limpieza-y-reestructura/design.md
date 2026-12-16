# Diseño de ATT-1

## Qué hace bien el proyecto y se conserva

| Módulo | Dónde | Por qué se conserva |
|---|---|---|
| Ingesta de marcaciones | `routers/attendance.py::import_logs`, `models/access_logs.py`, `AccessLogs.tsx` | Es el contrato por el que entran los datos de los lectores, que el responsable comprobó que funciona (ADR-0004) |
| Motor de asistencia | `services/attendance_engine.py` (extracción, cálculo, liquidación, ajustes, dashboard) | Núcleo del dominio |
| Aprobaciones en 3 etapas | `services/approval_flow.py`, `models/approvals.py`, `Approvals.tsx` | Requerimiento explícito del responsable |
| Vacaciones y trabajo en fin de semana | `leave_*`, `weekend_work_requests`, `LeaveManagement.tsx` | Requerimiento explícito |
| Banco de horas extra | `overtime_banks`, `OvertimeBank.tsx` | Alimenta vacaciones (conversión a descanso) |
| Datos maestros y tablero | `employees`, `attendance_reasons`, `MasterSettings.tsx`, `Index.tsx` | Soportan lo anterior |
| Capa técnica del backend | FastAPI + SQLAlchemy async + `core/database.py` + descubrimiento automático de routers | Valorada por el responsable (ADR-0002) |
| shadcn/ui | `frontend/src/components/ui/*` | Valorado por el responsable. **No se podaron** los componentes no usados: son código copiado y se agregan con la CLI cuando hacen falta |
| Autenticación OIDC | `core/auth.py`, `routers/auth.py`, `services/auth.py`, `models/auth.py` | Se conserva sin cambios hasta rediseñarla (ADR-0005) |
| CRUD genérico por entidad | `routers/<entidad>.py`, `services/<entidad>.py` | El frontend lo usa a través del SDK; consolidarlo es B-06 |
| Datos de ejemplo | `backend/mock_data/*.json`, `services/mock_data.py` | Se conservan; su carga en producción es H-06 |
| i18n coreano/español | `frontend/src/lib/i18n.ts` | Se conserva sin cambios |

## Qué se eliminó y por qué

| Eliminado | Motivo | Verificación de que nadie lo usa |
|---|---|---|
| `backend/services/payment.py` y `stripe` | Cobros con Stripe: sin relación con el dominio | Sin importaciones (`grep`); ningún router lo usaba |
| `backend/routers/aihub.py`, `services/aihub.py`, `schemas/aihub.py`; `openai`, `sse-starlette`, `PyMuPDF` | Proxy a servicios de IA de la plataforma | Sin importaciones; el frontend no llama a `/aihub` |
| `backend/routers/storage.py`, `services/storage.py`, `schemas/storage.py` | Almacenamiento de objetos de la plataforma | Sin importaciones; el frontend no llama a `/storage` |
| `backend/lambda_handler.py`, `mangum`, ramas `IS_LAMBDA` en `config.py`, `database.py` y `main.py` | Despliegue en AWS Lambda; no hay requerimiento | Sin importaciones; la rama no-Lambda de `database.py` se dejó igual |
| `backend/routers/settings.py` | Permitía a un administrador escribir cualquier variable de `.env` por HTTP | El frontend no tiene pantalla que lo use |
| `backend/routers/user.py`, `services/user.py` | Perfil de usuario de plataforma | El frontend no llama a `/users` |
| `backend/core/mask_crypto.py`, `core/enums.py` | Sin ningún uso | Sin importaciones |
| `backend/data_models/*.json` | Descripciones de esquema autogeneradas; los modelos son la fuente | Sin importaciones |
| `backend/middlewares/` | Paquete vacío | — |
| `backend/requirements.default`, `frontend/requirements.*`, `template_config.json`, `site.config.json`, `.mgx/` | Archivos de configuración de la plataforma generadora | — |
| `app/start_app_v2.sh` | Script de arranque de la plataforma (solo Linux) | El README documenta el arranque real |
| `alembic/versions/*_auto_update.py` (2) | Migraciones autogeneradas que creaban las tablas de nómina; el arranque usa `create_all` | Se regenera una base en B-08 |
| **Nómina:** `AttendanceEngine.calculate_payroll`, `POST /attendance/payroll/calculate`, `models/payroll_*`, `routers/payroll_*`, `services/payroll_*`, `pages/Payroll.tsx`, claves `pay.*` y `nav.payroll` de i18n, tipos `PayrollRun`/`PayrollItem` | ADR-0003 | `grep payroll` sin resultados en código |
| `AttendanceEngine.load_reasons`, import de `Attendance_reasons` | Solo los usaba la nómina | — |
| Blog/SEO: `frontend/prerender/`, `src/pages/blog/`, `src/components/blog/`, `src/lib/blog.ts`, `src/blog-routes.tsx`, `public/robots.txt`, plugins `vite-prerender-plugin` y `vite-plugin-sitemap`, `markdown-to-jsx`, bloque de prerender en `main.tsx` | Plantilla de blog para posicionamiento; una herramienta interna no la necesita | `pnpm build` y `tsc` en verde |
| Dependencias de desarrollo de la plataforma: `@metagptx/vite-plugin-source-locator`, `lovable-tagger`, `@playwright/mcp`, `@playwright/test`, `playwright`, `yaml` | Sin uso | `lint`, `tsc` y `build` en verde |
| `.atoms/`, `.wiki.md` | Documentación autogenerada y desactualizada (hablaba de nómina); reemplazada por `docs/` y `specs/` | — |

## Qué se editó (no solo eliminó)

| Archivo | Cambio |
|---|---|
| `backend/core/config.py` | Quitados campos de Lambda; `app_name` = TimeLedger |
| `backend/core/database.py` | Opciones del pool fijas (la rama no-Lambda de antes); quitado `NullPool`; comentarios |
| `backend/main.py` | Título y descripción; quitada la salida temprana de logging para Lambda |
| `backend/routers/attendance.py` | Quitados `PayrollRequest`, `/payroll/calculate` y las tablas de nómina de `reset_demo` |
| `backend/requirements.txt` | Solo lo que se usa; nuevo `requirements-dev.txt` |
| `frontend/package.json`, `pnpm-lock.yaml` | Dependencias retiradas; nombre `timeledger-frontend`; sin script `postinstall` |
| `frontend/vite.config.ts`, `index.html`, `src/main.tsx` | Sin plugins de blog/SEO ni metadatos de la plataforma; título TimeLedger |
| `frontend/src/App.tsx`, `AppShell.tsx`, `lib/api.ts`, `lib/i18n.ts` | Sin la pantalla de nómina |
| `.gitignore` | Rutas nuevas, archivos de Claude local, cachés de Python |
| `backend/.env.example` | Nuevo; documenta las variables reales |

## Nueva estructura
Ver `docs/ARQUITECTURA.md` §3 y `docs/FLUJO_DE_DESARROLLO.md` §2. `app/backend` → `backend`, `app/frontend` → `frontend` (con `git mv`, se conserva el historial).

## Verificación

| Comprobación | Resultado |
|---|---|
| `pnpm install --frozen-lockfile` | ✅ |
| `pnpm lint` | ✅ |
| `tsc -p tsconfig.app.json --noEmit` | ✅ |
| `pnpm build` | ✅ |
| `grep` de `payroll`, `stripe`, `aihub`, `lambda`, `mangum`, `openai` en `backend/` y `frontend/src` | ✅ Sin referencias al código eliminado. Solo quedan coincidencias ajenas: la palabra clave `lambda` de Python y `localStorage` del navegador |
| Arranque del backend y respuesta de `/docs` | ❌ **No verificado.** Esta máquina no tiene Python instalado (solo el acceso directo de la Tienda). Los cambios al backend son eliminaciones y se revisaron a mano; la primera acción de ATT-2 es arrancarlo |
| Alta de rutas: `include_routers_from_package` descubre routers por reflexión, por lo que un router sin dependencias rotas se incluye solo | Revisado por lectura |

## Plan de reversa
La rama parte de `main` sin cambios. Para volver: `git switch main`. Para recuperar un archivo eliminado: `git show main:<ruta-vieja>`. Nada se empujó a ningún remoto.

## Plan de reversa del PR (adición)
Si alguna base PostgreSQL ya tenía `alembic_version` apuntando a las migraciones retiradas, `alembic upgrade` fallará: en ese caso, limpiar la fila de `alembic_version` o recrear la base (B-08 genera la migración base nueva). Con SQLite y `create_all` no hay efecto.

## Riesgos
- Un import roto en el backend no se detectaría hasta arrancarlo → mitigado por `grep` de referencias; primer paso de ATT-2.
- La pantalla de Nómina podía tener valor de demostración → recuperable desde `main`.
