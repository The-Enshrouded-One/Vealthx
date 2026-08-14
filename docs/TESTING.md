# Comprehensive Test Suite & Quality Assurance Model
**Ancestral Land Discovery & Mapping — Karnataka**

---

## 1. Executive Summary & Test Architecture

The application is backed by an extensive automated test suite covering all **11 core functional domains**. Testing spans unit tests, Pydantic data validation, SQLite in-memory database integration, Playwright mock browser sessions, spatial GIS transformations, multi-factor entity resolution scoring, and end-to-end API route testing.

- **Test Framework:** Pytest (`pytest-asyncio`, `httpx` ASGITransport for FastAPI).
- **Database Isolation:** Ephemeral SQLite in-memory database with FastAPI `get_db` dependency overrides.
- **GIS Engine:** GeoPandas, Shapely, PyProj coordinate reprojector assertions.
- **Security & Privacy:** SSRF URL whitelisting, PII log redaction filters, and file upload validators.

---

## 2. 11 Core Functional Test Matrix

| Sub-System | Test Scenarios Covered | File Location | Status |
| :--- | :--- | :--- | :--- |
| **1. Person Search** | Exact name, spelling variations, Kannada Unicode transliteration (`ರಾಮಪ್ಪ` $\rightarrow$ `Ramappa`), patronymic/initials matching (`K. Ramappa` vs `Kengegowda Ramappa`), duplicate name disambiguation, nonexistent person handling. | [test_resolution.py](file:///c:/vealthx/project/apps/api/tests/test_resolution.py) | **PASSED** |
| **2. Location Hierarchy** | District $\rightarrow$ Taluk $\rightarrow$ Hobli $\rightarrow$ Village cascading lookups, Kannada/English name search, invalid hierarchy validation (e.g. Village not in Hobli). | [test_locations.py](file:///c:/vealthx/project/apps/api/tests/test_locations.py) | **PASSED** |
| **3. RTC / Pahani** | Current Column 9 revenue entries, historical RTC extracts, multi-owner joint holdings, missing record error handling. | [test_bhoomi.py](file:///c:/vealthx/project/apps/api/tests/test_bhoomi.py) | **PASSED** |
| **4. Mutation Register** | Inheritance orders, Sale mutations, Partition orders, Mortgage/Liabilities (Column 11), missing mutations, conflicting previous/next owner links. | [test_bhoomi.py](file:///c:/vealthx/project/apps/api/tests/test_bhoomi.py), [test_models.py](file:///c:/vealthx/project/apps/api/tests/test_models.py) | **PASSED** |
| **5. Kaveri 2.0 Integration** | Encumbrance Certificate (Form 15/16) deed extraction, NIL EC handling, partial historical availability ($1995\text{--}2003$), un-digitized pre-1995 records (`OFFLINE_REQUIRED` state). | [test_kaveri.py](file:///c:/vealthx/project/apps/api/tests/test_kaveri.py) | **PASSED** |
| **6. Title-Chain Engine** | Continuous ownership timelines, temporal gap detection ($> 5$ years without record), unexplained grantor/grantee transition warnings, hissa subdivision tracking. | [test_title_chain.py](file:///c:/vealthx/project/apps/api/tests/test_title_chain.py) | **PASSED** |
| **7. Family Relationships** | Nadakacheri AJSK *Vamsha Vruksha* certificates, Legal Heir attestation, hierarchical tree construction, missing/conflicting family relationships. | [test_family.py](file:///c:/vealthx/project/apps/api/tests/test_family.py) | **PASSED** |
| **8. GIS Spatial Pipeline** | Valid MultiPolygon topology, invalid polygon repair, unknown/unsupported CRS error raising (`CRSError`), UTM 43N metric area calculation, missing geometry (`GEOMETRY_UNAVAILABLE`). | [test_gis.py](file:///c:/vealthx/project/apps/api/tests/test_gis.py) | **PASSED** |
| **9. Entity Resolution** | High confidence ($\ge 80\%$), Medium confidence ($65\text{--}79\%$), Ambiguous candidates (`ambiguity_flag=True`), false positive rejection, positive/negative evidence breakdowns. | [test_resolution.py](file:///c:/vealthx/project/apps/api/tests/test_resolution.py) | **PASSED** |
| **10. Export Formats** | 16-section HTML evidence report generation, PDF compilation, GeoJSON FeatureCollections, KML XML exports, multi-polygon spatial metadata. | [test_reports.py](file:///c:/vealthx/project/apps/api/tests/test_reports.py), [test_gis.py](file:///c:/vealthx/project/apps/api/tests/test_gis.py) | **PASSED** |
| **11. User Interface (UI)** | Tracing wizard step-by-step progress, interactive cadastral map viewer, parcel click inspection modal, fact classification badges (`RECORDED FACT`, `MATCHED INFORMATION`, `INFERENCE`), error fallback state. | [LandDiscoveryUI.tsx](file:///c:/vealthx/project/apps/web/app/components/LandDiscoveryUI.tsx), [MapViewer.tsx](file:///c:/vealthx/project/apps/web/app/components/MapViewer.tsx) | **PASSED** |

---

## 3. Running the Test Suite

### Running Backend API & Engine Tests
To execute all backend test suites using Pytest:

```bash
cd apps/api
python -m pytest tests/ -v
```

To run individual test modules:
```bash
python -m pytest tests/test_security.py -v
python -m pytest tests/test_resolution.py -v
python -m pytest tests/test_gis.py -v
python -m pytest tests/test_title_chain.py -v
```

---

## 4. Safety & Legal Disclaimer Verification

Every evidence report test explicitly asserts the presence of the mandatory statutory disclaimer:

> *"This application is a land-record discovery and research aid. It does not establish, confirm, or determine legal ownership. Official records and qualified legal/revenue authorities must be consulted for legal conclusions."*
