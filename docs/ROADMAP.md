# Comprehensive Development Roadmap: Ancestral Land Discovery & Mapping (Karnataka)

This roadmap details all 15 implementation phases (Phase 0 through Phase 14) for the Ancestral Land Discovery & Mapping system.

---

## Phase 0 — Research & Technical Feasibility
- **Objective:** Conduct exhaustive technical research on Karnataka land revenue, registration, survey, urban, and tribal land systems.
- **Deliverables:**
  - `docs/GOVERNMENT_SOURCES.md` (20-parameter research across 17 sources)
  - `docs/FEASIBILITY.md` (Automation classification, risks, fallbacks, legal rules)
  - `docs/KARNATAKA_WORKFLOW.md` (11-step end-to-end tracing architecture)
- **Dependencies:** None.
- **Acceptance Criteria:** Verified official portal URLs, search keys, CAPTCHA requirements, and spatial reference systems documented.
- **Status:** **Completed**

---

## Phase 1 — Repository & Foundation Setup
- **Objective:** Establish the repository architecture, project documentation, tech stack scaffolding, and phase planning.
- **Deliverables:**
  - `README.md`
  - `docs/ROADMAP.md`
  - `docs/ARCHITECTURE.md`
  - `docs/DATA_MODEL.md`
  - `docs/DECISIONS.md`
  - Scaffolding directories (`apps/web`, `apps/api`, `packages/shared`)
- **Dependencies:** Phase 0.
- **Acceptance Criteria:** Clean project structure with complete foundational documentation.
- **Status:** **Completed**

---

## Phase 2 — Database Schema & PostGIS Setup
- **Objective:** Design and initialize the PostgreSQL database schema with PostGIS spatial extensions and 20 core entities.
- **Deliverables:**
  - Alembic initial migration (`alembic/versions/001_initial_schema.py`)
  - SQLAlchemy 2.0 async ORM models across 20 entities (`apps/api/app/models/`)
  - ProvenanceMixin preserving source, URLs, reference IDs, timestamps, and DEMO flags (`is_demo`)
  - Synthetic demo data generator (`apps/api/app/seed/demo_data.py`)
  - Pytest unit test suite (`apps/api/tests/test_models.py`)
- **Dependencies:** Phase 1.
- **Acceptance Criteria:** Database models support multi-owner holdings, historical versioning, mutation chains, and spatial geometries.
- **Status:** **Completed**

---

## Phase 3 — Karnataka Location Hierarchy Service
- **Objective:** Build the 31-district administrative hierarchy service for Karnataka supporting District -> Taluk -> Hobli -> Village cascading lookups.
- **Deliverables:**
  - Authoritative location dataset (`apps/api/app/data/karnataka_locations.json`)
  - Location DB seeder (`apps/api/app/seed/seed_locations.py`)
  - Location Service (`apps/api/app/services/location_service.py`) supporting cascading lookups, search, and hierarchy validation.
  - FastAPI Location Router (`apps/api/app/routers/locations.py` exposing `/districts`, `/taluks`, `/hoblis`, `/villages`, `/search`, `/validate`)
  - Pytest location test suite (`apps/api/tests/test_locations.py`)
- **Dependencies:** Phase 2.
- **Acceptance Criteria:** User can select any valid location in Karnataka down to the village code with English/Kannada Unicode names and validate hierarchy constraints.
- **Status:** **Completed**

---

## Phase 4 — Bhoomi Automation & Parser
- **Objective:** Build the Playwright browser automation driver for `landrecords.karnataka.gov.in`, HTML parser for RTC Form 16 (Column 9 Owner, Column 10 Extent, Column 11 Liabilities, Column 12 Cultivator), Mutation Register (MR) parser, and HITL CAPTCHA relay.
- **Deliverables:**
  - Pydantic models (`apps/api/app/connectors/bhoomi/models.py`)
  - HTML Form 16 & MR parser (`apps/api/app/connectors/bhoomi/parser.py`)
  - Bhoomi DB Normalizer (`apps/api/app/connectors/bhoomi/normalizer.py`)
  - Playwright browser navigator & HITL CAPTCHA relay (`apps/api/app/connectors/bhoomi/navigator.py`)
  - `BhoomiConnector` unified facade (`apps/api/app/connectors/bhoomi/connector.py`)
  - FastAPI Bhoomi Router (`apps/api/app/routers/bhoomi.py`) exposing `/search`, `/submit-captcha`, and `/upload-html` manual fallback
  - Pytest Bhoomi parser & connector test suite (`apps/api/tests/test_bhoomi.py`)
- **Dependencies:** Phase 3.
- **Acceptance Criteria:** Successfully fetch, parse, and normalize Bhoomi RTC records given location and survey parameters, with HITL CAPTCHA relay and manual HTML upload fallback.
- **Status:** **Completed**

---

## Phase 5 — Kaveri 2.0 Integration & Registered Deeds
- **Objective:** Build the Kaveri 2.0 connector (`kaveri.karnataka.gov.in`), mobile SMS OTP relay session manager, Encumbrance Certificate (EC Form 15/16) parser, registered deed metadata extractor, and explicit document availability state evaluator (`ONLINE`, `PARTIAL`, `OFFLINE_REQUIRED`, `UNKNOWN`).
- **Deliverables:**
  - Pydantic models & Availability State Enum (`apps/api/app/connectors/kaveri/models.py`)
  - EC Form 15/16 & Deed extract parser (`apps/api/app/connectors/kaveri/parser.py`)
  - DB Normalizer for `RegisteredTransaction`, `EncumbranceRecord`, `Deed` (`apps/api/app/connectors/kaveri/normalizer.py`)
  - Playwright session manager & HITL OTP relay (`apps/api/app/connectors/kaveri/navigator.py`)
  - `KaveriConnector` unified facade (`apps/api/app/connectors/kaveri/connector.py`) with `search_ec`, `get_transactions`, `get_document_reference`, and `process_offline_record_request`
  - FastAPI Kaveri Router (`apps/api/app/routers/kaveri.py`)
  - Pytest Kaveri parser, availability state, and API route test suite (`apps/api/tests/test_kaveri.py`)
- **Dependencies:** Phase 4.
- **Acceptance Criteria:** Successfully search EC records, extract transaction deeds (Sale, Gift, Partition, Mortgage, Release, Will), assign availability states, and handle offline SRO research workflows for pre-2004 documents.
- **Status:** **Completed**

---

## Phase 6 — Title-Chain Reconstruction Engine
- **Objective:** Build a deterministic ownership-chain engine that correlates Bhoomi revenue entries (RTC Column 9), Mutation Register orders (MR), and Kaveri 2.0 registered transactions (EC Form 15/16), constructing a chronological sequence graph and detecting temporal gaps and unexplained transitions.
- **Deliverables:**
  - `TitleChainEngine` & Pydantic models (`apps/api/app/engine/title_chain.py`)
  - `TitleChainService` (`apps/api/app/services/title_chain_service.py`) querying DB tables & reconstructing property graphs.
  - FastAPI Timeline Router (`apps/api/app/routers/timeline.py` exposing `/reconstruct` and `/analyze`).
  - React `TimelineView` frontend component (`apps/web/app/components/TimelineView.tsx`).
  - Pytest title-chain & anomaly test suite (`apps/api/tests/test_title_chain.py`).
- **Dependencies:** Phase 5.
- **Acceptance Criteria:** Reconstruct ownership transition timeline, compute completeness score, and detect explicit gap warnings (e.g. *"Ownership chain has a gap between 1987 and 1994"*) without inventing connections.
- **Status:** **Completed**

---

## Phase 7 — Family & Heirship Context System
- **Objective:** Build the family relationship module for ancestral-land research, integrating Nadakacheri GSC attestation lookups (*Vamsha Vruksha* / Legal Heir certificates), manual affidavit upload fallbacks, hierarchical lineage graph construction (Ancestor -> Child -> Grandchild), and land-record event correlation.
- **Deliverables:**
  - Pydantic models & Nadakacheri models (`apps/api/app/connectors/nadakacheri/models.py`)
  - `NadakacheriConnector` (`apps/api/app/connectors/nadakacheri/connector.py`)
  - `FamilyTreeEngine` (`apps/api/app/engine/family_tree.py`) constructing nested lineage graphs & land event links without assuming title by surname.
  - FastAPI Family Router (`apps/api/app/routers/family.py` exposing `/nadakacheri/verify`, `/tree/build`, `/upload-affidavit`).
  - React `FamilyTreeView` frontend component (`apps/web/app/components/FamilyTreeView.tsx`).
  - Pytest family & Nadakacheri test suite (`apps/api/tests/test_family.py`).
- **Dependencies:** Phase 6.
- **Acceptance Criteria:** Construct hierarchical family lineage graphs, link co-parceners to land events, enforce non-assumption of legal shares, and attach statutory disclaimer (*"Family relationship evidence is contextual and does not itself establish legal ownership or inheritance entitlement"*).
- **Status:** **Completed**

---

## Phase 8 — Survey Records & GIS Spatial Processing Pipeline
- **Objective:** Build a deterministic GIS spatial processing pipeline using GeoPandas, Shapely, and PyProj for Karnataka cadastral survey records (Tippani, Atlas, Akarband, Pakka Book, Mojini 11E, Dishank).
- **Deliverables:**
  - `crs.py` (`CRSManager` handling EPSG:4326 WGS84, EPSG:3857 Web Mercator, EPSG:32643/44 UTM Zones without silent CRS guessing).
  - `validation.py` (`GeometryValidator` repairing invalid polygons & verifying Karnataka geographic bounds).
  - `area.py` (`AreaCalculator` computing metric area in UTM 43N & converting to Acres, Guntas, Annas).
  - `export.py` (`GISExporter` generating GeoJSON FeatureCollections and KML files).
  - `geometry.py` (`GISGeometryManager` extracting parcel polygons and handling `GEOMETRY_UNAVAILABLE` states).
  - FastAPI GIS Router (`apps/api/app/routers/gis.py` exposing `/supported-crs`, `/parcel`, `/area-convert`).
  - Pytest GIS test suite (`apps/api/tests/test_gis.py`).
- **Dependencies:** Phase 7.
- **Acceptance Criteria:** Reproject cadastral polygons to EPSG:4326, calculate metric area and Karnataka land units, validate topology, and explicitly return `GEOMETRY_UNAVAILABLE` when coordinates cannot be retrieved rather than guessing.
- **Status:** **Completed**

---

## Phase 9 — Entity Resolution & Person Matcher Engine
- **Objective:** Build the multilingual person/owner matching engine for Karnataka land records, combining phonetic similarity (Dravidian Double Metaphone, Token Sort Ratio), parent name match, location context, and survey plot context.
- **Deliverables:**
  - `phonetics.py` (`PhoneticEngine` handling Kannada Unicode transliteration, honorifics stripping *Gowda, Hegde, Patel, Rao*, and Dravidian phonetic codes).
  - `engine.py` (`EntityResolutionEngine` multi-factor scoring, evidence breakdown into positive/negative/missing, transparent explanation generation, and conservative disambiguation for same-name candidates).
  - FastAPI Resolution Router (`apps/api/app/routers/resolution.py` exposing `/match` and `/phonetic-transliterate`).
  - Pytest entity resolution & disambiguation test suite (`apps/api/tests/test_resolution.py`).
- **Dependencies:** Phase 8.
- **Acceptance Criteria:** Return multi-factor scores ($0.0$ to $100.0$), confidence categories (`HIGH`, `MEDIUM`, `LOW`, `AMBIGUOUS`), positive/negative/missing evidence breakdown, transparent explanations, and show all candidate matches when same-name ambiguity exists without silently selecting one.
- **Status:** **Completed**

---

## Phase 10 — Complete End-to-End Ancestral Land Tracing Engine
- **Objective:** Build the complete 17-step end-to-end ancestral land tracing discovery pipeline, orchestrating Location, Bhoomi, Kaveri, Title-Chain, Nadakacheri, GIS, Entity Resolution, and Map/Export generation.
- **Deliverables:**
  - `tracing_workflow.py` (`AncestralTracingWorkflow` executing steps 1–17 with partial result resilience, metric summaries, and `SearchSession` database audit logging).
  - FastAPI Tracing Router (`apps/api/app/routers/tracing.py` exposing `/start-session`, `/export-kml`, `/export-geojson`).
  - React `TracingWizard` web UI component (`apps/web/app/components/TracingWizard.tsx`).
  - Pytest end-to-end tracing and partial result resilience test suite (`apps/api/tests/test_tracing.py`).
- **Dependencies:** Phase 9.
- **Acceptance Criteria:** Execute full 17-step discovery pipeline, persist `SearchSession`, support partial results when a source fails, compile summary metrics, generate timeline/family graphs, and export KML/GeoJSON.
- **Status:** **Completed**

---

## Phase 11 — Interactive Map & Land Discovery UI
- **Objective:** Build the primary user interface ("Trace Ancestral Land") featuring real-time progress checklists, interactive map viewer with parcel inspection modals, ownership timeline sequence, and strict fact classification badges (`RECORDED FACT`, `MATCHED INFORMATION`, `INFERENCE`, `MISSING INFORMATION`).
- **Deliverables:**
  - Main Land Discovery UI component (`apps/web/app/components/LandDiscoveryUI.tsx`).
  - Interactive Map & Parcel Inspection Modal component (`apps/web/app/components/MapViewer.tsx`).
  - Fact Classification Badge component (`apps/web/app/components/FactBadge.tsx`).
  - Main Web Page (`apps/web/app/page.tsx`).
- **Dependencies:** Phase 10.
- **Acceptance Criteria:** Render "Trace Ancestral Land" search form, real-time progress checklist, interactive parcel map, click inspection modal with source links, ownership sequence, and statutory legal disclaimers.
- **Status:** **Completed**

---

## Phase 12 — Evidence-Backed Land Tracing Report Generator
- **Objective:** Build the evidence report synthesis engine generating human-readable HTML, PDF, GeoJSON, and KML reports containing all 16 mandatory sections, explicit `[View Source]` links, fact tags (`RECORDED FACT`, `MATCHED INFORMATION`, `INFERENCE`), and statutory legal disclaimers.
- **Deliverables:**
  - `models.py` (`EvidenceReportData` with 16 mandatory sections).
  - `generator.py` (`EvidenceReportGenerator` synthesizing HTML and PDF evidence packages).
  - FastAPI Reports Router (`apps/api/app/routers/reports.py` exposing `/json`, `/html`, `/pdf`).
  - Pytest 16-section report test suite (`apps/api/tests/test_reports.py`).
- **Dependencies:** Phase 11.
- **Acceptance Criteria:** Generate print-ready HTML and PDF reports with 16 mandatory sections, attach `[View Source]` provenance links to every claim, enforce non-use of phrase "User owns", and embed statutory legal disclaimers.
- **Status:** **Completed**

---

## Phase 13 — End-to-End System Integration
- **Objective:** Connect all individual service modules into a unified multi-step discovery wizard UI.
- **Deliverables:**
  - Multi-step wizard frontend state machine (Identity $\rightarrow$ Location $\rightarrow$ Bhoomi $\rightarrow$ Kaveri $\rightarrow$ Lineage $\rightarrow$ Map $\rightarrow$ Report).
  - Background task state persistence and progress tracker.
- **Dependencies:** Phase 11.
- **Acceptance Criteria:** User can complete a full end-to-end discovery search from inputting ancestor name to downloading the PDF report.
- **Status:** **Pending**

---

## Phase 13 — Security, Privacy and Trust Review
- **Objective:** Perform a comprehensive application security audit across PII handling, government source policies, database protection, SSRF prevention, file upload validation, log redaction, and trust governance.
- **Deliverables:**
  - `config.py` (`Settings` handling environment configuration & whitelisted government domains).
  - `security.py` (`SSRFProtector`, `FileUploadValidator`, and `PIIRedactingFilter`).
  - Trust, Safety & Legal Governance model (`docs/TRUST_AND_SAFETY.md`).
  - Pytest security test suite (`apps/api/tests/test_security.py`).
- **Dependencies:** Phase 12.
- **Acceptance Criteria:** Reject non-whitelisted SSRF URLs, redact PII from logs, enforce file upload limits, enforce non-bypassing of government portal CAPTCHAs, and publish `docs/TRUST_AND_SAFETY.md`.
- **Status:** **Completed**

---

## Phase 14 — Deployment & Operations Setup
- **Objective:** Prepare production build artifacts and deployment documentation.
- **Deliverables:**
  - Production `docker-compose.prod.yml` configuration.
  - Environment variable documentation (`.env.example`).
  - Deployment and monitoring guide.
- **Dependencies:** Phase 13.
- **Acceptance Criteria:** System builds cleanly in containerized environment and starts production web/API services.
- **Status:** **Completed**
