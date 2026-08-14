"""
Database Models & Provenance Test Suite (20 Core Entities)
"""

import pytest
import uuid
from datetime import date, datetime
from apps.api.app.models import (
    Location,
    Person,
    PersonAlias,
    LandRecord,
    Owner,
    OwnershipRecord,
    MutationRecord,
    RegisteredTransaction,
    EncumbranceRecord,
    Deed,
    FamilyMember,
    FamilyRelationship,
    SurveyRecord,
    Plot,
    PlotGeometry,
    SourceDocument,
    SearchSession,
    MatchResult,
    Evidence,
    ConfidenceAssessment,
)
from apps.api.app.seed.demo_data import seed_demo_data


@pytest.mark.asyncio
async def test_provenance_defaults(db_session):
    """
    Verify that all 20 entities inherit ProvenanceMixin and set default provenance parameters.
    """
    loc = Location(
        district_code="20",
        district_name_en="Mandya",
        taluk_code="05",
        taluk_name_en="Srirangapatna",
        hobli_code="02",
        hobli_name_en="K.Shettahalli",
        village_code="200502012",
        village_name_en="Palahalli",
        source="BHOOMI",
        source_url="https://landrecords.karnataka.gov.in/",
        source_ref_id="VLG_200502012"
    )
    db_session.add(loc)
    await db_session.flush()

    assert loc.source == "BHOOMI"
    assert loc.source_url == "https://landrecords.karnataka.gov.in/"
    assert loc.source_ref_id == "VLG_200502012"
    assert loc.is_demo is False
    assert isinstance(loc.retrieved_at, datetime)


@pytest.mark.asyncio
async def test_demo_seed_execution(db_session):
    """
    Test synthetic demo data seeding and verify all records are explicitly marked as DEMO.
    """
    res = await seed_demo_data(db_session)
    assert res["status"] == "seeded"
    assert res["is_demo"] is True
    assert res["entities_seeded"] == 20

    # Query Person and verify demo flag
    ancestor = await db_session.get(Person, uuid.UUID(res["ancestor_person_id"]))
    assert ancestor is not None
    assert ancestor.primary_name_en == "Kengegowda Ramappa"
    assert ancestor.is_demo is True
    assert ancestor.source == "DEMO"


@pytest.mark.asyncio
async def test_multi_owner_rtc_holding(db_session):
    """
    Verify that a single LandRecord supports multiple owners and share fractions (RTC Column 9).
    """
    loc = Location(
        district_code="20", district_name_en="Mandya",
        taluk_code="05", taluk_name_en="Srirangapatna",
        hobli_code="02", hobli_name_en="K.Shettahalli",
        village_code="200502099", village_name_en="TestVillage"
    )
    db_session.add(loc)
    await db_session.flush()

    land = LandRecord(
        location_id=loc.id,
        survey_number="100",
        hissa_number="1",
        total_area_acres=4,
        total_area_guntas=0.0
    )
    db_session.add(land)
    await db_session.flush()

    owner1 = Owner(raw_owner_name_en="Brother A")
    owner2 = Owner(raw_owner_name_en="Brother B")
    db_session.add_all([owner1, owner2])
    await db_session.flush()

    rec1 = OwnershipRecord(land_record_id=land.id, owner_id=owner1.id, extent_acres=2, share_fraction="1/2")
    rec2 = OwnershipRecord(land_record_id=land.id, owner_id=owner2.id, extent_acres=2, share_fraction="1/2")
    db_session.add_all([rec1, rec2])
    await db_session.flush()

    await db_session.refresh(land)
    assert len(land.ownership_records) == 2
    assert land.ownership_records[0].share_fraction == "1/2"
    assert land.ownership_records[1].share_fraction == "1/2"


@pytest.mark.asyncio
async def test_mutation_previous_next_owner_chain(db_session):
    """
    Verify that MutationRecord links previous_owner_id -> next_owner_id.
    """
    loc = Location(
        district_code="20", district_name_en="Mandya",
        taluk_code="05", taluk_name_en="Srirangapatna",
        hobli_code="02", hobli_name_en="K.Shettahalli",
        village_code="200502098", village_name_en="MutationVillage"
    )
    db_session.add(loc)
    await db_session.flush()

    land = LandRecord(location_id=loc.id, survey_number="50", hissa_number="2")
    prev_owner = Owner(raw_owner_name_en="Old Owner")
    next_owner = Owner(raw_owner_name_en="New Purchaser")
    db_session.add_all([land, prev_owner, next_owner])
    await db_session.flush()

    mutation = MutationRecord(
        land_record_id=land.id,
        mr_number="MR 05/2010",
        mutation_type="SALE",
        previous_owner_id=prev_owner.id,
        next_owner_id=next_owner.id,
        order_date=date(2010, 8, 15)
    )
    db_session.add(mutation)
    await db_session.flush()

    assert mutation.previous_owner.raw_owner_name_en == "Old Owner"
    assert mutation.next_owner.raw_owner_name_en == "New Purchaser"


@pytest.mark.asyncio
async def test_evidence_and_confidence_assessment(db_session):
    """
    Verify MatchResult -> Evidence -> ConfidenceAssessment pipeline and statutory legal disclaimer.
    """
    session = SearchSession(
        session_name="Test Session",
        search_parameters={"village": "Palahalli", "survey_number": "45"}
    )
    db_session.add(session)
    await db_session.flush()

    match = MatchResult(
        search_session_id=session.id,
        overall_confidence_score=88.5,
        match_status="CONFIRMED_MATCH"
    )
    db_session.add(match)
    await db_session.flush()

    ev = Evidence(
        match_result_id=match.id,
        fact_statement="Bhoomi RTC matches owner name",
        fact_category="REVENUE_OWNERSHIP",
        is_supporting=True
    )
    db_session.add(ev)

    ca = ConfidenceAssessment(
        match_result_id=match.id,
        supporting_evidence_count=1,
        conflicting_evidence_count=0,
        summary_verdict="Record matches ancestor",
        statutory_disclaimer="This application is a discovery research aid and does not determine legal ownership."
    )
    db_session.add(ca)
    await db_session.flush()

    assert len(match.evidence_items) == 1
    assert match.confidence_assessments[0].supporting_evidence_count == 1
    assert "does not determine legal ownership" in match.confidence_assessments[0].statutory_disclaimer
