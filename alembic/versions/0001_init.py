"""init: users + doctor_patients tables

Revision ID: 0001_init
Revises:
Create Date: 2026-04-28
"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001_init"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("telegram_id", sa.BigInteger(), nullable=False),
        sa.Column("username", sa.String(length=64), nullable=True),
        sa.Column("full_name", sa.String(length=255), nullable=True),
        sa.Column("timezone", sa.String(length=64), nullable=False, server_default="Europe/Moscow"),
        sa.Column("locale", sa.String(length=8), nullable=False, server_default="ru"),
        sa.Column("consent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_users")),
        sa.UniqueConstraint("telegram_id", name=op.f("uq_users_telegram_id")),
    )
    op.create_index(op.f("ix_users_telegram_id"), "users", ["telegram_id"], unique=False)

    op.create_table(
        "doctor_patients",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("doctor_id", sa.Integer(), nullable=False),
        sa.Column("patient_telegram_id", sa.BigInteger(), nullable=False),
        sa.Column("patient_full_name", sa.String(length=255), nullable=True),
        sa.Column("patient_username", sa.String(length=64), nullable=True),
        sa.Column("linked_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(
            ["doctor_id"], ["users.id"],
            name=op.f("fk_doctor_patients_doctor_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_doctor_patients")),
        sa.UniqueConstraint(
            "doctor_id", "patient_telegram_id",
            name="uq_doctor_patients_doctor_patient",
        ),
    )
    op.create_index(op.f("ix_doctor_patients_doctor_id"), "doctor_patients", ["doctor_id"], unique=False)
    op.create_index(op.f("ix_doctor_patients_patient_telegram_id"), "doctor_patients", ["patient_telegram_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_doctor_patients_patient_telegram_id"), table_name="doctor_patients")
    op.drop_index(op.f("ix_doctor_patients_doctor_id"), table_name="doctor_patients")
    op.drop_table("doctor_patients")
    op.drop_index(op.f("ix_users_telegram_id"), table_name="users")
    op.drop_table("users")
