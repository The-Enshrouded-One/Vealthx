"""
Entities 8, 9, 10: RegisteredTransaction, EncumbranceRecord, Deed Models
"""

import uuid
from typing import Optional, List, Dict, Any, TYPE_CHECKING
from sqlalchemy import String, Integer, Numeric, Boolean, Text, Date, JSON, ForeignKey, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from apps.api.app.db.session import Base
from apps.api.app.models.provenance import ProvenanceMixin

if TYPE_CHECKING:
    from apps.api.app.models.land import LandRecord


class RegisteredTransaction(Base, ProvenanceMixin):
    """
    Entity 8: RegisteredTransaction - Registered title transfer instrument from Kaveri 2.0.
    """
    __tablename__ = "registered_transactions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    land_record_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("land_records.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    sro_code: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    sro_name: Mapped[str] = mapped_column(String(100), nullable=False)

    document_number: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    book_number: Mapped[str] = mapped_column(String(10), default="1", nullable=False)
    registration_year: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    registration_date: Mapped[Optional[Date]] = mapped_column(Date, nullable=True)

    deed_nature: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        doc="SALE_DEED, GIFT_DEED, PARTITION_DEED, RELEASE_DEED, MORTGAGE, WILL"
    )

    consideration_value: Mapped[float] = mapped_column(Numeric(15, 2), default=0.0, nullable=False)
    stamp_duty_paid: Mapped[float] = mapped_column(Numeric(15, 2), default=0.0, nullable=False)

    executant_parties: Mapped[Optional[List[Dict[str, Any]]]] = mapped_column(
        JSON,
        nullable=True,
        doc="List of sellers / donors / executants with names and roles"
    )

    claimant_parties: Mapped[Optional[List[Dict[str, Any]]]] = mapped_column(
        JSON,
        nullable=True,
        doc="List of buyers / donees / claimants with names and roles"
    )

    # Relationships
    land_record: Mapped[Optional["LandRecord"]] = relationship(
        "LandRecord",
        back_populates="registered_transactions"
    )

    deeds: Mapped[List["Deed"]] = relationship(
        "Deed",
        back_populates="registered_transaction",
        cascade="all, delete-orphan"
    )

    encumbrance_records: Mapped[List["EncumbranceRecord"]] = relationship(
        "EncumbranceRecord",
        back_populates="registered_transaction"
    )


class EncumbranceRecord(Base, ProvenanceMixin):
    """
    Entity 9: EncumbranceRecord - Encumbrance Certificate entry (Form 15 / Form 16).
    """
    __tablename__ = "encumbrance_records"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    land_record_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("land_records.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    registered_transaction_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("registered_transactions.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    ec_number: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    ec_form_type: Mapped[str] = mapped_column(
        String(50),
        default="FORM_15_STATEMENT",
        nullable=False,
        doc="FORM_15_STATEMENT (Encumbered) or FORM_16_NIL (Nil Encumbrance)"
    )

    period_from_date: Mapped[Optional[Date]] = mapped_column(Date, nullable=True)
    period_to_date: Mapped[Optional[Date]] = mapped_column(Date, nullable=True)
    encumbrance_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_cleared: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    land_record: Mapped["LandRecord"] = relationship("LandRecord", back_populates="encumbrance_records")
    registered_transaction: Mapped[Optional["RegisteredTransaction"]] = relationship(
        "RegisteredTransaction",
        back_populates="encumbrance_records"
    )


class Deed(Base, ProvenanceMixin):
    """
    Entity 10: Deed - Detailed legal instrument recitals and property schedule boundaries.
    """
    __tablename__ = "deeds"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    registered_transaction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("registered_transactions.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    deed_title: Mapped[str] = mapped_column(String(255), nullable=False)
    schedule_east_boundary: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    schedule_west_boundary: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    schedule_north_boundary: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    schedule_south_boundary: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    schedule_measurements: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    recitals_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    scanned_file_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Relationships
    registered_transaction: Mapped["RegisteredTransaction"] = relationship(
        "RegisteredTransaction",
        back_populates="deeds"
    )
