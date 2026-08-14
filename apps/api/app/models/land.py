"""
Entities 4, 5, 6, 7: LandRecord, Owner, OwnershipRecord, MutationRecord Models
"""

import uuid
from typing import Optional, List, TYPE_CHECKING
from sqlalchemy import String, Integer, Numeric, Boolean, Text, Date, ForeignKey, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from apps.api.app.db.session import Base
from apps.api.app.models.provenance import ProvenanceMixin

if TYPE_CHECKING:
    from apps.api.app.models.location import Location
    from apps.api.app.models.person import Person
    from apps.api.app.models.transaction import RegisteredTransaction, EncumbranceRecord
    from apps.api.app.models.survey import Plot
    from apps.api.app.models.evidence import MatchResult


class LandRecord(Base, ProvenanceMixin):
    """
    Entity 4: LandRecord - Revenue land unit (Bhoomi RTC / Pahani record).
    Identified by Survey No, Surnoc, Hissa No within a specific Location.
    """
    __tablename__ = "land_records"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    location_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("locations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    survey_number: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    surnoc: Mapped[str] = mapped_column(String(10), default="*", nullable=False)
    hissa_number: Mapped[str] = mapped_column(String(20), index=True, nullable=False, default="*")
    khata_number: Mapped[Optional[str]] = mapped_column(String(50), index=True, nullable=True)

    tenure_type: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        doc="Patta, Inam, Jamma Bane, Sagavali Bane, Government Kharab"
    )

    total_area_acres: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_area_guntas: Mapped[float] = mapped_column(Numeric(5, 2), default=0.0, nullable=False)
    total_area_annas: Mapped[float] = mapped_column(Numeric(5, 2), default=0.0, nullable=False)

    land_classification: Mapped[str] = mapped_column(
        String(50),
        default="DRY",
        nullable=False,
        doc="DRY (Kushki), WET (Tari), GARDEN (Bagayat), A_KHARAB, B_KHARAB"
    )

    tax_assessment_amount: Mapped[float] = mapped_column(Numeric(10, 2), default=0.0, nullable=False)

    # Relationships
    location: Mapped["Location"] = relationship("Location", back_populates="land_records")

    ownership_records: Mapped[List["OwnershipRecord"]] = relationship(
        "OwnershipRecord",
        back_populates="land_record",
        cascade="all, delete-orphan"
    )

    mutation_records: Mapped[List["MutationRecord"]] = relationship(
        "MutationRecord",
        back_populates="land_record",
        cascade="all, delete-orphan"
    )

    registered_transactions: Mapped[List["RegisteredTransaction"]] = relationship(
        "RegisteredTransaction",
        back_populates="land_record"
    )

    encumbrance_records: Mapped[List["EncumbranceRecord"]] = relationship(
        "EncumbranceRecord",
        back_populates="land_record"
    )

    plots: Mapped[List["Plot"]] = relationship(
        "Plot",
        back_populates="land_record"
    )


class Owner(Base, ProvenanceMixin):
    """
    Entity 5: Owner - Identified owner or holding entity from revenue/registration records.
    """
    __tablename__ = "owners"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    person_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("persons.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    raw_owner_name_en: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    raw_owner_name_kn: Mapped[Optional[str]] = mapped_column(String(255), index=True, nullable=True)
    father_or_husband_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Relationships
    person: Mapped[Optional["Person"]] = relationship("Person", back_populates="owners")

    ownership_records: Mapped[List["OwnershipRecord"]] = relationship(
        "OwnershipRecord",
        back_populates="owner"
    )


class OwnershipRecord(Base, ProvenanceMixin):
    """
    Entity 6: OwnershipRecord - Revenue record of holding/possession (RTC Column 9 entry).
    IMPORTANT: This represents a revenue entry of possession, NOT legal title guarantee!
    Supports multiple owners per survey number, share fractions, and historical versioning.
    """
    __tablename__ = "ownership_records"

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

    owner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("owners.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    extent_acres: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    extent_guntas: Mapped[float] = mapped_column(Numeric(5, 2), default=0.0, nullable=False)
    share_fraction: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, doc="e.g. 1/2, 1/4, Joint")
    holding_type: Mapped[str] = mapped_column(String(50), default="SOLE_POSSESSION", nullable=False)

    start_date: Mapped[Optional[Date]] = mapped_column(Date, nullable=True)
    end_date: Mapped[Optional[Date]] = mapped_column(Date, nullable=True)
    is_current: Mapped[bool] = mapped_column(Boolean, default=True, index=True, nullable=False)
    acquisition_mode: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Relationships
    land_record: Mapped["LandRecord"] = relationship("LandRecord", back_populates="ownership_records")
    owner: Mapped["Owner"] = relationship("Owner", back_populates="ownership_records")


class MutationRecord(Base, ProvenanceMixin):
    """
    Entity 7: MutationRecord - Mutation Register (MR) entry recording ownership updates.
    Links previous_owner -> next_owner across transactions or inheritances.
    """
    __tablename__ = "mutation_records"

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

    mr_number: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    mutation_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        doc="INHERITANCE (Varse), PARTITION (Vibhagavara), SALE (Krayaga), GIFT, MORTGAGE, PODI_SPLIT"
    )
    approval_status: Mapped[str] = mapped_column(String(50), default="APPROVED", nullable=False)

    order_number: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    order_date: Mapped[Optional[Date]] = mapped_column(Date, nullable=True)

    previous_owner_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("owners.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    next_owner_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("owners.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    description_text_kn: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description_text_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    land_record: Mapped["LandRecord"] = relationship("LandRecord", back_populates="mutation_records")
    previous_owner: Mapped[Optional["Owner"]] = relationship("Owner", foreign_keys=[previous_owner_id])
    next_owner: Mapped[Optional["Owner"]] = relationship("Owner", foreign_keys=[next_owner_id])
