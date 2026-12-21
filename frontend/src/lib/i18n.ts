/**
 * Textos de la interfaz. Desde ATT-2 la interfaz es solo en español (RNF-10).
 * Se conserva la función `t()` para no repetir textos y poder agregar otro idioma después.
 */
import { useCallback } from 'react';

const es = {
  /* Común */
  'app.name': 'TimeLedger',
  'app.tagline': 'Checador · LFT 2027',
  'shell.roleSwitch': 'Actuar como',
  'shell.selectActor': 'Seleccionar persona',
  'shell.actorHint': 'Provisional hasta el inicio de sesión por rol',
  'nav.dashboard': 'Inicio',
  'nav.logs': 'Checadas',
  'nav.daily': 'Jornadas',
  'nav.review': 'Revisión LFT',
  'nav.params': 'Parámetros legales',
  'nav.settings': 'Configuración',

  'common.refresh': 'Actualizar',
  'common.cancel': 'Cancelar',
  'common.save': 'Guardar',
  'common.edit': 'Editar',
  'common.employee': 'Empleado',
  'common.department': 'Departamento',
  'common.position': 'Puesto',
  'common.status': 'Estado',
  'common.date': 'Fecha',
  'common.empNo': 'N.º empleado',
  'common.name': 'Nombre',
  'common.loading': 'Cargando…',

  'unit.count': '{n}',
  'unit.days': '{n} d',
  'unit.times': '{n}',
  'unit.people': '{n} pers.',

  'status.normal': 'Normal',
  'status.late': 'Retardo',
  'status.early_leave': 'Salida anticipada',
  'status.absent': 'Falta',
  'status.holiday_work': 'Día de descanso trabajado',
  'status.business_trip': 'Comisión de trabajo',

  'dayType.weekday': 'Día laboral',
  'dayType.saturday': 'Sábado',
  'dayType.sunday': 'Domingo',
  'dayType.holiday': 'Festivo',

  'role.employee': 'Empleado',
  'role.hr': 'Recursos Humanos',
  'role.manager': 'Supervisor',

  'category.late': 'Retardo',
  'category.early_leave': 'Salida anticipada',
  'category.absent': 'Falta',
  'category.holiday_work': 'Día de descanso trabajado',
  'category.business_trip': 'Comisión de trabajo',
  'category.etc': 'Otro',

  'sev.info': 'informativas',
  'sev.advertencia': 'advertencias',
  'sev.incumplimiento': 'incumplimientos',
  'sev1.info': 'informativa',
  'sev1.advertencia': 'advertencia',
  'sev1.incumplimiento': 'incumplimiento',

  /* Inicio */
  'dash.desc': 'Asistencia por departamento y empleado, retardos, faltas y tiempo extra del periodo',
  'dash.from': 'Desde',
  'dash.to': 'Hasta',
  'dash.query': 'Consultar',
  'dash.bootstrap': 'Generar checadas de demostración y liquidar',
  'dash.loadError': 'No se pudo cargar el tablero.',
  'dash.seedOk': 'Datos de demostración listos',
  'dash.seedOkDesc': '{a} checadas · {b} jornadas liquidadas',
  'dash.seedFail': 'No se pudieron generar los datos de demostración.',
  'dash.emptyTitle': 'Aún no hay jornadas liquidadas en este periodo',
  'dash.emptyDesc': 'Importa checadas de los lectores y liquida los días para ver aquí los resultados.',
  'dash.emptyBtn': 'Generar datos de demostración',
  'dash.kpi.records': 'Jornadas liquidadas',
  'dash.kpi.recordsHint': 'Un registro por persona y día',
  'dash.kpi.late': 'Retardos',
  'dash.kpi.lateHint': 'Acumulado {a}',
  'dash.kpi.otHoliday': 'Extra + descanso',
  'dash.kpi.otHolidayHint': 'Extra {a} / Día de descanso {b}',
  'dash.kpi.absent': 'Faltas',
  'dash.kpi.absentHint': 'Propuestas por el sistema para revisión de RH',
  'dash.trendTitle': 'Tendencia diaria',
  'dash.trendDesc': 'Jornadas normales, retardos, faltas y horas extra',
  'dash.pieTitle': 'Distribución de estados',
  'dash.pieDesc': 'Composición del periodo',
  'dash.deptTitle': 'Asistencia por departamento',
  'dash.deptDesc': 'La tasa cuenta como asistencia las jornadas normales y los días de descanso trabajados',
  'dash.th.records': 'Jornadas',
  'dash.th.rate': 'Tasa',
  'dash.th.overtime': 'Tiempo extra',
  'dash.empTitle': 'Detalle por empleado',
  'dash.empDesc': 'Ordenado por minutos de retardo',
  'dash.th.work': 'Trabajado',
  'dash.th.ot': 'Extra',
  'dash.th.holiday': 'Descanso',
  'dash.footer':
    'El tiempo extra de esta pantalla es diario. La clasificación en dobles y triples con los topes de la LFT está en Revisión LFT.',

  /* Checadas */
  'logs.desc': 'Checadas recibidas de los lectores Hikvision y entrada y salida de cada día',
  'logs.importTitle': 'Importar checadas',
  'logs.importDesc': 'Pega las checadas del lector como un arreglo JSON',
  'logs.jsonLabel': 'JSON de checadas',
  'logs.keysHint':
    'Claves aceptadas: employeeNo (ID en el lector) o emp_no, event_time, event_type (IN/OUT/ACCESS), auth_mode',
  'logs.importBtn': 'Importar',
  'logs.badJson': 'El JSON no es válido. Debe ser un arreglo.',
  'logs.importOk': '{n} checadas importadas',
  'logs.importSkipped': '{n} sin empleado coincidente se omitieron.',
  'logs.importFail': 'No se pudieron importar las checadas.',
  'logs.loadFail': 'No se pudieron cargar las checadas.',
  'logs.extractTitle': 'Entrada y salida del día',
  'logs.extractDesc': 'Primera checada = entrada; última checada = salida',
  'logs.dateLabel': 'Fecha',
  'logs.allEmp': 'Todos',
  'logs.settleBtn': 'Liquidar este día',
  'logs.settleOk': 'Día liquidado',
  'logs.settleOkDesc': 'Nuevas {a} · Actualizadas {b} · Checadas usadas {c}',
  'logs.settleFail': 'No se pudo liquidar el día.',
  'logs.emptyDay': 'No hay checadas en esta fecha',
  'logs.emptyDayHint': 'Importa checadas o elige otra fecha',
  'logs.th.count': 'Checadas',
  'logs.th.firstIn': 'Entrada',
  'logs.th.lastOut': 'Salida',
  'logs.rawTitle': 'Checadas originales',
  'logs.rawDesc': 'Se muestran {a} de {b}',
  'logs.th.time': 'Fecha y hora',
  'logs.th.kind': 'Tipo',
  'logs.th.auth': 'Verificación',
  'logs.th.terminal': 'Lector',
  'logs.th.source': 'Origen',
  'logs.in': 'Entrada',
  'logs.out': 'Salida',
  'logs.access': 'Acceso',

  /* Jornadas */
  'daily.desc': 'Jornada de cada persona por día: checadas, horas, retardos y ajustes',
  'daily.dateLabel': 'Fecha',
  'daily.allDept': 'Todos los departamentos',
  'daily.settleBtn': 'Liquidar el día',
  'daily.loadFail': 'No se pudieron cargar las jornadas.',
  'daily.settleOk': 'Día liquidado',
  'daily.settleOkDesc': 'Nuevas {a} · Actualizadas {b} · Bloqueadas sin cambio {c}',
  'daily.settleFail': 'No se pudo liquidar el día.',
  'daily.stat.total': 'Jornadas',
  'daily.stat.late': 'Retardos',
  'daily.stat.absent': 'Faltas',
  'daily.stat.overtime': 'Tiempo extra',
  'daily.stat.locked': 'Bloqueadas',
  'daily.listTitle': 'Jornadas del día',
  'daily.listDesc': 'Compara la checada original con la hora usada en el cálculo; los ajustes quedan en el historial',
  'daily.emptyTitle': 'No hay jornadas liquidadas en esta fecha',
  'daily.emptyHint': 'Usa «Liquidar el día» para procesar las checadas',
  'daily.th.kind': 'Tipo de día',
  'daily.th.raw': 'Checada original',
  'daily.th.fixed': 'Hora usada',
  'daily.th.work': 'Trabajado',
  'daily.th.otHoliday': 'Extra/Descanso',
  'daily.th.late': 'Retardo',
  'daily.th.action': 'Acciones',
  'daily.adjustedTag': 'Ajustada',
  'daily.lockedTip': 'Jornada bloqueada',
  'daily.adjustTip': 'Ajustar jornada',
  'daily.historyTip': 'Historial de ajustes',
  'daily.dlg.adjustTitle': 'Ajustar jornada — {name}',
  'daily.dlg.adjustDesc': '{date} · Checada original {a} – {b}. La checada original no cambia.',
  'daily.dlg.checkIn': 'Hora de entrada',
  'daily.dlg.checkOut': 'Hora de salida',
  'daily.dlg.reason': 'Motivo',
  'daily.dlg.reasonPlaceholder': 'Seleccionar motivo',
  'daily.dlg.noteLabel': 'Nota del ajuste',
  'daily.dlg.saveAdjust': 'Guardar ajuste',
  'daily.adjustOk': 'Jornada ajustada',
  'daily.adjustOkDesc': 'El cambio quedó en el historial.',
  'daily.adjustFail': 'No se pudo ajustar la jornada.',
  'daily.dlg.historyTitle': 'Historial de ajustes — {name}',
  'daily.dlg.historyDesc': 'Cambios de la jornada del {date}',
  'daily.noHistory': 'No hay ajustes registrados.',
  'daily.before': 'Antes',
  'daily.after': 'Después',

  /* Revisión LFT */
  'rev.desc': 'Horas ordinarias, dobles y triples de cada semana contra los topes de la Ley Federal del Trabajo',
  'rev.weekLabel': 'Semana (lunes a domingo)',
  'rev.weekRange': '{a} – {b}',
  'rev.prev': 'Semana anterior',
  'rev.next': 'Semana siguiente',
  'rev.run': 'Revisar',
  'rev.seed': 'Generar semana de demostración',
  'rev.seedOk': 'Semana de demostración lista',
  'rev.seedOkDesc': '{n} checadas generadas y liquidadas',
  'rev.seedFail': 'No se pudo generar la semana de demostración.',
  'rev.loadFail': 'No se pudo revisar la semana.',
  'rev.noParamsTitle': 'Esta semana no tiene parámetros legales',
  'rev.goTo2027': 'Ir a la primera semana de 2027',
  'rev.kpi.rules': 'Jornada máxima {year}',
  'rev.kpi.rulesHint': 'Dobles hasta {a} · triples hasta {b} por semana',
  'rev.kpi.employees': 'Personas revisadas',
  'rev.kpi.employeesHint': '{n} con alguna alerta',
  'rev.kpi.violations': 'Incumplimientos',
  'rev.kpi.violationsHint': '{n} afectadas',
  'rev.kpi.warnings': 'Advertencias',
  'rev.kpi.warningsHint': '{n} informativas (domingos y descansos)',
  'rev.emptyTitle': 'No hay jornadas liquidadas en esta semana',
  'rev.emptyDesc': 'Liquida los días en Jornadas o genera una semana de demostración.',
  'rev.alertsTitle': 'Alertas de la semana',
  'rev.alertsDesc': 'Incumplimientos y advertencias, de mayor a menor gravedad',
  'rev.article': 'art. {n} LFT',
  'rev.tableTitle': 'Revisión por persona',
  'rev.tableDesc': 'Haz clic en una fila para ver el detalle por día y sus alertas',
  'rev.th.shift': 'Jornada',
  'rev.th.ordinary': 'Ordinarias',
  'rev.th.double': 'Dobles',
  'rev.th.triple': 'Triples',
  'rev.th.rest': 'Descanso trabajado',
  'rev.th.sundays': 'Domingos',
  'rev.th.alerts': 'Alertas',
  'rev.th.scheduled': 'Programado',
  'rev.th.worked': 'Trabajado',
  'rev.cap': 'tope {a}',
  'rev.restDay': 'descanso',
  'rev.noAlerts': 'Sin alertas',
  'rev.noAlertsLong': 'Esta semana cumple con los topes de la LFT.',
  'rev.footer':
    'Solo horas, sin montos. La revisión se calcula al momento y no se guarda. Las reglas de cálculo están en Parámetros legales y deben validarse con el asesor laboral.',

  /* Parámetros legales */
  'par.desc': 'Jornada máxima y topes de tiempo extra de la LFT por año (solo lectura)',
  'par.loadFail': 'No se pudieron cargar los parámetros legales.',
  'par.byYearTitle': 'Topes por año',
  'par.byYearDesc': 'La jornada semanal baja 2 h por año y el tope de dobles sube 1 h por año (Transitorios Segundo y Cuarto)',
  'par.th.year': 'Año',
  'par.th.weekly': 'Jornada semanal máxima',
  'par.th.doubles': 'Dobles por semana',
  'par.th.triples': 'Triples por semana',
  'par.th.dailyMax': 'Máximo en un día',
  'par.shiftsTitle': 'Tipos de jornada (art. 60 y 61)',
  'par.shiftsDesc': 'El horario nocturno va de {a} a {b}',
  'par.th.shift': 'Tipo',
  'par.th.when': 'Cuándo aplica',
  'par.th.cap': 'Tope diario',
  'par.shift.day': 'Diurna',
  'par.shift.dayWhen': 'Todo el horario entre {a} y {b}',
  'par.shift.night': 'Nocturna',
  'par.shift.nightWhen': 'Todo el horario entre {a} y {b}',
  'par.shift.mixed': 'Mixta',
  'par.shift.mixedWhen': 'Combina ambos, con menos de {a} nocturnas',
  'par.rulesTitle': 'Cómo se calcula la semana',
  'par.rulesDesc': 'Reglas de la revisión, en orden de fecha de lunes a domingo',
  'par.rule1': 'Un día sin horas programadas es día de descanso: lo trabajado se marca aparte.',
  'par.rule2':
    'En un día programado, las ordinarias son lo menor entre lo trabajado, lo programado y el tope diario del tipo de jornada; el resto es tiempo extra. Lo que rebasa la jornada semanal también pasa a extra.',
  'par.rule3': 'El extra es doble hasta {a} al día, en máximo {n} días y hasta el tope semanal del año.',
  'par.rule4': 'El resto es triple. Más de {a} triples en la semana es incumplimiento.',
  'par.rule5': 'Más de 12 h en un día o 7 días trabajados sin descanso también son incumplimientos.',
  'par.note': 'Fuente: {src}. Validar con el asesor laboral. Este sistema no sustituye su opinión.',

  /* Configuración */
  'set.desc': 'Horario de cada persona y motivos de asistencia',
  'set.loadFail': 'No se pudo cargar la configuración.',
  'set.tab.employees': 'Personal',
  'set.tab.reasons': 'Motivos',
  'set.empTitle': 'Horario por persona',
  'set.empDesc': 'Horario, tolerancia, descanso e ID en el lector. El horario define el tipo de jornada para la LFT.',
  'set.th.role': 'Rol',
  'set.th.stdWork': 'Horario',
  'set.th.graceBreak': 'Tolerancia/Descanso (min)',
  'set.th.terminal': 'ID en lector',
  'set.saveOk': 'Datos guardados.',
  'set.saveFail': 'No se pudo guardar.',
  'set.reasonFormTitle': 'Nuevo motivo',
  'set.reasonFormDesc': 'Los motivos explican una jornada al ajustarla',
  'set.reasonCode': 'Código',
  'set.reasonName': 'Nombre',
  'set.reasonNamePlaceholder': 'Retardo por lluvia',
  'set.reasonCategory': 'Categoría',
  'set.reasonDescription': 'Descripción',
  'set.reasonAddBtn': 'Agregar motivo',
  'set.reasonNeedInput': 'Escribe el código y el nombre.',
  'set.reasonAddOk': 'Motivo «{name}» agregado.',
  'set.reasonAddFail': 'No se pudo agregar el motivo.',
  'set.reasonToggleOk': '{name}: {state}',
  'set.reasonUse': 'activo',
  'set.reasonUnuse': 'inactivo',
  'set.reasonToggleFail': 'No se pudo cambiar el estado.',
  'set.reasonDeleteOk': 'Motivo {name} eliminado.',
  'set.reasonDeleteFail': 'No se pudo eliminar.',
  'set.reasonListTitle': 'Motivos registrados',
  'set.reasonListDesc': 'Aparecen al ajustar una jornada',
  'set.th.code': 'Código',
  'set.th.label': 'Nombre',
  'set.th.category': 'Categoría',
  'set.th.description': 'Descripción',
  'set.th.use': 'Activo',
  'set.th.delete': 'Eliminar',
  'set.dlg.title': 'Editar — {name}',
  'set.dlg.desc': '{empNo} · los cambios aplican a las siguientes liquidaciones',
  'set.dlg.role': 'Rol',
  'set.dlg.managerEmpNo': 'N.º del supervisor',
  'set.dlg.stdStart': 'Hora de entrada',
  'set.dlg.stdEnd': 'Hora de salida',
  'set.dlg.grace': 'Tolerancia (min)',
  'set.dlg.break': 'Descanso (min)',
  'set.dlg.terminalId': 'ID de la persona en el lector Hikvision',
} as const;

export type TransKey = keyof typeof es;

export function translate(key: TransKey, vars?: Record<string, string | number>): string {
  const template: string = es[key] ?? key;
  if (!vars) return template;
  return template.replace(/\{(\w+)\}/g, (_, name: string) =>
    vars[name] !== undefined ? String(vars[name]) : `{${name}}`,
  );
}

/** Minutos → "8 h", "8 h 30 min", "45 min". */
export function formatMinutes(minutes?: number | null): string {
  const total = Math.round(minutes ?? 0);
  const sign = total < 0 ? '-' : '';
  const abs = Math.abs(total);
  const hours = Math.floor(abs / 60);
  const rest = abs % 60;
  if (total === 0) return '0 min';
  if (hours === 0) return `${sign}${rest} min`;
  if (rest === 0) return `${sign}${hours} h`;
  return `${sign}${hours} h ${rest} min`;
}

export interface I18n {
  t: (key: TransKey, vars?: Record<string, string | number>) => string;
  fmtMinutes: (minutes?: number | null) => string;
  fmtCount: (n: number) => string;
  fmtDays: (n: number | string) => string;
  fmtPeople: (n: number) => string;
  fmtTimes: (n: number) => string;
}

export function useI18n(): I18n {
  const t = useCallback(
    (key: TransKey, vars?: Record<string, string | number>) => translate(key, vars),
    [],
  );
  const fmtMinutes = useCallback((minutes?: number | null) => formatMinutes(minutes), []);
  const fmtCount = useCallback((n: number) => translate('unit.count', { n }), []);
  const fmtDays = useCallback((n: number | string) => translate('unit.days', { n }), []);
  const fmtPeople = useCallback((n: number) => translate('unit.people', { n }), []);
  const fmtTimes = useCallback((n: number) => translate('unit.times', { n }), []);
  return { t, fmtMinutes, fmtCount, fmtDays, fmtPeople, fmtTimes };
}
