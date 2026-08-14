"""
Pydantic Data Models for Nadakacheri AJSK Family Tree & Legal Heir Certificates
"""

from datetime import date, datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class NadakacheriGscRequest(BaseModel):
    gsc_application_number: str = Field(..., description="GSC Application Number e.g. 'GSC12345678'")
    applicant_mobile: Optional[str] = Field(default=None, description="Applicant mobile number")


class FamilyMemberNode(BaseModel):
    member_id: str = Field(..., description="Unique member node ID")
    person_id: Optional[str] = Field(default=None, description="Linked Person ID if resolved")
    member_name_en: str = Field(..., description="Member Full Name (English)")
    member_name_kn: Optional[str] = Field(default=None, description="Member Full Name (Kannada Unicode)")
    generation_level: int = Field(default=0, description="0=Ancestor, 1=Child, 2=Grandchild, etc.")
    relationship_to_head: str = Field(..., description="HEAD, SPOUSE, SON, DAUGHTER, FATHER, MOTHER, BROTHER, SISTER")
    life_status: str = Field(default="UNKNOWN", description="LIVING, DECEASED, UNKNOWN")
    death_date: Optional[date] = Field(default=None, description="Date of death if deceased")
    death_certificate_number: Optional[str] = Field(default=None, description="Death Certificate Registration Number")
    is_coparcener: bool = Field(default=False, description="Coparcener status under customary family arrangement")


class FamilyTreeParsed(BaseModel):
    family_tree_id: str = Field(..., description="Unique Family Tree ID")
    gsc_number: Optional[str] = Field(default=None, description="Nadakacheri GSC reference no")
    head_of_family_name: str = Field(..., description="Name of deceased head of family / ancestor")
    issued_date: Optional[date] = Field(default=None, description="Certificate issuance date")
    certificate_type: str = Field(default="VAMSHA_VRUKSHA", description="VAMSHA_VRUKSHA, LEGAL_HEIR, SURVIVING_FAMILY")
    members: List[FamilyMemberNode] = Field(default_factory=list)
    relationships: List[Dict[str, Any]] = Field(default_factory=list)
    source_url: str = "https://nadakacheri.karnataka.gov.in/"
    retrieved_at: datetime = Field(default_factory=datetime.utcnow)
    is_demo: bool = False
