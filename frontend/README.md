# Frontend de TimeLedger

Next.js 16 (App Router) + React 19 + TypeScript + Tailwind + **shadcn/ui** (componentes en `src/components/ui`). Ver [ADR-0006](../docs/adr/0006-frontend-nextjs.md).

```powershell
pnpm install
$env:BACKEND_URL = "http://127.0.0.1:8000"   # opcional; es el valor por omisión
pnpm dev --port 3000
pnpm lint
pnpm typecheck
pnpm build && pnpm start
```

## Estructura de `src/`

| Carpeta | Contenido |
|---|---|
| `app/` | Rutas: `/` Inicio, `/checadas`, `/jornadas`, `/revision-lft`, `/parametros`, `/configuracion`. `layout.tsx`, `providers.tsx` (sesión y avisos) y `globals.css` |
| `views/` | Una pantalla por ruta (`Inicio`, `Checadas`, `Jornadas`, `RevisionLFT`, `Parametros`, `Configuracion`) |
| `components/` | `AppShell` (navegación y persona activa) y `ui/` (shadcn/ui) |
| `lib/` | `api.ts` (cliente `fetch` y tipos del dominio), `i18n.ts` (textos en español), `utils.ts` |
| `hooks/` | `useSession` (lista de empleados y persona activa, provisional hasta ATT-6) |

## Notas
- Todas las pantallas son componentes cliente y se pintan después de montar (`app/providers.tsx`).
- `next.config.mjs` reenvía `/api/*` al backend. En producción lo hará Nginx (documento §9.2).
- No hay pruebas de frontend todavía (backlog B-04).
