<!-- Título del PR = formato de commit: tipo(alcance): descripción. Ej: fix(asistencia): descartar marcaciones duplicadas -->

Tarea: ATT-
Spec: specs/ATT-XXX-nombre/   <!-- o "ninguna" solo si la clase es Menor -->
Clase: Menor | Bajo | Alto    <!-- deja solo una -->
Requerimientos: <!-- ej. R2.1, R2.3 de specs/00-linea-base/asistencia.md -->

## Qué cambia y por qué
<!-- Dos o tres líneas, en palabras sencillas -->

## Cómo se probó
- [ ] Escribí las pruebas primero (TDD) y vi que fallaban antes del código
- [ ] `pytest` del backend en verde en local
- [ ] `pnpm lint && pnpm build` del frontend en verde en local
- [ ] Probado con un lector Hikvision real (si toca la ingesta)

## Contrato de la API
- [ ] No toca la API
- [ ] Toca la API: documentada en OpenAPI y `backend/openapi.json` actualizado
- [ ] Rompe el contrato: lleva `BREAKING CHANGE` y la etiqueta `contrato-aprobado`

## Seguridad y datos
- [ ] Sin secretos, contraseñas ni datos reales de empleados en el código o los logs
- [ ] Idempotencia revisada si recibe eventos de los lectores
- [ ] Specs de `specs/00-linea-base/` actualizadas si cambió un comportamiento existente

## Solo clase Alto
**Plan de reversa:** <!-- cómo se deshace si falla en producción -->
**Segundo revisor:** <!-- persona -->

## Revisión
- [ ] Pasé el revisor-frío (agente) y atendí sus observaciones
- [ ] Revisé yo mismo cada línea que escribió Claude Code
