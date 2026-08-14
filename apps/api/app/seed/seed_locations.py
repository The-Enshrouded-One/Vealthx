"""
Location Database Seeder
Populates official Karnataka revenue location hierarchy records from JSON dataset into PostgreSQL Location table.
"""

import json
import os
import uuid
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from apps.api.app.models.location import Location

DATA_FILE_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "data", "karnataka_locations.json")
)


async def seed_karnataka_locations(db: AsyncSession) -> List[Location]:
    """
    Seeds Karnataka revenue locations if not already present.
    """
    if not os.path.exists(DATA_FILE_PATH):
        raise FileNotFoundError(f"Location dataset not found at {DATA_FILE_PATH}")

    with open(DATA_FILE_PATH, "r", encoding="utf-8") as f:
        records_data: List[Dict[str, Any]] = json.load(f)

    inserted_locations: List[Location] = []

    for item in records_data:
        # Check if village_code already exists
        query = select(Location).where(Location.village_code == item["village_code"])
        result = await db.execute(query)
        existing = result.scalar_one_or_none()

        if not existing:
            loc = Location(
                id=uuid.uuid4(),
                district_code=item["district_code"],
                district_name_en=item["district_name_en"],
                district_name_kn=item.get("district_name_kn"),
                taluk_code=item["taluk_code"],
                taluk_name_en=item["taluk_name_en"],
                taluk_name_kn=item.get("taluk_name_kn"),
                hobli_code=item["hobli_code"],
                hobli_name_en=item["hobli_name_en"],
                hobli_name_kn=item.get("hobli_name_kn"),
                village_code=item["village_code"],
                village_name_en=item["village_name_en"],
                village_name_kn=item.get("village_name_kn"),
                gram_panchayat_code=item.get("gram_panchayat_code"),
                ward_number=item.get("ward_number"),
                source="BHOOMI_LGD_OFFICIAL",
                source_url="https://landrecords.karnataka.gov.in/",
                source_ref_id=item["village_code"],
                record_type="LOCATION",
                is_demo=False
            )
            db.add(loc)
            inserted_locations.append(loc)

    if inserted_locations:
        await db.commit()

    return inserted_locations
