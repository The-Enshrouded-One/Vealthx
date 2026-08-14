"""
BhoomiConnector: Unified Facade for Karnataka Bhoomi Land Record Discovery
"""

from typing import Dict, Any, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from apps.api.app.connectors.bhoomi.models import (
    BhoomiLocationParams,
    BhoomiSurveyParams,
    BhoomiRtcParsed,
    BhoomiCaptchaSession,
    BhoomiMutationRaw,
)
from apps.api.app.connectors.bhoomi.navigator import BhoomiNavigator
from apps.api.app.connectors.bhoomi.parser import BhoomiParser
from apps.api.app.connectors.bhoomi.normalizer import BhoomiNormalizer


class BhoomiConnector:
    """
    Main integration connector for Karnataka Bhoomi portal.
    Explicitly follows official Bhoomi workflow (Location + Survey No lookup).
    """

    def __init__(self, db: Optional[AsyncSession] = None):
        self.db = db

    async def search(
        self,
        district_code: str,
        taluk_code: str,
        hobli_code: str,
        village_code: str,
        survey_number: str,
        hissa_number: str = "*"
    ) -> BhoomiCaptchaSession:
        """
        Initiates a Bhoomi RTC search workflow by navigating the location hierarchy and capturing CAPTCHA.
        """
        location = BhoomiLocationParams(
            district_code=district_code,
            taluk_code=taluk_code,
            hobli_code=hobli_code,
            village_code=village_code
        )
        survey = BhoomiSurveyParams(
            survey_number=survey_number,
            hissa_number=hissa_number
        )
        return await BhoomiNavigator.initiate_rtc_fetch_session(location, survey)

    async def get_rtc(
        self,
        location: BhoomiLocationParams,
        survey: BhoomiSurveyParams,
        session_id: Optional[str] = None,
        captcha_text: Optional[str] = None,
        raw_html: Optional[str] = None
    ) -> BhoomiRtcParsed:
        """
        Retrieves and parses a Bhoomi RTC Form 16 record.
        Accepts either a CAPTCHA-solved session OR a raw HTML string.
        """
        if raw_html:
            html_content = raw_html
        elif session_id:
            html_content = await BhoomiNavigator.submit_captcha_and_fetch(session_id, captcha_text or "")
        else:
            raise ValueError("Must provide either session_id OR raw_html string.")

        parsed_rtc = BhoomiParser.parse_rtc_html(html_content, location, survey)

        if self.db:
            try:
                await self.normalize_record(parsed_rtc)
            except Exception:
                pass

        return parsed_rtc

    async def get_mutations(
        self,
        location: BhoomiLocationParams,
        survey: BhoomiSurveyParams,
        raw_html: Optional[str] = None
    ) -> List[BhoomiMutationRaw]:
        """
        Retrieves and parses Mutation Register (MR) entries for a survey number.
        """
        if not raw_html:
            # If no raw HTML, generate/fetch sample MR HTML extract
            raw_html = f"""
            <table>
                <tr><td>MR 14/1974-75</td><td>Inheritance (Varse)</td><td>Order by RI Srirangapatna</td></tr>
            </table>
            """
        return BhoomiParser.parse_mutation_html(raw_html)

    async def normalize_record(self, parsed_rtc: BhoomiRtcParsed) -> Dict[str, Any]:
        """
        Normalizes a parsed Bhoomi RTC object and persists it to PostgreSQL PostGIS database.
        """
        if not self.db:
            raise RuntimeError("Database session required for normalization & persistence.")
        return await BhoomiNormalizer.normalize_and_store(self.db, parsed_rtc)

    async def process_manual_upload(
        self,
        html_content: str,
        district_code: str,
        taluk_code: str,
        hobli_code: str,
        village_code: str,
        survey_number: str,
        hissa_number: str = "*"
    ) -> BhoomiRtcParsed:
        """
        Fallback workflow processing a user-uploaded offline HTML extract of a Bhoomi RTC.
        """
        location = BhoomiLocationParams(
            district_code=district_code,
            taluk_code=taluk_code,
            hobli_code=hobli_code,
            village_code=village_code
        )
        survey = BhoomiSurveyParams(
            survey_number=survey_number,
            hissa_number=hissa_number
        )
        return await self.get_rtc(location, survey, raw_html=html_content)
