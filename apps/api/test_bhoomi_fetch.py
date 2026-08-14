import asyncio
from apps.api.app.connectors.bhoomi.models import BhoomiLocationParams, BhoomiSurveyParams
from apps.api.app.connectors.bhoomi.navigator import BhoomiNavigator

async def main():
    loc = BhoomiLocationParams(
        district_code="20",
        taluk_code="2005",
        hobli_code="200502",
        village_code="200502012"
    )
    sur = BhoomiSurveyParams(
        survey_number="45",
        hissa_number="1A"
    )
    print("Initiating Bhoomi RTC fetch session...")
    session = await BhoomiNavigator.initiate_rtc_fetch_session(loc, sur)
    print("Session ID:", session.session_id)
    print("Captcha length:", len(session.captcha_image_base64))
    print("Captcha preview:", session.captcha_image_base64[:50])

if __name__ == "__main__":
    asyncio.run(main())
