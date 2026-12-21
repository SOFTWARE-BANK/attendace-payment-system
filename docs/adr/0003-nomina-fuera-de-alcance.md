# ADR-0003: Retirar el cálculo de nómina del alcance actual

- **Estado:** Aceptada y ampliada por [ADR-0007](0007-alcance-checador-lft.md): tampoco hay prenómina; la hace otro sistema.
- **Fecha:** 2026-12-16

## Contexto
El README original prometía "cálculo de nómina" y "datos listos para el cálculo salarial". El análisis del código (ver `specs/ATT-1-limpieza-y-reestructura/design.md`) mostró que la función `calculate_payroll` era un **prorrateo de pago bruto** y no una nómina:

- No calculaba impuestos, cuotas de seguridad social ni prestaciones.
- Usaba reglas laborales y constantes de otro país (209 horas mensuales, multiplicadores fijos de 1.5× y 0.5×).
- No tenía integración con ningún sistema contable ni de nómina; solo un CSV con columnas propias.
- Tenía defectos de cálculo (días de vacaciones de empleados por hora sin pago; descuento de faltas aplicado también a salarios mensuales).
- No existían requerimientos, reglas de negocio ni pruebas que la respaldaran.

## Decisión
Se **eliminan** el motor de cálculo (`calculate_payroll`), el endpoint `/attendance/payroll/calculate`, las tablas `payroll_runs` y `payroll_items` con sus routers y servicios, y la pantalla de Nómina.

El sistema pasa a ser un **proveedor de horas validadas** (asistencia aprobada, extras, retardos, faltas, vacaciones). La nómina, cuando se defina, será una capacidad nueva con su propia spec.

## Consecuencias
- El producto promete solo lo que hace; el README se corrige.
- Se pierde la demostración del flujo completo hasta nómina. Para recuperar el código: `git show <commit-anterior-a-ATT-1>:backend/services/attendance_engine.py`.
- Campos que nacieron para nómina y permanecen por ahora: `attendance_reasons.pay_effect`, `attendance_reasons.deduct_rate`, `employees.hourly_rate/monthly_salary/pay_type/pay_cycle` y `daily_attendances.offset_minutes`. Se decide su destino cuando se especifique la nómina (backlog B-10).
- La compensación de retardos con horas extra (`offset_late`) se conserva porque pertenece al banco de horas, pero su sentido final depende de la política de nómina (pregunta abierta).
- Las migraciones de Alembic autogeneradas incluían las tablas de nómina; se retiraron y queda pendiente generar una migración base nueva (backlog B-08).
