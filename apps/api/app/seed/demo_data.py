"""
Synthetic Seed / Demo Data Generator for Ancestral Land Discovery (Karnataka)

IMPORTANT DIRECTIVE:
All fake/synthetic demo data MUST be explicitly marked with `is_demo=True`
and `source="DEMO"`. Synthetic records MUST NEVER be confused with live
government records from Bhoomi, Kaveri 2.0, or SSLR.
"""

import uuid
from datetime import date, datetime
from typing import Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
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


async def seed_demo_data(db: AsyncSession) -> Dict[str, Any]:
    """
    Populates synthetic DEMO data across all 20 core entities for testing and visual demonstration.
    """
    # 1. Location (Mandya District, Srirangapatna Taluk, K.Shettahalli Hobli, Palahalli Village)
    demo_loc = Location(
        id=uuid.uuid4(),
        district_code="20",
        district_name_en="Mandya",
        district_name_kn="ಮಂಡ್ಯ",
        taluk_code="05",
        taluk_name_en="Srirangapatna",
        taluk_name_kn="ಶ್ರೀರಂಗಪಟ್ಟಣ",
        hobli_code="02",
        hobli_name_en="K.Shettahalli",
        hobli_name_kn="ಕೆ.ಶೆಟ್ಟಿಹಳ್ಳಿ",
        village_code="200502012",
        village_name_en="Palahalli",
        village_name_kn="ಪಾಲಹಳ್ಳಿ",
        source="DEMO",
        record_type="LOCATION",
        is_demo=True,
        raw_metadata={"note": "Synthetic demo location record for testing"}
    )
    db.add(demo_loc)

    # 2. Person (Ancestor: Kengegowda Ramappa)
    ancestor = Person(
        id=uuid.uuid4(),
        primary_name_en="Kengegowda Ramappa",
        primary_name_kn="ಕೆಂಗೆಗೌಡ ರಾಮಪ್ಪ",
        father_or_husband_name="Late Kengegowda",
        gender="M",
        approx_birth_year=1928,
        approx_death_year=1998,
        is_deceased=True,
        notes="Ancestral land holder in Palahalli village",
        source="DEMO",
        record_type="PERSON",
        is_demo=True
    )
    db.add(ancestor)

    # 3. PersonAlias
    alias1 = PersonAlias(
        id=uuid.uuid4(),
        person_id=ancestor.id,
        alias_name="K. Ramappa",
        alias_type="TRANSLITERATION",
        language="en",
        normalized_phonetic_code="RMP",
        source="DEMO",
        is_demo=True
    )
    alias2 = PersonAlias(
        id=uuid.uuid4(),
        person_id=ancestor.id,
        alias_name="ರಾಮಯ್ಯ",
        alias_type="KANNADA_UNICODE",
        language="kn",
        normalized_phonetic_code="RMY",
        source="DEMO",
        is_demo=True
    )
    db.add_all([alias1, alias2])

    # 4. LandRecord (Survey No 45/1A in Palahalli)
    land_rec = LandRecord(
        id=uuid.uuid4(),
        location_id=demo_loc.id,
        survey_number="45",
        surnoc="*",
        hissa_number="1A",
        khata_number="102/A",
        tenure_type="Patta",
        total_area_acres=2,
        total_area_guntas=14.0,
        total_area_annas=0.0,
        land_classification="DRY",
        tax_assessment_amount=45.50,
        source="DEMO",
        source_ref_id="BHOOMI_DEMO_RTC_45_1A",
        record_type="RTC_FORM_16",
        is_demo=True
    )
    db.add(land_rec)

    # 5. Owner
    owner_entity = Owner(
        id=uuid.uuid4(),
        person_id=ancestor.id,
        raw_owner_name_en="Kengegowda Ramappa",
        raw_owner_name_kn="ಕೆಂಗೆಗೌಡ ರಾಮಪ್ಪ",
        father_or_husband_name="Late Kengegowda",
        source="DEMO",
        is_demo=True
    )
    db.add(owner_entity)

    # 6. OwnershipRecord (RTC Column 9 Holding)
    ownership_rec = OwnershipRecord(
        id=uuid.uuid4(),
        land_record_id=land_rec.id,
        owner_id=owner_entity.id,
        extent_acres=2,
        extent_guntas=14.0,
        share_fraction="Sole",
        holding_type="SOLE_POSSESSION",
        start_date=date(1974, 6, 1),
        is_current=True,
        acquisition_mode="INHERITANCE",
        source="DEMO",
        is_demo=True
    )
    db.add(ownership_rec)

    # 7. MutationRecord
    mutation_rec = MutationRecord(
        id=uuid.uuid4(),
        land_record_id=land_rec.id,
        mr_number="MR 14/1974-75",
        mutation_type="INHERITANCE",
        approval_status="APPROVED",
        order_number="RI/452/1974",
        order_date=date(1974, 5, 20),
        next_owner_id=owner_entity.id,
        description_text_kn="ಪಿತೃಾರ್ಜಿತ ಸ್ವತ್ತು ಖಾತೆ ಬದಲಾವಣೆ ಹುಕುಂ",
        description_text_en="Ancestral property mutation order following father's demise",
        source="DEMO",
        is_demo=True
    )
    db.add(mutation_rec)

    # 8. RegisteredTransaction
    transaction = RegisteredTransaction(
        id=uuid.uuid4(),
        land_record_id=land_rec.id,
        sro_code="SRO_SRIRANGAPATNA",
        sro_name="Sub Registrar Office Srirangapatna",
        document_number="4512/1974-75",
        book_number="1",
        registration_year=1974,
        registration_date=date(1974, 4, 15),
        deed_nature="PARTITION_DEED",
        consideration_value=15000.00,
        stamp_duty_paid=300.00,
        executant_parties=[{"name": "Kengegowda Family Trust", "role": "Executant"}],
        claimant_parties=[{"name": "Kengegowda Ramappa", "role": "Claimant"}],
        source="DEMO",
        source_ref_id="KAVERI_DEMO_DOC_4512",
        is_demo=True
    )
    db.add(transaction)

    # 9. EncumbranceRecord
    encumbrance = EncumbranceRecord(
        id=uuid.uuid4(),
        land_record_id=land_rec.id,
        registered_transaction_id=transaction.id,
        ec_number="EC_FORM15_1974_2024",
        ec_form_type="FORM_15_STATEMENT",
        period_from_date=date(1974, 1, 1),
        period_to_date=date(2024, 1, 1),
        encumbrance_description="Partition Deed registered under Doc No 4512/1974-75",
        is_cleared=True,
        source="DEMO",
        is_demo=True
    )
    db.add(encumbrance)

    # 10. Deed
    deed = Deed(
        id=uuid.uuid4(),
        registered_transaction_id=transaction.id,
        deed_title="Family Partition Deed",
        schedule_east_boundary="Survey No 46 Government Road",
        schedule_west_boundary="Survey No 44 Channel",
        schedule_north_boundary="Cart Track",
        schedule_south_boundary="Plot of Nanjegowda",
        schedule_measurements="East to West 300 ft, North to South 350 ft",
        recitals_text="Partition of ancestral agricultural land between brothers",
        source="DEMO",
        is_demo=True
    )
    db.add(deed)

    # 11. FamilyMember & 12. FamilyRelationship
    fm_ancestor = FamilyMember(
        id=uuid.uuid4(),
        person_id=ancestor.id,
        family_tree_id=uuid.uuid4(),
        member_name_en="Kengegowda Ramappa",
        member_name_kn="ಕೆಂಗೆಗೌಡ ರಾಮಪ್ಪ",
        generation_level=0,
        life_status="DECEASED",
        is_coparcener=True,
        source="DEMO",
        is_demo=True
    )
    fm_son = FamilyMember(
        id=uuid.uuid4(),
        family_tree_id=fm_ancestor.family_tree_id,
        member_name_en="R. Suresh Gowda",
        member_name_kn="ಆರ್. ಸುರೇಶ್ ಗೌಡ",
        generation_level=1,
        life_status="LIVING",
        is_coparcener=True,
        source="DEMO",
        is_demo=True
    )
    db.add_all([fm_ancestor, fm_son])

    rel = FamilyRelationship(
        id=uuid.uuid4(),
        from_member_id=fm_ancestor.id,
        to_member_id=fm_son.id,
        relationship_type="PARENT_OF",
        verification_source="NOTARIZED_AFFIDAVIT_DEMO",
        source="DEMO",
        is_demo=True
    )
    db.add(rel)

    # 13. SurveyRecord
    survey = SurveyRecord(
        id=uuid.uuid4(),
        location_id=demo_loc.id,
        survey_number="45",
        tippani_number="TP/45/1920",
        akarband_total_area_acres=10,
        akarband_total_area_guntas=0.0,
        kharab_a_area_guntas=8.0,
        kharab_b_area_guntas=0.0,
        net_assessable_area_guntas=392.0,
        mojini_application_no="MOJ_2023_4521",
        source="DEMO",
        is_demo=True
    )
    db.add(survey)

    # 14. Plot & 15. PlotGeometry
    plot = Plot(
        id=uuid.uuid4(),
        survey_record_id=survey.id,
        land_record_id=land_rec.id,
        plot_number_or_hissa="45/1A",
        plot_type="AGRICULTURAL_HISSA",
        calculated_area_sqm=9510.0,
        source="DEMO",
        is_demo=True
    )
    db.add(plot)

    geometry = PlotGeometry(
        id=uuid.uuid4(),
        plot_id=plot.id,
        bbox_min_lat=12.4211,
        bbox_min_long=76.6890,
        bbox_max_lat=12.4235,
        bbox_max_long=76.6920,
        centroid_lat=12.4223,
        centroid_long=76.6905,
        gis_source="DISHANK_DEMO",
        source="DEMO",
        is_demo=True
    )
    db.add(geometry)

    # 16. SourceDocument
    doc = SourceDocument(
        id=uuid.uuid4(),
        file_name="demo_rtc_form16_45_1A.pdf",
        file_type="PDF",
        mime_type="application/pdf",
        file_size_bytes=1048576,
        storage_path_or_url="/demo/artifacts/rtc_45_1A.pdf",
        extracted_ocr_text="Bhoomi RTC extract for Survey No 45/1A Palahalli village",
        source="DEMO",
        is_demo=True
    )
    db.add(doc)

    # 17. SearchSession
    session = SearchSession(
        id=uuid.uuid4(),
        session_name="Demo Trace: Ancestor Ramappa",
        search_parameters={
            "ancestor_name": "Kengegowda Ramappa",
            "district": "Mandya",
            "taluk": "Srirangapatna",
            "hobli": "K.Shettahalli",
            "village": "Palahalli",
            "survey_number": "45"
        },
        execution_status="COMPLETED",
        workflow_step="EVIDENCE_REPORT",
        logs=[{"step": "INTAKE", "status": "OK"}, {"step": "BHOOMI_RTC", "status": "OK"}],
        source="DEMO",
        is_demo=True
    )
    db.add(session)

    # 18. MatchResult
    match = MatchResult(
        id=uuid.uuid4(),
        search_session_id=session.id,
        person_id=ancestor.id,
        land_record_id=land_rec.id,
        registered_transaction_id=transaction.id,
        overall_confidence_score=92.50,
        name_match_score=95.00,
        location_match_score=100.00,
        lineage_match_score=85.00,
        match_status="CONFIRMED_MATCH",
        source="DEMO",
        is_demo=True
    )
    db.add(match)

    # 19. Evidence
    evidence1 = Evidence(
        id=uuid.uuid4(),
        match_result_id=match.id,
        source_document_id=doc.id,
        fact_statement="Bhoomi RTC #102/A lists Kengegowda Ramappa as sole owner of 2 Acres 14 Guntas in Sy No 45/1A",
        fact_category="REVENUE_OWNERSHIP",
        is_supporting=True,
        source="DEMO",
        is_demo=True
    )
    evidence2 = Evidence(
        id=uuid.uuid4(),
        match_result_id=match.id,
        source_document_id=doc.id,
        fact_statement="Registered Partition Deed No 4512/1974-75 confirms family plot allotment",
        fact_category="REGISTERED_TRANSACTION",
        is_supporting=True,
        source="DEMO",
        is_demo=True
    )
    db.add_all([evidence1, evidence2])

    # 20. ConfidenceAssessment
    confidence = ConfidenceAssessment(
        id=uuid.uuid4(),
        match_result_id=match.id,
        supporting_evidence_count=2,
        conflicting_evidence_count=0,
        summary_verdict="This record appears to match Kengegowda Ramappa based on available revenue entries and registered partition deeds.",
        statutory_disclaimer=(
            "IMPORTANT NOTICE: This system is a land-record discovery and research aid. "
            "It does NOT establish, confirm, or determine legal ownership. Official records "
            "and qualified legal/revenue authorities must be consulted for legal conclusions."
        ),
        verified_by_user=True,
        source="DEMO",
        is_demo=True
    )
    db.add(confidence)

    await db.flush()

    return {
        "status": "seeded",
        "is_demo": True,
        "entities_seeded": 20,
        "session_id": str(session.id),
        "ancestor_person_id": str(ancestor.id),
        "survey_number": land_rec.survey_number
    }
