# Frontend de TimeLedger

React 18 + TypeScript + Vite + Tailwind + **shadcn/ui** (componentes en `src/components/ui`).

```powershell
pnpm install
pnpm dev --host 127.0.0.1 --port 3000   # usa $env:BACKEND_PORT para apuntar al backend (def. 8000)
pnpm lint
pnpm exec tsc -p tsconfig.app.json --noEmit
pnpm build
```

## Estructura de `src/`

| Carpeta | Contenido |
|---|---|
| `pages/` | Una pantalla por módulo: `Index` (tablero), `AccessLogs`, `DailyAttendance`, `Approvals`, `LeaveManagement`, `OvertimeBank`, `MasterSettings`, y las de sesión |
| `components/` | `AppShell` (navegación, actor e idioma) y `ui/` (shadcn/ui) |
| `lib/` | `api.ts` (cliente y tipos del dominio), `i18n.ts` (coreano/español), `auth.ts`, `config.ts` |
| `hooks/`, `contexts/` | Sesión y autenticación |

## Reglas

- Habla solo con el backend por `/api/v1`. No importes código del backend ni al revés.
- Todo texto visible pasa por `t('clave')` en `lib/i18n.ts` y se agrega en **los dos** idiomas.
- Para agregar un componente de shadcn/ui: `pnpm dlx shadcn@latest add <componente>`.
- Los nombres de campos de `lib/api.ts` deben coincidir con la API. Cuando exista `backend/openapi.json` (ATT-3), de ahí se generarán los tipos.

Flujo de trabajo del repositorio: [`../docs/FLUJO_DE_DESARROLLO.md`](../docs/FLUJO_DE_DESARROLLO.md).
