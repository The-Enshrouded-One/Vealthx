"""
FastAPI Router for Kaveri 2.0 Encumbrance Certificates, Registered Transactions, and Offline Workflows
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from apps.api.app.db.session import get_db
from apps.api.app.connectors.kaveri import (
    KaveriConnector,
    KaveriNavigator,
    KaveriEcParsed,
    KaveriOtpSession,
    OfflineRecordRequest,
)

router = APIRouter(prefix="/api/v1/kaveri", tags=["Kaveri 2.0 Integration"])


class KaveriLoginRequest(BaseModel):
    mobile_number: str = Field(..., description="10-digit mobile number for Kaveri citizen login OTP")


class KaveriOtpSubmitRequest(BaseModel):
    session_id: str = Field(..., description="Active session ID")
    otp_code: str = Field(..., description="6-digit SMS OTP code")


class KaveriEcSearchRequest(BaseModel):
    district_code: str = Field(..., description="District code (e.g. '20')")
    sro_code: str = Field(..., description="SRO code (e.g. 'SRO_SRIRANGAPATNA')")
    village_code: str = Field(..., description="Village code (e.g. '200502012')")
    survey_number: str = Field(..., description="Survey number (e.g. '45')")
    hissa_number: str = Field(default="1A", description="Hissa number")
    period_from: Optional[str] = Field(default=None, description="YYYY-MM-DD")
    period_to: Optional[str] = Field(default=None, description="YYYY-MM-DD")


@router.post("/initiate-login", response_model=KaveriOtpSession)
async def initiate_kaveri_login(req: KaveriLoginRequest):
    """
    Initiate citizen login session on Kaveri 2.0 and request SMS OTP.
    """
    return await KaveriNavigator.initiate_citizen_login_session(req.mobile_number)


@router.post("/submit-otp")
async def submit_kaveri_otp(req: KaveriOtpSubmitRequest):
    """
    Submit SMS OTP to complete Kaveri 2.0 citizen session authentication.
    """
    try:
        authenticated = await KaveriNavigator.submit_otp_and_authenticate(req.session_id, req.otp_code)
        return {
            "status": "authenticated",
            "session_id": req.session_id,
            "message": "Kaveri 2.0 citizen portal session authenticated successfully."
        }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/search-ec")
async def search_encumbrance_certificate(
    req: KaveriEcSearchRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Search Encumbrance Certificate (EC Form 15/16) and evaluate digitization availability state.
    """
    from datetime import date
    p_from = date.fromisoformat(req.period_from) if req.period_from else None
    p_to = date.fromisoformat(req.period_to) if req.period_to else None

    connector = KaveriConnector(db=db)
    parsed_ec = await connector.search_ec(
        district_code=req.district_code,
        sro_code=req.sro_code,
        village_code=req.village_code,
        survey_number=req.survey_number,
        hissa_number=req.hissa_number,
        period_from=p_from,
        period_to=p_to
    )

    return {
        "status": "success",
        "message": "Encumbrance Certificate fetched and processed successfully.",
        "data": parsed_ec
    }


@router.get("/document-ref")
async def get_document_reference(
    doc_number: str = Query(..., description="Document number"),
    sro_code: str = Query(..., description="SRO office code"),
    registration_year: int = Query(..., description="Year of registration e.g. 1984")
):
    """
    Inspect registered document availability state (ONLINE, PARTIAL, OFFLINE_REQUIRED).
    """
    connector = KaveriConnector()
    return await connector.get_document_reference(
        document_number=doc_number,
        sro_code=sro_code,
        registration_year=registration_year
    )


@router.post("/offline-record")
async def create_offline_record_request(req: OfflineRecordRequest):
    """
    Generate an OFFLINE_RECORD research checklist for legacy pre-digitization documents (pre-2004).
    """
    connector = KaveriConnector()
    return await connector.process_offline_record_request(req)


@router.post("/upload-ec")
async def upload_ec_file(
    file: UploadFile = File(...),
    district_code: str = Form(...),
    sro_code: str = Form(...),
    village_code: str = Form(...),
    survey_number: str = Form(...),
    hissa_number: str = Form("1A"),
    db: AsyncSession = Depends(get_db)
):
    """
    Manual-upload fallback endpoint: Upload an offline Encumbrance Certificate JSON/HTML file extract.
    """
    content = await file.read()
    raw_str = content.decode("utf-8", errors="ignore")

    connector = KaveriConnector(db=db)
    parsed_ec = await connector.search_ec(
        district_code=district_code,
        sro_code=sro_code,
        village_code=village_code,
        survey_number=survey_number,
        hissa_number=hissa_number,
        raw_extract=raw_str
    )

    return {
        "status": "success",
        "message": "Uploaded Encumbrance Certificate processed and stored successfully.",
        "data": parsed_ec
    }
