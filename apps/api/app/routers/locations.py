"""
FastAPI Router for Authoritative Karnataka Bhoomi Location Hierarchy
Provides endpoints for District, Taluk, Hobli, and Village dropdowns directly backed by official Bhoomi data.
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query, status
from apps.api.app.connectors.bhoomi.locations import BhoomiLocationService

router = APIRouter(prefix="/api/v1/locations", tags=["Bhoomi Locations"])


@router.get("/districts")
async def get_districts():
    """
    Returns all 32 official Karnataka districts with Bhoomi codes.
    """
    try:
        districts = await BhoomiLocationService.get_districts()
        return {"status": "success", "count": len(districts), "data": districts}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to load authoritative Karnataka districts: {e}"
        )


@router.get("/taluks")
async def get_taluks(
    district_code: str = Query(..., description="Bhoomi District Code (e.g. '22' for Mandya, '26' for Mysore)")
):
    """
    Returns all official taluks for a selected district.
    """
    try:
        taluks = await BhoomiLocationService.get_taluks(district_code)
        return {"status": "success", "district_code": district_code, "count": len(taluks), "data": taluks}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to load taluks for district {district_code}: {e}"
        )


@router.get("/hoblis")
async def get_hoblis(
    district_code: str = Query(..., description="Bhoomi District Code"),
    taluk_code: str = Query(..., description="Bhoomi Taluk Code")
):
    """
    Returns all official hoblis for a selected taluk.
    """
    try:
        hoblis = await BhoomiLocationService.get_hoblis(district_code, taluk_code)
        return {
            "status": "success",
            "district_code": district_code,
            "taluk_code": taluk_code,
            "count": len(hoblis),
            "data": hoblis
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to load hoblis for taluk {taluk_code}: {e}"
        )


@router.get("/villages")
async def get_villages(
    district_code: str = Query(..., description="Bhoomi District Code"),
    taluk_code: str = Query(..., description="Bhoomi Taluk Code"),
    hobli_code: str = Query(..., description="Bhoomi Hobli Code")
):
    """
    Returns all official villages for a selected hobli.
    """
    try:
        villages = await BhoomiLocationService.get_villages(district_code, taluk_code, hobli_code)
        return {
            "status": "success",
            "district_code": district_code,
            "taluk_code": taluk_code,
            "hobli_code": hobli_code,
            "count": len(villages),
            "data": villages
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to load villages for hobli {hobli_code}: {e}"
        )
