"""
Pytest Fixtures for Database Model & API Route Testing with SQLite In-Memory Compatibility
"""

import pytest
import pytest_asyncio
from sqlalchemy import event
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from apps.api.app.db.session import Base, get_db
from apps.api.main import app
from apps.api.app.models import (
    Location, Person, PersonAlias, LandRecord, Owner, OwnershipRecord,
    MutationRecord, RegisteredTransaction, EncumbranceRecord, Deed,
    FamilyMember, FamilyRelationship, SurveyRecord, Plot, PlotGeometry,
    SourceDocument, SearchSession, MatchResult, Evidence, ConfidenceAssessment
)

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncSession:
    """
    Creates an ephemeral in-memory database session for each test run.
    """
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)

    async with engine.begin() as conn:
        # Intercept and ignore SpatiaLite DDL triggers on SQLite
        @event.listens_for(conn.sync_engine, "before_cursor_execute", retval=True)
        def skip_spatialite_ddl(conn, cursor, statement, parameters, context, execmany):
            if any(k in statement for k in ["RecoverGeometryColumn", "AddGeometryColumn", "CheckSpatialIndex", "DisableSpatialIndex", "DiscardGeometryColumn"]):
                return "SELECT 1", ()
            return statement, parameters

        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with session_factory() as session:
        yield session
        await session.rollback()

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest.fixture(autouse=True)
def override_db_dependency(db_session):
    """
    Overrides FastAPI get_db dependency so API route tests execute against in-memory SQLite db_session.
    """
    async def _get_test_db():
        yield db_session

    app.dependency_overrides[get_db] = _get_test_db
    yield
    app.dependency_overrides.clear()
