/**
 * Cliente de la API del backend FastAPI (`/api/v1`).
 * Usa `fetch` en el mismo origen; Next.js (desarrollo) o Nginx (producción) reenvían `/api`
 * al backend. Sustituye a `@metagptx/web-sdk` (ATT-2, R7.2).
 */

export class ApiError extends Error {
  status: number;
  data: unknown;
  constructor(status: number, data: unknown, message: string) {
    super(message);
    this.status = status;
    this.data = data;
  }
}

async function request<T>(url: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(url, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...(init.headers ?? {}) },
    credentials: 'same-origin',
  });
  const text = await response.text();
  let data: unknown = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = { detail: text };
    }
  }
  if (!response.ok) throw new ApiError(response.status, data, `HTTP ${response.status}`);
  return data as T;
}

/** Llamada a un endpoint de dominio. En GET, `data` se ignora: los parámetros van en la URL. */
export async function callApi<T = unknown>(
  url: string,
  method: 'GET' | 'POST' | 'PUT' | 'DELETE',
  data: Record<string, unknown> = {},
): Promise<T> {
  return request<T>(url, { method, body: method === 'GET' ? undefined : JSON.stringify(data) });
}

/** Convierte el `detail` de FastAPI (texto, arreglo u objeto) en un mensaje legible. */
function stringifyDetail(detail: unknown): string {
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        if (typeof item === 'string') return item;
        const row = item as { loc?: unknown[]; msg?: string };
        const field = Array.isArray(row?.loc) ? row.loc.filter((p) => p !== 'body').join('.') : '';
        return [field, row?.msg].filter(Boolean).join(': ');
      })
      .filter(Boolean)
      .join(' / ');
  }
  if (detail && typeof detail === 'object') {
    const row = detail as { msg?: string; message?: string };
    return row.msg ?? row.message ?? '';
  }
  return '';
}

export function apiError(e: unknown, fallback = 'No se pudo completar la solicitud.'): string {
  const err = e as { data?: { detail?: unknown }; message?: string };
  const detail = stringifyDetail(err?.data?.detail);
  if (detail) return detail;
  return typeof err?.message === 'string' && err.message ? err.message : fallback;
}

/* ------------------------------------------------------ tipos del dominio */
export interface Employee {
  id: number;
  emp_no: string;
  name: string;
  department: string;
  position?: string;
  role?: string;
  std_start?: string;
  std_end?: string;
  break_minutes?: number;
  grace_minutes?: number;
  terminal_user_id?: string;
  manager_emp_no?: string;
  active?: boolean;
}

export interface AccessLog {
  id: number;
  emp_no: string;
  employee_name?: string;
  terminal_id?: string;
  device_name?: string;
  event_time: string;
  event_date?: string;
  event_type?: string;
  auth_mode?: string;
  source?: string;
}

export interface DailyAttendance {
  id: number;
  emp_no: string;
  employee_name?: string;
  department?: string;
  work_date: string;
  day_type?: string;
  raw_check_in?: string | null;
  raw_check_out?: string | null;
  check_in?: string | null;
  check_out?: string | null;
  log_count?: number;
  scheduled_minutes?: number;
  work_minutes?: number;
  overtime_minutes?: number;
  night_minutes?: number;
  holiday_minutes?: number;
  late_minutes?: number;
  early_leave_minutes?: number;
  status?: string;
  reason_code?: string;
  reason_note?: string;
  adjusted?: boolean;
  adjusted_by?: string;
  adjust_history?: string;
  locked?: boolean;
}

export interface AttendanceReason {
  id: number;
  code: string;
  name: string;
  category?: string;
  requires_approval?: boolean;
  sort_order?: number;
  description?: string;
  active?: boolean;
}

export interface DashboardData {
  period_start: string;
  period_end: string;
  summary: {
    total_records: number;
    normal: number;
    late: number;
    early_leave: number;
    absent: number;
    holiday_work: number;
    overtime_minutes: number;
    holiday_minutes: number;
    late_minutes: number;
  };
  by_department: Array<{
    department: string;
    records: number;
    normal: number;
    late: number;
    absent: number;
    holiday_work: number;
    overtime_minutes: number;
    late_minutes: number;
    attendance_rate: number;
  }>;
  by_employee: Array<{
    emp_no: string;
    employee_name?: string;
    department?: string;
    records: number;
    work_minutes: number;
    overtime_minutes: number;
    holiday_minutes: number;
    late_count: number;
    late_minutes: number;
    absent_days: number;
  }>;
  trend: Array<{ date: string; normal: number; late: number; absent: number; overtime_minutes: number }>;
}

/* ------------------------------------------------- revisión LFT (ATT-2) */
export interface LegalParameters {
  year: number;
  max_weekly_minutes: number;
  double_weekly_cap_minutes: number;
  double_daily_cap_minutes: number;
  double_max_days: number;
  triple_weekly_cap_minutes: number;
  max_daily_total_minutes: number;
  daily_cap_day_minutes: number;
  daily_cap_night_minutes: number;
  daily_cap_mixed_minutes: number;
  night_start: string;
  night_end: string;
  mixed_night_max_minutes: number;
  source?: string | null;
}

export type Severity = 'info' | 'advertencia' | 'incumplimiento';
export type ShiftType = 'diurna' | 'nocturna' | 'mixta';

export interface LegalAlert {
  code: string;
  severity: Severity;
  article: string;
  message: string;
  work_date?: string | null;
  measured?: number | null;
  limit?: number | null;
}

export interface LegalDay {
  work_date: string;
  worked_minutes: number;
  scheduled_minutes: number;
  ordinary_minutes: number;
  extra_minutes: number;
  double_minutes: number;
  triple_minutes: number;
  rest_day_minutes: number;
  is_sunday: boolean;
}

export interface LegalEmployeeReview {
  emp_no: string;
  employee_name: string;
  department: string;
  schedule: string;
  shift_type: ShiftType;
  daily_cap_minutes: number;
  worked_minutes: number;
  scheduled_minutes: number;
  ordinary_minutes: number;
  double_minutes: number;
  triple_minutes: number;
  rest_day_minutes: number;
  sundays_worked: number;
  days_worked: number;
  days: LegalDay[];
  alerts: LegalAlert[];
}

export interface LegalReview {
  week_start: string;
  week_end: string;
  year: number;
  parameters: LegalParameters;
  summary: {
    employees: number;
    employees_with_alerts: number;
    employees_with_violations: number;
    alerts_by_severity: Record<Severity, number>;
  };
  employees: LegalEmployeeReview[];
}

/* --------------------------------------------------- CRUD genérico */
type EntityQuery = {
  query?: Record<string, unknown>;
  sort?: string;
  limit?: number;
  skip?: number;
};

interface EntityList<T> {
  items: T[];
  total: number;
}

/** Consulta una tabla del CRUD genérico `/api/v1/entities/<entidad>`. */
export async function queryAll<T>(entity: string, options: EntityQuery = {}): Promise<T[]> {
  const params = new URLSearchParams();
  if (options.query && Object.keys(options.query).length) params.set('query', JSON.stringify(options.query));
  if (options.sort) params.set('sort', options.sort);
  params.set('limit', String(options.limit ?? 500));
  params.set('skip', String(options.skip ?? 0));
  const result = await request<EntityList<T>>(`/api/v1/entities/${entity}?${params.toString()}`);
  return result?.items ?? [];
}

export async function createEntity<T>(entity: string, data: Record<string, unknown>): Promise<T> {
  return request<T>(`/api/v1/entities/${entity}`, { method: 'POST', body: JSON.stringify(data) });
}

export async function updateEntity<T>(entity: string, id: number, data: Record<string, unknown>): Promise<T> {
  return request<T>(`/api/v1/entities/${entity}/${id}`, { method: 'PUT', body: JSON.stringify(data) });
}

export async function deleteEntity(entity: string, id: number): Promise<void> {
  await request<unknown>(`/api/v1/entities/${entity}/${id}`, { method: 'DELETE' });
}

/* ------------------------------------------------- utilidades de vista */
export function fmtTime(value?: string | null): string {
  if (!value) return '—';
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return '—';
  return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
}

export function todayISO(): string {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

export function shiftDays(iso: string, days: number): string {
  const d = new Date(`${iso}T00:00:00`);
  d.setDate(d.getDate() + days);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

/** Lunes de la semana de `iso` (la semana legal va de lunes a domingo). */
export function mondayOf(iso: string): string {
  const d = new Date(`${iso}T00:00:00`);
  const offset = (d.getDay() + 6) % 7;
  return shiftDays(iso, -offset);
}

/* ---------------------------------------- código → clave de traducción */
export const STATUS_KEY = {
  normal: 'status.normal',
  late: 'status.late',
  early_leave: 'status.early_leave',
  absent: 'status.absent',
  holiday_work: 'status.holiday_work',
  business_trip: 'status.business_trip',
} as const;

export const DAY_TYPE_KEY = {
  weekday: 'dayType.weekday',
  saturday: 'dayType.saturday',
  sunday: 'dayType.sunday',
  holiday: 'dayType.holiday',
} as const;

export const ROLE_KEY = {
  employee: 'role.employee',
  hr: 'role.hr',
  manager: 'role.manager',
} as const;

export const CATEGORY_KEY = {
  late: 'category.late',
  early_leave: 'category.early_leave',
  absent: 'category.absent',
  holiday_work: 'category.holiday_work',
  business_trip: 'category.business_trip',
  etc: 'category.etc',
} as const;
