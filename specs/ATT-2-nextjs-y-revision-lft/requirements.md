# ATT-2: Migración a Next.js y revisión de asistencia según la LFT 2027

- **Clase:** Alto (cambia el esquema, la API y el cálculo de asistencia)
- **Requerimientos del documento:** CAL-03, CAL-04, CAL-05, CAL-06, CAL-08, TUR-04 (parcial), LEG-03 a LEG-09, RNF-10. Documento: *Checador de asistencia LFT: requerimientos y arquitectura* v0.1 (20/12/2026).
- **Autor:** Angel Ezequiel Lozano Flores (con Claude)   **Aprobó:** _pendiente_

## Contexto
El sistema debe revisar la asistencia contra la Ley Federal del Trabajo reformada (DOF 1/05/2026), vigente desde el 1 de enero de 2027. Hoy el motor calcula el tiempo extra por día y sin topes, con reglas coreanas. Además, el documento aprobado pide un frontend en Next.js y deja fuera de alcance vacaciones, banco de horas y la aprobación con CEO.

## Requerimientos (formato EARS)

### R1. Parámetros legales por año (CAL-06)
- **R1.1** El sistema debe guardar, por año, la jornada semanal máxima y los topes de tiempo extra: 2027 = 46 h y 9 h dobles; 2028 = 44 h y 10 h; 2029 = 42 h y 11 h; 2030 = 40 h y 12 h.
- **R1.2** Cada año también debe guardar: máximo de 4 h dobles por día, máximo 4 días con dobles por semana, máximo 4 h triples por semana, máximo 12 h de trabajo en un día, topes diarios de 8 h (diurna), 7 h (nocturna) y 7.5 h (mixta), horario nocturno de 20:00 a 06:00 y 3.5 h como máximo nocturno de una jornada mixta.
- **R1.3** Cuando el sistema arranca y falta un año de 2027 a 2030, debe crearlo con los valores de R1.1 y R1.2. No debe sobrescribir un año que ya existe.
- **R1.4** Cuando se consultan los parámetros (`GET /api/v1/legal/parameters`), el sistema debe devolverlos ordenados por año.

### R2. Tipo de jornada (LEG-04, art. 60)
- **R2.1** Cuando un horario cae completo entre 06:00 y 20:00, el sistema debe clasificarlo como **diurna**.
- **R2.2** Cuando un horario cae completo entre 20:00 y 06:00, el sistema debe clasificarlo como **nocturna**.
- **R2.3** Cuando un horario combina ambos periodos y la parte nocturna dura menos de 3.5 h, el sistema debe clasificarlo como **mixta**; si dura 3.5 h o más, como **nocturna**.

### R3. Revisión semanal (CAL-03, CAL-04, CAL-05, LEG-03 a LEG-09)
La semana va de lunes a domingo. Los parámetros se toman del año del lunes.
- **R3.1** Cuando se pide la revisión de una semana (`POST /api/v1/legal/review`), el sistema debe usar las jornadas ya liquidadas (`daily_attendances`) de cada empleado activo y devolver, por persona: horas ordinarias, dobles, triples, horas en día de descanso, domingos trabajados, días trabajados, el detalle por día y las alertas.
- **R3.2** En un día programado, las horas ordinarias deben ser el mínimo entre lo trabajado, lo programado y el tope diario de su tipo de jornada; el resto del día es tiempo extra.
- **R3.3** Si la suma semanal de horas ordinarias supera la jornada máxima del año, entonces el excedente debe pasar a tiempo extra en el día en que se rebasa.
- **R3.4** El tiempo extra de cada día debe contarse como doble hasta 4 h, mientras la semana no pase de 4 días con dobles ni del tope semanal de dobles del año. El resto debe contarse como triple.
- **R3.5** En un día sin horas programadas (día de descanso), todo lo trabajado debe contarse como horas en día de descanso, no como ordinarias ni extra.
- **R3.6** El sistema nunca debe expresar el resultado en dinero: solo horas, días y marcas.

### R4. Alertas (CAL-04, CAL-05, CAL-08, TUR-04 parcial)
Cada alerta lleva código, gravedad (`info`, `advertencia`, `incumplimiento`), artículo de la LFT, fecha cuando aplica, valor medido y límite.
- **R4.1** Si un día tiene más de 4 h extra, entonces: `EXTRA_DIARIO_MAYOR_4H` (advertencia, art. 66).
- **R4.2** Si hay tiempo extra en más de 4 días de la semana, entonces: `EXTRA_MAS_DE_4_DIAS` (advertencia, art. 66).
- **R4.3** Cuando las horas dobles alcanzan el tope semanal del año: `TOPE_DOBLES_ALCANZADO` (advertencia, art. 66).
- **R4.4** Si las horas triples de la semana superan 4 h, entonces: `TRIPLES_EXCEDEN_TOPE` (incumplimiento, art. 68).
- **R4.5** Si un día suma más de 12 h trabajadas, entonces: `JORNADA_DIARIA_MAYOR_12H` (incumplimiento, art. 68).
- **R4.6** Si la persona trabajó los 7 días de la semana, entonces: `SIN_DIA_DE_DESCANSO` (incumplimiento, art. 69).
- **R4.7** Cuando la persona trabajó en domingo: `DOMINGO_TRABAJADO` (info, art. 71, prima dominical).
- **R4.8** Cuando la persona trabajó en un día de descanso: `DESCANSO_TRABAJADO` (info, art. 73).
- **R4.9** Si el horario programado de un día supera el tope diario de su tipo de jornada, entonces: `TURNO_EXCEDE_TOPE_DIARIO` (incumplimiento, arts. 60 y 61).
- **R4.10** Si las horas programadas de la semana superan la jornada máxima del año, entonces: `TURNO_EXCEDE_JORNADA_SEMANAL` (incumplimiento, art. 59).

### R5. Errores
- **R5.1** Si no hay parámetros legales para el año del lunes de la semana pedida, entonces el sistema debe responder 422 con el año que falta.

### R6. Retiro de lo que queda fuera de alcance (documento §2.3)
- **R6.1** El sistema no debe exponer vacaciones, saldos, trabajo en fin de semana, banco de horas ni aprobaciones (endpoints, tablas y pantallas).
- **R6.2** La liquidación diaria debe seguir funcionando sin esos módulos.
- **R6.3** El horario nocturno de la liquidación debe ser de 20:00 a 06:00 (art. 60).

### R7. Frontend en Next.js (ADR-001, RNF-10)
- **R7.1** El frontend debe ser una aplicación Next.js (App Router) con las pantallas Inicio, Checadas, Jornadas, Revisión LFT, Parámetros legales y Configuración.
- **R7.2** El frontend no debe depender de `@metagptx/web-sdk`; habla con la API por `fetch` a `/api/v1`.
- **R7.3** La interfaz debe estar solo en español.

## Fuera de alcance
- Turnos con días de descanso propios (TUR-01, ATT-7). Mientras tanto, el día de descanso es el que la liquidación marca sin horas programadas (sábado y domingo).
- Guardar la revisión o validarla (RH-04): la revisión se calcula a demanda y no se almacena.
- Editar parámetros legales desde la API: son de solo lectura hasta que exista autenticación por rol (ATT-6).
- Autenticación, registro inalterable, conector Hikvision, PostgreSQL en desarrollo.

## Criterios de aceptación
- [ ] Las pruebas de `backend/tests/` pasan, incluido el caso del documento: semana de 57 h en 2027 = 46 ordinarias, 9 dobles y 2 triples.
- [ ] `GET /api/v1/legal/parameters` devuelve 2027 a 2030 en una base nueva.
- [ ] Los endpoints de vacaciones, banco de horas, fin de semana y aprobaciones responden 404.
- [ ] `pnpm build` y `pnpm lint` del frontend Next.js pasan.
- [ ] La pantalla Revisión LFT muestra horas y alertas de una semana de 2027.
- [ ] El asesor laboral revisa la regla R3 (riesgo R-04 del documento).
