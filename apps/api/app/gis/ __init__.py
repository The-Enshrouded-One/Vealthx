"""
GIS Package Exporter
Exporting CRS, Geometry, Validation, Area, and Export modules.
"""

from apps.api.app.gis.crs import (
    CRSManager,
    CRSError,
    CRS_WGS84_EPSG,
    CRS_WEB_MERCATOR_EPSG,
    CRS_UTM_ZONE43N_EPSG,
    CRS_UTM_ZONE44N_EPSG,
    VERIFIED_KARNATAKA_CRS,
)
from apps.api.app.gis.validation import GeometryValidator, GeometryValidationError, KARNATAKA_BBOX
from apps.api.app.gis.area import AreaCalculator
from apps.api.app.gis.export import GISExporter
from apps.api.app.gis.geometry import GISGeometryManager, ParcelGeometryResult

__all__ = [
    "CRSManager",
    "CRSError",
    "CRS_WGS84_EPSG",
    "CRS_WEB_MERCATOR_EPSG",
    "CRS_UTM_ZONE43N_EPSG",
    "CRS_UTM_ZONE44N_EPSG",
    "VERIFIED_KARNATAKA_CRS",
    "GeometryValidator",
    "GeometryValidationError",
    "KARNATAKA_BBOX",
    "AreaCalculator",
    "GISExporter",
    "GISGeometryManager",
    "ParcelGeometryResult",
]
