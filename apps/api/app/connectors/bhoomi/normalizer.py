"""
Bhoomi Data Normalizer
Maps parsed Bhoomi RTC and Mutation data into SQLAlchemy database entities.
"""

import uuid
from typing import Dict, Any, Tuple, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from apps.api.app.models import (
    Location,
    LandRecord,
    Owner,
    OwnershipRecord,
    MutationRecord,
)
from apps.api.app.connectors.bhoomi.models import BhoomiRtcParsed


class BhoomiNormalizer:

    @staticmethod
    async def normalize_and_store(
        db: AsyncSession,
        parsed_rtc: BhoomiRtcParsed
    ) -> Dict[str, Any]:
        """
        Normalizes a parsed Bhoomi RTC object and stores it into the PostgreSQL database,
        preserving complete provenance.
        """
        # 1. Resolve Location ID
        loc_query = select(Location).where(
            Location.village_code == parsed_rtc.location.village_code
        )
        loc_res = await db.execute(loc_query)
        location = loc_res.scalar_one_or_none()

        if not location:
            # Fallback create location if missing
            location = Location(
                id=uuid.uuid4(),
                district_code=parsed_rtc.location.district_code,
                district_name_en="Unknown District",
                taluk_code=parsed_rtc.location.taluk_code,
                taluk_name_en="Unknown Taluk",
                hobli_code=parsed_rtc.location.hobli_code,
                hobli_name_en="Unknown Hobli",
                village_code=parsed_rtc.location.village_code,
                village_name_en="Unknown Village",
                source="BHOOMI",
                is_demo=parsed_rtc.is_demo
            )
            db.add(location)
            await db.flush()

        # 2. Find or Create LandRecord
        land_query = select(LandRecord).where(
            LandRecord.location_id == location.id,
            LandRecord.survey_number == parsed_rtc.survey.survey_number,
            LandRecord.hissa_number == parsed_rtc.survey.hissa_number
        )
        land_res = await db.execute(land_query)
        land_rec = land_res.scalar_one_or_none()

        if not land_rec:
            land_rec = LandRecord(
                id=uuid.uuid4(),
                location_id=location.id,
                survey_number=parsed_rtc.survey.survey_number,
                surnoc=parsed_rtc.survey.surnoc,
                hissa_number=parsed_rtc.survey.hissa_number,
                khata_number=parsed_rtc.khata_number,
                tenure_type=parsed_rtc.tenure_type,
                total_area_acres=parsed_rtc.total_acres,
                total_area_guntas=parsed_rtc.total_guntas,
                total_area_annas=parsed_rtc.total_annas,
                land_classification=parsed_rtc.land_classification,
                tax_assessment_amount=parsed_rtc.tax_amount,
                source="BHOOMI",
                source_url=parsed_rtc.source_url,
                source_ref_id=f"BHOOMI_{parsed_rtc.location.village_code}_{parsed_rtc.survey.survey_number}_{parsed_rtc.survey.hissa_number}",
                record_type="RTC_FORM_16",
                raw_metadata={"khata_no": parsed_rtc.khata_number, "liabilities": parsed_rtc.liabilities_col11},
                is_demo=parsed_rtc.is_demo
            )
            db.add(land_rec)
            await db.flush()

        # 3. Create Owners & OwnershipRecords (Column 9)
        created_owners: List[Owner] = []
        created_ownership_recs: List[OwnershipRecord] = []

        for owner_raw in parsed_rtc.owners_col9:
            # Find existing or create Owner
            owner_entity = Owner(
                id=uuid.uuid4(),
                raw_owner_name_kn=owner_raw.raw_name_kn,
                raw_owner_name_en=owner_raw.raw_name_en or owner_raw.raw_name_kn,
                father_or_husband_name=owner_raw.father_husband_name,
                source="BHOOMI",
                source_url=parsed_rtc.source_url,
                record_type="OWNER_ENTRY",
                is_demo=parsed_rtc.is_demo
            )
            db.add(owner_entity)
            await db.flush()
            created_owners.append(owner_entity)

            ownership_rec = OwnershipRecord(
                id=uuid.uuid4(),
                land_record_id=land_rec.id,
                owner_id=owner_entity.id,
                extent_acres=owner_raw.extent_acres or parsed_rtc.total_acres,
                extent_guntas=owner_raw.extent_guntas or parsed_rtc.total_guntas,
                share_fraction=owner_raw.share_fraction or "Joint",
                holding_type="JOINT_POSSESSION" if len(parsed_rtc.owners_col9) > 1 else "SOLE_POSSESSION",
                is_current=True,
                acquisition_mode=owner_raw.acquisition_mode or "INHERITANCE",
                source="BHOOMI",
                source_url=parsed_rtc.source_url,
                record_type="RTC_COLUMN_9",
                is_demo=parsed_rtc.is_demo
            )
            db.add(ownership_rec)
            created_ownership_recs.append(ownership_rec)

        # 4. Create MutationRecords
        created_mutations: List[MutationRecord] = []
        for m_raw in parsed_rtc.mutations:
            mut_rec = MutationRecord(
                id=uuid.uuid4(),
                land_record_id=land_rec.id,
                mr_number=m_raw.mr_number,
                mutation_type=m_raw.mutation_type,
                approval_status=m_raw.approval_status,
                order_number=m_raw.order_number,
                order_date=m_raw.order_date,
                description_text_kn=m_raw.description_kn,
                description_text_en=m_raw.description_en or m_raw.description_kn,
                source="BHOOMI",
                source_url=parsed_rtc.source_url,
                source_ref_id=m_raw.mr_number,
                record_type="MUTATION_REGISTER",
                is_demo=parsed_rtc.is_demo
            )
            db.add(mut_rec)
            created_mutations.append(mut_rec)

        await db.commit()

        return {
            "land_record_id": str(land_rec.id),
            "owners_created": len(created_owners),
            "ownership_records_created": len(created_ownership_recs),
            "mutations_created": len(created_mutations),
            "is_demo": parsed_rtc.is_demo
        }
