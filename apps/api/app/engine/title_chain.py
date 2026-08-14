"""
Title-Chain & Ownership History Reconstruction Engine
Builds a deterministic chronological graph of ownership events, mutations, and registered transactions.
Detects missing links, un-mutated sales, name conflicts, date anomalies, and temporal gaps without silently repairing them.
"""

import uuid
from datetime import date, datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class TimelineParty(BaseModel):
    name: str = Field(..., description="Party Name (English or Kannada)")
    role: str = Field(default="PARTY", description="PREVIOUS_OWNER, NEW_OWNER, SELLER, BUYER, EXECUTANT, CLAIMANT, HEIR")
    person_id: Optional[str] = Field(default=None, description="Linked Person ID if resolved")


class TimelineTransitionNode(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_date: Optional[date] = Field(default=None, description="Official date of the transaction or order")
    year: int = Field(..., description="Year of the event e.g. 1984")
    transaction_type: str = Field(..., description="SALE, INHERITANCE, PARTITION, GIFT, MORTGAGE, RELEASE, RTC_COLUMN9_HOLDING")
    previous_party: Optional[TimelineParty] = Field(default=None, description="Grantor / Previous owner")
    new_party: Optional[TimelineParty] = Field(default=None, description="Grantee / New owner / Buyer")
    reference_doc: str = Field(..., description="Document No, MR No, or Khata No e.g. 'Doc No 4512/1984' or 'MR 14/1974'")
    source: str = Field(..., description="BHOOMI, KAVERI_2_0, NADAKACHERI, MANUAL_UPLOAD, DEMO")
    confidence_score: float = Field(default=90.0, description="Match confidence score (0.0 to 100.0)")
    description: str = Field(..., description="Human-readable event summary")
    is_demo: bool = Field(default=False, description="Flag indicating synthetic demo data")


class TimelineAnomalyType(str):
    MISSING_LINK = "MISSING_LINK"
    TEMPORAL_GAP = "TEMPORAL_GAP"
    CONFLICTING_DATES = "CONFLICTING_DATES"
    CONFLICTING_NAMES = "CONFLICTING_NAMES"
    SURVEY_NUMBER_CHANGE = "SURVEY_NUMBER_CHANGE"
    UNEXPLAINED_TRANSITION = "UNEXPLAINED_TRANSITION"
    DUPLICATE_TRANSACTION = "DUPLICATE_TRANSACTION"


class TimelineAnomaly(BaseModel):
    anomaly_type: str = Field(..., description="MISSING_LINK, TEMPORAL_GAP, CONFLICTING_DATES, CONFLICTING_NAMES, UNEXPLAINED_TRANSITION")
    severity: str = Field(default="WARNING", description="INFO, WARNING, HIGH_RISK")
    start_year: Optional[int] = Field(default=None)
    end_year: Optional[int] = Field(default=None)
    affected_nodes: List[str] = Field(default_factory=list, description="IDs of affected transition nodes")
    message: str = Field(..., description="Explicit gap or anomaly warning e.g. 'Ownership chain has a gap between 1987 and 1994.'")


class TitleChainGraph(BaseModel):
    property_identifier: str = Field(..., description="Survey Number / Village identifier e.g. 'Palahalli Sy No 45/1A'")
    start_year: Optional[int] = Field(default=None)
    end_year: Optional[int] = Field(default=None)
    nodes: List[TimelineTransitionNode] = Field(default_factory=list)
    anomalies: List[TimelineAnomaly] = Field(default_factory=list)
    completeness_score: float = Field(default=100.0, description="Timeline continuity score (0.0 to 100.0%)")
    disclaimer: str = Field(
        default=(
            "IMPORTANT NOTICE: This ownership chain timeline is reconstructed from available government revenue entries "
            "and registered transaction indices for discovery purposes. IT DOES NOT CONSTITUTE A LEGAL TITLE CERTIFICATE."
        )
    )


class TitleChainEngine:

    @staticmethod
    def reconstruct_timeline(
        property_identifier: str,
        transitions: List[TimelineTransitionNode]
    ) -> TitleChainGraph:
        """
        Takes raw unordered ownership transition nodes, sorts them chronologically,
        reconstructs the event graph, and detects anomalies/gaps without repairing them.
        """
        if not transitions:
            return TitleChainGraph(
                property_identifier=property_identifier,
                nodes=[],
                anomalies=[
                    TimelineAnomaly(
                        anomaly_type="MISSING_LINK",
                        severity="HIGH_RISK",
                        message="No ownership transitions or revenue records found for this property."
                    )
                ],
                completeness_score=0.0
            )

        # 1. Sort nodes chronologically by year / date
        sorted_nodes = sorted(
            transitions,
            key=lambda n: (n.year, n.event_date or date(n.year, 1, 1))
        )

        min_year = sorted_nodes[0].year
        max_year = sorted_nodes[-1].year

        anomalies: List[TimelineAnomaly] = []

        # 2. Detect Temporal Gaps (> 5 years between recorded events without mutation/deed)
        for i in range(len(sorted_nodes) - 1):
            curr_node = sorted_nodes[i]
            next_node = sorted_nodes[i + 1]
            year_diff = next_node.year - curr_node.year

            if year_diff > 5:
                gap_msg = f"Ownership chain has a gap between {curr_node.year} and {next_node.year} (no recorded mutation or registered deed)."
                anomalies.append(
                    TimelineAnomaly(
                        anomaly_type="TEMPORAL_GAP",
                        severity="WARNING",
                        start_year=curr_node.year,
                        end_year=next_node.year,
                        affected_nodes=[curr_node.id, next_node.id],
                        message=gap_msg
                    )
                )

            # 3. Detect Unexplained Ownership Transition (Party B -> Party C without matching previous_party)
            if curr_node.new_party and next_node.previous_party:
                curr_name = curr_node.new_party.name.lower().strip()
                next_prev_name = next_node.previous_party.name.lower().strip()

                # Basic name comparison check
                if curr_name not in next_prev_name and next_prev_name not in curr_name:
                    unexplained_msg = f"Unexplained ownership transition in {next_node.year}: New seller/grantor '{next_node.previous_party.name}' does not match previously recorded owner '{curr_node.new_party.name}'."
                    anomalies.append(
                        TimelineAnomaly(
                            anomaly_type="UNEXPLAINED_TRANSITION",
                            severity="HIGH_RISK",
                            start_year=next_node.year,
                            end_year=next_node.year,
                            affected_nodes=[curr_node.id, next_node.id],
                            message=unexplained_msg
                        )
                    )

            # 4. Detect Conflicting Dates (newer registration registered before older order date)
            if curr_node.event_date and next_node.event_date:
                if next_node.event_date < curr_node.event_date:
                    anomalies.append(
                        TimelineAnomaly(
                            anomaly_type="CONFLICTING_DATES",
                            severity="WARNING",
                            start_year=curr_node.year,
                            end_year=next_node.year,
                            affected_nodes=[curr_node.id, next_node.id],
                            message=f"Conflicting event dates: Document '{next_node.reference_doc}' ({next_node.event_date}) predates prior event '{curr_node.reference_doc}' ({curr_node.event_date})."
                        )
                    )

        # 5. Compute Completeness Score
        gap_penalty = len([a for a in anomalies if a.anomaly_type == "TEMPORAL_GAP"]) * 15.0
        risk_penalty = len([a for a in anomalies if a.anomaly_type in ("UNEXPLAINED_TRANSITION", "MISSING_LINK")]) * 25.0
        score = max(0.0, min(100.0, 100.0 - gap_penalty - risk_penalty))

        return TitleChainGraph(
            property_identifier=property_identifier,
            start_year=min_year,
            end_year=max_year,
            nodes=sorted_nodes,
            anomalies=anomalies,
            completeness_score=round(score, 1)
        )
