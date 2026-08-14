# Data Model & Database Schema Specification (20 Core Entities)

This document defines the 20 core relational database entities, PostGIS spatial tables, JSON schemas, relationship graphs, and provenance tracking rules for the Ancestral Land Discovery & Mapping system.

---

## 1. Core Architectural & Domain Rules

### Rule 1: Non-Assumption of Legal Title on Revenue RTC Records
The system explicitly distinguishes between **Revenue Holding Records** (`OwnershipRecord` / RTC Column 9 entries) and **Registered Title Transfers** (`RegisteredTransaction` / Kaveri 2.0 Sale Deeds). RTC Column 9 represents revenue possession and land tax liability under the Karnataka Land Revenue Act, 1964, and is NOT treated as conclusive legal title guarantee.

### Rule 2: Complete Data Provenance Preserved on Every Record
Every database entity inherits from `ProvenanceMixin`, guaranteeing that all records preserve:
- `source`: Originating portal/system (`BHOOMI`, `KAVERI_2_0`, `MOJINI`, `NADAKACHERI`, `DISHANK`, `MANUAL_UPLOAD`, `DEMO`)
- `source_url`: Official URL of the source portal
- `source_ref_id`: External government reference key (e.g. GSC No, Ack No, Document No, MR No)
- `retrieved_at`: Retrieval timestamp
- `document_date`: Date of the official document or order
- `record_type`: Descriptor string (e.g. `RTC_FORM_16`, `SALE_DEED`, `MUTATION_ORDER`)
- `raw_metadata`: JSONB containing unparsed raw HTML/JSON API extract payload
- `is_demo`: Boolean flag explicitly identifying synthetic test data (`True`) versus live government data (`False`)

---

## 2. Entity Relationship Diagram (ERD)

```
                       ┌─────────────────┐
                       │    Location     │ (Entity 3)
                       └────────┬────────┘
                                │1
                                │*
┌─────────────────┐    ┌────────┴────────┐    ┌──────────────────┐
│     Person      ├────┤   LandRecord    ├────┤  SurveyRecord    │
│   (Entity 1)    │*  1│   (Entity 4)    │1  *│   (Entity 13)    │
└────────┬────────┘    └────────┬────────┘    └────────┬─────────┘
         │1                     │1                     │1
         │*                     │*                     │*
┌────────┴────────┐    ┌────────┴────────┐    ┌────────┴─────────┐
│   PersonAlias   │    │ OwnershipRecord │    │       Plot       │
│   (Entity 2)    │    │   (Entity 6)    │    │   (Entity 14)    │
└─────────────────┘    └────────┬────────┘    └────────┬─────────┘
                                │*                     │1
                                │                      │1
                       ┌────────┴────────┐    ┌────────┴─────────┐
                       │      Owner      │    │   PlotGeometry   │
                       │   (Entity 5)    │    │   (Entity 15)    │
                       └────────┬────────┘    └──────────────────┘
                                │1
                                │*
                       ┌────────┴────────┐
                       │ MutationRecord  │ (Entity 7)
                       └────────┬────────┘
                                │1
                                │*
                       ┌────────┴────────┐
                       │RegisteredTrans. │ (Entity 8)
                       └────────┬────────┘
                                │1
                                │*
                       ┌────────┴────────┐    ┌──────────────────┐
                       │EncumbranceRecord│    │       Deed       │
                       │   (Entity 9)    │    │   (Entity 10)    │
                       └─────────────────┘    └──────────────────┘

                       ┌─────────────────┐    ┌──────────────────┐
                       │  FamilyMember   ├────┤FamilyRelationship│
                       │   (Entity 11)   │1  *│   (Entity 12)    │
                       └─────────────────┘    └──────────────────┘

                       ┌─────────────────┐    ┌──────────────────┐
                       │  SourceDocument ├────┤  SearchSession   │
                       │   (Entity 16)   │    │   (Entity 17)    │
                       └────────┬────────┘    └────────┬─────────┘
                                │                      │
                                └──────────┬───────────┘
                                           ▼
                       ┌─────────────────────────────────────────┐
                       │               MatchResult               │ (Entity 18)
                       └───────────────────┬─────────────────────┘
                                           │1
                                           │*
                       ┌───────────────────┴─────────────────────┐
                       │                Evidence                 │ (Entity 19)
                       └───────────────────┬─────────────────────┘
                                           │1
                                           │*
                       ┌───────────────────┴─────────────────────┐
                       │          ConfidenceAssessment           │ (Entity 20)
                       └─────────────────────────────────────────┘
```

---

## 3. Comprehensive Entity Schema Specifications

### Entity 1: `Person` (`persons` table)
Represents a physical individual (ancestor, co-parcener, current claimant, heir).
- `id` (UUID, PK)
- `primary_name_en` (VARCHAR(255), Indexed, Not Null)
- `primary_name_kn` (VARCHAR(255), Indexed, Nullable)
- `father_or_husband_name` (VARCHAR(255), Nullable)
- `gender` (VARCHAR(10), Nullable)
- `approx_birth_year` (INTEGER, Nullable)
- `approx_death_year` (INTEGER, Nullable)
- `is_deceased` (BOOLEAN, Default False)
- `notes` (TEXT, Nullable)
- *Inherits ProvenanceMixin*

### Entity 2: `PersonAlias` (`person_aliases` table)
Known name variations, Kannada Unicode spellings, patronymics, and phonetic codes.
- `id` (UUID, PK)
- `person_id` (UUID, FK -> `persons.id`, OnDelete CASCADE)
- `alias_name` (VARCHAR(255), Indexed, Not Null)
- `alias_type` (VARCHAR(50), `KANNADA_UNICODE`, `TRANSLITERATION`, `PATRONYMIC`, `HONORIFIC_SUFFIX`)
- `language` (VARCHAR(10), Default 'en')
- `normalized_phonetic_code` (VARCHAR(100), Indexed, Nullable)
- *Inherits ProvenanceMixin*

### Entity 3: `Location` (`locations` table)
Karnataka administrative hierarchy unit (District, Taluk, Hobli, Revenue Village, GP/Ward).
- `id` (UUID, PK)
- `district_code` (VARCHAR(20), Indexed)
- `district_name_en` (VARCHAR(100))
- `district_name_kn` (VARCHAR(100), Nullable)
- `taluk_code` (VARCHAR(20), Indexed)
- `taluk_name_en` (VARCHAR(100))
- `taluk_name_kn` (VARCHAR(100), Nullable)
- `hobli_code` (VARCHAR(20), Indexed)
- `hobli_name_en` (VARCHAR(100))
- `hobli_name_kn` (VARCHAR(100), Nullable)
- `village_code` (VARCHAR(20), Unique, Indexed)
- `village_name_en` (VARCHAR(100))
- `village_name_kn` (VARCHAR(100), Nullable)
- `gram_panchayat_code` (VARCHAR(30), Nullable)
- `ward_number` (VARCHAR(30), Nullable)
- *Inherits ProvenanceMixin*

### Entity 4: `LandRecord` (`land_records` table)
Revenue land unit (Bhoomi RTC / Pahani record). Identified by Survey No, Surnoc, Hissa No.
- `id` (UUID, PK)
- `location_id` (UUID, FK -> `locations.id`, OnDelete CASCADE)
- `survey_number` (VARCHAR(20), Indexed)
- `surnoc` (VARCHAR(10), Default '*')
- `hissa_number` (VARCHAR(20), Indexed, Default '*')
- `khata_number` (VARCHAR(50), Indexed, Nullable)
- `tenure_type` (VARCHAR(100), Nullable - Patta, Inam, Jamma Bane, Sagavali Bane, Kharab)
- `total_area_acres` (INTEGER, Default 0)
- `total_area_guntas` (NUMERIC(5,2), Default 0.0)
- `total_area_annas` (NUMERIC(5,2), Default 0.0)
- `land_classification` (VARCHAR(50), Default 'DRY' - DRY, WET, GARDEN, A_KHARAB, B_KHARAB)
- `tax_assessment_amount` (NUMERIC(10,2), Default 0.0)
- *Inherits ProvenanceMixin*

### Entity 5: `Owner` (`owners` table)
Identified owner or holding entity from revenue/registration records.
- `id` (UUID, PK)
- `person_id` (UUID, FK -> `persons.id`, OnDelete SET NULL, Nullable)
- `raw_owner_name_en` (VARCHAR(255), Indexed)
- `raw_owner_name_kn` (VARCHAR(255), Indexed, Nullable)
- `father_or_husband_name` (VARCHAR(255), Nullable)
- *Inherits ProvenanceMixin*

### Entity 6: `OwnershipRecord` (`ownership_records` table)
Revenue record of holding/possession (RTC Column 9 entry).
- `id` (UUID, PK)
- `land_record_id` (UUID, FK -> `land_records.id`, OnDelete CASCADE)
- `owner_id` (UUID, FK -> `owners.id`, OnDelete CASCADE)
- `extent_acres` (INTEGER, Default 0)
- `extent_guntas` (NUMERIC(5,2), Default 0.0)
- `share_fraction` (VARCHAR(50), Nullable - e.g. "1/2", "1/4", "Joint")
- `holding_type` (VARCHAR(50), Default 'SOLE_POSSESSION')
- `start_date` (DATE, Nullable)
- `end_date` (DATE, Nullable)
- `is_current` (BOOLEAN, Default True, Indexed)
- `acquisition_mode` (VARCHAR(100), Nullable)
- *Inherits ProvenanceMixin*

### Entity 7: `MutationRecord` (`mutation_records` table)
Mutation Register (MR) entry recording ownership changes, linking `previous_owner_id` -> `next_owner_id`.
- `id` (UUID, PK)
- `land_record_id` (UUID, FK -> `land_records.id`, OnDelete CASCADE)
- `mr_number` (VARCHAR(100), Indexed)
- `mutation_type` (VARCHAR(100) - INHERITANCE, PARTITION, SALE, GIFT, MORTGAGE, PODI_SPLIT)
- `approval_status` (VARCHAR(50), Default 'APPROVED')
- `order_number` (VARCHAR(100), Nullable)
- `order_date` (DATE, Nullable)
- `previous_owner_id` (UUID, FK -> `owners.id`, OnDelete SET NULL, Nullable)
- `next_owner_id` (UUID, FK -> `owners.id`, OnDelete SET NULL, Nullable)
- `description_text_kn` (TEXT, Nullable)
- `description_text_en` (TEXT, Nullable)
- *Inherits ProvenanceMixin*

### Entity 8: `RegisteredTransaction` (`registered_transactions` table)
Registered title transfer instrument from Kaveri 2.0.
- `id` (UUID, PK)
- `land_record_id` (UUID, FK -> `land_records.id`, OnDelete SET NULL, Nullable)
- `sro_code` (VARCHAR(20), Indexed)
- `sro_name` (VARCHAR(100))
- `document_number` (VARCHAR(50), Indexed)
- `book_number` (VARCHAR(10), Default '1')
- `registration_year` (INTEGER, Indexed)
- `registration_date` (DATE, Nullable)
- `deed_nature` (VARCHAR(100) - SALE_DEED, GIFT_DEED, PARTITION_DEED, RELEASE_DEED, MORTGAGE, WILL)
- `consideration_value` (NUMERIC(15,2), Default 0.0)
- `stamp_duty_paid` (NUMERIC(15,2), Default 0.0)
- `executant_parties` (JSONB, Nullable - Array of executant names and roles)
- `claimant_parties` (JSONB, Nullable - Array of claimant names and roles)
- *Inherits ProvenanceMixin*

### Entity 9: `EncumbranceRecord` (`encumbrance_records` table)
Encumbrance Certificate entry (Form 15 statement / Form 16 Nil Encumbrance).
- `id` (UUID, PK)
- `land_record_id` (UUID, FK -> `land_records.id`, OnDelete CASCADE)
- `registered_transaction_id` (UUID, FK -> `registered_transactions.id`, OnDelete SET NULL, Nullable)
- `ec_number` (VARCHAR(100), Indexed)
- `ec_form_type` (VARCHAR(50), Default 'FORM_15_STATEMENT')
- `period_from_date` (DATE, Nullable)
- `period_to_date` (DATE, Nullable)
- `encumbrance_description` (TEXT, Nullable)
- `is_cleared` (BOOLEAN, Default False)
- *Inherits ProvenanceMixin*

### Entity 10: `Deed` (`deeds` table)
Detailed legal instrument recitals and property schedule boundaries.
- `id` (UUID, PK)
- `registered_transaction_id` (UUID, FK -> `registered_transactions.id`, OnDelete CASCADE)
- `deed_title` (VARCHAR(255))
- `schedule_east_boundary` (VARCHAR(255), Nullable)
- `schedule_west_boundary` (VARCHAR(255), Nullable)
- `schedule_north_boundary` (VARCHAR(255), Nullable)
- `schedule_south_boundary` (VARCHAR(255), Nullable)
- `schedule_measurements` (VARCHAR(255), Nullable)
- `recitals_text` (TEXT, Nullable)
- `scanned_file_url` (VARCHAR(500), Nullable)
- *Inherits ProvenanceMixin*

### Entity 11: `FamilyMember` (`family_members` table)
Node in a lineage family tree graph.
- `id` (UUID, PK)
- `person_id` (UUID, FK -> `persons.id`, OnDelete SET NULL, Nullable)
- `family_tree_id` (UUID, Indexed)
- `member_name_en` (VARCHAR(255))
- `member_name_kn` (VARCHAR(255), Nullable)
- `generation_level` (INTEGER, Default 0)
- `life_status` (VARCHAR(20), Default 'UNKNOWN')
- `is_coparcener` (BOOLEAN, Default False)
- *Inherits ProvenanceMixin*

### Entity 12: `FamilyRelationship` (`family_relationships` table)
Edge in a lineage family tree graph (`PARENT_OF`, `CHILD_OF`, `SPOUSE_OF`, `SIBLING_OF`, `COPARCENER_WITH`).
- `id` (UUID, PK)
- `from_member_id` (UUID, FK -> `family_members.id`, OnDelete CASCADE)
- `to_member_id` (UUID, FK -> `family_members.id`, OnDelete CASCADE)
- `relationship_type` (VARCHAR(50))
- `verification_source` (VARCHAR(100), Nullable)
- *Inherits ProvenanceMixin*

### Entity 13: `SurveyRecord` (`survey_records` table)
Survey Settlement & Land Records (SSLR) item tracking Akarband, Tippani, and Kharab.
- `id` (UUID, PK)
- `location_id` (UUID, FK -> `locations.id`, OnDelete CASCADE)
- `survey_number` (VARCHAR(20), Indexed)
- `tippani_number` (VARCHAR(50), Nullable)
- `akarband_total_area_acres` (INTEGER, Default 0)
- `akarband_total_area_guntas` (NUMERIC(5,2), Default 0.0)
- `kharab_a_area_guntas` (NUMERIC(5,2), Default 0.0)
- `kharab_b_area_guntas` (NUMERIC(5,2), Default 0.0)
- `net_assessable_area_guntas` (NUMERIC(5,2), Default 0.0)
- `mojini_application_no` (VARCHAR(100), Nullable)
- *Inherits ProvenanceMixin*

### Entity 14: `Plot` (`plots` table)
Sub-divided plot unit within a survey record or layout.
- `id` (UUID, PK)
- `survey_record_id` (UUID, FK -> `survey_records.id`, OnDelete CASCADE)
- `land_record_id` (UUID, FK -> `land_records.id`, OnDelete SET NULL, Nullable)
- `plot_number_or_hissa` (VARCHAR(50), Indexed)
- `plot_type` (VARCHAR(50), Default 'AGRICULTURAL_HISSA')
- `calculated_area_sqm` (NUMERIC(15,2), Default 0.0)
- *Inherits ProvenanceMixin*

### Entity 15: `PlotGeometry` (`plot_geometries` table)
PostGIS spatial vector polygon geometry (EPSG:4326 WGS84).
- `id` (UUID, PK)
- `plot_id` (UUID, FK -> `plots.id`, OnDelete CASCADE)
- `geometry` (GEOMETRY(MultiPolygon, 4326), PostGIS spatial index)
- `bbox_min_lat` (NUMERIC(10,6), Nullable)
- `bbox_min_long` (NUMERIC(10,6), Nullable)
- `bbox_max_lat` (NUMERIC(10,6), Nullable)
- `bbox_max_long` (NUMERIC(10,6), Nullable)
- `centroid_lat` (NUMERIC(10,6), Nullable)
- `centroid_long` (NUMERIC(10,6), Nullable)
- `gis_source` (VARCHAR(50), Default 'DISHANK')
- *Inherits ProvenanceMixin*

### Entity 16: `SourceDocument` (`source_documents` table)
Scanned PDF, image, or HTML extract document artifact.
- `id` (UUID, PK)
- `file_name` (VARCHAR(255))
- `file_type` (VARCHAR(50), Default 'PDF')
- `mime_type` (VARCHAR(100), Nullable)
- `file_size_bytes` (INTEGER, Default 0)
- `storage_path_or_url` (VARCHAR(500))
- `extracted_ocr_text` (TEXT, Nullable)
- *Inherits ProvenanceMixin*

### Entity 17: `SearchSession` (`search_sessions` table)
User discovery trace session tracking input parameters, status, and workflow logs.
- `id` (UUID, PK)
- `session_name` (VARCHAR(255))
- `user_id` (VARCHAR(100), Nullable)
- `search_parameters` (JSONB)
- `execution_status` (VARCHAR(50), Default 'INITIATED')
- `workflow_step` (VARCHAR(50), Default 'PERSON_LOCATION')
- `logs` (JSONB, Default `[]`)
- *Inherits ProvenanceMixin*

### Entity 18: `MatchResult` (`match_results` table)
Correlation result linking a Person to LandRecord / Transaction.
- `id` (UUID, PK)
- `search_session_id` (UUID, FK -> `search_sessions.id`, OnDelete CASCADE)
- `person_id` (UUID, FK -> `persons.id`, OnDelete SET NULL, Nullable)
- `land_record_id` (UUID, FK -> `land_records.id`, OnDelete SET NULL, Nullable)
- `registered_transaction_id` (UUID, FK -> `registered_transactions.id`, OnDelete SET NULL, Nullable)
- `overall_confidence_score` (NUMERIC(5,2), Default 0.0)
- `name_match_score` (NUMERIC(5,2), Default 0.0)
- `location_match_score` (NUMERIC(5,2), Default 0.0)
- `lineage_match_score` (NUMERIC(5,2), Default 0.0)
- `match_status` (VARCHAR(50), Default 'POSSIBLE_MATCH')
- *Inherits ProvenanceMixin*

### Entity 19: `Evidence` (`evidences` table)
Atomic factual assertion extracted from a source document.
- `id` (UUID, PK)
- `match_result_id` (UUID, FK -> `match_results.id`, OnDelete CASCADE)
- `source_document_id` (UUID, FK -> `source_documents.id`, OnDelete SET NULL, Nullable)
- `fact_statement` (TEXT)
- `fact_category` (VARCHAR(50) - REVENUE_OWNERSHIP, MUTATION_RECORD, REGISTERED_TRANSACTION, FAMILY_LINEAGE, SURVEY_BOUNDARY)
- `is_supporting` (BOOLEAN, Default True)
- *Inherits ProvenanceMixin*

### Entity 20: `ConfidenceAssessment` (`confidence_assessments` table)
Synthesis score, evidence balance, and statutory legal disclaimer.
- `id` (UUID, PK)
- `match_result_id` (UUID, FK -> `match_results.id`, OnDelete CASCADE)
- `supporting_evidence_count` (INTEGER, Default 0)
- `conflicting_evidence_count` (INTEGER, Default 0)
- `summary_verdict` (TEXT, Default "This record appears to match the person based on available evidence.")
- `statutory_disclaimer` (TEXT, Mandatory statutory legal title disclaimer)
- `verified_by_user` (BOOLEAN, Default False)
- *Inherits ProvenanceMixin*
