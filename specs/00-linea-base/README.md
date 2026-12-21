# Línea base: lo que el sistema hace hoy

> **ATT-2 (20/12/2026):** se retiraron aprobaciones (`R-APR`), vacaciones (`R-VAC`) y banco de horas (`R-HEX`) por [ADR-0007](../../docs/adr/0007-alcance-checador-lft.md); sus archivos se borraron y sus IDs no se reutilizan. Se agregó `R-LFT`, que sí tiene pruebas automáticas.

Esta carpeta describe el comportamiento **real** del sistema después de ATT-1, extraído leyendo el código. No es lo deseado: es el punto de partida contra el que se escriben las specs de cambio.

## Cómo leerla

Cada archivo es un módulo. Cada requerimiento tiene un ID estable (`R-ASI-3`) en formato EARS y un estado:

| Estado | Significado |
|---|---|
| ✅ | Implementado; el código hace lo que dice. Sin prueba automática todavía |
| ⚠️ | Implementado con un defecto o riesgo conocido (se enlaza al hallazgo `H-xx` de [`../backlog.md`](../backlog.md)) |
| ❓ | No se pudo verificar con el material del repositorio |

> **Ningún requerimiento tiene prueba automática hoy.** Convertir esta línea base en pruebas es la tarea ATT-10 (antes ATT-2 y luego ATT-3; esos números se usaron para Next.js y PostgreSQL). Solo `R-LFT` tiene pruebas. Nada de lo marcado ✅ se ejecutó: el estado significa "la lectura del código lo confirma".

## Módulos

| Archivo | Prefijo | Qué cubre | Pantalla |
|---|---|---|---|
| [ingesta-lectores.md](ingesta-lectores.md) | `R-ING` | Checadas de los lectores Hikvision hacia `access_logs` | Checadas |
| [asistencia.md](asistencia.md) | `R-ASI` | Liquidación diaria, cálculo de horas, ajustes manuales | Jornadas |
| [revision-lft.md](revision-lft.md) | `R-LFT` | Parámetros legales por año y revisión semanal contra la LFT 2027 | Revisión LFT, Parámetros legales |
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
