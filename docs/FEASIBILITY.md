# Feasibility Analysis & Technical Risks: Ancestral Land Discovery System

This document outlines the technical feasibility, automation classification, major risks, and manual-upload fallback requirements for building an AI-assisted ancestral land tracing system in Karnataka.

---

## 1. Automation Feasibility Classification

```
                  ┌─────────────────────────────────────────┐
                  │           SYSTEM AUTOMATION            │
                  └────────────────────┬────────────────────┘
                                       │
        ┌──────────────────────────────┼──────────────────────────────┐
        ▼                              ▼                              ▼
┌───────────────┐              ┌───────────────┐              ┌───────────────┐
│     FULL      │              │    PARTIAL    │              │  HUMAN ONLY   │
│  AUTOMATABLE  │              │  AUTOMATABLE  │              │ (OFFLINE/FIELD│
└───────┬───────┘              └───────┬───────┘              └───────┬───────┘
        │                              │                              │
        ├─ Location Form Navigation    ├─ Bhoomi RTC Fetching         ├─ Physical Index II Search
        ├─ Dishank Lat/Long BBox       ├─ Kaveri EC Generation        ├─ Handwritten Deed OCR
        ├─ e-Swathu / e-Aasthi PID     ├─ Mojini 11E PDF Fetch        ├─ Boundary Stone Disputes
        └─ PDF Report Generation       └─ Nadakacheri Status Check    └─ Tahsildar Court Files
```

---

### A. Realistic Fully Automatable Components

These components rely on predictable web structures, public query endpoints without OTP gates, or client-side algorithms:

1. **Location Hierarchy Navigation:**
   - Automated mapping of District -> Taluk -> Hobli -> Village code trees for all 31 districts of Karnataka.
2. **Dishank GIS Cadastral Overlay:**
   - Converting Survey Numbers into bounding box GIS queries to display plot boundaries on interactive Leaflet/OpenLayers maps (using EPSG:4326 WGS84).
3. **Urban PID / e-Khata Verification:**
   - Automated lookup on BBMP e-Aasthi and RDPR e-Swathu portals given a PID or Property Number.
4. **Data Normalization & Transliteration Pipeline:**
   - Standardizing Kannada text extracted from RTC HTML tables into normalized English phonetics (e.g., matching "ಗೌಡ" -> "Gowda", "ರಾಮಯ್ಯ" -> "Ramaiya").
5. **Cross-Record Matching Engine:**
   - Heuristic probabilistic matching linking person identity -> survey number -> transaction entries -> EC document IDs.
6. **Evidence Report Generator:**
   - Automatically assembling verified facts, record snippets, map overlays, disclaimers, and confidence scores into a clean, downloadable PDF report.

---

### B. Partially Automatable Components (Requires User Intervention / Human-in-the-Loop)

These components can be driven programmatically via headless browser automation, but require real-time human inputs due to anti-bot measures or security gates:

1. **Bhoomi RTC & MR Fetching (CAPTCHA Gate):**
   - **Automation Role:** Form population, navigation, HTML table extraction, PDF downloading.
   - **User Input Required:** Solving visual CAPTCHA challenges presented during request execution (or integrating an OCR/CAPTCHA solver service).
2. **Kaveri 2.0 Document & EC Search (OTP + CAPTCHA Gate):**
   - **Automation Role:** Automated session state maintenance, document index parsing, party name query execution.
   - **User Input Required:** Entering Mobile OTP received on user's phone for Kaveri citizen login and solving CAPTCHA challenges.
3. **Mojini 11E Survey Sketch Download:**
   - **Automation Role:** Searching application numbers, downloading vector PDF sketches.
   - **User Input Required:** Solving CAPTCHA prompts.
4. **Nadakacheri Family Tree / Legal Heir Status Verification:**
   - **Automation Role:** Querying GSC reference numbers, pulling attestation records.
   - **User Input Required:** User must provide their Nadakacheri Application Number or submit an affidavit scan.

---

### C. Components Requiring Human / Offline Intervention

These tasks cannot be automated digitally and require offline physical visits or human legal expertise:

1. **Pre-2001 Revenue Records (Legacy Pahanis / Khatuni):**
   - Revenue records prior to Bhoomi digitization (2001) exist only as physical paper registers in Taluk Office record rooms (*Taluk Sheristedar Archives*).
2. **Pre-2004 Sub-Registrar Index Searches:**
   - Registered transactions prior to Kaveri digitization (2004) require physical inspection of **Index II Registers** at the local Sub-Registrar Office (SRO).
3. **Interpretation of Handwritten Legacy Deeds (Modi / Old Kannada Script):**
   - Colonial-era deeds, *Royal Sanads*, and pre-1980 registered documents are handwritten in archaic Kannada scripts or regional administrative dialects.
4. **Ground Boundary Verification & Encroachment Resolution:**
   - Physical boundary measurement by a Licensed Surveyor using Total Station / DGPS to resolve discrepancy between Tippani field measurement and ground possession.
5. **Disputed Legal Heirship & Civil Court Litigation:**
   - Determining contested heirship without an undisputed *Vamsha Vruksha* requires a Civil Court Partition Suit (*OS*) decree or Testamentary Succession Certificate.

---

## 2. Recommended Manual-Upload Fallbacks

To ensure system usability when government portals block bots or when legacy records are unavailable online, the platform **MUST** implement a structured manual-upload fallback system:

| Record Category | User Upload Document | Parsing & Intelligence Action |
| :--- | :--- | :--- |
| **Revenue Record Fallback** | Physical RTC / Pahani PDF or Scan | OCR text extraction, parse Column 9 (Owner), Column 10 (Extent), Column 11 (Mortgage/Liabilities). |
| **Transaction Record Fallback** | Physical Sale Deed / Partition Deed PDF | OCR extraction of Document No, Registration Year, SRO Name, Seller/Buyer names, Property Schedule boundaries. |
| **Encumbrance Fallback** | Offline Encumbrance Certificate (Form 15/16) | Extract table of historical encumbrances, registration numbers, and dates. |
| **Family Identity Fallback** | Notarized Vamsha Vruksha Affidavit / Legal Heir Cert | Extract family tree hierarchy node structure (Ancestors -> Children -> Heirs). |
| **Survey Fallback** | Physical Tippani Copy / 11E Sketch Scan | Image cropping, display in report, manual plot boundary digitizer tool. |

---

## 3. Major Technical Risks & Mitigation Strategies

### Risk 1: Aggressive Anti-Bot Mechanisms (CAPTCHAs, WAFs, Cloudflare, IP Bans)
- **Impact:** High. Government portals (Bhoomi, Kaveri) frequently update CAPTCHA algorithms, block AWS/GCP data center IP blocks, and implement Cloudflare bot shields.
- **Mitigation:**
  - Implement a **Human-in-the-Loop (HITL)** UI component where CAPTCHA images are relayed to the user's screen in real time to solve.
  - Support user session injection (allowing users to log into Kaveri in their browser and import cookies/session tokens).
  - Prioritize user manual uploads when automated scraping encounters persistent IP blocks.

### Risk 2: Kannada Script Name Matching & Transliteration Ambiguity
- **Impact:** High. A person's name may appear as `ರಾಮಯ್ಯ` in RTC, `Ramaiah` in Aadhar, `K. Ramappa` in Kaveri deed, and `Ramagowda` in local village parlance. Standard exact string matching will produce zero hits.
- **Mitigation:**
  - Implement a **Kannada Phonetic & Transliteration Engine** utilizing Double Metaphone algorithms adapted for Dravidian phonetics, combined with fuzzy string matching (Levenshtein distance & Jaro-Winkler).
  - Maintain a Karnataka honorifics/patronymics dictionary (e.g., removing prefixes/suffixes like *Gowda, Patel, Hegde, Rao, Katti, Avaru* during matching).

### Risk 3: Disconnect Between Bhoomi Survey Numbers & Kaveri Transaction Schedules
- **Impact:** Medium-High. Registered sale deeds in Kaveri often use outdated survey numbers (e.g., Sy No 45) recorded before a government *Phodi* (land sub-division) split the plot into Sy No 45/1, 45/2, 45/3P in Bhoomi.
- **Mitigation:**
  - Store a parent-child sub-division tree for survey numbers.
  - Match Kaveri transaction schedules using both parent survey number and spatial boundary neighbor descriptions.

### Risk 4: Lack of Direct Geo-Coordinates in Bhoomi Text Records
- **Impact:** Medium. Bhoomi RTC provides area (e.g., 2 Acres 14 Guntas), but zero GPS coordinates.
- **Mitigation:**
  - Bridge Bhoomi survey numbers to Dishank GIS layers and SSLR Revenue Village Maps to extrapolate spatial polygon bounding boxes.

---

## 4. Legal & Domain Distinction Framework

```
                          ┌──────────────────────────────────────┐
                          │   ANCESTRAL LAND TRACING EVIDENCE    │
                          └──────────────────┬───────────────────┘
                                             │
      ┌──────────────────────────────────────┼──────────────────────────────────────┐
      ▼                                      ▼                                      ▼
┌───────────────────────────┐  ┌───────────────────────────┐  ┌───────────────────────────┐
│     REVENUE RECORDS       │  │  REGISTERED TRANSACTIONS  │  │   FAMILY & HEIRSHIP INFO  │
│   (Possession & Tax)      │  │    (Title Transfers)     │  │   (Lineage & Identity)    │
├───────────────────────────┤  ├───────────────────────────┤  ├───────────────────────────┤
│ • Bhoomi RTC / Pahani     │  │ • Kaveri Sale Deeds       │  │ • Nadakacheri Family Tree │
│ • Mutation Register (MR)  │  │ • Partition / Gift Deeds  │  │ • Legal Heir Certificate  │
│ • Mutation Status         │  │ • Encumbrance Cert (EC)   │  │ • Death / Birth Certs     │
│ • Revenue Tax Receipts    │  │ • Registered Mortgages    │  │ • Civil Court Decrees     │
└─────────────┬─────────────┘  └─────────────┬─────────────┘  └─────────────┬─────────────┘
              │                              │                              │
              └──────────────────────────────┼──────────────────────────────┘
                                             ▼
                              ┌─────────────────────────────┐
                              │    EVIDENCE-BASED REPORT    │
                              ├─────────────────────────────┤
                              │  "Record appears to match   │
                              │  based on available facts"  │
                              │                             │
                              │ ❌ NEVER STATING:           │
                              │ "You legally own this plot" │
                              └─────────────────────────────┘
```

### Mandatory Legal Disclaimer Rules for the System
1. **RTC is NOT Conclusive Title:** Under the Karnataka Land Revenue Act, 1964, the RTC is a record of land revenue liability and prima facie evidence of possession, NOT absolute proof of title. Conclusive title requires verifying registered deeds in Kaveri.
2. **Language Mandate:**
   - **PERMITTED:** *"This record appears to match the ancestor based on available revenue entries, registered deed history, and survey data."*
   - **PROHIBITED:** *"You legally own this property"* or *"This land is guaranteed to be your inheritance."*
