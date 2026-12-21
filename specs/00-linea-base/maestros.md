# Datos maestros (R-MAE)

Origen: modelos `employees`, `attendance_reasons`, routers CRUD `/api/v1/entities/*`, `services/mock_data.py`, pantalla `MasterSettings.tsx`.

| ID | Requerimiento | Estado |
|---|---|---|
| R-MAE-1 | El sistema debe mantener el maestro de empleados con: número, nombre, departamento, cargo, rol (`employee`, `hr`, `manager`), jefe, horario estándar, descanso, tolerancia, ID en el lector, fecha de ingreso, días de vacaciones anuales y bandera de activo. | ✅ |
| R-MAE-2 | El sistema debe exponer, para cada entidad de dominio, consulta, alta, modificación, baja y operaciones por lote en `/api/v1/entities/<entidad>`. | ✅ |
| R-MAE-3 | La pantalla de configuración debe permitir editar parámetros de horario de los empleados y crear, editar y eliminar motivos de asistencia. | ✅ |
| R-MAE-4 | Cuando el sistema arranca con tablas vacías, debe cargar los datos de `backend/mock_data/*.json` (empleados, motivos y saldos de ejemplo). | ⚠️ También ocurre en producción: puede sembrar empleados ficticios (H-06) |
| R-MAE-5 | *(Cambiado en ATT-3.)* Cuando el sistema arranca, debe verificar que la base esté en la última migración de Alembic y negarse a arrancar si no lo está; nunca crea ni repara tablas. | ✅ Con prueba (`test_r3_4_...`) |
| R-MAE-6 | El sistema debe permitir el alta y la baja de empleados desde la interfaz. | ⚠️ La pantalla solo edita empleados existentes; el alta es por la API |
| R-MAE-7 | Solo debe poder modificar los maestros un usuario autorizado. | ⚠️ Cualquiera con acceso a la API puede hacerlo (H-07) |

## Campos que pertenecen a una nómina aún no especificada
`employees.pay_type`, `hourly_rate`, `monthly_salary`, `pay_cycle`; `attendance_reasons.pay_effect`, `deduct_rate`, `offsettable`. Desde ATT-2 la interfaz ya no los muestra ni los edita; siguen en el esquema hasta la migración base (B-08). Este sistema no calcula nómina ([ADR-0007](../../docs/adr/0007-alcance-checador-lft.md)).
