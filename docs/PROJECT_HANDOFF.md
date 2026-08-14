# Project Handoff

Welcome to the Ancestral Land Discovery & Mapping (Karnataka) project. This document is written directly for you—a developer taking over this codebase—to give you an unvarnished, transparent, and practical view of where this project stands, what actually works, what is only a demo simulation, where the blockers are, and how you should continue building.

---

## 1. What This Project Is

In Karnataka, tracing ancestral agricultural land currently requires manually jumping across disconnected government portals:
1. **Bhoomi**: Revenue records (RTC Pahani Form 16) showing khatedar names, survey/hissa numbers, extent, and land classification.
2. **Kaveri 2.0**: Department of Stamps & Registration (EC / Encumbrance Certificates, sale/partition deeds).
3. **Nadakacheri**: Caste and Income / Genealogical certificates (Vamsha Vruksha family lineage).
4. **Bhoo-Akarband / SSLR / Dishank**: Cadastral maps and parcel boundary geometry.

The goal of this system is to let a user search by an ancestor's name or a known property jurisdiction and automatically correlate their title chain, reconstruct ownership timelines, verify encumbrance, and map the cadastral parcel on an interactive GIS map.

---

## 2. Where Things Live

Here is how the repository is structured:

```
├── apps/
│   ├── api/                           # Python FastAPI Backend
│   │   ├── app/
│   │   │   ├── connectors/
│   │   │   │   ├── bhoomi/            # Real Bhoomi automation, navigator, parser, models, location harvester
│   │   │   │   └── kaveri/            # Kaveri connector scaffolding (mock-only)
│   │   │   ├── db/                    # SQLAlchemy async models & session
│   │   │   ├── gis/                   # GeoJSON exporter & KML generators
│   │   │   ├── routers/               # FastAPI endpoints (bhoomi, locations, timeline, family, etc.)
│   │   │   └── services/              # Resolution engine & lineage services
│   │   └── main.py                    # FastAPI entrypoint
│   └── web/                           # Next.js 14 App Router Frontend (Tailwind + Framer Motion)
│       └── app/
│           ├── components/
│           │   ├── CascadingSearchForm.tsx   # Dynamic location selector & survey input
│           │   ├── SearchableSelect.tsx      # Compact search dropdown for 32 districts
│           │   ├── RealRtcView.tsx           # Form 16 viewer for authentic Bhoomi results
│           │   ├── BhoomiCaptchaModal.tsx    # Live government CAPTCHA solver modal
│           │   ├── MapViewer.tsx             # MapLibre GL JS open-source map
│           │   ├── LandDiscoveryUI.tsx       # Main page container (Live vs Demo toggle)
│           │   └── ... (ResearchWorkspace, TimelineView, CandidateMatchList for demo)
│           ├── globals.css
│           ├── layout.tsx
│           └── page.tsx
├── docs/                              # Architecture, decisions, and handoff documentation
└── scripts/
    └── prewarm_locations_cache.py     # Script to harvest & cache all Karnataka districts & taluks
```

---

## 3. How The Application Works

### The Live Government Flow
```
User inputs District, Taluk, Hobli, Village, Survey No, Hissa
                            ↓
Frontend: CascadingSearchForm queries /api/v1/locations/...
(All 32 official districts & cascading taluks/hoblis/villages)
                            ↓
User clicks "Start Live Bhoomi Trace"
                            ↓
POST /api/v1/bhoomi/search
                            ↓
BhoomiNavigator spawns Chromium via Playwright
Navigates https://landrecords.karnataka.gov.in/service2/
Fills District → Taluk → Hobli → Village → Survey No → Surnoc → Hissa → Period → Year
Executes ASP.NET WebForm __doPostBacks
                            ↓
Bhoomi returns HTML Form 16 table (HTTP 200)
                            ↓
BhoomiParser extracts Column 9 Khatedars, Extent (Acres/Guntas), Khata No, Tax
                            ↓
POST /api/v1/bhoomi/submit-captcha
                            ↓
Frontend renders RealRtcView with authentic government data
```

---

## 4. What Currently Works

* **Authoritative Karnataka Location Hierarchy (`/api/v1/locations/...`)**:
  * Status: **WORKING & AUTHENTIC**.
  * Covers all 32 official Karnataka districts. Taluks, Hoblis, and Villages are dynamically loaded directly from the Bhoomi government service with official revenue codes.
* **Live Bhoomi RTC Form 16 Extraction (`BhoomiNavigator` + `BhoomiParser`)**:
  * Status: **WORKING & AUTHENTIC**.
  * Successfully connects to `https://landrecords.karnataka.gov.in/service2/`, runs WebForm postbacks, and extracts Column 9 recorded owners and extent without any synthetic mock fallback.
* **Compact Searchable Dropdown UI (`SearchableSelect.tsx`)**:
  * Status: **WORKING**.
  * Replaced native full-screen `<select>` dropdowns with an in-card popover (224px height max) featuring instant text search filtering.
* **Free Open-Source GIS Map (`MapViewer.tsx`)**:
  * Status: **WORKING**.
  * MapLibre GL JS with CartoDB Dark Matter, OpenStreetMap, and Esri Satellite raster tiles (100% free, zero Google Maps API keys or credit cards needed).
* **Demo Simulation Mode**:
  * Status: **WORKING (ISOLATED)**.
  * Provides a complete offline walkthrough of ancestral lineage matching, multi-generation ownership timeline, and document modal previews for investor/stakeholder demos.

---

## 5. What Is Demo Only

The following items are **simulated demo features** and must **NEVER** be confused with real government data:
1. **Candidate Match List (`CandidateMatchList.tsx`)**: Demo-only algorithm that generates plausible matching family records when searching by name in demo mode.
2. **Genealogical Lineage Graph (`FamilyTreeView.tsx`)**: Demo visualization of Nadakacheri Vamsha Vruksha.
3. **Ownership Timeline (`TimelineView.tsx`)**: Demo historical transaction cards (1958 Mysore Inam Abolition $\rightarrow$ 1974 Land Reforms $\rightarrow$ 2004 Division).
4. **Cadastral Boundary Polygon in Demo Mode**: Fixed polygon coordinates placed around Palahalli/Mandya for visualization.

---

## 6. Real Data Status

| Government Source | Intended Use | Current Status | Actually Verified? | Main Blocker / Reality |
|---|---|---|---|---|
| **Bhoomi (RTC / Form 16)** | Current Owner, Extent, Khata, Land Class | **WORKING** | **YES** (Tested live against Mandya/Palahalli) | None. Direct public HTML extract works on `service2`. |
| **Bhoomi (Mutation MR)** | Historical order numbers & transaction types | **PARTIAL** | **NO** | MR extract endpoint requires navigating `MRRedirect.aspx`. Scaffolding regex parser exists in `parser.py`. |
| **Kaveri 2.0** | Encumbrance (EC Form 15/16), Registered Deeds | **MOCK ONLY** | **NO** | `KaveriConnector` returns mock mock transactions. Kaveri 2.0 requires citizen OTP login. |
| **SSLR / Dishank / Mojini** | Cadastral parcel polygon geometry | **NOT IMPLEMENTED** | **NO** | Bhoomi RTC only contains text acres/guntas, not GeoJSON polygon boundaries. |
| **Nadakacheri** | Vamsha Vruksha (Family Tree / Lineage) | **NOT IMPLEMENTED** | **NO** | No live API exists; certificates are PDF extracts. |

---

## 7. The Real-Data Problem (Honest Assessment)

* **What happens when someone enters real data today?**
  * If the user enters a **real Karnataka jurisdiction** (e.g. Mandya $\rightarrow$ Srirangapatna $\rightarrow$ Belagola $\rightarrow$ Palahalli $\rightarrow$ Sy 45) in **Live API Mode**, the application **actually talks to the live Bhoomi portal** and displays the **real registered khatedars and exact acreage**.
  * However, if the user enters only a person's **name** (e.g., *"Syed Yaseen"*), Bhoomi does not support statewide name searching; Bhoomi strictly indexes land by **District $\rightarrow$ Taluk $\rightarrow$ Hobli $\rightarrow$ Village $\rightarrow$ Survey Number**. Name-based discovery requires scanning mutation indices or Kaveri parties, which is not yet automated.
  * The **parcel boundary polygon** displayed on the map in demo mode is **synthetic**. Bhoomi Form 16 gives text area (`2020 Acres 8 Guntas`), but does **not** give geographic coordinates. Real boundary polygons must come from Dishank / Mojini KML sketches.

---

## 8. GIS / Map Status

* **Mapping Engine**: MapLibre GL JS (v4.7.1) — 100% open-source.
* **Basemaps**:
  * Dark Matter: CartoDB Vector Raster tiles (`https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json`)
  * Standard: OpenStreetMap standard tiles
  * Satellite: Esri World Imagery
* **Parcel Geometry Reality**:
  * In **Demo Mode**: The parcel polygon is a hardcoded mock GeoJSON ring around Palahalli village coordinates.
  * In **Live Mode**: The system does **not** generate fake polygons. It accurately indicates that cadastral geometry is not yet retrieved from the survey department.

---

## 9. Known Problems & Priority

1. **[HIGH] Cadastral Geometry Pipeline Missing**:
   * Need to integrate SSLR Mojini / Dishank WMS/WFS map services to convert Survey Number $\rightarrow$ actual GeoJSON boundary polygon.
2. **[HIGH] Kaveri 2.0 Integration is Mock Scaffolding**:
   * Kaveri 2.0 requires OTP authentication; automated EC fetching requires an active citizen session relay.
3. **[MEDIUM] Mutation Register (MR) Live Extraction**:
   * Mutation lookup is not yet automated against `MRRedirect.aspx`.
4. **[LOW] Rate Limiting on Bhoomi**:
   * Rapid sequential automated requests to `service2` can trigger IP throttling from the government server.

---

## 10. What To Work On Next (Recommended Order)

1. **Bhoomi Mutation Extract**: Wire `apps/api/app/connectors/bhoomi/navigator.py` to navigate `MRRedirect.aspx` and extract real mutation history cards.
2. **Dishank / Mojini Geometry Connector**: Build a connector for `https://rdservices.karnataka.gov.in/BhoomiMaps/` or `https://ksrsac.karnataka.gov.in/dishank` to retrieve authentic survey sketch polygons.
3. **Kaveri 2.0 Citizen Session Relay**: Implement Kaveri OTP input modal to enable genuine EC Form 15 deed extraction.
4. **Multi-Property Resolution Engine**: Build name-to-survey cross-referencing across village indices.

---

## 11. Things Future Developers Must Be Careful About

* **DO NOT Add Fake Fallbacks to Live Mode**: Never re-introduce `_generate_synthetic_html()` or hardcoded CAPTCHA strings (`"7X9K2B"`). If government queries fail, show an honest error message.
* **DO NOT Confuse Village Center with Parcel Geometry**: A village coordinate `[76.689, 12.421]` is just a map center point, not a parcel boundary polygon.
* **ASP.NET PostBack Quirks**: On `landrecords.karnataka.gov.in`, dropdowns rely on ASP.NET `__doPostBack`. Do not use standard Playwright `select_option` on elements that have temporary `disabled` attributes; use the JavaScript-assisted dispatcher in `navigator.py`.
* **Keep Location Cache Warm**: Use `scripts/prewarm_locations_cache.py` to keep the location cache populated so dropdowns load instantly.

---

## 12. How To Run The Project

### 1. Start FastAPI Backend (Port 8000)
```bash
python -m uvicorn apps.api.main:app --host 127.0.0.1 --port 8000
```
* Interactive API Documentation: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 2. Start Next.js Frontend (Port 3000)
```bash
cd apps/web
npm run dev
```
* Web Application: [http://localhost:3000](http://localhost:3000)

---

## 13. How To Continue Development

* **If you are starting today**:
  1. Verify the location API is healthy: `curl http://127.0.0.1:8000/api/v1/locations/districts`
  2. Open `http://localhost:3000`, switch to **LIVE BHOOMI API MODE**, select **MANDYA $\rightarrow$ SRIRANGAPATNA $\rightarrow$ BELAGOLA $\rightarrow$ PALAHALLI $\rightarrow$ Survey 45 $\rightarrow$ Hissa 1**, and verify that the real Form 16 table loads.
  3. Start implementing the SSLR Dishank geometry connector in `apps/api/app/gis/`.

---

## 14. Current Limitations

1. **Statewide Name Search**: Bhoomi requires knowing the village and survey number. Searching purely by an ancestor's name across all Karnataka villages is not supported natively by government infrastructure without crawling village indices.
2. **Kaveri 2.0**: Unauthenticated public EC lookup is restricted by the government; citizen OTP login is mandatory.
3. **Cadastral Boundaries**: Real parcel polygons require Dishank GIS layer alignment which is currently in progress.

---

## 15. Final Summary

The repository has been cleaned of all temporary scratch scripts and dead code. The **Bhoomi RTC retrieval** and **32-District Authoritative Location Hierarchy** are **100% genuinely live and verified**. The **Demo Mode** is cleanly isolated for presentation. Future work should focus directly on **SSLR Dishank geometry** and **Kaveri 2.0 deed extraction**.
