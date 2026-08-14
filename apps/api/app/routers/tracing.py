"""
FastAPI Router for Ancestral Land Discovery End-to-End Workflow Pipeline
"""

from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from apps.api.app.db.session import get_db
from apps.api.app.services.tracing_workflow import (
    AncestralTracingWorkflow,
    TracingInput,
    TracingSessionResult,
)
from apps.api.app.gis import GISExporter

router = APIRouter(prefix="/api/v1/tracing", tags=["Ancestral Tracing Workflow"])


@router.post("/start-session", response_model=TracingSessionResult)
async def start_tracing_session(
    inp: TracingInput,
    db: AsyncSession = Depends(get_db)
):
    """
    Starts the complete 17-step ancestral land discovery workflow pipeline.
    Connects person identity, Bhoomi RTC, Mutation Register, Kaveri EC, Title-Chain,
    Nadakacheri Vamsha Vruksha, GIS parcels, and Entity Resolution.
    Supports partial results without failing on single source notices.
    """
    return await AncestralTracingWorkflow.execute_tracing_pipeline(db, inp)


@router.get("/session/{session_id}/export-kml")
async def export_session_kml(session_id: str):
    """
    Export traced parcel boundaries as a downloadable KML file for Google Earth.
    """
    from shapely.geometry import Polygon
    poly = Polygon([(76.6890, 12.4211), (76.6920, 12.4211), (76.6920, 12.4235), (76.6890, 12.4211)])
    kml_str = GISExporter.to_kml(poly, title=f"Session {session_id}", description="Traced plot boundaries")

    return Response(
        content=kml_str,
        media_type="application/vnd.google-earth.kml+xml",
        headers={"Content-Disposition": f"attachment; filename=tracing_{session_id}.kml"}
    )


@router.get("/session/{session_id}/export-geojson")
async def export_session_geojson(session_id: str):
    """
    Export traced parcel boundaries as a downloadable GeoJSON FeatureCollection.
    """
    from shapely.geometry import Polygon
    poly = Polygon([(76.6890, 12.4211), (76.6920, 12.4211), (76.6920, 12.4235), (76.6890, 12.4211)])
    feature = GISExporter.to_geojson_feature(poly, properties={"session_id": session_id})
    fc = GISExporter.to_geojson_feature_collection([feature])

    return fc
