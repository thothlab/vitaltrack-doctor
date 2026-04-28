from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampedMixin


class User(Base, TimestampedMixin):
    """A doctor. One row per Telegram account on the doctor bot."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    telegram_id: Mapped[int] = mapped_column(
        BigInteger, unique=True, index=True, nullable=False
    )
    username: Mapped[Optional[str]] = mapped_column(String(64))
    full_name: Mapped[Optional[str]] = mapped_column(String(255))
    timezone: Mapped[str] = mapped_column(String(64), default="Europe/Moscow", nullable=False)
    locale: Mapped[str] = mapped_column(String(8), default="ru", nullable=False)

    # Consent / lifecycle
    consent_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    patients = relationship(
        "DoctorPatient",
        back_populates="doctor",
        cascade="all, delete-orphan",
    )


class DoctorPatient(Base, TimestampedMixin):
    """Mirror of doctor↔patient linkage. Patient identity lives in the patient
    service; we keep their telegram_id and a denormalized display name for
    quick listings.
    """

    __tablename__ = "doctor_patients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    doctor_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    patient_telegram_id: Mapped[int] = mapped_column(BigInteger, index=True, nullable=False)
    patient_full_name: Mapped[Optional[str]] = mapped_column(String(255))
    patient_username: Mapped[Optional[str]] = mapped_column(String(64))
    linked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    doctor = relationship("User", back_populates="patients")

    __table_args__ = (
        UniqueConstraint("doctor_id", "patient_telegram_id", name="uq_doctor_patients_doctor_patient"),
    )
