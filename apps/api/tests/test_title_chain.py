"""
Test Suite for Title-Chain & Ownership History Reconstruction Engine
"""

import pytest
from datetime import date
from httpx import AsyncClient, ASGITransport
from apps.api.main import app
from apps.api.app.engine.title_chain import (
    TitleChainEngine,
    TimelineTransitionNode,
    TimelineParty,
)


def test_chronological_sorting():
    """
    Verify transition nodes are sorted in ascending chronological order by year/date.
    """
    nodes = [
        TimelineTransitionNode(year=2012, transaction_type="SALE_DEED", reference_doc="Doc 1042", source="KAVERI_2_0", description="Sale deed"),
        TimelineTransitionNode(year=1974, transaction_type="PARTITION_DEED", reference_doc="Doc 4512", source="KAVERI_2_0", description="Partition deed"),
        TimelineTransitionNode(year=1995, transaction_type="MORTGAGE", reference_doc="MR 10/1995", source="BHOOMI", description="Mortgage entry")
    ]

    graph = TitleChainEngine.reconstruct_timeline("Test Sy No 100", nodes)
    assert len(graph.nodes) == 3
    assert graph.nodes[0].year == 1974
    assert graph.nodes[1].year == 1995
    assert graph.nodes[2].year == 2012
    assert graph.start_year == 1974
    assert graph.end_year == 2012


def test_temporal_gap_detection():
    """
    Verify engine flags explicit TEMPORAL_GAP warnings for gaps > 5 years without inventing connections.
    """
    nodes = [
        TimelineTransitionNode(
            year=1974,
            transaction_type="PARTITION_DEED",
            previous_party=TimelineParty(name="Family Trust"),
            new_party=TimelineParty(name="Kengegowda Ramappa"),
            reference_doc="Doc 4512/1974",
            source="KAVERI_2_0",
            description="Partition"
        ),
        # 38-year gap between 1974 and 2012
        TimelineTransitionNode(
            year=2012,
            transaction_type="SALE_DEED",
            previous_party=TimelineParty(name="Kengegowda Ramappa"),
            new_party=TimelineParty(name="M. Nanjegowda"),
            reference_doc="Doc 1042/2012",
            source="KAVERI_2_0",
            description="Sale deed"
        )
    ]

    graph = TitleChainEngine.reconstruct_timeline("Sy No 45/1A", nodes)
    assert len(graph.anomalies) >= 1

    gap_anomaly = next((a for a in graph.anomalies if a.anomaly_type == "TEMPORAL_GAP"), None)
    assert gap_anomaly is not None
    assert "Ownership chain has a gap between 1974 and 2012" in gap_anomaly.message
    assert graph.completeness_score < 100.0


def test_unexplained_transition_detection():
    """
    Verify engine detects UNEXPLAINED_TRANSITION when a new seller does not match the previous owner.
    """
    nodes = [
        TimelineTransitionNode(
            year=2005,
            transaction_type="SALE_DEED",
            previous_party=TimelineParty(name="Owner A"),
            new_party=TimelineParty(name="Owner B"),
            reference_doc="Doc 100",
            source="KAVERI_2_0",
            description="Sale to Owner B"
        ),
        # In 2010, "Owner C" sells property without record of transfer from "Owner B"
        TimelineTransitionNode(
            year=2010,
            transaction_type="SALE_DEED",
            previous_party=TimelineParty(name="Unknown Owner C"),
            new_party=TimelineParty(name="Owner D"),
            reference_doc="Doc 200",
            source="KAVERI_2_0",
            description="Sale from Owner C to Owner D"
        )
    ]

    graph = TitleChainEngine.reconstruct_timeline("Sy No 88", nodes)
    unexplained = next((a for a in graph.anomalies if a.anomaly_type == "UNEXPLAINED_TRANSITION"), None)

    assert unexplained is not None
    assert unexplained.severity == "HIGH_RISK"
    assert "Unknown Owner C" in unexplained.message
    assert "Owner B" in unexplained.message


@pytest.mark.asyncio
async def test_timeline_api_routes(db_session):
    """
    Test FastAPI HTTP routes for timeline reconstruction and custom analysis.
    """
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # GET /reconstruct
        resp_r = await ac.get("/api/v1/timeline/reconstruct?survey_number=45&hissa_number=1A")
        assert resp_r.status_code == 200
        graph = resp_r.json()
        assert "nodes" in graph
        assert "anomalies" in graph
        assert "disclaimer" in graph
        assert "DOES NOT CONSTITUTE A LEGAL TITLE CERTIFICATE" in graph["disclaimer"]

        # POST /analyze
        resp_a = await ac.post("/api/v1/timeline/analyze", json={
            "property_identifier": "Sy No 10",
            "nodes": [
                {
                    "year": 1980,
                    "transaction_type": "INHERITANCE",
                    "reference_doc": "MR 05/1980",
                    "source": "BHOOMI",
                    "description": "Inheritance"
                },
                {
                    "year": 2020,
                    "transaction_type": "SALE_DEED",
                    "reference_doc": "Doc 500/2020",
                    "source": "KAVERI_2_0",
                    "description": "Sale deed"
                }
            ]
        })
        assert resp_a.status_code == 200
        anal_res = resp_a.json()
        assert len(anal_res["anomalies"]) >= 1
        assert "gap between 1980 and 2020" in anal_res["anomalies"][0]["message"]
