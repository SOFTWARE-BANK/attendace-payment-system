# Revisión de asistencia según la LFT 2027 (R-LFT)

Origen: `backend/services/legal_review.py`, `backend/services/legal_parameters.py`, `backend/routers/legal.py`, modelo `legal_parameters`, pantallas `RevisionLFT.tsx` y `Parametros.tsx`. Spec: [ATT-2](../ATT-2-nextjs-y-revision-lft/requirements.md).

Todos estos requerimientos **tienen prueba automática** (`backend/tests/test_legal_review.py`, `backend/tests/test_api_legal.py`). El número entre paréntesis es el de la spec de ATT-2.

| ID | Requerimiento | Estado |
|---|---|---|
| R-LFT-1 | (R1.1, R1.2) El sistema debe tener, por año, la jornada semanal máxima (2027: 46 h, 2028: 44, 2029: 42, 2030: 40), el tope semanal de dobles (9, 10, 11, 12 h), 4 h dobles por día en máximo 4 días, 4 h triples por semana, 12 h por día, topes diarios 8/7/7.5 h y horario nocturno de 20:00 a 06:00. | ✅ |
| R-LFT-2 | (R1.3) Al arrancar, el sistema debe crear los años de 2027 a 2030 que falten sin sobrescribir los existentes. | ✅ |
| R-LFT-3 | (R2) El sistema debe clasificar un horario como diurna, nocturna o mixta (mixta con menos de 3.5 h nocturnas; si no, nocturna). | ✅ |
| R-LFT-4 | (R3) La revisión semanal (lunes a domingo, parámetros del año del lunes) debe calcular ordinarias, dobles, triples, horas en día de descanso y domingos según las reglas de la spec. | ✅ |
| R-LFT-5 | (R4) La revisión debe emitir las alertas `EXTRA_DIARIO_MAYOR_4H`, `EXTRA_MAS_DE_4_DIAS`, `TOPE_DOBLES_ALCANZADO`, `TRIPLES_EXCEDEN_TOPE`, `JORNADA_DIARIA_MAYOR_12H`, `SIN_DIA_DE_DESCANSO`, `DOMINGO_TRABAJADO`, `DESCANSO_TRABAJADO`, `TURNO_EXCEDE_TOPE_DIARIO` y `TURNO_EXCEDE_JORNADA_SEMANAL`. | ✅ |
| R-LFT-6 | (R5.1) Sin parámetros para el año, la revisión debe responder 422. | ✅ |
| R-LFT-7 | El día de descanso debe salir del turno de cada persona. | ⚠️ Provisional: se infiere de la liquidación (sábado y domingo sin horas programadas). Depende de turnos (B-13) |
| R-LFT-8 | El tiempo extra solo debe contarse cuando está autorizado o pasa de un mínimo. | ❓ Pendiente de la política de tiempo extra (D-04 del documento). Hoy cuenta cualquier minuto después del horario (B-21) |
