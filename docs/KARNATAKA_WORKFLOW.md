# End-to-End Tracing Workflow: Ancestral Land Discovery (Karnataka)

This document defines the complete architectural workflow for tracing ancestral land properties across Karnataka's land, revenue, registration, survey, and spatial records.

---

## 1. End-to-End Visual Workflow Architecture

```
                  ┌──────────────────────────────────────────┐
                  │              1. PERSON IDENTITY          │
                  │   Ancestor Name, Aliases, Father's Name  │
                  └────────────────────┬─────────────────────┘
                                       │
                                       ▼
                  ┌──────────────────────────────────────────┐
                  │             2. LOCATION DISCOVERY        │
                  │  District ➔ Taluk ➔ Hobli ➔ Village Code │
                  └────────────────────┬─────────────────────┘
                                       │
                                       ▼
                  ┌──────────────────────────────────────────┐
                  │              3. BHOOMI LOOKUP            │
                  │     Survey Number & Hissa Query          │
                  └────────────────────┬─────────────────────┘
                                       │
                                       ▼
                  ┌──────────────────────────────────────────┐
                  │             4. RTC & MR PARSING          │
                  │ Extent, Owner Name, Mutation History (MR)│
                  └────────────────────┬─────────────────────┘
                                       │
                                       ▼
                  ┌──────────────────────────────────────────┐
                  │             5. KAVERI INTEGRATION        │
                  │    SRO Search by Property / Party Name   │
                  └────────────────────┬─────────────────────┘
                                       │
                                       ▼
                  ┌──────────────────────────────────────────┐
                  │           6. EC & DEED CORRELATION       │
                  │ Form 15 EC, Sale Deeds, Partition Deeds  │
                  └────────────────────┬─────────────────────┘
                                       │
                                       ▼
                  ┌──────────────────────────────────────────┐
                  │      7. HEIRSHIP & FAMILY VERIFICATION   │
                  │  Nadakacheri Family Tree / Vamsha Vruksha│
                  └────────────────────┬─────────────────────┘
                                       │
                                       ▼
                  ┌──────────────────────────────────────────┐
                  │            8. SURVEY RECORDS (SSLR)      │
                  │   Mojini 11E Sketch, Tippani, Akarband   │
                  └────────────────────┬─────────────────────┘
                                       │
                                       ▼
                  ┌──────────────────────────────────────────┐
                  │              9. GIS GEOMETRY             │
                  │  Dishank Layer / KSRSAC Spatial Vectors  │
                  └────────────────────┬─────────────────────┘
                                       │
                                       ▼
                  ┌──────────────────────────────────────────┐
                  │           10. INTERACTIVE MAP DISPLAY    │
                  │ Plot Polygons, Sat Overlay, Boundaries   │
                  └────────────────────┬─────────────────────┘
                                       │
                                       ▼
                  ┌──────────────────────────────────────────┐
                  │         11. EVIDENCE-BACKED REPORT       │
                  │  Confidence Match Score & Fact Synthesis │
                  └──────────────────────────────────────────┘
```

---

## 2. Detailed Step-by-Step Workflow Specifications

### Step 1: Person Identity Acquisition
- **Input:**
  - Ancestor Full Name (English & Kannada script if known)
  - Father's / Husband's Name
  - Known Surnames / Caste Honorifics / Aliases (e.g., *Gowda, Hegde, Rao, Patel*)
  - Approximate active years (e.g., 1950–2005)
- **Operation:**
  - Standardize name inputs into Kannada Unicode and English phonetics using the Phonetic Engine.
  - Generate candidate match variations.
- **Output:** Structured Person Identity Object.

---

### Step 2: Location Discovery
- **Input:**
  - District, Taluk, Hobli, Village name (or physical landmark / Gram Panchayat).
- **Operation:**
  - Query Karnataka Revenue Location Hierarchy Database (mapping 31 Districts, ~240+ Taluks, ~1,500+ Hoblis, and ~30,000+ Revenue Villages).
- **Output:** Standardized Location Code Tuple: `(District_Code, Taluk_Code, Hobli_Code, Village_Code)`.

---

### Step 3: Bhoomi Survey Lookup
- **Input:**
  - Location Code Tuple
  - Survey Number / Sub-division (Hissa Number) OR list of candidate survey numbers in village.
- **Operation:**
  - Execute automated query on Bhoomi Portal (`landrecords.karnataka.gov.in`).
  - Handle CAPTCHA challenge (Human-in-the-loop solver or fallback).
- **Output:** Raw Bhoomi RTC HTML extract & Mutation Register index.

---

### Step 4: RTC & MR Parsing (Revenue Record Analysis)
- **Input:**
  - Raw Bhoomi HTML extract.
- **Operation:**
  - Parse **Column 9:** Owner Name, Khata Number, Joint Extent (Acres-Guntas-Annas).
  - Parse **Column 10:** Land Nature (Dry/Wet/Garden), Tax Assessment.
  - Parse **Column 11:** Encumbrances, Bank Mortgages, Government Restrictions, Mutation Orders.
  - Extract **Mutation Register (MR)** entries to trace lineage of ownership updates (e.g., *MR No 12/1984-85*).
- **Output:** Revenue Ownership Record & Mutation Lineage Chain.

---

### Step 5: Kaveri 2.0 Registration Search
- **Input:**
  - Location Details, SRO jurisdiction, Survey Number OR Ancestor Name.
- **Operation:**
  - Prompt user for Kaveri Mobile OTP session login.
  - Execute Search EC and Document Search queries on `kaveri.karnataka.gov.in`.
- **Output:** List of registered transactions linked to the survey number / ancestor name.

---

### Step 6: Encumbrance Certificate (EC) & Deed Correlation
- **Input:**
  - Kaveri Search Results.
- **Operation:**
  - Construct transaction timeline (Chronological sequence of Sale Deeds, Gift Deeds, Partition Deeds, Release Deeds, and Mortgages).
  - Extract buyer/seller names, document numbers, dates, consideration amounts, and property schedule boundaries (East, West, North, South).
- **Output:** Verified Registered Transaction History.

---

### Step 7: Heirship & Family Tree Verification
- **Input:**
  - Ancestor Name, Heirs Info, Nadakacheri GSC Application Number OR User-uploaded *Vamsha Vruksha* affidavit scan.
- **Operation:**
  - Query Nadakacheri portal (`nadakacheri.karnataka.gov.in`) or parse uploaded document.
  - Build hierarchical family tree graph (Ancestor -> Co-parceners -> Surviving Heirs).
  - Match co-parceners against names in RTC Column 9 and Partition Deed claimants.
- **Output:** Family Lineage Graph & Heirship Verification Status.

---

### Step 8: Survey Records & SSLR Verification
- **Input:**
  - Location Details + Survey Number.
- **Operation:**
  - Query Mojini portal (`bhoomojini.karnataka.gov.in`) for 11E survey sketch applications.
  - Fetch Akarband (total area vs Kharab uncultivable area) and Tippani field sketch references.
- **Output:** Land Area Reconciliation & Survey Sketch Documents.

---

### Step 9: GIS Geometry & Spatial Bounding
- **Input:**
  - Village Code + Survey Number.
- **Operation:**
  - Query Dishank / KSRSAC spatial cadastral map endpoints.
  - Retrieve vector polygon coordinates for the target survey plot (EPSG:4326 WGS84).
- **Output:** GeoJSON Polygon Feature representing plot boundary.

---

### Step 10: Interactive Map Visualization
- **Input:**
  - GeoJSON Polygon Feature + Satellite Basemap tiles (Esri / OpenStreetMap).
- **Operation:**
  - Render interactive GIS map with plot highlight, survey number label, neighboring survey numbers, and distance markers.
- **Output:** Interactive Web Map View component.

---

### Step 11: Evidence-Backed Tracing Report Generation
- **Input:**
  - Compiled outputs from Steps 1 through 10.
- **Operation:**
  - Compute **Evidence Match Score** (weighted score based on Name match confidence, RTC entry, Transaction deed link, Family Tree match, and Map alignment).
  - Generate comprehensive evidence report containing:
    1. Property Summary & Location
    2. Evidence Match Score & Fact Matrix
    3. Revenue Record Timeline (Bhoomi RTC & MR)
    4. Registered Transaction Chain (Kaveri EC)
    5. Lineage & Heirship Linkage
    6. Survey & Spatial Map Overlay
    7. Legal Distinction & Statutory Disclaimer
- **Output:** Downloadable PDF Evidence Report & Web Summary View.

---

## 3. Mandatory Legal & Statutory Disclaimer

Every generated report and screen must display the following legal boundary:

> **IMPORTANT NOTICE:**  
> This system provides an **evidence-based data discovery report** compiled from publicly accessible government revenue records, registration indices, survey maps, and user-provided inputs.  
> **This report DOES NOT constitute a legal title certificate or conclusive legal ownership guarantee.**  
> Under the Karnataka Land Revenue Act, 1964, revenue records (RTC) serve as proof of possession and tax liability, while legal title is derived from valid registered transfer instruments, unbroken succession, and court decrees. Users are advised to consult a qualified Advocate / Legal Practitioner before making financial or legal decisions.
