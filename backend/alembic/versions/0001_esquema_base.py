"""Esquema base de TimeLedger (ATT-3).

Crea las tablas vigentes después de ATT-2: checadas, jornadas, empleados (sin columnas de pago
ni de vacaciones, decisión D-B), motivos, parámetros legales de la LFT y sesión.
No incluye restricciones de unicidad ni permisos de solo inserción: llegan con ATT-4.

Revision ID: 0001
Revises:
Create Date: 2026-12-21
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "access_logs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("emp_no", sa.String(), nullable=False),
        sa.Column("employee_name", sa.String(), nullable=True),
        sa.Column("terminal_id", sa.String(), nullable=True),
        sa.Column("device_name", sa.String(), nullable=True),
        sa.Column("event_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("event_date", sa.Date(), nullable=True),
        sa.Column("event_type", sa.String(), nullable=True),
        sa.Column("auth_mode", sa.String(), nullable=True),
        sa.Column("source", sa.String(), nullable=True),
        sa.Column("raw_payload", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_access_logs_id"), "access_logs", ["id"], unique=False)
    op.create_index(
        op.f("ix_access_logs_terminal_id"), "access_logs", ["terminal_id"], unique=False
    )
    op.create_table(
        "attendance_reasons",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("code", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("category", sa.String(), nullable=True),
        sa.Column("pay_effect", sa.String(), nullable=True),
        sa.Column("deduct_rate", sa.Float(), nullable=True),
        sa.Column("requires_approval", sa.Boolean(), nullable=True),
        sa.Column("offsettable", sa.Boolean(), nullable=True),
        sa.Column("sort_order", sa.Integer(), nullable=True),
        sa.Column("description", sa.String(), nullable=True),
        sa.Column("active", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_attendance_reasons_id"), "attendance_reasons", ["id"], unique=False)
    op.create_table(
        "daily_attendances",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("emp_no", sa.String(), nullable=False),
        sa.Column("employee_name", sa.String(), nullable=True),
        sa.Column("department", sa.String(), nullable=True),
        sa.Column("work_date", sa.Date(), nullable=False),
        sa.Column("day_type", sa.String(), nullable=True),
        sa.Column("raw_check_in", sa.DateTime(timezone=True), nullable=True),
        sa.Column("raw_check_out", sa.DateTime(timezone=True), nullable=True),
        sa.Column("check_in", sa.DateTime(timezone=True), nullable=True),
        sa.Column("check_out", sa.DateTime(timezone=True), nullable=True),
        sa.Column("log_count", sa.Integer(), nullable=True),
        sa.Column("scheduled_minutes", sa.Integer(), nullable=True),
        sa.Column("work_minutes", sa.Integer(), nullable=True),
        sa.Column("overtime_minutes", sa.Integer(), nullable=True),
        sa.Column("night_minutes", sa.Integer(), nullable=True),
        sa.Column("holiday_minutes", sa.Integer(), nullable=True),
        sa.Column("late_minutes", sa.Integer(), nullable=True),
        sa.Column("early_leave_minutes", sa.Integer(), nullable=True),
        sa.Column("offset_minutes", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(), nullable=True),
        sa.Column("reason_code", sa.String(), nullable=True),
        sa.Column("reason_note", sa.String(), nullable=True),
        sa.Column("adjusted", sa.Boolean(), nullable=True),
        sa.Column("adjusted_by", sa.String(), nullable=True),
        sa.Column("adjust_history", sa.String(), nullable=True),
        sa.Column("confirm_status", sa.String(), nullable=True),
        sa.Column("approval_id", sa.Integer(), nullable=True),
        sa.Column("leave_request_id", sa.Integer(), nullable=True),
        sa.Column("locked", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_daily_attendances_approval_id"), "daily_attendances", ["approval_id"], unique=False
    )
    op.create_index(op.f("ix_daily_attendances_id"), "daily_attendances", ["id"], unique=False)
    op.create_index(
        op.f("ix_daily_attendances_leave_request_id"),
        "daily_attendances",
        ["leave_request_id"],
        unique=False,
    )
    op.create_table(
        "employees",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("emp_no", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("department", sa.String(), nullable=False),
        sa.Column("position", sa.String(), nullable=True),
        sa.Column("role", sa.String(), nullable=True),
        sa.Column("email", sa.String(), nullable=True),
        sa.Column("std_start", sa.String(), nullable=True),
        sa.Column("std_end", sa.String(), nullable=True),
        sa.Column("break_minutes", sa.Integer(), nullable=True),
        sa.Column("grace_minutes", sa.Integer(), nullable=True),
        sa.Column("hire_date", sa.Date(), nullable=True),
        sa.Column("terminal_user_id", sa.String(), nullable=True),
        sa.Column("manager_emp_no", sa.String(), nullable=True),
        sa.Column("active", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_employees_id"), "employees", ["id"], unique=False)
    op.create_index(
        op.f("ix_employees_terminal_user_id"), "employees", ["terminal_user_id"], unique=False
    )
    op.create_table(
        "legal_parameters",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("max_weekly_minutes", sa.Integer(), nullable=False),
        sa.Column("double_weekly_cap_minutes", sa.Integer(), nullable=False),
        sa.Column("double_daily_cap_minutes", sa.Integer(), nullable=False),
        sa.Column("double_max_days", sa.Integer(), nullable=False),
        sa.Column("triple_weekly_cap_minutes", sa.Integer(), nullable=False),
        sa.Column("max_daily_total_minutes", sa.Integer(), nullable=False),
        sa.Column("daily_cap_day_minutes", sa.Integer(), nullable=False),
        sa.Column("daily_cap_night_minutes", sa.Integer(), nullable=False),
        sa.Column("daily_cap_mixed_minutes", sa.Integer(), nullable=False),
        sa.Column("night_start", sa.String(), nullable=False),
        sa.Column("night_end", sa.String(), nullable=False),
        sa.Column("mixed_night_max_minutes", sa.Integer(), nullable=False),
        sa.Column("source", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_legal_parameters_id"), "legal_parameters", ["id"], unique=False)
    op.create_index(op.f("ix_legal_parameters_year"), "legal_parameters", ["year"], unique=True)
    op.create_table(
        "oidc_states",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("state", sa.String(length=255), nullable=False),
        sa.Column("nonce", sa.String(length=255), nullable=False),
        sa.Column("code_verifier", sa.String(length=255), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_oidc_states_id"), "oidc_states", ["id"], unique=False)
    op.create_index(op.f("ix_oidc_states_state"), "oidc_states", ["state"], unique=True)
    op.create_table(
        "users",
        sa.Column("id", sa.String(length=255), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=True),
        sa.Column("role", sa.String(length=50), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True
        ),
        sa.Column("last_login", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_id"), "users", ["id"], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_users_id"), table_name="users")
    op.drop_table("users")
    op.drop_index(op.f("ix_oidc_states_state"), table_name="oidc_states")
    op.drop_index(op.f("ix_oidc_states_id"), table_name="oidc_states")
    op.drop_table("oidc_states")
    op.drop_index(op.f("ix_legal_parameters_year"), table_name="legal_parameters")
    op.drop_index(op.f("ix_legal_parameters_id"), table_name="legal_parameters")
    op.drop_table("legal_parameters")
    op.drop_index(op.f("ix_employees_terminal_user_id"), table_name="employees")
    op.drop_index(op.f("ix_employees_id"), table_name="employees")
    op.drop_table("employees")
    op.drop_index(op.f("ix_daily_attendances_leave_request_id"), table_name="daily_attendances")
    op.drop_index(op.f("ix_daily_attendances_id"), table_name="daily_attendances")
    op.drop_index(op.f("ix_daily_attendances_approval_id"), table_name="daily_attendances")
    op.drop_table("daily_attendances")
    op.drop_index(op.f("ix_attendance_reasons_id"), table_name="attendance_reasons")
    op.drop_table("attendance_reasons")
    op.drop_index(op.f("ix_access_logs_terminal_id"), table_name="access_logs")
    op.drop_index(op.f("ix_access_logs_id"), table_name="access_logs")
    op.drop_table("access_logs")
    # ### end Alembic commands ###
