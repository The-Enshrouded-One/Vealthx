# Architecture Decision Records (ADRs)

This document records the key architectural, technical, and domain design decisions made for the Ancestral Land Discovery & Mapping system.

---

## ADR-001: Separation of Revenue Records and Legal Title Instruments

### Context
In Karnataka land administration, citizens frequently confuse Bhoomi RTC (Pahani) records with legal title. However, under the Karnataka Land Revenue Act, 1964, an RTC is a revenue record of possession and land tax assessment, NOT a conclusive legal title guarantee. Legal title is established through registered deeds (Kaveri 2.0) combined with unbroken succession and revenue mutation.

### Decision
The system architecture will strictly separate **Revenue Records** (Bhoomi RTC, MR), **Registered Transactions** (Kaveri Sale/Partition Deeds, EC), and **Lineage Information** (Nadakacheri Family Tree). The system output will synthesize these facts into an **Evidence-Based Discovery Report** and will NEVER output absolute legal ownership assertions (e.g., prohibiting statements like *"You legally own this plot"*).

### Status
**Approved & Implemented in Specifications**

---

## ADR-002: Human-in-the-Loop (HITL) Architecture for Portal CAPTCHAs & OTPs

### Context
Karnataka government portals (Bhoomi, Kaveri 2.0, Mojini, Nadakacheri) employ visual CAPTCHAs, rate limiting, IP security filters, and SMS OTP authentication (Kaveri citizen login). Attempting to bypass or auto-solve these gates via unauthorized third-party OCR services risks IP bans, unreliable breaking changes, and legal terms-of-service violations.

### Decision
Architect a **Human-in-the-Loop (HITL)** relay system. The Playwright automation backend executes all navigation, form selection, and HTML extraction tasks, but pauses when encountering CAPTCHAs or OTP gates. It relays the CAPTCHA image or OTP prompt to the user's web frontend in real time via WebSockets/REST modal UI. Once the user submits the code, the backend browser context resumes execution.

### Status
**Approved**

---

## ADR-003: Selection of FastAPI (Python) for Backend Services

### Context
The backend engine requires rich spatial GIS capabilities (GeoPandas, Shapely, PyProj), high-performance asynchronous I/O for browser automation (Playwright Python async), and data science libraries for Dravidian phonetic matching.

### Decision
Use **FastAPI (Python 3.11+)** as the primary backend framework. FastAPI provides native async support, Pydantic data validation, automatic OpenAPI documentation, and seamless integration with Python's GIS ecosystem.

### Status
**Approved**

---

## ADR-004: PostGIS for Spatial Parcel Storage & Coordinate Reference Systems

### Context
Land parcel geometries from Dishank GIS and SSLR maps must be stored, spatially indexed, and rendered on interactive web maps alongside satellite imagery tiles. Standard web maps (Leaflet/MapLibre) use EPSG:3857 (Web Mercator) or EPSG:4326 (WGS84 Lat/Long), while survey maps may use local grids.

### Decision
Standardize the database persistence layer on **PostgreSQL with PostGIS extension**. Store all geometries in **EPSG:4326 (WGS84)** and use PostGIS spatial functions (`ST_Intersects`, `ST_Area`, `ST_Centroid`) for spatial joins and area verification.

### Status
**Approved**

---

## ADR-005: Custom Dravidian / Kannada Transliteration & Phonetic Engine

### Context
Names in Karnataka land records appear in both Kannada Unicode text (`ರಾಮಯ್ಯ`) and English transliterations (`Ramaiah`, `Ramappa`, `Ramagowda`). Standard English algorithms (Soundex / Metaphone) fail on South Indian name structures and honorific suffixes.

### Decision
Implement a specialized **Kannada Phonetic Matcher** combining Kannada Unicode script normalization, Dravidian Double Metaphone, and Levenshtein distance scoring. Maintain a dictionary of Karnataka honorifics (*Gowda, Hegde, Patel, Rao, Katti*) to strip or weigh suffixes appropriately during matching.

### Status
**Approved**

---

## ADR-006: Manual Upload Fallback Strategy for Legacy & Blocked Records

### Context
Digitization of Karnataka land records covers post-2001 RTCs and post-2004 Kaveri deeds. Pre-digitization historical deeds (pre-2004) and pre-2001 Pahanis are not available via web automation. Additionally, anti-bot mechanisms may occasionally block online scraping.

### Decision
Build a robust **Manual Document Upload Fallback** framework into the discovery workflow. Users can upload PDF/JPEG scans of legacy deeds, paper RTCs, EC Form 15 copies, or notarized *Vamsha Vruksha* affidavits. The system will run Tesseract OCR / PDF parsers to ingest user-supplied documents into the discovery pipeline.

### Status
**Approved**
