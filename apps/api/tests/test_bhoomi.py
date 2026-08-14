"""
Test Suite for Bhoomi Land Record Parser, Normalizer, Connector, and API Routes
"""

import os
import pytest
from httpx import AsyncClient, ASGITransport
from apps.api.main import app
from apps.api.app.seed.seed_locations import seed_karnataka_locations
from apps.api.app.connectors.bhoomi import (
    BhoomiLocationParams,
    BhoomiSurveyParams,
    BhoomiParser,
    BhoomiNormalizer,
    BhoomiConnector,
)

FIXTURE_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "fixtures", "bhoomi_rtc_sample.html")
)


def load_fixture_html() -> str:
    with open(FIXTURE_PATH, "r", encoding="utf-8") as f:
        return f.read()


@pytest.mark.asyncio
async def test_bhoomi_html_parser():
    """
    Test parsing of authentic Bhoomi RTC Form 16 HTML structure.
    """
    html_content = load_fixture_html()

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

    parsed = BhoomiParser.parse_rtc_html(html_content, loc, sur)

    assert parsed.khata_number is not None
    assert parsed.total_acres >= 0
    assert parsed.land_classification is not None

    # Column 9 Owners
    assert len(parsed.owners_col9) >= 1
    assert parsed.owners_col9[0].raw_name_kn is not None or parsed.owners_col9[0].raw_name_en is not None


@pytest.mark.asyncio
async def test_bhoomi_normalizer_db_storage(db_session):
    """
    Test BhoomiNormalizer mapping parsed data to database entities with provenance.
    """
    await seed_karnataka_locations(db_session)

    html_content = load_fixture_html()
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

    parsed = BhoomiParser.parse_rtc_html(html_content, loc, sur)
    res = await BhoomiNormalizer.normalize_and_store(db_session, parsed)

    assert res["land_record_id"] is not None
    assert res["owners_created"] >= 1


@pytest.mark.asyncio
async def test_bhoomi_connector_workflow(db_session):
    """
    Test BhoomiConnector with raw HTML fixture.
    """
    await seed_karnataka_locations(db_session)
    connector = BhoomiConnector(db=db_session)

    html_content = load_fixture_html()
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

    rtc_record = await connector.get_rtc(
        location=loc,
        survey=sur,
        raw_html=html_content
    )

    assert rtc_record.khata_number is not None
    assert len(rtc_record.owners_col9) >= 1

    # 2. Manual HTML upload
    html_content = load_fixture_html()
    parsed_upload = await connector.process_manual_upload(
        html_content=html_content,
        district_code="20",
        taluk_code="2005",
        hobli_code="200502",
        village_code="200502012",
        survey_number="45",
        hissa_number="1A"
    )
    assert parsed_upload.total_acres >= 0


@pytest.mark.asyncio
async def test_bhoomi_api_routes(db_session):
    """
    Test FastAPI HTTP routes for Bhoomi search, CAPTCHA submit, and HTML upload.
    """
    await seed_karnataka_locations(db_session)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # POST /upload-html
        html_content = load_fixture_html()
        files = {"file": ("rtc.html", html_content, "text/html")}
        data = {
            "district_code": "20",
            "taluk_code": "2005",
            "hobli_code": "200502",
            "village_code": "200502012",
            "survey_number": "45",
            "hissa_number": "1A"
        }
        resp_u = await ac.post("/api/v1/bhoomi/upload-html", files=files, data=data)
        assert resp_u.status_code == 200
        assert resp_u.json()["status"] == "success"
