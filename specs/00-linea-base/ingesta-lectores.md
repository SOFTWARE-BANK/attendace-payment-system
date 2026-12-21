# Ingesta de lectores (R-ING)

Origen: `backend/routers/attendance.py` (`import_logs`, `seed_demo_logs`), `backend/models/access_logs.py`, pantalla `AccessLogs.tsx`.

## Alcance verificado
Solo existe el **extremo de recepción** en este repositorio. No hay código que consulte al lector (ver [ADR-0004](../../docs/adr/0004-ingesta-de-lectores.md)).

## Requerimientos

| ID | Requerimiento | Estado |
|---|---|---|
| R-ING-1 | Cuando se recibe `POST /api/v1/attendance/import_logs` con una lista de marcaciones, el sistema debe guardar cada una en `access_logs` y responder cuántas insertó y cuántas omitió. | ✅ |
| R-ING-2 | Si la lista de marcaciones está vacía, entonces el sistema debe responder 400. | ✅ |
| R-ING-3 | Cuando una marcación trae `emp_no` (o `employeeNo`), el sistema debe asociarla al empleado con ese número; si no, debe buscar por `terminal_user_id` (o `userId`). | ✅ |
| R-ING-4 | Si no se encuentra el empleado, o la fecha no se puede interpretar, entonces el sistema debe omitir esa marcación y contarla como omitida, sin fallar el lote. | ✅ |
| R-ING-5 | Cuando una marcación no indica el tipo, el sistema debe guardarla como `ACCESS`; los alias `event_type` y `direction` se aceptan y se pasan a mayúsculas. | ✅ |
| R-ING-6 | El sistema debe conservar la marcación original completa en `raw_payload`. | ✅ |
| R-ING-7 | Cuando se importa la misma marcación dos veces, el sistema debe guardarla una sola vez. | ⚠️ No ocurre: se duplica (H-01) |
| R-ING-8 | El sistema debe leer las marcaciones directamente del lector Hikvision. | ❓ No existe en el repositorio (B-02) |

## Formato de entrada aceptado

```json
{
  "records": [
    { "emp_no": "E001", "event_time": "2026-12-15T08:58:12", "event_type": "IN", "terminal_id": "HIK-MAIN-01" }
  ],
  "terminal_id": "HIK-MAIN-01",
  "device_name": "Hikvision ...",
  "source": "upload"
}
```

Alias de campos: `emp_no | employeeNo`, `terminal_user_id | userId`, `event_time | time | eventTime`, `event_type | direction`.

## Notas de diseño
- La hora se normaliza con `to_naive` (a UTC sin zona) y se guarda con etiqueta UTC (`as_utc`). El motor trata esa hora como "hora de pared"; los lectores deben enviar hora local consistente. Ver H-09. Desde ATT-3 toda hora sin zona se etiqueta como UTC al guardarla o compararla (tipo `UTCDateTime`), así que el resultado no depende de la zona horaria del servidor (pruebas `test_r5_2_...` con UTC, México y Madrid: liquidación, ajuste manual y CRUD).
- `seed_demo_logs` genera 14 días de marcaciones ficticias; solo si no existe ninguna. No está protegido (H-06).
