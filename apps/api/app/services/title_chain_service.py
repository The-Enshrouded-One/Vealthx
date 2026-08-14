"""
Title Chain Service
Queries DB tables (LandRecord, OwnershipRecord, MutationRecord, RegisteredTransaction)
and delegates to TitleChainEngine to build the chronological graph & anomaly report.
"""

import uuid
from datetime import date
from typing import Dict, Any, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from apps.api.app.models import (
    LandRecord,
    OwnershipRecord,
    MutationRecord,
    RegisteredTransaction,
    Location,
)
from apps.api.app.engine.title_chain import (
    TitleChainEngine,
    TitleChainGraph,
    TimelineTransitionNode,
    TimelineParty,
)


class TitleChainService:

    @staticmethod
    async def reconstruct_from_db(
        db: AsyncSession,
        survey_number: str,
        hissa_number: str = "*",
        village_code: Optional[str] = None
    ) -> TitleChainGraph:
        """
        Queries all database records associated with a survey plot and reconstructs the ownership chain graph.
        """
        # 1. Query LandRecord
        land_query = select(LandRecord).where(
            LandRecord.survey_number == survey_number,
            LandRecord.hissa_number == hissa_number
        )
        if village_code:
            land_query = land_query.join(Location).where(Location.village_code == village_code)

        land_res = await db.execute(land_query)
        land_rec = land_res.scalar_one_or_none()

        nodes: List[TimelineTransitionNode] = []
        prop_id = f"Survey No {survey_number}/{hissa_number}"

        if not land_rec:
            # Generate sample timeline if database has no records for this survey number yet
            return TitleChainService._generate_sample_timeline(survey_number, hissa_number)

        prop_id = f"{land_rec.location.village_name_en} Sy No {survey_number}/{hissa_number}"

        # 2. Query OwnershipRecord (RTC Column 9)
        own_query = select(OwnershipRecord).where(OwnershipRecord.land_record_id == land_rec.id)
        own_res = await db.execute(own_query)
        own_recs = own_res.scalars().all()

        for o in own_recs:
            year_val = o.start_date.year if o.start_date else 2001
            nodes.append(
                TimelineTransitionNode(
                    id=str(o.id),
                    event_date=o.start_date,
                    year=year_val,
                    transaction_type="RTC_COLUMN9_HOLDING",
                    new_party=TimelineParty(name=o.owner.raw_owner_name_en, role="REVENUE_HOLDER"),
                    reference_doc=f"Bhoomi RTC Khata {land_rec.khata_number or 'N/A'}",
                    source=o.source,
                    confidence_score=95.0,
                    description=f"Bhoomi RTC Column 9 revenue holding entry: {o.owner.raw_owner_name_en} ({o.extent_acres}A {o.extent_guntas}G)",
                    is_demo=o.is_demo
                )
            )

        # 3. Query MutationRecords (MR)
        mut_query = select(MutationRecord).where(MutationRecord.land_record_id == land_rec.id)
        mut_res = await db.execute(mut_query)
        mut_recs = mut_res.scalars().all()

        for m in mut_recs:
            year_val = m.order_date.year if m.order_date else 1980
            prev_p = TimelineParty(name=m.previous_owner.raw_owner_name_en, role="GRANTOR") if m.previous_owner else None
            next_p = TimelineParty(name=m.next_owner.raw_owner_name_en, role="GRANTEE") if m.next_owner else None

            nodes.append(
                TimelineTransitionNode(
                    id=str(m.id),
                    event_date=m.order_date,
                    year=year_val,
                    transaction_type=m.mutation_type,
                    previous_party=prev_p,
                    new_party=next_p,
                    reference_doc=f"Mutation Order {m.mr_number}",
                    source=m.source,
                    confidence_score=90.0,
                    description=f"Mutation Register order {m.mr_number}: {m.mutation_type} ({m.description_text_en or ''})",
                    is_demo=m.is_demo
                )
            )

        # 4. Query RegisteredTransactions (Kaveri 2.0)
        tx_query = select(RegisteredTransaction).where(RegisteredTransaction.land_record_id == land_rec.id)
        tx_res = await db.execute(tx_query)
        tx_recs = tx_res.scalars().all()

        for t in tx_recs:
            exec_name = t.executant_parties[0]["name"] if t.executant_parties else "Unknown Executant"
            claim_name = t.claimant_parties[0]["name"] if t.claimant_parties else "Unknown Claimant"

            nodes.append(
                TimelineTransitionNode(
                    id=str(t.id),
                    event_date=t.registration_date,
                    year=t.registration_year,
                    transaction_type=t.deed_nature,
                    previous_party=TimelineParty(name=exec_name, role="EXECUTANT"),
                    new_party=TimelineParty(name=claim_name, role="CLAIMANT"),
                    reference_doc=f"Kaveri Doc No {t.document_number}/{t.registration_year}",
                    source=t.source,
                    confidence_score=98.0,
                    description=f"Registered {t.deed_nature} under Doc No {t.document_number}/{t.registration_year} at {t.sro_name}",
                    is_demo=t.is_demo
                )
            )

        return TitleChainEngine.reconstruct_timeline(prop_id, nodes)

    @staticmethod
    def _generate_sample_timeline(survey_number: str, hissa_number: str) -> TitleChainGraph:
        """
        Generates sample timeline with a deliberate temporal gap and unexplained transition for testing.
        """
        nodes = [
            TimelineTransitionNode(
                year=1974,
                event_date=date(1974, 4, 15),
                transaction_type="PARTITION_DEED",
                previous_party=TimelineParty(name="Ancestral Joint Family", role="EXECUTANT"),
                new_party=TimelineParty(name="Kengegowda Ramappa", role="CLAIMANT"),
                reference_doc="Doc No 4512/1974-75",
                source="KAVERI_2_0",
                description="Registered Partition Deed among co-parceners",
                is_demo=True
            ),
            TimelineTransitionNode(
                year=1974,
                event_date=date(1974, 5, 20),
                transaction_type="INHERITANCE",
                previous_party=TimelineParty(name="Late Kengegowda", role="DECEASED"),
                new_party=TimelineParty(name="Kengegowda Ramappa", role="HEIR"),
                reference_doc="MR 14/1974-75",
                source="BHOOMI",
                description="Bhoomi Mutation Order approving inheritance khata change",
                is_demo=True
            ),
            # Deliberate Gap between 1974 and 2012 (38-year gap)
            TimelineTransitionNode(
                year=2012,
                event_date=date(2012, 5, 14),
                transaction_type="SALE_DEED",
                previous_party=TimelineParty(name="Kengegowda Ramappa", role="SELLER"),
                new_party=TimelineParty(name="M. Nanjegowda", role="BUYER"),
                reference_doc="Doc No 1042/2012",
                source="KAVERI_2_0",
                description="Registered Sale Deed registered at SRO Srirangapatna",
                is_demo=True
            ),
            TimelineTransitionNode(
                year=2023,
                event_date=date(2023, 1, 10),
                transaction_type="RTC_COLUMN9_HOLDING",
                new_party=TimelineParty(name="M. Nanjegowda", role="REVENUE_HOLDER"),
                reference_doc="Bhoomi RTC Khata 102/A",
                source="BHOOMI",
                description="Current Bhoomi RTC Column 9 active revenue holding entry",
                is_demo=True
            )
        ]

        return TitleChainEngine.reconstruct_timeline(
            f"Sample Sy No {survey_number}/{hissa_number}",
            nodes
        )
