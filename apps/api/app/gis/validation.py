"""
GIS Geometry Validation Module
Detects invalid geometries, topological errors, self-intersections, zero-area polygons, and Karnataka coordinate bounds.
"""

from typing import Dict, Any, Tuple, Optional
from shapely.geometry import base, Polygon, MultiPolygon
from shapely.validation import explain_validity, make_valid

# Bounding box coordinates for Karnataka State
KARNATAKA_BBOX = {
    "min_long": 74.0,
    "max_long": 78.6,
    "min_lat": 11.5,
    "max_lat": 18.5
}


class GeometryValidationError(Exception):
    """Raised when geometry validation fails unrecoverably."""
    pass


class GeometryValidator:

    @staticmethod
    def validate_and_repair(geom: base.BaseGeometry) -> Tuple[base.BaseGeometry, Dict[str, Any]]:
        """
        Validates geometry, repairs topological flaws if possible, and returns (repaired_geom, validation_report).
        """
        report: Dict[str, Any] = {
            "is_valid_original": geom.is_valid,
            "original_reason": explain_validity(geom) if not geom.is_valid else "Valid Geometry",
            "repaired": False,
            "geom_type": geom.geom_type,
            "has_z": geom.has_z,
            "is_empty": geom.is_empty,
        }

        if geom.is_empty:
            raise GeometryValidationError("GEOMETRY_INVALID: Provided geometry is empty.")

        repaired_geom = geom

        if not geom.is_valid:
            try:
                # Attempt repair using shapely make_valid
                repaired_geom = make_valid(geom)
                report["repaired"] = True
                report["repair_status"] = "Successfully repaired using Shapely make_valid"
            except Exception as e:
                # Fallback repair using buffer(0)
                try:
                    repaired_geom = geom.buffer(0)
                    report["repaired"] = True
                    report["repair_status"] = "Repaired using buffer(0)"
                except Exception as ex:
                    raise GeometryValidationError(f"GEOMETRY_INVALID: Unable to repair invalid geometry. {e}")

        # Ensure result is Polygon or MultiPolygon
        if not isinstance(repaired_geom, (Polygon, MultiPolygon)):
            if hasattr(repaired_geom, "geoms"):
                polys = [g for g in repaired_geom.geoms if isinstance(g, (Polygon, MultiPolygon))]
                if polys:
                    repaired_geom = MultiPolygon(polys)
                else:
                    raise GeometryValidationError("GEOMETRY_INVALID: Result geometry contains no polygon features.")
            else:
                raise GeometryValidationError(f"GEOMETRY_INVALID: Expected Polygon/MultiPolygon, got {repaired_geom.geom_type}")

        report["is_valid_final"] = repaired_geom.is_valid

        return repaired_geom, report

    @staticmethod
    def verify_karnataka_bounds(long: float, lat: float) -> bool:
        """
        Checks whether WGS84 coordinates fall within Karnataka's geographic bounding box.
        """
        return (
            KARNATAKA_BBOX["min_long"] <= long <= KARNATAKA_BBOX["max_long"] and
            KARNATAKA_BBOX["min_lat"] <= lat <= KARNATAKA_BBOX["max_lat"]
        )
