"""
Kaveri 2.0 Normalizer
Maps parsed Encumbrance Certificates and registered transactions into PostgreSQL database entities.
"""

import uuid
from typing import Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from apps.api.app.models import (
    LandRecord,
    RegisteredTransaction,
    EncumbranceRecord,
    Deed,
)
from apps.api.app.connectors.kaveri.models import KaveriEcParsed, KaveriTransactionRaw


class KaveriNormalizer:

    @staticmethod
    async def normalize_and_store_ec(
        db: AsyncSession,
        parsed_ec: KaveriEcParsed
    ) -> Dict[str, Any]:
        """
        Normalizes parsed Kaveri Encumbrance Certificate and transaction records into PostgreSQL tables.
        """
        # 1. Find target LandRecord if available
        land_query = select(LandRecord).where(
            LandRecord.survey_number == parsed_ec.survey_number,
            LandRecord.hissa_number == parsed_ec.hissa_number
        )
        land_res = await db.execute(land_query)
        land_rec = land_res.scalar_one_or_none()
        land_id = land_rec.id if land_rec else None

        created_txs: List[RegisteredTransaction] = []
        created_deeds: List[Deed] = []
        created_ecs: List[EncumbranceRecord] = []

        for tx_raw in parsed_ec.transactions:
            # Map Executants & Claimants
            exec_list = [{"name": p.name, "role": p.role} for p in tx_raw.executants]
            claim_list = [{"name": p.name, "role": p.role} for p in tx_raw.claimants]

            tx_entity = RegisteredTransaction(
                id=uuid.uuid4(),
                land_record_id=land_id,
                sro_code=tx_raw.sro_code,
                sro_name=tx_raw.sro_name,
                document_number=tx_raw.document_number,
                book_number=tx_raw.book_number,
                registration_year=tx_raw.registration_year,
                registration_date=tx_raw.registration_date,
                deed_nature=tx_raw.deed_nature.value,
                consideration_value=tx_raw.consideration_value,
                stamp_duty_paid=tx_raw.stamp_duty_paid,
                executant_parties=exec_list,
                claimant_parties=claim_list,
                source="KAVERI_2_0",
                source_url=parsed_ec.source_url,
                source_ref_id=f"KAVERI_{tx_raw.sro_code}_{tx_raw.document_number}_{tx_raw.registration_year}",
                record_type="REGISTERED_DEED",
                raw_metadata={"availability_state": tx_raw.availability_state.value},
                is_demo=parsed_ec.is_demo
            )
            db.add(tx_entity)
            await db.flush()
            created_txs.append(tx_entity)

            # Create Deed detailing schedule boundaries
            deed_entity = Deed(
                id=uuid.uuid4(),
                registered_transaction_id=tx_entity.id,
                deed_title=f"{tx_raw.deed_nature.value} - Doc No {tx_raw.document_number}",
                recitals_text=tx_raw.property_description or "Registered instrument recital",
                source="KAVERI_2_0",
                source_url=parsed_ec.source_url,
                record_type="DEED_DOCUMENT",
                is_demo=parsed_ec.is_demo
            )
            db.add(deed_entity)
            created_deeds.append(deed_entity)

            # Create EncumbranceRecord if land_id available
            if land_id:
                ec_rec = EncumbranceRecord(
                    id=uuid.uuid4(),
                    land_record_id=land_id,
                    registered_transaction_id=tx_entity.id,
                    ec_number=parsed_ec.ec_number,
                    ec_form_type=parsed_ec.ec_form_type,
                    period_from_date=parsed_ec.period_from,
                    period_to_date=parsed_ec.period_to,
                    encumbrance_description=f"{tx_raw.deed_nature.value} Doc No {tx_raw.document_number}/{tx_raw.registration_year}",
                    is_cleared=parsed_ec.is_cleared,
                    source="KAVERI_2_0",
                    source_url=parsed_ec.source_url,
                    source_ref_id=parsed_ec.ec_number,
                    record_type="ENCUMBRANCE_CERT",
                    is_demo=parsed_ec.is_demo
                )
                db.add(ec_rec)
                created_ecs.append(ec_rec)

        await db.commit()

        return {
            "ec_number": parsed_ec.ec_number,
            "transactions_created": len(created_txs),
            "deeds_created": len(created_deeds),
            "encumbrances_created": len(created_ecs),
            "availability_state": parsed_ec.availability_state.value,
            "is_demo": parsed_ec.is_demo
        }
