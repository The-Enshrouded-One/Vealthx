"""
Test Suite for 17-Step Ancestral Land Tracing Workflow Engine & Partial Results Resilience
"""

import pytest
from httpx import AsyncClient, ASGITransport
from apps.api.main import app
from apps.api.app.seed.seed_locations import seed_karnataka_locations
from apps.api.app.services.tracing_workflow import (
    AncestralTracingWorkflow,
    TracingInput,
)


@pytest.mark.asyncio
async def test_end_to_end_tracing_pipeline(db_session):
    """
    Test complete 17-step discovery pipeline execution, step log auditing, and partial result metrics.
    """
    await seed_karnataka_locations(db_session)

    inp = TracingInput(
        person_name="Kengegowda Ramappa",
        known_aliases=["Ramappa", "Ramagowda"],
        district_code="20",
        taluk_code="2005",
        hobli_code="200502",
        village_code="200502012",
        father_or_husband_name="Kengegowda",
        survey_number="45",
        hissa_number="1A"
    )

    res = await AncestralTracingWorkflow.execute_tracing_pipeline(db_session, inp)

    assert res.session_id is not None
    assert len(res.step_logs) == 12  # Step logs recorded across execution stages
    assert res.metrics.potential_records_found >= 1
    assert res.metrics.rtc_records_retrieved >= 1
    assert res.metrics.parcels_mapped >= 1

    # Verify Timeline Graph & Entity Resolution
    assert res.timeline_graph is not None
    assert res.timeline_graph.completeness_score > 0
    assert res.entity_resolution is not None
    assert len(res.entity_resolution.matched_candidates) >= 1

    # Verify Statutory Disclaimer
    assert "DOES NOT ESTABLISH LEGAL TITLE" in res.disclaimer


@pytest.mark.asyncio
async def test_tracing_api_routes(db_session):
    """
    Test FastAPI HTTP routes for starting session, KML export, and GeoJSON export.
    """
    await seed_karnataka_locations(db_session)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # POST /start-session
        resp_s = await ac.post("/api/v1/tracing/start-session", json={
            "person_name": "Kengegowda Ramappa",
            "district_code": "20",
            "taluk_code": "2005",
            "hobli_code": "200502",
            "village_code": "200502012",
            "survey_number": "45",
            "hissa_number": "1A"
        })
        assert resp_s.status_code == 200
        sess_data = resp_s.json()
        assert "session_id" in sess_data
        session_id = sess_data["session_id"]

        # GET /export-kml
        resp_kml = await ac.get(f"/api/v1/tracing/session/{session_id}/export-kml")
        assert resp_kml.status_code == 200
        assert "<kml" in resp_kml.text

        # GET /export-geojson
        resp_geo = await ac.get(f"/api/v1/tracing/session/{session_id}/export-geojson")
        assert resp_geo.status_code == 200
        assert resp_geo.json()["type"] == "FeatureCollection"
