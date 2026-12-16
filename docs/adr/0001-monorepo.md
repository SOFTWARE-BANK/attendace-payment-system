# ADR-0001: Mantener un monorepo con frontera estricta entre backend y frontend

- **Estado:** Aceptada
- **Fecha:** 2026-12-16
- **Decide:** líder técnico (Christopher)

## Contexto

El proyecto nació como un monolito generado: backend (FastAPI) y frontend (React/Vite) en el mismo repositorio, bajo `app/`. Hay que decidir si se separan en dos proyectos independientes antes de empezar el ciclo de desarrollo con specs, TDD y agentes.

Hechos relevantes:

- Ya son dos aplicaciones desplegables por separado. El frontend solo habla con el backend por HTTP (`/api/v1`); no comparten código.
- Hay una sola persona liderando y los agentes de IA trabajan sobre ambos lados. No hay equipos distintos.
- El frontend está acoplado al **forma exacta** de la API: consume tablas genéricas (`/api/v1/entities/*`) y endpoints de dominio con nombres de campos fijos. En el historial del proyecto aparecen fallos de pantalla en blanco causados por desajustes de nombres de campos entre ambos lados.
- El contrato aún no está escrito (no hay `openapi.json` versionado ni pruebas de contrato) y va a cambiar mucho mientras se definen requerimientos.

## Opciones

| | Monorepo con frontera estricta | Dos repositorios |
|---|---|---|
| Un cambio de contrato (campo nuevo en la API + pantalla) | **Un PR, una spec, una revisión** | Dos PRs coordinados, orden de merge obligatorio |
| Specs y línea base | **Una sola fuente de verdad** (`specs/`) | Duplicadas o en un tercer repo |
| Contexto para agentes de IA | **Un solo `CLAUDE.md`, ven ambos lados** | Cada agente ve la mitad; se pierde el contrato |
| CI | Un workflow con trabajos por carpeta | Dos workflows, más configuración |
| Despliegue independiente | Posible (cada carpeta tiene su build) | Natural |
| Equipos con permisos distintos | CODEOWNERS por carpeta | Natural |
| Versionado del contrato | Implícito (misma versión del commit) | Hay que versionarlo y mantener compatibilidad |

## Decisión

**Mantener el monorepo.** Separar por carpeta, no por repositorio, y hacer la frontera explícita:

1. Estructura plana en la raíz: `backend/` y `frontend/` (se sale de `app/`).
2. **Prohibido compartir código** entre ambos. La única frontera es la API REST y su contrato OpenAPI (`backend/openapi.json`, pendiente en ATT-3).
3. Cada lado tiene sus propias dependencias, su propio lint, sus pruebas y su build, ejecutables sin el otro.
4. `CODEOWNERS` y el CI tienen reglas por carpeta, de modo que separar después sea mecánico.
5. Specs y documentación viven en la raíz (`specs/`, `docs/`) porque describen el sistema completo.

## Cuándo revisar esta decisión

Separar en dos repositorios si ocurre cualquiera de estas:

- Dos equipos distintos con ritmos de entrega o permisos distintos.
- Un segundo cliente de la API (aplicación móvil, quiosco, integración externa) que obligue a versionar el contrato.
- El backend se despliega a una cadencia muy distinta a la del frontend, o se publica la API a terceros.
- El tiempo de CI de una mitad empieza a frenar a la otra de forma sostenida.

El camino de salida es barato mientras se respete la regla 2 (sin código compartido): `git subtree split` por carpeta.

## Consecuencias

- Un solo flujo de trabajo y un solo contrato para ambas capas.
- Hay que disciplinar la frontera a mano hasta que el contrato esté automatizado (ATT-3).
- El `.gitignore`, los scripts y el README dejan de referirse a `app/`.
