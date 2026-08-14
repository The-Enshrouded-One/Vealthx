"""
FastAPI Router for Family Lineage & Heirship Context Engine
"""

from typing import Dict, Any, Optional, List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from apps.api.app.db.session import get_db
from apps.api.app.connectors.nadakacheri import (
    NadakacheriConnector,
    NadakacheriGscRequest,
    FamilyTreeParsed,
    FamilyMemberNode,
)
from apps.api.app.engine.family_tree import FamilyTreeEngine, FamilyTreeGraph

router = APIRouter(prefix="/api/v1/family", tags=["Family & Heirship Context"])


class BuildTreeRequest(BaseModel):
    family_tree_id: str = Field(..., description="Family Tree ID")
    members: List[FamilyMemberNode] = Field(..., description="List of family members")
    relationships: List[Dict[str, Any]] = Field(..., description="Parent-child relationships")
    land_events: Optional[List[Dict[str, Any]]] = Field(default=None, description="Land record events for correlation")


class ManualAffidavitRequest(BaseModel):
    head_of_family_name: str = Field(..., description="Deceased head of family / ancestor name")
    members_data: List[Dict[str, Any]] = Field(..., description="List of family members with relationships")
    affidavit_text: Optional[str] = Field(default=None, description="Raw affidavit text")


@router.post("/nadakacheri/verify", response_model=FamilyTreeParsed)
async def verify_nadakacheri_gsc(req: NadakacheriGscRequest):
    """
    Verify Nadakacheri GSC application reference for Family Tree (Vamsha Vruksha) / Legal Heir Certificate.
    """
    connector = NadakacheriConnector()
    return await connector.verify_gsc_certificate(req)


@router.post("/tree/build", response_model=FamilyTreeGraph)
async def build_family_tree(req: BuildTreeRequest):
    """
    Constructs a hierarchical lineage graph (Ancestor -> Child -> Grandchild)
    and correlates family members with land-record revenue/transaction events.
    """
    return FamilyTreeEngine.build_hierarchical_tree(
        family_tree_id=req.family_tree_id,
        members=req.members,
        relationships=req.relationships,
        land_events=req.land_events
    )


@router.post("/upload-affidavit", response_model=FamilyTreeParsed)
async def upload_family_affidavit(req: ManualAffidavitRequest):
    """
    Manual-upload fallback: Process a user-supplied notarized Vamsha Vruksha affidavit.
    """
    connector = NadakacheriConnector()
    return await connector.process_manual_affidavit(
        affidavit_text=req.affidavit_text or "",
        head_name=req.head_of_family_name,
        members_data=req.members_data
    )
