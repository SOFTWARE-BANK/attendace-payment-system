# Asistencia (R-ASI)

Origen: `backend/services/attendance_engine.py` (`extract_pairs`, `compute_metrics`, `decide_status`, `settle_date`), `backend/routers/attendance.py` (`settle`, `settle_range`, `adjust`), pantalla `DailyAttendance.tsx`.

## Extracción de entrada y salida

| ID | Requerimiento | Estado |
|---|---|---|
| R-ASI-1 | Cuando se liquida un día, el sistema debe considerar las marcaciones con `event_time` entre las 00:00 y las 24:00 de ese día. | ✅ |
| R-ASI-2 | El sistema debe tomar como entrada la primera marcación `IN` del día; si no hay `IN`, la primera marcación de cualquier tipo. | ✅ |
| R-ASI-3 | El sistema debe tomar como salida la última marcación del día (de cualquier tipo). | ⚠️ Una jornada con solo marcaciones `IN` toma la última `IN` como salida (H-02) |
| R-ASI-4 | Si la salida no es posterior a la entrada (p. ej. una sola marcación), entonces el sistema debe dejar la salida vacía. | ✅ |
| R-ASI-5 | Cuando una jornada cruza la medianoche, el sistema debe unir entrada y salida en un mismo registro. | ⚠️ No: parte la jornada por día calendario (H-03) |

## Cálculo de minutos (`compute_metrics`)

Parámetros por empleado: `std_start` (def. 09:00), `std_end` (def. 18:00), `break_minutes` (def. 60), `grace_minutes` (def. 0).

| ID | Requerimiento | Estado |
|---|---|---|
| R-ASI-6 | En día hábil, el sistema debe calcular los minutos programados como (`std_end` − `std_start`) − descanso; en sábado, domingo y festivo, 0. | ✅ |
| R-ASI-7 | Cuando hay entrada y salida, el sistema debe calcular los minutos trabajados como (salida − entrada) − descanso, descontando el descanso solo si la jornada bruta supera 240 minutos. | ✅ |
| R-ASI-8 | Cuando la entrada es posterior a `std_start`, el sistema debe calcular el retardo como (minutos de atraso − tolerancia); si el atraso no supera la tolerancia, el retardo es 0. | ✅ |
| R-ASI-9 | Cuando la salida es anterior a `std_end`, el sistema debe calcular la salida anticipada como la diferencia en minutos (sin tolerancia). | ✅ |
| R-ASI-10 | En día hábil, el sistema debe calcular los minutos extra como max(trabajados − programados, 0). | ✅ |
| R-ASI-11 | El sistema debe contar como nocturnos los minutos trabajados entre las 22:00 y las 06:00. | ✅ |
| R-ASI-12 | En sábado y domingo, el sistema debe registrar todos los minutos trabajados como `holiday_minutes` y 0 como extra. | ✅ |
| R-ASI-13 | El sistema debe tratar como festivo un día entre semana que sea feriado oficial. | ⚠️ No hay calendario de festivos (B-12) |

## Estado del día (`decide_status`)

| ID | Requerimiento | Estado |
|---|---|---|
| R-ASI-14 | Si un empleado activo no tiene marcación en un día hábil y no tiene vacaciones aprobadas, entonces el sistema debe registrar `absent` con motivo `ABSENT`. | ✅ |
| R-ASI-15 | Si hay marcación en sábado o domingo, entonces el sistema debe registrar `holiday_work` con motivo `HOLIDAY_WORK` y anotar si había solicitud aprobada. | ✅ |
| R-ASI-16 | Si hay retardo, el sistema debe registrar `late` (motivo `LATE_TRAFFIC`); si solo hay salida anticipada, `early_leave`; si no, `normal`. | ✅ |
| R-ASI-17 | Si existe una solicitud de vacaciones aprobada que cubre el día, entonces el sistema debe registrar `leave`, con retardo y salida anticipada en 0 y 480 minutos programados si estaban en 0. | ✅ |
| R-ASI-18 | Si en sábado o domingo no hay marcación ni solicitud aprobada, entonces el sistema no debe crear registro. | ✅ |
| R-ASI-19 | El sistema debe omitir los empleados con `active = false`. | ✅ |
| R-ASI-20 | El sistema debe registrar `business_trip` automáticamente para una comisión de trabajo. | ⚠️ Solo existe como motivo manual; no hay solicitud de comisión |
| R-ASI-21 | El sistema debe omitir en la liquidación a quien aún no había sido contratado (`hire_date` futura). | ⚠️ No lo verifica: genera `absent` (H-04) |

## Liquidar de nuevo y ajustes manuales

| ID | Requerimiento | Estado |
|---|---|---|
| R-ASI-22 | Cuando se liquida un día que ya tiene registros, el sistema debe recalcular los no bloqueados y omitir los que están bloqueados o `ceo_approved`. | ✅ |
| R-ASI-23 | Cuando se vuelve a liquidar un registro ya enviado a aprobación, el sistema debe conservar su estado de aprobación. | ⚠️ Lo reinicia a `draft` (H-05) |
| R-ASI-24 | Si un registro fue ajustado a mano (`adjusted`), entonces al recalcular el sistema debe conservar sus horas de entrada y salida y recalcular los minutos con ellas. | ✅ |
| R-ASI-25 | Cuando se liquida un registro `rejected`, el sistema debe devolverlo a `draft`. | ✅ |
| R-ASI-26 | Cuando alguien ajusta entrada, salida o motivo (`POST /attendance/adjust`), el sistema debe recalcular los minutos, marcar el registro como ajustado, guardar quién y cuándo en `adjust_history` y devolver a `draft` los registros `rejected`, `submitted` o `manager_approved`. | ✅ |
| R-ASI-27 | Si el registro está bloqueado, entonces el sistema debe rechazar el ajuste con 400. | ✅ |
| R-ASI-28 | Solo debe poder ajustar el responsable de asistencia. | ⚠️ No se verifica quién ajusta (H-07) |
| R-ASI-29 | Cuando se liquida un rango (`settle_range`), el sistema debe liquidar cada día en orden y devolver los totales. | ✅ |

## Motivos usados (catálogo `attendance_reasons`)
`NORMAL`, `LATE_TRAFFIC`, `EARLY_LEAVE`, `ABSENT`, `ANNUAL`, `SICK`, `CONVERTED_OFF`, `HOLIDAY_WORK`. Otros (`LATE_PERSONAL`, `BUSINESS_TRIP`) existen en el catálogo pero solo se asignan a mano.

## Criterios de aceptación para ATT-2 (pruebas)
Cada fila ✅ de esta tabla se convierte en una prueba de `backend/tests/test_asistencia_*.py` con el ID en el nombre. Las filas ⚠️ se convierten en pruebas que **fallan** hasta que su hallazgo se corrija.
