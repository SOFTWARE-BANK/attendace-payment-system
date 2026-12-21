"""Motor de liquidación de asistencia.

Toma las checadas crudas de los lectores Hikvision (access_logs), obtiene la entrada y la
salida de cada día y calcula minutos trabajados, retardo, salida anticipada, extra, nocturnos y
de día de descanso en daily_attendances. No calcula dinero (ADR-004).
La revisión contra los topes de la LFT vive en services/legal_review.py (ATT-2).
"""

import json
import logging
from datetime import UTC, date, datetime, time, timedelta
from typing import Any

from models.access_logs import Access_logs
from models.daily_attendances import Daily_attendances
from models.employees import Employees
from sqlalchemy import select

logger = logging.getLogger(__name__)

# Horario nocturno de la LFT (art. 60): de 20:00 a 06:00. ATT-2, R6.3.
NIGHT_START = 20
NIGHT_END = 6


def parse_hhmm(value: str | None, fallback: str) -> time:
    """Convierte 'HH:MM' en un objeto time."""
    raw = (value or fallback or "09:00").strip()
    try:
        parts = raw.split(":")
        return time(int(parts[0]), int(parts[1]) if len(parts) > 1 else 0)
    except (ValueError, IndexError):
        hh, mm = fallback.split(":")
        return time(int(hh), int(mm))


def to_naive(value: datetime | None) -> datetime | None:
    """Quita la zona horaria para simplificar el cálculo."""
    if value is None:
        return None
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    if value.tzinfo is not None:
        value = value.astimezone(UTC).replace(tzinfo=None)
    return value


def as_utc(value: datetime | None) -> datetime | None:
    """Etiqueta la hora de pared como UTC para que no se reinterprete al guardar (ver H-09)."""
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def day_type_of(work_date: date) -> str:
    """Tipo de día según el día de la semana (provisional hasta turnos, ATT-7)."""
    weekday = work_date.weekday()
    if weekday == 5:
        return "saturday"
    if weekday == 6:
        return "sunday"
    return "weekday"


def night_minutes_between(start: datetime, end: datetime) -> int:
    """Minutos trabajados entre las 20:00 y las 06:00 (art. 60 LFT)."""
    if not start or not end or end <= start:
        return 0
    total = 0
    cursor = start
    while cursor < end:
        nxt = min(cursor + timedelta(minutes=1), end)
        hour = cursor.hour
        if hour >= NIGHT_START or hour < NIGHT_END:
            total += int((nxt - cursor).total_seconds() // 60)
        cursor = nxt
    return total


class AttendanceEngine:
    """Liquidación diaria de asistencia."""

    def __init__(self, db):
        self.db = db

    # ------------------------------------------------------------------ consulta
    async def load_employees(self, emp_nos: list[str] | None = None) -> dict[str, Employees]:
        stmt = select(Employees)
        result = await self.db.execute(stmt)
        rows = result.scalars().all()
        mapping = {row.emp_no: row for row in rows if row.active is not False}
        if emp_nos:
            mapping = {k: v for k, v in mapping.items() if k in emp_nos}
        return mapping

    # --------------------------------------------- entrada y salida del día
    async def extract_pairs(self, work_date: date) -> dict[str, dict[str, Any]]:
        """Obtiene, por empleado, la primera entrada y la última salida del día."""
        start = datetime.combine(work_date, time(0, 0))
        end = start + timedelta(days=1)
        # Los límites del día llevan la misma etiqueta UTC que las checadas guardadas (as_utc);
        # sin ella, PostgreSQL los interpreta en la zona horaria del proceso (ATT-3, R5.2).
        stmt = (
            select(Access_logs)
            .where(Access_logs.event_time >= as_utc(start))
            .where(Access_logs.event_time < as_utc(end))
            .order_by(Access_logs.event_time.asc())
        )
        result = await self.db.execute(stmt)
        logs = result.scalars().all()

        grouped: dict[str, dict[str, Any]] = {}
        for log in logs:
            event_time = to_naive(log.event_time)
            if event_time is None:
                continue
            bucket = grouped.setdefault(
                log.emp_no,
                {"first_in": None, "last_out": None, "count": 0, "name": log.employee_name},
            )
            bucket["count"] += 1
            etype = (log.event_type or "ACCESS").upper()
            # Entrada = primer IN; si no hay IN, la primera checada del día
            if etype == "IN" or bucket["first_in"] is None:
                if bucket["first_in"] is None or event_time < bucket["first_in"]:
                    if etype != "OUT" or bucket["first_in"] is None:
                        bucket["first_in"] = event_time
            if etype in ("OUT", "ACCESS"):
                if bucket["last_out"] is None or event_time > bucket["last_out"]:
                    bucket["last_out"] = event_time
            if bucket["last_out"] is None or event_time > bucket["last_out"]:
                bucket["last_out"] = event_time
        for bucket in grouped.values():
            if (
                bucket["first_in"]
                and bucket["last_out"]
                and bucket["last_out"] <= bucket["first_in"]
            ):
                bucket["last_out"] = None
        return grouped

    # ------------------------------------------------------------ cálculo
    def compute_metrics(
        self,
        employee: Employees,
        work_date: date,
        check_in: datetime | None,
        check_out: datetime | None,
        day_type: str,
    ) -> dict[str, Any]:
        """Calcula minutos trabajados, retardo, salida anticipada, extra y nocturnos."""
        std_start = parse_hhmm(employee.std_start, "09:00")
        std_end = parse_hhmm(employee.std_end, "18:00")
        break_minutes = employee.break_minutes if employee.break_minutes is not None else 60
        grace = employee.grace_minutes if employee.grace_minutes is not None else 0

        planned_in = datetime.combine(work_date, std_start)
        planned_out = datetime.combine(work_date, std_end)
        if planned_out <= planned_in:
            planned_out += timedelta(days=1)
        scheduled = max(int((planned_out - planned_in).total_seconds() // 60) - break_minutes, 0)

        metrics = {
            "scheduled_minutes": 0 if day_type != "weekday" else scheduled,
            "work_minutes": 0,
            "overtime_minutes": 0,
            "night_minutes": 0,
            "holiday_minutes": 0,
            "late_minutes": 0,
            "early_leave_minutes": 0,
        }
        if not check_in or not check_out:
            return metrics

        gross = int((check_out - check_in).total_seconds() // 60)
        if gross <= 0:
            return metrics
        worked = max(gross - (break_minutes if gross > 240 else 0), 0)
        metrics["work_minutes"] = worked
        metrics["night_minutes"] = night_minutes_between(check_in, check_out)

        if day_type in ("saturday", "sunday", "holiday"):
            metrics["holiday_minutes"] = worked
            metrics["overtime_minutes"] = 0
            return metrics

        late = int((check_in - planned_in).total_seconds() // 60)
        metrics["late_minutes"] = max(late - grace, 0) if late > 0 else 0
        early = int((planned_out - check_out).total_seconds() // 60)
        metrics["early_leave_minutes"] = max(early, 0)
        metrics["overtime_minutes"] = max(worked - scheduled, 0)
        return metrics

    def decide_status(self, metrics: dict[str, Any], day_type: str, has_log: bool) -> str:
        """Propone el estado del día a partir del cálculo."""
        if not has_log:
            return "absent"
        if day_type in ("saturday", "sunday", "holiday"):
            return "holiday_work"
        if metrics["late_minutes"] > 0 and metrics["early_leave_minutes"] > 0:
            return "late"
        if metrics["late_minutes"] > 0:
            return "late"
        if metrics["early_leave_minutes"] > 0:
            return "early_leave"
        return "normal"

    # ------------------------------------------------------- liquidación diaria
    async def settle_date(
        self, work_date: date, emp_nos: list[str] | None = None
    ) -> dict[str, Any]:
        """Liquida un día. No toca los registros bloqueados."""
        employees = await self.load_employees(emp_nos)
        pairs = await self.extract_pairs(work_date)
        day_type = day_type_of(work_date)

        existing_stmt = select(Daily_attendances).where(Daily_attendances.work_date == work_date)
        existing_result = await self.db.execute(existing_stmt)
        existing = {row.emp_no: row for row in existing_result.scalars().all()}

        created, updated, skipped = 0, 0, 0
        for emp_no, employee in employees.items():
            record = existing.get(emp_no)
            if record is not None and (record.locked or record.confirm_status == "ceo_approved"):
                skipped += 1
                continue

            bucket = pairs.get(emp_no, {})
            raw_in = bucket.get("first_in")
            raw_out = bucket.get("last_out")
            log_count = bucket.get("count", 0)

            if day_type != "weekday" and not raw_in:
                # Día de descanso sin checadas: no se liquida
                if record is None:
                    continue

            metrics = self.compute_metrics(employee, work_date, raw_in, raw_out, day_type)
            status = self.decide_status(metrics, day_type, bool(raw_in))
            reason_code = None
            reason_note = None

            if status == "absent":
                reason_code = "ABSENT"
                reason_note = "Sin checadas en el lector"
            elif status == "holiday_work":
                reason_code = "HOLIDAY_WORK"
                reason_note = "Checadas en día de descanso"
            elif status == "late":
                reason_code = "LATE_TRAFFIC"
                reason_note = f"Retardo de {metrics['late_minutes']} min (propuesto)"
            elif status == "early_leave":
                reason_code = "EARLY_LEAVE"
                reason_note = (
                    f"Salida anticipada de {metrics['early_leave_minutes']} min (propuesta)"
                )
            else:
                reason_code = "NORMAL"

            payload = {
                "emp_no": emp_no,
                "employee_name": employee.name,
                "department": employee.department,
                "work_date": work_date,
                "day_type": day_type,
                "raw_check_in": as_utc(raw_in),
                "raw_check_out": as_utc(raw_out),
                "log_count": log_count,
                "offset_minutes": (record.offset_minutes if record else 0) or 0,
                "status": status,
                "confirm_status": "draft",
                "locked": False,
                **metrics,
            }

            if record is None:
                payload["check_in"] = as_utc(raw_in)
                payload["check_out"] = as_utc(raw_out)
                payload["reason_code"] = reason_code
                payload["reason_note"] = reason_note
                payload["adjusted"] = False
                payload["adjust_history"] = "[]"
                self.db.add(Daily_attendances(**payload))
                created += 1
            else:
                # Se conservan las horas ajustadas a mano
                if not record.adjusted:
                    record.check_in = as_utc(raw_in)
                    record.check_out = as_utc(raw_out)
                    record.reason_code = reason_code
                    record.reason_note = reason_note
                for key, value in payload.items():
                    if key in (
                        "check_in",
                        "check_out",
                        "reason_code",
                        "reason_note",
                        "adjusted",
                        "adjust_history",
                    ):
                        continue
                    setattr(record, key, value)
                if record.adjusted and record.check_in:
                    manual = self.compute_metrics(
                        employee,
                        work_date,
                        to_naive(record.check_in),
                        to_naive(record.check_out),
                        day_type,
                    )
                    for key, value in manual.items():
                        setattr(record, key, value)
                if record.confirm_status == "rejected":
                    record.confirm_status = "draft"
                updated += 1

        await self.db.commit()
        return {
            "work_date": work_date.isoformat(),
            "day_type": day_type,
            "created": created,
            "updated": updated,
            "locked_skipped": skipped,
            "employees_processed": len(employees),
            "logs_matched": sum(v.get("count", 0) for v in pairs.values()),
        }

    # ------------------------------------------------------------- tablero
    async def dashboard(self, period_start: date, period_end: date) -> dict[str, Any]:
        """Resumen del tablero por departamento y empleado."""
        stmt = (
            select(Daily_attendances)
            .where(Daily_attendances.work_date >= period_start)
            .where(Daily_attendances.work_date <= period_end)
        )
        result = await self.db.execute(stmt)
        records = result.scalars().all()

        summary = {
            "total_records": len(records),
            "normal": 0,
            "late": 0,
            "early_leave": 0,
            "absent": 0,
            "holiday_work": 0,
            "overtime_minutes": 0,
            "holiday_minutes": 0,
            "late_minutes": 0,
        }
        by_dept: dict[str, dict[str, Any]] = {}
        by_emp: dict[str, dict[str, Any]] = {}
        trend: dict[str, dict[str, Any]] = {}

        for r in records:
            status = r.status or "normal"
            if status in summary:
                summary[status] += 1
            summary["overtime_minutes"] += r.overtime_minutes or 0
            summary["holiday_minutes"] += r.holiday_minutes or 0
            summary["late_minutes"] += r.late_minutes or 0

            dept = r.department or "Sin departamento"
            d = by_dept.setdefault(
                dept,
                {
                    "department": dept,
                    "records": 0,
                    "normal": 0,
                    "late": 0,
                    "absent": 0,
                    "holiday_work": 0,
                    "overtime_minutes": 0,
                    "late_minutes": 0,
                },
            )
            d["records"] += 1
            if status in d:
                d[status] += 1
            d["overtime_minutes"] += r.overtime_minutes or 0
            d["late_minutes"] += r.late_minutes or 0

            e = by_emp.setdefault(
                r.emp_no,
                {
                    "emp_no": r.emp_no,
                    "employee_name": r.employee_name,
                    "department": dept,
                    "records": 0,
                    "work_minutes": 0,
                    "overtime_minutes": 0,
                    "holiday_minutes": 0,
                    "late_count": 0,
                    "late_minutes": 0,
                    "absent_days": 0,
                },
            )
            e["records"] += 1
            e["work_minutes"] += r.work_minutes or 0
            e["overtime_minutes"] += r.overtime_minutes or 0
            e["holiday_minutes"] += r.holiday_minutes or 0
            if (r.late_minutes or 0) > 0:
                e["late_count"] += 1
                e["late_minutes"] += r.late_minutes or 0
            if status == "absent":
                e["absent_days"] += 1

            key = r.work_date.isoformat()
            t = trend.setdefault(
                key, {"date": key, "normal": 0, "late": 0, "absent": 0, "overtime_minutes": 0}
            )
            if status in t:
                t[status] += 1
            t["overtime_minutes"] += r.overtime_minutes or 0

        for d in by_dept.values():
            d["attendance_rate"] = (
                round((d["normal"] + d["holiday_work"]) / d["records"] * 100, 1)
                if d["records"]
                else 0
            )

        return {
            "period_start": period_start.isoformat(),
            "period_end": period_end.isoformat(),
            "summary": summary,
            "by_department": sorted(by_dept.values(), key=lambda x: -x["records"]),
            "by_employee": sorted(by_emp.values(), key=lambda x: -x["late_minutes"]),
            "trend": sorted(trend.values(), key=lambda x: x["date"]),
        }

    # ------------------------------------------------ historial de ajustes
    @staticmethod
    def append_history(raw: str | None, entry: dict[str, Any]) -> str:
        try:
            history = json.loads(raw) if raw else []
            if not isinstance(history, list):
                history = []
        except (ValueError, TypeError):
            history = []
        history.append(entry)
        return json.dumps(history, ensure_ascii=False)
