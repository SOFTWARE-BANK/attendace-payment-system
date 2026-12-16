# Tareas de ATT-1

ATT-1 es una limpieza: no agrega comportamiento, por lo que no tiene pruebas rojas nuevas. Su "prueba" es que nada deje de compilar o arrancar.

- [x] **T1** Inventario: qué usa el frontend (`client.entities`, `/attendance/*`) y qué importa el backend
- [x] **T2** Eliminar módulos ajenos al dominio (Stripe, IA, almacenamiento, Lambda, ajustes de `.env`, perfil de usuario, blog/SEO, archivos de la plataforma)
- [x] **T3** Retirar la nómina (ADR-0003)
- [x] **T4** Mover `app/backend` → `backend` y `app/frontend` → `frontend`
- [x] **T5** Dependencias: `requirements.txt` mínimo, `requirements-dev.txt`, `package.json` y lockfile
- [x] **T6** Frontend: `pnpm lint`, `tsc`, `pnpm build` en verde
- [x] **T7** Flujo de trabajo del kit adaptado: `CLAUDE.md`, `CONTRIBUTING.md`, `.pre-commit-config.yaml`, `ruff.toml`, `.gitmessage`, `.github/*`, `.claude/agents/revisor-frio.md`, `docs/FLUJO_DE_DESARROLLO.md`
- [x] **T8** Documentación: `docs/ARQUITECTURA.md`, `docs/adr/0001..0005`
- [x] **T9** Línea base SDD: `specs/00-linea-base/*`
- [x] **T10** `specs/backlog.md` con hallazgos, pendientes y preguntas
- [x] **T11** `README.md` nuevo y `frontend/README.md`
- [ ] **T12** Arrancar el backend y abrir `/docs` — **pendiente: instalar Python 3.11+** (primera tarea de ATT-2). Al arrancar, confirmar en el log que se incluyen los 12 routers (`access_logs`, `approvals`, `attendance`, `attendance_reasons`, `auth`, `daily_attendances`, `employees`, `health`, `leave_balances`, `leave_requests`, `overtime_banks`, `weekend_work_requests`) y que no aparece `Failed to import module`: `main.py` solo registra un aviso si un router no importa
- [ ] **T13** Revisión humana de la lista de eliminados y del README
- [x] **T14** Pasar por el agente `revisor-frio` (sin bloqueos; textos de nómina en la interfaz corregidos)
- [ ] **T15** Commits en la rama `chore/ATT-1-limpieza-y-reestructura` y PR a `main` con la plantilla
