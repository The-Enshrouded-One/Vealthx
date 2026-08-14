"""
Test Suite for Family Lineage & Heirship Context Engine & Nadakacheri Connector
"""

import pytest
from httpx import AsyncClient, ASGITransport
from apps.api.main import app
from apps.api.app.connectors.nadakacheri import (
    NadakacheriConnector,
    NadakacheriGscRequest,
    FamilyMemberNode,
)
from apps.api.app.engine.family_tree import FamilyTreeEngine


@pytest.mark.asyncio
async def test_nadakacheri_gsc_verification():
    """
    Test Nadakacheri GSC attestation lookup returning Vamsha Vruksha nodes.
    """
    connector = NadakacheriConnector()
    req = NadakacheriGscRequest(gsc_application_number="GSC12345678")

    parsed_tree = await connector.verify_gsc_certificate(req)
    assert parsed_tree.gsc_number == "GSC12345678"
    assert parsed_tree.certificate_type == "VAMSHA_VRUKSHA"
    assert len(parsed_tree.members) == 3
    assert parsed_tree.members[0].member_name_en == "Kengegowda Ramappa"
    assert parsed_tree.members[0].generation_level == 0


def test_hierarchical_family_tree_building():
    """
    Test FamilyTreeEngine constructing Ancestor -> Child -> Grandchild lineage tree
    and correlating family members with land-record events.
    """
    members = [
        FamilyMemberNode(member_id="m1", member_name_en="Kengegowda Ramappa", generation_level=0, relationship_to_head="HEAD", life_status="DECEASED"),
        FamilyMemberNode(member_id="m2", member_name_en="R. Suresh Gowda", generation_level=1, relationship_to_head="SON", life_status="LIVING"),
        FamilyMemberNode(member_id="m3", member_name_en="S. Praveen Gowda", generation_level=2, relationship_to_head="GRANDSON", life_status="LIVING")
    ]
    relationships = [
        {"from_member_id": "m1", "to_member_id": "m2", "relationship_type": "PARENT_OF"},
        {"from_member_id": "m2", "to_member_id": "m3", "relationship_type": "PARENT_OF"}
    ]
    land_events = [
        {"party_name": "Kengegowda Ramappa", "event": "Partition Deed 1974"},
        {"party_name": "R. Suresh Gowda", "event": "Bhoomi RTC Khata 102"}
    ]

    graph = FamilyTreeEngine.build_hierarchical_tree(
        family_tree_id="tree_123",
        members=members,
        relationships=relationships,
        land_events=land_events
    )

    assert graph.total_generations == 3
    assert graph.total_members == 3
    assert graph.head_of_family is not None
    assert graph.head_of_family.member_name_en == "Kengegowda Ramappa"
    assert len(graph.head_of_family.children) == 1
    assert graph.head_of_family.children[0].member_name_en == "R. Suresh Gowda"
    assert len(graph.head_of_family.children[0].children) == 1
    assert graph.head_of_family.children[0].children[0].member_name_en == "S. Praveen Gowda"

    # Mandatory Legal Disclaimer Check
    assert "does not itself establish legal ownership" in graph.statutory_disclaimer


@pytest.mark.asyncio
async def test_family_api_routes(db_session):
    """
    Test FastAPI HTTP routes for Nadakacheri GSC verification, tree building, and manual affidavit upload.
    """
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # POST /nadakacheri/verify
        resp_v = await ac.post("/api/v1/family/nadakacheri/verify", json={
            "gsc_application_number": "GSC87654321"
        })
        assert resp_v.status_code == 200
        assert resp_v.json()["gsc_number"] == "GSC87654321"

        # POST /tree/build
        resp_b = await ac.post("/api/v1/family/tree/build", json={
            "family_tree_id": "tree_abc",
            "members": [
                {"member_id": "n1", "member_name_en": "Ancestor A", "generation_level": 0, "relationship_to_head": "HEAD", "life_status": "DECEASED"},
                {"member_id": "n2", "member_name_en": "Child B", "generation_level": 1, "relationship_to_head": "SON", "life_status": "LIVING"}
            ],
            "relationships": [
                {"from_member_id": "n1", "to_member_id": "n2", "relationship_type": "PARENT_OF"}
            ]
        })
        assert resp_b.status_code == 200
        res_tree = resp_b.json()
        assert res_tree["total_members"] == 2
        assert "does not itself establish legal ownership" in res_tree["statutory_disclaimer"]

        # POST /upload-affidavit
        resp_aff = await ac.post("/api/v1/family/upload-affidavit", json={
            "head_of_family_name": "Late Ancestor A",
            "members_data": [
                {"member_name": "Son B", "relationship_to_head": "SON", "generation_level": 1}
            ]
        })
        assert resp_aff.status_code == 200
        assert resp_aff.json()["certificate_type"] == "NOTARIZED_AFFIDAVIT"
