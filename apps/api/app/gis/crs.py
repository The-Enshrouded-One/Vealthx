"""
GIS Coordinate Reference System (CRS) Management Module
Handles verified CRS definitions for Karnataka spatial data, CRS transformations, and strict metadata verification.

SUPPORTED COORDINATE REFERENCE SYSTEMS FOR KARNATAKA:
1. EPSG:4326  - WGS 84 Geographic Latitude/Longitude (Standard GeoJSON / API format)
2. EPSG:3857  - WGS 84 Web Mercator (Projected Meters, Web Map Tile Services / Dishank)
3. EPSG:32643 - WGS 84 UTM Zone 43N (Metric Projection covering Western/Central/Southern Karnataka)
4. EPSG:32644 - WGS 84 UTM Zone 44N (Metric Projection covering Eastern Karnataka borders)
"""

from typing import Optional, Tuple
from pyproj import CRS, Transformer
from shapely.geometry import base, shape
from shapely.ops import transform

# Verified CRS Constants
CRS_WGS84_EPSG = 4326
CRS_WEB_MERCATOR_EPSG = 3857
CRS_UTM_ZONE43N_EPSG = 32643
CRS_UTM_ZONE44N_EPSG = 32644

VERIFIED_KARNATAKA_CRS = {
    "EPSG:4326": "WGS 84 Geographic (Lat/Long in Decimal Degrees)",
    "EPSG:3857": "WGS 84 Web Mercator (Projected Meters - Dishank / Web Tiles)",
    "EPSG:32643": "UTM Zone 43N (Metric Projection for Central/Western Karnataka)",
    "EPSG:32644": "UTM Zone 44N (Metric Projection for Eastern Karnataka)"
}


class CRSError(Exception):
    """Raised when CRS is invalid or unidentified."""
    pass


class CRSManager:

    @staticmethod
    def get_pyproj_crs(crs_string_or_epsg: str | int) -> CRS:
        """
        Parses and verifies CRS string or EPSG code.
        NEVER SILENTLY GUESSES AN UNKNOWN CRS.
        """
        try:
            if isinstance(crs_string_or_epsg, int):
                crs_key = f"EPSG:{crs_string_or_epsg}"
            else:
                crs_key = crs_string_or_epsg.strip().upper()

            if not crs_key.startswith("EPSG:"):
                crs_key = f"EPSG:{crs_key}"

            if crs_key not in VERIFIED_KARNATAKA_CRS:
                # Try pyproj parsing if standard EPSG
                py_crs = CRS.from_string(crs_key)
                return py_crs

            return CRS.from_string(crs_key)
        except Exception as e:
            raise CRSError(f"CRS_UNIDENTIFIED: Unsupported or unverified CRS '{crs_string_or_epsg}'. {e}")

    @staticmethod
    def transform_geometry(
        geom: base.BaseGeometry,
        source_crs: str | int,
        target_crs: str | int = 4326
    ) -> base.BaseGeometry:
        """
        Transforms Shapely geometry from source CRS to target CRS (default WGS84 EPSG:4326).
        Preserves original geometry vertices.
        """
        src = CRSManager.get_pyproj_crs(source_crs)
        dst = CRSManager.get_pyproj_crs(target_crs)

        if src == dst:
            return geom

        # Always enable always_xy=True for consistent (x=long, y=lat) coordinate ordering
        transformer = Transformer.from_crs(src, dst, always_xy=True)

        def reproject(x, y, z=None):
            if z is not None:
                return transformer.transform(x, y, z)
            return transformer.transform(x, y)

        return transform(reproject, geom)
