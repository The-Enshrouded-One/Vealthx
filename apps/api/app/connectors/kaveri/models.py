"""
Pydantic Data Models for Kaveri 2.0 Encumbrance Certificates and Registered Transactions
"""

from enum import Enum
from datetime import date, datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class DocumentAvailabilityState(str, Enum):
    ONLINE = "ONLINE"                # Digitized and viewable online (post-2004)
    PARTIAL = "PARTIAL"              # Partially indexed online (1995-2003)
    OFFLINE_REQUIRED = "OFFLINE_REQUIRED" # Pre-digitization physical Index II registers at SRO
    UNKNOWN = "UNKNOWN"              # Availability state not yet checked


class KaveriPartyRaw(BaseModel):
    name: str = Field(..., description="Party Name (English or Kannada)")
    role: str = Field(..., description="EXECUTANT, CLAIMANT, SELLER, BUYER, DONOR, DONEE, MORTGAGOR, MORTGAGEE")
    address: Optional[str] = Field(default=None, description="Party address if recorded")


class KaveriDeedNature(str, Enum):
    SALE_DEED = "SALE_DEED"
    GIFT_DEED = "GIFT_DEED"
    PARTITION_DEED = "PARTITION_DEED"
    RELEASE_DEED = "RELEASE_DEED"
    MORTGAGE = "MORTGAGE"
    WILL = "WILL"
    POWER_OF_ATTORNEY = "POWER_OF_ATTORNEY"
    OTHER = "OTHER"


class KaveriTransactionRaw(BaseModel):
    sro_code: str = Field(..., description="SRO Office Code")
    sro_name: str = Field(..., description="Sub Registrar Office Name")
    document_number: str = Field(..., description="Registered Document Number")
    book_number: str = Field(default="1", description="Book Number (Book 1 for immovable property)")
    registration_year: int = Field(..., description="Registration Year e.g. 2012")
    registration_date: Optional[date] = Field(default=None, description="Registration Date")
    deed_nature: KaveriDeedNature = Field(default=KaveriDeedNature.SALE_DEED, description="Nature of registered instrument")
    consideration_value: float = Field(default=0.0, description="Consideration value in INR")
    stamp_duty_paid: float = Field(default=0.0, description="Stamp duty paid in INR")
    executants: List[KaveriPartyRaw] = Field(default_factory=list, description="Sellers / Executants")
    claimants: List[KaveriPartyRaw] = Field(default_factory=list, description="Buyers / Claimants")
    property_description: Optional[str] = Field(default=None, description="Property schedule description")
    availability_state: DocumentAvailabilityState = Field(default=DocumentAvailabilityState.ONLINE)


class KaveriEcParsed(BaseModel):
    ec_number: str = Field(..., description="EC reference / GSC number")
    ec_form_type: str = Field(default="FORM_15_STATEMENT", description="FORM_15_STATEMENT or FORM_16_NIL")
    district_code: str = Field(...)
    sro_code: str = Field(...)
    village_code: str = Field(...)
    survey_number: str = Field(...)
    hissa_number: str = Field(default="*")
    period_from: date = Field(...)
    period_to: date = Field(...)
    is_cleared: bool = Field(default=False, description="True if Nil encumbrance (Form 16)")
    transactions: List[KaveriTransactionRaw] = Field(default_factory=list)
    availability_state: DocumentAvailabilityState = Field(default=DocumentAvailabilityState.ONLINE)
    offline_instructions: Optional[str] = Field(default=None, description="Instructions if physical SRO inspection required")
    source_url: str = "https://kaveri.karnataka.gov.in/"
    retrieved_at: datetime = Field(default_factory=datetime.utcnow)
    is_demo: bool = False


class KaveriOtpSession(BaseModel):
    session_id: str = Field(..., description="Session ID for Kaveri OTP relay")
    mobile_number_masked: str = Field(..., description="Masked mobile number receiving OTP e.g. '******1234'")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = Field(default="AWAITING_OTP", description="AWAITING_OTP / AUTHENTICATED / EXPIRED")


class OfflineRecordRequest(BaseModel):
    district_code: str = Field(...)
    sro_code: str = Field(...)
    village_code: str = Field(...)
    survey_number: str = Field(...)
    hissa_number: str = Field(default="*")
    approx_year: int = Field(..., description="Estimated year of pre-digitization transaction e.g. 1982")
    ancestor_party_name: str = Field(..., description="Ancestor name involved in transaction")
    notes: Optional[str] = Field(default=None, description="Additional clues for physical Index II inspection")
