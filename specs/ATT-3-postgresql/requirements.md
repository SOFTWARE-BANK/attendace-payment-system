# ATT-3: PostgreSQL como única base de datos

- **Clase:** Alto (cambia el motor de base de datos, la forma de crear el esquema y el tratamiento de la hora)
- **Requerimientos del documento rector:** ADR-005 *del documento rector* (PostgreSQL también en desarrollo y pruebas), RNF-01 (base para el registro inalterable de ATT-4), §11 Tecnologías, §15.1 Despliegue. Documento: *Checador de asistencia LFT: requerimientos y arquitectura* v0.1 (20/12/2026).
- **Línea base afectada:** R-MAE-4 (carga de datos de ejemplo), R-MAE-5 (crear o reparar tablas sin migraciones), R-ING sobre la hora de las checadas (`ingesta-lectores.md`).
- **Depende de:** ATT-2. La rama sale de `feat/ATT-2-nextjs-y-revision-lft` y no de `main`: es una excepción al contrato (FLUJO §7) que el líder técnico debe autorizar por escrito en el PR (FLUJO §15).
- **Autor:** Angel Ezequiel Lozano Flores (con Claude)   **Revisión en frío:** `revisor-frio`, 21/12/2026 (hallazgos atendidos en esta versión)   **Aprobó:** Angel Ezequiel Lozano Flores, 21/12/2026 (spec, rama sobre ATT-2 y cambio a FLUJO; si el líder técnico es otra persona, debe ratificarlo en el PR)

## Contexto
Hoy el sistema usa SQLite en desarrollo y crea las tablas al arrancar con `create_all`, incluso de forma perezosa desde `get_db`. El registro inalterable (ATT-4) necesita permisos por tabla y disparadores que solo tiene PostgreSQL, y el ADR-005 del documento rector pide que desarrollo y pruebas usen el mismo motor que producción. Alembic está instalado pero no tiene migraciones, y su `env.py` no espera a la migración cuando ya hay un event loop corriendo.

## Requerimientos (formato EARS)

### R1. PostgreSQL local con Docker Compose
- **R1.1** El repositorio debe incluir un `docker-compose.yml` en la raíz con un servicio `db` de `postgres:16-alpine`, un volumen con nombre y una verificación de salud con `pg_isready`.
- **R1.2** El puerto de PostgreSQL solo debe publicarse en `127.0.0.1`.
- **R1.3** Usuario, contraseña y nombre de la base deben leerse de un `.env` en la raíz; el repositorio solo trae `.env.example` con valores de ejemplo.

### R2. Solo PostgreSQL
- **R2.1** `backend/.env.example` debe traer una `DATABASE_URL` de PostgreSQL con el mismo usuario, base y puerto que `.env.example` de la raíz.
- **R2.2** Si `DATABASE_URL` no es de PostgreSQL, entonces el backend debe negarse a arrancar con el mensaje "Solo se admite PostgreSQL".
- **R2.3** Si `DATABASE_URL` no está definida o está vacía, entonces el backend debe negarse a arrancar con un mensaje que lo diga.
- **R2.4** Se retiran: la dependencia `aiosqlite`; en `core/database.py`, las ramas de SQLite y MySQL de la normalización de la URL, `_check_db_exist`, `create_tables`, `check_and_repair_existing_tables` y sus funciones auxiliares; y la bandera `MGX_IGNORE_INIT_TABLES`.

### R3. Esquema con migraciones de Alembic
- **R3.1** Debe existir una migración base que cree todas las tablas actuales, incluidas `legal_parameters`, `users` y `oidc_states`.
- **R3.2** Alembic debe tomar la conexión de `DATABASE_URL`; `alembic.ini` no lleva URL.
- **R3.3** El backend no debe crear ni modificar tablas en ningún camino: ni al arrancar ni de forma perezosa desde `get_db`.
- **R3.4** Si al arrancar la base no está en la última migración, entonces el backend debe negarse a arrancar con un mensaje que incluya `alembic upgrade head`. La verificación no puede saltarse con ninguna bandera mientras el backend se conecte a la base.
- **R3.5** Los modelos y las migraciones deben coincidir: `alembic check` sobre una base en `head` no debe reportar diferencias.
- **R3.6** Las migraciones deben poder ejecutarse desde la línea de comandos y desde un subproceso sin depender de un event loop existente.

### R4. Pruebas sobre PostgreSQL
- **R4.1** Las pruebas de integración deben correr contra una base temporal `timeledger_test_<aleatorio>` creada para la sesión de pruebas y borrada al terminar, aunque las pruebas fallen.
- **R4.2** El fixture debe negarse a crear o borrar una base cuyo nombre no empiece con `timeledger_test_`, y negarse a correr si esa base tiene el mismo nombre que la de `DATABASE_URL`.
- **R4.3** La base temporal debe crearse con `alembic upgrade head` en un subproceso, no con `create_all`.
- **R4.4** Si no hay `TEST_DATABASE_URL`, entonces las pruebas de integración deben fallar con un mensaje claro; no deben saltarse.
- **R4.5** Las pruebas unitarias de funciones puras (por ejemplo `test_legal_review.py`) deben correr sin servidor de base de datos.
- **R4.6** Todas las pruebas existentes de `test_api_legal.py` y `test_legal_review.py` deben pasar sobre PostgreSQL sin cambiar sus aserciones.
- **R4.7** Al iniciar, el fixture debe borrar las bases `timeledger_test_*` que hayan quedado de sesiones interrumpidas.

### R5. Datos y hora
- **R5.1** Con la base vacía en `head` y la carga de ejemplo activada, al arrancar debe haber 8 empleados, 8 motivos y 4 años de parámetros legales, y `employees.hire_date` debe quedar como tipo fecha.
- **R5.2** Con el proceso en una zona horaria distinta de UTC (`TZ=America/Mexico_City`), importar checadas conocidas de un día y liquidarlo debe dar las mismas horas de entrada y salida y los mismos minutos que con `TZ=UTC`.

### R6. Integración continua
- **R6.1** El trabajo `backend` del CI debe levantar un servicio `postgres:16-alpine` y correr `pytest` contra él sin la tolerancia `|| [ $? -eq 5 ]`.
- **R6.2** El CI debe correr `alembic upgrade head` y `alembic check` sobre una base vacía y fallar si hay diferencias (R3.5).
- **R6.3** El CI debe validar `docker compose config` (R1).

## Fuera de alcance
- Migrar datos de una base SQLite existente: solo había datos ficticios de desarrollo.
- Permisos de solo inserción, disparadores y restricciones de unicidad (por ejemplo `daily_attendances(emp_no, work_date)` o el ID único de evento): son de ATT-4. La migración base **no** trae idempotencia.
- Un rol de base de datos de la aplicación sin privilegios de superusuario (riesgo anotado para ATT-4).
- `ruff` en verde en todo el backend heredado y `openapi.json` versionado: pasan a **ATT-9**.
- Convertir la línea base en pruebas automáticas: pasa a **ATT-10**.
- Imágenes Docker del backend y del frontend, Nginx y despliegue (tarea aparte). Respaldos (SEG-03).

## Cambios al contrato del repositorio
Este PR actualiza `docs/FLUJO_DE_DESARROLLO.md` (§1.7, §6, §10.2, §10.3, §11 y §12) para reflejar PostgreSQL y la nueva numeración de ruff y openapi (ATT-9). **Por FLUJO (línea 8), ese archivo solo cambia con aprobación explícita del líder técnico en el PR.**

## Decisiones (resueltas el 21/12/2026)
- **D-A.** No existe ninguna base PostgreSQL creada (confirma Angel Ezequiel Lozano Flores, 21/12/2026). No hace falta `alembic stamp`.
- **D-B.** Las columnas de nómina y vacaciones de `employees` (`pay_type`, `hourly_rate`, `monthly_salary`, `pay_cycle`, `annual_leave_days`) **se quitan del modelo** antes de generar la migración base (ADR-0003, ADR-0007).
- **R3.7** (por D-B) La tabla `employees` de la migración base no debe tener columnas de pago ni de vacaciones.

## Criterios de aceptación
- [ ] `docker compose up -d db` levanta PostgreSQL 16 sano en `127.0.0.1:5432`; `docker compose config` es válido.
- [ ] `alembic upgrade head` sobre una base vacía crea el esquema completo y `alembic check` no reporta diferencias.
- [ ] El backend arranca contra PostgreSQL y responde `/health` y `/api/v1/legal/parameters`; con SQLite o sin `DATABASE_URL` no arranca y lo explica; con la base sin migrar no arranca y dice el comando.
- [ ] `pytest` pasa completo contra PostgreSQL 16 en local y en el CI, incluida la prueba de zona horaria (R5.2).
- [ ] La semana de demostración de enero de 2027 se genera, liquida y revisa con las mismas horas que antes.
