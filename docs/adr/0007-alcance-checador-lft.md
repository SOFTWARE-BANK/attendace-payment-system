# ADR-0007: El sistema es un checador de asistencia LFT; se retiran aprobaciones, vacaciones y banco de horas

- **Estado:** Aceptada
- **Fecha:** 2026-12-20
- **Origen:** documento *Checador de asistencia LFT*, §2.3 y ADR-004. Tarea ATT-2.

## Contexto
SJF MEX tendrá dos checadores: uno ligado a prenómina y este, que registra la jornada y la revisa contra la LFT reformada (DOF 1/05/2026, vigente desde el 1/01/2027). El repositorio traía, de su origen, un circuito de aprobación con CEO, vacaciones, trabajo en fin de semana y un banco de horas extra que convertía extra en descanso o compensaba retardos.

## Decisión
- Se **retiran** endpoints, tablas, servicios y pantallas de: aprobaciones (`approvals`, `approval_flow.py`), vacaciones (`leave_balances`, `leave_requests`), trabajo en fin de semana (`weekend_work_requests`) y banco de horas (`overtime_banks`).
- El sistema mide **horas, no pesos**: ordinarias, dobles, triples, día de descanso trabajado y domingos, con alertas de la LFT (`services/legal_review.py`).
- Los parámetros de la ley viven en la tabla `legal_parameters`, un registro por año de 2027 a 2030.

## Por qué el banco de horas no se conserva
Con los arts. 66 y 68 el tiempo extra se paga; cambiarlo por descanso o usarlo para compensar retardos puede no sostenerse ante la autoridad. Queda fuera hasta que el asesor laboral diga lo contrario.

## Consecuencias
- En bases existentes las tablas retiradas quedan sin uso hasta la migración base de Alembic (B-08). No se borran datos.
- Los campos `confirm_status`, `approval_id`, `leave_request_id`, `offset_minutes` y `locked` de `daily_attendances` quedan sin uso hasta el cierre de periodo (RH-05).
- El código retirado se recupera del historial de git si hiciera falta.
