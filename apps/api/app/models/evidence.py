"""
Entities 16, 17, 18, 19, 20: SourceDocument, SearchSession, MatchResult, Evidence, ConfidenceAssessment Models
"""

import uuid
from typing import Optional, List, Dict, Any, TYPE_CHECKING
from sqlalchemy import String, Integer, Numeric, Boolean, Text, JSON, ForeignKey, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from apps.api.app.db.session import Base
from apps.api.app.models.provenance import ProvenanceMixin

if TYPE_CHECKING:
    from apps.api.app.models.person import Person
    from apps.api.app.models.land import LandRecord
    from apps.api.app.models.transaction import RegisteredTransaction


class SourceDocument(Base, ProvenanceMixin):
    """
    Entity 16: SourceDocument - Scanned PDF, image, or HTML extract document artifact.
    """
    __tablename__ = "source_documents"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(50), default="PDF", nullable=False)
    mime_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    file_size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    storage_path_or_url: Mapped[str] = mapped_column(String(500), nullable=False)
    extracted_ocr_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    evidence_items: Mapped[List["Evidence"]] = relationship(
        "Evidence",
        back_populates="source_document"
    )


class SearchSession(Base, ProvenanceMixin):
    """
    Entity 17: SearchSession - User discovery trace session tracking input parameters and status.
    """
    __tablename__ = "search_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    session_name: Mapped[str] = mapped_column(String(255), nullable=False)
    user_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    search_parameters: Mapped[Dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
        doc="Ancestor name, District, Taluk, Hobli, Village, Survey No"
    )

    execution_status: Mapped[str] = mapped_column(
        String(50),
        default="INITIATED",
        nullable=False,
        doc="INITIATED, IN_PROGRESS, AWAITING_HITL_CAPTCHA, AWAITING_HITL_OTP, COMPLETED, FAILED"
    )

    workflow_step: Mapped[str] = mapped_column(
        String(50),
        default="PERSON_LOCATION",
        nullable=False,
        doc="PERSON_LOCATION, BHOOMI_RTC, KAVERI_EC, HEIRSHIP, GIS_MAP, EVIDENCE_REPORT"
    )

    logs: Mapped[Optional[List[Dict[str, Any]]]] = mapped_column(JSON, default=list, nullable=True)

    # Relationships
    match_results: Mapped[List["MatchResult"]] = relationship(
        "MatchResult",
        back_populates="search_session",
        cascade="all, delete-orphan"
    )


class MatchResult(Base, ProvenanceMixin):
    """
    Entity 18: MatchResult - Correlation result linking a Person to LandRecord / Transaction.
    """
    __tablename__ = "match_results"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    search_session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("search_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    person_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("persons.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    land_record_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("land_records.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    registered_transaction_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("registered_transactions.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    overall_confidence_score: Mapped[float] = mapped_column(Numeric(5, 2), default=0.0, nullable=False)
    name_match_score: Mapped[float] = mapped_column(Numeric(5, 2), default=0.0, nullable=False)
    location_match_score: Mapped[float] = mapped_column(Numeric(5, 2), default=0.0, nullable=False)
    lineage_match_score: Mapped[float] = mapped_column(Numeric(5, 2), default=0.0, nullable=False)

    match_status: Mapped[str] = mapped_column(
        String(50),
        default="POSSIBLE_MATCH",
        nullable=False,
        doc="CONFIRMED_MATCH, PROBABLE_MATCH, POSSIBLE_MATCH, REJECTED"
    )

    # Relationships
    search_session: Mapped["SearchSession"] = relationship("SearchSession", back_populates="match_results")
    person: Mapped[Optional["Person"]] = relationship("Person", back_populates="match_results")
    evidence_items: Mapped[List["Evidence"]] = relationship(
        "Evidence",
        back_populates="match_result",
        cascade="all, delete-orphan"
    )
    confidence_assessments: Mapped[List["ConfidenceAssessment"]] = relationship(
        "ConfidenceAssessment",
        back_populates="match_result",
        cascade="all, delete-orphan"
    )


class Evidence(Base, ProvenanceMixin):
    """
    Entity 19: Evidence - Atomic factual assertion extracted from a source document.
    """
    __tablename__ = "evidences"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    match_result_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("match_results.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    source_document_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("source_documents.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    fact_statement: Mapped[str] = mapped_column(Text, nullable=False)
    fact_category: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        doc="REVENUE_OWNERSHIP, MUTATION_RECORD, REGISTERED_TRANSACTION, FAMILY_LINEAGE, SURVEY_BOUNDARY"
    )

    is_supporting: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        doc="True if supporting candidate match, False if contradicting/conflict"
    )

    # Relationships
    match_result: Mapped["MatchResult"] = relationship("MatchResult", back_populates="evidence_items")
    source_document: Mapped[Optional["SourceDocument"]] = relationship("SourceDocument", back_populates="evidence_items")


class ConfidenceAssessment(Base, ProvenanceMixin):
    """
    Entity 20: ConfidenceAssessment - Synthesis score, evidence balance, and legal disclaimer.
    """
    __tablename__ = "confidence_assessments"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    match_result_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("match_results.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    supporting_evidence_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    conflicting_evidence_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    summary_verdict: Mapped[str] = mapped_column(
        Text,
        default="This record appears to match the person based on available evidence.",
        nullable=False
    )

    statutory_disclaimer: Mapped[str] = mapped_column(
        Text,
        default=(
            "IMPORTANT NOTICE: This application is a land-record discovery and research aid. "
            "It does not establish, confirm, or determine legal ownership. Official records "
            "and qualified legal/revenue authorities must be consulted for legal conclusions."
        ),
        nullable=False
    )

    verified_by_user: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    match_result: Mapped["MatchResult"] = relationship("MatchResult", back_populates="confidence_assessments")
