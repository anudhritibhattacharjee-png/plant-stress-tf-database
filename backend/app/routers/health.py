import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy import inspect

from backend.app.database import Base, get_db
from backend.app.models import TranscriptionFactor

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/health", tags=["Health"])
REQUIRED_TABLES = frozenset(Base.metadata.tables)


def _check_database_readiness(db: Session) -> None:
    try:
        db.execute(text("SELECT 1")).scalar_one()
        available_tables = set(inspect(db.get_bind()).get_table_names())
        if REQUIRED_TABLES - available_tables:
            raise RuntimeError("Required database schema is incomplete")
        if db.query(TranscriptionFactor).count() == 0:
            raise RuntimeError("Required scientific data is unavailable")
    except Exception:
        logger.exception("Database readiness check failed")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service not ready",
        ) from None


@router.get("/live", summary="Application Liveness")
def liveness_check():
    return {"status": "ok"}


@router.get("/ready", summary="Database Readiness")
def readiness_check(db: Session = Depends(get_db)):
    _check_database_readiness(db)
    return {"status": "ready"}


@router.get("", summary="Backward-compatible Database Readiness")
def health_check(db: Session = Depends(get_db)):
    _check_database_readiness(db)
    return {"status": "ok", "database": "connected"}
