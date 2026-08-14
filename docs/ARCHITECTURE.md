# System Architecture Specification

This document details the high-level architecture, module design, security boundaries, and data processing pipelines for the Ancestral Land Discovery & Mapping system.

---

## 1. High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER (Next.js 14)                        │
│                                                                         │
│  ┌──────────────────────┐  ┌─────────────────────┐  ┌────────────────┐  │
│  │ Discovery Wizard UI  │  │ Interactive Map View│  │ HITL Modal     │  │
│  │ (Form Input & Flow)  │  │ (MapLibre / Leaflet)│  │ (CAPTCHA / OTP)│  │
│  └──────────┬───────────┘  └──────────┬──────────┘  └───────┬────────┘  │
└─────────────┼─────────────────────────┼─────────────────────┼───────────┘
              │ REST / WebSocket        │ Vector Tiles / GeoJSON
              ▼                         ▼                     │ Relay State
┌─────────────────────────────────────────────────────────────┴───────────┐
│                        API GATEWAY (FastAPI)                            │
│                                                                         │
│  ┌──────────────────────┐  ┌─────────────────────┐  ┌────────────────┐  │
│  │ Location Service     │  │ Tracing Workflow    │  │ Report Engine  │  │
│  │ (31 District Tree)   │  │ State Machine       │  │ (PDF Compiler) │  │
│  └──────────┬───────────┘  └──────────┬──────────┘  └───────┬────────┘  │
└─────────────┼─────────────────────────┼─────────────────────┼───────────┘
              │                         │                     │
              ▼                         ▼                     ▼
┌───────────────────────────┐ ┌───────────────────┐ ┌─────────────────────┐
│  AUTOMATION SUBSYSTEM     │ │ ENTITY RESOLUTION │ │   GIS SPATIAL       │
│  (Playwright Drivers)     │ │   & PHONETICS     │ │     ENGINE          │
├───────────────────────────┤ ├───────────────────┤ ├─────────────────────┤
│ • Bhoomi Scraper & Parser │ │ • Kannada Unicode │ │ • Dishank Geometry  │
│ • Kaveri 2.0 Session Mgr  │ │ • Double Metaphone│ │ • GeoPandas/Shapely │
│ • Mojini 11E Fetcher      │ │ • Levenshtein     │ │ • EPSG:4326 PostGIS │
└─────────────┬─────────────┘ └─────────┬─────────┘ └─────────┬───────────┘
              │                         │                     │
              └─────────────────────────┼─────────────────────┘
                                        ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                   PERSISTENCE LAYER (PostgreSQL + PostGIS)              │
│                                                                         │
│  ┌──────────────────┐  ┌─────────────────┐  ┌────────────────────────┐  │
│  │ Persons & Lineage│  │ Revenue & Deeds │  │ Spatial Parcel Vectors │  │
│  └──────────────────┘  └─────────────────┘  └────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Frontend Architecture (`apps/web`)

- **Framework:** Next.js 14 using App Router (`/app`).
- **Styling & UI:** TailwindCSS, Lucide-React icons, Radix UI primitives.
- **State Management:** Zustand for wizard workflow state and CAPTCHA/OTP modal triggers.
- **Interactive Mapping:** MapLibre GL JS / Leaflet.js with dynamic GeoJSON layer rendering.
- **Human-in-the-Loop (HITL) Relay Component:** Real-time modal wrapper that listens for backend automation events requiring human intervention (CAPTCHA challenge images or SMS OTP entry prompts).

---

## 3. Backend API Architecture (`apps/api`)

- **Framework:** FastAPI (Python 3.11+) with asynchronous request handling (`async/await`).
- **ORM & Database Client:** SQLAlchemy 2.0 Async Session + GeoAlchemy2 for PostGIS integration.
- **Task Management:** Async background jobs managed via Python `asyncio` tasks / Celery for browser automation runs.
- **API Structure:**
  - `/api/v1/location`: District, Taluk, Hobli, Village tree lookup.
  - `/api/v1/trace`: Main discovery session workflow execution and state status.
  - `/api/v1/relay`: WebSockets / REST endpoints for Human-in-the-Loop CAPTCHA/OTP submission.
  - `/api/v1/gis`: GeoJSON parcel boundary vector endpoints.
  - `/api/v1/report`: PDF export endpoints.

---

## 4. Automation & Scraping Subsystem

- **Engine:** Playwright (Python async API).
- **Stealth Strategy:** Configured browser contexts with custom User-Agent rotation, canvas fingerprint masking, and dynamic wait times.
- **Session & Authentication Management:**
  - **Bhoomi:** Anonymous sessions with dynamic image CAPTCHA capture relayed to frontend.
  - **Kaveri 2.0:** Citizen portal session maintenance requiring SMS OTP entry relayed from user UI.
- **Parsers:** Beautiful Soup 4 + lxml for parsing complex Kannada HTML table structures into validated Pydantic models.

---

## 5. Entity Resolution & Phonetic Engine

- **Transliteration Module:** Maps Kannada Unicode script characters to standard English Romanization schemas (IAST / ISO 15919).
- **Phonetic Matching:** Customized **Dravidian Double Metaphone** algorithm tuned for South Indian name patterns (handling silent vowels, aspirated consonants, and regional honorific suffixes like `-gowda, -hegde, -rao`).
- **Fuzzy Scoring:** Combined weighted scoring engine using Levenshtein distance, Token Sort Ratio, and Jaro-Winkler distance to rank name match probabilities.

---

## 6. GIS & Spatial Engine

- **Spatial Stack:** PostGIS, GeoPandas, Shapely, PyProj.
- **Coordinate Reference Systems (CRS):**
  - Storage & GeoJSON API standard: **EPSG:4326 (WGS84)**
  - Web Map Tile standard: **EPSG:3857 (Web Mercator)**
- **Polygon Extractor:** Converts Dishank WMS responses / survey map vector boundaries into clean GeoJSON MultiPolygon features.
- **Spatial Calculations:** Automated calculation of plot area in Acres-Guntas from polygon geometry to cross-verify against Bhoomi Column 10 recorded extents.

---

## 7. Security & Privacy Architecture

- **PII Protection:** User search queries and family tree data are encrypted at rest using AES-256.
- **Credential Storage:** Temporary citizen portal sessions/cookies are kept in ephemeral memory and discarded immediately after trace completion.
- **Data Minimization:** No mass harvesting of citizen land records; requests are strictly executed on-demand based on explicit user input.
