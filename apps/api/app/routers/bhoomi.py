"""
FastAPI Router for Bhoomi Land Record Discovery & HITL CAPTCHA Relay
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from apps.api.app.db.session import get_db
from apps.api.app.connectors.bhoomi import BhoomiConnector, BhoomiCaptchaSession, BhoomiRtcParsed

router = APIRouter(prefix="/api/v1/bhoomi", tags=["Bhoomi Integration"])


class BhoomiSearchRequest(BaseModel):
    district_code: str = Field(..., description="District code (e.g. '20')")
    taluk_code: str = Field(..., description="Taluk code (e.g. '2005')")
    hobli_code: str = Field(..., description="Hobli code (e.g. '200502')")
    village_code: str = Field(..., description="Village code (e.g. '200502012')")
    survey_number: str = Field(..., description="Survey number (e.g. '45')")
    hissa_number: str = Field(default="1A", description="Hissa number (e.g. '1A')")


class BhoomiCaptchaSubmitRequest(BaseModel):
    session_id: str = Field(..., description="Active session ID returned from /search")
    captcha_text: str = Field(..., description="User-solved CAPTCHA text string")
    district_code: str = Field(..., description="District code")
    taluk_code: str = Field(..., description="Taluk code")
    hobli_code: str = Field(..., description="Hobli code")
    village_code: str = Field(..., description="Village code")
    survey_number: str = Field(..., description="Survey number")
    hissa_number: str = Field(default="1A", description="Hissa number")


@router.post("/search", response_model=BhoomiCaptchaSession)
async def initiate_bhoomi_search(
    req: BhoomiSearchRequest
):
    """
    Initiate a Bhoomi RTC search session.
    Fills location parameters, captures the CAPTCHA image, and returns a CAPTCHA relay session.
    """
    connector = BhoomiConnector()
    return await connector.search(
        district_code=req.district_code,
        taluk_code=req.taluk_code,
        hobli_code=req.hobli_code,
        village_code=req.village_code,
        survey_number=req.survey_number,
        hissa_number=req.hissa_number
    )


@router.post("/submit-captcha")
async def submit_bhoomi_captcha(
    req: BhoomiCaptchaSubmitRequest,
    db: Optional[AsyncSession] = Depends(get_db)
):
    """
    Submits user-solved CAPTCHA text for an active session, fetches the Bhoomi RTC Form 16,
    parses owner/extent/mutation data, and persists it to the database.
    """
    connector = BhoomiConnector(db=db)
    try:
        from apps.api.app.connectors.bhoomi import BhoomiLocationParams, BhoomiSurveyParams
        location = BhoomiLocationParams(
            district_code=req.district_code,
            taluk_code=req.taluk_code,
            hobli_code=req.hobli_code,
            village_code=req.village_code
        )
        survey = BhoomiSurveyParams(
            survey_number=req.survey_number,
            hissa_number=req.hissa_number
        )

        parsed_rtc = await connector.get_rtc(
            location=location,
            survey=survey,
            session_id=req.session_id,
            captcha_text=req.captcha_text
        )

        return {
            "status": "success",
            "message": "Bhoomi RTC fetched and normalized successfully.",
            "data": parsed_rtc
        }
    except KeyError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Bhoomi fetch failed: {e}")


@router.post("/upload-html")
async def upload_bhoomi_html(
    file: UploadFile = File(...),
    district_code: str = Form(...),
    taluk_code: str = Form(...),
    hobli_code: str = Form(...),
    village_code: str = Form(...),
    survey_number: str = Form(...),
    hissa_number: str = Form("1A"),
    db: AsyncSession = Depends(get_db)
):
    """
    Manual-upload fallback endpoint: Upload an offline Bhoomi RTC HTML file extract to parse & store.
    """
    content = await file.read()
    html_str = content.decode("utf-8", errors="ignore")

    connector = BhoomiConnector(db=db)
    parsed_rtc = await connector.process_manual_upload(
        html_content=html_str,
        district_code=district_code,
        taluk_code=taluk_code,
        hobli_code=hobli_code,
        village_code=village_code,
        survey_number=survey_number,
        hissa_number=hissa_number
    )

    return {
        "status": "success",
        "message": "Uploaded Bhoomi HTML parsed and stored successfully.",
        "data": parsed_rtc
    }
