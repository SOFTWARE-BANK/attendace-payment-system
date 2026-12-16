# Aprobaciones (R-APR)

Origen: `backend/services/approval_flow.py`, `backend/routers/attendance.py` (`/approval/*`), pantalla `Approvals.tsx`.

## Tipos de documento

| `doc_type` | Prefijo del folio | Cubre | Etapa inicial |
|---|---|---|---|
| `daily_close` | `ATT` | Cierre diario de asistencia (por día y opcionalmente departamento) | `manager` |
| `leave_request` | `LEV` | Solicitud de vacaciones | `hr` |
| `weekend_work` | `HWD` | Solicitud de trabajo en fin de semana o festivo | `hr` |
| `overtime_convert` | `OTC` | Conversión de horas extra en descanso | `hr` |

Folio: `<prefijo>-<AAAAMMDDHHMMSS>`.

## Requerimientos

| ID | Requerimiento | Estado |
|---|---|---|
| R-APR-1 | Cuando el responsable de asistencia envía un cierre diario, el sistema debe crear un documento con los registros del día (y departamento) que estén en `draft` o `rejected`, marcarlos `submitted` y dejar el documento en la etapa `manager`, con la firma de asistencia ya registrada. | ✅ |
| R-APR-2 | Si no hay registros enviables, entonces el sistema debe responder 400 indicando que primero hay que liquidar. | ✅ |
| R-APR-3 | Cuando se aprueba el documento, el sistema debe avanzar de etapa en el orden `hr` → `manager` → `ceo`, guardando aprobador, fecha y comentario. | ✅ |
| R-APR-4 | El sistema debe permitir aprobar la etapa `hr` solo a rol `hr` o `ceo`; `manager` a `manager` o `ceo`; `ceo` solo a `ceo`. | ⚠️ El rol se toma del `actor_emp_no` que envía el cliente (H-07) |
| R-APR-5 | El sistema debe comprobar que el jefe que aprueba es el de ese departamento. | ⚠️ No se verifica (H-07) |
| R-APR-6 | Cuando el jefe aprueba un cierre diario, el sistema debe marcar sus registros `manager_approved`. | ✅ |
| R-APR-7 | Cuando el CEO aprueba un cierre diario, el sistema debe marcar los registros `ceo_approved` y bloquearlos (`locked`). | ✅ |
| R-APR-8 | Cuando el CEO aprueba una solicitud de vacaciones, trabajo en fin de semana o conversión, el sistema debe aplicar sus efectos (ver `vacaciones.md` y `horas-extra.md`). | ✅ |
| R-APR-9 | Cuando se rechaza un documento con motivo, el sistema debe marcarlo `rejected` guardando quién y por qué. | ✅ |
| R-APR-10 | Si no se da motivo de rechazo, entonces el sistema debe responder 400. | ✅ |
| R-APR-11 | Cuando se rechaza un cierre diario, el sistema debe devolver sus registros a `rejected` y desbloquearlos. | ✅ |
| R-APR-12 | Si el documento ya fue resuelto, entonces el sistema debe rechazar una nueva aprobación o rechazo con 400. | ✅ |
| R-APR-13 | El folio debe ser único. | ⚠️ Tiene resolución de un segundo; dos documentos en el mismo segundo colisionan (H-08) |
| R-APR-14 | Cuando un registro del cierre se ajusta o se vuelve a liquidar mientras el documento está pendiente, el sistema debe mantener coherente el estado del registro y del documento. | ⚠️ Pueden divergir (H-05) |

## Máquina de estados de `daily_attendances.confirm_status`

```
draft ──enviar──▶ submitted ──jefe──▶ manager_approved ──CEO──▶ ceo_approved (locked)
  ▲                    │                      │
  └──── rejected ◀─────┴──────── rechazo ─────┘
```
