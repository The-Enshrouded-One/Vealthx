"""
Family Lineage & Heirship Context Engine
Constructs explicit lineage graph nodes (Ancestor -> Child -> Grandchild -> Claimant)
and correlates family members with land-record revenue/transaction events.

IMPORTANT MANDATE:
This engine provides documentary and contextual evidence.
IT DOES NOT AUTOMATICALLY CALCULATE LEGAL INHERITANCE SHARES OR GUARANTEE TITLE.
"""

import uuid
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from apps.api.app.connectors.nadakacheri.models import FamilyMemberNode


class LineageTreeNode(BaseModel):
    member_id: str = Field(...)
    person_id: Optional[str] = Field(default=None)
    member_name_en: str = Field(...)
    member_name_kn: Optional[str] = Field(default=None)
    generation_level: int = Field(default=0, description="0=Ancestor, 1=Child, 2=Grandchild")
    relationship_to_head: str = Field(...)
    life_status: str = Field(...)
    is_coparcener: bool = Field(default=False)
    children: List["LineageTreeNode"] = Field(default_factory=list)
    linked_land_events: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Land record events matching this person (e.g. RTC Col 9, Partition Deed, MR order)"
    )


class FamilyTreeGraph(BaseModel):
    family_tree_id: str = Field(...)
    head_of_family: Optional[LineageTreeNode] = Field(default=None)
    total_generations: int = Field(default=1)
    total_members: int = Field(default=0)
    source_type: str = Field(default="NADAKACHERI_GSC")
    statutory_disclaimer: str = Field(
        default=(
            "IMPORTANT NOTICE: Family relationship evidence is contextual and does not itself "
            "establish legal ownership or inheritance entitlement. Official revenue/registration "
            "records and legal counsel must be consulted for succession claims."
        )
    )


class FamilyTreeEngine:

    @staticmethod
    def build_hierarchical_tree(
        family_tree_id: str,
        members: List[FamilyMemberNode],
        relationships: List[Dict[str, Any]],
        land_events: Optional[List[Dict[str, Any]]] = None
    ) -> FamilyTreeGraph:
        """
        Builds a nested tree structure (Ancestor -> Children -> Grandchildren)
        and correlates family nodes with land-record ownership/mutation events.
        DOES NOT ASSUME LEGAL TITLE SOLELY BASED ON SURNAME.
        """
        if not members:
            return FamilyTreeGraph(
                family_tree_id=family_tree_id,
                total_generations=0,
                total_members=0
            )

        events_list = land_events or []
        node_map: Dict[str, LineageTreeNode] = {}

        # 1. Create LineageTreeNode for each member
        for m in members:
            # Find matching land events by exact or normalized name (NOT by surname alone!)
            matched_events = [
                e for e in events_list
                if m.member_name_en.lower() in e.get("party_name", "").lower()
            ]

            node_map[m.member_id] = LineageTreeNode(
                member_id=m.member_id,
                person_id=m.person_id,
                member_name_en=m.member_name_en,
                member_name_kn=m.member_name_kn,
                generation_level=m.generation_level,
                relationship_to_head=m.relationship_to_head,
                life_status=m.life_status,
                is_coparcener=m.is_coparcener,
                children=[],
                linked_land_events=matched_events
            )

        # 2. Build Parent-Child links from relationships
        head_node: Optional[LineageTreeNode] = None

        for rel in relationships:
            parent_id = rel.get("from_member_id")
            child_id = rel.get("to_member_id")
            rel_type = rel.get("relationship_type", "PARENT_OF")

            if rel_type in ("PARENT_OF", "FATHER_OF", "MOTHER_OF"):
                if parent_id in node_map and child_id in node_map:
                    node_map[parent_id].children.append(node_map[child_id])

        # 3. Find root ancestor node (generation_level == 0 or relationship_to_head == "HEAD")
        for m_id, n in node_map.items():
            if n.generation_level == 0 or n.relationship_to_head == "HEAD":
                head_node = n
                break

        if not head_node and node_map:
            head_node = list(node_map.values())[0]

        # Calculate max generation depth
        gen_levels = [m.generation_level for m in members]
        max_gen = max(gen_levels) + 1 if gen_levels else 1

        return FamilyTreeGraph(
            family_tree_id=family_tree_id,
            head_of_family=head_node,
            total_generations=max_gen,
            total_members=len(members)
        )
