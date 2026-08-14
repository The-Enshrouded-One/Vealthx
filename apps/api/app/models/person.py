"""
Entities 1, 2, 11, 12: Person, PersonAlias, FamilyMember, FamilyRelationship Models
"""

import uuid
from typing import Optional, List, TYPE_CHECKING
from sqlalchemy import String, Integer, Boolean, Text, ForeignKey, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from apps.api.app.db.session import Base
from apps.api.app.models.provenance import ProvenanceMixin

if TYPE_CHECKING:
    from apps.api.app.models.land import Owner, OwnershipRecord
    from apps.api.app.models.evidence import MatchResult


class Person(Base, ProvenanceMixin):
    """
    Entity 1: Person - Individual identity record for ancestors, co-parceners, or claimants.
    """
    __tablename__ = "persons"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    primary_name_en: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    primary_name_kn: Mapped[Optional[str]] = mapped_column(String(255), index=True, nullable=True)
    father_or_husband_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    gender: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    approx_birth_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    approx_death_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_deceased: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    aliases: Mapped[List["PersonAlias"]] = relationship(
        "PersonAlias",
        back_populates="person",
        cascade="all, delete-orphan"
    )

    owners: Mapped[List["Owner"]] = relationship(
        "Owner",
        back_populates="person"
    )

    family_members: Mapped[List["FamilyMember"]] = relationship(
        "FamilyMember",
        back_populates="person"
    )

    match_results: Mapped[List["MatchResult"]] = relationship(
        "MatchResult",
        back_populates="person"
    )


class PersonAlias(Base, ProvenanceMixin):
    """
    Entity 2: PersonAlias - Known name variations, honorifics, patronymics, and transliterations.
    """
    __tablename__ = "person_aliases"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    person_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("persons.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    alias_name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    alias_type: Mapped[str] = mapped_column(
        String(50),
        default="TRANSLITERATION",
        nullable=False,
        doc="KANNADA_UNICODE, TRANSLITERATION, PATRONYMIC, HONORIFIC_SUFFIX, NICKNAME"
    )
    language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    normalized_phonetic_code: Mapped[Optional[str]] = mapped_column(String(100), index=True, nullable=True)

    # Relationships
    person: Mapped["Person"] = relationship("Person", back_populates="aliases")


class FamilyMember(Base, ProvenanceMixin):
    """
    Entity 11: FamilyMember - Node in a lineage family tree graph.
    """
    __tablename__ = "family_members"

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

    family_tree_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        index=True,
        nullable=False,
        default=uuid.uuid4
    )

    member_name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    member_name_kn: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    generation_level: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    life_status: Mapped[str] = mapped_column(String(20), default="UNKNOWN", nullable=False)
    is_coparcener: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    person: Mapped[Optional["Person"]] = relationship("Person", back_populates="family_members")

    out_relationships: Mapped[List["FamilyRelationship"]] = relationship(
        "FamilyRelationship",
        foreign_keys="[FamilyRelationship.from_member_id]",
        back_populates="from_member",
        cascade="all, delete-orphan"
    )

    in_relationships: Mapped[List["FamilyRelationship"]] = relationship(
        "FamilyRelationship",
        foreign_keys="[FamilyRelationship.to_member_id]",
        back_populates="to_member",
        cascade="all, delete-orphan"
    )


class FamilyRelationship(Base, ProvenanceMixin):
    """
    Entity 12: FamilyRelationship - Edge in a lineage family tree graph.
    """
    __tablename__ = "family_relationships"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    from_member_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("family_members.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    to_member_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("family_members.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    relationship_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        doc="PARENT_OF, CHILD_OF, SPOUSE_OF, SIBLING_OF, COPARCENER_WITH"
    )

    verification_source: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Relationships
    from_member: Mapped["FamilyMember"] = relationship(
        "FamilyMember",
        foreign_keys=[from_member_id],
        back_populates="out_relationships"
    )

    to_member: Mapped["FamilyMember"] = relationship(
        "FamilyMember",
        foreign_keys=[to_member_id],
        back_populates="in_relationships"
    )
