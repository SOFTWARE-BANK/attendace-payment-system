# Tablero (R-TAB)

Origen: `AttendanceEngine.dashboard`, `POST /api/v1/attendance/dashboard`, pantalla `Index.tsx` (gráficas con `recharts`).

| ID | Requerimiento | Estado |
|---|---|---|
| R-TAB-1 | Cuando se pide el tablero para un periodo, el sistema debe devolver un resumen con el conteo de registros por estado (`normal`, `late`, `early_leave`, `absent`, `holiday_work`) y los totales de minutos extra, de día de descanso y de retardo. | ✅ |
| R-TAB-2 | *(Retirado en ATT-2: ya no hay aprobaciones.)* | — |
| R-TAB-3 | El sistema debe agrupar por departamento, con la tasa de asistencia = (normal + día de descanso trabajado) / registros. | ✅ |
| R-TAB-4 | El sistema debe agrupar por empleado, ordenado por minutos de retardo descendente. | ✅ |
| R-TAB-5 | El sistema debe devolver una serie por día (normal, retardo, falta, minutos extra). | ✅ |
| R-TAB-6 | El tablero debe poder filtrarse por departamento o por empleado. | ⚠️ No: solo filtra por periodo |
| R-TAB-7 | La pantalla de inicio debe poder preparar datos de demostración (cargar marcaciones ficticias y liquidar). | ✅ (herramienta de desarrollo; ver H-06) |
