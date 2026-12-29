import os
import shutil
import sys
import tempfile
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

# Ensure project root is in python search path
BASE_DIR = Path(__file__).resolve().parents[2]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

ACTIVE_DATABASE_PATH = BASE_DIR / "phytostress.db"
if not ACTIVE_DATABASE_PATH.is_file():
    raise FileNotFoundError(f"Active test seed database is missing: {ACTIVE_DATABASE_PATH}")

_test_database_directory = tempfile.TemporaryDirectory(prefix="phytostress-tests-")
TEST_DATABASE_PATH = Path(_test_database_directory.name) / "phytostress-test.db"
shutil.copy2(ACTIVE_DATABASE_PATH, TEST_DATABASE_PATH)
os.environ["DATABASE_URL"] = URL.create(
    "sqlite",
    database=str(TEST_DATABASE_PATH),
).render_as_string(hide_password=False)
os.environ["ENVIRONMENT"] = "development"
os.environ["DEBUG"] = "true"
os.environ["CORS_ORIGINS"] = "http://localhost:4173,http://127.0.0.1:4173"

from backend.app.database import Base
from backend.app.database import engine as application_engine
from backend.app.models import (
    TFFamily, Plant, TranscriptionFactor,
    StressCondition, TFStressAssociation, TFIdentifier,
    ResearchPaper, TFPaperAssociation, TargetGene,
    TFTargetAssociation, Pathway, TFPathwayAssociation,
    ProteinSequence, ProteinStructure, ProteinInteraction,
    ImportAudit
)

if Path(application_engine.url.database).resolve() == ACTIVE_DATABASE_PATH.resolve():
    raise RuntimeError("Tests must not connect to the active phytostress.db database.")


def pytest_unconfigure(config):
    application_engine.dispose()
    _test_database_directory.cleanup()


@pytest.fixture(scope="function")
def test_db():
    """Creates a fresh in-memory SQLite database for each test function."""
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
