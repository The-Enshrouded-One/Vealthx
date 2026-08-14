# System Status

Last Updated: August 2026

## Working & Verified
- **Bhoomi RTC Form 16 Live Extraction**: Automated Playwright session against `https://landrecords.karnataka.gov.in/service2/`. Extracts authentic Column 9 owners, acreage, and khata number.
- **Authoritative Location Hierarchy (32 Districts)**: Dynamic cascading District $\rightarrow$ Taluk $\rightarrow$ Hobli $\rightarrow$ Village API (`/api/v1/locations/...`) with disk-backed JSON cache.
- **Compact Searchable UI**: Responsive in-card popover dropdowns (`SearchableSelect.tsx`) with search filtering across all Karnataka locations.
- **Open-Source Map**: MapLibre GL JS with free CartoDB Dark Matter, OSM, and Esri Satellite raster tiles (zero Google API keys).
- **Demo Mode**: Offline walkthrough mode for investor/stakeholder presentation.

## Partially Implemented
- **Bhoomi Mutation Extract (MR)**: Scaffolding parser exists in `parser.py`; live automation on `MRRedirect.aspx` needs endpoint wiring.
- **Database Persistence**: SQLAlchemy models defined for RTC and Mutation records; works with or without PostgreSQL connected.

## Mock / Demo Only
- **Kaveri 2.0 Connector**: Returns simulated registered deed transactions (Form 15/16).
- **Nadakacheri Vamsha Vruksha**: Visual family lineage graph is currently driven by demo data.
- **Cadastral Boundary Polygon**: Demo parcel geometry is hardcoded for Palahalli; live geometry requires Dishank integration.

## Not Implemented Yet
- **SSLR Dishank / Mojini GIS Vector Layer**: Translating Survey No into real WGS84 GeoJSON parcel boundary coordinates.
- **Kaveri Citizen OTP Relay**: Real Kaveri 2.0 deed extraction with user OTP relay.

## Current Priority
1. Connect Dishank / Mojini cadastral vector geometry to MapViewer.
2. Automate Bhoomi Mutation Register (MR) extraction.
3. Build Kaveri 2.0 citizen OTP session bridge.
