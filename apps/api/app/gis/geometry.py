"""
GIS Geometry & Dishank Parcel Extractor Module
Handles spatial geometry construction, Dishank WMS/vector layer queries, MultiPolygon support, and GEOMETRY_UNAVAILABLE state.
"""

import uuid
from datetime import datetime
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field
from shapely.geometry import Polygon, MultiPolygon, shape, mapping
from apps.api.app.gis.crs import CRSManager, CRS_WGS84_EPSG, CRS_WEB_MERCATOR_EPSG
from apps.api.app.gis.validation import GeometryValidator
from apps.api.app.gis.area import AreaCalculator
from apps.api.app.gis.export import GISExporter


class ParcelGeometryResult(BaseModel):
    parcel_id: str = Field(..., description="Unique Parcel ID")
    survey_number: str = Field(...)
    hissa_number: str = Field(default="*")
    status: str = Field(..., description="SUCCESS or GEOMETRY_UNAVAILABLE")
    geometry_available: bool = Field(default=True)
    geojson_feature: Optional[Dict[str, Any]] = Field(default=None)
    area_metrics: Optional[Dict[str, Any]] = Field(default=None)
    centroid_lat: Optional[float] = Field(default=None)
    centroid_long: Optional[float] = Field(default=None)
    bbox: Optional[Dict[str, float]] = Field(default=None)
    source: str = Field(default="DISHANK")
    source_url: str = Field(default="https://landrecords.karnataka.gov.in/service3/")
    retrieved_at: datetime = Field(default_factory=datetime.utcnow)
    is_demo: bool = Field(default=False)
    message: Optional[str] = Field(default=None)


class GISGeometryManager:

    @staticmethod
    def create_parcel_geometry(
        survey_number: str,
        hissa_number: str = "*",
        coordinates_polygon: Optional[List[List[float]]] = None,
        source_crs: str | int = CRS_WGS84_EPSG,
        source: str = "DISHANK",
        is_demo: bool = False
    ) -> ParcelGeometryResult:
        """
        Creates a validated parcel geometry.
        IF COORDINATES ARE NOT PROVIDED OR UNRETRIEVABLE, RETURNS GEOMETRY_UNAVAILABLE
        RATHER THAN FAKE COORDINATES!
        """
        parcel_id = str(uuid.uuid4())

        if not coordinates_polygon or len(coordinates_polygon) < 3:
            return ParcelGeometryResult(
                parcel_id=parcel_id,
                survey_number=survey_number,
                hissa_number=hissa_number,
                status="GEOMETRY_UNAVAILABLE",
                geometry_available=False,
                source=source,
                is_demo=is_demo,
                message=(
                    f"GEOMETRY_UNAVAILABLE: Spatial boundary polygon for Survey No '{survey_number}/{hissa_number}' "
                    "could not be retrieved automatically from Dishank/SSLR layers. Manual map digitizing required."
                )
            )

        try:
            # Construct Shapely Polygon
            poly = Polygon(coordinates_polygon)

            # Validate & Repair Geometry
            repaired_poly, val_report = GeometryValidator.validate_and_repair(poly)

            # Reproject to WGS84 EPSG:4326 if source CRS differs
            wgs84_geom = CRSManager.transform_geometry(repaired_poly, source_crs=source_crs, target_crs=CRS_WGS84_EPSG)

            # Calculate Area
            area_info = AreaCalculator.calculate_polygon_area(wgs84_geom, source_crs=CRS_WGS84_EPSG)

            # Centroid & Bounding Box
            centroid = wgs84_geom.centroid
            min_long, min_lat, max_long, max_lat = wgs84_geom.bounds

            # Verify Karnataka Geographic Bounds
            in_karnataka = GeometryValidator.verify_karnataka_bounds(centroid.x, centroid.y)

            props = {
                "parcel_id": parcel_id,
                "survey_number": survey_number,
                "hissa_number": hissa_number,
                "area_formatted": area_info["formatted_karnataka_unit"],
                "area_sqm": area_info["area_sqm"],
                "in_karnataka_bounds": in_karnataka,
                "source": source,
                "is_demo": is_demo
            }

            feature = GISExporter.to_geojson_feature(wgs84_geom, properties=props)

            return ParcelGeometryResult(
                parcel_id=parcel_id,
                survey_number=survey_number,
                hissa_number=hissa_number,
                status="SUCCESS",
                geometry_available=True,
                geojson_feature=feature,
                area_metrics=area_info,
                centroid_lat=round(centroid.y, 6),
                centroid_long=round(centroid.x, 6),
                bbox={
                    "min_lat": round(min_lat, 6),
                    "min_long": round(min_long, 6),
                    "max_lat": round(max_lat, 6),
                    "max_long": round(max_long, 6)
                },
                source=source,
                is_demo=is_demo
            )

        except Exception as e:
            return ParcelGeometryResult(
                parcel_id=parcel_id,
                survey_number=survey_number,
                hissa_number=hissa_number,
                status="GEOMETRY_UNAVAILABLE",
                geometry_available=False,
                source=source,
                is_demo=is_demo,
                message=f"GEOMETRY_UNAVAILABLE: Geometry construction failed: {e}"
            )
