"""Revisión de la asistencia según la Ley Federal del Trabajo reformada (DOF 1/05/2026).

Spec: specs/ATT-2-nextjs-y-revision-lft. Documento: CAL-03, CAL-04, CAL-05, CAL-06, CAL-08.

El módulo tiene dos partes:
- Funciones puras (``classify_shift``, ``review_week``): no tocan la base de datos.
- ``LegalReviewService``: lee empleados, jornadas y parámetros y llama a las funciones puras.

Todo se expresa en minutos. Nada se expresa en dinero (ADR-004 del documento).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date, timedelta
from typing import Literal

from models.daily_attendances import Daily_attendances
from models.employees import Employees
from models.legal_parameters import Legal_parameters
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

H = 60
ShiftType = Literal["diurna", "nocturna", "mixta"]
Severity = Literal["info", "advertencia", "incumplimiento"]

# R1.1 y R1.2. Fuente: arts. 59, 60, 61, 66 y 68 de la LFT y transitorios del decreto.
_COMMON = {
    "double_daily_cap_minutes": 4 * H,
    "double_max_days": 4,
    "triple_weekly_cap_minutes": 4 * H,
    "max_daily_total_minutes": 12 * H,
    "daily_cap_day_minutes": 8 * H,
    "daily_cap_night_minutes": 7 * H,
    "daily_cap_mixed_minutes": int(7.5 * H),
    "night_start": "20:00",
    "night_end": "06:00",
    "mixed_night_max_minutes": int(3.5 * H),
}
_SOURCE = "LFT arts. 59-61, 66 y 68; decreto DOF 01/05/2026, transitorios segundo y cuarto"

DEFAULT_PARAMETERS: dict[int, dict] = {
    year: {
        "year": year,
        "max_weekly_minutes": weekly * H,
        "double_weekly_cap_minutes": doubles * H,
        **_COMMON,
    }
    for year, weekly, doubles in ((2027, 46, 9), (2028, 44, 10), (2029, 42, 11), (2030, 40, 12))
}


@dataclass(frozen=True)
class LegalParams:
    year: int
    max_weekly_minutes: int
    double_weekly_cap_minutes: int
    double_daily_cap_minutes: int
    double_max_days: int
    triple_weekly_cap_minutes: int
    max_daily_total_minutes: int
    daily_cap_day_minutes: int
    daily_cap_night_minutes: int
    daily_cap_mixed_minutes: int
    night_start: str
    night_end: str
    mixed_night_max_minutes: int

    @classmethod
    def from_row(cls, row: Legal_parameters) -> LegalParams:
        return cls(**{f: getattr(row, f) for f in cls.__dataclass_fields__})

    def daily_cap(self, shift_type: ShiftType) -> int:
        return {
            "diurna": self.daily_cap_day_minutes,
            "nocturna": self.daily_cap_night_minutes,
            "mixta": self.daily_cap_mixed_minutes,
        }[shift_type]


@dataclass(frozen=True)
class DayInput:
    work_date: date
    worked_minutes: int
    scheduled_minutes: int  # 0 = día de descanso


@dataclass
class Alert:
    code: str
    severity: Severity
    article: str
    message: str
    work_date: date | None = None
    measured: int | None = None
    limit: int | None = None


@dataclass
class DayResult:
    work_date: date
    worked_minutes: int
    scheduled_minutes: int
    ordinary_minutes: int = 0
    extra_minutes: int = 0
    double_minutes: int = 0
    triple_minutes: int = 0
    rest_day_minutes: int = 0
    is_sunday: bool = False


@dataclass
class WeekResult:
    worked_minutes: int = 0
    scheduled_minutes: int = 0
    ordinary_minutes: int = 0
    double_minutes: int = 0
    triple_minutes: int = 0
    rest_day_minutes: int = 0
    sundays_worked: int = 0
    days_worked: int = 0
    days: list[DayResult] = field(default_factory=list)
    alerts: list[Alert] = field(default_factory=list)


# ------------------------------------------------------------ R2 tipo de jornada
def _to_minutes(hhmm: str) -> int:
    h, m = (int(x) for x in hhmm.strip().split(":"))
    return h * H + m


def _night_minutes(start: int, end: int, night_start: int, night_end: int) -> int:
    """Minutos entre ``start`` y ``end`` (en minutos absolutos, puede pasar de 1440)
    que caen en el horario nocturno."""
    total = 0
    # El intervalo puede abarcar dos días calendario; se revisan las ventanas nocturnas
    # del día anterior, del día y del siguiente.
    for day in (-1, 0, 1):
        n_start = day * 1440 + night_start
        n_end = (day + 1) * 1440 + night_end
        total += max(0, min(end, n_end) - max(start, n_start))
    return total


def classify_shift(std_start: str, std_end: str, params: LegalParams) -> ShiftType:
    """Clasifica un horario como diurna, nocturna o mixta (art. 60)."""
    start = _to_minutes(std_start)
    end = _to_minutes(std_end)
    if end <= start:
        end += 1440
    length = end - start
    night = _night_minutes(
        start, end, _to_minutes(params.night_start), _to_minutes(params.night_end)
    )
    if night == 0:
        return "diurna"
    if night >= length:
        return "nocturna"
    return "mixta" if night < params.mixed_night_max_minutes else "nocturna"


# ------------------------------------------------------- R3 y R4 revisión semanal
def _fmt(minutes: int) -> str:
    h, m = divmod(minutes, H)
    return f"{h} h" if m == 0 else f"{h} h {m} min"


def review_week(days: list[DayInput], params: LegalParams, shift_type: ShiftType) -> WeekResult:
    """Revisa una semana (lunes a domingo) de una persona contra la LFT.

    Reglas (en orden de fecha):
    1. Día sin horas programadas: todo lo trabajado es trabajo en día de descanso (R3.5).
    2. Día programado: ordinaria = mín(trabajado, programado, tope diario); resto = extra (R3.2).
    3. La ordinaria que rebasa la jornada semanal pasa a extra (R3.3).
    4. Extra: doble hasta 4 h al día, en máximo 4 días y hasta el tope semanal; resto triple (R3.4).
    """
    result = WeekResult()
    daily_cap = params.daily_cap(shift_type)
    double_days = 0
    extra_days = 0

    for d in sorted(days, key=lambda x: x.work_date):
        day = DayResult(
            work_date=d.work_date,
            worked_minutes=d.worked_minutes,
            scheduled_minutes=d.scheduled_minutes,
            is_sunday=d.work_date.weekday() == 6,
        )
        result.days.append(day)
        result.scheduled_minutes += d.scheduled_minutes

        # R4.9: el horario programado rebasa el tope diario de su tipo
        if d.scheduled_minutes > daily_cap:
            result.alerts.append(
                Alert(
                    "TURNO_EXCEDE_TOPE_DIARIO",
                    "incumplimiento",
                    "60 y 61",
                    f"Turno programado de {_fmt(d.scheduled_minutes)}; "
                    f"el tope de la jornada {shift_type} es {_fmt(daily_cap)}.",
                    d.work_date,
                    d.scheduled_minutes,
                    daily_cap,
                )
            )

        if d.worked_minutes <= 0:
            continue
        result.days_worked += 1
        result.worked_minutes += d.worked_minutes

        # R4.5: más de 12 h en un día
        if d.worked_minutes > params.max_daily_total_minutes:
            result.alerts.append(
                Alert(
                    "JORNADA_DIARIA_MAYOR_12H",
                    "incumplimiento",
                    "68",
                    f"Trabajó {_fmt(d.worked_minutes)} en un día; el máximo es "
                    f"{_fmt(params.max_daily_total_minutes)}.",
                    d.work_date,
                    d.worked_minutes,
                    params.max_daily_total_minutes,
                )
            )

        if day.is_sunday:
            result.sundays_worked += 1
            result.alerts.append(
                Alert(
                    "DOMINGO_TRABAJADO",
                    "info",
                    "71",
                    "Trabajó en domingo: corresponde prima dominical.",
                    d.work_date,
                    d.worked_minutes,
                )
            )

        # R3.5: día de descanso
        if d.scheduled_minutes <= 0:
            day.rest_day_minutes = d.worked_minutes
            result.rest_day_minutes += d.worked_minutes
            result.alerts.append(
                Alert(
                    "DESCANSO_TRABAJADO",
                    "info",
                    "73",
                    f"Trabajó {_fmt(d.worked_minutes)} en su día de descanso.",
                    d.work_date,
                    d.worked_minutes,
                )
            )
            continue

        # R3.2 y R3.3
        ordinary = min(d.worked_minutes, d.scheduled_minutes, daily_cap)
        weekly_left = max(params.max_weekly_minutes - result.ordinary_minutes, 0)
        ordinary = min(ordinary, weekly_left)
        extra = d.worked_minutes - ordinary
        day.ordinary_minutes = ordinary
        day.extra_minutes = extra
        result.ordinary_minutes += ordinary

        if extra <= 0:
            continue
        extra_days += 1

        # R4.1
        if extra > params.double_daily_cap_minutes:
            result.alerts.append(
                Alert(
                    "EXTRA_DIARIO_MAYOR_4H",
                    "advertencia",
                    "66",
                    f"{_fmt(extra)} de tiempo extra en un día; lo que pasa de "
                    f"{_fmt(params.double_daily_cap_minutes)} se cuenta como triple.",
                    d.work_date,
                    extra,
                    params.double_daily_cap_minutes,
                )
            )

        # R3.4
        double = 0
        if double_days < params.double_max_days:
            weekly_double_left = max(params.double_weekly_cap_minutes - result.double_minutes, 0)
            double = min(extra, params.double_daily_cap_minutes, weekly_double_left)
            if double > 0:
                double_days += 1
        day.double_minutes = double
        day.triple_minutes = extra - double
        result.double_minutes += double
        result.triple_minutes += extra - double

    # R4.2
    if extra_days > params.double_max_days:
        result.alerts.append(
            Alert(
                "EXTRA_MAS_DE_4_DIAS",
                "advertencia",
                "66",
                f"Tiempo extra en {extra_days} días; las dobles se permiten en máximo "
                f"{params.double_max_days} días a la semana.",
                measured=extra_days,
                limit=params.double_max_days,
            )
        )
    # R4.3
    if result.double_minutes >= params.double_weekly_cap_minutes:
        result.alerts.append(
            Alert(
                "TOPE_DOBLES_ALCANZADO",
                "advertencia",
                "66",
                f"Alcanzó el tope semanal de {_fmt(params.double_weekly_cap_minutes)} dobles de "
                f"{params.year}; lo que siga se cuenta como triple.",
                measured=result.double_minutes,
                limit=params.double_weekly_cap_minutes,
            )
        )
    # R4.4
    if result.triple_minutes > params.triple_weekly_cap_minutes:
        result.alerts.append(
            Alert(
                "TRIPLES_EXCEDEN_TOPE",
                "incumplimiento",
                "68",
                f"{_fmt(result.triple_minutes)} triples en la semana; el máximo es "
                f"{_fmt(params.triple_weekly_cap_minutes)}.",
                measured=result.triple_minutes,
                limit=params.triple_weekly_cap_minutes,
            )
        )
    # R4.6
    if result.days_worked >= 7:
        result.alerts.append(
            Alert(
                "SIN_DIA_DE_DESCANSO",
                "incumplimiento",
                "69",
                "Trabajó los 7 días de la semana sin día de descanso.",
                measured=result.days_worked,
                limit=6,
            )
        )
    # R4.10
    if result.scheduled_minutes > params.max_weekly_minutes:
        result.alerts.append(
            Alert(
                "TURNO_EXCEDE_JORNADA_SEMANAL",
                "incumplimiento",
                "59",
                f"Tiene {_fmt(result.scheduled_minutes)} programadas en la semana; la jornada "
                f"máxima de {params.year} es {_fmt(params.max_weekly_minutes)}.",
                measured=result.scheduled_minutes,
                limit=params.max_weekly_minutes,
            )
        )
    return result


# ------------------------------------------------------------------ servicio
class LegalParamsNotFoundError(Exception):
    def __init__(self, year: int):
        super().__init__(year)
        self.year = year


def monday_of(any_day: date) -> date:
    return any_day - timedelta(days=any_day.weekday())


def _serialize(obj):
    data = asdict(obj)
    for key, value in list(data.items()):
        if isinstance(value, date):
            data[key] = value.isoformat()
    return data


class LegalReviewService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def params_for(self, year: int) -> LegalParams:
        row = (
            await self.db.execute(select(Legal_parameters).where(Legal_parameters.year == year))
        ).scalar_one_or_none()
        if row is None:
            raise LegalParamsNotFoundError(year)
        return LegalParams.from_row(row)

    async def review(self, any_day: date, emp_nos: list[str] | None = None) -> dict:
        start = monday_of(any_day)
        end = start + timedelta(days=6)
        params = await self.params_for(start.year)

        stmt = select(Employees).where(Employees.active.isnot(False))
        if emp_nos:
            stmt = stmt.where(Employees.emp_no.in_(emp_nos))
        employees = (await self.db.execute(stmt.order_by(Employees.emp_no))).scalars().all()

        rows = (
            (
                await self.db.execute(
                    select(Daily_attendances)
                    .where(Daily_attendances.work_date >= start)
                    .where(Daily_attendances.work_date <= end)
                )
            )
            .scalars()
            .all()
        )
        by_emp: dict[str, list[Daily_attendances]] = {}
        for r in rows:
            by_emp.setdefault(r.emp_no, []).append(r)

        out = []
        counts = {"info": 0, "advertencia": 0, "incumplimiento": 0}
        with_alerts = with_violations = 0
        for emp in employees:
            shift = classify_shift(emp.std_start or "09:00", emp.std_end or "18:00", params)
            days = [
                DayInput(r.work_date, r.work_minutes or 0, r.scheduled_minutes or 0)
                for r in by_emp.get(emp.emp_no, [])
            ]
            res = review_week(days, params, shift)
            for a in res.alerts:
                counts[a.severity] += 1
            if res.alerts:
                with_alerts += 1
            if any(a.severity == "incumplimiento" for a in res.alerts):
                with_violations += 1
            out.append(
                {
                    "emp_no": emp.emp_no,
                    "employee_name": emp.name,
                    "department": emp.department,
                    "schedule": f"{emp.std_start or '09:00'}-{emp.std_end or '18:00'}",
                    "shift_type": shift,
                    "daily_cap_minutes": params.daily_cap(shift),
                    "worked_minutes": res.worked_minutes,
                    "scheduled_minutes": res.scheduled_minutes,
                    "ordinary_minutes": res.ordinary_minutes,
                    "double_minutes": res.double_minutes,
                    "triple_minutes": res.triple_minutes,
                    "rest_day_minutes": res.rest_day_minutes,
                    "sundays_worked": res.sundays_worked,
                    "days_worked": res.days_worked,
                    "days": [_serialize(d) for d in res.days],
                    "alerts": [_serialize(a) for a in res.alerts],
                }
            )
        return {
            "week_start": start.isoformat(),
            "week_end": end.isoformat(),
            "year": params.year,
            "parameters": asdict(params),
            "summary": {
                "employees": len(out),
                "employees_with_alerts": with_alerts,
                "employees_with_violations": with_violations,
                "alerts_by_severity": counts,
            },
            "employees": out,
        }
