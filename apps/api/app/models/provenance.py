"""
Provenance Mixin for Data Lineage & Government Source Tracking
"""

from datetime import datetime, date
from typing import Optional, Any, Dict
from sqlalchemy import String, DateTime, Date, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column


class ProvenanceMixin:
    """
    Every record in the Ancestral Land Discovery System MUST preserve complete
    provenance details regarding its source, retrieval timestamp, document date,
    and whether it is a DEMO test record versus live government data.
    """
    source: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="UNKNOWN",
        doc="Originating source system (e.g. BHOOMI, KAVERI_2_0, MOJINI, NADAKACHERI, MANUAL_UPLOAD, DEMO)"
    )

    source_url: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        doc="Official URL from which the record was fetched"
    )

    source_ref_id: Mapped[Optional[str]] = mapped_column(
        String(150),
        nullable=True,
        index=True,
        doc="Government system reference key (e.g. GSC No, Ack No, Document No, MR No)"
    )

    retrieved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        doc="Timestamp when record was retrieved or ingested"
    )

    document_date: Mapped[Optional[date]] = mapped_column(
        Date,
        nullable=True,
        doc="Official date of the document or record entry"
    )

    record_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="GENERIC_RECORD",
        doc="Specific record type (e.g. RTC_FORM_16, MUTATION_ORDER, SALE_DEED, ENCUMBRANCE_CERT)"
    )

    raw_metadata: Mapped[Optional[Dict[str, Any]]] = mapped_column(
        JSON,
        nullable=True,
        doc="Raw JSON/HTML extract payload preserved for audit trail"
    )

    is_demo: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
        doc="Flag indicating synthetic DEMO data. NEVER confuse demo data with live production records."
    )
