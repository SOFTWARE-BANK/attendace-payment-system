# Flujo de desarrollo de TimeLedger (contrato del equipo)

| | |
|---|---|
| **Estado** | Vigente desde ATT-1. Adaptado del kit `mes-repo-kit` |
| **Aplica a** | `backend/`, `frontend/`, `docs/`, `specs/` y a Claude Code cuando trabaja en nombre de una persona |

Este documento es el contrato. Se cambia solo con un PR aprobado por el líder técnico. Lo que se pueda hacer cumplir con una máquina (CI, hooks, protección de ramas) se hace con una máquina; lo demás se revisa en el PR.

Lo marcado **[pendiente]** aún no está implementado y tiene su tarea en `specs/backlog.md`.

---

## 1. Las reglas de oro

1. **Todo cambio nace de una tarea con número** (`ATT-12`) y va en **su propia rama**.
2. **Primero la spec, luego las pruebas, luego el código.** Qué tan completa debe ser la spec depende de la clase del cambio (§4).
3. **TDD siempre:** se escribe la prueba que falla antes del código que la hace pasar.
4. **Nada entra a `main` sin un PR** y con todos los checks en verde. Nadie hace push directo a `main`.
5. **El nivel de revisión depende del riesgo** del cambio.
6. **Backend y frontend solo se hablan por la API REST.** No se comparte código entre ambos; el contrato es OpenAPI.
7. **La API está documentada** y `backend/openapi.json` se versiona **[pendiente: ATT-9]**.
8. **Los commits y las ramas siguen el formato** de §7 y §8.
9. **Nunca se prueba con datos reales de empleados** ni contra producción.
10. **Quien abre el PR es responsable del cambio**, aunque lo haya escrito Claude Code.

---

## 2. Estructura del repositorio (monorepo)

```
attendace-payment-system/
├── backend/            # FastAPI: routers/ services/ models/ core/ + tests/
├── frontend/           # Next.js + shadcn/ui
├── docs/               # este contrato, arquitectura y ADRs
│   └── adr/            # decisiones de arquitectura (una por archivo)
├── specs/              # especificaciones (SDD)
│   ├── _plantilla/     # requirements.md, design.md, tasks.md
│   ├── 00-linea-base/  # lo que el sistema hace HOY, por módulo
│   ├── backlog.md      # pendientes y trabajos futuros
│   └── ATT-<n>-<resumen>/   # una carpeta por cambio
├── .github/            # CI, plantilla de PR, CODEOWNERS
├── .claude/agents/     # agentes de Claude Code compartidos
├── CLAUDE.md           # reglas que Claude Code lee en cada sesión
└── README.md
```

La decisión de mantener un monorepo está en [`docs/adr/0001-monorepo.md`](adr/0001-monorepo.md).

---

## 3. El flujo paso a paso

| # | Paso | Qué sale de este paso |
|---|---|---|
| 1 | **Tarea** | `ATT-12` con requerimientos ligados (`specs/00-linea-base/...`) y clase asignada |
| 2 | **Spec** (requirements → design → tasks) | Carpeta `specs/ATT-12-.../` (§5) |
| 3 | **Revisión de spec** | Agente `revisor-frio` y, si es clase Alto, aprobación humana. Si no se aprueba, vuelve al paso 2 |
| 4 | **Pruebas primero (rojo)** | Pruebas que fallan por la razón correcta, en un commit `test(...)` |
| 5 | **Implementación (verde y refactor)** | Código mínimo que pasa las pruebas, y luego limpieza |
| 6 | **Checks locales** | `ruff`, `pytest`, `pnpm lint`, `pnpm build` en verde |
| 7 | **PR y CI** | PR con la plantilla completa y checks en verde |
| 8 | **Revisión del PR** | `revisor-frio` y revisión humana según la clase |
| 9 | **Merge a `main`** | Squash merge |
| 10 | **Actualizar la línea base** | Si cambió un comportamiento, se actualiza `specs/00-linea-base/` en el mismo PR |

---

## 4. Clasificación de cada cambio

Si hay duda entre dos clases, se elige la más alta.

| Clase | Qué incluye | Documento previo | Pruebas | Revisión |
|---|---|---|---|---|
| **Menor** | Texto, comentario, documentación, cambio que no altera el comportamiento | Ninguno | Las existentes siguen en verde | 1 revisor |
| **Bajo** | Pantalla o reporte de solo lectura, filtros, cambios visuales, textos nuevos | Spec ligera | Pruebas nuevas con TDD | 1 revisor |
| **Alto** | Escribe asistencia o cambia la revisión LFT; cambia el contrato de la API; autenticación, roles y permisos; ingesta de lectores; esquema de la base de datos; cálculo de horas | Spec completa **aprobada antes** de programar | Unitarias, integración y de contrato; plan de reversa en el PR | 2 revisores (o 1 + `revisor-frio` mientras el equipo sea de una persona, anotado en el PR) |

---

## 5. Specs (SDD)

Una spec es una carpeta en `specs/` con el nombre de la rama sin el tipo: `specs/ATT-12-descartar-marcaciones-duplicadas/`. Usa `specs/_plantilla/`.

| Archivo | Contenido | Obligatorio en |
|---|---|---|
| `requirements.md` | Requerimientos en formato **EARS** con ID | Bajo (corto) y Alto |
| `design.md` | Contrato de la API, modelos de datos, flujo, errores, pruebas y reversa | Alto |
| `tasks.md` | Tareas ordenadas, cada una con su prueba primero | Bajo y Alto |

**Formato EARS:** *Cuando* `<evento>`, el sistema debe `<respuesta>` · *Mientras* `<estado>`… · *Si* `<condición no deseada>`, entonces…

**Línea base (`specs/00-linea-base/`).** Describe lo que el sistema hace hoy, un archivo por módulo, con IDs de requerimiento estables (`R-ASI-3`). Cada requerimiento lleva un estado: ✅ implementado y verificado en el código, ⚠️ implementado con defecto conocido, ❓ no verificado. Una spec de cambio **referencia** esos IDs y, al terminar, actualiza el archivo de la línea base.

---

## 6. TDD y pruebas

1. **Rojo:** se escribe la prueba y se comprueba que **falla por la razón esperada**. Commit `test(...)`.
2. **Verde:** el mínimo código que la hace pasar. Commit `feat(...)` o `fix(...)`.
3. **Refactor:** se limpia con las pruebas en verde. Commit `refactor(...)`.
4. Un **bug** se corrige escribiendo primero la prueba que lo reproduce.
5. No se borra ni se debilita una prueba para que pase el CI.
6. Cada prueba lleva el ID del requerimiento: `test_r_asi_3_marcacion_unica_no_genera_salida`.

| Capa | Herramienta | Qué se prueba |
|---|---|---|
| Backend, lógica pura | `pytest` | Motor de asistencia (`compute_metrics`, `extract_pairs`) y revisión LFT (`review_week`, `classify_shift`) |
| Backend, API | `pytest` + `httpx` + PostgreSQL temporal (`timeledger_test_*`, migrada con Alembic) | Endpoints, validaciones, idempotencia, permisos |
| Frontend | Vitest + Testing Library **[pendiente]** | Lógica de formato y componentes críticos |
| Integración con lectores | Pruebas con payloads Hikvision de ejemplo (sin red) | Que el parser produce los registros esperados |

---

## 7. Ramas

`main` es la única rama permanente y siempre debe poder arrancar. Formato: `<tipo>/ATT-<n>-<resumen-con-guiones>`.
Tipos: `feat`, `fix`, `test`, `refactor`, `docs`, `chore`, `hotfix`. Vida corta (~3 días hábiles), se actualiza con `git rebase origin/main`, se borra al unir. Prohibido: push directo a `main`, `push --force` sobre `main`, ramas sin número de tarea.

## 8. Commits

Conventional Commits en español:

```
<tipo>(<alcance>): <descripción en minúsculas, máx. 72>

<cuerpo opcional: qué y por qué>

Refs: ATT-12
Req: R-ASI-3
BREAKING CHANGE: <solo si rompe el contrato de la API>
```

Tipos: `feat fix test docs refactor perf build ci chore revert spec`. Una idea por commit; primero `test(...)`, luego `feat(...)`/`fix(...)`. El PR se une con **squash**, así que su título cumple el mismo formato.

## 9. Pull requests

Se abre con la plantilla `.github/pull_request_template.md` completa (Tarea, Spec, Clase). Máximo ~400 líneas cambiadas sin contar archivos generados. Un PR no se aprueba a sí mismo. Para unir: checks en verde, aprobaciones según la clase, rama al día.

## 10. Documentación de la API

1. Todo endpoint lleva `summary`, `description`, modelo de petición y de respuesta y errores. Rutas bajo `/api/v1/`.
2. `backend/openapi.json` se versiona y el CI falla si no coincide con el código **[pendiente: ATT-9]**.
3. Un cambio que rompe se hace con `BREAKING CHANGE` y etiqueta `contrato-aprobado` **[pendiente: comparación automática, ATT-9]**.
4. Errores con formato único `{ "codigo", "mensaje", "detalle" }` **[pendiente: hoy la API devuelve `{"detail": ...}` de FastAPI]**.
5. Los eventos que llegan de lectores llevan un identificador único para que un reintento no duplique **[pendiente: ATT-4]**.

## 11. Entornos, datos y secretos

- `dev` (PostgreSQL 16 con Docker Compose) y `prod` (PostgreSQL 16). Todo cambio de esquema va en una migración de Alembic; el CI corre `alembic check` (ADR-0008). No se copia información real de empleados a dev ni a pruebas.
- Secretos solo en `backend/.env` (ignorado) o en un gestor de secretos. `gitleaks` corre en el hook y en el CI.
- Swagger UI (`/docs`) apagado en producción **[pendiente]**.

## 12. Lo que el CI revisa

| Revisión | Falla si... |
|---|---|
| Título del PR, commits y rama | No cumplen el formato |
| Metadatos del PR | Falta `Tarea:`, `Spec:` o `Clase:` |
| Backend: `pytest`, `pip-audit` | Alguna prueba falla o hay dependencias vulnerables |
| Backend: `ruff` | **Informativo** hasta cerrar ATT-9 (el código heredado aún no pasa). El hook de pre-commit sí lo exige en los archivos que se tocan |
| Frontend: `pnpm lint`, `tsc`, `pnpm build` | Alguno falla |
| Secretos (`gitleaks`) | Encuentra algo |

**Protección de `main` (se configura una vez en GitHub):** PR obligatorio, checks obligatorios, bloquear push directo y force push (también a administradores), solo squash merge, historial lineal.

## 13. Uso de Claude Code

1. `CLAUDE.md` resume este contrato y Claude Code lo lee en cada sesión.
2. El agente `revisor-frio` (`.claude/agents/revisor-frio.md`) revisa specs y PRs con contexto limpio. Se **suma** a la revisión humana, no la reemplaza.
3. Claude Code **puede**: escribir specs, pruebas e implementación, refactorizar y preparar el PR.
4. Claude Code **no puede**: unir PRs, hacer push a `main`, cambiar la protección de ramas, tocar secretos o producción, ni quitar o debilitar pruebas.
5. Quien abre el PR revisa línea por línea lo que escribió Claude Code.

## 14. Definition of Ready / Done

**Listo para empezar:** tarea con número, clase asignada, requerimientos ligados, spec aprobada si la clase lo pide.

**Hecho:**
- [ ] Spec cumplida y pruebas escritas primero
- [ ] Checks del CI en verde
- [ ] API documentada y `openapi.json` actualizado (si aplica)
- [ ] Línea base (`specs/00-linea-base/`) actualizada si cambió un comportamiento
- [ ] Aprobaciones completas según la clase
- [ ] Rama borrada y tarea cerrada

## 15. Excepciones

Una excepción la autoriza el líder técnico, por escrito en el PR, con el motivo. Si una excepción se repite, se cambia la regla.
