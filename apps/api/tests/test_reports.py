"""
Test Suite for Evidence-Backed Land Tracing Report Generator (16 Mandatory Sections)
"""

import pytest
from httpx import AsyncClient, ASGITransport
from apps.api.main import app
from apps.api.app.reports import EvidenceReportGenerator


def test_16_mandatory_report_sections():
    """
    Verify compilation of all 16 mandatory sections in EvidenceReportData.
    """
    report = EvidenceReportGenerator.generate_report_data(
        session_id="sess_test_123",
        search_params={"survey_number": "45", "hissa_number": "1A"},
        person_name="Kengegowda Ramappa",
        location_info={"district_name_en": "Mandya", "taluk_name_en": "Srirangapatna", "village_name_en": "Palahalli"}
    )

    assert report.session_id == "sess_test_123"
    assert "scope" in report.section_1_search_info
    assert report.section_2_person_searched["target_person_name"] == "Kengegowda Ramappa"
    assert report.section_3_location["village"] == "Palahalli"
    assert len(report.section_4_potential_matches) >= 1
    assert len(report.section_5_rtc_findings) >= 1
    assert len(report.section_6_mutation_history) >= 1
    assert len(report.section_7_kaveri_findings) >= 1
    assert len(report.section_8_transaction_timeline) >= 1
    assert len(report.section_9_family_evidence) >= 1
    assert "land_classification" in report.section_10_survey_findings
    assert len(report.section_11_mapped_parcels) >= 1
    assert "overall_confidence_score" in report.section_12_confidence_assessment
    assert len(report.section_13_missing_information) >= 1
    assert len(report.section_14_conflicts_ambiguities) >= 1
    assert len(report.section_15_source_references) >= 1
    assert "does not establish, confirm, or determine legal ownership" in report.section_16_legal_disclaimer


def test_html_report_rendering_and_source_links():
    """
    Verify HTML report rendering, presence of [View Source] links, and absence of prohibited claims.
    """
    report = EvidenceReportGenerator.generate_report_data(
        session_id="sess_test_123",
        search_params={"survey_number": "45", "hissa_number": "1A"},
        person_name="Kengegowda Ramappa",
        location_info={"district_name_en": "Mandya", "taluk_name_en": "Srirangapatna", "village_name_en": "Palahalli"}
    )
    html_out = EvidenceReportGenerator.render_html_report(report)

    assert "[View Source]" in html_out
    assert "badge-fact" in html_out
    assert "STATUTORY DISCLAIMER" in html_out
    assert "User owns" not in html_out  # Must NOT claim user ownership!
    assert "retrieved record lists" in html_out


@pytest.mark.asyncio
async def test_report_api_routes(db_session):
    """
    Test FastAPI HTTP routes for JSON, HTML, and PDF reports.
    """
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # GET /json
        resp_j = await ac.get("/api/v1/reports/sess_999/json")
        assert resp_j.status_code == 200
        assert resp_j.json()["session_id"] == "sess_999"

        # GET /html
        resp_h = await ac.get("/api/v1/reports/sess_999/html")
        assert resp_h.status_code == 200
        assert "[View Source]" in resp_h.text

        # GET /pdf
        resp_p = await ac.get("/api/v1/reports/sess_999/pdf")
        assert resp_p.status_code == 200
        assert resp_p.headers["content-type"] == "application/pdf"
