"""
Test Suite for Entity Resolution Engine, Kannada Transliteration, and Disambiguation Rules
"""

import pytest
from httpx import AsyncClient, ASGITransport
from apps.api.main import app
from apps.api.app.resolution import (
    PhoneticEngine,
    EntityResolutionEngine,
    TargetPersonInput,
    RecordCandidateInput,
)


def test_kannada_transliteration_and_initials():
    """
    Test Kannada Unicode transliteration, initials handling, and word order differences.
    """
    # Kannada Transliteration
    trans = PhoneticEngine.transliterate_kannada_to_english("ಕೆಂಗೆಗೌಡ ರಾಮಪ್ಪ")
    assert any(x in trans.lower() for x in ["raamapapa", "ramapapa", "ramappa"])

    # Word order differences
    sim_order = PhoneticEngine.calculate_name_similarity("Kengegowda Ramappa", "Ramappa Kengegowda")
    assert sim_order >= 75.0

    # Initials matching
    sim_initial = PhoneticEngine.calculate_name_similarity("K. Ramappa", "Kengegowda Ramappa")
    assert sim_initial >= 70.0


def test_high_confidence_match():
    """
    Test high-confidence match with matching name, parent name, and village location.
    """
    target = TargetPersonInput(
        ancestor_name="Kengegowda Ramappa",
        father_or_husband_name="Kengegowda",
        district_name="Mandya",
        taluk_name="Srirangapatna",
        village_name="Palahalli",
        survey_number="45"
    )

    candidate = RecordCandidateInput(
        record_id="rec_101",
        record_type="BHOOMI_RTC_OWNER",
        owner_name_en="Kengegowda Ramappa",
        owner_name_kn="ಕೆಂಗೆಗೌಡ ರಾಮಪ್ಪ",
        father_or_husband_name="Late Kengegowda",
        district_name="Mandya",
        taluk_name="Srirangapatna",
        village_name="Palahalli",
        survey_number="45",
        reference_doc="Bhoomi RTC Khata 102"
    )

    res = EntityResolutionEngine.match_person_against_records(target, [candidate])
    assert len(res.matched_candidates) == 1

    match = res.matched_candidates[0]
    assert match.overall_score >= 80.0
    assert match.confidence == "HIGH"
    assert len(match.positive_evidence) >= 3
    assert len(match.negative_evidence) == 0
    assert "High confidence match" in match.explanation


def test_location_mismatch_case():
    """
    Test candidate record matching name but having different location context.
    """
    target = TargetPersonInput(
        ancestor_name="Ramappa Gowda",
        village_name="Palahalli",
        district_name="Mandya"
    )

    candidate = RecordCandidateInput(
        record_id="rec_202",
        record_type="KAVERI_DEED_PARTY",
        owner_name_en="Ramappa Gowda",
        village_name="Varuna",  # Mismatched village in Mysuru
        district_name="Mysuru"
    )

    res = EntityResolutionEngine.match_person_against_records(target, [candidate])
    assert len(res.matched_candidates) == 1

    match = res.matched_candidates[0]
    assert len(match.negative_evidence) >= 1
    assert "Location mismatch" in match.negative_evidence[0]
    assert "manual verification required" in match.explanation.lower() or match.overall_score < 80.0


def test_conservative_disambiguation_multiple_same_names():
    """
    CONSERVATIVE RULE: If two candidates in a village have similar scores, return BOTH and flag AMBIGUOUS.
    """
    target = TargetPersonInput(
        ancestor_name="Ramappa",
        village_name="Palahalli",
        district_name="Mandya"
    )

    # Two different people named Ramappa in the same village
    cand1 = RecordCandidateInput(
        record_id="rec_a",
        record_type="BHOOMI_RTC_OWNER",
        owner_name_en="Kengegowda Ramappa",
        father_or_husband_name="Kengegowda",
        village_name="Palahalli",
        district_name="Mandya"
    )
    cand2 = RecordCandidateInput(
        record_id="rec_b",
        record_type="BHOOMI_RTC_OWNER",
        owner_name_en="Nanjegowda Ramappa",
        father_or_husband_name="Nanjegowda",
        village_name="Palahalli",
        district_name="Mandya"
    )

    res = EntityResolutionEngine.match_person_against_records(target, [cand1, cand2])

    # Both candidates must be returned! Never silently drop one!
    assert len(res.matched_candidates) == 2
    assert res.ambiguity_flag is True
    assert res.matched_candidates[0].confidence == "AMBIGUOUS"
    assert res.matched_candidates[1].confidence == "AMBIGUOUS"
    assert "Multiple similar candidate matches exist" in res.matched_candidates[0].explanation


@pytest.mark.asyncio
async def test_resolution_api_routes():
    """
    Test FastAPI HTTP routes for matching and phonetic transliteration.
    """
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # POST /phonetic-transliterate
        resp_t = await ac.post("/api/v1/resolution/phonetic-transliterate", json={
            "name_kannada": "ಕೆಂಗೆಗೌಡ ರಾಮಪ್ಪ"
        })
        assert resp_t.status_code == 200
        trans_out = resp_t.json()["english_transliteration"].lower()
        assert any(x in trans_out for x in ["raamapapa", "ramapapa", "ramappa"])

        # POST /match
        resp_m = await ac.post("/api/v1/resolution/match", json={
            "target_person": {
                "ancestor_name": "Kengegowda Ramappa",
                "village_name": "Palahalli"
            },
            "candidates": [
                {
                    "record_id": "r1",
                    "record_type": "BHOOMI_RTC_OWNER",
                    "owner_name_en": "Kengegowda Ramappa",
                    "village_name": "Palahalli"
                }
            ]
        })
        assert resp_m.status_code == 200
        res_data = resp_m.json()
        assert len(res_data["matched_candidates"]) == 1
        assert res_data["matched_candidates"][0]["overall_score"] >= 80.0
