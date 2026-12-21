"""Pruebas unitarias de la revisión de asistencia según la LFT 2027 (ATT-2, R1 a R4).

Las funciones probadas son puras: no usan base de datos.
"""

from datetime import date, timedelta

import pytest
from services.legal_review import (
    DEFAULT_PARAMETERS,
    DayInput,
    LegalParams,
    classify_shift,
    review_week,
)

H = 60  # minutos por hora
MONDAY_2027 = date(2027, 1, 4)  # lunes


def params(year: int = 2027) -> LegalParams:
    return LegalParams(**DEFAULT_PARAMETERS[year])


def week(*days: tuple[int, int]) -> list[DayInput]:
    """Arma la semana desde el lunes: cada tupla es (trabajado, programado) en minutos."""
    return [
        DayInput(work_date=MONDAY_2027 + timedelta(days=i), worked_minutes=w, scheduled_minutes=s)
        for i, (w, s) in enumerate(days)
    ]


def codes(result) -> list[str]:
    return [a.code for a in result.alerts]


# --------------------------------------------------------------- R1 parámetros
def test_r1_1_jornada_y_tope_de_dobles_por_anio():
    esperado = {2027: (46, 9), 2028: (44, 10), 2029: (42, 11), 2030: (40, 12)}
    for year, (jornada, dobles) in esperado.items():
        p = params(year)
        assert p.max_weekly_minutes == jornada * H
        assert p.double_weekly_cap_minutes == dobles * H


def test_r1_2_limites_comunes_a_todos_los_anios():
    for year in (2027, 2028, 2029, 2030):
        p = params(year)
        assert p.double_daily_cap_minutes == 4 * H
        assert p.double_max_days == 4
        assert p.triple_weekly_cap_minutes == 4 * H
        assert p.max_daily_total_minutes == 12 * H
        assert (p.daily_cap_day_minutes, p.daily_cap_night_minutes, p.daily_cap_mixed_minutes) == (
            480,
            420,
            450,
        )
        assert (p.night_start, p.night_end) == ("20:00", "06:00")
        assert p.mixed_night_max_minutes == 210


# ------------------------------------------------------------ R2 tipo de jornada
@pytest.mark.parametrize(
    ("start", "end", "tipo"),
    [
        ("09:00", "18:00", "diurna"),  # R2.1
        ("06:00", "14:00", "diurna"),  # R2.1 en el borde de las 6:00
        ("22:00", "05:00", "nocturna"),  # R2.2 cruza la medianoche
        ("20:00", "03:00", "nocturna"),  # R2.2 en el borde de las 20:00
        ("14:00", "22:00", "mixta"),  # R2.3: 2 h nocturnas
        ("17:00", "00:30", "nocturna"),  # R2.3: 4.5 h nocturnas
    ],
)
def test_r2_clasifica_el_tipo_de_jornada(start, end, tipo):
    assert classify_shift(start, end, params()) == tipo


def test_r2_3_mixta_con_3_5_horas_nocturnas_o_mas_es_nocturna():
    # 16:30 a 23:30: 3.5 h entre 20:00 y 23:30
    assert classify_shift("16:30", "23:30", params()) == "nocturna"
    # 16:31 a 23:29: 3 h 29 min nocturnas
    assert classify_shift("16:31", "23:29", params()) == "mixta"


# ------------------------------------------------------- R3 revisión semanal
def test_r3_caso_del_documento_57_horas_en_2027():
    """Documento §16: semana de 57 h en 2027 = 46 ordinarias, 9 dobles y 2 triples."""
    dias = week(
        (11 * H, 8 * H),  # lun: 3 h extra
        (11 * H, 8 * H),  # mar: 3 h extra
        (int(10.5 * H), 8 * H),  # mié: 2.5 h extra
        (int(8.5 * H), 8 * H),  # jue: 0.5 h extra → 9 h dobles en 4 días
        (10 * H, 8 * H),  # vie: 2 h extra en el 5.º día → triples
        (6 * H, 6 * H),  # sáb: programado 6 h
        (0, 0),  # dom: descanso
    )
    r = review_week(dias, params(), shift_type="diurna")
    assert r.worked_minutes == 57 * H
    assert r.ordinary_minutes == 46 * H
    assert r.double_minutes == 9 * H
    assert r.triple_minutes == 2 * H
    assert "EXTRA_MAS_DE_4_DIAS" in codes(r)
    assert "TOPE_DOBLES_ALCANZADO" in codes(r)
    assert "TRIPLES_EXCEDEN_TOPE" not in codes(r)


def test_r3_2_el_tope_diario_del_tipo_limita_la_ordinaria():
    # Nocturna: tope 7 h. Programado 8 h y trabajado 8 h → 1 h extra.
    r = review_week(week((8 * H, 8 * H)), params(), shift_type="nocturna")
    assert r.ordinary_minutes == 7 * H
    assert r.double_minutes == 1 * H


def test_r3_3_lo_que_rebasa_la_jornada_semanal_pasa_a_extra():
    # 6 días de 8 h programadas y trabajadas = 48 h; tope 2027 = 46 h → 2 h extra el sábado.
    r = review_week(week(*[(8 * H, 8 * H)] * 6), params(), shift_type="diurna")
    assert r.ordinary_minutes == 46 * H
    assert r.double_minutes == 2 * H
    assert r.days[5].extra_minutes == 2 * H


def test_r3_4_mas_de_4_horas_extra_en_un_dia_son_triples():
    r = review_week(week((14 * H, 8 * H)), params(), shift_type="diurna")
    # 6 h extra: 4 dobles + 2 triples
    assert r.double_minutes == 4 * H
    assert r.triple_minutes == 2 * H


def test_r3_4_el_tope_semanal_de_dobles_cambia_por_anio():
    # 3 días con 4 h extra = 12 h extra. 2027 tope 9 h; 2030 tope 12 h.
    dias = week(*[(12 * H, 8 * H)] * 3)
    r27 = review_week(dias, params(2027), shift_type="diurna")
    r30 = review_week(dias, params(2030), shift_type="diurna")
    assert (r27.double_minutes, r27.triple_minutes) == (9 * H, 3 * H)
    assert (r30.double_minutes, r30.triple_minutes) == (12 * H, 0)


def test_r3_5_trabajo_en_dia_de_descanso_no_es_ordinario_ni_extra():
    r = review_week(
        week((0, 8 * H), (0, 8 * H), (0, 8 * H), (0, 8 * H), (0, 8 * H), (5 * H, 0)),
        params(),
        "diurna",
    )
    assert r.rest_day_minutes == 5 * H
    assert r.ordinary_minutes == 0
    assert r.double_minutes == 0


# ---------------------------------------------------------------- R4 alertas
def alert(result, code):
    return next(a for a in result.alerts if a.code == code)


def test_r4_1_mas_de_4_horas_extra_en_un_dia():
    r = review_week(week((13 * H, 8 * H)), params(), "diurna")
    a = alert(r, "EXTRA_DIARIO_MAYOR_4H")
    assert a.severity == "advertencia"
    assert a.article == "66"
    assert a.work_date == MONDAY_2027
    assert (a.measured, a.limit) == (5 * H, 4 * H)


def test_r4_4_triples_por_encima_de_4_horas_es_incumplimiento():
    # 4 días con 4 h extra = 16 h: 9 dobles y 7 triples (> 4)
    r = review_week(week(*[(12 * H, 8 * H)] * 4), params(), "diurna")
    a = alert(r, "TRIPLES_EXCEDEN_TOPE")
    assert a.severity == "incumplimiento"
    assert a.article == "68"
    assert (a.measured, a.limit) == (7 * H, 4 * H)


def test_r4_5_mas_de_12_horas_en_un_dia():
    r = review_week(week((int(12.5 * H), 8 * H)), params(), "diurna")
    assert alert(r, "JORNADA_DIARIA_MAYOR_12H").severity == "incumplimiento"


def test_r4_5_exactamente_12_horas_no_alerta():
    r = review_week(week((12 * H, 8 * H)), params(), "diurna")
    assert "JORNADA_DIARIA_MAYOR_12H" not in codes(r)


def test_r4_6_siete_dias_trabajados_sin_descanso():
    r = review_week(week(*[(6 * H, 6 * H)] * 6, (2 * H, 0)), params(), "diurna")
    a = alert(r, "SIN_DIA_DE_DESCANSO")
    assert (a.severity, a.article) == ("incumplimiento", "69")


def test_r4_7_y_r4_8_domingo_y_descanso_trabajados():
    r = review_week(
        week((0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (4 * H, 0)), params(), "diurna"
    )
    assert alert(r, "DOMINGO_TRABAJADO").article == "71"
    assert alert(r, "DESCANSO_TRABAJADO").article == "73"
    assert r.sundays_worked == 1


def test_r4_9_turno_programado_por_encima_del_tope_diario():
    r = review_week(week((9 * H, 9 * H)), params(), "diurna")
    a = alert(r, "TURNO_EXCEDE_TOPE_DIARIO")
    assert (a.measured, a.limit) == (9 * H, 8 * H)


def test_r4_10_turno_programado_por_encima_de_la_jornada_semanal():
    r = review_week(week(*[(8 * H, 8 * H)] * 6), params(), "diurna")  # 48 h programadas
    a = alert(r, "TURNO_EXCEDE_JORNADA_SEMANAL")
    assert (a.measured, a.limit, a.article) == (48 * H, 46 * H, "59")


def test_semana_normal_sin_alertas():
    r = review_week(week(*[(8 * H, 8 * H)] * 5, (0, 0), (0, 0)), params(), "diurna")
    assert r.alerts == []
    assert (r.ordinary_minutes, r.double_minutes, r.triple_minutes) == (40 * H, 0, 0)
