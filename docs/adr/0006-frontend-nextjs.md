# ADR-0006: Frontend en Next.js y solo en español

- **Estado:** Aceptada
- **Fecha:** 2026-12-20
- **Origen:** documento *Checador de asistencia LFT: requerimientos y arquitectura*, ADR-001 y RNF-10. Tarea ATT-2.
- **Sustituye:** la parte de frontend e idioma de [ADR-0002](0002-stack-conservado.md).

## Contexto
El documento aprobado define una sola aplicación web en Next.js para el portal del empleado y el panel de supervisores y RH. El repositorio tenía React 18 con Vite, `react-router-dom`, el SDK `@metagptx/web-sdk` de la plataforma donde se generó y una interfaz en coreano y español.

## Decisión
- `frontend/` pasa a **Next.js 16 con App Router** y React 19. Rutas en `src/app/`; cada pantalla vive en `src/views/` y se monta desde su `page.tsx`.
- Las pantallas son componentes cliente y se pintan después de montar (`app/providers.tsx`), porque dependen del navegador (persona elegida, fecha local).
- Cliente HTTP propio sobre `fetch` (`src/lib/api.ts`). Se elimina `@metagptx/web-sdk` (cierra B-05). En desarrollo, `next.config.mjs` reenvía `/api/*` al backend (`BACKEND_URL`); en producción lo hace Nginx.
- Se conservan Tailwind y los componentes de shadcn/ui (`src/components/ui`).
- Interfaz **solo en español de México**. Se conserva `t()` en `src/lib/i18n.ts` para no repetir textos.

## Consecuencias
- El despliegue del frontend necesita un proceso Node (`next start`) o una exportación estática; se decide en el despliegue (B-16).
- Se retiran las pantallas de aprobaciones, vacaciones y banco de horas (ver ADR-0007).
- No hay pruebas de frontend todavía (B-04).
