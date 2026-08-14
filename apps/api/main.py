"""
Ancestral Land Discovery & Mapping — Karnataka Backend API
"""

import sys
import asyncio

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apps.api.app.db.session import AsyncSessionLocal, engine, Base
from apps.api.app.routers import locations, bhoomi, kaveri, timeline, family, gis, resolution, tracing, reports
from apps.api.app.seed.seed_locations import seed_karnataka_locations


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application startup and shutdown events.
    """
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        async with AsyncSessionLocal() as session:
            try:
                await seed_karnataka_locations(session)
            except Exception as e:
                print(f"Warning: Location seeding skipped: {e}")
    except Exception as e:
        print(f"Notice: Database connection skipped or unavailable: {e}")

    yield


app = FastAPI(
    title="Ancestral Land Discovery & Mapping API",
    description="Backend API for Karnataka land record discovery, RTC/Kaveri parsing, title-chain reconstruction, evidence reports, GIS processing, and location hierarchy.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(locations.router)
app.include_router(bhoomi.router)
app.include_router(kaveri.router)
app.include_router(timeline.router)
app.include_router(family.router)
app.include_router(gis.router)
app.include_router(resolution.router)
app.include_router(tracing.router)
app.include_router(reports.router)


@app.get("/")
async def root():
    return {
        "status": "online",
        "system": "Ancestral Land Discovery & Mapping — Karnataka",
        "version": "0.1.0",
        "disclaimer": "This system is a research discovery aid and does not determine legal title.",
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
