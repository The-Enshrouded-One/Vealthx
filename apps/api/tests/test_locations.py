"""
Test Suite for Karnataka Location Hierarchy Service and API Endpoints
"""

import pytest
from httpx import AsyncClient, ASGITransport
from apps.api.main import app
from apps.api.app.seed.seed_locations import seed_karnataka_locations
from apps.api.app.services.location_service import LocationService


@pytest.mark.asyncio
async def test_seed_and_cascading_locations(db_session):
    """
    Test location seeding and cascading selection service functions.
    """
    seeded = await seed_karnataka_locations(db_session)
    assert len(seeded) > 0

    # 1. Districts
    districts = await LocationService.get_districts(db_session)
    assert len(districts) >= 5
    mandya = next((d for d in districts if d["district_code"] == "20"), None)
    assert mandya is not None
    assert mandya["district_name_en"] == "Mandya"
    assert mandya["district_name_kn"] == "ಮಂಡ್ಯ"

    # 2. Taluks under Mandya (20)
    taluks = await LocationService.get_taluks(db_session, district_code="20")
    assert len(taluks) >= 2
    srirangapatna = next((t for t in taluks if t["taluk_code"] == "2005"), None)
    assert srirangapatna is not None
    assert srirangapatna["taluk_name_en"] == "Srirangapatna"

    # 3. Hoblis under Srirangapatna (2005)
    hoblis = await LocationService.get_hoblis(db_session, taluk_code="2005")
    assert len(hoblis) >= 2
    shettahalli = next((h for h in hoblis if h["hobli_code"] == "200502"), None)
    assert shettahalli is not None
    assert shettahalli["hobli_name_en"] == "K.Shettahalli"

    # 4. Villages under K.Shettahalli (200502)
    villages = await LocationService.get_villages(db_session, hobli_code="200502")
    assert len(villages) >= 2
    palahalli = next((v for v in villages if v["village_code"] == "200502012"), None)
    assert palahalli is not None
    assert palahalli["village_name_en"] == "Palahalli"
    assert palahalli["village_name_kn"] == "ಪಾಲಹಳ್ಳಿ"


@pytest.mark.asyncio
async def test_location_search_and_validation(db_session):
    """
    Test English and Kannada search and hierarchy validation.
    """
    await seed_karnataka_locations(db_session)

    # Search in English
    results_en = await LocationService.search_locations(db_session, "Palahalli")
    assert len(results_en) >= 1
    assert results_en[0]["village_code"] == "200502012"

    # Search in Kannada Unicode
    results_kn = await LocationService.search_locations(db_session, "ಪಾಲಹಳ್ಳಿ")
    assert len(results_kn) >= 1
    assert results_kn[0]["village_name_en"] == "Palahalli"

    # Valid hierarchy check
    val_valid = await LocationService.validate_hierarchy(
        db_session,
        district_code="20",
        taluk_code="2005",
        hobli_code="200502",
        village_code="200502012"
    )
    assert val_valid["valid"] is True
    assert val_valid["location"]["village_name_en"] == "Palahalli"

    # Mismatched hierarchy check (Palahalli in wrong District)
    val_invalid = await LocationService.validate_hierarchy(
        db_session,
        district_code="21",  # Bengaluru Urban
        taluk_code="2005",
        hobli_code="200502",
        village_code="200502012"
    )
    assert val_invalid["valid"] is False
    assert "Hierarchy not matched" in val_invalid["message"]


@pytest.mark.asyncio
async def test_location_api_endpoints(db_session):
    """
    Test FastAPI HTTP endpoint routes.
    """
    await seed_karnataka_locations(db_session)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # GET /districts
        resp_d = await ac.get("/api/v1/locations/districts")
        assert resp_d.status_code == 200
        districts = resp_d.json().get("data", [])
        assert len(districts) >= 5

        # GET /taluks
        resp_t = await ac.get("/api/v1/locations/taluks?district_code=22")
        assert resp_t.status_code == 200
        taluks = resp_t.json().get("data", [])
        assert len(taluks) >= 2

        # GET /hoblis
        resp_h = await ac.get("/api/v1/locations/hoblis?district_code=22&taluk_code=4")
        assert resp_h.status_code == 200
        hoblis = resp_h.json().get("data", [])
        assert len(hoblis) >= 2

        # GET /villages
        resp_v = await ac.get("/api/v1/locations/villages?district_code=22&taluk_code=4&hobli_code=5")
        assert resp_v.status_code == 200
        villages = resp_v.json().get("data", [])
        assert len(villages) >= 2
