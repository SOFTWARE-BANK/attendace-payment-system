# Banco de horas extra (R-HEX)

Origen: `backend/services/attendance_engine.py` (`overtime_balance`, `earn_overtime`, `offset_late`), `backend/routers/attendance.py` (`/overtime/*`), `approval_flow._apply_convert`, modelo `overtime_banks`, pantalla `OvertimeBank.tsx`.

Movimientos (`txn_type`): `earn` (+), `convert_leave` (−), `offset_late` (−).

| ID | Requerimiento | Estado |
|---|---|---|
| R-HEX-1 | El saldo del banco de un empleado debe ser la suma de los minutos de sus movimientos que no estén `rejected`. | ✅ |
| R-HEX-2 | Cuando se acumula un día (`/overtime/earn`), el sistema debe crear un movimiento `earn` por cada registro `ceo_approved` de ese día con extra + festivo > 0 minutos, con el saldo resultante. | ✅ |
| R-HEX-3 | Si ya existe un movimiento `earn` de ese empleado y día, entonces el sistema no debe crear otro. | ✅ |
| R-HEX-4 | Cuando se solicita convertir minutos en descanso, el sistema debe crear un movimiento `convert_leave` negativo en `draft`, calcular los días como minutos / 480 (2 decimales) y enviarlo a aprobación en la etapa `hr`. | ✅ |
| R-HEX-5 | Si los minutos son 0 o negativos, o superan el saldo, entonces el sistema debe responder 400 con el saldo disponible. | ✅ |
| R-HEX-6 | Cuando el CEO aprueba la conversión, el sistema debe sumar los días al saldo de vacaciones tipo `converted` del año actual (creándolo si no existe). | ✅ |
| R-HEX-7 | Cuando se rechaza la conversión, el sistema debe devolver los minutos al saldo (el movimiento queda `rejected`). | ✅ |
| R-HEX-8 | Cuando se compensa un retardo (`/overtime/offset_late`), el sistema debe usar min(minutos pedidos, retardo pendiente, saldo) del banco, registrar un movimiento `offset_late` negativo y aumentar `offset_minutes` del registro de asistencia. | ✅ |
| R-HEX-9 | Si el registro está bloqueado, no tiene retardo pendiente o el saldo es 0, entonces el sistema debe responder 400. | ✅ |
| R-HEX-10 | La compensación de un retardo debe cambiar el pago del empleado. | ❓ Solo existía en el cálculo de nómina retirado (ADR-0003). Hoy solo ajusta `offset_minutes` |
| R-HEX-11 | La conversión debe validar el saldo otra vez al aprobarse. | ⚠️ No: solo se valida al solicitar (H-13) |

## Nota de diseño
Para acumular, el registro debe estar aprobado por el CEO (bloqueado); para compensar un retardo, el registro no debe estar bloqueado. Por eso solo se pueden compensar retardos pendientes de aprobación con horas ganadas en **otros** días ya aprobados.
