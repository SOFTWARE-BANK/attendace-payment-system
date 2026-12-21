# ADR-0002: Conservar el stack actual

- **Estado:** Sustituida en parte por [ADR-0006](0006-frontend-nextjs.md) (frontend e idioma) y [ADR-0008](0008-solo-postgresql.md) (SQLite en desarrollo). El resto del backend sigue vigente.
- **Fecha:** 2026-12-16

## Contexto
No se construye un proyecto desde cero. Se parte del existente y se limpia. El responsable valora el aspecto técnico del backend y el uso de shadcn/ui.

## Decisión
Se conserva:

- **Backend:** Python 3.11+, FastAPI, SQLAlchemy 2 asíncrono, SQLite en desarrollo y PostgreSQL (asyncpg) en producción, Alembic para migraciones, `pydantic-settings` para configuración. Estructura por capas: `routers/` (HTTP) → `services/` (reglas) → `models/` (datos).
- **Frontend:** React 18, TypeScript, Vite, Tailwind y **shadcn/ui** (componentes copiados en `src/components/ui`), `react-router-dom`, `recharts`, `sonner`. Gestor de paquetes: **pnpm** (hay `pnpm-lock.yaml`).
- **Idiomas de la interfaz:** coreano y español con un diccionario propio (`lib/i18n.ts`).

## Qué no se decide aquí
- La autenticación y el cliente HTTP del frontend (ver ADR-0005).
- Reemplazar el CRUD genérico duplicado (tarea del backlog).
- Si se mantiene el coreano como idioma de la interfaz (pregunta abierta en el backlog).

## Consecuencias
Se mantiene la inversión técnica existente. Las herramientas de calidad (ruff, pytest, mypy, ESLint, tsc) se agregan sin cambiar de framework.
