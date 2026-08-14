# Ancestral Land Discovery & Mapping — Karnataka

> **STATUTORY DISCLAIMER:**
> *This application is an evidence-backed land-record discovery and research aid. It does not establish, confirm, or determine legal ownership. Official records and qualified legal/revenue authorities must be consulted for legal title conclusions.*

---

## Overview

The **Ancestral Land Discovery & Mapping System for Karnataka** is an integrated engine designed to assist users in tracing ancestral land holdings across Karnataka. It synthesizes evidence across **Bhoomi RTC/Pahani extracts**, **Mutation Register (MR) orders**, **Kaveri 2.0 registered deeds**, **Nadakacheri AJSK Vamsha Vruksha heirship attestations**, and **SSLR/Dishank cadastral survey maps**.

---

# How to Run the Project

This guide provides step-by-step instructions for running the application locally using standard developer CLI tools.

---

## Prerequisites

Before starting, ensure you have the following software installed on your system:

- **Node.js:** `v18.0+` or `v20.0+`
- **npm:** `v9.0+`
- **Python:** `v3.11+`
- **PostgreSQL (Optional for live DB persistence):** Local PostgreSQL 14+ with PostGIS 3.0+ extension. (By default, the application runs out-of-the-box in **Demo Mode** without external DB setup).

---

## Environment Setup

Copy the environment configuration template:

```bash
cp .env.example .env
```

### Environment Variable Matrix

| Variable | Description |
| :--- | :--- |
| `APP_NAME` | Application display title. |
| `ENVIRONMENT` | Execution mode (`development` or `production`). |
| `SECRET_KEY` | Secret key for session encryption. |
| `DATABASE_URL` | PostgreSQL connection string (`postgresql+asyncpg://postgres:postgres@localhost:5432/vealthx_db`). |
| `NEXT_PUBLIC_API_URL` | URL of the FastAPI backend service (`http://localhost:8000`). |

---

## Open-Source Mapping Stack (MapLibre GL JS)

The application uses **MapLibre GL JS** paired with open/free geographic basemap providers. It requires **zero API keys, zero cloud billing accounts, and zero credit cards**.

### Supported Free Basemaps:
1. **Dark Canvas (Default)**: Powered by CartoDB Dark Matter vector/raster tiles for a sleek, high-contrast obsidian research interface.
2. **OSM Streets**: Standard OpenStreetMap cartographic tile layer with full road, village, and landmark labels.
3. **Satellite Imagery**: Free high-resolution aerial imagery powered by Esri World Imagery.

### Cadastral Polygon Architecture:
- Government survey coordinates are reprojected by the backend into **WGS84 (EPSG:4326)**.
- Rendered natively on the MapLibre canvas with auto-fit bounds, hover state micro-interactions, survey/hissa labels, and deep inspection panels.

## Step 1: Start the Backend Service (FastAPI)

1. Navigate to the backend directory or root directory:
   ```bash
   cd apps/api
   ```
2. Activate your virtual environment and install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the FastAPI server using `uvicorn`:
   ```bash
   python -m uvicorn apps.api.main:app --host 0.0.0.0 --port 8000 --reload
   ```
   - **Backend URL:** `http://localhost:8000`
   - **Interactive Swagger API Docs:** `http://localhost:8000/docs`

---

## Step 2: Start the Web Frontend (Next.js)

1. Open a new terminal and navigate to the web directory:
   ```bash
   cd apps/web
   ```
2. Install frontend packages:
   ```bash
   npm install
   ```
3. Start the Next.js development server:
   ```bash
   npm run dev
   ```
   - **Web UI:** `http://localhost:3000` (or `http://localhost:3001`)

---

## Running Automated Tests

### Backend Test Suite (Pytest)
Run the 18-suite Pytest backend test across security, entity resolution, GIS pipeline, and title-chain modules:

```bash
python -m pytest apps/api/tests/test_security.py apps/api/tests/test_resolution.py apps/api/tests/test_gis.py apps/api/tests/test_title_chain.py
```

### Frontend Type & Build Check
Verify Next.js TypeScript definitions and production bundle compilation:

```bash
cd apps/web
npm run build
```

---

## Architecture Summary

```
                  ┌─────────────────────────────────────────┐
                  │       Next.js Web Frontend (3000)       │
                  │   Cascading Form • Map • Workspace UI   │
                  └────────────────────┬────────────────────┘
                                       │ HTTP API
                                       ▼
                  ┌─────────────────────────────────────────┐
                  │       FastAPI Backend Server (8000)     │
                  │   Title-Chain • GIS • Entity Resolution │
                  └────────────────────┬────────────────────┘
                                       │
           ┌───────────────────────────┼───────────────────────────┐
           ▼                           ▼                           ▼
┌────────────────────┐      ┌────────────────────┐      ┌────────────────────┐
│ Bhoomi RTC / MR    │      │ Kaveri 2.0 SRO     │      │ Dishank GIS Maps   │
│ Land Records       │      │ Registered Deeds   │      │ WGS84 Polygons     │
└────────────────────┘      └────────────────────┘      └────────────────────┘
```
