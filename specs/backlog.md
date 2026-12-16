# Backlog: pendientes y trabajos futuros

Las tareas `B-xx` son candidatas; al tomarlas reciben un número `ATT-n`, su clase y su carpeta de spec. Los hallazgos `H-xx` son defectos o riesgos de la línea base ([`00-linea-base/`](00-linea-base/README.md)).

> **Cómo se encontraron los hallazgos:** leyendo el código. Ninguno se reprodujo ejecutándolo (en la máquina de ATT-1 no había Python). Cada uno se convierte primero en una prueba que falla (TDD) y solo entonces se corrige; si la prueba no falla, el hallazgo se descarta.

## 1. Siguiente ciclo (en orden recomendado)

| Tarea | Título | Clase | Depende de |
|---|---|---|---|
| **ATT-2** | Entorno de pruebas y línea base ejecutable: instalar Python, `pytest` con SQLite temporal, una prueba por cada ✅ de `00-linea-base/`, `ruff` en verde | Alto | — |
| **ATT-3** | Contrato de la API: `backend/openapi.json` versionado, exportador, comparación de cambios que rompen en el CI, formato único de error | Alto | ATT-2 |
| **ATT-4** | Ingesta idempotente (H-01) y spec del conector de lectores (B-02) | Alto | ATT-2, respuestas de ADR-0004 |
| **ATT-5** | Autenticación y autorización por rol (B-01, H-07) | Alto | ATT-2, ATT-3 |

## 2. Tareas

| ID | Título | Clase | Detalle |
|---|---|---|---|
| B-01 | Autenticación y autorización por rol | Alto | Definir roles y permisos (empleado, asistencia, jefe, CEO, admin); proteger `/attendance/*` y `/entities/*`; que el actor salga del JWT y no del cuerpo; decidir proveedor de identidad (ADR-0005); unificar los dos conceptos de rol |
| B-02 | Conector Hikvision | Alto | Spec propia: modelo y firmware, ISAPI o SDK, sondeo o suscripción, credenciales en variables de entorno, reintentos, varios lectores, entrada y salida en dispositivos distintos. Dónde vive hoy el que funciona (ADR-0004) |
| B-03 | Idempotencia de ingesta | Alto | Llave única por (dispositivo, empleado, hora, tipo); responder cuántos eran duplicados |
| B-04 | Pruebas del frontend | Bajo | Vitest + Testing Library para formateadores, i18n y las pantallas críticas |
| B-05 | Reemplazar `@metagptx/web-sdk` | Alto | Cliente HTTP propio sobre `fetch`/`axios`; quitar el plugin `atoms()` de Vite; mantener las pantallas igual |
| B-06 | Consolidar el CRUD genérico | Alto | Nueve routers y servicios casi idénticos → una base genérica; decidir qué entidades se exponen y con qué permisos |
| B-07 | Proteger herramientas de demostración | Alto | `reset_demo` y `seed_demo_logs` solo con `ENVIRONMENT=dev`; `mock_data` no se carga en producción (H-06) |
| B-08 | Migración base de Alembic | Alto | Generar una migración inicial desde los modelos actuales y dejar de depender de `create_all` + reparación de columnas |
| B-09 | Idioma | Bajo | Pasar a español comentarios, mensajes de error y datos de ejemplo hoy en coreano; decidir si la interfaz conserva coreano |
| B-10 | Nómina | Alto | Nueva spec desde cero: país y reglas laborales, conceptos, periodos, impuestos y cuotas, salida hacia el sistema contable o de nómina real (formato de importación), qué hacer con los campos heredados (`pay_effect`, `deduct_rate`, `hourly_rate`...). Ver ADR-0003 |
| B-11 | Vacaciones por antigüedad | Alto | Cálculo de días otorgados por antigüedad y año, acumulación, vencimiento, prima vacacional si aplica |
| B-12 | Calendario de festivos | Alto | Festivos oficiales y de empresa por año; afecta horas festivas, vacaciones y extra |
| B-13 | Turnos | Alto | Turnos nocturnos que cruzan la medianoche (H-03), horarios distintos por día, rotaciones |
| B-14 | Comisiones de trabajo | Alto | Solicitud y aprobación de comisión; registrar `business_trip` automáticamente (R-ASI-20) |
| B-15 | Seguridad de despliegue | Alto | CORS con orígenes autorizados (H-14), Swagger apagado en producción, cabeceras, límite de peticiones |
| B-16 | Despliegue | Menor | `Dockerfile` por carpeta y `docker-compose` para desarrollo; variables por entorno |
| B-17 | Auditoría | Alto | Bitácora de quién hizo qué (aprobar, ajustar, rechazar), más allá de `adjust_history` |
| B-18 | Notificaciones | Bajo | Avisos al aprobador en turno y al solicitante |
| B-19 | Reportes | Bajo | Exportaciones de asistencia y horas por periodo, empleado y departamento (de solo lectura, sin pesos) |
| B-20 | Marcaciones corregidas por el empleado | Alto | Solicitud de corrección de olvido de marcación con aprobación |

## 3. Hallazgos de la línea base

| ID | Módulo | Hallazgo | Impacto | Requerimiento |
|---|---|---|---|---|
| H-01 | Ingesta | `import_logs` no deduplica: importar dos veces el mismo archivo duplica marcaciones | Entradas y salidas falsas; las marcaciones extra no cambian la primera/última, pero inflan `log_count` y los reportes | R-ING-7 |
| H-02 | Asistencia | La salida toma la última marcación de cualquier tipo; si solo hay `IN`, la última `IN` se vuelve salida | Jornada calculada con una salida que no existe | R-ASI-3 |
| H-03 | Asistencia | Las marcaciones se agrupan por día calendario; un turno nocturno se parte en dos registros | Faltas y extras incorrectas en turnos de noche | R-ASI-5 |
| H-04 | Asistencia | No se considera `hire_date`: un empleado dado de alta con fecha futura (o ya dado de baja) genera `absent` | Faltas falsas | R-ASI-21 |
| H-05 | Asistencia / Aprobaciones | Volver a liquidar un día ya enviado reinicia `confirm_status` a `draft` y `locked` a falso, aunque el documento siga `pending` | El documento y los registros quedan desincronizados; el CEO aprueba un documento cuyos registros están en `draft` | R-ASI-23, R-APR-14 |
| H-06 | Maestros / Tablero | `reset_demo` borra toda la asistencia, aprobaciones, banco de horas y marcaciones sin autenticación; `seed_demo_logs` y la carga de `mock_data` operan también en producción | Pérdida de datos / datos ficticios | R-MAE-4, R-TAB-7 |
| H-07 | Todos | Ningún endpoint de dominio exige autenticación; el rol se deduce de un número de empleado enviado por el cliente | Cualquiera puede aprobar como CEO o editar maestros | R-ACC-4, R-APR-4, R-ASI-28, R-MAE-7 |
| H-08 | Aprobaciones | El folio tiene resolución de segundos | Dos documentos en el mismo segundo comparten folio | R-APR-13 |
| H-09 | Zona horaria | Se guarda la hora local con etiqueta UTC; el motor la compara como "hora de pared". Si un lector envía hora con zona distinta, el cálculo cambia | Retardos mal calculados (ya ocurrió una vez, ver historial del proyecto) | R-ING (nota) |
| H-10 | Vacaciones | Los días solicitados son naturales (incluyen sábado y domingo) | Descuenta más días de los laborables | R-VAC-8 |
| H-11 | Vacaciones | Al rechazar una solicitud no se liberan sus `pending_days` | El saldo disponible baja para siempre | R-VAC-10 |
| H-12 | Vacaciones | Una solicitud entre dos años se descuenta toda del año inicial | Saldo de año incorrecto | R-VAC-12 |
| H-13 | Horas extra | La conversión no vuelve a validar el saldo al aprobarse | Saldo negativo posible si se compensa en medio | R-HEX-11 |
| H-14 | Seguridad | CORS: `allow_origin_regex=".*"` con `allow_credentials=True` | Cualquier sitio puede llamar a la API con las credenciales del navegador | R-ACC-7 |
| H-16 | Seguridad | `routers/auth.py` construye la URL de callback con la cabecera `mgx-external-domain` (y `x-forwarded-host`), que el cliente puede falsificar | Redirección de inicio de sesión hacia un host ajeno | R-ACC-1 |
| H-15 | Configuración | Mezcla de banderas `MGX_IGNORE_*` y variables sin documentar en los servicios | Comportamiento de arranque difícil de predecir | — |

## 4. Preguntas abiertas para el responsable

1. ¿Qué se probó contra el lector Hikvision y dónde está ese código? (ADR-0004)
2. ¿País y reglas laborales objetivo? Define festivos, vacaciones y horas extra. Hoy los datos de ejemplo siguen reglas coreanas.
3. ¿El idioma de la interfaz será solo español o se mantiene coreano?
4. ¿La compensación de retardos con horas extra es una política real de la empresa? (R-HEX-10)
5. ¿Quiénes son los roles reales y qué puede hacer cada uno? (B-01)
6. ¿La nómina será de este sistema o este solo entrega horas a un sistema externo? (B-10)

## 5. Trabajo futuro (sin fecha)

- Aplicación móvil o quiosco de consulta para empleados (obligaría a revisar ADR-0001).
- Integración con el sistema de nómina o contable de la empresa.
- Reconocimiento de varios lectores y sedes.
- Reportes legales de jornada.
