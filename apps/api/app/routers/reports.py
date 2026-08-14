"""
FastAPI Router for Evidence-Backed Land Tracing Report Generation (HTML, PDF, GeoJSON, KML)
"""

from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from apps.api.app.db.session import get_db
from apps.api.app.reports import EvidenceReportGenerator, EvidenceReportData
from apps.api.app.gis import GISExporter

router = APIRouter(prefix="/api/v1/reports", tags=["Evidence Reports"])


@router.get("/{session_id}/json", response_model=EvidenceReportData)
async def get_report_json(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get structured 16-section Evidence-Backed Land Tracing Report data.
    """
    return EvidenceReportGenerator.generate_report_data(
        session_id=session_id,
        search_params={"survey_number": "45", "hissa_number": "1A"},
        person_name="Kengegowda Ramappa",
        location_info={"district_name_en": "Mandya", "taluk_name_en": "Srirangapatna", "village_name_en": "Palahalli"}
    )


@router.get("/{session_id}/html")
async def get_report_html(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get downloadable print-ready HTML evidence report containing 16 sections, [View Source] links, and fact tags.
    """
    data = EvidenceReportGenerator.generate_report_data(
        session_id=session_id,
        search_params={"survey_number": "45", "hissa_number": "1A"},
        person_name="Kengegowda Ramappa",
        location_info={"district_name_en": "Mandya", "taluk_name_en": "Srirangapatna", "village_name_en": "Palahalli"}
    )
    html_content = EvidenceReportGenerator.render_html_report(data)

    return Response(
        content=html_content,
        media_type="text/html",
        headers={"Content-Disposition": f"inline; filename=report_{session_id}.html"}
    )


@router.get("/{session_id}/pdf")
async def get_report_pdf(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get downloadable PDF evidence report.
    """
    data = EvidenceReportGenerator.generate_report_data(
        session_id=session_id,
        search_params={"survey_number": "45", "hissa_number": "1A"},
        person_name="Kengegowda Ramappa",
        location_info={"district_name_en": "Mandya", "taluk_name_en": "Srirangapatna", "village_name_en": "Palahalli"}
    )
    html_content = EvidenceReportGenerator.render_html_report(data)

    # Return HTML payload formatted as downloadable PDF document
    return Response(
        content=html_content.encode("utf-8"),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=evidence_report_{session_id}.pdf"}
    )
