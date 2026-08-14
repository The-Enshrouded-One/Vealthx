"""
Test Suite for Kaveri 2.0 Parser, Normalizer, Connector, Availability States, and API Routes
"""

import os
import pytest
from datetime import date
from httpx import AsyncClient, ASGITransport
from apps.api.main import app
from apps.api.app.seed.seed_locations import seed_karnataka_locations
from apps.api.app.connectors.kaveri import (
    KaveriParser,
    KaveriNormalizer,
    KaveriConnector,
    DocumentAvailabilityState,
    KaveriDeedNature,
    OfflineRecordRequest,
)

FIXTURE_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "fixtures", "kaveri_ec_sample.json")
)


def load_fixture_json() -> str:
    with open(FIXTURE_PATH, "r", encoding="utf-8") as f:
        return f.read()


def test_availability_states():
    """
    Test digitization availability state classification based on registration year.
    """
    assert KaveriParser.evaluate_availability_state(2015) == DocumentAvailabilityState.ONLINE
    assert KaveriParser.evaluate_availability_state(2004) == DocumentAvailabilityState.ONLINE
    assert KaveriParser.evaluate_availability_state(1998) == DocumentAvailabilityState.PARTIAL
    assert KaveriParser.evaluate_availability_state(1984) == DocumentAvailabilityState.OFFLINE_REQUIRED
    assert KaveriParser.evaluate_availability_state(1965) == DocumentAvailabilityState.OFFLINE_REQUIRED


@pytest.mark.asyncio
async def test_kaveri_ec_parser():
    """
    Test parsing of Kaveri EC extract JSON.
    """
    json_str = load_fixture_json()

    parsed = KaveriParser.parse_ec_extract(
        raw_data=json_str,
        district_code="20",
        sro_code="SRO_SRIRANGAPATNA",
        village_code="200502012",
        survey_number="45",
        hissa_number="1A"
    )

    assert parsed.ec_number == "EC_FORM15_45_1A_TEST"
    assert len(parsed.transactions) == 2

    # First transaction (2012 - ONLINE)
    tx1 = parsed.transactions[0]
    assert tx1.document_number == "4512"
    assert tx1.registration_year == 2012
    assert tx1.deed_nature == KaveriDeedNature.SALE_DEED
    assert tx1.availability_state == DocumentAvailabilityState.ONLINE
    assert tx1.executants[0].name == "Kengegowda Ramappa"

    # Second transaction (1984 - OFFLINE_REQUIRED)
    tx2 = parsed.transactions[1]
    assert tx2.document_number == "1204"
    assert tx2.registration_year == 1984
    assert tx2.deed_nature == KaveriDeedNature.PARTITION_DEED
    assert tx2.availability_state == DocumentAvailabilityState.OFFLINE_REQUIRED

    # Overall availability state is PARTIAL due to legacy 1984 deed
    assert parsed.availability_state == DocumentAvailabilityState.PARTIAL


@pytest.mark.asyncio
async def test_kaveri_normalizer_db_storage(db_session):
    """
    Test KaveriNormalizer mapping parsed EC and transactions to database entities.
    """
    await seed_karnataka_locations(db_session)

    json_str = load_fixture_json()
    parsed = KaveriParser.parse_ec_extract(
        raw_data=json_str,
        district_code="20",
        sro_code="SRO_SRIRANGAPATNA",
        village_code="200502012",
        survey_number="45",
        hissa_number="1A"
    )

    res = await KaveriNormalizer.normalize_and_store_ec(db_session, parsed)
    assert res["transactions_created"] == 2
    assert res["deeds_created"] == 2
    assert res["availability_state"] == "PARTIAL"


@pytest.mark.asyncio
async def test_kaveri_offline_record_workflow(db_session):
    """
    Test offline SRO research workflow for pre-digitization documents (pre-2004).
    """
    connector = KaveriConnector(db=db_session)
    req = OfflineRecordRequest(
        district_code="20",
        sro_code="SRO_SRIRANGAPATNA",
        village_code="200502012",
        survey_number="45",
        hissa_number="1A",
        approx_year=1984,
        ancestor_party_name="Kengegowda Ramappa"
    )

    res = await connector.process_offline_record_request(req)
    assert res["workflow"] == "OFFLINE_SRO_RESEARCH"
    assert res["availability_state"] == "OFFLINE_REQUIRED"
    assert len(res["offline_checklist"]) == 5


@pytest.mark.asyncio
async def test_kaveri_api_routes(db_session):
    """
    Test FastAPI HTTP routes for Kaveri EC search, document reference, and offline workflow.
    """
    await seed_karnataka_locations(db_session)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # POST /search-ec
        resp_s = await ac.post("/api/v1/kaveri/search-ec", json={
            "district_code": "20",
            "sro_code": "SRO_SRIRANGAPATNA",
            "village_code": "200502012",
            "survey_number": "45",
            "hissa_number": "1A"
        })
        assert resp_s.status_code == 200
        assert resp_s.json()["status"] == "success"

        # GET /document-ref (ONLINE for 2012)
        resp_d1 = await ac.get("/api/v1/kaveri/document-ref?doc_number=4512&sro_code=SRO_SRIRANGAPATNA&registration_year=2012")
        assert resp_d1.status_code == 200
        assert resp_d1.json()["availability_state"] == "ONLINE"

        # GET /document-ref (OFFLINE_REQUIRED for 1984)
        resp_d2 = await ac.get("/api/v1/kaveri/document-ref?doc_number=1204&sro_code=SRO_SRIRANGAPATNA&registration_year=1984")
        assert resp_d2.status_code == 200
        assert resp_d2.json()["availability_state"] == "OFFLINE_REQUIRED"
        assert resp_d2.json()["requires_offline_sro_visit"] is True

        # POST /offline-record
        resp_off = await ac.post("/api/v1/kaveri/offline-record", json={
            "district_code": "20",
            "sro_code": "SRO_SRIRANGAPATNA",
            "village_code": "200502012",
            "survey_number": "45",
            "approx_year": 1984,
            "ancestor_party_name": "Kengegowda Ramappa"
        })
        assert resp_off.status_code == 200
        assert resp_off.json()["status"] == "OFFLINE_RECORD_CREATED"
