"""Initial PostGIS 20-entity schema migration

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-08-14

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import geoalchemy2

revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Ensure PostGIS extension exists
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis;")

    # 1. locations
    op.create_table(
        'locations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('district_code', sa.String(20), nullable=False, index=True),
        sa.Column('district_name_en', sa.String(100), nullable=False),
        sa.Column('district_name_kn', sa.String(100), nullable=True),
        sa.Column('taluk_code', sa.String(20), nullable=False, index=True),
        sa.Column('taluk_name_en', sa.String(100), nullable=False),
        sa.Column('taluk_name_kn', sa.String(100), nullable=True),
        sa.Column('hobli_code', sa.String(20), nullable=False, index=True),
        sa.Column('hobli_name_en', sa.String(100), nullable=False),
        sa.Column('hobli_name_kn', sa.String(100), nullable=True),
        sa.Column('village_code', sa.String(20), nullable=False, unique=True, index=True),
        sa.Column('village_name_en', sa.String(100), nullable=False),
        sa.Column('village_name_kn', sa.String(100), nullable=True),
        sa.Column('gram_panchayat_code', sa.String(30), nullable=True),
        sa.Column('ward_number', sa.String(30), nullable=True),
        sa.Column('source', sa.String(100), nullable=False, server_default='UNKNOWN'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True, index=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='LOCATION'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 2. persons
    op.create_table(
        'persons',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('primary_name_en', sa.String(255), nullable=False, index=True),
        sa.Column('primary_name_kn', sa.String(255), nullable=True, index=True),
        sa.Column('father_or_husband_name', sa.String(255), nullable=True),
        sa.Column('gender', sa.String(10), nullable=True),
        sa.Column('approx_birth_year', sa.Integer(), nullable=True),
        sa.Column('approx_death_year', sa.Integer(), nullable=True),
        sa.Column('is_deceased', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('source', sa.String(100), nullable=False, server_default='USER_INPUT'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True, index=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='PERSON'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 3. person_aliases
    op.create_table(
        'person_aliases',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('person_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('persons.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('alias_name', sa.String(255), nullable=False, index=True),
        sa.Column('alias_type', sa.String(50), nullable=False, server_default='TRANSLITERATION'),
        sa.Column('language', sa.String(10), nullable=False, server_default='en'),
        sa.Column('normalized_phonetic_code', sa.String(100), nullable=True, index=True),
        sa.Column('source', sa.String(100), nullable=False, server_default='SYSTEM'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='PERSON_ALIAS'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 4. land_records
    op.create_table(
        'land_records',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('location_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('locations.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('survey_number', sa.String(20), nullable=False, index=True),
        sa.Column('surnoc', sa.String(10), nullable=False, server_default='*'),
        sa.Column('hissa_number', sa.String(20), nullable=False, server_default='*', index=True),
        sa.Column('khata_number', sa.String(50), nullable=True, index=True),
        sa.Column('tenure_type', sa.String(100), nullable=True),
        sa.Column('total_area_acres', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_area_guntas', sa.Numeric(5, 2), nullable=False, server_default='0.0'),
        sa.Column('total_area_annas', sa.Numeric(5, 2), nullable=False, server_default='0.0'),
        sa.Column('land_classification', sa.String(50), nullable=False, server_default='DRY'),
        sa.Column('tax_assessment_amount', sa.Numeric(10, 2), nullable=False, server_default='0.0'),
        sa.Column('source', sa.String(100), nullable=False, server_default='BHOOMI'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True, index=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='RTC_FORM_16'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 5. owners
    op.create_table(
        'owners',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('person_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('persons.id', ondelete='SET NULL'), nullable=True, index=True),
        sa.Column('raw_owner_name_en', sa.String(255), nullable=False, index=True),
        sa.Column('raw_owner_name_kn', sa.String(255), nullable=True, index=True),
        sa.Column('father_or_husband_name', sa.String(255), nullable=True),
        sa.Column('source', sa.String(100), nullable=False, server_default='BHOOMI'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='OWNER_ENTRY'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 6. ownership_records (RTC Column 9 Holding)
    op.create_table(
        'ownership_records',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('land_record_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('land_records.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('owner_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('owners.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('extent_acres', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('extent_guntas', sa.Numeric(5, 2), nullable=False, server_default='0.0'),
        sa.Column('share_fraction', sa.String(50), nullable=True),
        sa.Column('holding_type', sa.String(50), nullable=False, server_default='SOLE_POSSESSION'),
        sa.Column('start_date', sa.Date(), nullable=True),
        sa.Column('end_date', sa.Date(), nullable=True),
        sa.Column('is_current', sa.Boolean(), nullable=False, server_default='true', index=True),
        sa.Column('acquisition_mode', sa.String(100), nullable=True),
        sa.Column('source', sa.String(100), nullable=False, server_default='BHOOMI'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='RTC_COLUMN_9'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 7. mutation_records
    op.create_table(
        'mutation_records',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('land_record_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('land_records.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('mr_number', sa.String(100), nullable=False, index=True),
        sa.Column('mutation_type', sa.String(100), nullable=False),
        sa.Column('approval_status', sa.String(50), nullable=False, server_default='APPROVED'),
        sa.Column('order_number', sa.String(100), nullable=True),
        sa.Column('order_date', sa.Date(), nullable=True),
        sa.Column('previous_owner_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('owners.id', ondelete='SET NULL'), nullable=True, index=True),
        sa.Column('next_owner_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('owners.id', ondelete='SET NULL'), nullable=True, index=True),
        sa.Column('description_text_kn', sa.Text(), nullable=True),
        sa.Column('description_text_en', sa.Text(), nullable=True),
        sa.Column('source', sa.String(100), nullable=False, server_default='BHOOMI'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True, index=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='MUTATION_REGISTER'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 8. registered_transactions
    op.create_table(
        'registered_transactions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('land_record_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('land_records.id', ondelete='SET NULL'), nullable=True, index=True),
        sa.Column('sro_code', sa.String(20), nullable=False, index=True),
        sa.Column('sro_name', sa.String(100), nullable=False),
        sa.Column('document_number', sa.String(50), nullable=False, index=True),
        sa.Column('book_number', sa.String(10), nullable=False, server_default='1'),
        sa.Column('registration_year', sa.Integer(), nullable=False, index=True),
        sa.Column('registration_date', sa.Date(), nullable=True),
        sa.Column('deed_nature', sa.String(100), nullable=False),
        sa.Column('consideration_value', sa.Numeric(15, 2), nullable=False, server_default='0.0'),
        sa.Column('stamp_duty_paid', sa.Numeric(15, 2), nullable=False, server_default='0.0'),
        sa.Column('executant_parties', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('claimant_parties', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('source', sa.String(100), nullable=False, server_default='KAVERI_2_0'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True, index=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='REGISTERED_DEED'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 9. encumbrance_records
    op.create_table(
        'encumbrance_records',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('land_record_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('land_records.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('registered_transaction_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('registered_transactions.id', ondelete='SET NULL'), nullable=True, index=True),
        sa.Column('ec_number', sa.String(100), nullable=False, index=True),
        sa.Column('ec_form_type', sa.String(50), nullable=False, server_default='FORM_15_STATEMENT'),
        sa.Column('period_from_date', sa.Date(), nullable=True),
        sa.Column('period_to_date', sa.Date(), nullable=True),
        sa.Column('encumbrance_description', sa.Text(), nullable=True),
        sa.Column('is_cleared', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('source', sa.String(100), nullable=False, server_default='KAVERI_2_0'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True, index=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='ENCUMBRANCE_CERT'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 10. deeds
    op.create_table(
        'deeds',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('registered_transaction_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('registered_transactions.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('deed_title', sa.String(255), nullable=False),
        sa.Column('schedule_east_boundary', sa.String(255), nullable=True),
        sa.Column('schedule_west_boundary', sa.String(255), nullable=True),
        sa.Column('schedule_north_boundary', sa.String(255), nullable=True),
        sa.Column('schedule_south_boundary', sa.String(255), nullable=True),
        sa.Column('schedule_measurements', sa.String(255), nullable=True),
        sa.Column('recitals_text', sa.Text(), nullable=True),
        sa.Column('scanned_file_url', sa.String(500), nullable=True),
        sa.Column('source', sa.String(100), nullable=False, server_default='KAVERI_2_0'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='DEED_DOCUMENT'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 11. family_members
    op.create_table(
        'family_members',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('person_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('persons.id', ondelete='SET NULL'), nullable=True, index=True),
        sa.Column('family_tree_id', postgresql.UUID(as_uuid=True), nullable=False, index=True),
        sa.Column('member_name_en', sa.String(255), nullable=False),
        sa.Column('member_name_kn', sa.String(255), nullable=True),
        sa.Column('generation_level', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('life_status', sa.String(20), nullable=False, server_default='UNKNOWN'),
        sa.Column('is_coparcener', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('source', sa.String(100), nullable=False, server_default='NADAKACHERI'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='FAMILY_TREE_NODE'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 12. family_relationships
    op.create_table(
        'family_relationships',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('from_member_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('family_members.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('to_member_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('family_members.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('relationship_type', sa.String(50), nullable=False),
        sa.Column('verification_source', sa.String(100), nullable=True),
        sa.Column('source', sa.String(100), nullable=False, server_default='NADAKACHERI'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='FAMILY_RELATIONSHIP'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 13. survey_records
    op.create_table(
        'survey_records',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('location_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('locations.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('survey_number', sa.String(20), nullable=False, index=True),
        sa.Column('tippani_number', sa.String(50), nullable=True),
        sa.Column('akarband_total_area_acres', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('akarband_total_area_guntas', sa.Numeric(5, 2), nullable=False, server_default='0.0'),
        sa.Column('kharab_a_area_guntas', sa.Numeric(5, 2), nullable=False, server_default='0.0'),
        sa.Column('kharab_b_area_guntas', sa.Numeric(5, 2), nullable=False, server_default='0.0'),
        sa.Column('net_assessable_area_guntas', sa.Numeric(5, 2), nullable=False, server_default='0.0'),
        sa.Column('mojini_application_no', sa.String(100), nullable=True),
        sa.Column('source', sa.String(100), nullable=False, server_default='MOJINI'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='SURVEY_RECORD'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 14. plots
    op.create_table(
        'plots',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('survey_record_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('survey_records.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('land_record_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('land_records.id', ondelete='SET NULL'), nullable=True, index=True),
        sa.Column('plot_number_or_hissa', sa.String(50), nullable=False, index=True),
        sa.Column('plot_type', sa.String(50), nullable=False, server_default='AGRICULTURAL_HISSA'),
        sa.Column('calculated_area_sqm', sa.Numeric(15, 2), nullable=False, server_default='0.0'),
        sa.Column('source', sa.String(100), nullable=False, server_default='MOJINI'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='PLOT_UNIT'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 15. plot_geometries (PostGIS Spatial)
    op.create_table(
        'plot_geometries',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('plot_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('plots.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('geometry', geoalchemy2.Geometry(geometry_type='MULTIPOLYGON', srid=4326), nullable=True),
        sa.Column('bbox_min_lat', sa.Numeric(10, 6), nullable=True),
        sa.Column('bbox_min_long', sa.Numeric(10, 6), nullable=True),
        sa.Column('bbox_max_lat', sa.Numeric(10, 6), nullable=True),
        sa.Column('bbox_max_long', sa.Numeric(10, 6), nullable=True),
        sa.Column('centroid_lat', sa.Numeric(10, 6), nullable=True),
        sa.Column('centroid_long', sa.Numeric(10, 6), nullable=True),
        sa.Column('gis_source', sa.String(50), nullable=False, server_default='DISHANK'),
        sa.Column('source', sa.String(100), nullable=False, server_default='DISHANK'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='PLOT_GEOMETRY'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 16. source_documents
    op.create_table(
        'source_documents',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('file_name', sa.String(255), nullable=False),
        sa.Column('file_type', sa.String(50), nullable=False, server_default='PDF'),
        sa.Column('mime_type', sa.String(100), nullable=True),
        sa.Column('file_size_bytes', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('storage_path_or_url', sa.String(500), nullable=False),
        sa.Column('extracted_ocr_text', sa.Text(), nullable=True),
        sa.Column('source', sa.String(100), nullable=False, server_default='SYSTEM'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='SOURCE_DOCUMENT'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 17. search_sessions
    op.create_table(
        'search_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_name', sa.String(255), nullable=False),
        sa.Column('user_id', sa.String(100), nullable=True),
        sa.Column('search_parameters', postgresql.JSON(astext_type=sa.Text()), nullable=False),
        sa.Column('execution_status', sa.String(50), nullable=False, server_default='INITIATED'),
        sa.Column('workflow_step', sa.String(50), nullable=False, server_default='PERSON_LOCATION'),
        sa.Column('logs', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('source', sa.String(100), nullable=False, server_default='USER_SESSION'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='SEARCH_SESSION'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 18. match_results
    op.create_table(
        'match_results',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('search_session_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('search_sessions.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('person_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('persons.id', ondelete='SET NULL'), nullable=True, index=True),
        sa.Column('land_record_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('land_records.id', ondelete='SET NULL'), nullable=True, index=True),
        sa.Column('registered_transaction_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('registered_transactions.id', ondelete='SET NULL'), nullable=True, index=True),
        sa.Column('overall_confidence_score', sa.Numeric(5, 2), nullable=False, server_default='0.0'),
        sa.Column('name_match_score', sa.Numeric(5, 2), nullable=False, server_default='0.0'),
        sa.Column('location_match_score', sa.Numeric(5, 2), nullable=False, server_default='0.0'),
        sa.Column('lineage_match_score', sa.Numeric(5, 2), nullable=False, server_default='0.0'),
        sa.Column('match_status', sa.String(50), nullable=False, server_default='POSSIBLE_MATCH'),
        sa.Column('source', sa.String(100), nullable=False, server_default='MATCHING_ENGINE'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='MATCH_RESULT'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 19. evidences
    op.create_table(
        'evidences',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('match_result_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('match_results.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('source_document_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('source_documents.id', ondelete='SET NULL'), nullable=True, index=True),
        sa.Column('fact_statement', sa.Text(), nullable=False),
        sa.Column('fact_category', sa.String(50), nullable=False),
        sa.Column('is_supporting', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('source', sa.String(100), nullable=False, server_default='EVIDENCE_ENGINE'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='EVIDENCE_FACT'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )

    # 20. confidence_assessments
    op.create_table(
        'confidence_assessments',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('match_result_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('match_results.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('supporting_evidence_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('conflicting_evidence_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('summary_verdict', sa.Text(), nullable=False),
        sa.Column('statutory_disclaimer', sa.Text(), nullable=False),
        sa.Column('verified_by_user', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('source', sa.String(100), nullable=False, server_default='EVIDENCE_ENGINE'),
        sa.Column('source_url', sa.String(500), nullable=True),
        sa.Column('source_ref_id', sa.String(150), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('document_date', sa.Date(), nullable=True),
        sa.Column('record_type', sa.String(100), nullable=False, server_default='CONFIDENCE_ASSESSMENT'),
        sa.Column('raw_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('is_demo', sa.Boolean(), nullable=False, server_default='false', index=True),
    )


def downgrade() -> None:
    op.drop_table('confidence_assessments')
    op.drop_table('evidences')
    op.drop_table('match_results')
    op.drop_table('search_sessions')
    op.drop_table('source_documents')
    op.drop_table('plot_geometries')
    op.drop_table('plots')
    op.drop_table('survey_records')
    op.drop_table('family_relationships')
    op.drop_table('family_members')
    op.drop_table('deeds')
    op.drop_table('encumbrance_records')
    op.drop_table('registered_transactions')
    op.drop_table('mutation_records')
    op.drop_table('ownership_records')
    op.drop_table('owners')
    op.drop_table('land_records')
    op.drop_table('person_aliases')
    op.drop_table('persons')
    op.drop_table('locations')
