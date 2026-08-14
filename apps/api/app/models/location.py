"""
Entity 3: Location Model
"""

import uuid
from typing import Optional, List, TYPE_CHECKING
from sqlalchemy import String, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from apps.api.app.db.session import Base
from apps.api.app.models.provenance import ProvenanceMixin

if TYPE_CHECKING:
    from apps.api.app.models.land import LandRecord
    from apps.api.app.models.survey import SurveyRecord


class Location(Base, ProvenanceMixin):
    """
    Administrative location entity covering Karnataka's 31 districts down to village level.
    """
    __tablename__ = "locations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    district_code: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    district_name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    district_name_kn: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    taluk_code: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    taluk_name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    taluk_name_kn: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    hobli_code: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    hobli_name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    hobli_name_kn: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    village_code: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    village_name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    village_name_kn: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    gram_panchayat_code: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    ward_number: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)

    # Relationships
    land_records: Mapped[List["LandRecord"]] = relationship(
        "LandRecord",
        back_populates="location",
        cascade="all, delete-orphan"
    )

    survey_records: Mapped[List["SurveyRecord"]] = relationship(
        "SurveyRecord",
        back_populates="location",
        cascade="all, delete-orphan"
    )
