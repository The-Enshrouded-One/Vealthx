"""
FastAPI Router for Ownership Timeline & Title-Chain Reconstruction Engine
"""

from typing import Dict, Any, Optional, List
from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from apps.api.app.db.session import get_db
from apps.api.app.engine.title_chain import (
    TitleChainEngine,
    TitleChainGraph,
    TimelineTransitionNode,
)
from apps.api.app.services.title_chain_service import TitleChainService

router = APIRouter(prefix="/api/v1/timeline", tags=["Title-Chain Engine"])


class TimelineAnalyzeRequest(BaseModel):
    property_identifier: str = Field(..., description="Property identifier e.g. 'Palahalli Sy No 45/1A'")
    nodes: List[TimelineTransitionNode] = Field(..., description="List of transition nodes to analyze")


@router.get("/reconstruct", response_model=TitleChainGraph)
async def reconstruct_property_timeline(
    survey_number: str = Query(..., description="Survey Number e.g. '45'"),
    hissa_number: str = Query(default="1A", description="Hissa Number e.g. '1A'"),
    village_code: Optional[str] = Query(None, description="Optional village code filter"),
    db: AsyncSession = Depends(get_db)
):
    """
    Reconstructs the deterministic chronological ownership chain for a property footprint.
    Merges Bhoomi RTC holdings, Mutation Register orders, and Kaveri 2.0 registered deeds.
    Detects temporal gaps, missing links, name conflicts, and date anomalies.
    """
    return await TitleChainService.reconstruct_from_db(
        db=db,
        survey_number=survey_number,
        hissa_number=hissa_number,
        village_code=village_code
    )


@router.post("/analyze", response_model=TitleChainGraph)
async def analyze_custom_timeline(req: TimelineAnalyzeRequest):
    """
    Analyzes a custom list of transition nodes and computes gap/anomaly analysis.
    """
    return TitleChainEngine.reconstruct_timeline(
        property_identifier=req.property_identifier,
        transitions=req.nodes
    )
