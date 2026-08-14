"""
Location Hierarchy Service
Handles cascading revenue administrative queries, search, and hierarchy validation across Karnataka.
Directly uses the comprehensive Karnataka revenue location dataset.
"""

import json
import os
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession

DATA_FILE_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "data", "karnataka_locations.json")
)


def _load_json_records() -> List[Dict[str, Any]]:
    if os.path.exists(DATA_FILE_PATH):
        try:
            with open(DATA_FILE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []


class LocationService:

    @staticmethod
    async def get_districts(db: Optional[AsyncSession] = None) -> List[Dict[str, Any]]:
        """
        Returns distinct districts in Karnataka with English and Kannada names.
        """
        records = _load_json_records()
        seen = set()
        districts = []
        for r in records:
            d_code = r["district_code"]
            if d_code not in seen:
                seen.add(d_code)
                districts.append({
                    "district_code": d_code,
                    "district_name_en": r["district_name_en"],
                    "district_name_kn": r.get("district_name_kn", r["district_name_en"])
                })
        return sorted(districts, key=lambda x: x["district_name_en"])

    @staticmethod
    async def get_taluks(db: Optional[AsyncSession], district_code: str) -> List[Dict[str, Any]]:
        """
        Returns cascading taluks under a specific district_code.
        """
        records = _load_json_records()
        seen = set()
        taluks = []
        for r in records:
            if str(r.get("district_code")) == str(district_code):
                t_code = r["taluk_code"]
                if t_code not in seen:
                    seen.add(t_code)
                    taluks.append({
                        "district_code": str(district_code),
                        "taluk_code": t_code,
                        "taluk_name_en": r["taluk_name_en"],
                        "taluk_name_kn": r.get("taluk_name_kn", r["taluk_name_en"])
                    })
        return sorted(taluks, key=lambda x: x["taluk_name_en"])

    @staticmethod
    async def get_hoblis(
        db: Optional[AsyncSession],
        taluk_code: str,
        district_code: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Returns cascading hoblis under a specific taluk_code.
        """
        records = _load_json_records()
        seen = set()
        hoblis = []
        for r in records:
            if str(r.get("taluk_code")) == str(taluk_code) and (not district_code or str(r.get("district_code")) == str(district_code)):
                h_code = r["hobli_code"]
                if h_code not in seen:
                    seen.add(h_code)
                    hoblis.append({
                        "district_code": r.get("district_code", ""),
                        "taluk_code": str(taluk_code),
                        "hobli_code": h_code,
                        "hobli_name_en": r["hobli_name_en"],
                        "hobli_name_kn": r.get("hobli_name_kn", r["hobli_name_en"])
                    })
        return sorted(hoblis, key=lambda x: x["hobli_name_en"])

    @staticmethod
    async def get_villages(
        db: Optional[AsyncSession],
        hobli_code: str,
        taluk_code: Optional[str] = None,
        district_code: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Returns cascading villages under a specific hobli_code.
        """
        records = _load_json_records()
        seen = set()
        villages = []
        for r in records:
            if str(r.get("hobli_code")) == str(hobli_code) and (not taluk_code or str(r.get("taluk_code")) == str(taluk_code)):
                v_code = r["village_code"]
                if v_code not in seen:
                    seen.add(v_code)
                    villages.append({
                        "district_code": r.get("district_code", ""),
                        "taluk_code": r.get("taluk_code", ""),
                        "hobli_code": str(hobli_code),
                        "village_code": v_code,
                        "village_name_en": r["village_name_en"],
                        "village_name_kn": r.get("village_name_kn", r["village_name_en"])
                    })
        return sorted(villages, key=lambda x: x["village_name_en"])

    @staticmethod
    async def get_village_hierarchy_info(db: Optional[AsyncSession], village_code: str) -> Optional[Dict[str, Any]]:
        """
        Retrieves full parent hierarchy for a given village_code.
        """
        records = _load_json_records()
        for r in records:
            if str(r.get("village_code")) == str(village_code):
                return r
        return None

    @staticmethod
    async def search_locations(db: Optional[AsyncSession], query_str: str) -> List[Dict[str, Any]]:
        """
        Search locations by English or Kannada Unicode name.
        """
        records = _load_json_records()
        q = query_str.lower()
        results = []
        for r in records:
            if (
                q in r.get("village_name_en", "").lower()
                or q in r.get("village_name_kn", "").lower()
                or q in r.get("taluk_name_en", "").lower()
                or q in r.get("district_name_en", "").lower()
            ):
                results.append(r)
        return results[:20]

    @staticmethod
    async def validate_hierarchy(
        db: Optional[AsyncSession],
        district_code: str,
        taluk_code: str,
        hobli_code: str,
        village_code: str
    ) -> Dict[str, Any]:
        """
        Validates location hierarchy.
        """
        records = _load_json_records()
        for r in records:
            if (
                str(r.get("district_code")) == str(district_code)
                and str(r.get("taluk_code")) == str(taluk_code)
                and str(r.get("hobli_code")) == str(hobli_code)
                and str(r.get("village_code")) == str(village_code)
            ):
                return {"valid": True, "location": r}
        return {"valid": False, "message": "Hierarchy not matched"}
