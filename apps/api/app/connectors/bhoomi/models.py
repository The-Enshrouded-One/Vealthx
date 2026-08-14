"""
Pydantic Data Models for Bhoomi RTC & Mutation Register Records
"""

from datetime import date, datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class BhoomiLocationParams(BaseModel):
    district_code: str = Field(..., description="District code (e.g. '20')")
    taluk_code: str = Field(..., description="Taluk code (e.g. '2005')")
    hobli_code: str = Field(..., description="Hobli code (e.g. '200502')")
    village_code: str = Field(..., description="Village code (e.g. '200502012')")


class BhoomiSurveyParams(BaseModel):
    survey_number: str = Field(..., description="Survey Number (e.g. '45')")
    surnoc: str = Field(default="*", description="Surnoc code")
    hissa_number: str = Field(default="*", description="Hissa Number (e.g. '1A')")
    year: Optional[str] = Field(default=None, description="Optional RTC year (e.g. '2023-2024')")


class BhoomiOwnerRaw(BaseModel):
    raw_name_kn: str = Field(..., description="Raw Kannada owner string from Column 9")
    raw_name_en: Optional[str] = Field(default=None, description="Transliterated English owner name")
    father_husband_name: Optional[str] = Field(default=None, description="Father or Husband name if present")
    khata_number: Optional[str] = Field(default=None, description="Khata Account Number")
    extent_acres: int = Field(default=0, description="Acres component")
    extent_guntas: float = Field(default=0.0, description="Guntas component")
    extent_annas: float = Field(default=0.0, description="Annas component")
    share_fraction: Optional[str] = Field(default=None, description="Share fraction e.g. '1/2'")
    acquisition_mode: Optional[str] = Field(default=None, description="Acquisition mode e.g. 'Inheritance'")


class BhoomiMutationRaw(BaseModel):
    mr_number: str = Field(..., description="Mutation Register Number e.g. 'MR 12/2004-05'")
    mutation_type: str = Field(..., description="Mutation Type e.g. 'Inheritance', 'Sale', 'Partition'")
    order_number: Optional[str] = Field(default=None, description="Tahsildar / RI order reference")
    order_date: Optional[date] = Field(default=None, description="Order date")
    previous_owner_raw: Optional[str] = Field(default=None, description="Grantor / Previous owner string")
    next_owner_raw: Optional[str] = Field(default=None, description="Grantee / Next owner string")
    description_kn: Optional[str] = Field(default=None, description="Raw Kannada description text")
    description_en: Optional[str] = Field(default=None, description="English translated text")
    approval_status: str = Field(default="APPROVED", description="APPROVED / PENDING / REJECTED")


class BhoomiRtcParsed(BaseModel):
    location: BhoomiLocationParams
    survey: BhoomiSurveyParams
    khata_number: Optional[str] = None
    tenure_type: Optional[str] = "Patta"
    total_acres: int = 0
    total_guntas: float = 0.0
    total_annas: float = 0.0
    land_classification: str = "DRY"  # DRY, WET, GARDEN, A_KHARAB, B_KHARAB
    tax_amount: float = 0.0
    owners_col9: List[BhoomiOwnerRaw] = Field(default_factory=list)
    liabilities_col11: Optional[str] = None
    cultivators_col12: Optional[str] = None
    mutations: List[BhoomiMutationRaw] = Field(default_factory=list)
    source_url: str = "https://landrecords.karnataka.gov.in/"
    retrieved_at: datetime = Field(default_factory=datetime.utcnow)
    is_demo: bool = False
    raw_html: Optional[str] = None


class BhoomiCaptchaSession(BaseModel):
    session_id: str = Field(..., description="Unique session ID for CAPTCHA relay")
    captcha_image_base64: str = Field(..., description="Base64 encoded CAPTCHA PNG/JPEG image")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = Field(default="AWAITING_INPUT", description="AWAITING_INPUT / SOLVED / EXPIRED")
