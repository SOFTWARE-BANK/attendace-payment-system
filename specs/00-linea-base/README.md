# Línea base: lo que el sistema hace hoy

Esta carpeta describe el comportamiento **real** del sistema después de ATT-1, extraído leyendo el código. No es lo deseado: es el punto de partida contra el que se escriben las specs de cambio.

## Cómo leerla

Cada archivo es un módulo. Cada requerimiento tiene un ID estable (`R-ASI-3`) en formato EARS y un estado:

| Estado | Significado |
|---|---|
| ✅ | Implementado; el código hace lo que dice. Sin prueba automática todavía |
| ⚠️ | Implementado con un defecto o riesgo conocido (se enlaza al hallazgo `H-xx` de [`../backlog.md`](../backlog.md)) |
| ❓ | No se pudo verificar con el material del repositorio |

> **Ningún requerimiento tiene prueba automática hoy.** Convertir esta línea base en pruebas es la tarea ATT-2. Nada de lo marcado ✅ se ejecutó: el estado significa "la lectura del código lo confirma".

## Módulos

| Archivo | Prefijo | Qué cubre | Pantalla |
|---|---|---|---|
| [ingesta-lectores.md](ingesta-lectores.md) | `R-ING` | Marcaciones de los lectores Hikvision hacia `access_logs` | Registros |
| [asistencia.md](asistencia.md) | `R-ASI` | Liquidación diaria, cálculo de horas, ajustes manuales | Asistencia diaria |
| [aprobaciones.md](aprobaciones.md) | `R-APR` | Circuito de tres etapas y bloqueo de registros | Aprobaciones |
| [vacaciones.md](vacaciones.md) | `R-VAC` | Solicitudes, saldos y trabajo en fin de semana | Vacaciones |
| [horas-extra.md](horas-extra.md) | `R-HEX` | Banco de horas: acumular, convertir en descanso, compensar retardos | Horas extra |
| [tablero.md](tablero.md) | `R-TAB` | Tablero de indicadores | Inicio |
| [maestros.md](maestros.md) | `R-MAE` | Empleados y motivos de asistencia | Configuración |
| [acceso.md](acceso.md) | `R-ACC` | Inicio de sesión, roles y seguridad | (todas) |

## Reglas para mantenerla

- Un cambio que altera un comportamiento actualiza aquí el requerimiento en el mismo PR.
- Un requerimiento nuevo recibe el siguiente número del módulo; los números no se reutilizan.
- Una prueba cita el ID: `test_r_asi_3_...`.

## Vocabulario

| Término | Significado |
|---|---|
| Liquidar (`settle`) | Convertir las marcaciones de un día en un registro de asistencia calculado |
| `confirm_status` | Estado del registro en el circuito: `draft` → `submitted` → `manager_approved` → `ceo_approved` (o `rejected`) |
| Bloqueado (`locked`) | Registro aprobado por el CEO; ya no se puede ajustar ni recalcular |
| Extra / banco de horas | Minutos extra aprobados que el empleado acumula |
| Actor | Empleado en cuyo nombre se realiza una acción (hoy lo elige la interfaz) |
