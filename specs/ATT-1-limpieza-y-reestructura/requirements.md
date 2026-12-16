# ATT-1: Limpieza y reestructura del proyecto

- **Clase:** Alto (elimina funciones, cambia la estructura del repositorio y define el flujo de trabajo)
- **Requerimientos de la línea base:** todas las de `specs/00-linea-base/` (ninguna debe cambiar de comportamiento, salvo nómina)
- **Autor:** Claude Code, a petición de Christopher   **Aprobó:** pendiente de revisión humana

## Contexto
El proyecto se generó sin requerimientos, casos de uso ni supervisión técnica, y mezclaba funciones útiles (asistencia, aprobaciones, vacaciones, banco de horas, ingesta de lectores) con código de plantilla sin relación con el dominio (cobros con Stripe, IA, almacenamiento de objetos, despliegue en AWS Lambda, blog con SEO) y con una nómina que el README sobrevaloraba. Se necesita un punto de partida claro para trabajar con specs, TDD y agentes.

## Requerimientos

- **R1.1** El repositorio debe contener solo código que sirva a asistencia, aprobaciones, vacaciones, banco de horas, ingesta de lectores, datos maestros, tablero y acceso.
- **R1.2** El comportamiento de los módulos conservados no debe cambiar: la limpieza solo elimina y reordena.
- **R1.3** El código debe estar organizado en `backend/` y `frontend/` en la raíz, sin la carpeta intermedia `app/`.
- **R1.4** El sistema debe prometer solo lo que hace: el README y la documentación no deben mencionar nómina, integraciones ni funciones que no existan.
- **R1.5** Cada módulo conservado debe tener su comportamiento documentado en `specs/00-linea-base/` con requerimientos verificables, estado y hallazgos.
- **R1.6** Debe existir el flujo de trabajo del kit (CLAUDE.md, CI, hooks, plantilla de PR, agente revisor, plantillas de spec) adaptado a este proyecto.
- **R1.7** Debe quedar registrada la decisión monolito/separación y las demás decisiones de arquitectura (ADR).
- **R1.8** Debe existir un backlog con pendientes, hallazgos y trabajo futuro.
- **R1.9** El frontend debe seguir pasando `lint`, verificación de tipos y `build` tras la limpieza.
- **R1.10** Si algo no se pudo verificar ejecutándolo, entonces la documentación debe decirlo.

## Fuera de alcance
- Corregir hallazgos `H-xx`, agregar pruebas o autenticación (ATT-2 en adelante).
- Reemplazar el SDK de la plataforma o el CRUD genérico duplicado.
- Cambiar el idioma de los textos del dominio.
- Crear el conector con los lectores.
- Escribir una nómina nueva.

## Criterios de aceptación
- [x] Sin referencias a Stripe, IA, almacenamiento, Lambda, blog ni nómina en el código ni en los textos de la interfaz (`grep`). Excepción deliberada: los campos de datos heredados `pay_type`, `pay_cycle`, `pay_effect`, `hourly_rate`, `monthly_salary` y sus etiquetas de formulario (`Salario`, `Ciclo de pago`), que se conservan hasta B-10.
- [x] `frontend`: `pnpm lint`, `tsc --noEmit` y `pnpm build` en verde.
- [ ] `backend`: arranca y `/docs` responde — **no verificado** (no había Python; ver `design.md` §Verificación).
- [x] `git status` muestra solo eliminaciones, movimientos y archivos de documentación/flujo nuevos, más las ediciones listadas en `design.md`.
- [x] Revisión con el agente `revisor-frio`: sin bloqueos; sus observaciones se atendieron en el commit de seguimiento.
- [ ] Revisión humana de la lista de eliminados.
