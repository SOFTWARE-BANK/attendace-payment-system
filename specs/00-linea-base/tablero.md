# Tablero (R-TAB)

Origen: `AttendanceEngine.dashboard`, `POST /api/v1/attendance/dashboard`, pantalla `Index.tsx` (gráficas con `recharts`).

| ID | Requerimiento | Estado |
|---|---|---|
| R-TAB-1 | Cuando se pide el tablero para un periodo, el sistema debe devolver un resumen con el conteo de registros por estado (`normal`, `late`, `early_leave`, `absent`, `leave`, `holiday_work`) y los totales de minutos extra, festivos, de retardo y compensados. | ✅ |
| R-TAB-2 | El sistema debe contar como confirmados los registros `ceo_approved` y como pendientes los `submitted` y `manager_approved`. | ✅ |
| R-TAB-3 | El sistema debe agrupar por departamento, con la tasa de asistencia = (normal + vacaciones + trabajo en festivo) / registros. | ✅ |
| R-TAB-4 | El sistema debe agrupar por empleado, ordenado por minutos de retardo descendente. | ✅ |
| R-TAB-5 | El sistema debe devolver una serie por día (normal, retardo, falta, minutos extra). | ✅ |
| R-TAB-6 | El tablero debe poder filtrarse por departamento o por empleado. | ⚠️ No: solo filtra por periodo |
| R-TAB-7 | La pantalla de inicio debe poder preparar datos de demostración (cargar marcaciones ficticias y liquidar). | ✅ (herramienta de desarrollo; ver H-06) |
