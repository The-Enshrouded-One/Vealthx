"""
Pydantic Data Models for Evidence-Backed Land Tracing Report
"""

from datetime import datetime, date
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class SourceReference(BaseModel):
    source_name: str = Field(..., description="BHOOMI_RTC, KAVERI_EC, NADAKACHERI_GV, DISHANK_GIS, MUTATION_REGISTER")
    source_url: str = Field(..., description="Source URL link")
    record_ref_id: str = Field(..., description="Reference ID e.g. 'Khata No 102/A' or 'Doc No 4512/1984'")
    retrieved_at: datetime = Field(default_factory=datetime.utcnow)


class ReportClaimItem(BaseModel):
    statement: str = Field(..., description="Fact or inference statement e.g. 'The retrieved record lists Abdul Rahman as the recorded owner.'")
    fact_category: str = Field(..., description="RECORDED_FACT, MATCHED_INFO, INFERENCE, MISSING_INFO")
    source_ref: Optional[SourceReference] = Field(default=None)


class EvidenceReportData(BaseModel):
    session_id: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # 16 Mandatory Sections
    section_1_search_info: Dict[str, Any]
    section_2_person_searched: Dict[str, Any]
    section_3_location: Dict[str, Any]
    section_4_potential_matches: List[Dict[str, Any]] = Field(default_factory=list)
    section_5_rtc_findings: List[ReportClaimItem] = Field(default_factory=list)
    section_6_mutation_history: List[ReportClaimItem] = Field(default_factory=list)
    section_7_kaveri_findings: List[ReportClaimItem] = Field(default_factory=list)
    section_8_transaction_timeline: List[Dict[str, Any]] = Field(default_factory=list)
    section_9_family_evidence: List[ReportClaimItem] = Field(default_factory=list)
    section_10_survey_findings: Dict[str, Any] = Field(default_factory=dict)
    section_11_mapped_parcels: List[Dict[str, Any]] = Field(default_factory=list)
    section_12_confidence_assessment: Dict[str, Any] = Field(default_factory=dict)
    section_13_missing_information: List[str] = Field(default_factory=list)
    section_14_conflicts_ambiguities: List[str] = Field(default_factory=list)
    section_15_source_references: List[SourceReference] = Field(default_factory=list)
    section_16_legal_disclaimer: str = (
        "IMPORTANT LEGAL NOTICE: This report is a land-record discovery and research aid compiled from available "
        "Karnataka government records. It does not establish, confirm, or determine legal ownership or title. "
        "Official revenue and registration authorities must be consulted for legal conclusions."
    )
