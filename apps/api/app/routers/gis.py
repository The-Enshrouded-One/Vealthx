"""
FastAPI Router for GIS Spatial Parcel Queries, CRS Transformations, and KML/GeoJSON Exports
"""

from typing import Dict, Any, Optional, List
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field
from apps.api.app.gis import (
    CRSManager,
    VERIFIED_KARNATAKA_CRS,
    GISGeometryManager,
    ParcelGeometryResult,
    AreaCalculator,
    GISExporter,
)

router = APIRouter(prefix="/api/v1/gis", tags=["GIS & Survey Records"])


class ParcelQueryRequest(BaseModel):
    survey_number: str = Field(..., description="Survey Number e.g. '45'")
    hissa_number: str = Field(default="1A", description="Hissa Number e.g. '1A'")
    coordinates_polygon: Optional[List[List[float]]] = Field(
        default=None,
        description="Optional list of [long, lat] coordinate pairs in WGS84 or source CRS"
    )
    source_crs: str = Field(default="EPSG:4326", description="Source CRS string e.g. 'EPSG:4326' or 'EPSG:3857'")
    is_demo: bool = Field(default=False)


class AreaConvertRequest(BaseModel):
    acres: int = Field(default=0)
    guntas: float = Field(default=0.0)
    annas: float = Field(default=0.0)


@router.get("/supported-crs", response_model=Dict[str, str])
async def get_supported_crs():
    """
    Get list of verified Karnataka Coordinate Reference Systems (CRS).
    """
    return VERIFIED_KARNATAKA_CRS


@router.post("/parcel", response_model=ParcelGeometryResult)
async def process_parcel_geometry(req: ParcelQueryRequest):
    """
    Process cadastral plot geometry, transform to EPSG:4326 WGS84, validate topology,
    and return GeoJSON feature with metric area calculations.
    IF GEOMETRY CANNOT BE RETRIEVED OR PROVIDED, RETURNS GEOMETRY_UNAVAILABLE STATE!
    """
    return GISGeometryManager.create_parcel_geometry(
        survey_number=req.survey_number,
        hissa_number=req.hissa_number,
        coordinates_polygon=req.coordinates_polygon,
        source_crs=req.source_crs,
        is_demo=req.is_demo
    )


@router.post("/area-convert")
async def convert_karnataka_land_area(req: AreaConvertRequest):
    """
    Convert Karnataka land units (Acres, Guntas, Annas) into total Square Meters and Hectares.
    """
    sqm = AreaCalculator.convert_acres_guntas_to_sqm(req.acres, req.guntas, req.annas)
    ha = round(sqm / AreaCalculator.SQM_PER_HECTARE, 4)

    return {
        "acres": req.acres,
        "guntas": req.guntas,
        "annas": req.annas,
        "total_sqm": sqm,
        "total_hectares": ha,
        "formatted": f"{req.acres} Acres {req.guntas} Guntas {req.annas} Annas = {sqm} sq meters ({ha} ha)"
    }
