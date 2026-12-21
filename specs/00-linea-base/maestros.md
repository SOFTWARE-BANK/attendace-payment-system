# Datos maestros (R-MAE)

Origen: modelos `employees`, `attendance_reasons`, routers CRUD `/api/v1/entities/*`, `services/mock_data.py`, pantalla `MasterSettings.tsx`.

| ID | Requerimiento | Estado |
|---|---|---|
| R-MAE-1 | El sistema debe mantener el maestro de empleados con: número, nombre, departamento, cargo, rol (`employee`, `hr`, `manager`), jefe, horario estándar, descanso, tolerancia, ID en el lector, fecha de ingreso y bandera de activo. | ✅ (sin vacaciones ni pago desde ATT-3, decisión D-B) |
| R-MAE-2 | El sistema debe exponer, para cada entidad de dominio, consulta, alta, modificación, baja y operaciones por lote en `/api/v1/entities/<entidad>`. | ✅ |
| R-MAE-3 | La pantalla de configuración debe permitir editar parámetros de horario de los empleados y crear, editar y eliminar motivos de asistencia. | ✅ |
| R-MAE-4 | Cuando el sistema arranca con tablas vacías, debe cargar los datos de `backend/mock_data/*.json` (empleados y motivos de ejemplo); también carga los parámetros legales 2027–2030. | ⚠️ La carga de ejemplo también ocurre en producción si no se define `MGX_IGNORE_INIT_DATA`: puede sembrar empleados ficticios (H-06). Con prueba sobre PostgreSQL (`test_r5_1_...`) |
| R-MAE-5 | *(Cambiado en ATT-3.)* Cuando el sistema arranca, debe verificar que la base esté en la última migración de Alembic y negarse a arrancar si no lo está; nunca crea ni repara tablas. | ✅ Con prueba (`test_r3_4_...`) |
| R-MAE-6 | El sistema debe permitir el alta y la baja de empleados desde la interfaz. | ⚠️ La pantalla solo edita empleados existentes; el alta es por la API |
| R-MAE-7 | Solo debe poder modificar los maestros un usuario autorizado. | ⚠️ Cualquiera con acceso a la API puede hacerlo (H-07) |

## Campos heredados de nómina
Las columnas de pago y vacaciones de `employees` se quitaron en ATT-3 (decisión D-B; ya no están en la migración base ni en la API). Quedan `attendance_reasons.pay_effect`, `deduct_rate` y `offsettable`, que la interfaz no usa desde ATT-2. Este sistema no calcula nómina ([ADR-0007](../../docs/adr/0007-alcance-checador-lft.md)).
