# Acceso y seguridad (R-ACC)

Origen: `backend/routers/auth.py`, `backend/core/auth.py`, `backend/dependencies/auth.py`, `backend/services/auth.py`, `frontend/src/lib/auth.ts`, `frontend/src/hooks/useSession.tsx`, `AppShell.tsx`.

| ID | Requerimiento | Estado |
|---|---|---|
| R-ACC-1 | Cuando una persona inicia sesión, el sistema debe autenticarla con el proveedor OIDC configurado (PKCE, `state`, `nonce`) y emitir un JWT propio con `sub`, `email`, `name`, `role`, `last_login`. | ❓ Depende de un proveedor externo de la plataforma de origen; no verificado (ADR-0005) |
| R-ACC-2 | Cuando el sistema arranca con `ADMIN_USER_ID` y `ADMIN_USER_EMAIL`, debe crear o promover a ese usuario como `admin`. | ✅ |
| R-ACC-3 | `GET /api/v1/auth/me` debe exigir un JWT válido. (`/auth/logout` no lo exige: solo devuelve la URL de cierre de sesión del proveedor.) | ✅ |
| R-ACC-4 | Los endpoints de dominio (`/attendance/*`, `/entities/*`) deben exigir un usuario autenticado y autorizado por rol. | ⚠️ **No exigen nada** (H-07) |
| R-ACC-5 | La interfaz permite elegir el "actor" (empleado) que realiza las acciones; ese número viaja en el cuerpo de la petición (`actor_emp_no`, `requester_emp_no`). | ✅ (es un diseño de demostración; ver H-07) |
| R-ACC-6 | Los errores internos deben mostrar el detalle solo si `ENVIRONMENT=dev`; si no, "Internal Server Error". | ✅ |
| R-ACC-7 | La API debe aceptar peticiones solo de orígenes autorizados. | ⚠️ CORS acepta cualquier origen con credenciales (H-14) |

## Roles usados hoy
`employee`, `hr`, `manager` (en `employees.role`; el circuito de aprobación se retiró en ATT-2) y `admin`/`user` (en `users.role`, usados por la sesión). Son dos conceptos distintos sin relación entre sí; unificarlos es parte de B-01.
