# ADR-0004: La ingesta de lectores es un contrato de la API

- **Estado:** Propuesta (requiere confirmación del responsable)
- **Fecha:** 2026-12-16

## Contexto
El responsable indica que la conexión con los lectores Hikvision ya fue comprobada y funciona. Al revisar el repositorio:

- **Existe** el endpoint `POST /api/v1/attendance/import_logs`: recibe una lista de marcaciones en JSON, las asocia al empleado por `emp_no` o `terminal_user_id` (alias aceptados: `employeeNo`, `userId`, `eventTime`, `time`, `direction`) y las guarda en `access_logs`.
- **No existe en el repositorio** ningún código que hable con el dispositivo (ISAPI de Hikvision, autenticación digest, sondeo o suscripción de eventos). Tampoco hay configuración de IP, usuario o contraseña de lectores.

Por tanto, lo que se verificó funcionando es o bien el envío manual de JSON a ese endpoint, o bien un conector externo a este repositorio. El código no permite saber cuál.

## Decisión propuesta
1. Se **conserva** `import_logs` y el modelo `access_logs` como el contrato de ingesta (es lo que funciona hoy).
2. El conector que lee del lector (el "cómo se obtienen las marcaciones") se trata como un componente aparte, con su propia spec (backlog B-02). Hasta saber dónde vive el actual, se documenta como **desconocido**.
3. La ingesta debe hacerse idempotente (mismo evento dos veces no duplica): hoy no lo es (backlog B-03).

## Preguntas abiertas
- ¿Qué se probó exactamente contra el lector (modelo, firmware, método: ISAPI, exportación manual, SDK)?
- ¿Dónde está ese código (otro repositorio, script local)?
- ¿Cuántos lectores y en qué red están? ¿Se debe soportar entrada y salida en dispositivos distintos?

## Consecuencias
Mientras no se responda lo anterior, `specs/00-linea-base/ingesta-lectores.md` marca el conector como ❓ no verificado.
