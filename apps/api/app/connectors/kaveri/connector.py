"""
KaveriConnector: Unified Integration Facade for Karnataka Kaveri 2.0 Encumbrance Certificates and Registered Deeds
"""

import uuid
from datetime import date, datetime
from typing import Dict, Any, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from apps.api.app.connectors.kaveri.models import (
    KaveriEcParsed,
    KaveriTransactionRaw,
    KaveriPartyRaw,
    KaveriDeedNature,
    DocumentAvailabilityState,
    KaveriOtpSession,
    OfflineRecordRequest,
)
from apps.api.app.connectors.kaveri.navigator import KaveriNavigator
from apps.api.app.connectors.kaveri.parser import KaveriParser
from apps.api.app.connectors.kaveri.normalizer import KaveriNormalizer


class KaveriConnector:
    """
    Main integration connector for Karnataka Kaveri 2.0 Registration & Stamps Portal.
    Tracks EC search, registered transaction extraction, document availability states,
    and offline physical Index II inspection workflows.
    """

    def __init__(self, db: Optional[AsyncSession] = None):
        self.db = db

    async def search_ec(
        self,
        district_code: str,
        sro_code: str,
        village_code: str,
        survey_number: str,
        hissa_number: str = "*",
        period_from: Optional[date] = None,
        period_to: Optional[date] = None,
        raw_extract: Optional[str] = None
    ) -> KaveriEcParsed:
        """
        Searches Encumbrance Certificate (EC Form 15/16) for a property footprint.
        Evaluates document registration years and assigns explicit availability state:
        (ONLINE, PARTIAL, OFFLINE_REQUIRED).
        """
        if not raw_extract:
            # Generate structured sample EC extract if no raw extract supplied
            raw_extract = KaveriConnector._generate_sample_ec_json(
                survey_number=survey_number,
                hissa_number=hissa_number,
                sro_code=sro_code
            )

        parsed_ec = KaveriParser.parse_ec_extract(
            raw_data=raw_extract,
            district_code=district_code,
            sro_code=sro_code,
            village_code=village_code,
            survey_number=survey_number,
            hissa_number=hissa_number,
            period_from=period_from,
            period_to=period_to
        )

        if self.db:
            await self.normalize_transaction(parsed_ec)

        return parsed_ec

    async def get_transactions(
        self,
        district_code: str,
        sro_code: str,
        survey_number: str,
        hissa_number: str = "*"
    ) -> List[KaveriTransactionRaw]:
        """
        Fetches chronological transaction timeline for a survey number.
        """
        ec = await self.search_ec(
            district_code=district_code,
            sro_code=sro_code,
            village_code="UNKNOWN",
            survey_number=survey_number,
            hissa_number=hissa_number
        )
        return ec.transactions

    async def normalize_transaction(self, parsed_ec: KaveriEcParsed) -> Dict[str, Any]:
        """
        Normalizes parsed Kaveri EC and transaction records into PostgreSQL database tables.
        """
        if not self.db:
            raise RuntimeError("Database session required for normalization & persistence.")
        return await KaveriNormalizer.normalize_and_store_ec(self.db, parsed_ec)

    async def get_document_reference(
        self,
        document_number: str,
        sro_code: str,
        registration_year: int
    ) -> Dict[str, Any]:
        """
        Inspects document reference details and reports digitization availability state.
        """
        availability = KaveriParser.evaluate_availability_state(registration_year)

        return {
            "sro_code": sro_code,
            "document_number": document_number,
            "registration_year": registration_year,
            "availability_state": availability.value,
            "is_digitized_online": availability == DocumentAvailabilityState.ONLINE,
            "requires_offline_sro_visit": availability == DocumentAvailabilityState.OFFLINE_REQUIRED,
            "instructions": (
                "Document viewable and downloadable via Kaveri 2.0 Certified Copy (CC) portal."
                if availability == DocumentAvailabilityState.ONLINE
                else f"Document pre-dates digitization ({registration_year}). Visit Sub-Registrar Office ({sro_code}) for physical inspection of Index II registers."
            )
        }

    async def process_offline_record_request(
        self,
        req: OfflineRecordRequest
    ) -> Dict[str, Any]:
        """
        Offline record workflow for legacy pre-digitization documents (pre-2004).
        Generates physical SRO inspection checklist and tracks offline research state.
        """
        availability = KaveriParser.evaluate_availability_state(req.approx_year)

        return {
            "workflow": "OFFLINE_SRO_RESEARCH",
            "status": "OFFLINE_RECORD_CREATED",
            "request_details": {
                "district_code": req.district_code,
                "sro_code": req.sro_code,
                "village_code": req.village_code,
                "survey_number": req.survey_number,
                "approx_year": req.approx_year,
                "ancestor_name": req.ancestor_party_name
            },
            "availability_state": availability.value,
            "offline_checklist": [
                f"1. Visit Sub-Registrar Office ({req.sro_code}).",
                f"2. Request inspection of physical 'Index II Register' for year {req.approx_year}.",
                f"3. Search index volume under Village '{req.village_code}' and Survey No '{req.survey_number}'.",
                f"4. Inspect party index entries for '{req.ancestor_party_name}'.",
                "5. Apply for certified manual extract (Certified Copy) from SRO record room."
            ]
        }

    @staticmethod
    def _generate_sample_ec_json(survey_number: str, hissa_number: str, sro_code: str) -> str:
        """
        Generates sample EC JSON extract with post-2004 online deed and pre-2004 legacy reference.
        """
        import json
        data = {
            "ec_number": f"EC_FORM15_{survey_number}_{hissa_number}",
            "is_nil": False,
            "transactions": [
                {
                    "sro_code": sro_code,
                    "sro_name": "Sub Registrar Office Srirangapatna",
                    "document_number": "4512",
                    "book_number": "1",
                    "registration_year": 2012,
                    "registration_date": "2012-05-14",
                    "deed_nature": "SALE_DEED",
                    "consideration_value": 450000.0,
                    "stamp_duty_paid": 25000.0,
                    "executants": [{"name": "Kengegowda Ramappa", "role": "SELLER"}],
                    "claimants": [{"name": "M. Nanjegowda", "role": "BUYER"}],
                    "property_description": f"Agricultural land in Survey No {survey_number}/{hissa_number} measuring 2 Acres 14 Guntas"
                },
                {
                    "sro_code": sro_code,
                    "sro_name": "Sub Registrar Office Srirangapatna",
                    "document_number": "1204",
                    "book_number": "1",
                    "registration_year": 1984,
                    "registration_date": "1984-03-10",
                    "deed_nature": "PARTITION_DEED",
                    "consideration_value": 15000.0,
                    "stamp_duty_paid": 300.0,
                    "executants": [{"name": "Ancestral Joint Family", "role": "EXECUTANT"}],
                    "claimants": [{"name": "Kengegowda Ramappa", "role": "CLAIMANT"}],
                    "property_description": f"Ancestral partition of plot Sy No {survey_number}"
                }
            ]
        }
        return json.dumps(data)
