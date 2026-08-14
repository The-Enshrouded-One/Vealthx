"""
GIS Area Calculation & Karnataka Land Unit Conversion Module
Converts metric polygon geometries to Acres, Guntas, Annas, Hectares, and Square Meters.

KARNATAKA LAND AREA CONVERSION CONSTANTS:
- 1 Acre = 4046.8564224 sq meters = 40 Guntas
- 1 Gunta = 101.17141056 sq meters (121 sq yards)
- 1 Gunta = 16 Annas (1 Anna = 6.3232 sq meters)
- 1 Hectare = 10,000 sq meters = 2.47105 Acres
"""

import math
from typing import Dict, Any, Tuple
from shapely.geometry import base
from apps.api.app.gis.crs import CRSManager, CRS_UTM_ZONE43N_EPSG, CRS_WGS84_EPSG


class AreaCalculator:

    SQM_PER_ACRE = 4046.8564224
    SQM_PER_GUNTA = 101.17141056
    SQM_PER_HECTARE = 10000.0
    ANNAS_PER_GUNTA = 16.0

    @staticmethod
    def calculate_polygon_area(
        geom: base.BaseGeometry,
        source_crs: str | int = CRS_WGS84_EPSG
    ) -> Dict[str, Any]:
        """
        Calculates metric area using UTM Zone 43N projection and converts to Karnataka land units.
        """
        # Reproject WGS84 polygon to UTM Zone 43N for metric accuracy
        metric_geom = CRSManager.transform_geometry(
            geom=geom,
            source_crs=source_crs,
            target_crs=CRS_UTM_ZONE43N_EPSG
        )

        area_sqm = float(metric_geom.area)
        area_ha = area_sqm / AreaCalculator.SQM_PER_HECTARE

        # Calculate Acres, Guntas, Annas
        acres = int(area_sqm // AreaCalculator.SQM_PER_ACRE)
        rem_sqm = area_sqm - (acres * AreaCalculator.SQM_PER_ACRE)

        guntas_float = rem_sqm / AreaCalculator.SQM_PER_GUNTA
        guntas = int(guntas_float)
        rem_guntas = guntas_float - guntas

        annas = round(rem_guntas * AreaCalculator.ANNAS_PER_GUNTA, 2)

        formatted_str = f"{acres} Acres {guntas} Guntas {annas} Annas"

        return {
            "area_sqm": round(area_sqm, 2),
            "area_hectares": round(area_ha, 4),
            "acres": acres,
            "guntas": guntas,
            "annas": annas,
            "formatted_karnataka_unit": formatted_str
        }

    @staticmethod
    def convert_acres_guntas_to_sqm(acres: int, guntas: float = 0.0, annas: float = 0.0) -> float:
        """
        Converts Acres-Guntas-Annas input into total square meters.
        """
        tot_sqm = (acres * AreaCalculator.SQM_PER_ACRE) + (guntas * AreaCalculator.SQM_PER_GUNTA) + ((annas / AreaCalculator.ANNAS_PER_GUNTA) * AreaCalculator.SQM_PER_GUNTA)
        return round(tot_sqm, 2)
