# ATT-3: PostgreSQL como única base de datos

- **Clase:** Alto (cambia el motor y la forma de crear el esquema de la base de datos)
- **Requerimientos del documento:** ADR-005 (PostgreSQL también en desarrollo y pruebas), RNF-01 (base para el registro inalterable de ATT-4), §11 Tecnologías, §15.1 Despliegue. Documento: *Checador de asistencia LFT: requerimientos y arquitectura* v0.1 (20/12/2026).
- **Depende de:** ATT-2 (la rama sale de `feat/ATT-2-nextjs-y-revision-lft`).
- **Autor:** Angel Ezequiel Lozano Flores (con Claude)   **Aprobó:** _pendiente_

## Contexto
Hoy el sistema usa SQLite en desarrollo y crea las tablas al arrancar con `create_all`. El registro inalterable (ATT-4) necesita permisos por tabla y disparadores que solo tiene PostgreSQL, y el ADR-005 del documento pide que desarrollo y pruebas usen el mismo motor que producción. Alembic está instalado pero no tiene ninguna migración.

## Requerimientos (formato EARS)

### R1. PostgreSQL local con Docker Compose
- **R1.1** El repositorio debe incluir un `docker-compose.yml` en la raíz con un servicio `db` de PostgreSQL 16, un volumen con nombre para conservar los datos y una verificación de salud (`pg_isready`).
- **R1.2** El puerto de PostgreSQL solo debe publicarse en `127.0.0.1`, no en todas las interfaces.
- **R1.3** Usuario, contraseña y nombre de la base deben leerse de variables de entorno; el repositorio solo debe traer valores de ejemplo en `.env.example`.

### R2. Solo PostgreSQL
- **R2.1** `backend/.env.example` debe traer una `DATABASE_URL` de PostgreSQL que coincida con el `docker-compose.yml`.
- **R2.2** Si `DATABASE_URL` apunta a SQLite u otro motor que no sea PostgreSQL, entonces el backend debe negarse a arrancar con un mensaje que diga que solo se admite PostgreSQL.
- **R2.3** Si `DATABASE_URL` no está definida, entonces el backend debe negarse a arrancar con un mensaje que lo diga.
- **R2.4** Se retiran la dependencia `aiosqlite` y el código que solo servía para SQLite.

### R3. Esquema con migraciones de Alembic
- **R3.1** Debe existir una migración base que cree todas las tablas actuales, incluidas `legal_parameters`, `users` y `oidc_states`.
- **R3.2** `alembic upgrade head` debe tomar la conexión de `DATABASE_URL`; no debe haber URL escrita en `alembic.ini`.
- **R3.3** El backend ya no debe crear tablas al arrancar.
- **R3.4** Si al arrancar la base no está en la última migración, entonces el backend debe negarse a arrancar y decir qué comando correr (`alembic upgrade head`).
- **R3.5** Los modelos y las migraciones deben coincidir: generar una migración automática sobre una base en `head` no debe producir cambios.

### R4. Pruebas sobre PostgreSQL
- **R4.1** Las pruebas de integración deben correr contra una base de PostgreSQL temporal creada para la sesión de pruebas y borrada al terminar. Nunca contra la base de desarrollo.
- **R4.2** La base temporal debe crearse con `alembic upgrade head`, no con `create_all`.
- **R4.3** Si no hay servidor de pruebas (`TEST_DATABASE_URL`), entonces las pruebas de integración deben fallar con un mensaje claro; no deben saltarse en silencio.
- **R4.4** Las pruebas unitarias de la revisión LFT (funciones puras) deben seguir corriendo sin base de datos.
- **R4.5** Las 38 pruebas de ATT-2 deben pasar sobre PostgreSQL sin debilitarlas.

### R5. Carga inicial
- **R5.1** Con la base vacía en `head`, el backend debe cargar los parámetros legales 2027–2030 y los datos de ejemplo (empleados y motivos) sin errores de tipos de PostgreSQL (por ejemplo, fechas que llegan como texto).

### R6. Integración continua
- **R6.1** El trabajo `backend` del CI debe levantar un servicio PostgreSQL 16 y correr `pytest` contra él.
- **R6.2** El CI debe fallar si los modelos y las migraciones no coinciden (R3.5).

## Fuera de alcance
- Migrar datos de una base SQLite existente: solo había datos ficticios de desarrollo.
- Permisos de solo inserción y disparadores del registro inalterable (ATT-4).
- `ruff` en verde en todo el backend heredado y `openapi.json` versionado (quedan en el backlog como tarea aparte).
- Imágenes Docker del backend y del frontend, Nginx y despliegue a producción (§15.1 del documento; tarea aparte).
- Respaldos automáticos (SEG-03).

## Criterios de aceptación
- [ ] `docker compose up -d db` levanta PostgreSQL 16 sano en `127.0.0.1:5432`.
- [ ] `alembic upgrade head` sobre una base vacía crea el esquema completo; `alembic check` no reporta diferencias.
- [ ] El backend arranca contra PostgreSQL, carga los datos iniciales y responde `/health` y `/api/v1/legal/parameters`.
- [ ] Con `DATABASE_URL=sqlite:///...` el backend no arranca y lo explica.
- [ ] `pytest` pasa completo contra PostgreSQL 16, en local y en el CI.
- [ ] La semana de demostración de enero de 2027 se genera, liquida y revisa igual que con SQLite.
