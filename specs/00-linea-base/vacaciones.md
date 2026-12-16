# Vacaciones y trabajo en fin de semana (R-VAC)

Origen: `backend/routers/attendance.py` (`leave/apply`, `weekend/apply`), `backend/services/approval_flow.py` (`_apply_leave`, `_apply_weekend`), modelos `leave_balances`, `leave_requests`, `weekend_work_requests`, pantalla `LeaveManagement.tsx`.

## Saldos

| ID | Requerimiento | Estado |
|---|---|---|
| R-VAC-1 | El sistema debe mantener un saldo por empleado, año y tipo (`annual`, `sick`, `converted`) con días otorgados, usados, pendientes y convertidos. | ✅ |
| R-VAC-2 | El saldo disponible debe ser otorgados − usados − pendientes. | ✅ |
| R-VAC-3 | El sistema debe calcular los días otorgados según la antigüedad. | ⚠️ No: se capturan a mano o vienen de datos de ejemplo (B-11) |

## Solicitud de vacaciones

| ID | Requerimiento | Estado |
|---|---|---|
| R-VAC-4 | Cuando se solicitan vacaciones con fechas válidas, el sistema debe crear la solicitud, sumar sus días a `pending_days` y enviarla a aprobación en la etapa `hr`. | ✅ |
| R-VAC-5 | Si la fecha final es anterior a la inicial, o falta la fecha, o falta el empleado, entonces el sistema debe responder 400. | ✅ |
| R-VAC-6 | Si el saldo disponible es menor que los días pedidos, o no existe saldo del año y tipo, entonces el sistema debe responder 400 con el saldo restante. | ✅ |
| R-VAC-7 | El sistema debe contar medio día (`am`/`pm`) como 0.5 días. | ✅ |
| R-VAC-8 | El sistema debe contar solo los días laborables del periodo pedido. | ⚠️ Cuenta días naturales, fines de semana incluidos (H-10) |
| R-VAC-9 | Cuando el CEO aprueba, el sistema debe pasar la solicitud a `approved`, sumar los días a `used_days`, restarlos de `pending_days` y marcar como `leave` los registros de asistencia no bloqueados del rango. | ✅ |
| R-VAC-10 | Cuando se rechaza una solicitud, el sistema debe liberar sus días de `pending_days`. | ⚠️ No los libera (H-11) |
| R-VAC-11 | Cuando se liquida un día cubierto por una solicitud aprobada, el sistema debe registrar `leave` (ver R-ASI-17). | ✅ |
| R-VAC-12 | Si una solicitud abarca dos años, entonces el sistema debe repartir los días entre los saldos de cada año. | ⚠️ Descuenta todo del año de inicio (H-12) |

## Trabajo en sábado, domingo o festivo

| ID | Requerimiento | Estado |
|---|---|---|
| R-VAC-13 | Cuando se solicita trabajo en un día no hábil, el sistema debe crear la solicitud con horas previstas (def. 09:00–14:00), factor de prima (def. 1.5) y enviarla a aprobación en la etapa `hr`. | ✅ |
| R-VAC-14 | Si el día es hábil, entonces el sistema debe responder 400. | ✅ |
| R-VAC-15 | Cuando el CEO aprueba, el sistema debe buscar el registro de asistencia de ese día; si existe, marcarlo `holiday_work` con `holiday_minutes` = minutos trabajados, y anotar los minutos reales y si coincidió con una marcación (`matched`). | ✅ |
| R-VAC-16 | Si no hay registro de asistencia ese día al aprobar, entonces el sistema debe aprobar la solicitud con `matched = false`. | ✅ |

## Modelo de estados de la solicitud
`draft` → `pending` (al enviarse) → `approved` | `rejected`.
