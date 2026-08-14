"""
Entities 13, 14, 15: SurveyRecord, Plot, PlotGeometry Models
"""

import uuid
from typing import Optional, List, TYPE_CHECKING
from sqlalchemy import String, Integer, Numeric, ForeignKey, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2 import Geometry
from apps.api.app.db.session import Base
from apps.api.app.models.provenance import ProvenanceMixin

if TYPE_CHECKING:
    from apps.api.app.models.location import Location
    from apps.api.app.models.land import LandRecord


class SurveyRecord(Base, ProvenanceMixin):
    """
    Entity 13: SurveyRecord - Survey Settlement & Land Records (SSLR) item.
    Tracks Akarband, Tippani, and Kharab deductions.
    """
    __tablename__ = "survey_records"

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
    tippani_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    akarband_total_area_acres: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    akarband_total_area_guntas: Mapped[float] = mapped_column(Numeric(5, 2), default=0.0, nullable=False)

    kharab_a_area_guntas: Mapped[float] = mapped_column(
        Numeric(5, 2),
        default=0.0,
        nullable=False,
        doc="Uncultivable un-assessed agricultural land"
    )

    kharab_b_area_guntas: Mapped[float] = mapped_column(
        Numeric(5, 2),
        default=0.0,
        nullable=False,
        doc="Public government reserved land (roads, lakes, burial grounds)"
    )

    net_assessable_area_guntas: Mapped[float] = mapped_column(Numeric(5, 2), default=0.0, nullable=False)
    mojini_application_no: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Relationships
    location: Mapped["Location"] = relationship("Location", back_populates="survey_records")

    plots: Mapped[List["Plot"]] = relationship(
        "Plot",
        back_populates="survey_record",
        cascade="all, delete-orphan"
    )


class Plot(Base, ProvenanceMixin):
    """
    Entity 14: Plot - Sub-divided plot unit within a survey record or layout.
    """
    __tablename__ = "plots"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    survey_record_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("survey_records.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    land_record_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("land_records.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    plot_number_or_hissa: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    plot_type: Mapped[str] = mapped_column(
        String(50),
        default="AGRICULTURAL_HISSA",
        nullable=False,
        doc="AGRICULTURAL_HISSA, LAYOUT_SITE, GRAMA_THANA, BANE_PLOT"
    )

    calculated_area_sqm: Mapped[float] = mapped_column(Numeric(15, 2), default=0.0, nullable=False)

    # Relationships
    survey_record: Mapped["SurveyRecord"] = relationship("SurveyRecord", back_populates="plots")
    land_record: Mapped[Optional["LandRecord"]] = relationship("LandRecord", back_populates="plots")

    plot_geometries: Mapped[List["PlotGeometry"]] = relationship(
        "PlotGeometry",
        back_populates="plot",
        cascade="all, delete-orphan"
    )


class PlotGeometry(Base, ProvenanceMixin):
    """
    Entity 15: PlotGeometry - PostGIS spatial vector polygon geometry (EPSG:4326 WGS84).
    """
    __tablename__ = "plot_geometries"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    plot_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("plots.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # PostGIS Spatial Column (EPSG:4326 WGS84)
    geometry = mapped_column(
        Geometry(geometry_type="MULTIPOLYGON", srid=4326, spatial_index=False, use_typmod=True),
        nullable=True,
        doc="Spatial boundary vector geometry"
    )

    bbox_min_lat: Mapped[Optional[float]] = mapped_column(Numeric(10, 6), nullable=True)
    bbox_min_long: Mapped[Optional[float]] = mapped_column(Numeric(10, 6), nullable=True)
    bbox_max_lat: Mapped[Optional[float]] = mapped_column(Numeric(10, 6), nullable=True)
    bbox_max_long: Mapped[Optional[float]] = mapped_column(Numeric(10, 6), nullable=True)

    centroid_lat: Mapped[Optional[float]] = mapped_column(Numeric(10, 6), nullable=True)
    centroid_long: Mapped[Optional[float]] = mapped_column(Numeric(10, 6), nullable=True)

    gis_source: Mapped[str] = mapped_column(String(50), default="DISHANK", nullable=False)

    # Relationships
    plot: Mapped["Plot"] = relationship("Plot", back_populates="plot_geometries")
