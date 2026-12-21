# Reglas del proyecto TimeLedger para Claude Code

Este repositorio sigue un contrato: `docs/FLUJO_DE_DESARROLLO.md`. Léelo si dudas de algo. Estas reglas aplican en cada sesión.

## Qué es este proyecto
Checador de asistencia: registro electrónico de jornada y revisión contra la Ley Federal del Trabajo reformada (vigente desde el 1/01/2027), alimentado por lectores Hikvision. **No calcula nómina ni prenómina** (otro sistema). Documento rector: *Checador de asistencia LFT: requerimientos y arquitectura*. Contexto completo en `docs/ARQUITECTURA.md` y `specs/00-linea-base/`.

## Stack
- `backend/`: Python 3.11+ · FastAPI · SQLAlchemy async · PostgreSQL 16 en todos los entornos · esquema solo con migraciones de Alembic (ADR-0008).
- `frontend/`: Next.js 16 (App Router) · React 19 · TypeScript · Tailwind · shadcn/ui · pnpm.
- Frontera entre ambos: la API REST (`/api/v1/...`) y su contrato OpenAPI. No hay código compartido.

## Antes de escribir código
1. Pide o confirma el número de tarea `ATT-<n>` y la clase del cambio: **Menor**, **Bajo** o **Alto** (si dudas, la más alta).
2. Bajo y Alto necesitan spec en `specs/ATT-<n>-<resumen>/` (usa `specs/_plantilla/`). Alto necesita spec completa **aprobada por una persona antes de programar**.
3. Si el cambio toca un comportamiento ya existente, revisa y actualiza su spec en `specs/00-linea-base/`.
4. No empieces una clase Alto sin spec aprobada. Detente y pregunta.

## Clase Alto en este proyecto
Todo lo que escriba asistencia o cambie el cálculo de horas o la revisión LFT (`services/legal_review.py`, `legal_parameters`); cambie el contrato de la API; toque autenticación, roles o permisos; cambie la ingesta de los lectores; o cambie el esquema de la base de datos.

## TDD (obligatorio)
- Escribe primero la prueba, ejecútala y confirma que **falla por la razón correcta**. Luego el código mínimo. Luego refactor.
- Nunca borres, saltes ni debilites una prueba para que pase. Si una prueba está mal, dilo y explica por qué.
- Cada prueba lleva el ID del requerimiento (`test_r1_2_...`). Los IDs viven en `specs/`.
- Backend: `pytest` en `backend/tests/`. Frontend: pruebas con Vitest cuando se agregue (ver backlog).

## Ramas y commits
- Rama: `<tipo>/ATT-<n>-<resumen-con-guiones>` (tipos: feat, fix, test, refactor, docs, chore, hotfix), saliendo de `main`.
- Commits: `tipo(alcance): descripción en español, minúsculas, máx. 72` + `Refs: ATT-<n>`. Un commit por idea. Primero `test(...)`, luego `feat(...)` o `fix(...)`.
- Alcances: `backend`, `frontend`, `docs`, `specs`, `infra`, o el nombre del módulo (`asistencia`, `revision-lft`, `lectores`).
- Cambio que rompe el API: `!` en el tipo y línea `BREAKING CHANGE:`.
- Nunca hagas push a `main`, nunca unas un PR, nunca uses `--force` ni `--no-verify`.

## API
- Todo endpoint con `summary`, `description`, modelos de petición y respuesta y errores documentados. Rutas bajo `/api/v1/`.
- Si cambias la API, regenera `backend/openapi.json` (ver `docs/FLUJO_DE_DESARROLLO.md` §10).

## Datos y seguridad
- Nunca pongas secretos, tokens ni datos reales de empleados en el código, las pruebas o los logs. Usa `backend/.env` (ignorado) y `backend/.env.example`.
- Las pruebas usan una base de datos temporal, nunca la de desarrollo con datos reales ni producción.
- Los endpoints que reciben eventos de los lectores deben ser idempotentes (mismo evento dos veces no duplica).

## Antes de pedir revisión
- Backend: `ruff check backend && ruff format --check backend && pytest backend`.
- Frontend: `pnpm lint && pnpm build` en `frontend/`.
- Pasa por el agente `revisor-frio` y atiende lo que encuentre.
- Llena la plantilla del PR completa (Tarea, Spec, Clase, plan de reversa si es Alto).

## Si algo choca con estas reglas
Detente y avisa a la persona. No te saltes una regla para avanzar. Las excepciones las autoriza el líder técnico por escrito en el PR.
